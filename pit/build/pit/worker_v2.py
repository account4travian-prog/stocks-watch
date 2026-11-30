"""Mechanical forecast worker + settlement return helper (Worker B).

ISOLATION CONTRACT: this module reads ONLY a slice file (and a rules dict /
rules JSON file).  It never imports ``pit.archive`` and never opens any
database; all archive knowledge reaches it pre-materialized inside the
slice written by ``pit.clock``.

Reference rule ``pm-reference-v2-bandfix`` (design section 6 / STATUS contract):
Single change vs ``pm-reference-v1``: the band only — nearest-rank
10th/90th percentiles of the 252 lookback returns, applied to origin
spot as spot x (1 + r).  v1 as built took the same quantiles of the
lookback parents' settled price levels (Phase 3 defect D1).  Every
other element — lookback, cuts, buckets, P(up), targets, settlement
inputs and serialization — is identical to v1.
horizons 1/5/21 subsequent sessions; lookback = last 252 consecutive
planned origins with settled price-only returns; cuts -6/-2/+2/+6 percent
(on-cut -> upper bucket); P(up) = fraction of strictly positive returns;
band = nearest-rank 10th/90th percentile of spot x (1 + r); probability
export as integer counts plus a largest-remainder 1e6-unit serialization
partitioned by (bucket, up/down), ties by ascending bucket then direction
(direction order for tie-breaking is alphabetical: "down" before "up").
"""
import hashlib
import json
from bisect import bisect_right
from fractions import Fraction
from pathlib import Path

from . import scoring

RULE_NAME = "pm-reference-v2-bandfix"
MICRO = 1_000_000
DEFAULT_RULES = {
    "rule": RULE_NAME,
    "horizons": [1, 5, 21],
    "lookback": 252,
    "cuts_pct": [-6, -2, 2, 6],
    "band_quantiles": [0.10, 0.90],
    "serialization_units": 1_000_000,
}

SKIP_TYPES = (
    "not_yet_released", "unknown_public_time", "no_vintage", "stale",
    "source_outage", "ambiguous_correction", "unlicensed", "pending_target",
)


