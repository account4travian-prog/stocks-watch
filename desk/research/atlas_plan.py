"""Translate an issued NVDA forecast into auditable cash/share payoff scenarios."""

from decimal import ROUND_FLOOR, Decimal

import atlas_market  # noqa: F401 -- registers the existing website modules
from forecast_book import number, require_text, timestamp, validate, vector


def event_paths(tree, reference, target):
    """Expand analyst-authored conditional branches without assuming independence."""
    leaves = []

    def visit(node, prefix, probability, earliest):
        title = node["event"]
        review = timestamp(node["reviewAt"])
        if (
            not isinstance(title, str)
            or not title.strip()
            or not isinstance(node["source"], str)
            or not node["source"].strip()
            or timestamp(node["asOf"]) > reference
            or not earliest < review <= target
            or len(prefix) >= 8
        ):
            raise ValueError("invalid event source, as-of time, depth or review window")
        branches = node["branches"]
        if len(branches) < 2 or len({b["when"] for b in branches}) != len(branches):
            raise ValueError("each event needs distinct alternative branches")
        probabilities = [Decimal(str(b["p"])) for b in branches]
        if (
            any(not p.is_finite() or p <= 0 for p in probabilities)
            or sum(probabilities) != 1
        ):
            raise ValueError(
                "conditional probabilities must be positive and sum to one at each event"
            )
        for branch, p in zip(branches, probabilities):
            if not isinstance(branch["when"], str) or not branch["when"].strip():
                raise ValueError("a branch needs an observable condition")
            path = prefix + [
                {
                    "event": title,
                    "when": branch["when"],
                    "reviewAt": node["reviewAt"],
                    "source": node["source"],
                    "asOf": node["asOf"],
                    "conditionalProbability": float(p),
                }
            ]
            if ("next" in branch) == ("terminalPrice" in branch):
                raise ValueError("supply either a next event or a terminal price")
            if "next" in branch:
                visit(branch["next"], path, probability * p, review)
            else:
                price = Decimal(str(branch["terminalPrice"]))
                if (
                    not price.is_finite()
                    or price < 0
                    or not isinstance(branch.get("response"), str)
                    or not branch["response"].strip()
                    or len(leaves) >= 256
                ):
                    raise ValueError("invalid terminal price, response or tree size")
                leaves.append((path, probability * p, price, branch["response"]))

    visit(tree, [], Decimal(1), reference)
    return leaves


