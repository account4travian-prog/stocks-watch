"""Replay book + resolver (Worker B).

Own SQLite schema (run / origin / issue / leg / outcome_version / score /
checkpoint) implementing the design's ordering rules:

- COMMIT BEFORE OUTCOME: ``commit_issue`` persists an issue (and its legs)
  in one transaction.  The resolver only ever scores legs that belong to a
  committed issue; scoring an uncommitted origin raises
  :class:`NotCommittedError`.
- SETTLEMENT FREEZE: the original score of a leg uses the latest proved
  close eligible strictly before 07:00 America/Chicago on the next
  session after the target session.  A later correction is ingested as a
  new outcome_version and produces a SUPPLEMENTAL score version; the
  original score row is never modified.
- SETTLEMENT: split-adjusted into origin units -- target close times the
  cumulative micro-ratio effective between origin and target sessions,
  in exact Fraction/Decimal arithmetic.
- CHECKPOINT / RESTART: after each origin the checkpoint stores the last
  committed cursor and a deterministic state hash (SHA-256 over the
  canonical serialization of all committed issues + scores of the run).
  ``restart()`` re-verifies the manifest and the checkpoint hash.
  Re-emitting an existing issue key returns the identical issue hash
  (idempotent); a conflicting re-emission is refused.
"""
import json
import sqlite3
from decimal import Decimal, getcontext
from fractions import Fraction
from pathlib import Path

from . import calendar as cal
from . import scoring
from .worker import canonical_bytes, compute_returns, sha256_hex

getcontext().prec = 60

BUILD_ROOT = Path(__file__).resolve().parent.parent
MICRO = 1_000_000

DDL = """
CREATE TABLE IF NOT EXISTS run (
  run_id TEXT PRIMARY KEY,
  manifest TEXT NOT NULL,
  manifest_hash TEXT NOT NULL,
  rules TEXT NOT NULL,
  created_seq INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS origin (
  run_id TEXT NOT NULL,
  origin_session TEXT NOT NULL,
  instrument_id TEXT NOT NULL,
  cutoff_us INTEGER NOT NULL,
  slice_id TEXT,
  PRIMARY KEY (run_id, instrument_id, origin_session)
);
CREATE TABLE IF NOT EXISTS issue (
  run_id TEXT NOT NULL,
  instrument_id TEXT NOT NULL,
  origin_session TEXT NOT NULL,
  rule TEXT NOT NULL,
  issue_hash TEXT NOT NULL,
  issue_json TEXT NOT NULL,
  seq INTEGER NOT NULL,
  PRIMARY KEY (run_id, instrument_id, origin_session, rule)
);
CREATE TABLE IF NOT EXISTS leg (
  run_id TEXT NOT NULL,
  instrument_id TEXT NOT NULL,
  origin_session TEXT NOT NULL,
  rule TEXT NOT NULL,
  horizon INTEGER NOT NULL,
  status TEXT NOT NULL,
  target_session TEXT,
  leg_json TEXT NOT NULL,
  PRIMARY KEY (run_id, instrument_id, origin_session, rule, horizon)
);
CREATE TABLE IF NOT EXISTS outcome_version (
  outcome_id INTEGER PRIMARY KEY AUTOINCREMENT,
  instrument_id TEXT NOT NULL,
  target_session TEXT NOT NULL,
  close_int INTEGER NOT NULL,
  eligible_us INTEGER NOT NULL,
  source_seq INTEGER NOT NULL DEFAULT 0,
  source TEXT
);
CREATE TABLE IF NOT EXISTS score (
  run_id TEXT NOT NULL,
  instrument_id TEXT NOT NULL,
  origin_session TEXT NOT NULL,
  rule TEXT NOT NULL,
  horizon INTEGER NOT NULL,
  version INTEGER NOT NULL,
  kind TEXT NOT NULL,
  outcome_id INTEGER NOT NULL,
  settled_num INTEGER NOT NULL,
  settled_den INTEGER NOT NULL,
  score_json TEXT NOT NULL,
  score_hash TEXT NOT NULL,
  PRIMARY KEY (run_id, instrument_id, origin_session, rule, horizon, version)
);
CREATE TABLE IF NOT EXISTS checkpoint (
  run_id TEXT PRIMARY KEY,
  cursor TEXT NOT NULL,
  state_hash TEXT NOT NULL,
  seq INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS stray_observation (
  stray_key TEXT PRIMARY KEY,
  run_id TEXT,
  instrument_id TEXT NOT NULL,
  stamped_session TEXT NOT NULL,
  close_int INTEGER NOT NULL,
  eligible_us INTEGER NOT NULL,
  source_seq INTEGER NOT NULL DEFAULT 0,
  outcome_key TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'stray',
  reason TEXT NOT NULL
);
"""


