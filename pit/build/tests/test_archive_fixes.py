"""Fix arm A regression tests: F1 (same-sequence conflict), F2 (orphaned
supersedes), F3-seal (order-independent fact digest).

Reproduces the checker scenarios from CHECKER-REPORT.md against the
fixed ``pit/archive.py``.  Stdlib unittest, synthetic fixtures only.

Run from the build root:
    python3 -m unittest tests.test_archive_fixes -v
"""

import shutil
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pit.archive import (  # noqa: E402
    Archive,
    ArchiveError,
    IngestError,
    UnknownSupersedesError,
)
from pit.paths import BUILD_ROOT  # noqa: E402

INST = "INST-FIX-001"
T0 = 1_700_000_000_000_000


class FixCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix=".tmp-fix-", dir=BUILD_ROOT))
        self._open = []

    def tearDown(self):
        for arc in self._open:
            try:
                arc.close()
            except Exception:
                pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def make_archive(self, name):
        root = self.tmp / name
        root.mkdir(parents=True, exist_ok=True)
        arc = Archive.create(root / "a.sqlite", root / "cas")
        self._open.append(arc)
        return arc

    def gaps(self, arc):
        return arc._conn.execute("SELECT * FROM gap").fetchall()


class TestF1SameSequenceConflict(FixCase):
    def _conflict_archive(self, name, order):
        arc = self.make_archive(name)
        vals = {"a": 100_000000, "b": 200_000000}
        for tag in order:
            arc.ingest_fact(
                instrument_id=INST, field="close", economic_key="2025-04-07",
                value_int=vals[tag], source_seq=7,
                evidence_grade="timestamp_verified",
                release_upper_us=T0 + 10, source_id="SYN",
                source_revision=f"seq7-{tag}")
        return arc

    def test_conflict_both_orders_key_absent_quarantined_gapped(self):
        digests = []
        for name, order in (("ab", ("a", "b")), ("ba", ("b", "a"))):
            arc = self._conflict_archive(name, order)
            # Key excluded from visible_facts — no winner in either order.
            self.assertEqual(
                arc.visible_facts(T0 + 100, INST, "close"), [],
                f"order {order}: conflicted key must be absent")
            # Both conflicting versions flagged in history.
            hist = arc.fact_history(INST, "close", "2025-04-07")
            self.assertEqual(len(hist), 2)
            for h in hist:
                self.assertTrue(h["quarantined"], h)
                self.assertTrue(h["conflict"], h)
                self.assertTrue(h["same_sequence_conflict"], h)
            # A gap row records the conflict (observer-visible reason).
            rows = [g for g in self.gaps(arc)
                    if "same-sequence" in g["reason"]]
            self.assertEqual(len(rows), 1, [dict(g) for g in self.gaps(arc)])
            self.assertIsNone(rows[0]["auditor_only_diagnosis"])
            digests.append(arc.seal()["fact_digest"])
        # Ingest order must not matter for the content digest either.
        self.assertEqual(digests[0], digests[1])

    def test_single_side_eligible_before_other_side_still_visible(self):
        # Same seq, conflicting values, but different eligibility: at a
        # cutoff where only one side is eligible there is no ambiguity.
        arc = self.make_archive("staggered")
        arc.ingest_fact(
            instrument_id=INST, field="close", economic_key="2025-04-07",
            value_int=100_000000, source_seq=7,
            evidence_grade="timestamp_verified", release_upper_us=T0 + 10,
            source_id="SYN", source_revision="stag-a")
        arc.ingest_fact(
            instrument_id=INST, field="close", economic_key="2025-04-07",
            value_int=200_000000, source_seq=7,
            evidence_grade="timestamp_verified", release_upper_us=T0 + 5000,
            source_id="SYN", source_revision="stag-b")
        self.assertEqual(
            [f["value_int"] for f in arc.visible_facts(T0 + 100, INST, "close")],
            [100_000000])
        # Once both are eligible, the key is excluded.
        self.assertEqual(arc.visible_facts(T0 + 6000, INST, "close"), [])

    def test_higher_unambiguous_sequence_resolves_conflict(self):
        arc = self._conflict_archive("resolved", ("a", "b"))
        arc.ingest_fact(
            instrument_id=INST, field="close", economic_key="2025-04-07",
            value_int=300_000000, source_seq=8,
            evidence_grade="timestamp_verified", release_upper_us=T0 + 20,
            source_id="SYN", source_revision="seq8-winner")
        self.assertEqual(
            [f["value_int"] for f in arc.visible_facts(T0 + 100, INST, "close")],
            [300_000000])

    def test_identical_values_same_seq_different_keys_not_a_conflict(self):
        arc = self.make_archive("same-value")
        for tag in ("a", "b"):
            arc.ingest_fact(
                instrument_id=INST, field="close", economic_key="2025-04-07",
                value_int=100_000000, source_seq=7,
                evidence_grade="timestamp_verified",
                release_upper_us=T0 + 10, source_id="SYN",
                source_revision=f"same-{tag}")
        self.assertEqual(
            [f["value_int"] for f in arc.visible_facts(T0 + 100, INST, "close")],
            [100_000000])
        self.assertEqual(
            [g for g in self.gaps(arc) if "same-sequence" in g["reason"]], [])


