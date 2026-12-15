import runpy
from pathlib import Path
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/adaptive-workflow/scripts/convergence.py"
estimate = runpy.run_path(str(SCRIPT))["estimate"]


class ConvergenceTest(unittest.TestCase):
    def test_signed_limits(self):
        for exact in (-3.25, 0.0, 8.0):
            for scale in (1.5, 2, 3):
                for order in (1, 2, 3):
                    for coeff in (-4, 4):
                        values = [exact + coeff / scale ** (order * i) for i in range(3)]
                        data = estimate(*values, scale)
                        self.assertAlmostEqual(data["observed_order"], order)
                        self.assertAlmostEqual(data["extrapolated_estimate"], exact)
                        self.assertAlmostEqual(data["signed_correction"], exact - values[-1])

    def test_reject_invalid_assumptions(self):
        for case in [(3, 2, 2, 2), (3, 3, 2, 2), (3, 2, 2.5, 2), (1, 2, 3, 2),
                     (1, 2, 4, 2), (3, 2, 1.5, 1), (3, 2, 1.5, 0), (3, 2, float("nan"), 2)]:
            with self.subTest(case=case), self.assertRaises(ValueError):
                estimate(*case)
