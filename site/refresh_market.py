#!/usr/bin/env python3
"""Refresh current market data for stocks.wardenlog.org and publish it
through POST /api/ingest (Release 1A — honest current journal).

Blocks published (contract fixed by the coordinator; the worker.js arm
implements the server side):

  snapshot, tape, peers, expMove:
      {data, fresh: {sourceObs (epoch s), delayClass,
                     quality: "ok" | "stale" | "unavailable"}}
  charts:
      {data: {hourly, history}, fresh: {...}} with
      sourceObs = last history bar timestamp.
  forecastMeta:
      [{id, issuedAt, spot,
        horizons: {"1d"|"1w"|"1m": {target "YYYY-MM-DD", band [lo, hi],
                                    status}}}]
  watchlist:
      {data: [per-symbol entries for AVGO/CRM/MDB/MRVL/SNOW with price,
              next earnings and implied move], fresh: {...}} — stored by
      the worker under its own key, same sourceObs keep rule.

The server stamps publishedAt and keeps (no-ops) any block whose
sourceObs is not strictly newer than the stored one, so replays never
advance source age. After POSTing, this script GETs /api/data and
verifies that each accepted block's sourceObs matches what was sent.

Token is read from ~/.config/stocks-ingest-token and never printed.
Run from ~/workspace/stocks-page. No cron is created by this script.
"""
import http.client
import json
import math
import socket
import sqlite3
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_data  # reuse fetch + conv; never edited by this arm

ET = ZoneInfo("America/New_York")
CT = ZoneInfo("America/Chicago")
BASE_URL = "https://stocks.wardenlog.org"
TOKEN_PATH = Path.home() / ".config" / "stocks-ingest-token"
GOAL = Path.home() / "workspace" / "goals" / "nvidia-stock-watch-twice-daily"
CALENDAR_PATH = GOAL / "hidden_files" / "desk-tools" / "research" / "us-equity-sessions.json"
BOOK_PATH = GOAL / "hidden_files" / "forecast-book" / "watch.sqlite"
BROWSER_UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")
def nasdaq_chain_url(symbol):
    return ("https://api.nasdaq.com/api/quote/" + symbol + "/option-chain"
            "?assetclass=stocks&limit=400")


NASDAQ_CHAIN_URL = nasdaq_chain_url("NVDA")
NASDAQ_EARNINGS_URL = "https://api.nasdaq.com/api/calendar/earnings?date="

WATCHLIST_SYMBOLS = ["AVGO", "CRM", "MDB", "MRVL", "SNOW"]
WATCHLIST_STATE_PATH = Path(__file__).resolve().parent / "watchlist_state.json"
WATCHLIST_CACHE_TTL = 20 * 3600
WATCHLIST_SCAN_DAYS = 130

TAPE_SYMBOLS = [("NVDA", "NVDA"), ("AMD", "AMD"), ("AVGO", "AVGO"),
                ("INTC", "INTC"), ("^GSPC", "S&P 500"), ("^IXIC", "Nasdaq"),
                ("^DJI", "Dow"), ("SOXX", "SOXX"), ("SMH", "SMH")]
PEER_SYMBOLS = [("NVDA", "NVDA"), ("AMD", "AMD"), ("AVGO", "AVGO"),
                ("INTC", "INTC"), ("MU", "MU"), ("DELL", "DELL"),
                ("SOXX", "SOXX"), ("SMH", "SMH"), ("QQQ", "QQQ"),
                ("^GSPC", "S&P")]
HORIZON_SESSIONS = {"1d": 1, "1w": 5, "1m": 21}

# Full network/transport exception family: any of these from a network
# call is a clean run failure, never an uncaught traceback. OSError
# covers URLError, ConnectionError, TimeoutError and socket.timeout,
# but they are listed explicitly for clarity; http.client.HTTPException
# (IncompleteRead, BadStatusLine, RemoteDisconnected, ...) is separate.
NETWORK_EXCEPTIONS = (http.client.HTTPException, urllib.error.URLError,
                      ConnectionError, TimeoutError, socket.timeout,
                      OSError)


# --------------------------------------------------------------------------
# Pure helpers (imported by test_freshness.py)
# --------------------------------------------------------------------------

def et_date(ts):
    """ET calendar date (YYYY-MM-DD) for an epoch-second timestamp."""
    return datetime.fromtimestamp(ts, ET).date().isoformat()


def parse_instant(value):
    """Epoch seconds for an ISO-8601 instant (accepts a trailing Z)."""
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.utcoffset() is None:
        raise ValueError("timestamp requires a UTC offset")
    return int(parsed.timestamp())


def session_close_epochs(calendar):
    """Sorted close epochs from a us-equity-sessions.json document."""
    return sorted(parse_instant(c) for c in calendar["closes"])


def session_dates(closes):
    """Set of ET session dates (YYYY-MM-DD) for close epochs."""
    return {et_date(c) for c in closes}


def latest_completed_session(now_ts, closes):
    """Epoch of the most recent session close at or before now_ts."""
    done = [c for c in closes if c <= now_ts]
    return done[-1] if done else None


def is_session_day(day, closes):
    """True when the ET date string `day` is a trading session."""
    return day in session_dates(closes)


def session_close_on(day, closes):
    """Close epoch for the ET session date `day`, or None."""
    for c in closes:
        if et_date(c) == day:
            return c
    return None


