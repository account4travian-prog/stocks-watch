"""T-013 joint conditional distributions, evaluated at a completed session."""

import json
from bisect import bisect_left
from datetime import date
from hashlib import sha256

import numpy as np
from atlas_market import SYMBOLS

WINDOW = 504
WARMUP = 63
HORIZONS = (1, 5, 21)
CUTS = np.array([-6.0, -2.0, 2.0, 6.0])


class Market:
    def __init__(self, path):
        raw = path.read_bytes()
        self.digest = sha256(raw).hexdigest()
        data = json.loads(raw)
        self.retrieved = data["retrievedAt"]
        if tuple(data["symbols"]) != SYMBOLS or data["fields"] != [
            "open",
            "close",
            "adjustedClose",
        ]:
            raise ValueError("unexpected snapshot schema")
        self.days = [r[0] for r in data["rows"]]
        if (
            not self.days
            or self.days != sorted(set(self.days))
            or self.days[-1] != data["through"]
            or any(date.fromisoformat(d).isoformat() != d for d in self.days)
        ):
            raise ValueError("expected unique ordered session dates ending on through")
        prices = np.array([r[1:] for r in data["rows"]], dtype=float)
        if (
            prices.shape != (len(self.days), 3, 3)
            or not np.isfinite(prices).all()
            or prices.min() <= 0
        ):
            raise ValueError("invalid open, close or adjusted close")
        self.open, self.close, self.adjusted = prices.transpose(2, 0, 1)
        self.adjusted_open = self.open * (self.adjusted / self.close)
        daily = np.diff(np.log(self.close), axis=0)
        variance = np.zeros_like(self.close)
        for i, change in enumerate(daily, start=1):
            variance[i] = 0.94 * variance[i - 1] + 0.06 * change**2
        self.vol = np.sqrt(variance)
        self.trend = np.zeros((len(prices), 2), dtype=bool)
        self.trend[WARMUP:] = self.close[WARMUP:, [0, 2]] > self.close[:-WARMUP, [0, 2]]

    def index(self, day):
        i = bisect_left(self.days, day)
        if i == len(self.days) or self.days[i] != day:
            raise ValueError(f"missing completed session {day}")
        return i

    def paths(self, i, h, *, executable=False):
        if h < 1:
            raise ValueError("expected a positive session horizon")
        # For a decision after session j, its next-open to next-rebalance-open
        # label matures one bar later than a close-to-close label.
        last = i - h - int(executable)
        first = last - WINDOW + 1
        if first < WARMUP or i >= len(self.days):
            raise ValueError("insufficient completed history for this date and horizon")
        starts = np.arange(first, last + 1)
        if executable:
            prices, entry = self.adjusted_open, starts + 1
        else:
            prices, entry = self.close, starts
        raw = prices[entry + h] / prices[entry] - 1
        matched = np.all(self.trend[starts] == self.trend[i], axis=1)
        weights = np.full(WINDOW, 1 / WINDOW)
        n = int(matched.sum())
        if n >= 50:
            weights = 0.5 * weights + 0.5 * matched / n
        scale = np.clip(self.vol[i] / np.maximum(self.vol[starts], 1e-10), 0.5, 2.0)
        conditioned = np.expm1(np.log1p(raw) * scale)
        return conditioned, weights, raw, n


def quantiles(values, weights, levels):
    order = np.argsort(values, kind="stable")
    cumulative = np.cumsum(weights[order])
    indices = np.minimum(np.searchsorted(cumulative, levels), len(order) - 1)
    return values[order][indices]


def distribution(values, weights, spot, cuts=CUTS):
    # Keep a million integer units shared by all buckets for exact JSON totals.
    labels = np.searchsorted(cuts, values * 100, side="right")
    mass = np.bincount(labels, weights=weights, minlength=5) * 1_000_000
    units = np.floor(mass).astype(int)
    remaining = 1_000_000 - int(units.sum())
    units[np.argsort(-(mass - units), kind="stable")[:remaining]] += 1
    up = round(weights[values > 0].sum() * 1_000_000)
    # Only rounding can put up outside the category-implied bounds.
    up = max(
        int(units[1:][cuts > 0].sum()),
        min(up, 1_000_000 - int(units[:-1][cuts <= 0].sum())),
    )
    band = spot * (1 + quantiles(values, weights, [0.1, 0.9]))
    return {
        "pUp": up / 1_000_000,
        "cutsPct": cuts.tolist(),
        "probabilities": (units / 1_000_000).tolist(),
        "band80": [round(float(v), 4) for v in band],
        "meanReturnPct": round(float(weights @ values) * 100, 4),
    }


def forecasts(market, i):
    result = {}
    for h in HORIZONS:
        paths, weights, _, matched = market.paths(i, h)
        result[str(h)] = {
            "matchingStarts": matched,
            "assets": {
                symbol: distribution(paths[:, j], weights, market.close[i, j])
                for j, symbol in enumerate(SYMBOLS)
            },
        }
    return result


def evaluate(market, end, length=504):
    start = end - length + 1
    by_horizon = {}
    for h in HORIZONS:
        records = []
        baseline = np.full(WINDOW, 1 / WINDOW)
        for i in range(start, end - h + 1):
            paths, weights, raw, _ = market.paths(i, h)
            actual = market.close[i + h] / market.close[i] - 1
            cutoff_events = actual[:, None] * 100 < CUTS
            models = []
            for moves, mass in [(paths, weights), (raw, baseline)]:
                cdf = np.einsum("n,nak->ak", mass, moves[:, :, None] * 100 < CUTS)
                rps = np.mean((cdf - cutoff_events) ** 2, axis=1)
                brier = (mass @ (moves > 0) - (actual > 0)) ** 2
                bounds = np.array(
                    [quantiles(moves[:, j], mass, [0.1, 0.9]) for j in range(3)]
                )
                lo, hi = bounds.T
                interval = (
                    hi
                    - lo
                    + 10 * np.maximum.reduce([lo - actual, actual - hi, np.zeros(3)])
                ) * 100
                models.append([rps, brier, (lo <= actual) & (actual <= hi), interval])
            records.append(models)
        results = np.asarray(records)
        if not len(records):
            raise ValueError("no matured outcomes in evaluation window")
        scores = results.mean(axis=0)
        paired = results[:, 1, 0, 2] - results[:, 0, 0, 2]
        # Paired moving-block bootstrap for correlated forecast errors. Fixed
        # 21-session blocks and seed keep the uncertainty diagnostic reproducible.
        rng = np.random.default_rng(13)
        block = min(21, len(paired))
        starts = rng.integers(0, len(paired), (1000, int(np.ceil(len(paired) / block))))
        indices = (starts[:, :, None] + np.arange(block)) % len(paired)
        gains = paired[indices.reshape(1000, -1)[:, : len(paired)]].mean(axis=1)
        by_horizon[str(h)] = {
            "n": len(records),
            "nonOverlapping": len(records[::h]),
            "nvdaPairedRpsGainCI95": np.quantile(gains, [0.025, 0.975]).tolist(),
            "assets": {
                symbol: {
                    name: dict(
                        zip(
                            ("rps", "brier", "coverage80", "intervalScorePct"),
                            scores[k, :, j].tolist(),
                        )
                    )
                    for k, name in enumerate(("challenger", "base"))
                }
                for j, symbol in enumerate(SYMBOLS)
            },
        }
    return by_horizon
