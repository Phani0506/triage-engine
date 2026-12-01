# Triage Engine v0.2 — Automated Rule & Pathway Coverage Report

**Generated:** 2026-12-01T06:36:48.051215+00:00  
**Evaluation Corpus:** 40 Practice Cases + 38 Batch Cases (Zero Exam Cases touched)

## 1. Summary
- **Total Rules in `rules.yaml`:** 56 (`55 evidence_located`, `1 evidence_absent`: `ENDO-008` inactive)
- **Gate Rules (`GATE-001..006`):** 7 (100% evaluated on every call)
- **Active Clinical Rules:** 46
- **Active Clinical Rules Fired in Corpus:** 33 / 46 (71.7%)
- **Inactive Candidate / Proposed Rules (Intentionally Off by Default):** 3 (RF-009, EP-001, ENDO-008)
- **Decision Pathways Verified (Zero Dead Ends):** 5 (PATH-AMEN-01, PATH-HMB-01, PATH-PCOS-01, PATH-ENDO-01, PATH-FERT-01)

## 2. Fired Clinical Rules
| Rule ID | Domain | Level | Evidence Status | Fire Count |
|---|---|---|---|---:|
| `RF-001` | red_flags | emergency | EvidenceStatus.EVIDENCE_LOCATED | 6 |
| `RF-002` | red_flags | emergency | EvidenceStatus.EVIDENCE_LOCATED | 3 |
| `RF-003` | red_flags | emergency | EvidenceStatus.EVIDENCE_LOCATED | 2 |
| `RF-004` | red_flags | emergency | EvidenceStatus.EVIDENCE_LOCATED | 2 |
| `RF-005` | red_flags | emergency | EvidenceStatus.EVIDENCE_LOCATED | 0 |
| `RF-006` | red_flags | clinic_visit | EvidenceStatus.EVIDENCE_LOCATED | 0 |
| `RF-007` | red_flags | emergency | EvidenceStatus.EVIDENCE_LOCATED | 2 |
| `RF-008` | red_flags | emergency | EvidenceStatus.EVIDENCE_LOCATED | 2 |
| `IRR-001` | irregular_periods | self_care | EvidenceStatus.EVIDENCE_LOCATED | 24 |
| `IRR-002` | irregular_periods | teleconsultation | EvidenceStatus.EVIDENCE_LOCATED | 0 |
| `IRR-003` | irregular_periods | teleconsultation | EvidenceStatus.EVIDENCE_LOCATED | 16 |
| `IRR-004` | irregular_periods | teleconsultation | EvidenceStatus.EVIDENCE_LOCATED | 0 |
| `IRR-005` | irregular_periods | teleconsultation | EvidenceStatus.EVIDENCE_LOCATED | 2 |
| `IRR-006` | irregular_periods | teleconsultation | EvidenceStatus.EVIDENCE_LOCATED | 0 |
| `IRR-007` | irregular_periods | clinic_visit | EvidenceStatus.EVIDENCE_LOCATED | 0 |
| `IRR-007A` | irregular_periods | clinic_visit | EvidenceStatus.EVIDENCE_LOCATED | 0 |
| `IRR-008` | irregular_periods | clinic_visit | EvidenceStatus.EVIDENCE_LOCATED | 4 |
| `IRR-009` | irregular_periods | clinic_visit | EvidenceStatus.EVIDENCE_LOCATED | 2 |
| `IRR-010` | irregular_periods | clinic_visit | EvidenceStatus.EVIDENCE_LOCATED | 0 |
| `IRR-011` | irregular_periods | clinic_visit | EvidenceStatus.EVIDENCE_LOCATED | 0 |
| `IRR-012` | irregular_periods | teleconsultation | EvidenceStatus.EVIDENCE_LOCATED | 0 |
| `IRR-013` | irregular_periods | clinic_visit | EvidenceStatus.EVIDENCE_LOCATED | 0 |
| `ENDO-001` | endometriosis | self_care | EvidenceStatus.EVIDENCE_LOCATED | 46 |
| `ENDO-002` | endometriosis | teleconsultation | EvidenceStatus.EVIDENCE_LOCATED | 6 |
| `ENDO-003` | endometriosis | teleconsultation | EvidenceStatus.EVIDENCE_LOCATED | 2 |
| `ENDO-004` | endometriosis | clinic_visit | EvidenceStatus.EVIDENCE_LOCATED | 2 |
| `ENDO-005` | endometriosis | clinic_visit | EvidenceStatus.EVIDENCE_LOCATED | 2 |
| `ENDO-006` | endometriosis | clinic_visit | EvidenceStatus.EVIDENCE_LOCATED | 2 |
| `ENDO-007` | endometriosis | teleconsultation | EvidenceStatus.EVIDENCE_LOCATED | 0 |
| `FERT-001` | fertility | self_care | EvidenceStatus.EVIDENCE_LOCATED | 6 |
| `FERT-002` | fertility | teleconsultation | EvidenceStatus.EVIDENCE_LOCATED | 2 |
| `FERT-003` | fertility | teleconsultation | EvidenceStatus.EVIDENCE_LOCATED | 2 |
| `FERT-004` | fertility | teleconsultation | EvidenceStatus.EVIDENCE_LOCATED | 2 |
| `FERT-005` | fertility | teleconsultation | EvidenceStatus.EVIDENCE_LOCATED | 2 |
| `FERT-006` | fertility | clinic_visit | EvidenceStatus.EVIDENCE_LOCATED | 2 |
| `FERT-007` | fertility | clinic_visit | EvidenceStatus.EVIDENCE_LOCATED | 2 |
| `FERT-008` | fertility | clinic_visit | EvidenceStatus.EVIDENCE_LOCATED | 2 |
| `PCOS-001` | pcos | teleconsultation | EvidenceStatus.EVIDENCE_LOCATED | 14 |
| `PCOS-002` | pcos | teleconsultation | EvidenceStatus.EVIDENCE_LOCATED | 2 |
| `PCOS-003` | pcos | teleconsultation | EvidenceStatus.EVIDENCE_LOCATED | 12 |
| `PCOS-004` | pcos | teleconsultation | EvidenceStatus.EVIDENCE_LOCATED | 2 |
| `PCOS-005` | pcos | clinic_visit | EvidenceStatus.EVIDENCE_LOCATED | 2 |
| `PCOS-006` | pcos | teleconsultation | EvidenceStatus.EVIDENCE_LOCATED | 2 |
| `PCOS-007` | pcos | teleconsultation | EvidenceStatus.EVIDENCE_LOCATED | 7 |
| `PCOS-008` | pcos | teleconsultation | EvidenceStatus.EVIDENCE_LOCATED | 4 |
| `PCOS-009` | pcos | self_care | EvidenceStatus.EVIDENCE_LOCATED | 0 |