def is_session_open(now_ts, closes):
    """True when now_ts falls inside today's regular session.

    The calendar stores closes only, so the open is taken as 09:30 ET
    on the session date — enough to label intraday vs daily-close.
    """
    today = et_date(now_ts)
    close = session_close_on(today, closes)
    if close is None or now_ts >= close:
        return False
    open_ts = int(datetime.combine(date.fromisoformat(today),
                                   time(9, 30), tzinfo=ET).timestamp())
    return now_ts >= open_ts


def charts_delay_class(last_bar_ts, now_ts, closes):
    """'intraday' when the last bar is today's still-open session."""
    if et_date(last_bar_ts) == et_date(now_ts) and is_session_open(now_ts, closes):
        return "intraday"
    return "daily-close"


def detect_no_change(charts_last_bar_ts, closes, now_ts):
    """Cron-quiet condition from the contract: the charts' last bar is
    the latest completed session and today is not a session day."""
    latest = latest_completed_session(now_ts, closes)
    if latest is None:
        return False
    if et_date(charts_last_bar_ts) != et_date(latest):
        return False
    return not is_session_day(et_date(now_ts), closes)


def chg_pct(prev_close, close):
    """Percent change from the previous close to the latest close."""
    if not prev_close:
        raise ValueError("previous close must be non-zero")
    return round((close / prev_close - 1) * 100, 2)


def chg_fields(rows):
    """(price, chg, chgPct) from OHLCV rows' last two closes."""
    if len(rows) < 2:
        raise ValueError("need at least two bars to compute a change")
    prev, last = rows[-2][4], rows[-1][4]
    return last, round(last - prev, 2), chg_pct(prev, last)


def exp_move_bucket(days_to_expiry):
    """Horizon bucket for an expiry, or None when it maps to nothing."""
    if days_to_expiry < 0:
        return None
    if days_to_expiry <= 2:
        return "1D"
    if days_to_expiry <= 9:
        return "1W"
    if days_to_expiry <= 35:
        return "1M"
    return None


def make_block(data, source_obs, delay_class, quality="ok"):
    return {"data": data,
            "fresh": {"sourceObs": int(source_obs),
                      "delayClass": delay_class, "quality": quality}}


def block_is_newer(new_block, old_block):
    """Server keep rule: only a strictly newer sourceObs replaces."""
    if old_block is None:
        return True
    old_fresh = (old_block or {}).get("fresh") or {}
    if old_fresh.get("sourceObs") is None:
        return True
    return new_block["fresh"]["sourceObs"] > old_fresh["sourceObs"]


def blocks_to_publish(new_blocks, existing_market):
    """Names of blocks the server would accept (strictly newer)."""
    existing_market = existing_market or {}
    return [name for name, block in new_blocks.items()
            if block_is_newer(block, existing_market.get(name))]


def should_skip_publish(new_blocks, existing_market, closes, now_ts):
    """True when nothing is newer and the no-change condition holds."""
    if existing_market is None:
        return False
    if blocks_to_publish(new_blocks, existing_market):
        return False
    charts = new_blocks.get("charts")
    if charts is None:
        return False
    return detect_no_change(charts["fresh"]["sourceObs"], closes, now_ts)


def target_session_date(issue_day, horizon, closes):
    """Derive a horizon's target session date from the calendar:
    the Nth session strictly after the issue ET date (1d=1, 1w=5,
    1m=21 sessions). Returns None when the calendar cannot say."""
    n = HORIZON_SESSIONS.get(horizon)
    if n is None:
        return None
    future = [d for d in sorted(session_dates(closes)) if d > issue_day]
    if len(future) < n:
        return None
    return future[n - 1]


def build_forecast_meta(editions, close_targets, closes=None):
    """Contract forecastMeta array from raw forecast-book records.

    editions: parsed editions.data JSON objects. Each horizon stores
    targetClose (full ISO instant) and band80 in the book, so the
    contract target date is that instant's ET date and the band is
    band80 verbatim. close_targets: set of UTC-ISO target instants
    present in the closes table (a horizon is Resolved iff its
    targetClose normalizes into that set, mirroring
    forecast_book.report). Only when a horizon lacks targetClose is
    the target derived from the session calendar (issue date +
    horizon sessions); the book currently always stores it.
    """
    out = []
    for edition in editions:
        horizons = {}
        for name in sorted(edition.get("horizons") or {},
                           key=lambda h: ("1d", "1w", "1m", "earnings").index(h)
                           if h in ("1d", "1w", "1m", "earnings") else 99):
            leg = edition["horizons"][name]
            target_close = leg.get("targetClose")
            if target_close:
                target = et_date(parse_instant(target_close))
                status = ("Resolved"
                          if datetime.fromtimestamp(parse_instant(target_close),
                                                    timezone.utc).isoformat()
                          in close_targets else "Open")
            elif closes is not None and edition.get("issuedAt"):
                target = target_session_date(
                    et_date(parse_instant(edition["issuedAt"])), name, closes)
                status = "Open"
            else:
                continue
            if not isinstance(leg.get("band80"), (list, tuple)):
                continue  # malformed leg: omit it, never crash the run
            horizons[name] = {"target": target, "band": list(leg["band80"]),
                              "status": status}
        out.append({"id": edition["id"], "issuedAt": edition["issuedAt"],
                    "spot": edition["spot"], "horizons": horizons})
    return out


# --------------------------------------------------------------------------
# Fetching (impure; injectable for tests)
# --------------------------------------------------------------------------

