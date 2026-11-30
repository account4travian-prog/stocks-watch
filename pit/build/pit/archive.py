"""Sealed bitemporal research archive for the PIT replay (Worker A).

Implements the design's minimum schema and information contract:

* Four times are stored separately per fact version: effective period,
  release-evidence bounds (earliest / latest public), eligible time
  (release upper bound + declared observer delay, bounded below by parent
  eligibility for derived facts), and collected time.
* Evidence grades: ``timestamp_verified`` and ``day_verified`` are admitted
  to qualified reads; ``reconstructed`` facts are stored but excluded from
  qualified reads unless explicitly requested for diagnostics.
* As-of semantics: FIRST filter admitted evidence and
  ``eligible_us < cutoff`` (strictly before; equality defers the fact),
  THEN pick the last eligible revision per economic key in source
  sequence, THEN apply tombstones.  A later amendment therefore never
  discards an earlier version for cutoffs before the amendment's own
  eligibility.
* Ingestion is idempotent per unique source revision key: an identical
  retry is a no-op returning the existing fact id; conflicting bytes/value
  under the same source revision identity produce a quarantined version
  that is recorded but excluded from all qualified reads.
* Ambiguous same-sequence conflicts (fix F1, 2026-11-28): two or more
  DISTINCT (value_int, value_text, tombstone) payloads for one economic
  key at the same ``source_seq`` under DIFFERENT source revision keys are
  never resolved by ingest order.  The conflicting versions are marked
  quarantined, a gap row is recorded, and the key is excluded from
  ``visible_facts`` at every cutoff where the conflicting versions are
  the maximum-sequence eligible versions of the key.
* Missing companions (fix F2, 2026-11-28): a ``supersedes_id`` (or
  artifact / evidence reference) naming a nonexistent row is refused
  BEFORE insert with the typed :class:`UnknownSupersedesError` (a
  :class:`MissingParentError`) for supersedes, or :class:`IngestError`
  for artifact/evidence references; an orphaned correction also records
  a gap row.  No raw ``sqlite3`` exception escapes a public method:
  residual integrity failures are wrapped in the typed hierarchy.
* Seal digest (fix F3-seal, 2026-11-28): ``fact_digest`` is computed over
  CONTENT-canonical fact representations (source revision key + all
  content fields, with ``supersedes_id`` translated to the superseded
  fact's source revision key) sorted canonically.  Surrogate ``fact_id``
  values never enter the digest, so identical content ingested in a
  different order seals to the same ``manifest_hash``, while mutating
  any content field of a stored row still breaks verification.
* Raw source bytes live in a content-addressed store (SHA-256, write-once).

Types: times are integer microseconds UTC; prices are integer micro-USD;
ratios are integer micro-ratios.  Canonical JSON is
``json.dumps(..., sort_keys=True, separators=(",", ":"))`` throughout.

Python 3.12 standard library only.  No network.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
import time
from pathlib import Path

from .paths import resolve_data_path

SCHEMA_VERSION = "pit-archive-1"
DEFAULT_CODE_VERSION = "pit-replay-phase1-worker-a-1.0.0"

ADMITTED_GRADES = ("timestamp_verified", "day_verified")
ALL_GRADES = ADMITTED_GRADES + ("reconstructed",)


def canonical_json(obj) -> bytes:
    """Deterministic canonical JSON bytes."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _now_us() -> int:
    return time.time_ns() // 1000


# ---------------------------------------------------------------- errors


class ArchiveError(Exception):
    """Base class for archive errors."""


class EvidenceGradeError(ArchiveError, ValueError):
    """Unknown evidence grade."""


class IngestError(ArchiveError, ValueError):
    """Malformed fact ingestion request."""


class DependencyError(ArchiveError):
    """Dependency registration refused."""


class MissingParentError(DependencyError):
    """A named parent fact does not exist."""


class UnknownSupersedesError(MissingParentError):
    """A fact's ``supersedes_id`` names a fact that does not exist.

    This is the typed error for Finding F2 (orphaned correction /
    missing companion).  It subclasses :class:`MissingParentError` so
    existing handlers for missing-companion refusals catch it; callers
    may also catch it exactly.  It is raised BEFORE any insert, a gap
    row is recorded for the orphaned correction, and no partial fact
    row is left behind."""


class CycleError(DependencyError):
    """Registering the dependency would create a cycle."""


class FutureAncestorError(DependencyError):
    """A parent's eligible time is after the derived fact's eligible time."""


class ManifestError(ArchiveError):
    """Manifest missing, or verification failed."""


# ---------------------------------------------------------------- schema

