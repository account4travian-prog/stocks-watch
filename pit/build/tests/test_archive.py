"""Worker A archive tests: CAS, ingestion, dependencies, path guard, seal.

Synthetic fixtures only (fake instrument INST-TEST-001, fake sessions).
Run from the build root:  python3 -m unittest discover -s tests -v
"""

import hashlib
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pit.archive import (  # noqa: E402
    Archive,
    CycleError,
    DependencyError,
    FutureAncestorError,
    ManifestError,
    MissingParentError,
)
from pit.paths import BUILD_ROOT, PathRefusedError, resolve_data_path  # noqa: E402

INST = "INST-TEST-001"
T0 = 1_700_000_000_000_000  # arbitrary synthetic instant, integer µs UTC


class ArchiveTestCase(unittest.TestCase):
    def setUp(self):
        # Temp dirs must live inside the build root: the path guard
        # (correctly) refuses archive paths anywhere else.
        self.tmp = Path(tempfile.mkdtemp(prefix=".tmp-test-", dir=BUILD_ROOT))
        self.db = self.tmp / "archive.sqlite"
        self.cas = self.tmp / "cas"
        self.arc = Archive.create(self.db, self.cas)

    def tearDown(self):
        self.arc.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def fact(self, **over):
        kw = dict(
            instrument_id=INST, field="close", economic_key="2024-01-02",
            value_int=100_000000, source_seq=1,
            evidence_grade="timestamp_verified",
            release_lower_us=T0, release_upper_us=T0 + 10,
            source_id="SRC-TEST", source_revision="r1",
        )
        kw.update(over)
        return self.arc.ingest_fact(**kw)

    def fact_count(self):
        return self.arc._conn.execute(
            "SELECT COUNT(*) AS n FROM fact_version").fetchone()["n"]


class TestCAS(ArchiveTestCase):
    def test_hash_and_write_once(self):
        data = b"synthetic source bytes, session 2024-01-02"
        h = self.arc.ingest_artifact(data, {"source_id": "SRC-TEST"})
        self.assertEqual(h, hashlib.sha256(data).hexdigest())
        path = self.cas / h
        self.assertTrue(path.exists())
        mtime = path.stat().st_mtime_ns
        h2 = self.arc.ingest_artifact(data, {"source_id": "SRC-TEST"})
        self.assertEqual(h2, h)
        self.assertEqual(path.stat().st_mtime_ns, mtime)  # no rewrite
        self.assertEqual(self.arc.read_artifact(h), data)
        rows = self.arc._conn.execute(
            "SELECT COUNT(*) AS n FROM artifact").fetchone()["n"]
        self.assertEqual(rows, 1)

    def test_distinct_bytes_distinct_hash(self):
        h1 = self.arc.ingest_artifact(b"aaa", {})
        h2 = self.arc.ingest_artifact(b"aab", {})
        self.assertNotEqual(h1, h2)


class TestIngestIdempotence(ArchiveTestCase):
    def test_retry_is_noop(self):
        fid1 = self.fact()
        n1 = self.fact_count()
        fid2 = self.fact()
        self.assertEqual(fid1, fid2)
        self.assertEqual(self.fact_count(), n1)

    def test_conflict_is_quarantined(self):
        fid1 = self.fact()
        fid2 = self.fact(value_int=999_000000)  # same revision key, new value
        self.assertNotEqual(fid1, fid2)
        self.assertEqual(self.fact_count(), 2)
        hist = self.arc.fact_history(INST, "close", "2024-01-02")
        self.assertEqual(len(hist), 2)
        quarantined = [h for h in hist if h["quarantined"]]
        self.assertEqual(len(quarantined), 1)
        self.assertEqual(quarantined[0]["fact_id"], fid2)
        # Quarantined version never wins a qualified read.
        visible = self.arc.visible_facts(T0 + 11)
        self.assertEqual(len(visible), 1)
        self.assertEqual(visible[0]["value_int"], 100_000000)

    def test_eligible_is_release_upper_plus_delay(self):
        self.fact(observer_delay_us=250)
        hist = self.arc.fact_history(INST, "close", "2024-01-02")
        self.assertEqual(hist[0]["eligible_us"], T0 + 10 + 250)