def fetch_json(url):
    """GET JSON via curl, mirroring fetch_data.fetch's approach."""
    out = subprocess.run(["curl", "-fsSL", "-A", BROWSER_UA, url],
                         capture_output=True, text=True, timeout=60)
    if out.returncode != 0:
        raise RuntimeError("curl failed: " + out.stderr.strip())
    return json.loads(out.stdout)


def chart_url(symbol, range_, interval):
    return ("https://query2.finance.yahoo.com/v8/finance/chart/"
            + urllib.parse.quote(symbol, safe="")
            + f"?range={range_}&interval={interval}")


def conv_generic(d, symbol=None):
    """Yahoo chart JSON -> OHLCV rows, for any symbol (fetch_data.conv
    asserts NVDA, so non-NVDA symbols need this sibling). When the
    caller names the symbol, the payload's meta.symbol must match it:
    a payload for a different ticker must never be labelled as the
    requested one."""
    chart = (d or {}).get("chart") or {}
    if chart.get("error"):
        raise ValueError(f"yahoo chart error: {chart['error']}")
    results = chart.get("result")
    if not results:
        raise ValueError("yahoo chart result missing")
    r = results[0]
    if symbol is not None:
        meta_symbol = (r.get("meta") or {}).get("symbol")
        if meta_symbol is not None and meta_symbol != symbol:
            raise ValueError(
                f"yahoo chart symbol mismatch: got {meta_symbol}, "
                f"want {symbol}")
    ts = r["timestamp"]
    q = r["indicators"]["quote"][0]
    if any(len(q[k]) != len(ts) for k in ("open", "high", "low", "close", "volume")):
        raise ValueError("unequal quote column lengths")
    rows = []
    for i, t in enumerate(ts):
        c = q["close"][i]
        if c is None:
            continue
        o, h, l, v = (q[k][i] for k in ("open", "high", "low", "volume"))
        if (type(t) is not int or (rows and t <= rows[-1][0])
                or not all(type(n) in (float, int) and math.isfinite(n)
                           for n in (o, h, l, c))
                or not 0 < l <= min(o, c) <= max(o, c) <= h
                or type(v) is not int or v < 0):
            raise ValueError(f"invalid OHLCV bar at {t}")
        rows.append([t, round(o, 2), round(h, 2), round(l, 2), round(c, 2), v])
    if not rows:
        raise ValueError("no usable bars")
    # T2-F11: the last bar carries its observation time (Yahoo
    # meta.regularMarketTime = the session close), not its 09:30 ET
    # open stamp — every consumer below (snapshot/tape/peers
    # sourceObs, watchlist priceAsOf) reads rows[-1][0].
    rows[-1][0] = fetch_data.last_bar_obs(r.get("meta"), rows)
    return rows


def fetch_symbol_rows(symbol, fetch_json_fn):
    """Last 5 daily bars for one symbol (range=5d, interval=1d)."""
    return conv_generic(fetch_json_fn(chart_url(symbol, "5d", "1d")),
                          symbol=symbol)


