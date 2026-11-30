"""Simulator clock + snapshot (slice) builder (Worker B).

The clock is the sole reader of the full Archive during a simulation.  It
advances PM origins (22:00 America/Chicago on each session known at that
time) in eligible-time order and materializes one read-only slice per
origin under ``build/data/slices/``.  A slice contains ONLY what the
worker may see at the cutoff:

- visible closes for the instrument with session <= origin session,
- visible corporate actions (announced splits with eligibility),
- the calendar as known at the cutoff,
- lookback returns computed under the settlement convention
  (``pit.worker.compute_returns``),
- gaps the observer could know at the cutoff.

No future-derived metadata enters a slice: no later closes, no
full-period counts, no later gap reasons, no realized calendar.
``slice_id`` is the SHA-256 of the canonical slice bytes.
"""
import hashlib
import json
from pathlib import Path

from . import calendar as cal
from .worker import canonical_bytes, compute_returns, sha256_hex

BUILD_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SLICE_DIR = BUILD_ROOT / "data" / "slices"
HORIZONS = (1, 5, 21)
LOOKBACK = 252

FIELD_CLOSE = "close"
ACTION_FIELDS = ("action", "split", "corporate_action")


class PathRefused(Exception):
    """A data path resolved outside the build root."""


def _guard_inside(path):
    resolved = Path(path).resolve()
    root = BUILD_ROOT.resolve()
    if resolved != root and root not in resolved.parents:
        raise PathRefused(f"path outside build root: {path}")
    return resolved


def _stable_action_id(fact, kind, ratio_micro, effective_session, parsed_text):
    """Content-derived action identifier (F3 fix).

    SHA-256 of the canonical JSON of the action's own visible content.
    Identical content yields the identical identifier regardless of
    ingest/partition order or archive DB row IDs: no surrogate
    ``fact_id`` (or any other row ID) enters the derivation.  The
    ``source_revision_key`` is used when the fact carries one (the
    ``visible_facts`` dicts do not currently expose it, so it falls back
    to None and the remaining content fields still pin the identity).
    """
    payload = {
        "instrument_id": fact.get("instrument_id"),
        "kind": kind,
        "field": fact.get("field") or kind,
        "economic_key": fact.get("economic_key"),
        "effective_session": effective_session,
        "ratio_micro": int(ratio_micro),
        "eligible_us": fact.get("eligible_us"),
        "source_seq": fact.get("source_seq"),
        "evidence_grade": fact.get("evidence_grade"),
        "artifact_hash": fact.get("artifact_hash"),
        "source_revision_key": (fact.get("source_revision_key")
                                or fact.get("source_revision")),
        "value": parsed_text,
    }
    return hashlib.sha256(canonical_bytes(payload)).hexdigest()


def _action_sort_key(action):
    return (action["effective_session"], action["eligible_us"] or 0,
            action["ratio_micro"], action["action_id"])


def _parse_actions(facts):
    actions = []
    for fact in facts:
        if fact.get("tombstone"):
            continue
        ratio = fact.get("value_int")
        effective = fact.get("economic_key")
        text = fact.get("value_text")
        parsed_text = None
        if text:
            try:
                obj = json.loads(text)
            except (ValueError, TypeError):
                obj = None
            if isinstance(obj, dict):
                parsed_text = obj
                ratio = obj.get("ratio_micro", ratio)
                effective = (obj.get("effective_session")
                             or obj.get("effective") or effective)
            else:
                parsed_text = text
        if ratio is None or effective is None:
            continue
        kind = fact.get("field") or "action"
        actions.append({
            "effective_session": effective,
            "ratio_micro": int(ratio),
            "eligible_us": fact.get("eligible_us"),
            "kind": kind,
            "action_id": _stable_action_id(fact, kind, ratio, effective,
                                           parsed_text),
        })
    return sorted(actions, key=_action_sort_key)


def visible_actions(archive, cutoff_us, instrument_id=None):
    actions = []
    for field in ACTION_FIELDS:
        actions.extend(_parse_actions(
            archive.visible_facts(cutoff_us, instrument_id, field)))
    # Global deterministic order: a pure function of visible content,
    # never of the order the fields/facts were ingested in.
    return sorted(actions, key=_action_sort_key)


def visible_closes(archive, cutoff_us, instrument_id):
    closes = {}
    for fact in archive.visible_facts(cutoff_us, instrument_id, FIELD_CLOSE):
        if fact.get("tombstone") or fact.get("value_int") is None:
            continue
        closes[fact["economic_key"]] = int(fact["value_int"])
    return closes


def _candidate_sessions(archive, instrument_id=None):
    """Every session ever recorded (used only to enumerate origin dates;
    whether an origin exists is decided by the calendar known at its own
    cutoff, and slices contain only the as-known calendar)."""
    sessions = set()
    far = 1 << 62
    for fact in archive.visible_facts(far, instrument_id, cal.FIELD_SESSION):
        sessions.add(fact["economic_key"])
    history = getattr(archive, "fact_history", None)
    if history is not None:
        try:
            for fact in history(instrument_id, cal.FIELD_SESSION, "") or ():
                sessions.add(fact["economic_key"])
        except TypeError:
            pass
        # fact_history is per economic key in the contract; the enumeration
        # above via visible_facts is the portable route.  Additionally scan
        # notice keys so a tombstoned/removed session still gets an origin
        # check (it will be skipped if unknown at its cutoff).
        for fact in archive.visible_facts(far, instrument_id, cal.FIELD_NOTICE):
            sessions.add(fact["economic_key"])
    return sorted(sessions)


