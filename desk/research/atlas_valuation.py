"""Forward and reverse FCFF valuation for the formulation's expectations layer."""

import math


def valuation(case):
    """All money amounts in USD millions except the share price."""

    def number(value):
        if type(value) not in (int, float) or not math.isfinite(value):
            raise ValueError("valuation input must be a finite number")
        return float(value)

    if not all(
        isinstance(case.get(k), str) and case[k].strip()
        for k in ("symbol", "asOf", "source")
    ):
        raise ValueError("include the company, as-of date and input source")
    fcff, net, shares, quote, rate, terminal = (
        number(case[k])
        for k in (
            "annualFcffMillions",
            "netNonOperatingAssetsMillions",
            "dilutedSharesMillions",
            "price",
            "waccPct",
            "terminalGrowthPct",
        )
    )
    rate /= 100
    terminal /= 100
    years = case["years"]
    if (
        min(fcff, shares, quote, rate) <= 0
        or not -1 < terminal < rate
        or type(years) is not int
        or not 1 <= years <= 30
    ):
        raise ValueError(
            "expected positive FCFF, shares, price and WACC, terminal growth below WACC and 1–30 years"
        )
    if not case["scenarios"]:
        raise ValueError("include at least one explicit growth scenario")

    def value(growth, discount):
        pv = 0.0
        cashflow = fcff
        for year in range(1, years + 1):
            cashflow *= 1 + growth
            pv += cashflow / (1 + discount) ** year
        terminal_pv = (
            cashflow * (1 + terminal) / (discount - terminal) / (1 + discount) ** years
        )
        ev = pv + terminal_pv
        return max(0.0, (ev + net) / shares), terminal_pv / ev

    lower, upper = -0.99, 5.0
    implied = None
    if value(lower, rate)[0] <= quote <= value(upper, rate)[0]:
        for _ in range(80):
            mid = (lower + upper) / 2
            if value(mid, rate)[0] < quote:
                lower = mid
            else:
                upper = mid
        implied = (lower + upper) * 50
    scenarios = {}
    for label, spec in case["scenarios"].items():
        growth = number(spec["annualFcffGrowthPct"]) / 100
        if (
            not -1 < growth <= 5
            or not isinstance(spec["assumption"], str)
            or not spec["assumption"].strip()
        ):
            raise ValueError(
                "supply an explicit FCFF growth assumption between -100% (exclusive) and 500%"
            )
        fair, terminal_share = value(growth, rate)
        scenarios[label] = {
            "assumption": spec["assumption"],
            "annualFcffGrowthPct": growth * 100,
            "valuePerShare": fair,
            "valuationGapPct": 100 * (fair / quote - 1),
            "terminalShareOfEnterpriseValuePct": 100 * terminal_share,
            "valueIfWaccUpOnePoint": value(growth, rate + 0.01)[0],
            "valueIfWaccDownOnePoint": value(growth, rate - 0.01)[0]
            if rate - 0.01 > max(0.0, terminal)
            else None,
        }
    return {
        "symbol": case["symbol"],
        "asOf": case["asOf"],
        "source": case["source"],
        "inputAssumptions": case,
        "impliedAnnualFcffGrowthPct": implied,
        "searchBoundsGrowthPct": [-99, 500],
        "scenarios": scenarios,
        "interpretation": "Conditional present values under stated assumptions; no target-date price or probability.",
    }
