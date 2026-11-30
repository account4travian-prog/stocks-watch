"""Dated, aligned daily prices for the Atlas research desk."""

import json
import math
import os
import sys
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "05-Website-stocks.wardenlog.org"
sys.path.insert(0, str(SITE))
from fetch_data import fetch

SYMBOLS = ("SPY", "SOXX", "NVDA")
SNAPSHOT = Path(__file__).with_name("market-through-2026-11-24.json")


def session(ts):
    return datetime.fromtimestamp(ts, timezone.utc).date().isoformat()


def load_symbol(symbol, through):
    url = f"https://query2.finance.yahoo.com/v8/finance/chart/{symbol}?range=10y&interval=1d"
    result = fetch(url)["chart"]["result"][0]
    meta = result["meta"]
    if meta["symbol"] != symbol or meta["currency"] != "USD":
        raise ValueError(f"unexpected market data for {symbol}")
    now = datetime.now(timezone.utc)
    if through >= now.date().isoformat():
        end = meta["currentTradingPeriod"]["regular"]["end"]
        if through != session(end) or end > now.timestamp():
            raise ValueError("use a completed regular session")
    quote = result["indicators"]["quote"][0]
    adjusted = result["indicators"]["adjclose"][0]["adjclose"]
    rows = {}
    for t, op, close, adj in zip(
        result["timestamp"], quote["open"], quote["close"], adjusted, strict=True
    ):
        day = session(t)
        if day > through:
            continue
        if day in rows or any(
            type(v) not in (int, float) or not math.isfinite(v) or v <= 0
            for v in (op, close, adj)
        ):
            raise ValueError(f"invalid daily prices for {symbol} on {day}")
        rows[day] = [op, close, adj]
    if through not in rows:
        raise ValueError(f"{symbol} has no close for {through}")
    return rows, url


def refresh(path, through):
    date.fromisoformat(through)
    if path.exists():
        raise ValueError(f"snapshot already exists: {path}. Choose a new dated path.")
    records, sources = {}, {}
    for symbol in SYMBOLS:
        records[symbol], sources[symbol] = load_symbol(symbol, through)
    start = max(min(rows) for rows in records.values())
    days = sorted(d for d in records["SPY"] if d >= start)
    for symbol, rows in records.items():
        if set(days) != {d for d in rows if d >= start}:
            raise ValueError(f"unmatched trading sessions for {symbol}")
    bundle = {
        "symbols": SYMBOLS,
        "fields": ["open", "close", "adjustedClose"],
        "sources": sources,
        "retrievedAt": datetime.now(timezone.utc).isoformat(),
        "through": through,
        "rows": [[d, *[records[s][d] for s in SYMBOLS]] for d in days],
    }
    # Publish a fully written file without replacing an existing snapshot.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        tmp = Path(handle.name)
    try:
        tmp.write_text(json.dumps(bundle, separators=(",", ":")), encoding="utf-8")
        os.link(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)
    return {"snapshot": str(path), "through": through, "sessions": len(days)}
