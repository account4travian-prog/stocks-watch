"""Check eligibility of one standard, 100-share long option in Account B."""
import argparse
import json
from decimal import Decimal, InvalidOperation


def check_form(equity, cash, bid, ask):
    if not all(v.is_finite() and v >= 0 for v in (equity, cash, bid, ask)):
        raise ValueError("expected finite nonnegative dollar amounts")
    if equity == 0 or ask == 0 or ask < bid:
        raise ValueError("expected positive equity and a valid bid/ask")
    mid = (bid + ask) / 2
    premium = mid * 100
    costs = (ask - mid) * 100 + Decimal("0.65")
    total = premium + costs
    limit = equity * Decimal("0.70")
    reasons = []
    if total > limit:
        reasons.append("above 70% of equity")
    if total > cash:
        reasons.append("insufficient cash")
    return dict(eligible=not reasons, premium=premium, entryCosts=costs,
                allIn=total, equityLimit=limit, reasons=reasons)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("equity", "cash", "bid", "ask"):
        parser.add_argument("--" + field, required=True)
    try:
        args = parser.parse_args()
        result = check_form(*(Decimal(v) for v in (args.equity, args.cash, args.bid, args.ask)))
        print(json.dumps(result, default=str))
        raise SystemExit(0 if result["eligible"] else 1)
    except (InvalidOperation, ValueError) as exc:
        parser.error(str(exc))
