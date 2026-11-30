"""Record prospective NVDA editions and score their exact target closes locally."""
import argparse
import json
import math
import re
import sqlite3
from bisect import bisect_right
from collections import defaultdict
from contextlib import closing
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from statistics import mean


HORIZONS = ("1d", "1w", "1m", "earnings")
BUCKETS = ("Tail-down", "Bear", "Base", "Bull", "Tail-up")


def timestamp(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.utcoffset() is None:
        raise ValueError("timestamp requires a UTC offset")
    return parsed.astimezone(timezone.utc)


def number(value, label):
    if type(value) not in (float, int) or not math.isfinite(value):
        raise ValueError(f"{label} must be a finite JSON number")
    return Decimal(str(value))


def vector(values, length, label):
    if not isinstance(values, list) or len(values) != length:
        raise ValueError(f"{label} requires {length} numbers")
    return [number(v, label) for v in values]


def distribution(values):
    probs = vector(values, 5, "probabilities")
    if min(probs) < 0 or sum(probs) != 1:
        raise ValueError("five nonnegative probabilities must sum to one")
    return probs


def require_text(record, fields):
    for key in fields:
        if not isinstance(record.get(key), str) or not record[key].strip():
            raise ValueError(f"missing text for {key}")


def validate(edition):
    require_text(edition, ("id", "source", "trial", "selfCheck", "spotAt", "issuedAt"))
    if not re.fullmatch(r"NVDA-\d{4}-\d{2}-\d{2}-(AM|PM)-\d{1,20}", edition["id"], re.ASCII):
        raise ValueError("expected NVDA edition ID")
    issued = timestamp(edition["issuedAt"])
    if timestamp(edition["spotAt"]) > issued or number(edition["spot"], "spot") <= 0:
        raise ValueError("expected a positive spot observed by issue time")
    legs = edition["horizons"]
    if not isinstance(legs, dict) or not legs or legs.keys() - set(HORIZONS):
        raise ValueError("include at least one recognized horizon")
    for leg in legs.values():
        require_text(leg, ("targetClose",))
        if timestamp(leg["targetClose"]) <= issued:
            raise ValueError("target close must follow issue")
        if not 0 <= number(leg["pUp"], "pUp") <= 1:
            raise ValueError("pUp must be between zero and one")
        lo, hi = vector(leg["band80"], 2, "band80")
        if lo < 0 or hi < lo:
            raise ValueError("invalid 80% price band")
        cuts = vector(leg["cutsPct"], 4, "cutsPct")
        if cuts != sorted(set(cuts)) or cuts[0] <= -100:
            raise ValueError("expected four increasing return cutoffs above -100%")
        probs = distribution(leg["probabilities"])
        # A bucket crossing zero may contain both signs. A zero return counts
        # as flat, including when zero lies exactly on a cutoff.
        minimum_up = sum(p for cut, p in zip(cuts, probs[1:]) if cut > 0)
        maximum_up = 1 - sum(p for cut, p in zip(cuts, probs) if cut <= 0)
        if not minimum_up <= number(leg["pUp"], "pUp") <= maximum_up:
            raise ValueError("pUp disagrees with probability mass on either side of zero")
        if leg.get("implied") is None:
            require_text(leg, ("impliedUnavailable",))
        else:
            distribution(leg["implied"])
            require_text(leg, ("impliedSource", "impliedAt"))
            if timestamp(leg["impliedAt"]) > issued:
                raise ValueError("benchmark observed after issue")


def open_book(path, *, create=False, readonly=False):
    mode = "ro" if readonly else ("rwc" if create else "rw")
    uri = Path(path).resolve().as_uri() + "?mode=" + mode
    db = sqlite3.connect(uri, uri=True)
    if create:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS editions
              (id TEXT PRIMARY KEY, registered TEXT NOT NULL, data TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS closes
              (target TEXT PRIMARY KEY, recorded TEXT NOT NULL, data TEXT NOT NULL);
        """)
    return db


def record(db, item, kind, now=None):
    # Lock before checking equality so concurrent identical retries also succeed.
    data = json.dumps(item, sort_keys=True, allow_nan=False)
    with db:
        db.execute("BEGIN IMMEDIATE")
        if kind == "issue":
            validate(item)
            marked = db.execute("SELECT 1 FROM sqlite_master WHERE name='atlas_shadow_t013'").fetchone()
            if bool(marked) != (item["trial"] == "T-013"):
                raise ValueError("T-013 editions belong exclusively in a dedicated shadow book")
            key = item["id"]
            old = db.execute("SELECT data FROM editions WHERE id=?", (key,)).fetchone()
        else:
            require_text(item, ("targetClose", "source"))
            key = timestamp(item["targetClose"]).isoformat()
            if number(item["close"], "close") <= 0:
                raise ValueError("close must be positive")
            old = db.execute("SELECT data FROM closes WHERE target=?", (key,)).fetchone()
        if old:
            if old[0] != data:
                raise ValueError(f"conflicting immutable record for {key}")
            return
        if now is None:
            now = datetime.now(timezone.utc)
        if kind == "issue":
            if timestamp(item["issuedAt"]) > now or any(
                timestamp(leg["targetClose"]) <= now for leg in item["horizons"].values()
            ):
                raise ValueError("register after issue and before every target close")
            db.execute("INSERT INTO editions VALUES (?,?,?)", (key, now.isoformat(), data))
        else:
            if timestamp(key) > now:
                raise ValueError("target session is still open")
            if not any(timestamp(leg["targetClose"]).isoformat() == key
                       for row, in db.execute("SELECT data FROM editions")
                       for leg in json.loads(row)["horizons"].values()):
                raise ValueError("no registered horizon targets this close")
            db.execute("INSERT INTO closes VALUES (?,?,?)", (key, now.isoformat(), data))


def rps(probabilities, bucket):
    cumulative = 0
    penalties = []
    for i, p in enumerate(distribution(probabilities)[:-1]):
        cumulative += p
        penalties.append((cumulative - int(i >= bucket)) ** 2)
    return float(sum(penalties) / 4)


def score(edition, leg, close):
    spot = number(edition["spot"], "spot")
    price = number(close, "close")
    # Cross-multiply to make exact cutoff ties independent of division rounding.
    thresholds = [spot * n for n in vector(leg["cutsPct"], 4, "cutsPct")]
    bucket = bisect_right(thresholds, (price - spot) * 100)
    up = int(price > spot)
    lo, hi = vector(leg["band80"], 2, "band80")
    return dict(bucket=BUCKETS[bucket], up=up, brier=(leg["pUp"] - up) ** 2,
                rps=rps(leg["probabilities"], bucket), covered=lo <= price <= hi,
                interval80=float(hi - lo + 10 * max(lo-price, price-hi, 0)),
                impliedRps=rps(leg["implied"], bucket) if leg.get("implied") else None)


def summarize(rows):
    done = [r for r in rows if "score" in r]
    if not done:
        return {"n": 0, "nonOverlapping": 0}
    # Maximum set of non-overlapping spot-to-close windows (earliest finish first).
    end, count = None, 0
    for row in sorted(done, key=lambda r: r["targetClose"]):
        if end is None or row["spotAt"] >= end:
            count += 1
            end = row["targetClose"]
    events = defaultdict(list)
    for row in done:
        events[row["pUp"]].append(row["score"]["up"])
    rate = mean(r["score"]["up"] for r in done)
    n = len(done)
    paired = [r["score"] for r in done if r["score"]["impliedRps"] is not None]
    return dict(n=n, nonOverlapping=count, rps=mean(r["score"]["rps"] for r in done),
                brier=mean(r["score"]["brier"] for r in done),
                reliability=sum(len(v)*(p-mean(v))**2 for p,v in events.items()) / n,
                resolution=sum(len(v)*(mean(v)-rate)**2 for v in events.values()) / n,
                uncertainty=rate*(1-rate), interval80=mean(r["score"]["interval80"] for r in done),
                coverage=100*mean(r["score"]["covered"] for r in done), pairedN=len(paired),
                pairedRps=mean(s["rps"] for s in paired) if paired else None,
                impliedRps=mean(s["impliedRps"] for s in paired) if paired else None)


def report(db):
    with db:
        db.execute("BEGIN")
        closes = {key: json.loads(data) for key, data in db.execute("SELECT target,data FROM closes")}
        rows = []
        for data, registered in db.execute("SELECT data,registered FROM editions ORDER BY registered DESC,id"):
            edition = json.loads(data)
            for h, leg in edition["horizons"].items():
                target = timestamp(leg["targetClose"]).isoformat()
                row = dict(id=edition["id"], horizon=h, targetClose=target, registeredAt=registered,
                           spotAt=timestamp(edition["spotAt"]).isoformat(), pUp=leg["pUp"],
                           band80=leg["band80"], status="Open")
                if target in closes:
                    observation = closes[target]
                    row.update(status="Resolved", observation=observation,
                               score=score(edition, leg, observation["close"]))
                rows.append(row)
        return dict(rows=rows, byHorizon={h: summarize([r for r in rows if r["horizon"] == h])
                                          for h in HORIZONS if any(r["horizon"] == h for r in rows)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    for cmd in ("issue", "resolve"):
        commands.add_parser(cmd).add_argument("file", type=Path)
    commands.add_parser("report")
    args = parser.parse_args()
    try:
        with closing(open_book(args.db, create=args.command == "issue", readonly=args.command == "report")) as db:
            if args.command == "report":
                print(json.dumps(report(db), indent=2))
            else:
                item = json.loads(args.file.read_text(encoding="utf-8-sig"))
                record(db, item, args.command)
                print(json.dumps({"ok": True}))
    except (KeyError, TypeError, AttributeError, ValueError, OSError, sqlite3.Error) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