class PathRefused(Exception):
    pass


class NotCommittedError(Exception):
    """Raised when scoring is attempted for an uncommitted issue."""


class ConflictError(Exception):
    pass


def _guard_inside(path):
    resolved = Path(path).resolve()
    root = BUILD_ROOT.resolve()
    if resolved != root and root not in resolved.parents:
        raise PathRefused(f"path outside build root: {path}")
    return resolved


def _frac_to_decimal(fr):
    return Decimal(fr.numerator) / Decimal(fr.denominator)


def stable_outcome_key(instrument_id, target_session, close_int,
                       eligible_us, source_seq=0):
    """Content-derived outcome identifier (F3/F4 fix).

    SHA-256 of the canonical JSON of the outcome's own content.  Never
    includes the book's surrogate ``outcome_id`` row ID or the archive
    ``fact_id`` some callers pass as ``source``, so identical outcome
    content yields the identical key regardless of ingest order.
    """
    payload = {
        "instrument_id": instrument_id,
        "target_session": target_session,
        "close_int": int(close_int),
        "eligible_us": int(eligible_us),
        "source_seq": int(source_seq or 0),
    }
    return sha256_hex(canonical_bytes(payload))


def _outcome_key_for_row(row):
    return stable_outcome_key(row["instrument_id"], row["target_session"],
                              row["close_int"], row["eligible_us"],
                              row["source_seq"])


