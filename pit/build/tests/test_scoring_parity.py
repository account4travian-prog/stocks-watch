"""Scoring parity tests: pit.scoring vs hand-computed fixtures and,
where the source file is readable, the forecast_book oracle itself.

Run from the build root:  python3 -m unittest discover -s tests -v
"""
import importlib.util
import sys
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pit import scoring  # noqa: E402

SPOT = 100
CUTS = [-6, -2, 2, 6]
PROBS = [0.1, 0.2, 0.4, 0.2, 0.1]
P_UP = 0.5
BAND = [90, 110]

# Hand-computed with the forecast_book formulas:
# thresholds = [-600, -200, 200, 600]; bucket = bisect_right(thr, (close-100)*100)
# rps: cumulative probs (0.1, 0.3, 0.7, 0.9); penalties (cum - int(i>=bucket))^2, /4
FIXTURES = [
    # close, bucket_name, bucket_idx, up, brier, rps, covered, interval80
    (102, "Bull", 3, 1, Decimal("0.25"), 0.15, True, 20.0),      # exactly on +2 cut -> upper
    (94, "Bear", 1, 0, Decimal("0.25"), 0.15, True, 20.0),       # exactly on -6 cut -> upper
    (100, "Base", 2, 0, Decimal("0.25"), 0.05, True, 20.0),      # flat return
    (110, "Tail-up", 4, 1, Decimal("0.25"), 0.35, True, 20.0),   # exactly on band edge (hi)
    (90, "Tail-down", 0, 0, Decimal("0.25"), 0.35, True, 20.0),  # exactly on band edge (lo)
    (80, "Tail-down", 0, 0, Decimal("0.25"), 0.35, False, 120.0),  # tail below band
    (85, "Tail-down", 0, 0, Decimal("0.25"), 0.35, False, 70.0),   # below band by 5
    (130, "Tail-up", 4, 1, Decimal("0.25"), 0.35, False, 220.0),   # tail above band
]


class TestHandFixtures(unittest.TestCase):
    def test_fixtures(self):
        for close, name, idx, up, brier, rps, covered, interval in FIXTURES:
            with self.subTest(close=close):
                got = scoring.score(SPOT, CUTS, PROBS, P_UP, BAND, close)
                self.assertEqual(got["bucket"], name)
                self.assertEqual(got["bucket_index"], idx)
                self.assertEqual(got["up"], up)
                self.assertEqual(got["brier"], brier)
                self.assertAlmostEqual(got["rps"], rps, places=12)
                self.assertEqual(got["covered"], covered)
                self.assertAlmostEqual(got["interval80"], interval, places=9)

    def test_micro_units_give_same_result(self):
        # Same fixture in integer micro-USD must score identically.
        got = scoring.score(100_000000, CUTS, PROBS, P_UP,
                            [90_000000, 110_000000], 102_000000)
        self.assertEqual(got["bucket"], "Bull")
        self.assertAlmostEqual(got["interval80"], 20_000000.0, places=3)

    def test_bucket_index_from_return_on_cut(self):
        from fractions import Fraction
        self.assertEqual(scoring.bucket_index_from_return(Fraction(2, 100), CUTS), 3)
        self.assertEqual(scoring.bucket_index_from_return(Fraction(-6, 100), CUTS), 1)
        self.assertEqual(scoring.bucket_index_from_return(Fraction(0), CUTS), 2)
        self.assertEqual(scoring.bucket_index_from_return(Fraction(-7, 100), CUTS), 0)


ORACLE_PATH = Path.home() / "workspace" / "stocks-page" / "forecast_book.py"


@unittest.skipUnless(ORACLE_PATH.exists(), "forecast_book.py not readable here")
class TestOracleParity(unittest.TestCase):
    """Compare against the real forecast_book.score loaded read-only as code."""

    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("forecast_book_oracle",
                                                      ORACLE_PATH)
        cls.oracle = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.oracle)

    def test_oracle_fixtures(self):
        edition = {"spot": SPOT}
        leg = {"cutsPct": CUTS, "probabilities": PROBS, "pUp": P_UP,
               "band80": BAND, "implied": None}
        for close, *_rest in FIXTURES:
            with self.subTest(close=close):
                want = self.oracle.score(edition, leg, close)
                got = scoring.score(SPOT, CUTS, PROBS, P_UP, BAND, close)
                self.assertEqual(got["bucket"], want["bucket"])
                self.assertEqual(got["up"], want["up"])
                self.assertEqual(got["brier"], want["brier"])
                self.assertAlmostEqual(got["rps"], want["rps"], places=12)
                self.assertEqual(got["covered"], want["covered"])
                self.assertAlmostEqual(got["interval80"], want["interval80"],
                                       places=9)


if __name__ == "__main__":
    unittest.main()