class TestF2OrphanedSupersedes(FixCase):
    def test_unknown_supersedes_typed_error_gap_no_partial_row(self):
        arc = self.make_archive("orphan")
        with self.assertRaises(UnknownSupersedesError) as cm:
            arc.ingest_fact(
                instrument_id=INST, field="trade", economic_key="T-2002",
                value_int=55_000000, source_seq=2,
                evidence_grade="timestamp_verified",
                release_upper_us=T0 + 2000, source_id="SYN",
                source_revision="corr-without-original",
                supersedes_id=999999)
        # Exact typed error, in the ArchiveError hierarchy, and NOT a
        # raw sqlite3 error.
        self.assertIs(type(cm.exception), UnknownSupersedesError)
        self.assertIsInstance(cm.exception, ArchiveError)
        self.assertNotIsInstance(cm.exception, sqlite3.IntegrityError)
        self.assertNotIsInstance(cm.exception, sqlite3.Error)
        # Gap recorded for the orphaned correction; no partial fact row.
        rows = [g for g in self.gaps(arc)
                if "orphaned correction" in g["reason"]]
        self.assertEqual(len(rows), 1, [dict(g) for g in self.gaps(arc)])
        self.assertIsNone(rows[0]["auditor_only_diagnosis"])
        n = arc._conn.execute(
            "SELECT COUNT(*) AS n FROM fact_version").fetchone()["n"]
        self.assertEqual(n, 0)
        self.assertEqual(arc.fact_history(INST, "trade", "T-2002"), [])

    def test_unknown_artifact_and_evidence_refs_are_typed(self):
        arc = self.make_archive("bad-refs")
        with self.assertRaises(IngestError):
            arc.ingest_fact(
                instrument_id=INST, field="close", economic_key="2025-04-07",
                value_int=1_000000, source_seq=1,
                evidence_grade="timestamp_verified",
                release_upper_us=T0 + 10, source_id="SYN",
                source_revision="bad-artifact", artifact_hash="0" * 64)
        with self.assertRaises(IngestError):
            arc.ingest_fact(
                instrument_id=INST, field="close", economic_key="2025-04-07",
                value_int=1_000000, source_seq=1,
                evidence_grade="timestamp_verified",
                release_upper_us=T0 + 10, source_id="SYN",
                source_revision="bad-evidence", evidence_id=424242)
        n = arc._conn.execute(
            "SELECT COUNT(*) AS n FROM fact_version").fetchone()["n"]
        self.assertEqual(n, 0)

    def test_valid_supersedes_still_ingests(self):
        arc = self.make_archive("valid-supersedes")
        v1 = arc.ingest_fact(
            instrument_id=INST, field="close", economic_key="2025-04-07",
            value_int=100_000000, source_seq=1,
            evidence_grade="timestamp_verified", release_upper_us=T0 + 10,
            source_id="SYN", source_revision="orig")
        v2 = arc.ingest_fact(
            instrument_id=INST, field="close", economic_key="2025-04-07",
            value_int=101_000000, source_seq=2,
            evidence_grade="timestamp_verified", release_upper_us=T0 + 20,
            source_id="SYN", source_revision="corr", supersedes_id=v1)
        self.assertNotEqual(v1, v2)
        self.assertEqual(
            [f["value_int"] for f in arc.visible_facts(T0 + 100, INST, "close")],
            [101_000000])


class TestF3SealOrderIndependence(FixCase):
    FACTS = [
        dict(field="session", economic_key="2025-01-06",
             value_text="regular", source_seq=1, source_revision="sess-1",
             evidence_grade="day_verified"),
        dict(field="close", economic_key="2025-01-06",
             value_int=100_000000, source_seq=2, source_revision="close-1"),
        dict(field="close", economic_key="2025-01-07",
             value_int=101_000000, source_seq=3, source_revision="close-2"),
        dict(field="action", economic_key="2025-01-07",
             value_int=2_000000, source_seq=4, source_revision="split-1"),
        dict(field="close", economic_key="2025-01-08",
             value_int=102_000000, source_seq=5, source_revision="close-3"),
    ]

    def _build(self, name, facts):
        arc = self.make_archive(name)
        arc.ingest_artifact(b"seal fixture bytes", {"source_id": "SYN"})
        for kw in facts:
            base = dict(instrument_id=INST,
                        evidence_grade="timestamp_verified",
                        release_upper_us=T0 + 10, source_id="SYN")
            base.update(kw)
            arc.ingest_fact(**base)
        return arc

    def test_same_content_different_order_same_manifest_hash(self):
        fwd = self._build("fwd", self.FACTS)
        rev = self._build("rev", self.FACTS[::-1])
        # Fact IDs really did come out in a different assignment order.
        ids_fwd = [f["fact_id"] for f in
                   fwd.fact_history(INST, "close", "2025-01-06")]
        ids_rev = [f["fact_id"] for f in
                   rev.fact_history(INST, "close", "2025-01-06")]
        self.assertNotEqual(ids_fwd, ids_rev)
        seal_fwd, seal_rev = fwd.seal(), rev.seal()
        self.assertEqual(seal_fwd["fact_digest"], seal_rev["fact_digest"])
        self.assertEqual(seal_fwd["manifest_hash"], seal_rev["manifest_hash"])
        self.assertTrue(fwd.verify_manifest())
        self.assertTrue(rev.verify_manifest())

    def test_tamper_still_detected_in_both_orders(self):
        for name, facts in (("tf", self.FACTS), ("tr", self.FACTS[::-1])):
            arc = self._build(name, facts)
            arc.seal()
            self.assertTrue(arc.verify_manifest())
            with arc._conn:
                arc._conn.execute(
                    "UPDATE fact_version SET value_int = 555000000 "
                    "WHERE source_revision_key = 'SYN:close-2'")
            with self.assertRaises(ArchiveError):
                arc.verify_manifest()


if __name__ == "__main__":
    unittest.main()