class Book:
    def __init__(self, db_path):
        self.db_path = _guard_inside(db_path)
        self.db = sqlite3.connect(str(self.db_path))
        self.db.row_factory = sqlite3.Row
        # Local research store: NORMAL synchronous keeps commits fast while
        # preserving database integrity across process restarts.
        self.db.execute("PRAGMA synchronous = NORMAL")
        self.db.executescript(DDL)
        self.db.commit()

    @classmethod
    def open(cls, db_path):
        return cls(db_path)

    def close(self):
        self.db.close()

    # -- runs / manifest ----------------------------------------------------
    def create_run(self, run_id, manifest, rules):
        manifest_hash = sha256_hex(canonical_bytes(manifest))
        with self.db:
            row = self.db.execute("SELECT manifest_hash FROM run WHERE run_id=?",
                                  (run_id,)).fetchone()
            if row:
                if row["manifest_hash"] != manifest_hash:
                    raise ConflictError(f"run {run_id} exists with another manifest")
                return manifest_hash
            seq = self._next_seq()
            self.db.execute(
                "INSERT INTO run VALUES (?,?,?,?,?)",
                (run_id, canonical_bytes(manifest).decode(), manifest_hash,
                 canonical_bytes(rules).decode(), seq))
        return manifest_hash

    def _next_seq(self):
        row = self.db.execute(
            "SELECT COALESCE(MAX(seq),0)+1 AS s FROM ("
            " SELECT created_seq AS seq FROM run UNION ALL"
            " SELECT seq FROM issue UNION ALL SELECT seq FROM checkpoint)"
        ).fetchone()
        return row["s"]

    # -- commit (before any outcome is exposed) ------------------------------
    def commit_issue(self, run_id, issue):
        """Commit one worker issue dict.  Idempotent on identical re-emission."""
        issue_hash = issue["issue_hash"]
        recomputed = sha256_hex(canonical_bytes(
            {k: v for k, v in issue.items() if k != "issue_hash"}))
        if recomputed != issue_hash:
            raise ConflictError("issue_hash does not match issue contents")
        key = (run_id, issue["instrument_id"], issue["origin_session"], issue["rule"])
        with self.db:
            row = self.db.execute(
                "SELECT issue_hash FROM issue WHERE run_id=? AND instrument_id=?"
                " AND origin_session=? AND rule=?", key).fetchone()
            if row:
                if row["issue_hash"] != issue_hash:
                    raise ConflictError(f"conflicting re-emission for {key}")
                return issue_hash
            self.db.execute(
                "INSERT OR IGNORE INTO origin VALUES (?,?,?,?,?)",
                (run_id, issue["origin_session"], issue["instrument_id"],
                 issue["cutoff_us"], issue["slice_id"]))
            self.db.execute(
                "INSERT INTO issue VALUES (?,?,?,?,?,?,?)",
                (*key, issue_hash, canonical_bytes(issue).decode(), self._next_seq()))
            for h_key in sorted(issue["legs"], key=int):
                leg = issue["legs"][h_key]
                self.db.execute(
                    "INSERT INTO leg VALUES (?,?,?,?,?,?,?,?)",
                    (*key, int(h_key), leg["status"], leg.get("target_session"),
                     canonical_bytes(leg).decode()))
        self.checkpoint(run_id)
        return issue_hash

    # -- outcomes -------------------------------------------------------------
    def ingest_outcome(self, instrument_id, target_session, close_int,
                       eligible_us, source_seq=0, source=None):
        """Append an outcome version; identical re-ingest is a no-op."""
        with self.db:
            row = self.db.execute(
                "SELECT outcome_id FROM outcome_version WHERE instrument_id=?"
                " AND target_session=? AND close_int=? AND eligible_us=?"
                " AND source_seq=?",
                (instrument_id, target_session, int(close_int), int(eligible_us),
                 int(source_seq))).fetchone()
            if row:
                return row["outcome_id"]
            cur = self.db.execute(
                "INSERT INTO outcome_version"
                " (instrument_id, target_session, close_int, eligible_us,"
                "  source_seq, source) VALUES (?,?,?,?,?,?)",
                (instrument_id, target_session, int(close_int), int(eligible_us),
                 int(source_seq), source))
            return cur.lastrowid

    def ingest_outcomes_from_archive(self, archive, instrument_id, sessions):
        """Pull close facts for the given sessions out of an Archive."""
        ids = []
        far = 1 << 62
        wanted = set(sessions)
        history = getattr(archive, "fact_history", None)
        if history is None:
            raise ValueError("archive does not expose fact_history")
        for session in sorted(wanted):
            for fact in history(instrument_id, "close", session):
                if fact.get("tombstone") or fact.get("value_int") is None:
                    continue
                # T4 audit fix (2026-11-29): fact_history returns EVERY
                # version, including reconstructed-grade and quarantined
                # / same-sequence-conflict versions that visible_facts
                # excludes from qualified reads.  Ingesting them here
                # let unqualified values score as outcomes.  Only
                # admitted-grade, non-quarantined versions may become
                # outcomes.
                if fact.get("quarantined") or fact.get("conflict"):
                    continue
                if fact.get("evidence_grade") not in (
                        "timestamp_verified", "day_verified"):
                    continue
                ids.append(self.ingest_outcome(
                    instrument_id, session, fact["value_int"],
                    fact["eligible_us"], fact.get("source_seq") or 0,
                    # Provenance only (never hashed): prefer the stable
                    # source revision key; never store the surrogate
                    # archive fact_id.
                    fact.get("source_revision_key")
                    or fact.get("artifact_hash")))
        return ids

    # -- stray / unresolved observations --------------------------------------
    def _record_stray(self, run_id, row, reason):
        """Record a non-scoring outcome print as a stray observation.

        Visible in bookkeeping (``stray_observation`` table /
        :meth:`stray_observations`); never scored, never silently
        dropped.  Idempotent: the primary key is the stable,
        content-derived outcome key, not the surrogate outcome_id.
        """
        outcome_key = _outcome_key_for_row(row)
        stray_key = sha256_hex(canonical_bytes({
            "run_id": run_id, "outcome_key": outcome_key, "reason": reason}))
        with self.db:
            self.db.execute(
                "INSERT OR IGNORE INTO stray_observation VALUES (?,?,?,?,?,?,?,?,?,?)",
                (stray_key, run_id, row["instrument_id"], row["target_session"],
                 int(row["close_int"]), int(row["eligible_us"]),
                 int(row["source_seq"] or 0), outcome_key, "stray", reason))
        return stray_key

    def stray_observations(self, run_id=None):
        """All recorded stray/unresolved outcome observations."""
        sql = "SELECT * FROM stray_observation"
        params = ()
        if run_id is not None:
            sql += " WHERE run_id=?"
            params = (run_id,)
        sql += " ORDER BY instrument_id, stamped_session, eligible_us, close_int"
        out = []
        for r in self.db.execute(sql, params):
            d = dict(r)
            d["status"] = d.get("status") or "stray"
            out.append(d)
        return out

    # Alias: stray prints are the book's unresolved observations.
    unresolved_observations = stray_observations

    def _realized_calendar(self, archive, instrument_id=None):
        if archive is None:
            return None
        far = 1 << 62
        realized = cal.Calendar.from_archive(archive, far, instrument_id)
        return realized if len(realized) else None

    def _record_strays_for_run(self, run_id, realized_by_instrument):
        """Record every outcome print stamped with a date the realized
        calendar says was never a session, for the run's instruments."""
        instruments = {inst for inst in realized_by_instrument
                       if realized_by_instrument[inst] is not None}
        if not instruments:
            return
        for row in self.db.execute(
                "SELECT * FROM outcome_version ORDER BY instrument_id,"
                " target_session, eligible_us, source_seq, close_int"):
            realized = realized_by_instrument.get(row["instrument_id"])
            if realized is None:
                continue
            if row["target_session"] not in realized:
                self._record_stray(
                    run_id, row,
                    "stamped session is not a realized session "
                    "(removed from the realized calendar)")

    # -- resolver ---------------------------------------------------------------
    def resolve(self, run_id, archive=None, actions=None, sessions=None):
        """Score every committed, unscored (or corrected) leg of a run.

        Outcomes come from ``outcome_version`` rows (ingest them first, or
        pass ``archive`` + ``sessions`` to ingest from the Archive here).
        ``actions`` (or the archive) supplies split actions for settlement.
        Returns the list of new score dicts appended by this call.
        """
        legs = self.db.execute(
            "SELECT * FROM leg WHERE run_id=? AND status='issued' ORDER BY"
            " origin_session, horizon", (run_id,)).fetchall()
        if archive is not None and sessions is not None:
            instruments = {leg["instrument_id"] for leg in legs}
            for instrument in instruments:
                self.ingest_outcomes_from_archive(archive, instrument, sessions)
        realized_by_instrument = {}
        if archive is not None:
            for instrument in {leg["instrument_id"] for leg in legs}:
                realized_by_instrument[instrument] = self._realized_calendar(
                    archive, instrument)
            # Stray prints (stamped with a non-realized session) are
            # bookkeeping-visible even when no leg targets that date.
            self._record_strays_for_run(run_id, realized_by_instrument)
        new_scores = []
        for leg in legs:
            score = self._resolve_leg(
                run_id, leg, archive=archive, actions=actions,
                realized=realized_by_instrument.get(leg["instrument_id"]))
            if score is not None:
                new_scores.append(score)
        if new_scores:
            self.checkpoint(run_id)
        return new_scores

    def _outcome_candidates(self, instrument_id, target_session):
        # Deterministic content order only: the surrogate outcome_id must
        # never decide which print is "latest" (ingest-order leakage).
        return self.db.execute(
            "SELECT * FROM outcome_version WHERE instrument_id=? AND"
            " target_session=? ORDER BY eligible_us, source_seq, close_int",
            (instrument_id, target_session)).fetchall()

    def _settlement_boundary_us(self, archive, target_session, instrument_id=None):
        """07:00 Chicago on the next session after target (realized calendar)."""
        if archive is not None:
            far = 1 << 62
            realized = cal.Calendar.from_archive(archive, far, instrument_id)
            nxt = realized.next_session(target_session)
            if nxt is not None:
                return cal.session_am_boundary_us(nxt)
        # Fallback: next calendar day 07:00 Chicago.
        from datetime import date, timedelta
        nxt = (date.fromisoformat(target_session) + timedelta(days=1)).isoformat()
        return cal.session_am_boundary_us(nxt)

    def _resolve_leg(self, run_id, leg, archive=None, actions=None,
                     realized=None):
        issue_row = self.db.execute(
            "SELECT * FROM issue WHERE run_id=? AND instrument_id=? AND"
            " origin_session=? AND rule=?",
            (run_id, leg["instrument_id"], leg["origin_session"], leg["rule"])).fetchone()
        if issue_row is None:
            raise NotCommittedError(
                f"no committed issue for {leg['origin_session']} in {run_id}")
        issue = json.loads(issue_row["issue_json"])
        leg_doc = json.loads(leg["leg_json"])
        # (a) The leg's target session is the one determined by the
        # ordinal rule + amendments AS COMMITTED AT ISSUE (stored on the
        # leg / in the issue).  The resolver never silently retargets it.
        target = leg["target_session"]
        if realized is None and archive is not None:
            realized = self._realized_calendar(archive, leg["instrument_id"])
        candidates = self._outcome_candidates(leg["instrument_id"], target)
        # (b) An outcome may score only if its session IS that target
        # session AND that session is a realized session in the realized
        # calendar.  A date removed by a closure notice is not a session,
        # so a print stamped with it can never score.
        if realized is not None and target not in realized:
            # (c) Every such print is a stray observation: recorded,
            # never scored, never silently dropped.
            for cand in candidates:
                self._record_stray(
                    run_id, cand,
                    "stamped session is not a realized session "
                    "(removed from the realized calendar)")
            return None  # unresolved: no realized outcome can exist yet
        # Settlement freeze: 07:00 Chicago on the next REALIZED session
        # after the (realized) target session.
        boundary = self._settlement_boundary_us(archive, target, leg["instrument_id"])
        frozen = [c for c in candidates if c["eligible_us"] < boundary]
        existing = self.db.execute(
            "SELECT * FROM score WHERE run_id=? AND instrument_id=? AND"
            " origin_session=? AND rule=? AND horizon=? ORDER BY version",
            (run_id, leg["instrument_id"], leg["origin_session"], leg["rule"],
             leg["horizon"])).fetchall()

        chosen = None
        kind = None
        version = None
        if not existing:
            if not frozen:
                return None  # unresolved: no proved close before the freeze
            chosen = frozen[-1]
            kind, version = "original", 1
        else:
            if not candidates:
                return None
            latest = candidates[-1]
            if latest["outcome_id"] == existing[-1]["outcome_id"]:
                return None
            if latest["eligible_us"] < boundary and existing[-1]["kind"] == "original":
                # A pre-freeze revision that arrived before any scoring would
                # have been the frozen value; if the original already scored a
                # different pre-freeze value, treat the new one as a
                # supplemental correction rather than rewriting history.
                pass
            chosen = latest
            kind, version = "supplemental", existing[-1]["version"] + 1

        # Settlement: target close into origin units via cumulative ratios
        # effective between origin and target, actions eligible at scoring
        # time (the chosen outcome's eligibility).
        action_list = actions
        if action_list is None and archive is not None:
            from .clock import visible_actions
            action_list = visible_actions(archive, chosen["eligible_us"] + 1,
                                          leg["instrument_id"])
        spot_int = issue["spot_int"]
        closes = {leg["origin_session"]: spot_int, target: chosen["close_int"]}
        table = compute_returns(closes, action_list or [])
        settled = table.settle(leg["origin_session"], target)
        if settled is None:
            settled = Fraction(chosen["close_int"])

        probs = [Decimal(u) / Decimal(MICRO) for u in leg_doc["probability_units"]]
        p_up = Decimal(leg_doc["p_up_units"]) / Decimal(MICRO)
        band = [ _frac_to_decimal(Fraction(leg_doc["band"]["lo_num"], leg_doc["band"]["lo_den"])),
                 _frac_to_decimal(Fraction(leg_doc["band"]["hi_num"], leg_doc["band"]["hi_den"])) ]
        result = scoring.score(Decimal(spot_int), [-6, -2, 2, 6], probs, p_up,
                               band, _frac_to_decimal(settled))
        score_doc = {
            "run_id": run_id,
            "instrument_id": leg["instrument_id"],
            "origin_session": leg["origin_session"],
            "horizon": leg["horizon"],
            "version": version,
            "kind": kind,
            "target_session": target,
            "outcome_key": _outcome_key_for_row(chosen),
            "outcome_close_int": chosen["close_int"],
            "settled_close": f"{settled.numerator}/{settled.denominator}",
            "bucket": result["bucket"],
            "bucket_index": result["bucket_index"],
            "up": result["up"],
            "brier": str(result["brier"]),
            "rps": result["rps"],
            "covered": result["covered"],
            "interval80": result["interval80"],
            "boundary_us": boundary,
        }
        score_hash = sha256_hex(canonical_bytes(score_doc))
        with self.db:
            self.db.execute(
                "INSERT INTO score VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (run_id, leg["instrument_id"], leg["origin_session"], leg["rule"],
                 leg["horizon"], version, kind, chosen["outcome_id"],
                 settled.numerator, settled.denominator,
                 canonical_bytes(score_doc).decode(), score_hash))
        score_doc["score_hash"] = score_hash
        return score_doc

    # -- checkpoint / restart ---------------------------------------------------
    def state_hash(self, run_id):
        issues = [r["issue_json"] for r in self.db.execute(
            "SELECT issue_json FROM issue WHERE run_id=? ORDER BY"
            " instrument_id, origin_session, rule", (run_id,))]
        scores = [r["score_json"] for r in self.db.execute(
            "SELECT score_json FROM score WHERE run_id=? ORDER BY"
            " instrument_id, origin_session, horizon, version", (run_id,))]
        payload = {"issues": [json.loads(s) for s in issues],
                   "scores": [json.loads(s) for s in scores]}
        return sha256_hex(canonical_bytes(payload))

    def checkpoint(self, run_id):
        last = self.db.execute(
            "SELECT origin_session FROM issue WHERE run_id=? ORDER BY seq DESC"
            " LIMIT 1", (run_id,)).fetchone()
        cursor = last["origin_session"] if last else ""
        state = self.state_hash(run_id)
        with self.db:
            self.db.execute(
                "INSERT INTO checkpoint VALUES (?,?,?,?)"
                " ON CONFLICT(run_id) DO UPDATE SET cursor=excluded.cursor,"
                " state_hash=excluded.state_hash, seq=excluded.seq",
                (run_id, cursor, state, self._next_seq()))
        return {"run_id": run_id, "cursor": cursor, "state_hash": state}

    def restart(self, run_id):
        """Verify manifest + checkpoint hash after reopening.  Returns True."""
        row = self.db.execute("SELECT * FROM run WHERE run_id=?", (run_id,)).fetchone()
        if row is None:
            raise ConflictError(f"unknown run {run_id}")
        manifest = json.loads(row["manifest"])
        if sha256_hex(canonical_bytes(manifest)) != row["manifest_hash"]:
            raise ConflictError("manifest hash mismatch on restart")
        cp = self.db.execute("SELECT * FROM checkpoint WHERE run_id=?",
                             (run_id,)).fetchone()
        if cp is not None and cp["state_hash"] != self.state_hash(run_id):
            raise ConflictError("checkpoint state hash mismatch on restart")
        # T4 audit fix (2026-11-29): state_hash covers issue/score JSON
        # only, so direct tampering with leg or outcome_version rows
        # was invisible to restart.  Cross-check the redundant copies:
        # each leg row's target/status columns against its leg_json,
        # and each score's recorded outcome key/close against the
        # current outcome_version row it scored.
        for leg in self.db.execute(
                "SELECT * FROM leg WHERE run_id=?", (run_id,)):
            doc = json.loads(leg["leg_json"])
            if leg["status"] != doc.get("status"):
                raise ConflictError(
                    "leg status mismatch on restart: "
                    f"{leg['origin_session']} h{leg['horizon']}")
            if leg["target_session"] != doc.get("target_session"):
                raise ConflictError(
                    "leg target mismatch on restart: "
                    f"{leg['origin_session']} h{leg['horizon']}")
        for srow in self.db.execute(
                "SELECT * FROM score WHERE run_id=?", (run_id,)):
            orow = self.db.execute(
                "SELECT * FROM outcome_version WHERE outcome_id=?",
                (srow["outcome_id"],)).fetchone()
            if orow is None:
                raise ConflictError(
                    "score references a missing outcome on restart: "
                    f"{srow['origin_session']} h{srow['horizon']}")
            sdoc = json.loads(srow["score_json"])
            if sdoc.get("outcome_key") != _outcome_key_for_row(orow):
                raise ConflictError(
                    "outcome content mismatch on restart: "
                    f"{srow['origin_session']} h{srow['horizon']}")
            if sdoc.get("outcome_close_int") != orow["close_int"]:
                raise ConflictError(
                    "outcome close mismatch on restart: "
                    f"{srow['origin_session']} h{srow['horizon']}")
        return True
