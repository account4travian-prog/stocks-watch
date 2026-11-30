"""T-014 paper portfolios and counterfactuals for an unlevered retail account."""

import math

import numpy as np
from atlas_forecast import quantiles
from atlas_market import SYMBOLS

POLICIES = {
    "cash": [0, 0, 0],
    "half_market": [0.5, 0, 0],
    "market": [1, 0, 0],
    "half_sector": [0, 0.5, 0],
    "quarter_nvda": [0, 0, 0.25],
    "market_and_nvda": [0.5, 0, 0.25],
}
STRESS = {"market and chip selloff": [-0.08, -0.12, -0.20]}


def worst_decile(returns, masses):
    order = np.argsort(returns)
    weights = masses[order]
    before = np.r_[0, np.cumsum(weights)[:-1]]
    used = np.minimum(weights, np.maximum(0.1 - before, 0))
    return float(returns[order] @ used) / 0.1


def decision(
    market,
    i,
    equity,
    holdings,
    risk=0.05,
    cost=0.001,
    stresses=None,
    nvda_cap=1,
    goal=None,
):
    if not (
        math.isfinite(equity)
        and equity > 0
        and 0 <= risk <= 1
        and 0 <= cost < 1
        and 0 <= nvda_cap <= 1
    ):
        raise ValueError("invalid equity, risk budget, costs or NVDA allocation cap")
    if goal is not None and (not math.isfinite(goal) or goal < 0):
        raise ValueError("target gain must be a finite nonnegative dollar amount")
    holdings = np.asarray(holdings, dtype=float)
    if (
        holdings.shape != (3,)
        or not np.isfinite(holdings).all()
        or np.any(holdings < 0)
        or holdings.sum() > equity + 1e-8
    ):
        raise ValueError("positions must be nonnegative and covered by equity")
    current = holdings / equity
    scenarios, masses, _, matched = market.paths(i, 5, executable=True)
    stresses = STRESS if stresses is None else stresses
    if not stresses:
        raise ValueError("include at least one named stress scenario")
    for shock in stresses.values():
        v = np.asarray(shock, dtype=float)
        if v.shape != (3,) or not np.isfinite(v).all() or np.any(v < -1):
            raise ValueError("stress shocks require three finite simple returns >= -1")
    plans = []

    def assess(label, target):
        target = np.asarray(target)
        turnover = float(np.abs(target - current).sum())
        fee = turnover * cost
        returns = scenarios @ target - fee
        stress = {k: equity * (float(target @ v) - fee) for k, v in stresses.items()}
        tail = equity * worst_decile(returns, masses)
        worst = min(tail, *stress.values())
        return {
            "name": label,
            "weights": dict(zip(SYMBOLS, target.tolist())),
            "meanNetDollars": float(masses @ returns) * equity,
            "lossProbability": float(masses[returns < 0].sum()),
            "p10p50p90Dollars": (
                equity * quantiles(returns, masses, [0.1, 0.5, 0.9])
            ).tolist(),
            "worstDecileMeanDollars": tail,
            "stressDollars": stress,
            "chanceOfTargetGain": float(masses[returns * equity >= goal].sum())
            if goal is not None
            else None,
            "nvdaOnlyDropToLossBudgetPct": (
                100 * max(0, risk - fee) / target[2]
                if target[2] > 0 and max(0, risk - fee) <= target[2]
                else None
            ),
            "modeledRebalanceCost": fee * equity,
            "withinBudget": bool(
                worst >= -risk * equity - 1e-9 and target[2] <= nvda_cap
            ),
        }

    for name, target in POLICIES.items():
        plans.append(assess(name, target))
    feasible = [p for p in plans if p["withinBudget"]]
    choice = (
        max(feasible, key=lambda p: p["meanNetDollars"])["name"] if feasible else None
    )
    conditional = {}
    for name, mask in {
        "market down at least 2%": scenarios[:, 0] <= -0.02,
        "chips trail market by at least 3 points": scenarios[:, 1] - scenarios[:, 0]
        <= -0.03,
    }.items():
        mass = float(masses[mask].sum())
        conditional[name] = {
            "paths": int(mask.sum()),
            "modelProbability": mass,
            "meanNvdaPct": float(masses[mask] @ scenarios[mask, 2] / mass) * 100
            if mass
            else None,
        }
    return {
        "asOf": market.days[i],
        "equity": equity,
        "lossBudgetDollars": risk * equity,
        "matchingStarts": matched,
        "holdingsDollars": dict(zip(SYMBOLS, holdings.tolist())),
        "goalDollars": goal,
        "oneWayCostBps": cost * 10000,
        "stressReturns": stresses,
        "selected": choice,
        "current": assess("current", current),
        "alternatives": plans,
        "conditionalOutcomes": conditional,
        "execution": "Hypothetical next regular open to the open five sessions later",
    }


