"""Single-origin human-readable receipt (Worker B).

``explain(db_path, run_id, origin_id, horizon)`` recomputes every number
from stored data -- the slice file (located by its slice_id under
``build/data/slices/``), the committed issue/leg rows, the outcome
versions and the stored scores -- so a human can verify the origin by
hand.  ``origin_id`` is the origin session date (YYYY-MM-DD).
"""
import json
import sqlite3
from decimal import Decimal, getcontext
from fractions import Fraction
from pathlib import Path

from . import scoring
from .worker import entry_return, nearest_rank, serialize_probabilities, sha256_hex

getcontext().prec = 60

BUILD_ROOT = Path(__file__).resolve().parent.parent
MICRO = 1_000_000
CUTS = [-6, -2, 2, 6]


def _money(micro_fraction):
    fr = Fraction(micro_fraction)
    return f"${Decimal(fr.numerator) / Decimal(fr.denominator) / Decimal(MICRO):,.6f}"


def _pct(fr):
    return f"{float(fr) * 100:+.4f}%"


def explain(db_path, run_id, origin_id, horizon):
    db = sqlite3.connect(str(Path(db_path).resolve()))
    db.row_factory = sqlite3.Row
    try:
        issue_row = db.execute(
            "SELECT * FROM issue WHERE run_id=? AND origin_session=?",
            (run_id, origin_id)).fetchone()
        if issue_row is None:
            return f"No committed issue for run {run_id}, origin {origin_id}."
        issue = json.loads(issue_row["issue_json"])
        leg_row = db.execute(
            "SELECT * FROM leg WHERE run_id=? AND origin_session=? AND horizon=?",
            (run_id, origin_id, int(horizon))).fetchone()
        if leg_row is None:
            return f"No leg for horizon {horizon} at origin {origin_id}."
        leg = json.loads(leg_row["leg_json"])

        lines = []
        lines.append(f"RECEIPT  run={run_id}  origin={origin_id}  horizon={horizon}")
        lines.append(f"Rule: {issue['rule']}   Cutoff (us UTC): {issue['cutoff_us']}")
        lines.append(f"Instrument: {issue['instrument_id']}   "
                     f"Spot (origin close): {_money(issue['spot_int'])} "
                     f"({issue['spot_int']} micro-USD)")

        # --- slice ------------------------------------------------------------
        slice_id = issue["slice_id"]
        slice_path = BUILD_ROOT / "data" / "slices" / f"{slice_id}.json"
        if not slice_path.exists():
            # Phase 3 / T-016 runs wrote slices under data/slices-phase3/.
            alt_path = (BUILD_ROOT / "data" / "slices-phase3"
                        / f"{slice_id}.json")
            if alt_path.exists():
                slice_path = alt_path
        lines.append(f"Slice: {slice_path.name}  slice_id={slice_id}")
        window = None
        if slice_path.exists():
            raw = slice_path.read_bytes()
            actual = sha256_hex(raw)
            lines.append(f"Slice hash verified: {actual == slice_id} "
                         f"(recomputed sha256 of file bytes)")
            doc = json.loads(raw.decode("utf-8"))
            lines.append(f"Slice contents: {len(doc['closes'])} visible closes "
                         f"({doc['closes'][0]['session']}..{doc['closes'][-1]['session']}), "
                         f"{len(doc['actions'])} visible actions, "
                         f"calendar of {len(doc['calendar']['sessions'])} sessions "
                         f"as known at cutoff, {len(doc['gaps'])} knowable gaps.")
            look = doc["lookback"][str(horizon)]["entries"]
            window = [e for e in look if e.get("kind") == "return"]
        else:
            lines.append("Slice file not present under data/slices/; "
                         "parent-return recomputation skipped.")

        if leg["status"] == "skip":
            lines.append(f"LEG SKIPPED: {json.dumps(leg.get('skip', {}), sort_keys=True)}")
            return "\n".join(lines)

        # --- parent returns, recomputed ---------------------------------------
        if window is not None:
            rets = [entry_return(e) for e in window]
            lines.append(f"Parent returns: {len(rets)} settled returns "
                         f"(required {leg['lookback_count']}).")
            show = window[:3] + window[-3:]
            seen = set()
            for e in show:
                if e["parent_origin"] in seen:
                    continue
                seen.add(e["parent_origin"])
                r = entry_return(e)
                lines.append(f"  parent {e['parent_origin']} -> target "
                             f"{e['target_session']}: spot {_money(e['spot_int'])}, "
                             f"settled {_money(Fraction(e['settled_num'], e['settled_den']))}, "
                             f"return {_pct(r)}")
            bucket_counts = [0] * 5
            cell_counts = {}
            up = 0
            for r in rets:
                b = scoring.bucket_index_from_return(r, CUTS)
                bucket_counts[b] += 1
                d = "up" if r > 0 else "down"
                if r > 0:
                    up += 1
                cell_counts[(b, d)] = cell_counts.get((b, d), 0) + 1
            _cu, bucket_units, p_up_units = serialize_probabilities(cell_counts)
            # Band recomputation dispatches on the issue's rule (T4
            # audit fix, 2026-11-29): pm-reference-v1 took nearest-rank
            # quantiles of the parents' settled price LEVELS;
            # pm-reference-v2-bandfix takes nearest-rank quantiles of
            # the lookback RETURNS applied to the origin spot.  This
            # receipt previously always used the v1 construction, so a
            # v2 issue's band "recomputed" to the v1 band and printed
            # beside the stored v2 band with no mismatch flag.
            if str(issue.get("rule", "")).startswith("pm-reference-v2"):
                sorted_rets = sorted(rets)
                spot_fr = Fraction(issue["spot_int"])
                lo = spot_fr * (1 + nearest_rank(sorted_rets, 0.10))
                hi = spot_fr * (1 + nearest_rank(sorted_rets, 0.90))
            else:
                settled_sorted = sorted(
                    Fraction(e["settled_num"], e["settled_den"])
                    for e in window)
                lo = nearest_rank(settled_sorted, 0.10)
                hi = nearest_rank(settled_sorted, 0.90)
            lines.append(f"Recomputed bucket counts: {bucket_counts} "
                         f"(stored: {leg['bucket_counts']}; match: "
                         f"{bucket_counts == leg['bucket_counts']})")
            lines.append(f"Recomputed P(up): {up}/{len(rets)} strictly positive; "
                         f"serialized p_up_units={p_up_units} "
                         f"(stored: {leg['p_up_units']}; match: "
                         f"{p_up_units == leg['p_up_units']})")
            band_match = (
                lo == Fraction(leg["band"]["lo_num"], leg["band"]["lo_den"])
                and hi == Fraction(leg["band"]["hi_num"],
                                   leg["band"]["hi_den"]))
            lines.append(f"Recomputed band80: [{_money(lo)}, {_money(hi)}] "
                         f"(stored lo={leg['band']['lo_num']}/{leg['band']['lo_den']}, "
                         f"hi={leg['band']['hi_num']}/{leg['band']['hi_den']}; "
                         f"match: {band_match})")
            lines.append(f"Probability units (x1e6): {bucket_units} "
                         f"(stored: {leg['probability_units']})")

        # --- target + outcome + scores -----------------------------------------
        target = leg["target_session"]
        lines.append(f"Target session: {target}")
        score_rows = db.execute(
            "SELECT * FROM score WHERE run_id=? AND origin_session=? AND horizon=?"
            " ORDER BY version", (run_id, origin_id, int(horizon))).fetchall()
        if not score_rows:
            lines.append("Outcome: not yet resolved (no score rows).")
            return "\n".join(lines)
        for row in score_rows:
            outcome = db.execute(
                "SELECT * FROM outcome_version WHERE outcome_id=?",
                (row["outcome_id"],)).fetchone()
            settled = Fraction(row["settled_num"], row["settled_den"])
            probs = [Decimal(u) / Decimal(MICRO) for u in leg["probability_units"]]
            p_up = Decimal(leg["p_up_units"]) / Decimal(MICRO)
            band = [Fraction(leg["band"]["lo_num"], leg["band"]["lo_den"]),
                    Fraction(leg["band"]["hi_num"], leg["band"]["hi_den"])]
            band_d = [Decimal(b.numerator) / Decimal(b.denominator) for b in band]
            recomputed = scoring.score(
                Decimal(issue["spot_int"]), CUTS, probs, p_up, band_d,
                Decimal(settled.numerator) / Decimal(settled.denominator))
            stored = json.loads(row["score_json"])
            lines.append(
                f"Score v{row['version']} ({row['kind']}): outcome close "
                f"{_money(outcome['close_int'])} (eligible {outcome['eligible_us']}), "
                f"settled in origin units {_money(settled)}; realized bucket "
                f"{recomputed['bucket']}; RPS={recomputed['rps']:.6f} "
                f"(stored {stored['rps']}), Brier={recomputed['brier']} "
                f"(stored {stored['brier']}), interval80={recomputed['interval80']:.4f} "
                f"(stored {stored['interval80']}), covered={recomputed['covered']}.")
        return "\n".join(lines)
    finally:
        db.close()