_DDL = """
CREATE TABLE IF NOT EXISTS artifact (
    artifact_hash   TEXT PRIMARY KEY,
    source_id       TEXT,
    native_id       TEXT,
    uri             TEXT,
    retrieved_us    INTEGER,
    media_type      TEXT,
    license_class   TEXT,
    size_bytes      INTEGER NOT NULL,
    parser_version  TEXT
);
CREATE TABLE IF NOT EXISTS availability_evidence (
    evidence_id     INTEGER PRIMARY KEY,
    artifact_hash   TEXT NOT NULL REFERENCES artifact(artifact_hash),
    witness_uri     TEXT,
    witness_hash    TEXT,
    witness_method  TEXT,
    lower_bound_us  INTEGER,
    upper_bound_us  INTEGER,
    source_zone     TEXT,
    precision       TEXT,
    grade           TEXT NOT NULL,
    historical_capture INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS fact_version (
    fact_id             INTEGER PRIMARY KEY,
    instrument_id       TEXT NOT NULL,
    field               TEXT NOT NULL,
    economic_key        TEXT NOT NULL,
    value_int           INTEGER,
    value_text          TEXT,
    tombstone           INTEGER NOT NULL DEFAULT 0,
    units               TEXT,
    basis               TEXT,
    effective_start_us  INTEGER,
    effective_end_us    INTEGER,
    release_lower_us    INTEGER,
    release_upper_us    INTEGER NOT NULL,
    observer_delay_us   INTEGER NOT NULL DEFAULT 0,
    eligible_us         INTEGER NOT NULL,
    collected_us        INTEGER,
    source_id           TEXT,
    source_revision_key TEXT NOT NULL,
    source_seq          INTEGER NOT NULL,
    evidence_grade      TEXT NOT NULL,
    artifact_hash       TEXT REFERENCES artifact(artifact_hash),
    evidence_id         INTEGER REFERENCES availability_evidence(evidence_id),
    supersedes_id       INTEGER REFERENCES fact_version(fact_id),
    quarantined         INTEGER NOT NULL DEFAULT 0,
    quarantine_reason   TEXT
);
CREATE UNIQUE INDEX IF NOT EXISTS fact_revision_live
    ON fact_version(source_revision_key) WHERE quarantined = 0;
CREATE INDEX IF NOT EXISTS fact_asof
    ON fact_version(instrument_id, field, economic_key, eligible_us);
CREATE TABLE IF NOT EXISTS dependency (
    fact_id         INTEGER NOT NULL REFERENCES fact_version(fact_id),
    parent_fact_id  INTEGER NOT NULL REFERENCES fact_version(fact_id),
    delay_us        INTEGER NOT NULL DEFAULT 0,
    ordinal         INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (fact_id, parent_fact_id)
);
CREATE TABLE IF NOT EXISTS calendar_notice (
    notice_id       INTEGER PRIMARY KEY,
    calendar_id     TEXT NOT NULL,
    announced_us    INTEGER,
    eligible_us     INTEGER,
    affected_session TEXT NOT NULL,
    notice_kind     TEXT,
    artifact_hash   TEXT REFERENCES artifact(artifact_hash)
);
CREATE TABLE IF NOT EXISTS action (
    action_id       INTEGER PRIMARY KEY,
    instrument_id   TEXT NOT NULL,
    action_kind     TEXT NOT NULL,
    announced_us    INTEGER,
    eligible_us     INTEGER,
    effective_session TEXT,
    record_session  TEXT,
    distribution_session TEXT,
    ratio_micro     INTEGER,
    cash_micro_usd  INTEGER,
    artifact_hash   TEXT REFERENCES artifact(artifact_hash)
);
CREATE TABLE IF NOT EXISTS listing (
    listing_id      INTEGER PRIMARY KEY,
    instrument_id   TEXT NOT NULL,
    symbol          TEXT NOT NULL,
    venue           TEXT,
    valid_from_us   INTEGER,
    valid_to_us     INTEGER,
    eligible_us     INTEGER,
    artifact_hash   TEXT REFERENCES artifact(artifact_hash)
);
CREATE TABLE IF NOT EXISTS coverage (
    coverage_id     INTEGER PRIMARY KEY,
    source_id       TEXT NOT NULL,
    session_date    TEXT NOT NULL,
    instrument_id   TEXT,
    field           TEXT,
    expected_count  INTEGER,
    received_count  INTEGER,
    status          TEXT NOT NULL,
    first_observable_cutoff_us INTEGER
);
CREATE TABLE IF NOT EXISTS gap (
    gap_id          INTEGER PRIMARY KEY,
    source_id       TEXT,
    session_date    TEXT,
    instrument_id   TEXT,
    field           TEXT,
    reason          TEXT NOT NULL,
    impact          TEXT,
    first_observable_cutoff_us INTEGER,
    auditor_only_diagnosis TEXT
);
CREATE TABLE IF NOT EXISTS run (
    run_id          TEXT PRIMARY KEY,
    config_hash     TEXT,
    code_version    TEXT,
    environment_hash TEXT,
    manifest_hash   TEXT,
    trial_id        TEXT,
    evidence_grade  TEXT,
    created_us      INTEGER
);
CREATE TABLE IF NOT EXISTS origin (
    origin_id       INTEGER PRIMARY KEY,
    run_id          TEXT NOT NULL REFERENCES run(run_id),
    instrument_id   TEXT NOT NULL,
    origin_us       INTEGER NOT NULL,
    slice_hash      TEXT,
    feature_hash    TEXT,
    decision        TEXT,
    UNIQUE(run_id, instrument_id, origin_us)
);
CREATE TABLE IF NOT EXISTS issue (
    issue_id        INTEGER PRIMARY KEY,
    run_id          TEXT NOT NULL REFERENCES run(run_id),
    origin_id       INTEGER REFERENCES origin(origin_id),
    instrument_id   TEXT NOT NULL,
    rule_id         TEXT NOT NULL,
    simulated_issue_us INTEGER,
    real_execution_us  INTEGER,
    spot_micro_usd  INTEGER,
    unit_basis      TEXT,
    UNIQUE(run_id, instrument_id, origin_id, rule_id)
);
CREATE TABLE IF NOT EXISTS leg (
    leg_id          INTEGER PRIMARY KEY,
    issue_id        INTEGER NOT NULL REFERENCES issue(issue_id),
    horizon_sessions INTEGER NOT NULL,
    target_session  TEXT,
    target_rule     TEXT,
    cuts_json       TEXT,
    masses_json     TEXT,
    p_up_micro      INTEGER,
    band_low_micro_usd  INTEGER,
    band_high_micro_usd INTEGER,
    UNIQUE(issue_id, horizon_sessions)
);
CREATE TABLE IF NOT EXISTS outcome_version (
    outcome_id      INTEGER PRIMARY KEY,
    instrument_id   TEXT NOT NULL,
    target_session  TEXT NOT NULL,
    value_micro_usd INTEGER,
    basis           TEXT,
    eligible_us     INTEGER,
    source_fact_id  INTEGER REFERENCES fact_version(fact_id),
    supersedes_id   INTEGER REFERENCES outcome_version(outcome_id),
    quarantined     INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS score (
    score_id        INTEGER PRIMARY KEY,
    issue_id        INTEGER NOT NULL REFERENCES issue(issue_id),
    leg_id          INTEGER REFERENCES leg(leg_id),
    outcome_id      INTEGER REFERENCES outcome_version(outcome_id),
    scoring_version TEXT NOT NULL,
    score_json      TEXT,
    score_hash      TEXT,
    supersedes_id   INTEGER REFERENCES score(score_id)
);
CREATE TABLE IF NOT EXISTS checkpoint (
    checkpoint_id   INTEGER PRIMARY KEY,
    run_id          TEXT REFERENCES run(run_id),
    event_cursor    INTEGER NOT NULL,
    state_hash      TEXT NOT NULL,
    created_us      INTEGER
);
CREATE TABLE IF NOT EXISTS seal_manifest (
    manifest_hash   TEXT PRIMARY KEY,
    manifest_json   TEXT NOT NULL,
    sealed_us       INTEGER NOT NULL
);
"""

