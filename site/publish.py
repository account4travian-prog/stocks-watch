#!/usr/bin/env python3
"""Publish a watch edition / improvement to stocks.wardenlog.org.
Usage: publish.py <payload.json>  — payload keys: entry, improvement, overrides (any subset).
Token read from ~/.config/stocks-publish-token (never printed). Exit 0 on ok:true."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sys
import urllib.request

from forecast_book import BUCKETS, open_book, report


def publication(payload, book):
    if book is not None:
        with closing(open_book(book, readonly=True)) as db:
            if db.execute("SELECT 1 FROM sqlite_master WHERE name='atlas_shadow_t013'").fetchone():
                raise ValueError("shadow records cannot supply the official forecast book")
            entry = payload.get("entry", {})
            if entry.get("kind") == "brief":
                found = db.execute("SELECT data FROM editions WHERE id=?",
                                   (entry.get("forecastId"),)).fetchone()
                if not found:
                    raise ValueError("book-backed brief requires a registered entry.forecastId")
                edition = json.loads(found[0])
                if entry.get("edition") != edition["id"].split("-")[-2]:
                    raise ValueError("AM/PM label disagrees with registered edition")
                updates = payload.get("overrides", {})
                if "snapshot" in updates and updates["snapshot"]["price"] != edition["spot"]:
                    raise ValueError("snapshot price disagrees with registered spot")
                for h, name in (("1w", "w"), ("1m", "m")):
                    scenarios = updates.get("scenarios", {}).get(name)
                    if scenarios is None:
                        continue
                    leg = edition["horizons"].get(h)
                    probs = {s["name"]: s["p"] for s in scenarios}
                    if (not leg or len(scenarios) != 5 or
                            [probs.get(k) for k in BUCKETS] != leg["probabilities"]):
                        raise ValueError(f"{h} scenarios disagree with registered probabilities")
                fan_horizons = {"1 day":"1d", "1 week":"1w", "1 month":"1m",
                                "To earnings":"earnings"}
                for point in updates.get("fan") or []:
                    h = fan_horizons.get(point["label"])
                    if h is None:
                        # T2-F10: an unmapped fan label in a brief must
                        # fail loud — silently skipping it would let a
                        # renamed label bypass the registered-band
                        # check entirely.
                        raise ValueError(
                            f"unrecognised fan label {point['label']!r} in "
                            "brief: expected one of "
                            + ", ".join(sorted(fan_horizons)))
                    if point["b80"] != edition["horizons"].get(h, {}).get("band80"):
                        raise ValueError(f"{h} fan disagrees with registered 80% band")
            result = report(db)
        # The public feed is a bounded view. All source records stay in SQLite.
        rows = [{k: row[k] for k in ("id", "horizon", "pUp", "band80", "status")}
                for row in result["rows"][:40]]
        payload.setdefault("overrides", {})["forecastBook"] = {
            "rows": rows, "byHorizon": result["byHorizon"]
        }
    return payload

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("payload", type=Path)
    parser.add_argument("--book", type=Path)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    payload = publication(json.loads(args.payload.read_text(encoding="utf-8-sig")), args.book)
    if args.dry_run:
        print(json.dumps(payload))
        return
    token = (Path.home() / '.config/stocks-publish-token').read_text(encoding='utf-8').strip()
    req = urllib.request.Request(
        'https://stocks.wardenlog.org/api/publish',
        data=json.dumps(payload, sort_keys=True, allow_nan=False).encode(),
        headers={'Content-Type': 'application/json', 'Authorization': 'Bearer ' + token,
                 'User-Agent': 'Mozilla/5.0 (stocks-watch publisher)'},
        method='POST')
    with urllib.request.urlopen(req, timeout=30) as r:
        out = json.load(r)
    print(json.dumps(out))
    sys.exit(0 if out.get('ok') else 1)

if __name__ == '__main__':
    main()
