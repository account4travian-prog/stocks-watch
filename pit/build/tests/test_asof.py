"""Worker A as-of gate tests: strict-before cut, revisions, tombstones,
evidence-grade admission.

Synthetic fixtures only (fake instrument INST-TEST-001, fake sessions).
Run from the build root:  python3 -m unittest discover -s tests -v
"""

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pit.archive import Archive  # noqa: E402
from pit.paths import BUILD_ROOT  # noqa: E402

INST = "INST-TEST-001"
T0 = 1_700_000_000_000_000


class AsOfTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix=".tmp-test-", dir=BUILD_ROOT))
        self.arc = Archive.create(self.tmp / "a.sqlite", self.tmp / "cas")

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

    def visible_values(self, cutoff, **kw):
        return [f["value_int"] for f in self.arc.visible_facts(cutoff, **kw)]


class TestStrictBefore(AsOfTestCase):
    def test_equality_is_not_visible(self):
        self.fact()  # eligible at T0+10
        self.assertEqual(self.visible_values(T0 + 10), [])  # == cutoff: deferred
        self.assertEqual(self.visible_values(T0 + 9), [])

    def test_one_microsecond_after_is_visible(self):
        self.fact()
        self.assertEqual(self.visible_values(T0 + 11), [100_000000])


class TestRevisions(AsOfTestCase):
    def _two_versions(self):
        v1 = self.fact()  # eligible T0+10, seq 1
        v2 = self.fact(
            source_revision="r2", source_seq=2, value_int=101_000000,
            release_lower_us=T0 + 1000, release_upper_us=T0 + 1010,
            supersedes_id=v1)
        return v1, v2

    def test_v1_before_v2_eligible_v2_after(self):
        self._two_versions()
        self.assertEqual(self.visible_values(T0 + 500), [100_000000])
        self.assertEqual(self.visible_values(T0 + 2000), [101_000000])

    def test_v1_still_returned_for_earlier_cutoff_after_v2_ingested(self):
        # Prefix invariance: ingesting a later amendment must not discard
        # the earlier version for cutoffs before the amendment's eligibility.
        self._two_versions()
        self.assertEqual(self.visible_values(T0 + 11), [100_000000])
        hist = self.arc.fact_history(INST, "close", "2024-01-02")
        self.assertEqual([h["source_seq"] for h in hist], [1, 2])


class TestTombstone(AsOfTestCase):
    def test_tombstone_wins_only_after_its_eligibility(self):
        v1 = self.fact()
        self.fact(
            source_revision="r2", source_seq=2, value_int=None,
            tombstone=True, release_lower_us=T0 + 1000,
            release_upper_us=T0 + 1010, supersedes_id=v1)
        # Before the tombstone is eligible, the value still stands.
        self.assertEqual(self.visible_values(T0 + 500), [100_000000])
        # After, the key is removed from results...
        self.assertEqual(self.visible_values(T0 + 2000), [])
        # ...but the tombstone itself is in the history.
        hist = self.arc.fact_history(INST, "close", "2024-01-02")
        self.assertEqual(len(hist), 2)
        self.assertTrue(hist[1]["tombstone"])


class TestEvidenceGrades(AsOfTestCase):
    def test_day_verified_admitted(self):
        self.fact(evidence_grade="day_verified")
        self.assertEqual(self.visible_values(T0 + 11), [100_000000])

    def test_reconstructed_excluded_by_default(self):
        self.fact(evidence_grade="reconstructed")
        self.assertEqual(self.visible_values(T0 + 11), [])

    def test_reconstructed_only_with_diagnostic_flag(self):
        self.fact(evidence_grade="reconstructed")
        self.assertEqual(
            self.visible_values(T0 + 11, include_reconstructed=True),
            [100_000000])

    def test_reconstructed_revision_does_not_shadow_admitted(self):
        self.fact()  # admitted, eligible T0+10
        self.fact(
            source_revision="r2", source_seq=2, value_int=777_000000,
            evidence_grade="reconstructed",
            release_lower_us=T0 + 20, release_upper_us=T0 + 30)
        # Qualified read still sees the admitted version, not the
        # higher-sequence reconstructed one.
        self.assertEqual(self.visible_values(T0 + 100), [100_000000])


class TestFiltering(AsOfTestCase):
    def test_instrument_and_field_filters(self):
        self.fact()
        self.fact(
            instrument_id="INST-TEST-002", source_revision="x1",
            economic_key="2024-01-02")
        self.assertEqual(len(self.arc.visible_facts(T0 + 11)), 2)
        only = self.arc.visible_facts(T0 + 11, instrument_id=INST)
        self.assertEqual(len(only), 1)
        self.assertEqual(only[0]["instrument_id"], INST)
        self.assertEqual(
            self.arc.visible_facts(T0 + 11, field="volume"), [])


if __name__ == "__main__":
    unittest.main()