_FACT_DICT_KEYS = (
    "fact_id", "instrument_id", "field", "economic_key", "value_int",
    "value_text", "tombstone", "eligible_us", "source_seq", "evidence_grade",
    "artifact_hash",
)


def _fact_dict(row: sqlite3.Row, *, full: bool = False) -> dict:
    d = {k: row[k] for k in _FACT_DICT_KEYS}
    d["tombstone"] = bool(row["tombstone"])
    if full:
        d.update({
            "units": row["units"],
            "basis": row["basis"],
            "effective_start_us": row["effective_start_us"],
            "effective_end_us": row["effective_end_us"],
            "release_lower_us": row["release_lower_us"],
            "release_upper_us": row["release_upper_us"],
            "observer_delay_us": row["observer_delay_us"],
            "collected_us": row["collected_us"],
            "source_id": row["source_id"],
            "source_revision_key": row["source_revision_key"],
            "evidence_id": row["evidence_id"],
            "supersedes_id": row["supersedes_id"],
            "quarantined": bool(row["quarantined"]),
            "quarantine_reason": row["quarantine_reason"],
        })
    return d


SAME_SEQ_CONFLICT_REASON = "ambiguous same-sequence conflict"
ORPHANED_CORRECTION_REASON = "missing companion: orphaned correction"


def _value_triple(row) -> tuple:
    """The payload triple whose distinctness defines a conflict (F1)."""
    return (row["value_int"], row["value_text"], int(row["tombstone"]))


def _same_seq_conflict_ids(rows) -> set:
    """fact_ids that take part in an ambiguous same-sequence conflict.

    A row is flagged when another version of the same economic key has
    the SAME ``source_seq``, a DIFFERENT ``source_revision_key``, and a
    DIFFERENT (value_int, value_text, tombstone) triple.  Rows already
    quarantined with the conflict reason are always flagged.
    """
    flagged = set()
    rows = list(rows)
    for row in rows:
        if row["quarantined"] and (
                row["quarantine_reason"] or "") == SAME_SEQ_CONFLICT_REASON:
            flagged.add(row["fact_id"])
    for row in rows:
        for peer in rows:
            if peer["fact_id"] == row["fact_id"]:
                continue
            if (peer["source_seq"] == row["source_seq"]
                    and peer["source_revision_key"] != row["source_revision_key"]
                    and _value_triple(peer) != _value_triple(row)):
                flagged.add(row["fact_id"])
                break
    return flagged


def _payload_of(row: sqlite3.Row) -> tuple:
    """Canonical identity payload used for idempotence / conflict checks."""
    return (
        row["instrument_id"], row["field"], row["economic_key"],
        row["value_int"], row["value_text"], int(row["tombstone"]),
        row["effective_start_us"], row["effective_end_us"],
        row["release_lower_us"], row["release_upper_us"],
        row["observer_delay_us"], row["source_seq"], row["evidence_grade"],
        row["artifact_hash"], row["supersedes_id"],
    )


