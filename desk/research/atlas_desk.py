"""Atlas shadow research desk. Output is JSON; all accounts and actions are paper."""

import argparse
import json
import sqlite3
import sys
from bisect import bisect_right
from contextlib import closing
from pathlib import Path
from statistics import mean

import numpy as np
from atlas_forecast import Market, distribution, evaluate, forecasts
from atlas_market import SNAPSHOT, SYMBOLS, refresh
from atlas_memo import plan_memo, research_memo
from atlas_plan import plan_edition
from atlas_strategy import decision, simulate
from atlas_valuation import valuation
from forecast_book import open_book, record, score, timestamp, validate


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def replay(market, end):
    historical = evaluate(market, end)
    comparisons = {
        str(bps): {
            p: simulate(market, end, p, bps / 10000)
            for p in ("cash", "SPY", "NVDA", "atlas", "half_SPY")
        }
        for bps in (10, 30)
    }
    primary = historical["5"]["assets"]["NVDA"]
    gain = 1 - primary["challenger"]["rps"] / primary["base"]["rps"]
    return {
        "trials": ["T-013", "T-014"],
        "first": market.days[end - 503],
        "through": market.days[end],
        "snapshotSha256": market.digest,
        "scores": historical,
        "portfolios": comparisons,
        "primaryRpsImprovementPct": gain * 100,
        "forecastResearchFloorMet": gain >= 0.02,
        "retailPolicyCriterionMet": all(
            s["atlas"]["endingDollars"] > s["SPY"]["endingDollars"]
            and s["atlas"]["maxDrawdownPct"] <= s["SPY"]["maxDrawdownPct"]
            for s in comparisons.values()
        ),
        "status": "Retrospective research; live adoption requires prospective paired evidence.",
    }


CALENDAR = SNAPSHOT.with_name("us-equity-sessions.json")


def calendar_closes(path):
    calendar = read(path)
    closes = [timestamp(v) for v in calendar["closes"]]
    days = [v.date() for v in closes]
    if not closes or days != sorted(set(days)):
        raise ValueError("calendar requires distinct, chronological regular closes")
    return closes


def shadow_edition(market, incumbent, counts=None, calendar=CALENDAR):
    validate(incumbent)
    spot_at = timestamp(incumbent["spotAt"])
    if not spot_at <= timestamp(market.retrieved) <= timestamp(incumbent["issuedAt"]):
        raise ValueError(
            "snapshot must have been captured between the observed close and issue time"
        )
    if (
        market.days[-1] != spot_at.date().isoformat()
        or abs(market.close[-1, 2] - incumbent["spot"]) > 0.0051
    ):
        raise ValueError(
            "latest completed NVDA close must match the incumbent's price and session"
        )
    closes = calendar_closes(calendar)
    origin = bisect_right(closes, timestamp(incumbent["issuedAt"])) - 1
    if origin < 0 or closes[origin] != spot_at:
        raise ValueError("issue spot must be the most recent scheduled regular close")
    if counts is not None and set(counts) != set(incumbent["horizons"]):
        raise ValueError(
            "supply the exchange-session count for every incumbent horizon"
        )
    paired = dict(
        incumbent,
        trial="T-013",
        source=f"Frozen joint market snapshot {market.digest}",
        selfCheck="Price, as-of time, cutoffs and target matched to incumbent",
        horizons={},
    )
    for name, original in incumbent["horizons"].items():
        target = timestamp(original["targetClose"])
        if target not in closes:
            raise ValueError(f"{name} target is absent from the regular-close calendar")
        h = closes.index(target) - origin
        if (
            h <= 0
            or (name == "1d" and h != 1)
            or (
                counts is not None
                and (type(counts[name]) is not int or counts[name] != h)
            )
        ):
            raise ValueError(f"exchange-session count disagrees for {name}")
        paths, weights, _, _ = market.paths(len(market.days) - 1, h)
        generated = distribution(
            paths[:, 2], weights, incumbent["spot"], np.array(original["cutsPct"])
        )
        paired["horizons"][name] = {
            key: original[key]
            for key in (
                "targetClose",
                "implied",
                "impliedUnavailable",
                "impliedAt",
                "impliedSource",
            )
            if key in original
        }
        paired["horizons"][name].update(generated, sessions=h)
    validate(paired)
    return paired