def plan_edition(edition, horizon, account, tree=None):
    leg = edition["horizons"][horizon]
    partial = edition.get("recordType") == "historical-partial"
    if partial:
        require_text(edition, ("source", "id", "trial", "issuedAt", "spotAt"))
        lower, upper = vector(leg["band80"], 2, "band80")
        if (
            not 0 <= number(leg["pUp"], "pUp") <= 1
            or not 0 <= lower <= upper
            or number(edition["spot"], "spot") <= 0
            or "probabilities" in leg
            or "cutsPct" in leg
            or timestamp(edition["spotAt"]) > timestamp(edition["issuedAt"])
        ):
            raise ValueError("invalid partial historical record")
    else:
        validate(edition)

    def value(key):
        n = Decimal(str(account[key]))
        if not n.is_finite():
            raise ValueError(f"{key} must be finite")
        return n

    equity, held, ref = (value(k) for k in ("equity", "shares", "referencePrice"))
    budget, goal, shock, cap, cost = (
        value(k)
        for k in ("lossBudget", "gainGoal", "stressDropPct", "maxStockPct", "costBps")
    )
    lot = Decimal(".001")
    if not (
        equity > 0
        and ref > 0
        and held >= 0
        and held % lot == 0
        and held * ref <= equity
        and 0 <= budget <= equity
        and goal >= 0
        and 0 < shock <= 100
        and 0 <= cap <= 100
        and 0 <= cost < 10000
    ):
        raise ValueError("invalid balances, risk constraints or execution costs")
    cost /= 10000
    quote_time = timestamp(account["referenceAt"])
    if not timestamp(edition["issuedAt"]) <= quote_time < timestamp(leg["targetClose"]):
        raise ValueError("reference must be timestamped between issue and target")
    if (
        account["referenceKind"] not in ("hypothetical", "observed")
        or not isinstance(account["referenceSource"], str)
        or not account["referenceSource"].strip()
    ):
        raise ValueError(
            "label the reference as hypothetical or observed and supply its source"
        )
    if type(account["allowAdds"]) is not bool:
        raise ValueError("allowAdds must reflect the reviewed risk overlay")
    low, high = (Decimal(str(v)) for v in leg["band80"])
    stress = ref * (1 - shock / 100)
    paths = (
        event_paths(tree, quote_time, timestamp(leg["targetClose"]))
        if tree is not None
        else []
    )
    floor = min([stress, low] + [leaf[2] for leaf in paths])
    spot = Decimal(str(edition["spot"]))
    cuts = [spot * (1 + Decimal(str(p)) / 100) for p in leg.get("cutsPct", [])]
    probs = [Decimal(str(p)) for p in leg.get("probabilities", [])]

    def fee(q):
        return abs(held - q) * ref * cost

    def pnl(q, exit_price):
        return q * (exit_price * (1 - cost) - ref) - fee(q)

    def admissible(q):
        return (
            q * ref + fee(q) <= equity
            and q * ref <= equity * cap / 100
            and (account["allowAdds"] or q <= held)
            and pnl(q, floor) >= -budget
        )

    # With a positive adverse shock the worst modeled loss increases with shares,
    # including below the current holding where a smaller sale saves costs.
    left, right = 0, int(equity / ref / lot)
    while left < right:
        mid = (left + right + 1) // 2
        if admissible(mid * lot):
            left = mid
        else:
            right = mid - 1
    largest = left * lot
    if largest != held and abs(largest - held) * ref < 1:
        largest = (
            held
            if largest > held
            else ((held - 1 / ref) / lot).to_integral_value(rounding=ROUND_FLOOR) * lot
        )

    def assess(q):
        rebalance = abs(q - held) * ref
        executable = rebalance == 0 or rebalance >= 1
        target = (ref + (goal + fee(q)) / q) / (1 - cost) if q else None
        if target is None:
            chances = [int(-fee(q) >= goal)] * 2
        else:
            # Intervals are left-inclusive and right-exclusive, with price >= 0.
            lower = sum(
                (p for edge, p in zip([Decimal(0), *cuts], probs) if edge >= target),
                Decimal(0),
            )
            upper = 1 - sum(
                (p for edge, p in zip(cuts, probs) if edge <= target), Decimal(0)
            )
            up = Decimal(str(leg["pUp"]))
            if target <= spot:
                lower = max(lower, up)
            if target > spot:
                upper = min(upper, up)
            # The formulation defines the central band as P10 to P90. Respect
            # point masses by distinguishing a threshold at a quantile from one above it.
            lower = max(
                lower,
                Decimal(".9")
                if target <= low
                else Decimal(".1")
                if target <= high
                else 0,
            )
            upper = min(
                upper,
                Decimal(".1")
                if target > high
                else Decimal(".9")
                if target > low
                else 1,
            )
            if lower > upper:
                raise ValueError(
                    "issued probabilities and quantiles disagree at the goal price"
                )
            chances = [float(lower), float(upper)]
        result = {
            "shares": float(q),
            "tradeShares": float(q - held),
            "referenceTradeDollars": float(rebalance),
            "cashAfterRebalance": float(equity - ref * q - fee(q)),
            "entryCost": float(fee(q)),
            "meetsConstraints": bool(admissible(q) and executable),
            "meetsTradeMinimum": executable,
            "netPnLAtBandEndpoints": [float(pnl(q, v)) for v in (low, high)],
            "netPnLAtStress": float(pnl(q, stress)),
            "netPnLAtZero": float(pnl(q, 0)),
            "exitPriceForGoal": float(target) if target is not None else None,
            "issueTimeProbabilityBoundsForPriceThreshold": chances,
        }
        if paths:
            payouts = [pnl(q, leaf[2]) for leaf in paths]
            result["eventTree"] = {
                "meanNetDollars": float(
                    sum(leaf[1] * v for leaf, v in zip(paths, payouts))
                ),
                "chanceOfDollarGoal": float(
                    sum(leaf[1] for leaf, v in zip(paths, payouts) if v >= goal)
                ),
                "netDollarsByPath": [float(v) for v in payouts],
            }
        return result

    candidates = {"hold": assess(held), "cash": assess(Decimal(0))}
    if (
        largest >= 0
        and admissible(largest)
        and (largest == held or abs(largest - held) * ref >= 1)
    ):
        candidates["largestWithinBudget"] = assess(largest)
    return {
        "forecastId": edition["id"],
        "trial": edition["trial"],
        "horizon": horizon,
        "targetClose": leg["targetClose"],
        "probabilityEvidence": "Issue direction and central band; historical buckets missing"
        if partial
        else "Registered directional and bucket probabilities",
        "case": account,
        "issueSpot": float(spot),
        "issuedAt": edition["issuedAt"],
        "issueSource": edition["source"],
        "issuePUp": leg["pUp"],
        "issueBand80": leg["band80"],
        "stressPrice": float(stress),
        "alternatives": candidates,
        "analystEventPaths": [
            {
                "conditions": path,
                "subjectiveProbability": float(p),
                "terminalPrice": float(price),
                "response": response,
            }
            for path, p, price, response in paths
        ],
        "assumptions": [
            "One hypothetical rebalance at the reference and sale at the target.",
            "The dollar goal is measured from reference equity. Both sides incur the stated cost.",
            "Probability bounds use the distribution known at issue. A later quote can change the odds.",
            "The stress budget covers specified scenarios. The zero-price column shows a larger possible loss.",
        ],
    }