def canonical_bytes(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("utf-8")


def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


# ---------------------------------------------------------------------------
# Settlement / returns
# ---------------------------------------------------------------------------
class ReturnsTable:
    """Split-adjusted price-only returns from closes + corporate actions.

    ``closes``: {session: close_int} (integer micro-USD, in the share units
    of that session).  ``actions``: iterable of dicts with
    ``effective_session`` and ``ratio_micro`` (integer micro-ratio, new
    shares per old share x 1e6).  The caller filters actions by eligibility
    at the relevant scoring time; this table applies only the *effective*
    session arithmetic.

    Cumulative ratio C(s) = product of ratios effective on or before s.
    The ratio effective between origin o and target t is C(t)/C(o): an
    action effective exactly on the origin session is already reflected in
    the origin close (it cancels), an action effective exactly on the
    target session converts the target close into origin units.
    """

    def __init__(self, closes, actions):
        self.closes = dict(closes)
        self.sessions = sorted(self.closes)
        per_session = {}
        for action in actions or ():
            eff = action.get("effective_session") or action.get("economic_key")
            ratio = action.get("ratio_micro", action.get("value_int"))
            if eff is None or ratio is None:
                continue
            per_session[eff] = per_session.get(eff, Fraction(1)) * Fraction(int(ratio), MICRO)
        self._cum = {}
        running = Fraction(1)
        known = sorted(set(self.sessions) | set(per_session))
        by_session = {}
        for s in known:
            if s in per_session:
                running *= per_session[s]
            by_session[s] = running
        self._cum_by_session = by_session
        self._known = known

    def cumulative_ratio(self, session):
        """Product of split ratios effective on or before ``session``."""
        # Last known cumulative at or before the session.
        i = bisect_right(self._known, session) - 1
        if i < 0:
            return Fraction(1)
        return self._cum_by_session[self._known[i]]

    def ratio_between(self, origin_session, target_session):
        return self.cumulative_ratio(target_session) / self.cumulative_ratio(origin_session)

    def settle(self, origin_session, target_session):
        """Target close settled into origin share units, as a Fraction of
        integer micro-USD (exact)."""
        if origin_session not in self.closes or target_session not in self.closes:
            return None
        return Fraction(self.closes[target_session]) * self.ratio_between(
            origin_session, target_session)

    def return_fraction(self, origin_session, target_session):
        settled = self.settle(origin_session, target_session)
        if settled is None:
            return None
        return settled / self.closes[origin_session] - 1

    def entry(self, origin_session, target_session):
        """JSON-friendly settled-return record used inside slices."""
        settled = self.settle(origin_session, target_session)
        if settled is None:
            return None
        return {
            "kind": "return",
            "parent_origin": origin_session,
            "target_session": target_session,
            "spot_int": self.closes[origin_session],
            "settled_num": settled.numerator,
            "settled_den": settled.denominator,
        }


def compute_returns(closes, actions):
    """Build the ReturnsTable used by the clock for lookback returns."""
    return ReturnsTable(closes, actions)


def entry_return(entry):
    """Exact return Fraction for a slice lookback entry."""
    settled = Fraction(entry["settled_num"], entry["settled_den"])
    return settled / entry["spot_int"] - 1


# ---------------------------------------------------------------------------
# Probability serialization (largest remainder over (bucket, direction) cells)
# ---------------------------------------------------------------------------
def serialize_probabilities(cell_counts, total_units=MICRO):
    """Allocate ``total_units`` across (bucket, direction) cells.

    ``cell_counts``: {(bucket:int, direction:"up"|"down"): count}.
    Returns (cell_units, bucket_units, p_up_units).  Largest remainder;
    ties broken by ascending bucket then direction (alphabetical, so
    "down" precedes "up").  Derived marginals and P(up) come from the
    same units, per design section 6.
    """
    total = sum(cell_counts.values())
    if total <= 0:
        raise ValueError("no returns to serialize")
    cells = sorted(cell_counts.items(), key=lambda kv: (kv[0][0], kv[0][1]))
    quotas = {}
    remainders = {}
    assigned = 0
    for key, count in cells:
        q = Fraction(count * total_units, total)
        floor = q.numerator // q.denominator
        quotas[key] = floor
        remainders[key] = q - floor
        assigned += floor
    leftover = total_units - assigned
    order = sorted(cells, key=lambda kv: (-remainders[kv[0]], kv[0][0], kv[0][1]))
    for key, _count in order[:leftover]:
        quotas[key] += 1
    bucket_units = [0] * 5
    p_up_units = 0
    for (bucket, direction), units in quotas.items():
        bucket_units[bucket] += units
        if direction == "up":
            p_up_units += units
    return quotas, bucket_units, p_up_units


def nearest_rank(sorted_values, quantile):
    """First observed value whose cumulative weight reaches ``quantile``."""
    if not sorted_values:
        return None
    n = len(sorted_values)
    # rank = ceil(q * n), at least 1.
    rank = -(-int(quantile * 1_000_000) * n // 1_000_000)
    if rank < 1:
        rank = 1
    if rank > n:
        rank = n
    return sorted_values[rank - 1]


# ---------------------------------------------------------------------------
# The worker
# ---------------------------------------------------------------------------
def _load_rules(rules):
    if rules is None:
        return dict(DEFAULT_RULES)
    if isinstance(rules, (str, Path)):
        loaded = json.loads(Path(rules).read_text(encoding="utf-8"))
    else:
        loaded = dict(rules)
    merged = dict(DEFAULT_RULES)
    merged.update(loaded)
    return merged


def forecast(slice_path, rules=None):
    """Run pm-reference-v1 over one slice file.  Reads ONLY the slice."""
    rules = _load_rules(rules)
    raw = Path(slice_path).read_bytes()
    slice_doc = json.loads(raw.decode("utf-8"))
    slice_id = sha256_hex(raw)
    if slice_doc.get("slice_id") not in (None, slice_id):
        raise ValueError("slice_id does not match slice bytes")

    lookback_n = int(rules["lookback"])
    cuts = rules["cuts_pct"]
    q_lo, q_hi = rules["band_quantiles"]
    total_units = int(rules["serialization_units"])

    legs = {}
    for horizon in rules["horizons"]:
        key = str(horizon)
        leg = _forecast_leg(slice_doc, key, horizon, lookback_n, cuts,
                            q_lo, q_hi, total_units)
        legs[key] = leg

    issue = {
        "issue_version": 1,
        "rule": rules["rule"],
        "instrument_id": slice_doc["instrument_id"],
        "origin_session": slice_doc["origin_session"],
        "cutoff_us": slice_doc["cutoff_us"],
        "slice_id": slice_id,
        "spot_int": slice_doc["spot"]["close_int"],
        "legs": legs,
    }
    issue["issue_hash"] = sha256_hex(canonical_bytes(
        {k: v for k, v in issue.items() if k != "issue_hash"}))
    return issue


def _forecast_leg(slice_doc, key, horizon, lookback_n, cuts, q_lo, q_hi, total_units):
    targets = slice_doc.get("targets", {})
    target = targets.get(key, {}).get("target_session")
    look = slice_doc.get("lookback", {}).get(key, {})
    entries = look.get("entries", [])

    gaps = [e for e in entries if e.get("kind") == "gap"]
    returns = [e for e in entries if e.get("kind") == "return"]
    if gaps:
        gap = gaps[0]
        return {"status": "skip", "horizon": horizon,
                "skip": {"type": gap.get("reason", "no_vintage"),
                         "parent_origin": gap.get("parent_origin"),
                         "target_session": gap.get("target_session")}}
    if len(returns) < lookback_n:
        return {"status": "skip", "horizon": horizon,
                "skip": {"type": "no_vintage",
                         "detail": f"only {len(returns)} settled returns "
                                   f"available, {lookback_n} required"}}
    if target is None:
        return {"status": "skip", "horizon": horizon,
                "skip": {"type": "pending_target",
                         "detail": "no target session in calendar known at cutoff"}}

    window = returns[-lookback_n:]
    rets = [entry_return(e) for e in window]

    bucket_counts = [0] * 5
    cell_counts = {}
    up_count = 0
    for r in rets:
        b = scoring.bucket_index_from_return(r, cuts)
        bucket_counts[b] += 1
        direction = "up" if r > 0 else "down"
        if r > 0:
            up_count += 1
        cell_counts[(b, direction)] = cell_counts.get((b, direction), 0) + 1

    cell_units, bucket_units, p_up_units = serialize_probabilities(
        cell_counts, total_units)
    spot_int = slice_doc["spot"]["close_int"]
    sorted_rets = sorted(rets)
    q_lo_ret = nearest_rank(sorted_rets, q_lo)
    q_hi_ret = nearest_rank(sorted_rets, q_hi)
    lo = Fraction(spot_int) * (1 + q_lo_ret)
    hi = Fraction(spot_int) * (1 + q_hi_ret)

    cells_json = [
        {"bucket": b, "direction": d, "count": cell_counts[(b, d)],
         "units": cell_units[(b, d)]}
        for (b, d) in sorted(cell_counts, key=lambda k: (k[0], k[1]))
    ]
    return {
        "status": "issued",
        "horizon": horizon,
        "target_session": target,
        "bucket_counts": bucket_counts,
        "cell_counts": cells_json,
        "probability_units": bucket_units,
        "p_up_units": p_up_units,
        "p_up_count": up_count,
        "lookback_count": lookback_n,
        "lookback_hash": sha256_hex(canonical_bytes(window)),
        "band": {
            "lo_num": lo.numerator, "lo_den": lo.denominator,
            "hi_num": hi.numerator, "hi_den": hi.denominator,
        },
    }