class TestDependencies(ArchiveTestCase):
    def _parent(self, rev, eligible_upper):
        return self.fact(
            economic_key="2024-01-02", source_revision=rev, source_seq=1,
            release_lower_us=T0, release_upper_us=eligible_upper)

    def test_derived_eligibility_is_max_parent_plus_delay(self):
        p1 = self._parent("p1", T0 + 100)
        p2 = self.fact(
            economic_key="2024-01-03", source_revision="p2", source_seq=1,
            release_lower_us=T0, release_upper_us=T0 + 300)
        # derived eligible = max(T0+100, T0+300) + 50 = T0+350
        derived = self.fact(
            field="derived", economic_key="2024-01-03", source_revision="d1",
            source_seq=1, release_lower_us=T0, release_upper_us=T0 + 350)
        self.arc.register_dependency(derived, [p1, p2], delay_us=50)
        rows = self.arc._conn.execute(
            "SELECT COUNT(*) AS n FROM dependency WHERE fact_id = ?",
            (derived,)).fetchone()["n"]
        self.assertEqual(rows, 2)

    def test_derived_eligibility_enforced_at_ingest(self):
        p1 = self._parent("p1", T0 + 100)
        with self.assertRaises(DependencyError):
            self.fact(
                field="derived", economic_key="2024-01-03",
                source_revision="d-bad", source_seq=1,
                release_lower_us=T0, release_upper_us=T0 + 999,
                parent_fact_ids=[p1], dependency_delay_us=50)

    def test_cycle_refused(self):
        a = self._parent("a", T0 + 100)
        b = self.fact(
            field="derived", economic_key="2024-01-03", source_revision="b",
            source_seq=1, release_lower_us=T0, release_upper_us=T0 + 150)
        self.arc.register_dependency(b, [a], delay_us=50)
        with self.assertRaises(CycleError):
            self.arc.register_dependency(a, [b], delay_us=50)

    def test_future_ancestor_refused(self):
        late_parent = self._parent("late", T0 + 900)
        early_derived = self.fact(
            field="derived", economic_key="2024-01-03", source_revision="e1",
            source_seq=1, release_lower_us=T0, release_upper_us=T0 + 100)
        with self.assertRaises(FutureAncestorError):
            self.arc.register_dependency(early_derived, [late_parent], delay_us=0)

    def test_missing_parent_refused(self):
        d = self.fact(
            field="derived", economic_key="2024-01-03", source_revision="m1",
            source_seq=1, release_lower_us=T0, release_upper_us=T0 + 100)
        with self.assertRaises(MissingParentError):
            self.arc.register_dependency(d, [424242], delay_us=0)


class TestCoverageGap(ArchiveTestCase):
    def test_record_coverage_and_gap(self):
        cid = self.arc.record_coverage(
            source_id="SRC-TEST", session_date="2024-01-02",
            instrument_id=INST, field="close", expected_count=1,
            received_count=0, status="gap",
            first_observable_cutoff_us=T0 + 500)
        self.assertGreater(cid, 0)
        gid = self.arc.record_gap(
            reason="not_yet_released", source_id="SRC-TEST",
            session_date="2024-01-02", instrument_id=INST, field="close",
            impact="origin skipped", first_observable_cutoff_us=T0 + 500,
            auditor_only_diagnosis="auditor note, not observer-visible")
        self.assertGreater(gid, 0)
        row = self.arc._conn.execute(
            "SELECT * FROM gap WHERE gap_id = ?", (gid,)).fetchone()
        self.assertEqual(row["reason"], "not_yet_released")
        self.assertEqual(row["auditor_only_diagnosis"],
                         "auditor note, not observer-visible")


class TestPathGuard(unittest.TestCase):
    def test_inside_build_root_ok(self):
        p = resolve_data_path("data/example.sqlite")
        self.assertTrue(p.is_relative_to(BUILD_ROOT))

    def test_live_book_file_refused(self):
        with self.assertRaises(PathRefusedError):
            resolve_data_path(Path.home() / "workspace" / "stocks-page"
                              / "forecast_book.py")

    def test_parent_escape_refused(self):
        with self.assertRaises(PathRefusedError):
            resolve_data_path(BUILD_ROOT / ".." / "PIT-REPLAY-DESIGN.md")

    def test_archive_open_outside_refused(self):
        with self.assertRaises(PathRefusedError):
            Archive.open("/tmp/outside.sqlite", "/tmp/outside-cas")


class TestManifest(ArchiveTestCase):
    def test_seal_and_verify(self):
        self.arc.ingest_artifact(b"manifest fixture bytes", {})
        self.fact()
        sealed = self.arc.seal()
        self.assertIn("manifest_hash", sealed)
        self.assertEqual(sealed["fact_count"], 1)
        self.assertEqual(len(sealed["artifact_hashes"]), 1)
        self.assertTrue(self.arc.verify_manifest())

    def test_tamper_detection(self):
        self.fact()
        self.arc.seal()
        self.assertTrue(self.arc.verify_manifest())
        with self.arc._conn:
            self.arc._conn.execute(
                "UPDATE fact_version SET value_int = 555 WHERE fact_id = 1")
        with self.assertRaises(ManifestError):
            self.arc.verify_manifest()

    def test_verify_without_seal_raises(self):
        with self.assertRaises(ManifestError):
            self.arc.verify_manifest()


if __name__ == "__main__":
    unittest.main()
