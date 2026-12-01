"""Rule integrity, conflict detection, pathway dead-end, non-prescriptive advice, and governance checks."""

from __future__ import annotations

import re
import unittest

from src.loader import load_pathways, load_rules, load_schema
from src.models import UrgencyLevel


class TestRuleIntegrityAndGovernance(unittest.TestCase):
    def setUp(self):
        self.schema = load_schema()
        self.rules = load_rules(schema=self.schema)
        self.rules_by_id = {r.id: r for r in self.rules}
        self.pathways = load_pathways()

    def test_unique_rule_ids_and_count(self):
        self.assertEqual(len(self.rules), 56)
        self.assertEqual(len(self.rules_by_id), 56)

    def test_governance_evidence_and_approval_honesty(self):
        """55 rules are evidence_located; ENDO-008 (DEC-07) is explicitly evidence_absent; 56/56 pending doctor approval."""
        import yaml
        with open("rules/rules.yaml", encoding="utf-8") as f:
            raw_rules = yaml.safe_load(f)
        ev_located = [r["id"] for r in raw_rules if (r.get("source") or {}).get("evidence_status") == "evidence_located"]
        ev_absent = [r["id"] for r in raw_rules if (r.get("source") or {}).get("evidence_status") == "evidence_absent"]
        self.assertEqual(len(ev_located), 55)
        self.assertEqual(ev_absent, ["ENDO-008"])
        for r in raw_rules:
            self.assertEqual((r.get("source") or {}).get("approval_status"), "mapping_pending_doctor_approval", f"Unexpected approval_status on {r['id']}")

    def test_yellow_amber_physical_exam_and_green_safety_net(self):
        for r in self.rules:
            if r.level == UrgencyLevel.CLINIC_VISIT:
                self.assertTrue(r.needs_physical_exam, f"Amber rule {r.id} must set needs_physical_exam=True")
                self.assertTrue(bool(r.physical_exam_reason), f"Amber rule {r.id} missing physical_exam_reason")
            if r.level == UrgencyLevel.SELF_CARE:
                self.assertGreater(len(r.safety_net), 0, f"Green rule {r.id} must include safety_net items")

    def test_non_prescriptive_patient_advice(self):
        """Patient advice must never tell the patient to get a test or take a specific medicine."""
        forbidden = re.compile(
            r"\b(get a (blood|thyroid|hormone|ultrasound) test|take (ibuprofen|metformin|paracetamol|tranexamic|progestin|mefenamic)|order a scan)\b",
            re.IGNORECASE,
        )
        for r in self.rules:
            if r.advice:
                self.assertIsNone(
                    forbidden.search(r.advice),
                    f"Prescriptive phrasing found in {r.id} advice: {r.advice}",
                )

    def test_pathway_zero_dead_ends(self):
        """Every pathway step branch must terminate at a valid step ID, rule ID, or known terminal keyword."""
        valid_keywords = {"need_more_info", "deferred", "out_of_scope", "clinical_decision_required", "none"}
        all_pathway_ids = {p.id for p in self.pathways}
        for pdef in self.pathways:
            pid = pdef.id
            steps = pdef.steps
            step_ids = {s.id for s in steps}
            for step in steps:
                for attr in ("if_true", "if_false", "if_unknown", "if_at_least_2", "otherwise"):
                    target = getattr(step, attr, None)
                    if not target or not isinstance(target, str):
                        continue
                    t_clean = target.split(":")[0].strip()
                    is_valid = (
                        t_clean in step_ids
                        or t_clean in self.rules_by_id
                        or t_clean in all_pathway_ids
                        or t_clean in valid_keywords
                        or t_clean.startswith("PATH-")
                        or t_clean.startswith("TERM-")
                        or t_clean.startswith("DEFER")
                    )
                    self.assertTrue(is_valid, f"Dead-end target '{target}' in pathway {pid} step {step.id}.{attr}")


if __name__ == "__main__":
    unittest.main()