def register_shadow(path, edition):
    try:
        with path.open("xb"):
            pass
        new = True
    except FileExistsError:
        new = False
    with closing(open_book(path, create=new)) as db:
        with db:
            db.execute("BEGIN IMMEDIATE")
            marked = db.execute(
                "SELECT 1 FROM sqlite_master WHERE name='atlas_shadow_t013'"
            ).fetchone()
            if not marked:
                if not new:
                    raise ValueError("use a dedicated T-013 shadow database")
                db.execute("CREATE TABLE atlas_shadow_t013 (reserved INTEGER)")
        record(db, edition, "issue")


def paired_scores(official, shadow):
    if official.resolve() == shadow.resolve():
        raise ValueError("expected two distinct books")
    with (
        closing(open_book(official, readonly=True)) as a,
        closing(open_book(shadow, readonly=True)) as b,
    ):
        if not b.execute(
            "SELECT 1 FROM sqlite_master WHERE name='atlas_shadow_t013'"
        ).fetchone():
            raise ValueError("second book must be a registered T-013 book")
        a.execute("BEGIN")
        b.execute("BEGIN")
        observations = {
            k: json.loads(v)["close"]
            for k, v in a.execute("SELECT target,data FROM closes")
        }
        summary, missing, waiting = {}, 0, 0
        for key, data in a.execute("SELECT id,data FROM editions"):
            incumbent = json.loads(data)
            found = b.execute("SELECT data FROM editions WHERE id=?", (key,)).fetchone()
            if not found:
                missing += len(incumbent["horizons"])
                continue
            alternative = json.loads(found[0])
            if (
                any(
                    alternative[k] != incumbent[k]
                    for k in ("spot", "spotAt", "issuedAt")
                )
                or alternative["horizons"].keys() != incumbent["horizons"].keys()
            ):
                raise ValueError(f"incompatible forecast pair {key}")
            for name, original in incumbent["horizons"].items():
                leg = alternative["horizons"][name]
                if any(leg[k] != original[k] for k in ("targetClose", "cutsPct")):
                    raise ValueError(f"incompatible target or cuts for {key}/{name}")
                close = observations.get(timestamp(leg["targetClose"]).isoformat())
                if close is None:
                    waiting += 1
                    continue
                s = score(alternative, leg, close)
                o = score(incumbent, original, close)
                summary.setdefault(name, []).append(
                    (o["rps"], s["rps"], s["impliedRps"])
                )
        by_horizon = {}
        for name, rows in summary.items():
            matched = [r for r in rows if r[2] is not None]
            by_horizon[name] = {
                "n": len(rows),
                "incumbentRps": mean(r[0] for r in rows),
                "shadowRps": mean(r[1] for r in rows),
                "impliedPairs": len(matched),
                "pairedShadowRps": mean(r[1] for r in matched) if matched else None,
                "pairedImpliedRps": mean(r[2] for r in matched) if matched else None,
            }
        return {
            "byHorizon": by_horizon,
            "unpairedIncumbentLegs": missing,
            "awaitingClose": waiting,
        }


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, default=SNAPSHOT)
    parser.add_argument("--calendar", type=Path, default=CALENDAR)
    commands = parser.add_subparsers(dest="command", required=True)
    fetch = commands.add_parser("refresh")
    fetch.add_argument("--through", required=True)
    fetch.add_argument("--out", type=Path, required=True)
    backtest = commands.add_parser("replay")
    backtest.add_argument("--as-of", default="2026-11-24")
    brief = commands.add_parser("brief")
    brief.add_argument("--format", choices=("json", "markdown"), default="json")
    brief.add_argument("--as-of")
    brief.add_argument("--equity", type=float, default=100)
    brief.add_argument(
        "--positions", type=float, nargs=3, default=(0.0, 0.0, 0.0), metavar=SYMBOLS
    )
    brief.add_argument("--risk-pct", type=float, default=5.0)
    brief.add_argument("--cost-bps", type=float, default=10.0)
    brief.add_argument("--max-nvda-pct", type=float, default=100.0)
    brief.add_argument("--target-gain", type=float)
    brief.add_argument(
        "--stress-file",
        type=Path,
        help="JSON mapping of scenario name to [SPY, SOXX, NVDA] decimal shocks",
    )
    pair = commands.add_parser("pair")
    pair.add_argument("incumbent", type=Path)
    pair.add_argument(
        "--sessions",
        help="optional cross-check of exchange-session counts as a JSON object",
    )
    pair.add_argument("--shadow-db", type=Path, required=True)
    compare = commands.add_parser("compare")
    compare.add_argument("official", type=Path)
    compare.add_argument("shadow", type=Path)
    plan = commands.add_parser("plan-edition")
    plan.add_argument("--format", choices=("json", "markdown"), default="json")
    plan.add_argument("edition", type=Path)
    plan.add_argument("horizon")
    plan.add_argument("account", type=Path)
    plan.add_argument(
        "--tree", type=Path, help="Optional sourced, conditional event tree"
    )
    commands.add_parser("valuation").add_argument("case", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "refresh":
            output = refresh(args.out, args.through)
        elif args.command == "compare":
            output = paired_scores(args.official, args.shadow)
        elif args.command == "valuation":
            output = valuation(read(args.case))
        elif args.command == "plan-edition":
            output = plan_edition(
                read(args.edition),
                args.horizon,
                read(args.account),
                read(args.tree) if args.tree else None,
            )
        else:
            market = Market(args.snapshot)
            if args.command == "pair":
                edition = shadow_edition(
                    market,
                    read(args.incumbent),
                    json.loads(args.sessions) if args.sessions else None,
                    args.calendar,
                )
                register_shadow(args.shadow_db, edition)
                output = {"id": edition["id"], "trial": "T-013", "registered": True}
            else:
                i = market.index(args.as_of or market.days[-1])
                if args.command == "replay":
                    output = replay(market, i)
                else:
                    portfolio = decision(
                        market,
                        i,
                        args.equity,
                        args.positions,
                        args.risk_pct / 100,
                        args.cost_bps / 10000,
                        read(args.stress_file) if args.stress_file else None,
                        args.max_nvda_pct / 100,
                        args.target_gain,
                    )
                    output = {
                        "status": "Shadow scenario analysis",
                        "snapshotSha256": market.digest,
                        "asOf": market.days[i],
                        "dataThrough": market.days[-1],
                        "retrievedAt": market.retrieved,
                        "forecastByTradingSessions": forecasts(market, i),
                        "paperPlan": portfolio,
                    }
                    closes = calendar_closes(args.calendar)
                    dates = [v.date().isoformat() for v in closes]
                    if market.days[i] in dates:
                        start = dates.index(market.days[i])
                        output["scheduledTargetCloses"] = {
                            str(h): closes[start + h].isoformat()
                            for h in (1, 5, 21)
                            if start + h < len(closes)
                        }
        if getattr(args, "format", None) == "markdown":
            if args.command == "plan-edition":
                print(plan_memo(output))
            else:
                evidence = (
                    SNAPSHOT.parents[1]
                    / "05-Website-stocks.wardenlog.org/src/research.json"
                )
                print(
                    research_memo(
                        output, read(evidence) if evidence.is_file() else None
                    )
                )
        else:
            print(json.dumps(output, indent=2, allow_nan=False))
    except (
        ValueError,
        TypeError,
        KeyError,
        OSError,
        RuntimeError,
        sqlite3.Error,
    ) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
