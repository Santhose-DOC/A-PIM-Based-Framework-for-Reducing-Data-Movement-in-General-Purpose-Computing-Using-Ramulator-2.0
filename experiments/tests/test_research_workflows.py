"""Tests for the new ICETE evidence boundary and numerical kernels.

Execute from the repository root:
    python -m unittest discover -s experiments/tests -v
No Ramulator installation is required for these tests.
"""
import unittest

import numpy as np

from experiments.sensor_vote_trace import (
    MODES, majority_boolean, majority_reference,
    create_trace, count_commands, check_command_counts,
)
from experiments.cost_break_even import Model, evaluate
from experiments.robotic_kalman import evaluate as kalman_evaluate


class TestSensorVoting(unittest.TestCase):
    def test_majority_truth_table_all_eight_inputs(self):
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1):
                    self.assertEqual(
                        majority_reference(a, b, c),
                        majority_boolean(a, b, c)
                    )

    def test_modes_are_distinct_and_counted(self):
        counts = {}
        for mode in MODES:
            trace = create_trace(mode, 16)
            self.assertEqual(trace[-1], "FENCE")
            counts[mode] = count_commands(trace)
            expected = check_command_counts(mode, 16, counts[mode])
            self.assertEqual(expected, counts[mode].get("PUM_PMAJ3", 0))
        self.assertEqual(counts["CPU_ONLY"].get("PUM_PMAJ3", 0), 0)
        self.assertEqual(counts["PIM_ONLY"]["PUM_PMAJ3"], 16)
        self.assertEqual(counts["HYBRID"]["PUM_PMAJ3"], 8)
        self.assertNotEqual(counts["CPU_ONLY"], counts["PIM_ONLY"])
        self.assertNotEqual(counts["PIM_ONLY"], counts["HYBRID"])

    def test_rejects_unrepresentable_rows(self):
        with self.assertRaises(ValueError):
            create_trace("PIM_ONLY", 257)


class TestCostBreakEven(unittest.TestCase):
    def test_cpu_can_win_small_size(self):
        self.assertEqual(evaluate(32)["predicted_choice"], "CPU_ONLY")

    def test_pim_can_win_larger_size_under_assumptions(self):
        self.assertEqual(evaluate(8192)["predicted_choice"], "PIM_MODEL_ONLY")

    def test_illustrative_model_flags(self):
        output = evaluate(256, Model())
        self.assertFalse(output["is_hardware_speedup"])
        self.assertEqual(output["logical_operand_bytes"], 256 * 12)


class TestKalmanFilter(unittest.TestCase):
    def test_prediction_update_and_covariance(self):
        output = kalman_evaluate(robots=1, steps=80)
        self.assertEqual(output["state_dimension"], 4)
        self.assertEqual(output["measurement_dimension"], 2)
        self.assertGreaterEqual(output["final_covariance_min_eigenvalue"], -1e-8)
        self.assertLessEqual(output["max_covariance_asymmetry"], 1e-7)
        self.assertTrue(np.isfinite(output["filtered_position_RMSE"]))

    def test_repeatability_of_errors(self):
        first = kalman_evaluate(robots=1, seed=20261228, steps=60)
        second = kalman_evaluate(robots=1, seed=20261228, steps=60)
        self.assertEqual(first["raw_position_RMSE"], second["raw_position_RMSE"])
        self.assertEqual(first["filtered_position_RMSE"], second["filtered_position_RMSE"])


if __name__ == "__main__":
    unittest.main()