def build_slice(archive, instrument_id, origin_session, horizons=HORIZONS,
                lookback=LOOKBACK):
    """Materialize the slice dict for one origin (no file I/O)."""
    cutoff = cal.session_pm_cutoff_us(origin_session)
    calendar = cal.Calendar.from_archive(archive, cutoff)
    if origin_session not in calendar:
        return {"status": "skip", "origin_session": origin_session,
                "cutoff_us": cutoff,
                "skip": {"type": "no_vintage",
                         "detail": "origin session not in calendar known at cutoff"}}
    closes_all = visible_closes(archive, cutoff, instrument_id)
    if origin_session not in closes_all:
        return {"status": "skip", "origin_session": origin_session,
                "cutoff_us": cutoff,
                "skip": {"type": "no_vintage",
                         "detail": "missing current close for origin session"}}
    actions = visible_actions(archive, cutoff, instrument_id)
    closes = {s: c for s, c in closes_all.items() if s <= origin_session}
    table = compute_returns(closes, actions)

    sessions = calendar.sessions
    idx = sessions.index(origin_session)
    targets = {}
    lookback_map = {}
    for h in horizons:
        target = calendar.nth_subsequent_session(origin_session, h)
        targets[str(h)] = {"horizon": h, "target_session": target}
        entries = _lookback_entries(calendar, table, closes, idx, h, lookback)
        lookback_map[str(h)] = {"required": lookback, "entries": entries}

    gaps = [{"session": s, "field": "close", "reason": "no_vintage"}
            for s in sessions[:idx] if s not in closes]

    # Calendar notices as consumed from pit.calendar carry the archive's
    # surrogate fact_id (see coordinator finding in STATUS.md); strip every
    # surrogate ID here so slice bytes are a pure function of visible
    # content, and order notices deterministically by content.
    notices = sorted(
        ({"kind": n.get("kind"), "session": n.get("session"),
          "eligible_us": n.get("eligible_us"), "reason": n.get("reason")}
         for n in calendar.notices),
        key=lambda n: (n["eligible_us"] or 0, n["session"] or "",
                       n["kind"] or "", n["reason"] or ""))

    slice_doc = {
        "slice_version": 1,
        "instrument_id": instrument_id,
        "origin_session": origin_session,
        "edition": "PM",
        "cutoff_us": cutoff,
        "spot": {"session": origin_session,
                 "close_int": closes[origin_session],
                 "unit_basis": "micro_usd_per_share_at_origin"},
        "closes": [{"session": s, "close_int": closes[s]}
                   for s in sorted(closes)],
        "actions": actions,
        "calendar": {"sessions": sessions,
                     "notices": notices},
        "targets": targets,
        "lookback": lookback_map,
        "gaps": gaps,
    }
    return {"status": "ok", "origin_session": origin_session,
            "cutoff_us": cutoff, "slice": slice_doc}


def _lookback_entries(calendar, table, closes, origin_idx, horizon, lookback):
    """Settled returns for the last ``lookback`` consecutive planned parent
    origins whose horizon target has settled by the current origin.

    Walking newest-first: a parent whose spot or target close is missing
    is a knowable gap -- it is recorded as a gap entry and the consecutive
    chain stops there (older returns are not consecutive with newer ones).
    """
    sessions = calendar.sessions
    collected = []  # newest first
    j = origin_idx - horizon  # latest parent whose target <= origin session
    while j >= 0 and len([e for e in collected if e["kind"] == "return"]) < lookback:
        parent = sessions[j]
        target = sessions[j + horizon] if j + horizon < len(sessions) else None
        if target is None or parent not in closes or target not in closes:
            collected.append({"kind": "gap", "parent_origin": parent,
                              "target_session": target, "reason": "no_vintage"})
            break
        entry = table.entry(parent, target)
        if entry is None:
            collected.append({"kind": "gap", "parent_origin": parent,
                              "target_session": target, "reason": "no_vintage"})
            break
        collected.append(entry)
        j -= 1
    return list(reversed(collected))


def run_clock(archive, instrument_id, start_session=None, end_session=None,
              slice_dir=None, horizons=HORIZONS, lookback=LOOKBACK):
    """Iterate PM origins in eligible-time order, writing slice files.

    Returns a list of origin results in cutoff order:
    ``{"origin_session", "cutoff_us", "status": "ok", "slice_id",
    "slice_path"}`` or a typed skip record when no slice is issued.
    """
    slice_dir = _guard_inside(slice_dir or DEFAULT_SLICE_DIR)
    slice_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for session in _candidate_sessions(archive):
        if start_session and session < start_session:
            continue
        if end_session and session > end_session:
            continue
        built = build_slice(archive, instrument_id, session,
                            horizons=horizons, lookback=lookback)
        if built["status"] != "ok":
            results.append(built)
            continue
        raw = canonical_bytes(built["slice"])
        slice_id = sha256_hex(raw)
        path = slice_dir / f"{slice_id}.json"
        if not path.exists():
            path.write_bytes(raw)
        results.append({"origin_session": session,
                        "cutoff_us": built["cutoff_us"], "status": "ok",
                        "slice_id": slice_id, "slice_path": str(path)})
    results.sort(key=lambda r: r["cutoff_us"])
    return results
