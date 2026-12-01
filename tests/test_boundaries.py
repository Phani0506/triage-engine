"""Numeric boundary tests (x-1, x, x+1) for every clinical threshold in rules.yaml."""

from __future__ import annotations

import unittest

from src.engine import TriageEngine
from src.models import TriageStatus, UrgencyLevel
from src.synthetic_generator import _base_healthy_inputs


class TestNumericBoundaries(unittest.TestCase):
    def setUp(self):
        self.engine = TriageEngine()

    def _eval(self, overrides):
        data = _base_healthy_inputs()
        data.update(overrides)
        return self.engine.evaluate(data)

    def test_age_scope_boundaries_17_18_40_41(self):
        self.assertEqual(self._eval({"age": 17}).status, TriageStatus.OUT_OF_SCOPE)
        self.assertEqual(self._eval({"age": 18}).status, TriageStatus.COMPLETE)
        self.assertEqual(self._eval({"age": 40}).status, TriageStatus.COMPLETE)
        self.assertEqual(self._eval({"age": 41}).status, TriageStatus.OUT_OF_SCOPE)

    def test_cycle_length_boundaries_23_24_35_36(self):
        # FIGO <24 frequent (Yellow); 24..35 normal (Green); >35 PCOS-001 ovulatory dysfunction (Yellow)
        r23 = self._eval({"cycle_length_days": 23})
        self.assertEqual(r23.urgency.level, UrgencyLevel.TELECONSULTATION)
        r24 = self._eval({"cycle_length_days": 24})
        self.assertEqual(r24.urgency.level, UrgencyLevel.SELF_CARE)
        r35 = self._eval({"cycle_length_days": 35, "cycles_per_year": 10})
        self.assertEqual(r35.urgency.level, UrgencyLevel.SELF_CARE)
        r36 = self._eval({"cycle_length_days": 36, "cycles_per_year": 10})
        self.assertEqual(r36.urgency.level, UrgencyLevel.TELECONSULTATION)

    def test_amenorrhea_90_day_boundaries_89_90_91(self):
        r89 = self._eval({"days_since_last_period": 89})
        r90 = self._eval({"days_since_last_period": 90})
        r91 = self._eval({"days_since_last_period": 91})
        self.assertEqual(r91.urgency.level, UrgencyLevel.TELECONSULTATION)
        self.assertTrue(any(rid in r91.metadata.fired_rules for rid in ("IRR-004", "PCOS-008")))
        self.assertNotIn("IRR-004", r89.metadata.fired_rules)
        self.assertNotIn("IRR-004", r90.metadata.fired_rules)

    def test_indian_bmi_boundaries_22_9_23_0_23_1(self):
        base = {"cycle_length_days": 45, "cycles_per_year": 7, "excess_facial_or_body_hair": "yes", "hirsutism_excessive_hair": "yes"}
        r_low = self._eval({**base, "bmi": 22.9})
        r_at = self._eval({**base, "bmi": 23.0})
        r_hi = self._eval({**base, "bmi": 23.1})
        self.assertNotIn("PCOS-007", r_low.metadata.fired_rules)
        self.assertIn("PCOS-007", r_at.metadata.fired_rules)
        self.assertIn("PCOS-007", r_hi.metadata.fired_rules)

    def test_fertility_age_and_duration_boundaries(self):
        # Age 34: 11m Green vs 12m Yellow (FERT-002)
        self.assertEqual(self._eval({"age": 34, "trying_to_conceive": "yes", "trying_duration_months": 11}).urgency.level, UrgencyLevel.SELF_CARE)
        self.assertEqual(self._eval({"age": 34, "trying_to_conceive": "yes", "trying_duration_months": 12}).urgency.level, UrgencyLevel.TELECONSULTATION)
        # Age 35: 5m clinical_decision_required (DEC-09) vs 6m Yellow (FERT-003)
        self.assertEqual(self._eval({"age": 35, "trying_to_conceive": "yes", "trying_duration_months": 5}).status, TriageStatus.CLINICAL_DECISION_REQUIRED)
        self.assertEqual(self._eval({"age": 35, "trying_to_conceive": "yes", "trying_duration_months": 6}).urgency.level, UrgencyLevel.TELECONSULTATION)
        # Age 36: 5m Yellow (FERT-004 NICE)
        self.assertEqual(self._eval({"age": 36, "trying_to_conceive": "yes", "trying_duration_months": 5}).urgency.level, UrgencyLevel.TELECONSULTATION)

    def test_pregnancy_test_21_day_window_boundaries_20_21(self):
        # 20 days since unprotected sex with negative test -> pregnancy NOT excluded -> need_more_info
        r20 = self._eval({"pregnancy_status": "unknown", "pregnancy_test_result": "negative", "pregnancy_test_days_ago": 1, "days_since_last_unprotected_sex": 20, "days_since_last_period": 95})
        self.assertEqual(r20.status, TriageStatus.NEED_MORE_INFO)
        # 21 days -> valid negative -> complete
        r21 = self._eval({"pregnancy_status": "unknown", "pregnancy_test_result": "negative", "pregnancy_test_days_ago": 0, "days_since_last_unprotected_sex": 21, "days_since_last_period": 95})
        self.assertEqual(r21.status, TriageStatus.COMPLETE)
        self.assertEqual(r21.urgency.level, UrgencyLevel.TELECONSULTATION)

    def test_miscarriage_rpl_boundaries_1_2(self):
        r1 = self._eval({"trying_to_conceive": "yes", "trying_duration_months": 3, "miscarriage_count": 1})
        r2 = self._eval({"trying_to_conceive": "yes", "trying_duration_months": 3, "miscarriage_count": 2})
        self.assertNotIn("FERT-007", r1.metadata.fired_rules)
        self.assertIn("FERT-007", r2.metadata.fired_rules)
        self.assertEqual(r2.urgency.level, UrgencyLevel.CLINIC_VISIT)

    def test_gynecological_age_3yr_boundaries(self):
        # Age 19, menarche 17 -> gyn age 2 (<3, immature axis)
        r_imm = self._eval({"age": 19, "menarche_age": 17, "cycle_length_days": 45, "cycles_per_year": 7})
        self.assertNotIn("PCOS-001", r_imm.metadata.fired_rules)
        # Age 20, menarche 17 -> gyn age 3 (mature)
        r_mat = self._eval({"age": 20, "menarche_age": 17, "cycle_length_days": 45, "cycles_per_year": 7})
        self.assertIn("PCOS-001", r_mat.metadata.fired_rules)


if __name__ == "__main__":
    unittest.main()
