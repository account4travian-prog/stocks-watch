import copy
import json
import tempfile
import unittest
from contextlib import closing
from decimal import Decimal
from pathlib import Path

import numpy as np
from atlas_desk import (
    SNAPSHOT,
    Market,
    decision,
    forecasts,
    open_book,
    paired_scores,
    plan_edition,
    record,
    register_shadow,
    replay,
    shadow_edition,
    timestamp,
)
from atlas_strategy import rebalance, worst_decile
from atlas_valuation import valuation
from publish import publication


def fixture_edition():
    return {
        "id": "NVDA-2026-11-25-AM-999",
        "trial": "T-001",
        "issuedAt": "2026-11-25T08:00:00Z",
        "spotAt": "2026-11-24T21:00:00Z",
        "spot": 155.38,
        "source": "fixture",
        "selfCheck": "fixture",
        "horizons": {
            "1w": {
                "cutsPct": [-9, -3, 3, 9],
                "probabilities": [0.1, 0.2, 0.4, 0.2, 0.1],
                "pUp": 0.55,
                "band80": [140, 171],
                "impliedUnavailable": "fixture",
                "targetClose": "2026-12-01T21:00:00Z",
            }
        },
    }


def account():
    return {
        "equity": 100,
        "shares": 0.1,
        "referencePrice": 155,
        "lossBudget": 5,
        "gainGoal": 2,
        "stressDropPct": 20,
        "maxStockPct": 100,
        "costBps": 10,
        "allowAdds": True,
        "referenceKind": "hypothetical",
        "referenceSource": "test only",
        "referenceAt": "2026-11-25T15:00:00Z",
    }


class ResearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.market = Market(SNAPSHOT)

    def test_changes_after_origin_cannot_affect_either_distribution(self):
        original = self.market
        i = original.index("2025-11-21")
        data = json.loads(SNAPSHOT.read_bytes())
        for row in data["rows"][i + 1 :]:
            for quote in row[1:]:
                quote[:] = [1.0, 2.0, 3.0]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "poisoned.json"
            path.write_text(json.dumps(data))
            other = Market(path)
        self.assertEqual(forecasts(original, i), forecasts(other, i))
        self.assertEqual(
            decision(original, i, 100, [0, 0, 25]), decision(other, i, 100, [0, 0, 25])
        )

    def test_path_alignment(self):
        m = self.market
        for executable in (False, True):
            i, h = 1500, 5
            _, weights, raw, _ = m.paths(i, h, executable=executable)
            prices = m.adjusted_open if executable else m.close
            np.testing.assert_allclose(raw[-1], prices[i] / prices[i - h] - 1)
            self.assertAlmostEqual(weights.sum(), 1)
            self.assertTrue(np.all(weights > 0))
        with self.assertRaises(ValueError):
            m.paths(50, 5)

    def test_cash_fees_fractions_and_tail_mass(self):
        self.assertAlmostEqual(
            worst_decile(np.array([-0.5, 0.1, 0.9]), np.array([0.05, 0.2, 0.75])), -0.2
        )
        cash, shares, turned = rebalance(
            100.0, np.zeros(3), np.array([10.0, 100.0, 50.0]), [1.0, 0, 0], 0.001
        )
        self.assertGreaterEqual(cash, 0)
        self.assertEqual(shares.tolist(), [9.99, 0, 0])
        self.assertAlmostEqual(turned + cash + turned * 0.001, 100)
        no_order = rebalance(0.9, np.zeros(3), np.ones(3), [1, 0, 0], 0.001)
        self.assertEqual(no_order[2], 0)

    def test_reverse_valuation_recovers_flat_perpetuity(self):
        case = {
            "symbol": "TEST",
            "asOf": "2026-11-24",
            "source": "synthetic",
            "annualFcffMillions": 100,
            "netNonOperatingAssetsMillions": -50,
            "dilutedSharesMillions": 10,
            "price": 95,
            "waccPct": 10,
            "terminalGrowthPct": 0,
            "years": 5,
            "scenarios": {
                "flat": {"annualFcffGrowthPct": 0, "assumption": "flat cash generation"}
            },
        }
        result = valuation(case)
        self.assertAlmostEqual(result["impliedAnnualFcffGrowthPct"], 0)
        flat = result["scenarios"]["flat"]
        self.assertAlmostEqual(flat["valuePerShare"], 95)
        self.assertLess(flat["valueIfWaccUpOnePoint"], 95)
        with self.assertRaises(ValueError):
            valuation(dict(case, terminalGrowthPct=10))

    def test_goal_and_risk_constraints(self):
        i = len(self.market.days) - 1
        output = decision(self.market, i, 100, [0, 0, 25], risk=0.05, goal=2)
        self.assertFalse(output["current"]["withinBudget"])
        self.assertEqual(
            output["current"]["stressDollars"]["market and chip selloff"], -5
        )
        cash = next(v for v in output["alternatives"] if v["name"] == "cash")
        self.assertEqual(cash["chanceOfTargetGain"], 0)
        self.assertAlmostEqual(cash["modeledRebalanceCost"], 0.025)
        with self.assertRaises(ValueError):
            decision(self.market, i, 100, [0, 0, 101])

    def test_sizing_agrees_with_exhaustive_millishare_search(self):
        edition = fixture_edition()
        for held, limit, adds in [
            (0.1, 5, True),
            (0.3, 3, True),
            (0.25, 20, False),
            (0.1, 3.12, True),
            (0, 0, True),
        ]:
            case = dict(account(), shares=held, lossBudget=limit, allowAdds=adds)
            actual = plan_edition(edition, "1w", case)["alternatives"][
                "largestWithinBudget"
            ]
            valid = []
            for units in range(647):
                q = units / 1000
                delta = abs(q - held) * 155
                fee = 0.001 * delta
                if (
                    q * 155 + fee <= 100
                    and (q == held or delta >= 1)
                    and (adds or q <= held)
                    and (155 - 124 * 0.999) * q + fee <= limit + 1e-10
                ):
                    valid.append(q)
            self.assertAlmostEqual(actual["shares"], max(valid))
            self.assertTrue(actual["meetsConstraints"])

    def test_archived_call_supplies_a_quantile_bound_without_reconstructed_buckets(
        self,
    ):
        folder = SNAPSHOT.parent / "examples"
        inputs = [
            json.loads((folder / name).read_bytes())
            for name in ("pm-002-planning.json", "retail-case.json", "event-tree.json")
        ]
        edition, case, tree = inputs
        result = plan_edition(edition, "1d", case, tree)
        hold = result["alternatives"]["hold"]
        self.assertGreater(hold["exitPriceForGoal"], 168)
        self.assertEqual(hold["issueTimeProbabilityBoundsForPriceThreshold"], [0, 0.1])
        self.assertEqual(result["alternatives"]["largestWithinBudget"]["shares"], 0.123)

    def test_catalyst_tree(self):
        edition, case = fixture_edition(), account()

        def node(event, review, branches):
            return {
                "event": event,
                "reviewAt": review,
                "asOf": case["referenceAt"],
                "source": "synthetic",
                "branches": branches,
            }

        def leaf(condition, p, price):
            return {
                "when": condition,
                "p": p,
                "terminalPrice": price,
                "response": "Reassess funding.",
            }

        tree = node(
            "guidance",
            "2026-11-26T18:00Z",
            [
                leaf("raised", 0.6, 180),
                {
                    "when": "cut",
                    "p": 0.4,
                    "next": node(
                        "order",
                        "2026-11-30T18:00Z",
                        [leaf("approved", 0.25, 150), leaf("blocked", 0.75, 80)],
                    ),
                },
            ],
        )
        out = plan_edition(edition, "1w", case, tree)
        self.assertEqual(
            [v["subjectiveProbability"] for v in out["analystEventPaths"]],
            [0.6, 0.1, 0.3],
        )
        hold = out["alternatives"]["hold"]["eventTree"]
        self.assertAlmostEqual(hold["chanceOfDollarGoal"], 0.6)
        self.assertAlmostEqual(
            hold["meanNetDollars"],
            sum(v * p for v, p in zip(hold["netDollarsByPath"], [0.6, 0.1, 0.3])),
        )
        self.assertLess(out["alternatives"]["largestWithinBudget"]["shares"], 0.1)
        tree["branches"][0]["p"] = 0.55
        with self.assertRaises(ValueError):
            plan_edition(edition, "1w", case, tree)

    def test_shadow_pairing_and_book_boundaries(self):
        original = fixture_edition()
        # Freeze the model's acquisition time before this hypothetical issue.
        market = copy.copy(self.market)
        market.retrieved = "2026-11-25T06:00:00Z"
        paired = shadow_edition(market, original, {"1w": 4})
        self.assertEqual(
            shadow_edition(market, original)["horizons"]["1w"]["sessions"], 4
        )
        holiday = copy.deepcopy(original)
        holiday["horizons"]["1w"]["targetClose"] = "2026-11-26T21:00Z"
        with self.assertRaisesRegex(ValueError, "regular-close"):
            shadow_edition(market, holiday)
        holiday["horizons"]["1w"]["targetClose"] = "2026-11-27T21:00Z"
        with self.assertRaisesRegex(ValueError, "regular-close"):
            shadow_edition(market, holiday)
        holiday["horizons"]["1w"]["targetClose"] = "2026-11-27T18:00Z"
        self.assertEqual(
            shadow_edition(market, holiday)["horizons"]["1w"]["sessions"], 2
        )
        self.assertEqual(paired["horizons"]["1w"]["cutsPct"], [-9, -3, 3, 9])
        self.assertEqual(
            sum(Decimal(str(p)) for p in paired["horizons"]["1w"]["probabilities"]),
            1,
        )
        with self.assertRaises(ValueError):
            shadow_edition(market, original, {"1w": 10})
        market.retrieved = "2026-11-25T09:00:00Z"
        with self.assertRaises(ValueError):
            shadow_edition(market, original, {"1w": 4})
        start = timestamp(original["issuedAt"])
        end = timestamp(original["horizons"]["1w"]["targetClose"])
        with tempfile.TemporaryDirectory() as temp:
            main, shadow = [Path(temp) / n for n in ("main.sqlite", "shadow.sqlite")]
            with closing(open_book(main, create=True)) as db:
                record(db, original, "issue", start)
                with self.assertRaises(ValueError):
                    record(db, paired, "issue", start)
                record(
                    db,
                    {"targetClose": end.isoformat(), "source": "fixture", "close": 156},
                    "resolve",
                    end,
                )
            # Test with a controlled wall clock, including on machines after the target.
            from unittest.mock import patch

            with patch(
                "atlas_desk.record",
                side_effect=lambda db, e, k: record(db, e, k, start),
            ):
                register_shadow(shadow, paired)
                register_shadow(shadow, paired)
                with self.assertRaises(ValueError):
                    register_shadow(main, paired)
            self.assertEqual(paired_scores(main, shadow)["byHorizon"]["1w"]["n"], 1)
            with self.assertRaises(ValueError):
                publication({}, shadow)

    def test_published_replay_is_reproducible(self):
        page = SNAPSHOT.parents[1] / "05-Website-stocks.wardenlog.org/src/research.json"
        published = json.loads(page.read_bytes())
        result = replay(self.market, self.market.index("2026-11-24"))
        self.assertEqual(result["snapshotSha256"], published["snapshotSha256"])
        for h, v in result["scores"].items():
            self.assertEqual(v["n"], 504 - int(h))
            self.assertAlmostEqual(
                v["assets"]["NVDA"]["challenger"]["rps"],
                published["scores"][h]["assets"]["NVDA"]["challenger"]["rps"],
            )
        for cost, policies in result["portfolios"].items():
            for name, v in policies.items():
                self.assertAlmostEqual(
                    v["endingDollars"],
                    published["portfolios"][cost][name]["endingDollars"],
                )
        self.assertFalse(result["retailPolicyCriterionMet"])
