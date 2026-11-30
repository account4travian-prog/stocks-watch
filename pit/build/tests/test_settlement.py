"""Settlement-convention tests for pit.worker.compute_returns.

The NVDA cases are labeled DESIGN EXAMPLES from PIT-REPLAY-DESIGN.md
section 3 (2024 10:1 and 2021 4:1 splits) with synthetic prices.
"""
import sys
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pit.worker import compute_returns  # noqa: E402

M = 1_000_000


class TestSettlement(unittest.TestCase):
    def test_design_example_10_for_1(self):
        # Design example: $1,200 reference, $121 target close across a 10:1
        # split settles at $1,210 in original units.
        closes = {"2024-06-07": 1200 * M, "2024-06-10": 121 * M}
        actions = [{"effective_session": "2024-06-10", "ratio_micro": 10 * M}]
        table = compute_returns(closes, actions)
        self.assertEqual(table.settle("2024-06-07", "2024-06-10"),
                         Fraction(1210 * M))
        self.assertEqual(table.return_fraction("2024-06-07", "2024-06-10"),
                         Fraction(1, 120))

    def test_design_example_4_for_1(self):
        # NVDA 2021 4:1 design example, synthetic prices: $480 -> $121
        # post-split close settles at $484 in origin units.
        closes = {"2021-07-19": 480 * M, "2021-07-20": 121 * M}
        actions = [{"effective_session": "2021-07-20", "ratio_micro": 4 * M}]
        table = compute_returns(closes, actions)
        self.assertEqual(table.settle("2021-07-19", "2021-07-20"),
                         Fraction(484 * M))

    def test_no_split_identity(self):
        closes = {"2024-03-01": 100 * M, "2024-03-04": 103 * M}
        table = compute_returns(closes, [])
        self.assertEqual(table.settle("2024-03-01", "2024-03-04"),
                         Fraction(103 * M))
        self.assertEqual(table.return_fraction("2024-03-01", "2024-03-04"),
                         Fraction(3, 100))

    def test_announced_but_not_yet_effective_is_identity(self):
        # A split announced (present in the action list) but effective only
        # AFTER the target session must not change origin units.
        closes = {"2024-06-03": 100 * M, "2024-06-04": 102 * M}
        actions = [{"effective_session": "2024-06-10", "ratio_micro": 10 * M}]
        table = compute_returns(closes, actions)
        self.assertEqual(table.settle("2024-06-03", "2024-06-04"),
                         Fraction(102 * M))

    def test_action_effective_on_origin_session_cancels(self):
        # Origin close is already in post-split units; a later target in the
        # same units settles unchanged.
        closes = {"2024-06-10": 121 * M, "2024-06-11": 122 * M}
        actions = [{"effective_session": "2024-06-10", "ratio_micro": 10 * M}]
        table = compute_returns(closes, actions)
        self.assertEqual(table.settle("2024-06-10", "2024-06-11"),
                         Fraction(122 * M))

    def test_two_splits_compound(self):
        closes = {"2020-01-02": 800 * M, "2020-06-01": 55 * M}
        actions = [
            {"effective_session": "2020-03-02", "ratio_micro": 4 * M},
            {"effective_session": "2020-05-01", "ratio_micro": 4 * M},
        ]
        table = compute_returns(closes, actions)
        self.assertEqual(table.settle("2020-01-02", "2020-06-01"),
                         Fraction(55 * 16 * M))


if __name__ == "__main__":
    unittest.main()
