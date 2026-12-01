"""Pairwise combinatorial safety tests covering every pair of key clinical inputs."""

from __future__ import annotations

import itertools
import unittest
from typing import Any, Dict, List, Tuple

from src.engine import TriageEngine
from src.models import TriageStatus, UrgencyLevel
from src.synthetic_generator import _base_healthy_inputs


def _generate_pairwise(param_lists: List[List[Any]]) -> List[Tuple[Any, ...]]:
    """Uses allpairspy if available, else a deterministic greedy 2-wise covering array."""
    try:
        from allpairspy import AllPairs  # type: ignore
        return [tuple(p) for p in AllPairs(param_lists)]
    except ImportError:
        pass

    # Deterministic greedy pairwise covering array
    uncovered = set()
    n = len(param_lists)
    for i in range(n):
        for j in range(i + 1, n):
            for vi in param_lists[i]:
                for vj in param_lists[j]:
                    uncovered.add((i, vi, j, vj))

    rows: List[Tuple[Any, ...]] = []
    all_candidates = list(itertools.product(*param_lists))
    while uncovered:
        best_row = None
        best_cov = 0
        for cand in all_candidates:
            cov = 0
            for i in range(n):
                for j in range(i + 1, n):
                    if (i, cand[i], j, cand[j]) in uncovered:
                        cov += 1
            if cov > best_cov:
                best_cov = cov
                best_row = cand
        if best_row is None or best_cov == 0:
            break
        rows.append(best_row)
        for i in range(n):
            for j in range(i + 1, n):
                uncovered.discard((i, best_row[i], j, best_row[j]))
    return rows


class TestPairwiseCombinations(unittest.TestCase):
    def setUp(self):
        self.engine = TriageEngine()

    def test_pairwise_clinical_combinations_and_safety_invariants(self):
        """Every pair of key clinical factors is exercised with zero crashes and strict safety invariants."""
        param_names = [
            "age",
            "pregnancy_status",
            "cycle_length_days",
            "acute_severe_pelvic_pain",
            "soaking_pad_hourly_2plus_hours",
            "fainting_or_near_fainting",
            "hirsutism_excessive_hair",
            "trying_to_conceive",
        ]
        param_values = [
            [17, 25, 36, 42],
            ["not_pregnant", "unknown"],
            [20, 28, 45],
            ["no", "yes"],
            ["no", "yes"],
            ["no", "yes"],
            ["no", "yes"],
            ["no", "yes"],
        ]

        combos = _generate_pairwise(param_values)
        self.assertGreaterEqual(len(combos), 12)

        for combo in combos:
            inputs: Dict[str, Any] = _base_healthy_inputs()
            for name, val in zip(param_names, combo):
                inputs[name] = val
            if inputs["pregnancy_status"] == "unknown":
                inputs["pregnancy_test_result"] = "unknown"
            if inputs["hirsutism_excessive_hair"] == "yes":
                inputs["excess_facial_or_body_hair"] = "yes"
            if inputs["trying_to_conceive"] == "yes":
                inputs["trying_duration_months"] = 8

            res = self.engine.evaluate(inputs)

            # Invariant 1: Valid status and urgency
            self.assertIsInstance(res.status, TriageStatus)
            self.assertIsInstance(res.urgency.level, UrgencyLevel)

            # Invariant 2: Red Flag never ends in Green
            has_rf = (
                (inputs["acute_severe_pelvic_pain"] == "yes" and inputs["pregnancy_status"] == "unknown")
                or (inputs["soaking_pad_hourly_2plus_hours"] == "yes" and inputs["fainting_or_near_fainting"] == "yes")
            )
            if has_rf:
                self.assertEqual(res.urgency.level, UrgencyLevel.EMERGENCY, f"RF missed for combo {combo}")
                self.assertNotEqual(res.urgency.level, UrgencyLevel.SELF_CARE)

            # Invariant 3: NEED_MORE_INFO is never Green
            if res.status == TriageStatus.NEED_MORE_INFO:
                self.assertNotEqual(res.urgency.level, UrgencyLevel.SELF_CARE)

            # Invariant 4: Green always includes safety_net
            if res.urgency.level == UrgencyLevel.SELF_CARE:
                self.assertGreater(len(res.safety_net), 0, f"Green result missing safety_net for {combo}")


if __name__ == "__main__":
    unittest.main()