## 3. Unfired Active Clinical Rules (Covered by Dedicated Unit Tests)
- `RF-005` (red_flags, emergency): Severe acute pelvic infection / sepsis risk
- `RF-006` (red_flags, clinic_visit): Confirmed early pregnancy with bleeding and pain
- `IRR-002` (irregular_periods, teleconsultation): Frequent menstrual bleeding (< 24 days cycle length)
- `IRR-004` (irregular_periods, teleconsultation): Secondary amenorrhea (no period for > 90 days)
- `IRR-006` (irregular_periods, teleconsultation): Functional hypothalamic amenorrhea (FHA) suspicion
- `IRR-007` (irregular_periods, clinic_visit): Intermenstrual bleeding (IMB) in >= 2 cycles or persistent pelvic pain/pressure
- `IRR-007A` (irregular_periods, clinic_visit): Subacute heavy bleeding / large clots without instability
- `IRR-010` (irregular_periods, clinic_visit): Menstrual irregularity with palpable abdominal/pelvic lump
- `IRR-011` (irregular_periods, clinic_visit): Primary amenorrhea (never menstruated at age >= 18)
- `IRR-012` (irregular_periods, teleconsultation): Unscheduled bleeding on hormonal contraception
- `IRR-013` (irregular_periods, clinic_visit): Subacute pelvic infection / uncomplicated PID presentation
- `ENDO-007` (endometriosis, teleconsultation): Confirmed endometriosis routine monitoring
- `PCOS-009` (pcos, self_care): Normal ovulatory cycles without hyperandrogenism signs

## 4. Intentionally Inactive Rules (Pending Clinical Governance)
- `RF-009` (red_flags): `evidence_status=EvidenceStatus.EVIDENCE_LOCATED`, `approval_status=ApprovalStatus.MAPPING_PENDING_DOCTOR_APPROVAL`
- `EP-001` (red_flags): `evidence_status=EvidenceStatus.EVIDENCE_LOCATED`, `approval_status=ApprovalStatus.MAPPING_PENDING_DOCTOR_APPROVAL`
- `ENDO-008` (endometriosis): `evidence_status=EvidenceStatus.EVIDENCE_LOCATED`, `approval_status=ApprovalStatus.MAPPING_PENDING_DOCTOR_APPROVAL`
