"""Reader-facing views of the same calculations Atlas receives as JSON."""

NAMES = {
    "cash": "Cash",
    "half_market": "50% SPY",
    "market": "100% SPY",
    "half_sector": "50% SOXX",
    "quarter_nvda": "25% NVDA",
    "market_and_nvda": "50% SPY + 25% NVDA",
    "hold": "Hold current shares",
    "largestWithinBudget": "Largest position within budget",
}


def dollars(value):
    return f"-${abs(value):,.2f}" if value < 0 else f"${value:,.2f}"


def cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def plan_memo(report):
    case, options = report["case"], report["alternatives"]
    held = options["hold"]
    size = options.get("largestWithinBudget")
    band = report["issueBand80"]
    lines = [
        "# Atlas decision brief",
        "",
        f"{report['forecastId']} · {report['horizon']} · target {report['targetClose']}",
        "",
        (
            f"At the {case['referenceKind']} reference of {dollars(case['referencePrice'])}, "
            f"the {dollars(case['equity'])} example account holds {case['shares']:.3f} NVDA shares. "
            f"The investor's gain objective is {dollars(case['gainGoal'])} and the scenario loss budget is {dollars(case['lossBudget'])}."
        ),
        "",
    ]
    if size:
        lines.append(
            f"The largest position that meets the supplied limits is **{size['shares']:.3f} shares**. "
            f"Holding the current position {'passes' if held['meetsConstraints'] else 'breaches'} those limits."
        )
    else:
        lines.append(
            "No position satisfies all the supplied constraints at this reference price."
        )
    if held["exitPriceForGoal"] is not None:
        low, high = held["issueTimeProbabilityBoundsForPriceThreshold"]
        lines += [
            "",
            (
                f"Holding would require an exit of {dollars(held['exitPriceForGoal'])} to meet the goal. "
                f"The issued distribution bounds the probability of reaching that terminal price between "
                f"{low:.1%} and {high:.1%}. The issue-time up probability was {report['issuePUp']:.1%}, "
                f"with a central 80% band of {dollars(band[0])} to {dollars(band[1])}."
            ),
        ]
    lines += [
        "",
        "| Choice | Shares | Cash after trade | P&L at stress | P&L at zero | Fits limits |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for name, p in options.items():
        lines.append(
            f"| {NAMES[name]} | {p['shares']:.3f} | {dollars(p['cashAfterRebalance'])} | "
            f"{dollars(p['netPnLAtStress'])} | {dollars(p['netPnLAtZero'])} | {'Yes' if p['meetsConstraints'] else 'No'} |"
        )
    lines += [
        "",
        f"Stress price {dollars(report['stressPrice'])}. Entry and exit use {case['costBps']} basis points per side.",
    ]
    paths = report["analystEventPaths"]
    if paths:
        payoffs = held["eventTree"]["netDollarsByPath"]
        worst = min(range(len(paths)), key=payoffs.__getitem__)
        condition = paths[worst]["conditions"][-1]["when"]
        if payoffs[worst] < -case["lossBudget"]:
            lines.insert(
                5,
                f"The assumed “{condition}” outcome would cost the existing holder "
                f"{dollars(-payoffs[worst])}, above the {dollars(case['lossBudget'])} budget.\n",
            )
        lines += [
            "",
            "## Catalyst decisions",
            "",
            "These branch probabilities are analyst assumptions.",
            "",
            "| Observable path | Joint probability | Terminal price | Hold P&L | Response |",
            "|---|---:|---:|---:|---|",
        ]
        for path, pnl in zip(paths, held["eventTree"]["netDollarsByPath"], strict=True):
            condition = " → ".join(cell(b["when"]) for b in path["conditions"])
            lines.append(
                f"| {condition} | {path['subjectiveProbability']:.1%} | {dollars(path['terminalPrice'])} | "
                f"{dollars(pnl)} | {cell(path['response'])} |"
            )
        first = paths[0]["conditions"][0]
        lines += [
            "",
            f"First review at {first['reviewAt']} for {first['event']}. Basis: {first['source']}",
        ]
    lines += [
        "",
        f"Issue source: {report['issueSource']}",
        f"Reference source: {case['referenceSource']}",
        "",
        *report["assumptions"],
    ]
    return "\n".join(lines)


def research_memo(report, evidence):
    p = report["paperPlan"]
    lines = [
        "# Atlas market research brief",
        "",
        f"Completed-session data through {report['asOf']}. Experimental forecasts use a frozen snapshot captured {report['retrievedAt']}.",
        "",
        "| Five-session forecast | Probability up | Central 80% price band |",
        "|---|---:|---:|",
    ]
    for symbol, f in report["forecastByTradingSessions"]["5"]["assets"].items():
        lo, hi = f["band80"]
        lines.append(f"| {symbol} | {f['pUp']:.1%} | {dollars(lo)} to {dollars(hi)} |")
    target = report.get("scheduledTargetCloses", {}).get("5")
    if target:
        lines.extend(["", f"Scheduled five-session closing observation: {target}."])
    selected = NAMES.get(p["selected"], "No feasible choice")
    lines += [
        "",
        "## Paper choices",
        "",
        (
            f"For {dollars(p['equity'])} of equity and a {dollars(p['lossBudgetDollars'])} "
            f"scenario loss budget, the experimental rule selects **{selected}**. "
            f"Trades are modeled from the next open with {p['oneWayCostBps']:g} basis points of one-way costs."
        ),
        "",
        "| Choice | Mean net P&L | Average P&L in worst 10% | Worst named shock | Fits limits |",
        "|---|---:|---:|---:|---|",
    ]
    for choice in p["alternatives"]:
        lines.append(
            f"| {NAMES[choice['name']]} | {dollars(choice['meanNetDollars'])} | "
            f"{dollars(choice['worstDecileMeanDollars'])} | {dollars(min(choice['stressDollars'].values()))} | "
            f"{'Yes' if choice['withinBudget'] else 'No'} |"
        )
    lines += ["", "## What moves together", ""]
    for name, branch in p["conditionalOutcomes"].items():
        if branch["paths"]:
            lines.append(
                f"- With {name}, the weighted mean NVDA move is {branch['meanNvdaPct']:+.2f}% "
                f"across {branch['paths']} matching simulated paths."
            )
    if evidence and evidence["through"] <= report["asOf"]:
        portfolios = evidence["portfolios"]["10"]
        lines += [
            "",
            "## Historical evidence",
            "",
            (
                f"In the frozen replay through {evidence['through']}, the five-session NVDA distribution score "
                f"improved {evidence['primaryRpsImprovementPct']:.2f}% against the 2% research floor. "
                f"The rule ended at {dollars(portfolios['atlas']['endingDollars'])} per $100, versus "
                f"{dollars(portfolios['half_SPY']['endingDollars'])} for a fixed half-SPY allocation and "
                f"{dollars(portfolios['SPY']['endingDollars'])} for holding SPY. "
                "The replay is retrospective. These probabilities have no established prospective edge."
            ),
        ]
    return "\n".join(lines)
