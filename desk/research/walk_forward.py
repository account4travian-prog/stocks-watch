"""Replay two directional benchmarks on the archive's NVDA daily closes."""
import json
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean


def replay(prices, sessions, window=252):
    # y[i] is known at the close of session i+h. At origin i the latest
    # training label is consequently y[i-h], even on a holiday-shortened week.
    y = [int(end > start) for start, end in zip(prices, prices[sessions:])]
    results = []
    for i in range(window + sessions - 1, len(y)):
        stop = i - sessions + 1
        base = mean(y[stop-window:stop])
        persistence = y[stop-1]
        results.append((y[i], (base-y[i])**2, (persistence-y[i])**2))
    if not results:
        raise ValueError("too few sessions for walk-forward evaluation")
    return dict(sessions=sessions, raw=len(results), nonOverlapping=len(results[::sessions]),
                upRate=mean(r[0] for r in results), brierBase=mean(r[1] for r in results),
                brierPersistence=mean(r[2] for r in results), brierHalf=0.25)


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "05-Website-stocks.wardenlog.org/src/history.json"
    bars = json.loads(path.read_text(encoding="utf-8"))
    if any(a[0] >= b[0] for a, b in zip(bars, bars[1:])) or any(b[4] <= 0 for b in bars):
        raise ValueError("expected chronological positive daily closes")
    prices = [b[4] for b in bars]
    date = lambda ts: datetime.fromtimestamp(ts, timezone.utc).date().isoformat()
    print(json.dumps(dict(first=date(bars[0][0]), last=date(bars[-1][0]),
                          benchmarks=[replay(prices, h) for h in (1, 5)]), indent=2))