class Archive:
    """SQLite bitemporal store + content-addressed raw-byte store."""

    def __init__(self, db_path, cas_dir, code_version: str = DEFAULT_CODE_VERSION):
        self.db_path = resolve_data_path(db_path)
        self.cas_dir = resolve_data_path(cas_dir)
        self.code_version = code_version
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.cas_dir.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self.db_path))
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")
        self._conn.execute("PRAGMA synchronous = NORMAL")
        self._conn.executescript(_DDL)
        self._conn.commit()

    # -- constructors ---------------------------------------------------

    @classmethod
    def create(cls, db_path, cas_dir, code_version: str = DEFAULT_CODE_VERSION):
        return cls(db_path, cas_dir, code_version=code_version)

    @classmethod
    def open(cls, db_path, cas_dir, code_version: str = DEFAULT_CODE_VERSION):
        return cls(db_path, cas_dir, code_version=code_version)

    def close(self):
        self._conn.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False

    # -- content-addressed artifact store -------------------------------

    def _cas_path(self, artifact_hash: str) -> Path:
        return resolve_data_path(self.cas_dir / artifact_hash)

    def ingest_artifact(self, data: bytes, meta: dict | None = None) -> str:
        """Store raw bytes write-once by SHA-256; return the hex hash.

        Same bytes -> same hash, no rewrite of an existing object.
        ``meta`` may carry source_id, native_id, uri, retrieved_us,
        media_type, license_class, parser_version, and an ``evidence``
        dict (witness_uri, witness_hash, witness_method, lower_bound_us,
        upper_bound_us, source_zone, precision, grade,
        historical_capture).
        """
        if not isinstance(data, (bytes, bytearray)):
            raise IngestError("artifact data must be bytes")
        data = bytes(data)
        meta = dict(meta or {})
        artifact_hash = sha256_hex(data)
        path = self._cas_path(artifact_hash)
        if path.exists():
            if sha256_hex(path.read_bytes()) != artifact_hash:
                raise ArchiveError(f"CAS object corrupt at {path}")
            # write-once: never rewrite an existing object
        else:
            tmp = resolve_data_path(self.cas_dir / (artifact_hash + ".tmp"))
            tmp.write_bytes(data)
            tmp.replace(path)
        try:
            with self._conn:
                self._conn.execute(
                    """INSERT OR IGNORE INTO artifact
                       (artifact_hash, source_id, native_id, uri, retrieved_us,
                        media_type, license_class, size_bytes, parser_version)
                       VALUES (?,?,?,?,?,?,?,?,?)""",
                    (artifact_hash, meta.get("source_id"), meta.get("native_id"),
                     meta.get("uri"), meta.get("retrieved_us"),
                     meta.get("media_type"), meta.get("license_class"),
                     len(data), meta.get("parser_version")),
                )
                evidence = meta.get("evidence")
                if evidence:
                    self._insert_evidence(artifact_hash, evidence)
        except sqlite3.IntegrityError as exc:
            raise IngestError(
                f"artifact ingest refused (integrity): {exc}") from None
        return artifact_hash

    def _insert_evidence(self, artifact_hash: str, ev: dict) -> int:
        grade = ev.get("grade")
        if grade is not None and grade not in ALL_GRADES:
            raise EvidenceGradeError(f"unknown evidence grade {grade!r}")
        cur = self._conn.execute(
            """INSERT INTO availability_evidence
               (artifact_hash, witness_uri, witness_hash, witness_method,
                lower_bound_us, upper_bound_us, source_zone, precision,
                grade, historical_capture)
               VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (artifact_hash, ev.get("witness_uri"), ev.get("witness_hash"),
             ev.get("witness_method"), ev.get("lower_bound_us"),
             ev.get("upper_bound_us"), ev.get("source_zone"),
             ev.get("precision"), grade or "reconstructed",
             1 if ev.get("historical_capture") else 0),
        )
        return int(cur.lastrowid)

    def read_artifact(self, artifact_hash: str) -> bytes:
        path = self._cas_path(artifact_hash)
        data = path.read_bytes()
        if sha256_hex(data) != artifact_hash:
            raise ArchiveError(f"CAS object corrupt at {path}")
        return data

    # -- fact ingestion ---------------------------------------------------

    def ingest_fact(
        self,
        *,
        instrument_id: str,
        field: str,
        economic_key: str,
        source_seq: int,
        evidence_grade: str,
        release_upper_us: int,
        value_int: int | None = None,
        value_text: str | None = None,
        tombstone: bool = False,
        units: str | None = None,
        basis: str | None = None,
        effective_start_us: int | None = None,
        effective_end_us: int | None = None,
        release_lower_us: int | None = None,
        observer_delay_us: int = 0,
        collected_us: int | None = None,
        source_id: str | None = None,
        source_revision: str | None = None,
        source_revision_key: str | None = None,
        artifact_hash: str | None = None,
        evidence_id: int | None = None,
        supersedes_id: int | None = None,
        parent_fact_ids: list[int] | None = None,
        dependency_delay_us: int = 0,
    ) -> int:
        """Ingest one immutable fact version; return its fact_id.

        Eligible time is computed as ``release_upper_us + observer_delay_us``.
        If ``parent_fact_ids`` are given, eligibility is additionally bounded
        below by ``max(parent eligible) + dependency_delay_us`` and the
        computed eligible time must equal that bound exactly.

        Idempotence: the unique source revision key is
        ``source_revision_key`` if supplied, else
        ``"<source_id>:<source_revision>"``.  An identical retry returns the
        existing fact_id with no new row.  A conflicting payload under the
        same key is stored as a quarantined version and its (new) fact_id
        is returned; quarantined versions never appear in qualified reads.
        """
        if evidence_grade not in ALL_GRADES:
            raise EvidenceGradeError(f"unknown evidence grade {evidence_grade!r}")
        if release_lower_us is not None and release_lower_us > release_upper_us:
            raise IngestError("release_lower_us after release_upper_us")
        if observer_delay_us < 0 or dependency_delay_us < 0:
            raise IngestError("delays must be non-negative")
        if not tombstone and value_int is None and value_text is None:
            raise IngestError("a non-tombstone fact needs a value")
        if source_revision_key is None:
            if source_id is None or source_revision is None:
                raise IngestError(
                    "need source_revision_key or source_id + source_revision")
            source_revision_key = f"{source_id}:{source_revision}"
        eligible_us = int(release_upper_us) + int(observer_delay_us)

        parent_ids = list(parent_fact_ids or [])
        if len(set(parent_ids)) != len(parent_ids):
            raise DependencyError("duplicate parent fact ids")
        # F2: validate every row reference BEFORE insert, so a dangling
        # reference is a typed refusal (never a raw sqlite3 FK error).
        if supersedes_id is not None:
            target = self._conn.execute(
                "SELECT fact_id FROM fact_version WHERE fact_id = ?",
                (supersedes_id,)).fetchone()
            if target is None:
                with self._conn:
                    self._insert_gap_row(
                        reason=ORPHANED_CORRECTION_REASON,
                        source_id=source_id, session_date=economic_key,
                        instrument_id=instrument_id, field=field,
                        impact=(
                            "orphaned correction refused: supersedes_id "
                            f"{supersedes_id} references a nonexistent fact; "
                            f"no value admitted for economic key "
                            f"{economic_key!r}"),
                        first_observable_cutoff_us=eligible_us)
                raise UnknownSupersedesError(
                    f"supersedes_id {supersedes_id} does not exist: "
                    "orphaned correction (missing companion) refused")
        if artifact_hash is not None:
            found = self._conn.execute(
                "SELECT artifact_hash FROM artifact WHERE artifact_hash = ?",
                (artifact_hash,)).fetchone()
            if found is None:
                raise IngestError(
                    f"artifact_hash {artifact_hash!r} does not exist: "
                    "ingest the artifact before referencing it")
        if evidence_id is not None:
            found = self._conn.execute(
                "SELECT evidence_id, grade, upper_bound_us "
                "FROM availability_evidence "
                "WHERE evidence_id = ?", (evidence_id,)).fetchone()
            if found is None:
                raise IngestError(
                    f"evidence_id {evidence_id} does not exist")
            # T4 audit fix (2026-11-29): a fact may not claim a stronger
            # grade, or an earlier public bound, than the evidence row it
            # cites.  Before this check the grade was a caller-asserted
            # label: a fact citing reconstructed evidence could be
            # admitted as timestamp_verified, and a fact could be made
            # eligible before its own evidence's upper bound.
            if found["grade"] is not None and found["grade"] != evidence_grade:
                raise IngestError(
                    f"evidence grade {found['grade']!r} does not match "
                    f"fact evidence_grade {evidence_grade!r}: a fact may "
                    "not claim a stronger grade than its evidence")
            if (found["upper_bound_us"] is not None
                    and int(release_upper_us) < int(found["upper_bound_us"])):
                raise IngestError(
                    f"release_upper_us {int(release_upper_us)} precedes "
                    f"the cited evidence's upper_bound_us "
                    f"{int(found['upper_bound_us'])}: eligibility may not "
                    "precede the evidence bound")
        if parent_ids:
            parents = self._fetch_facts(parent_ids)
            expected = max(p["eligible_us"] for p in parents) + int(dependency_delay_us)
            if any(p["eligible_us"] > eligible_us for p in parents):
                raise FutureAncestorError(
                    "a parent is eligible after the derived fact's eligible time")
            if eligible_us != expected:
                raise DependencyError(
                    f"derived eligible_us {eligible_us} != max(parent eligible) "
                    f"+ delay = {expected}")

        new_payload = (
            instrument_id, field, economic_key, value_int, value_text,
            1 if tombstone else 0, effective_start_us, effective_end_us,
            release_lower_us, int(release_upper_us), int(observer_delay_us),
            int(source_seq), evidence_grade, artifact_hash, supersedes_id,
        )
        insert_params = (
            instrument_id, field, economic_key, value_int, value_text,
            1 if tombstone else 0, units, basis, effective_start_us,
            effective_end_us, release_lower_us, int(release_upper_us),
            int(observer_delay_us), eligible_us,
            collected_us if collected_us is not None else _now_us(),
            source_id, source_revision_key, int(source_seq), evidence_grade,
            artifact_hash, evidence_id, supersedes_id)
        try:
            with self._conn:
                rows_by_key = self._conn.execute(
                    "SELECT * FROM fact_version WHERE source_revision_key = ?",
                    (source_revision_key,),
                ).fetchall()
                for row in rows_by_key:
                    if _payload_of(row) == new_payload:
                        # Identical retry: no-op, even if the existing
                        # version is quarantined (a retry must never
                        # resurrect one side of a conflict as live).
                        return int(row["fact_id"])
                live_existing = next(
                    (r for r in rows_by_key if not r["quarantined"]), None)
                if live_existing is not None:
                    cur = self._conn.execute(
                        """INSERT INTO fact_version
                           (instrument_id, field, economic_key, value_int, value_text,
                            tombstone, units, basis, effective_start_us, effective_end_us,
                            release_lower_us, release_upper_us, observer_delay_us,
                            eligible_us, collected_us, source_id, source_revision_key,
                            source_seq, evidence_grade, artifact_hash, evidence_id,
                            supersedes_id, quarantined, quarantine_reason)
                           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,1,?)""",
                        (*insert_params,
                         "conflicting payload under same source revision key"),
                    )
                    return int(cur.lastrowid)
                # F1: same-sequence conflict against OTHER revision keys.
                peers = self._conn.execute(
                    "SELECT * FROM fact_version WHERE instrument_id = ? "
                    "AND field = ? AND economic_key = ? AND source_seq = ? "
                    "AND source_revision_key != ?",
                    (instrument_id, field, economic_key, int(source_seq),
                     source_revision_key),
                ).fetchall()
                new_triple = (value_int, value_text, 1 if tombstone else 0)
                distinct = {_value_triple(p) for p in peers}
                distinct.add(new_triple)
                if peers and len(distinct) >= 2:
                    for peer in peers:
                        if not peer["quarantined"]:
                            self._conn.execute(
                                "UPDATE fact_version SET quarantined = 1, "
                                "quarantine_reason = ? WHERE fact_id = ?",
                                (SAME_SEQ_CONFLICT_REASON, peer["fact_id"]))
                    self._insert_gap_row(
                        reason=SAME_SEQ_CONFLICT_REASON,
                        source_id=source_id, session_date=economic_key,
                        instrument_id=instrument_id, field=field,
                        impact=(
                            "economic key excluded from qualified reads: "
                            f"{len(distinct)} distinct values at "
                            f"source_seq {int(source_seq)} for economic key "
                            f"{economic_key!r}"),
                        first_observable_cutoff_us=eligible_us)
                    cur = self._conn.execute(
                        """INSERT INTO fact_version
                           (instrument_id, field, economic_key, value_int, value_text,
                            tombstone, units, basis, effective_start_us, effective_end_us,
                            release_lower_us, release_upper_us, observer_delay_us,
                            eligible_us, collected_us, source_id, source_revision_key,
                            source_seq, evidence_grade, artifact_hash, evidence_id,
                            supersedes_id, quarantined, quarantine_reason)
                           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,1,?)""",
                        (*insert_params, SAME_SEQ_CONFLICT_REASON),
                    )
                    return int(cur.lastrowid)
                cur = self._conn.execute(
                    """INSERT INTO fact_version
                       (instrument_id, field, economic_key, value_int, value_text,
                        tombstone, units, basis, effective_start_us, effective_end_us,
                        release_lower_us, release_upper_us, observer_delay_us,
                        eligible_us, collected_us, source_id, source_revision_key,
                        source_seq, evidence_grade, artifact_hash, evidence_id,
                        supersedes_id, quarantined)
                       VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,0)""",
                    insert_params,
                )
                fact_id = int(cur.lastrowid)
                if parent_ids:
                    for ordinal, pid in enumerate(parent_ids):
                        self._conn.execute(
                            "INSERT INTO dependency (fact_id, parent_fact_id, delay_us, ordinal) "
                            "VALUES (?,?,?,?)",
                            (fact_id, pid, int(dependency_delay_us), ordinal),
                        )
        except sqlite3.IntegrityError as exc:
            # F2 belt-and-braces: no raw sqlite3 error escapes ingest.
            raise IngestError(f"ingest refused (integrity): {exc}") from None
        return fact_id

    def _insert_gap_row(self, *, reason, source_id=None, session_date=None,
                        instrument_id=None, field=None, impact=None,
                        first_observable_cutoff_us=None) -> int:
        """Insert a gap row (deduplicated on its identifying fields).

        Observer-visible fields only: the auditor-only diagnosis column
        is never populated by internal refusal paths.  The caller owns
        the transaction (this helper does not commit).
        """
        existing = self._conn.execute(
            "SELECT gap_id FROM gap WHERE reason = ? AND source_id IS ? "
            "AND session_date IS ? AND instrument_id IS ? AND field IS ?",
            (reason, source_id, session_date, instrument_id, field),
        ).fetchone()
        if existing is not None:
            return int(existing["gap_id"])
        cur = self._conn.execute(
            """INSERT INTO gap
               (source_id, session_date, instrument_id, field, reason,
                impact, first_observable_cutoff_us, auditor_only_diagnosis)
               VALUES (?,?,?,?,?,?,?,NULL)""",
            (source_id, session_date, instrument_id, field, reason, impact,
             first_observable_cutoff_us),
        )
        return int(cur.lastrowid)

    def _fetch_facts(self, fact_ids: list[int]) -> list[sqlite3.Row]:
        rows = []
        for fid in fact_ids:
            row = self._conn.execute(
                "SELECT * FROM fact_version WHERE fact_id = ?", (fid,)).fetchone()
            if row is None:
                raise MissingParentError(f"parent fact {fid} does not exist")
            rows.append(row)
        return rows

    # -- dependencies -----------------------------------------------------

    def register_dependency(self, fact_id: int, parent_ids, delay_us: int = 0) -> None:
        """Register ordered parents for a derived fact.

        Enforces: derived eligible time == max(parent eligible) + delay.
        Refuses missing parents (MissingParentError), cycles (CycleError),
        and any parent eligible after the derived fact (FutureAncestorError)
        with typed errors.
        """
        parent_ids = list(parent_ids)
        if delay_us < 0:
            raise DependencyError("delay must be non-negative")
        derived_rows = self._fetch_facts([fact_id])
        derived = derived_rows[0]
        parents = self._fetch_facts(parent_ids)  # raises MissingParentError
        # Cycle check: walking ancestors of each parent must never reach fact_id.
        for pid in parent_ids:
            stack, seen = [pid], set()
            while stack:
                node = stack.pop()
                if node == fact_id:
                    raise CycleError(
                        f"dependency {fact_id} -> {pid} would create a cycle")
                if node in seen:
                    continue
                seen.add(node)
                stack.extend(
                    r["parent_fact_id"] for r in self._conn.execute(
                        "SELECT parent_fact_id FROM dependency WHERE fact_id = ?",
                        (node,)))
        if any(p["eligible_us"] > derived["eligible_us"] for p in parents):
            raise FutureAncestorError(
                "a parent is eligible after the derived fact's eligible time")
        expected = max(p["eligible_us"] for p in parents) + int(delay_us)
        if derived["eligible_us"] != expected:
            raise DependencyError(
                f"derived eligible_us {derived['eligible_us']} != max(parent "
                f"eligible) + delay = {expected}")
        try:
            with self._conn:
                for ordinal, pid in enumerate(parent_ids):
                    self._conn.execute(
                        "INSERT OR IGNORE INTO dependency "
                        "(fact_id, parent_fact_id, delay_us, ordinal) VALUES (?,?,?,?)",
                        (fact_id, pid, int(delay_us), ordinal),
                    )
        except sqlite3.IntegrityError as exc:
            raise DependencyError(
                f"dependency registration refused (integrity): {exc}"
            ) from None

    # -- as-of query --------------------------------------------------------

    def visible_facts(self, cutoff_us, instrument_id=None, field=None,
                      include_reconstructed: bool = False) -> list[dict]:
        """Winning facts visible strictly before ``cutoff_us``.

        FIRST filter: admitted evidence grades only (plus reconstructed
        when ``include_reconstructed`` is set for diagnostics) and
        ``eligible_us < cutoff_us`` (strict; equality defers the fact).
        THEN, per economic key, the last eligible revision in source
        sequence wins.  Tombstone winners remove their key from the result.
        Quarantined versions are never returned as winners — with one
        deliberate exception in the pooling below: versions quarantined
        for an ambiguous same-sequence conflict (F1) stay in the eligible
        pool as BLOCKERS.  Per key, if the versions at the maximum
        eligible ``source_seq`` carry two or more DISTINCT
        (value_int, value_text, tombstone) triples, the key is excluded
        entirely (no coin-flip winner, no fallback to a lower sequence).
        If only one distinct triple stands at the maximum sequence —
        e.g. only one side of a conflict is eligible yet, or a higher
        unambiguous revision superseded the conflict — that version wins
        normally.  This is computed from the eligible pool at query time,
        so the result never depends on ingest order.
        """
        grades = list(ADMITTED_GRADES)
        if include_reconstructed:
            grades.append("reconstructed")
        sql = ("SELECT * FROM fact_version WHERE (quarantined = 0 "
               "OR quarantine_reason = ?) "
               "AND eligible_us < ? AND evidence_grade IN (%s)"
               % ",".join("?" * len(grades)))
        params: list = [SAME_SEQ_CONFLICT_REASON, int(cutoff_us), *grades]
        if instrument_id is not None:
            sql += " AND instrument_id = ?"
            params.append(instrument_id)
        if field is not None:
            sql += " AND field = ?"
            params.append(field)
        rows = self._conn.execute(sql, params).fetchall()
        by_key: dict[tuple, list] = {}
        for row in rows:
            key = (row["instrument_id"], row["field"], row["economic_key"])
            by_key.setdefault(key, []).append(row)
        winners: dict[tuple, sqlite3.Row] = {}
        for key, group in by_key.items():
            max_seq = max(r["source_seq"] for r in group)
            at_max = [r for r in group if r["source_seq"] == max_seq]
            if len({_value_triple(r) for r in at_max}) >= 2:
                continue  # ambiguous same-sequence conflict: key excluded
            # T4 audit fix (2026-11-29): identical-triple ties at the
            # maximum sequence are broken on CONTENT (latest eligible
            # bound, then source revision key), never on the surrogate
            # fact_id.  Breaking on fact_id made the winner's
            # eligible_us -- and everything derived from it, e.g. the
            # content-derived action IDs in pit.clock -- depend on
            # ingest order, contradicting this method's contract.
            winners[key] = max(at_max, key=lambda r: (
                r["eligible_us"], r["source_revision_key"]))
        out = [_fact_dict(r) for r in winners.values() if not r["tombstone"]]
        out.sort(key=lambda d: (d["instrument_id"], d["field"], d["economic_key"]))
        return out

    def fact_history(self, instrument_id, field, economic_key) -> list[dict]:
        """All versions of one economic key, ordered by source sequence.

        Includes tombstones and quarantined versions (flagged), for
        resolver / auditor use.  Versions taking part in an ambiguous
        same-sequence conflict (F1) are flagged with ``quarantined``
        True plus ``conflict`` and ``same_sequence_conflict`` True,
        whether the flag was persisted at ingest or is detected here.
        """
        rows = self._conn.execute(
            "SELECT * FROM fact_version WHERE instrument_id = ? AND field = ? "
            "AND economic_key = ? ORDER BY source_seq ASC, fact_id ASC",
            (instrument_id, field, economic_key),
        ).fetchall()
        conflict_ids = _same_seq_conflict_ids(rows)
        out = []
        for r in rows:
            d = _fact_dict(r, full=True)
            flagged = r["fact_id"] in conflict_ids
            d["conflict"] = flagged
            d["same_sequence_conflict"] = flagged
            if flagged:
                d["quarantined"] = True
                if not d["quarantine_reason"]:
                    d["quarantine_reason"] = SAME_SEQ_CONFLICT_REASON
            out.append(d)
        return out

    # -- coverage / gaps ----------------------------------------------------

    def record_coverage(self, *, source_id, session_date, status,
                        instrument_id=None, field=None, expected_count=None,
                        received_count=None, first_observable_cutoff_us=None) -> int:
        with self._conn:
            cur = self._conn.execute(
                """INSERT INTO coverage
                   (source_id, session_date, instrument_id, field,
                    expected_count, received_count, status,
                    first_observable_cutoff_us)
                   VALUES (?,?,?,?,?,?,?,?)""",
                (source_id, session_date, instrument_id, field, expected_count,
                 received_count, status, first_observable_cutoff_us),
            )
        return int(cur.lastrowid)

    def record_gap(self, *, reason, source_id=None, session_date=None,
                   instrument_id=None, field=None, impact=None,
                   first_observable_cutoff_us=None,
                   auditor_only_diagnosis=None) -> int:
        """Record a gap.  ``auditor_only_diagnosis`` is kept in its own
        column, separate from the observer-visible reason/impact fields,
        and is never part of a qualified read."""
        with self._conn:
            cur = self._conn.execute(
                """INSERT INTO gap
                   (source_id, session_date, instrument_id, field, reason,
                    impact, first_observable_cutoff_us, auditor_only_diagnosis)
                   VALUES (?,?,?,?,?,?,?,?)""",
                (source_id, session_date, instrument_id, field, reason, impact,
                 first_observable_cutoff_us, auditor_only_diagnosis),
            )
        return int(cur.lastrowid)

    # -- manifest / seal ----------------------------------------------------

    def _fact_digest(self) -> str:
        """Content-canonical digest of every fact version (F3-seal).

        Each fact is represented by its source revision key and ALL
        content fields; the surrogate ``fact_id`` and the wall-clock
        ``collected_us`` never enter, and ``supersedes_id`` is translated
        to the superseded fact's source revision key.  Representations
        are sorted by their own canonical bytes, so identical content
        ingested in a different order digests identically, while any
        mutation of a stored content field changes the digest.
        """
        rows = self._conn.execute("SELECT * FROM fact_version").fetchall()
        revision_by_id = {r["fact_id"]: r["source_revision_key"] for r in rows}
        reps = []
        for r in rows:
            reps.append({
                "source_revision_key": r["source_revision_key"],
                "instrument_id": r["instrument_id"],
                "field": r["field"],
                "economic_key": r["economic_key"],
                "value_int": r["value_int"],
                "value_text": r["value_text"],
                "tombstone": int(r["tombstone"]),
                "units": r["units"],
                "basis": r["basis"],
                "effective_start_us": r["effective_start_us"],
                "effective_end_us": r["effective_end_us"],
                "release_lower_us": r["release_lower_us"],
                "release_upper_us": r["release_upper_us"],
                "observer_delay_us": r["observer_delay_us"],
                "eligible_us": r["eligible_us"],
                "source_id": r["source_id"],
                "source_seq": r["source_seq"],
                "evidence_grade": r["evidence_grade"],
                "artifact_hash": r["artifact_hash"],
                "supersedes_revision_key": (
                    revision_by_id.get(r["supersedes_id"])
                    if r["supersedes_id"] is not None else None),
                "quarantined": int(r["quarantined"]),
                "quarantine_reason": r["quarantine_reason"],
            })
        reps.sort(key=lambda rep: canonical_json(rep))
        return sha256_hex(canonical_json(reps))

    def _table_digest(self, table: str, columns: str) -> str | None:
        rows = self._conn.execute(
            f"SELECT {columns} FROM {table} ORDER BY 1 ASC").fetchall()
        if not rows:
            return None
        return sha256_hex(canonical_json([dict(r) for r in rows]))

    def _build_manifest(self) -> dict:
        artifact_hashes = sorted(
            r["artifact_hash"] for r in self._conn.execute(
                "SELECT artifact_hash FROM artifact"))
        fact_count = self._conn.execute(
            "SELECT COUNT(*) AS n FROM fact_version").fetchone()["n"]
        manifest = {
            "schema_version": SCHEMA_VERSION,
            "code_version": self.code_version,
            "artifact_hashes": artifact_hashes,
            "fact_count": int(fact_count),
            "fact_digest": self._fact_digest(),
        }
        calendar_hash = self._table_digest(
            "calendar_notice",
            "notice_id, calendar_id, announced_us, eligible_us, "
            "affected_session, notice_kind, artifact_hash")
        if calendar_hash is not None:
            manifest["calendar_hash"] = calendar_hash
        symbol_map_hash = self._table_digest(
            "listing",
            "listing_id, instrument_id, symbol, venue, valid_from_us, "
            "valid_to_us, eligible_us, artifact_hash")
        if symbol_map_hash is not None:
            manifest["symbol_map_hash"] = symbol_map_hash
        return manifest

    def seal(self) -> dict:
        """Compute and store the canonical manifest; return it with its hash."""
        manifest = self._build_manifest()
        manifest_hash = sha256_hex(canonical_json(manifest))
        with self._conn:
            self._conn.execute(
                "INSERT OR REPLACE INTO seal_manifest "
                "(manifest_hash, manifest_json, sealed_us) VALUES (?,?,?)",
                (manifest_hash, canonical_json(manifest).decode("utf-8"), _now_us()),
            )
        result = dict(manifest)
        result["manifest_hash"] = manifest_hash
        return result

    def verify_manifest(self) -> bool:
        """Recompute the manifest and compare with the stored seal.

        Also re-hashes every CAS object.  Raises ManifestError on any
        mismatch (tamper detection); returns True when the seal holds.
        """
        row = self._conn.execute(
            "SELECT manifest_hash, manifest_json FROM seal_manifest "
            "ORDER BY sealed_us DESC LIMIT 1").fetchone()
        if row is None:
            raise ManifestError("no seal stored")
        stored = json.loads(row["manifest_json"])
        recomputed = self._build_manifest()
        if recomputed != stored:
            raise ManifestError("manifest mismatch: archive contents changed since seal")
        if sha256_hex(canonical_json(stored)) != row["manifest_hash"]:
            raise ManifestError("stored manifest hash does not match its bytes")
        for artifact_hash in stored["artifact_hashes"]:
            path = self._cas_path(artifact_hash)
            if not path.exists():
                raise ManifestError(f"CAS object missing: {artifact_hash}")
            if sha256_hex(path.read_bytes()) != artifact_hash:
                raise ManifestError(f"CAS object corrupt: {artifact_hash}")
        return True
