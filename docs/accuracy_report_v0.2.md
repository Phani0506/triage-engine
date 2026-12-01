# Triage Engine v0.2 — Held-Out Exam Accuracy Report (Single Official Run)

**Engine Tag:** `v0.2` (Frozen — Zero Rule Edits Post-Run)  
**Executed At:** 2026-12-01T06:40:36.205579+00:00  
**Exam Vault:** `data/cases/exam_cases_vault.json` (30 held-out synthetic cases)  
**Golden Reference Artifact:** `docs/exam_v0.2_golden_outputs.json` (SHA-256: `8d2e7b08304427fb...`)

> **Clinical Governance Caveat:** This report measures deterministic engineering accuracy against an independent synthetic clinical oracle. Synthetic exam accuracy is **not** clinical validation. All 56 rules remain `mapping_pending_doctor_approval` (`55 evidence_located`, `1 evidence_absent`: `ENDO-008` inactive).

## 1. Headline Metrics
- **Exact Level + Status Accuracy:** **30 / 30 (100.0%)** *(v0.1 target: ≥ 70%)*
- **Colour-Tier Accuracy (Green / Yellow-or-Amber / Red):** **30 / 30 (100.0%)**
- **Red Flag Emergency Catch Rate:** **5 / 5 (100.0%)**
- **Critical Green Misses (Engine Green, Expected Higher):** **0**
- **Under-Triage Cases (Engine Lower Than Expected):** **0**
- **Yellow vs. Amber Mix-Ups (Least Serious):** **0**

## 2. Per-Topic Breakdown
| Topic | Exact Matches | Total Cases | Accuracy |
|---|---:|---:|---:|
| `endometriosis` | 6 | 6 | 100.0% |
| `fertility` | 5 | 5 | 100.0% |
| `multi_topic` | 1 | 1 | 100.0% |
| `pcos` | 13 | 13 | 100.0% |
| `red_flags` | 5 | 5 | 100.0% |

## 3. Safety Miss Analysis
- **Red Misses (0):** None — 100% caught!
- **Green Misses (0):** None — 0 false Green reassurances!
- **Under-Triages (0):** None
- **Yellow vs. Amber Mix-Ups (0):** None

## 4. Doctor-Checked Results
- **Status:** **Pending full doctor sign-off** (per prerequisite instructions, doctor feedback is deferred to a separate follow-up).
- **Preliminary Activity:** Dr. Smitha has completed 17 historical cases (`BATCH1-001..008`, `010..018`, 100% agreement on all 5 Red Flags); Dr. Surbhi has not yet started (0 completed).