def fetch_charts(fetch_json_fn):
    """(hourly, history) NVDA rows via fetch_data.fetch/conv semantics."""
    hourly = fetch_data.conv(fetch_json_fn(
        "https://query2.finance.yahoo.com/v8/finance/chart/NVDA?range=1mo&interval=60m"))
    history = fetch_data.conv(fetch_json_fn(
        "https://query2.finance.yahoo.com/v8/finance/chart/NVDA?range=10y&interval=1d"))
    # Same completeness guards as fetch_data.main: a truncated or
    # range-limited Yahoo response must fail the run loudly instead
    # of silently publishing a shrunken chart.
    if len(history) < 2000 or history[-1][0] - history[0][0] < 9 * 365 * 86400:
        raise ValueError("incomplete ten-year chart")
    if len({r[0] // 86400 for r in hourly}) < 5:
        raise ValueError("hourly feed cannot fill the five-session chart")
    return hourly, history


def ts_label(ts):
    """Human label for a session bar, e.g. 'Close · Tue Nov 24, 2026, 4:00 PM ET'.

    Daily Yahoo bars are stamped at the 09:30 ET open; the label names
    the session date and its scheduled close instead of the raw stamp.
    """
    day = datetime.fromtimestamp(ts, ET).strftime("%a %b %-d, %Y")
    return f"Close · {day} ET"


def build_snapshot(rows):
    """Snapshot in the SEED field shape, sourced from daily bars only.

    Fields the chart API cannot source honestly (after-hours, avgVol,
    mcapT, target, nextEarnings) are omitted, not carried over."""
    price, chg, pct = chg_fields(rows)
    last = rows[-1]
    return {"price": price, "chg": chg, "chgPct": pct,
            "open": last[1], "high": last[2], "low": last[3],
            "prevClose": rows[-2][4], "vol": last[5],
            "tsLabel": ts_label(last[0])}


def _pick(row, names):
    for name in names:
        if row.get(name) not in (None, ""):
            return row[name]
    return None


def _num(value):
    try:
        number = float(str(value).replace(",", ""))
    except (TypeError, ValueError):
        return None
    # "nan"/"inf" strings parse as floats but are placeholders, not
    # quotes: treat them as missing rather than poisoning the straddle.
    return number if math.isfinite(number) else None


def _parse_expiry_date(raw, year=None):
    """Parse a Nasdaq expiry string, or None when unparseable.

    Accepts full dates ("December 4, 2026", "Dec 4, 2026", ISO) and,
    when `year` is given, the year-less row form ("Dec 4")."""
    text = str(raw).strip()
    for fmt in ("%B %d, %Y", "%b %d, %Y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    try:
        return date.fromisoformat(text[:10])
    except ValueError:
        pass
    if year is not None:
        for fmt in ("%b %d", "%B %d"):
            try:
                return datetime.strptime(text, fmt).replace(year=year).date()
            except ValueError:
                continue
    return None


def _exp_move_core(payload, spot, today):
    """Shared chain parse: (bucket, pct, expiry date) or None."""
    status = (payload or {}).get("status") or {}
    if isinstance(status, dict) and status.get("rCode") not in (None, 200):
        return None  # HTTP-200 error body: unusable, never an empty chain
    data = (payload or {}).get("data") or {}
    rows = ((data.get("table") or {}).get("rows")
            or data.get("rows")
            or ((data.get("optionChainList") or {}).get("rows")))
    if not rows or not spot:
        return None
    groups = []
    current = None
    for row in rows:
        strike = _num(_pick(row, ("strike", "strikePrice")))
        if strike is None:
            # Group header row (real Nasdaq shape): a strike-less row
            # carrying a full-date string in expirygroup (or expiryDate)
            # opens a new group.
            expiry_raw = _pick(row, ("expirygroup", "expiryDate",
                                     "expiry", "expirationDate"))
            if expiry_raw:
                current = {"expiry": expiry_raw, "rows": []}
                groups.append(current)
            continue
        if current is None:
            # No group open: fall back to the row's own expiry (fixture
            # shape, where strike rows carry full dates). A strike row
            # must NOT open a new group merely because its short
            # expiryDate ("Dec 4") differs from the open group's full
            # string ("December 4, 2026").
            expiry_raw = _pick(row, ("expirygroup", "expiryDate",
                                     "expiry", "expirationDate"))
            if not expiry_raw:
                continue
            current = {"expiry": expiry_raw, "rows": []}
            groups.append(current)
        current["rows"].append((strike, row))
    parsed = []
    for group in groups:
        if not group["rows"]:
            continue
        expiry = _parse_expiry_date(group["expiry"]) if group["expiry"] else None
        if expiry is None:
            # A group whose expiry cannot be parsed is shape drift:
            # fail loud (chain unusable) instead of silently dropping
            # the group and pricing a later expiry as if nearest.
            return None
        for _strike, row in group["rows"]:
            row_raw = _pick(row, ("expiryDate", "expirygroup"))
            if row_raw:
                row_expiry = _parse_expiry_date(row_raw, year=expiry.year)
                if row_expiry is not None and row_expiry != expiry:
                    # Strike rows merged into the wrong expiry group:
                    # the group's quotes cannot be trusted.
                    return None
        parsed.append((expiry, group["rows"]))
    if not parsed:
        return None
    parsed.sort(key=lambda g: g[0])
    expiry, chain_rows = parsed[0]
    bucket = exp_move_bucket((expiry - today).days)
    if bucket is None:
        return None
    strikes = [s for s, _r in chain_rows]
    if not min(strikes) <= spot <= max(strikes):
        # Spot outside the group's strike range (e.g. the limit=400
        # truncation cut the group before the ATM strikes): the
        # "nearest" strike would be a far-away edge strike, not ATM.
        return None
    strike, row = min(chain_rows, key=lambda sr: abs(sr[0] - spot))
    legs = []
    for side in ("c", "p"):
        bid = _num(_pick(row, (f"{side}_Bid", f"{side}Bid", f"{side}_bid")))
        ask = _num(_pick(row, (f"{side}_Ask", f"{side}Ask", f"{side}_ask")))
        if bid is None or ask is None or bid <= 0 or ask <= 0 or bid > ask:
            return None  # crossed / stale / missing ATM quote
        legs.append((bid + ask) / 2)
    pct = round(sum(legs) / spot * 100, 2)
    return bucket, pct, expiry


def note_chain_truncation(payload, symbol):
    """Note string when Nasdaq's limit=400 cut the chain (T2-F10),
    else None. Consumption is unchanged — only the nearest expiry
    group is used and T2-F4 guards its completeness around the spot —
    but the truncation must be surfaced, not consumed silently."""
    data = (payload or {}).get("data") or {}
    total = data.get("totalRecord")
    if total is None:
        total = (data.get("table") or {}).get("totalRecord")
    rows = (data.get("table") or {}).get("rows")
    if isinstance(total, int) and isinstance(rows, list) \
            and total > len(rows):
        return (f"{symbol} option chain truncated by Nasdaq limit=400: "
                f"totalRecord {total} > {len(rows)} rows returned; "
                "nearest expiry group only is consumed")
    return None


def parse_exp_move(payload, spot, today):
    """ATM straddle expected move from a Nasdaq delayed chain payload.

    Returns [{h, pct}] with only the bucket the nearest expiry maps
    to, or None when the chain is unusable (no group, crossed or
    missing ATM quotes, expiry mapping to no bucket)."""
    core = _exp_move_core(payload, spot, today)
    if core is None:
        return None
    bucket, pct, _expiry = core
    return [{"h": bucket, "pct": pct}]


def parse_exp_move_detail(payload, spot, today):
    """Detail variant of parse_exp_move: (moves, expiry ISO date).

    moves is exactly parse_exp_move's return (or None); the expiry is
    the chosen expiry as a YYYY-MM-DD string (or None when unusable)."""
    core = _exp_move_core(payload, spot, today)
    if core is None:
        return None, None
    bucket, pct, expiry = core
    return [{"h": bucket, "pct": pct}], expiry.isoformat()


# --------------------------------------------------------------------------
# Watchlist (NVDA peers of interest; frozen ingest contract)
# --------------------------------------------------------------------------

def earnings_calendar_url(day_str):
    return NASDAQ_EARNINGS_URL + day_str


def map_earnings_time(value):
    """Nasdaq calendar time field -> "pre" | "post" | None.

    Live rows (probed 2026-11-29) carry values like "time-pre-market",
    "time-after-hours" and "time-not-supplied"."""
    if not isinstance(value, str):
        return None
    text = value.lower()
    if "pre" in text:
        return "pre"
    if "after" in text or "post" in text:
        return "post"
    return None


def load_watchlist_cache(state_path):
    try:
        data = json.loads(Path(state_path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def save_watchlist_cache(state_path, cache):
    # Atomic write (T2-F10): a crash mid-write must not corrupt the
    # cache — write a sibling tmp file, then rename it over the
    # target (same directory, so the rename is atomic).
    path = Path(state_path)
    tmp = path.with_name(path.name + ".tmp")
    try:
        tmp.write_text(json.dumps(cache, sort_keys=True),
                       encoding="utf-8")
        tmp.replace(path)
    finally:
        try:
            tmp.unlink()
        except OSError:
            pass


def earnings_rows(payload, day_str):
    """Validated rows of a Nasdaq earnings-calendar payload.

    Raises ValueError on shape drift — a non-dict payload, an
    HTTP-200 error body (status.rCode != 200, data null), a rows
    field that is neither a list nor null, or an asOf date that does
    not match the requested day — so the sweep aborts (and writes no
    cache) instead of reading an error/stale payload as an empty
    calendar day and caching a false no-match for 20h. A legitimately
    empty day (probed 2026-12-25) is rCode 200 with rows null."""
    if not isinstance(payload, dict):
        raise ValueError("earnings payload is not an object")
    status = payload.get("status")
    if isinstance(status, dict) and status.get("rCode") not in (None, 200):
        raise ValueError(f"earnings payload rCode {status.get('rCode')}")
    data = payload.get("data")
    if not isinstance(data, dict):
        raise ValueError("earnings payload has no data object")
    as_of = data.get("asOf")
    if as_of is not None:
        try:
            as_of_date = datetime.strptime(str(as_of).strip(),
                                           "%a, %b %d, %Y").date()
        except ValueError:
            raise ValueError(f"earnings asOf unparseable: {as_of!r}")
        if as_of_date.isoformat() != day_str:
            raise ValueError(
                f"earnings asOf {as_of_date} != requested day {day_str}")
    rows = data.get("rows")
    if rows is None:
        return []
    if not isinstance(rows, list):
        raise ValueError("earnings rows is not a list")
    return rows


def sweep_next_earnings(symbol, fetch_json_fn, closes, now_ts):
    """First earnings row for `symbol` over session dates from today
    (ET) through today+130 days. Returns (date, mapped time); both
    None when no row matches in the window. A fetch exception
    propagates: the caller treats it as an aborted sweep."""
    today = datetime.fromtimestamp(now_ts, ET).date()
    last_day = (today + timedelta(days=WATCHLIST_SCAN_DAYS)).isoformat()
    days = sorted(d for d in session_dates(closes)
                  if today.isoformat() <= d <= last_day)
    for day_str in days:
        payload = fetch_json_fn(earnings_calendar_url(day_str))
        for row in earnings_rows(payload, day_str):
            if isinstance(row, dict) and row.get("symbol") == symbol:
                return day_str, map_earnings_time(row.get("time"))
    return None, None


def get_next_earnings(symbol, fetch_json_fn, closes, now_ts, cache):
    """(nextEarnings, nextEarningsTime, earningsAsOf) with caching.

    Cache reuse: the cached date is >= today (ET) — or null, a
    completed no-match scan — and the scan is under 20h old; the
    original scannedAt is kept as earningsAsOf (honest age). A fetch
    exception aborts the sweep: earnings null, no cache write, and
    earningsAsOf None."""
    today_str = et_date(now_ts)
    cached = cache.get(symbol) if isinstance(cache, dict) else None
    if isinstance(cached, dict):
        scanned = cached.get("scannedAt")
        cached_date = cached.get("date")
        if (isinstance(scanned, (int, float))
                and now_ts - scanned < WATCHLIST_CACHE_TTL
                and (cached_date is None
                     or (isinstance(cached_date, str)
                         and cached_date >= today_str))):
            return cached_date, cached.get("time"), int(scanned)
    try:
        found_date, found_time = sweep_next_earnings(
            symbol, fetch_json_fn, closes, now_ts)
    except Exception:
        return None, None, None
    scanned_at = int(now_ts)
    cache[symbol] = {"date": found_date, "time": found_time,
                     "scannedAt": scanned_at}
    return found_date, found_time, scanned_at


def _unavailable_entry(symbol):
    return {"symbol": symbol, "price": None, "chgPct": None,
            "priceAsOf": None, "nextEarnings": None,
            "nextEarningsTime": None, "earningsAsOf": None,
            "impliedMove": None, "impliedAsOf": None,
            "quality": "unavailable"}


def collect_watchlist_block(fetch_json_fn, closes, now_ts, state_path=None):
    """Build the watchlist block, or None when no entry has any asOf.

    Never raises: per-symbol, per-piece degradation follows the
    tape/peers pattern. Price failure makes the whole entry
    unavailable; earnings or chain failure leaves those fields null
    and the entry partial."""
    state_path = state_path or WATCHLIST_STATE_PATH
    try:
        cache = load_watchlist_cache(state_path)
    except Exception:
        cache = {}
    cache_before = json.dumps(cache, sort_keys=True)
    entries = []
    for symbol in sorted(WATCHLIST_SYMBOLS):
        try:
            rows = fetch_symbol_rows(symbol, fetch_json_fn)
            price, _chg, pct = chg_fields(rows)
            price_as_of = rows[-1][0]
        except Exception:
            entries.append(_unavailable_entry(symbol))
            continue
        try:
            next_earn, next_time, earn_as_of = get_next_earnings(
                symbol, fetch_json_fn, closes, now_ts, cache)
        except Exception:
            next_earn, next_time, earn_as_of = None, None, None
        implied, implied_as_of = None, None
        try:
            chain = fetch_json_fn(nasdaq_chain_url(symbol))
            truncation = note_chain_truncation(chain, symbol)
            if truncation:
                print(f"refresh_market: {truncation}", file=sys.stderr)
            today = datetime.fromtimestamp(now_ts, ET).date()
            moves, expiry_iso = parse_exp_move_detail(chain, price, today)
            if moves:
                implied = {"pct": moves[0]["pct"], "expiry": expiry_iso,
                           "bucket": moves[0]["h"]}
                implied_as_of = int(now_ts)
        except Exception:
            implied, implied_as_of = None, None
        quality = ("ok" if next_earn is not None and implied is not None
                   else "partial")
        entries.append({
            "symbol": symbol, "price": price, "chgPct": pct,
            "priceAsOf": price_as_of, "nextEarnings": next_earn,
            "nextEarningsTime": next_time, "earningsAsOf": earn_as_of,
            "impliedMove": implied, "impliedAsOf": implied_as_of,
            "quality": quality})
    try:
        if json.dumps(cache, sort_keys=True) != cache_before:
            save_watchlist_cache(state_path, cache)
    except Exception:
        pass  # cache persistence must never fail the block
    as_ofs = [entry[key] for entry in entries
              for key in ("priceAsOf", "earningsAsOf", "impliedAsOf")
              if entry.get(key) is not None]
    if not as_ofs:
        return None
    block_quality = ("ok" if any(e["price"] is not None for e in entries)
                     else "unavailable")
    # Block freshness is the newest PRICE observation, never a fetch
    # time: earningsAsOf/impliedAsOf are scan/fetch times, and letting
    # them set sourceObs would re-stamp Friday's closing prices as
    # freshly observed on every weekend refresh (defeating the
    # server's keep rule and the page's stale badges). Entries that
    # carry any asOf always carry a priceAsOf (earnings/chain are
    # only fetched after a successful price fetch), so the fallback
    # is defensive only.
    price_as_ofs = [e["priceAsOf"] for e in entries
                    if e.get("priceAsOf") is not None]
    block_obs = max(price_as_ofs) if price_as_ofs else max(as_ofs)
    return make_block(entries, block_obs, "delayed", quality=block_quality)


# --------------------------------------------------------------------------
# Forecast book (read-only)
# --------------------------------------------------------------------------

def load_forecast_meta(book_path, closes=None):
    uri = Path(book_path).resolve().as_uri() + "?mode=ro"
    db = sqlite3.connect(uri, uri=True)
    try:
        editions = [json.loads(r[0]) for r in
                    db.execute("SELECT data FROM editions ORDER BY id")]
        close_targets = {r[0] for r in db.execute("SELECT target FROM closes")}
    finally:
        db.close()
    return build_forecast_meta(editions, close_targets, closes)


# --------------------------------------------------------------------------
# HTTP publish / verify (impure; injectable for tests)
# --------------------------------------------------------------------------

# Curl transport failures are in addition to the network family above:
# subprocess.TimeoutExpired / SubprocessError are not OSError subclasses.
_CURL_EXCEPTIONS = NETWORK_EXCEPTIONS + (subprocess.SubprocessError,)


def _curl_transport(method, url, headers=None, data=None, timeout=30):
    """Curl transport seam (modeled on fetch_data.fetch).

    Runs curl with -sS -w "\\n%{http_code}" (no -f, so HTTP error
    statuses come back as codes, not transport failures).
    Returns (status:int, body:bytes) for any HTTP response, or
    (None, None) on transport failure (non-zero exit, timeout,
    OSError / subprocess error).
    """
    cmd = ["curl", "-sS", "-w", "\n%{http_code}"]
    if headers:
        for name, value in headers.items():
            cmd.extend(["-H", f"{name}: {value}"])
    if method:
        cmd.extend(["-X", method])
    if data is not None:
        cmd.extend(["--data-binary", "@-"])
    cmd.append(url)
    try:
        out = subprocess.run(cmd, input=data, capture_output=True,
                             timeout=timeout)
    except (subprocess.TimeoutExpired, subprocess.SubprocessError,
            OSError):
        return None, None
    if out.returncode != 0:
        return None, None
    stdout = out.stdout or b""
    body, sep, code_str = stdout.rpartition(b"\n")
    if not sep:
        return None, None
    try:
        status = int(code_str.strip())
    except ValueError:
        return None, None
    return status, body


def _parse_http_result(status, raw):
    """Preserve the old urllib contract: HTTP error -> (code, None);
    success -> (status, parsed JSON body). Transport failure is
    handled by the caller as (None, None)."""
    if status is None:
        return None, None
    if status != 200:
        return status, None
    if not raw:
        return status, None
    try:
        return status, json.loads(raw)
    except ValueError:
        return status, None


def http_post_ingest(payload, token, base_url=BASE_URL):
    body = json.dumps(payload, sort_keys=True, allow_nan=False).encode()
    headers = {"Content-Type": "application/json",
               "Authorization": "Bearer " + token,
               "User-Agent": "Mozilla/5.0 (stocks-watch refresh)"}
    try:
        status, raw = _curl_transport(
            "POST", base_url + "/api/ingest",
            headers=headers, data=body, timeout=30)
    except _CURL_EXCEPTIONS:
        return None, None
    return _parse_http_result(status, raw)


def http_get_data(base_url=BASE_URL):
    headers = {"User-Agent": BROWSER_UA}
    try:
        status, raw = _curl_transport(
            "GET", base_url + "/api/data",
            headers=headers, timeout=30)
    except _CURL_EXCEPTIONS:
        return None, None
    return _parse_http_result(status, raw)


# --------------------------------------------------------------------------
# Orchestration
# --------------------------------------------------------------------------

def collect_market_blocks(fetch_json_fn, closes, now_ts):
    """Fetch every market block. Returns (blocks, failures).

    Snapshot and charts are critical: their failure raises. Tape,
    peers and expMove degrade instead of raising."""
    failures = {}
    blocks = {}

    hourly, history = fetch_charts(fetch_json_fn)
    source_obs = history[-1][0]
    blocks["charts"] = make_block(
        {"hourly": hourly, "history": history}, source_obs,
        charts_delay_class(source_obs, now_ts, closes))

    nvda_rows = fetch_symbol_rows("NVDA", fetch_json_fn)
    snapshot = build_snapshot(nvda_rows)
    snap_obs = nvda_rows[-1][0]
    blocks["snapshot"] = make_block(snapshot, snap_obs, "delayed-daily")

    for name, symbols, fmt_row in (
            ("tape", TAPE_SYMBOLS,
             lambda label, rows: [label, chg_fields(rows)[0], chg_fields(rows)[2]]),
            ("peers", PEER_SYMBOLS,
             lambda label, rows: [label, chg_fields(rows)[2]])):
        rows_out, obs, missing = [], None, []
        for symbol, label in symbols:
            try:
                srows = fetch_symbol_rows(symbol, fetch_json_fn)
                rows_out.append(fmt_row(label, srows))
                obs = srows[-1][0] if obs is None else max(obs, srows[-1][0])
            except Exception:
                missing.append(symbol)
        if missing:
            failures[name] = "symbols failed: " + ",".join(missing)
        if rows_out:
            blocks[name] = make_block(rows_out, obs, "delayed-daily")
        else:
            blocks[name] = make_block(None, snap_obs, "delayed-daily",
                                      quality="unavailable")

    try:
        chain = fetch_json_fn(NASDAQ_CHAIN_URL)
        truncation = note_chain_truncation(chain, "NVDA")
        if truncation:
            print(f"refresh_market: {truncation}", file=sys.stderr)
        today = datetime.fromtimestamp(now_ts, ET).date()
        exp = parse_exp_move(chain, snapshot["price"], today)
        if exp is None:
            raise ValueError("chain unusable at ATM")
        blocks["expMove"] = make_block(exp, snap_obs, "delayed")
    except Exception as exc:
        failures["expMove"] = str(exc)
        blocks["expMove"] = make_block(None, snap_obs, "delayed",
                                       quality="unavailable")
    return blocks, failures


def run(fetch_json_fn=None, post_fn=None, get_fn=None, token_path=None,
        calendar_path=None, book_path=None, now_ts=None, base_url=BASE_URL,
        watchlist_state_path=None):
    """Execute one refresh. Returns a process exit code."""
    fetch_json_fn = fetch_json_fn or fetch_json
    now_ts = int(now_ts if now_ts is not None
                 else datetime.now(timezone.utc).timestamp())
    try:
        calendar = json.loads(Path(calendar_path or CALENDAR_PATH)
                              .read_text(encoding="utf-8"))
        closes = session_close_epochs(calendar)
    except (OSError, ValueError, KeyError) as exc:
        print(f"refresh_market: cannot load session calendar: {exc}",
              file=sys.stderr)
        return 2

    token = None
    if post_fn is None:
        try:
            token = Path(token_path or TOKEN_PATH).read_text(
                encoding="utf-8").strip()
        except OSError:
            print("refresh_market: ingest token missing at "
                  f"{token_path or TOKEN_PATH}; cannot publish",
                  file=sys.stderr)
            return 2
        if not token:
            print("refresh_market: ingest token file is empty; cannot publish",
                  file=sys.stderr)
            return 2

    try:
        blocks, failures = collect_market_blocks(fetch_json_fn, closes, now_ts)
    except Exception as exc:
        print(f"refresh_market: critical fetch failed, nothing published: {exc}",
              file=sys.stderr)
        print(json.dumps({"ok": False, "accepted": [], "kept": [],
                          "verified": False}))
        return 1
    for name, why in failures.items():
        print(f"refresh_market: {name} degraded: {why}", file=sys.stderr)

    # Watchlist is non-critical: its failure never fails the run.
    watchlist_block = None
    try:
        watchlist_block = collect_watchlist_block(
            fetch_json_fn, closes, now_ts,
            state_path=watchlist_state_path or WATCHLIST_STATE_PATH)
    except Exception as exc:
        print(f"refresh_market: watchlist degraded: {exc}", file=sys.stderr)
        watchlist_block = None

    try:
        forecast_meta = load_forecast_meta(book_path or BOOK_PATH, closes)
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError) as exc:
        print(f"refresh_market: forecast book unreadable, "
              f"forecastMeta omitted: {exc}", file=sys.stderr)
        forecast_meta = None

    existing_market = None
    existing_watchlist = None
    try:
        if get_fn is not None:
            _get_status, data = get_fn()
        else:
            _get_status, data = http_get_data(base_url)
        if _get_status is None:
            print("refresh_market: failed to fetch /api/data "
                  "(network error); nothing published",
                  file=sys.stderr)
            print(json.dumps({"ok": False, "accepted": [], "kept": [],
                              "verified": False}))
            return 1
        if _get_status == 200 and data:
            existing_market = data.get("market")
            existing_watchlist = data.get("watchlist")
            if existing_watchlist is None and isinstance(existing_market, dict):
                # Tolerate harnesses that nest the block under market.
                existing_watchlist = existing_market.get("watchlist")
    except NETWORK_EXCEPTIONS as exc:
        print(f"refresh_market: failed to fetch /api/data "
              f"(network error: {exc}); nothing published",
              file=sys.stderr)
        print(json.dumps({"ok": False, "accepted": [], "kept": [],
                          "verified": False}))
        return 1

    watchlist_to_send = (watchlist_block is not None
                         and block_is_newer(watchlist_block,
                                            existing_watchlist))
    if (should_skip_publish(blocks, existing_market, closes, now_ts)
            and not watchlist_to_send):
        kept_names = sorted(blocks)
        if watchlist_block is not None:
            kept_names = sorted(kept_names + ["watchlist"])
        print(json.dumps({"ok": True, "accepted": [], "kept": kept_names,
                          "verified": True, "note": "no-change"}))
        return 0

    to_send = blocks_to_publish(blocks, existing_market)
    kept = sorted(set(blocks) - set(to_send))
    if watchlist_block is not None and not watchlist_to_send:
        kept = sorted(kept + ["watchlist"])
    payload = {name: blocks[name] for name in to_send}
    if watchlist_to_send:
        payload["watchlist"] = watchlist_block
    accepted_names = sorted(to_send + (["watchlist"] if watchlist_to_send
                                        else []))
    if forecast_meta is not None:
        payload["forecastMeta"] = forecast_meta
    if not payload:
        print(json.dumps({"ok": True, "accepted": [], "kept": kept,
                          "verified": True, "note": "nothing-new"}))
        return 0

    try:
        if post_fn is not None:
            status, _resp = post_fn(payload)
        else:
            status, _resp = http_post_ingest(payload, token, base_url)
    except NETWORK_EXCEPTIONS as exc:
        print(f"refresh_market: /api/ingest request failed "
              f"(network error: {exc}); nothing published",
              file=sys.stderr)
        print(json.dumps({"ok": False, "accepted": [], "kept": kept,
                          "verified": False}))
        return 1
    if status is None:
        print("refresh_market: /api/ingest request failed "
              "(network error); nothing published", file=sys.stderr)
        print(json.dumps({"ok": False, "accepted": [], "kept": kept,
                          "verified": False}))
        return 1
    if status in (404, 503):
        print(f"refresh_market: /api/ingest unavailable (HTTP {status}); "
              "the ingest route is not deployed yet", file=sys.stderr)
        print(json.dumps({"ok": False, "accepted": [], "kept": kept,
                          "verified": False}))
        return 1
    if status != 200:
        print(f"refresh_market: /api/ingest failed (HTTP {status})",
              file=sys.stderr)
        print(json.dumps({"ok": False, "accepted": [], "kept": kept,
                          "verified": False}))
        return 1

    # Effect verification: read back and compare sourceObs per block.
    try:
        if get_fn is not None:
            _verify_status, data = get_fn()
        else:
            _verify_status, data = http_get_data(base_url)
    except NETWORK_EXCEPTIONS as exc:
        print(f"refresh_market: published but could not verify: "
              f"/api/data request failed (network error: {exc})",
              file=sys.stderr)
        print(json.dumps({"ok": False, "accepted": accepted_names,
                          "kept": kept, "verified": False}))
        return 1
    if _verify_status is None:
        print("refresh_market: published but could not verify: "
              "/api/data request failed (network error)",
              file=sys.stderr)
        print(json.dumps({"ok": False, "accepted": accepted_names,
                          "kept": kept, "verified": False}))
        return 1
    market = (data or {}).get("market") or {}
    verified = True
    for name in to_send:
        stored = (market.get(name) or {}).get("fresh") or {}
        if stored.get("sourceObs") != blocks[name]["fresh"]["sourceObs"]:
            verified = False
    if watchlist_to_send:
        stored_wl = (data or {}).get("watchlist")
        if stored_wl is None:
            stored_wl = market.get("watchlist")
        stored_wl_fresh = (stored_wl or {}).get("fresh") or {}
        if (stored_wl_fresh.get("sourceObs")
                != watchlist_block["fresh"]["sourceObs"]):
            verified = False
    if forecast_meta is not None:
        served_meta = (data or {}).get("forecastMeta") or {}
        if isinstance(served_meta, dict):
            for edition in forecast_meta:
                if edition["id"] not in served_meta:
                    verified = False
    print(json.dumps({"ok": verified, "accepted": accepted_names,
                      "kept": kept, "verified": verified}))
    return 0 if verified else 1


def main():
    return run()


if __name__ == "__main__":
    sys.exit(main())
