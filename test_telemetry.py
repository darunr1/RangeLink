import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from telemetry import classify, simulate, validate


class TelemetryTest(unittest.TestCase):
    def test_hysteresis(self):
        self.assertEqual(classify(115, "near"), "near")
        self.assertEqual(classify(121, "near"), "approach")
        self.assertEqual(classify(None, "near"), "unknown")

    def test_simulation(self):
        rows = list(simulate(120))
        self.assertEqual(len(rows), 120)
        for i, row in enumerate(rows):
            self.assertEqual(validate(row)["seq"], i)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            validate(dict(seq=0, t_ms=0, valid=False, distance_mm=1, state="unknown"))


if __name__ == "__main__":
    unittest.main()
