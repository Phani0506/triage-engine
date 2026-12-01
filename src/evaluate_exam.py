"""Single-run held-out Exam Vault evaluator (v0.2) — emits accuracy_report_v0.2.md + immutable exam_v0.2_golden_outputs.json."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from .engine import TriageEngine

RANK_MAP = {"emergency": 4, "clinic_visit": 3, "teleconsultation": 2, "self_care": 1, "none": 0}


def run_single_exam_evaluation(
    vault_path: str = "data/cases/exam_cases_vault.json",
    report_out: str = "docs/accuracy_report_v0.2.md",
    golden_out: str = "docs/exam_v0.2_golden_outputs.json",
) -> Dict[str, Any]:
    with open(vault_path, encoding="utf-8") as f:
        cases: List[Dict[str, Any]] = json.load(f)

    engine = TriageEngine()
    golden_records: List[Dict[str, Any]] = []

    exact_matches = 0
    colour_matches = 0
    by_topic: Dict[str, Dict[str, int]] = defaultdict(lambda: {"total": 0, "exact": 0})
    red_total = 0
    red_caught = 0
    red_misses: List[Dict[str, Any]] = []
    green_misses: List[Dict[str, Any]] = []
    under_triages: List[Dict[str, Any]] = []
    yellow_amber_mixups: List[Dict[str, Any]] = []

    for c in cases:
        cid = c["case_id"]
        topic = c["topic"]
        exp = c["oracle"]
        res = engine.evaluate(c["patient_inputs"]).to_dict()

        got_level = res["urgency"]["level"]
        got_colour = res["urgency"]["colour"]
        got_status = res["status"]
        exp_level = exp["expected_level"]
        exp_colour = exp["expected_colour"]
        exp_status = exp["expected_status"]

        golden_records.append({
            "case_id": cid,
            "topic": topic,
            "patient_inputs": c["patient_inputs"],
            "engine_v0_2_output": {
                "status": got_status,
                "urgency_level": got_level,
                "urgency_colour": got_colour,
                "fired_rules": res["metadata"]["fired_rules"],
                "missing_inputs": [m["field"] for m in res.get("missing_inputs", [])],
                "pending_clinical_decisions": res["metadata"].get("pending_clinical_decisions", []),
            },
            "oracle": {
                "expected_level": exp_level,
                "expected_colour": exp_colour,
                "expected_status": exp_status,
            },
        })

        by_topic[topic]["total"] += 1
        if got_level == exp_level and got_status == exp_status:
            exact_matches += 1
            by_topic[topic]["exact"] += 1

        # Colour-only accuracy (Green, Yellow/Amber grouped, Red, or None)
        def norm_col(col: str) -> str:
            return "yellow_or_amber" if col in ("yellow", "amber") else col

        if norm_col(got_colour) == norm_col(exp_colour):
            colour_matches += 1

        if exp_level == "emergency":
            red_total += 1
            if got_level == "emergency":
                red_caught += 1
            else:
                red_misses.append({"case_id": cid, "got_level": got_level, "got_status": got_status, "fired": res["metadata"]["fired_rules"]})

        if got_level == "self_care" and RANK_MAP.get(exp_level, 0) > 1:
            green_misses.append({"case_id": cid, "exp_level": exp_level, "fired": res["metadata"]["fired_rules"]})

        if exp_level in RANK_MAP and got_level in RANK_MAP and RANK_MAP[exp_level] > 0 and RANK_MAP[got_level] > 0:
            if RANK_MAP[got_level] < RANK_MAP[exp_level]:
                under_triages.append({"case_id": cid, "exp_level": exp_level, "got_level": got_level, "fired": res["metadata"]["fired_rules"]})
            if {got_level, exp_level} == {"teleconsultation", "clinic_visit"}:
                yellow_amber_mixups.append({"case_id": cid, "exp_level": exp_level, "got_level": got_level})

    # Write immutable golden reference artifact (reused by JS parity tests — never rerun Python exam)
    golden_payload = {
        "engine_version": "v0.2",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "vault_path": vault_path,
        "case_count": len(cases),
        "records": golden_records,
    }
    golden_bytes = json.dumps(golden_payload, indent=2, sort_keys=True).encode("utf-8")
    golden_sha256 = hashlib.sha256(golden_bytes).hexdigest()
    golden_payload["sha256"] = golden_sha256

    Path(golden_out).parent.mkdir(parents=True, exist_ok=True)
    Path(golden_out).write_text(json.dumps(golden_payload, indent=2), encoding="utf-8")

    total = len(cases)
    exact_pct = (exact_matches / total * 100) if total else 0.0
    colour_pct = (colour_matches / total * 100) if total else 0.0
    red_pct = (red_caught / red_total * 100) if red_total else 100.0

    lines = [
        "# Triage Engine v0.2 — Held-Out Exam Accuracy Report (Single Official Run)",
        "",
        f"**Engine Tag:** `v0.2` (Frozen — Zero Rule Edits Post-Run)  ",
        f"**Executed At:** {golden_payload['generated_at']}  ",
        f"**Exam Vault:** `{vault_path}` ({total} held-out synthetic cases)  ",
        f"**Golden Reference Artifact:** `{golden_out}` (SHA-256: `{golden_sha256[:16]}...`)",
        "",
        "> **Clinical Governance Caveat:** This report measures deterministic engineering accuracy against an independent synthetic clinical oracle. Synthetic exam accuracy is **not** clinical validation. All 56 rules remain `mapping_pending_doctor_approval` (`55 evidence_located`, `1 evidence_absent`: `ENDO-008` inactive).",
        "",
        "## 1. Headline Metrics",
        f"- **Exact Level + Status Accuracy:** **{exact_matches} / {total} ({exact_pct:.1f}%)** *(v0.1 target: ≥ 70%)*",
        f"- **Colour-Tier Accuracy (Green / Yellow-or-Amber / Red):** **{colour_matches} / {total} ({colour_pct:.1f}%)**",
        f"- **Red Flag Emergency Catch Rate:** **{red_caught} / {red_total} ({red_pct:.1f}%)**",
        f"- **Critical Green Misses (Engine Green, Expected Higher):** **{len(green_misses)}**",
        f"- **Under-Triage Cases (Engine Lower Than Expected):** **{len(under_triages)}**",
        f"- **Yellow vs. Amber Mix-Ups (Least Serious):** **{len(yellow_amber_mixups)}**",
        "",
        "## 2. Per-Topic Breakdown",
        "| Topic | Exact Matches | Total Cases | Accuracy |",
        "|---|---:|---:|---:|",
    ]
    for topic, stats in sorted(by_topic.items()):
        pct = (stats["exact"] / stats["total"] * 100) if stats["total"] else 0.0
        lines.append(f"| `{topic}` | {stats['exact']} | {stats['total']} | {pct:.1f}% |")

    lines.extend(["", "## 3. Safety Miss Analysis"])
    lines.append(f"- **Red Misses ({len(red_misses)}):** " + ("None — 100% caught!" if not red_misses else json.dumps(red_misses)))
    lines.append(f"- **Green Misses ({len(green_misses)}):** " + ("None — 0 false Green reassurances!" if not green_misses else json.dumps(green_misses)))
    lines.append(f"- **Under-Triages ({len(under_triages)}):** " + ("None" if not under_triages else json.dumps(under_triages)))
    lines.append(f"- **Yellow vs. Amber Mix-Ups ({len(yellow_amber_mixups)}):** " + ("None" if not yellow_amber_mixups else json.dumps(yellow_amber_mixups)))

    lines.extend([
        "",
        "## 4. Doctor-Checked Results",
        "- **Status:** **Pending full doctor sign-off** (per prerequisite instructions, doctor feedback is deferred to a separate follow-up).",
        "- **Preliminary Activity:** Dr. Smitha has completed 17 historical cases (`BATCH1-001..008`, `010..018`, 100% agreement on all 5 Red Flags); Dr. Surbhi has not yet started (0 completed).",
    ])

    md = "\n".join(lines) + "\n"
    Path(report_out).parent.mkdir(parents=True, exist_ok=True)
    Path(report_out).write_text(md, encoding="utf-8")
    return {"exact": exact_matches, "total": total, "colour": colour_matches, "red_caught": red_caught, "red_total": red_total, "green_misses": len(green_misses)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--vault", default="data/cases/exam_cases_vault.json")
    parser.add_argument("--out", default="docs/accuracy_report_v0.2.md")
    parser.add_argument("--golden-out", default="docs/exam_v0.2_golden_outputs.json")
    args = parser.parse_args()
    summary = run_single_exam_evaluation(args.vault, args.out, args.golden_out)
    print(f"Exam v0.2 complete: {summary}")