def rebalance(cash, shares, prices, weights, cost):
    equity = cash + shares @ prices
    target = equity * np.asarray(weights) / prices
    shares = shares.copy()
    traded = 0.0
    # Sell first to free cash. Buy in fixed SPY, SOXX, NVDA order and round down.
    for selling in (True, False):
        for j, price in enumerate(prices):
            difference = target[j] - shares[j]
            if selling != (difference < 0):
                continue
            qty = abs(difference)
            if not selling:
                qty = min(qty, max(cash, 0) / (price * (1 + cost)))
            qty = math.floor(qty * 1000 + 1e-10) / 1000
            value = qty * price
            if value < 1:
                continue
            shares[j] += -qty if selling else qty
            cash += value * (1 - cost) if selling else -value * (1 + cost)
            traded += value
    return cash, shares, traded


def simulate(market, end, policy, cost, capital=100.0, length=504):
    start = end - length + 1
    # Each entry/exit pair spans five opens. All controls share these endpoints.
    finish = start + 1 + 5 * ((end - start - 1) // 5)
    cash, shares = capital, np.zeros(3)
    peak, drawdown, fees, turnover = capital, 0.0, 0.0, 0.0
    exposures, choices = [], {}
    adj_ratio = market.adjusted / market.close
    for day in range(start + 1, finish + 1):
        prior_equity = cash + shares @ market.close[day - 1]
        rebalance_day = day < finish and (day - start - 1) % 5 == 0
        if rebalance_day and policy == "atlas":
            outlook = decision(
                market, day - 1, prior_equity, shares * market.close[day - 1], cost=cost
            )
            name = outlook["selected"]
            if name is None:
                raise ValueError("no feasible portfolio at default test budget")
            target = POLICIES[name]
            choices[name] = choices.get(name, 0) + 1
        # Synthetic reinvestment from vendor total-return factors. Asset marks
        # use one common share basis across history; no future ratio in decisions.
        shares *= adj_ratio[day] / adj_ratio[day - 1]
        opening = cash + shares @ market.open[day]
        peak = max(peak, opening)
        drawdown = max(drawdown, 1 - opening / peak)
        if (policy in ("atlas", "half_SPY") and rebalance_day) or (
            policy != "atlas" and day == start + 1
        ):
            if policy != "atlas":
                target = {
                    "cash": [0, 0, 0],
                    "SPY": [1, 0, 0],
                    "NVDA": [0, 0, 1],
                    "half_SPY": [0.5, 0, 0],
                }[policy]
            cash, shares, traded = rebalance(
                cash, shares, market.open[day], target, cost
            )
            fees += traded * cost
            turnover += traded / capital
        if day < finish:
            closing = cash + shares @ market.close[day]
            peak = max(peak, closing)
            drawdown = max(drawdown, 1 - closing / peak)
            exposures.append(float(1 - cash / closing))
    return {
        "entry": market.days[start + 1],
        "lastOpen": market.days[finish],
        "endingDollars": float(opening),
        "maxDrawdownPct": float(drawdown * 100),
        "meanInvestedPct": float(np.mean(exposures) * 100),
        "modeledCostsDollars": float(fees),
        "turnoverVsStartingEquity": float(turnover),
        "choices": choices,
    }
