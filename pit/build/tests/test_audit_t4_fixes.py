"""Regression tests for the T4 fine-tooth-comb audit (2026-11-29).

Each test reproduces a silent-degradation defect found by the audit and
fails on the pre-fix code:

  T4-1  Book.ingest_outcomes_from_archive ingested reconstructed-grade
        and quarantined same-sequence-conflict close versions as
        outcomes (Archive.visible_facts excludes both from qualified
        reads; fact_history returns them, and the book trusted it).
  T4-2  Archive.visible_facts broke identical-triple same-sequence
        ties on the surrogate fact_id, so the winner's eligible_us
        depended on ingest order.
  T4-3  Archive.ingest_fact never checked a fact against the evidence
        row it cited: a fact could claim timestamp_verified on
        reconstructed evidence, or eligibility before its evidence's
        own upper bound.
  T4-4  Book.restart verified only the issue/score state hash; direct
        tampering with leg target columns or outcome_version closes
        was invisible.
  T4-5  pit.receipt always recomputed the band with the v1
        construction (quantiles of settled price levels), so a
        pm-reference-v2-bandfix issue's band "recomputed" to the v1
        band, printed beside the stored v2 band with no flag.

Stdlib unittest, synthetic fixtures only.  Run:
    python3 -m unittest tests.test_audit_t4_fixes -v
"""
import shutil
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pit import book as bookmod  # noqa: E402
from pit import receipt, worker, worker_v2  # noqa: E402
from pit.archive import Archive, IngestError  # noqa: E402
from pit.paths import BUILD_ROOT  # noqa: E402


class T4Case(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix=".tmp-t4-", dir=BUILD_ROOT))
        self._open = []

    def tearDown(self):
        for obj in self._open:
            try:
                obj.close()
            except Exception:
                pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def archive(self, name="a.sqlite"):
        arc = Archive.create(self.tmp / name, self.tmp / (name + "-cas"))
        self._open.append(arc)
        return arc

    def close_fact(self, arc, key, val, seq, grade, rk, **kw):
        return arc.ingest_fact(
            instrument_id="NVDA", field="close", economic_key=key,
            value_int=val, source_seq=seq, evidence_grade=grade,
            release_upper_us=kw.pop("release_upper_us", 1000),
            source_id="T4", source_revision_key=rk, **kw)


class TestBookOutcomeGate(T4Case):
    def test_reconstructed_and_conflicted_versions_never_become_outcomes(self):
        arc = self.archive()
        self.close_fact(arc, "2025-01-02", 100_000_000, 1,
                        "timestamp_verified", "c-good")
        self.close_fact(arc, "2025-01-03", 200_000_000, 1,
                        "reconstructed", "c-recon")
        self.close_fact(arc, "2025-01-06", 300_000_000, 1,
                        "timestamp_verified", "c-conf-a")
        self.close_fact(arc, "2025-01-06", 999_000_000, 1,
                        "timestamp_verified", "c-conf-b")
        bk = bookmod.Book(self.tmp / "b.sqlite")
        self._open.append(bk)
        bk.ingest_outcomes_from_archive(
            arc, "NVDA", ["2025-01-02", "2025-01-03", "2025-01-06"])
        rows = [tuple(r) for r in bk.db.execute(
            "SELECT target_session, close_int FROM outcome_version "
            "ORDER BY target_session, close_int")]
        self.assertEqual(rows, [("2025-01-02", 100_000_000)])


class TestVisibleFactsTieBreak(T4Case):
    def _winner(self, name, order):
        arc = self.archive(name)
        specs = [("rkA", 5000), ("rkB", 9000)]
        if order:
            specs.reverse()
        for rk, elig in specs:
            arc.ingest_fact(
                instrument_id="X", field="action",
                economic_key="2025-02-01", value_int=10_000_000,
                source_seq=7, evidence_grade="timestamp_verified",
                release_upper_us=elig, source_id="T4",
                source_revision_key=rk)
        winners = arc.visible_facts(10000, "X", "action")
        self.assertEqual(len(winners), 1)
        return winners[0]["eligible_us"]

    def test_winner_eligible_us_is_ingest_order_independent(self):
        self.assertEqual(self._winner("a1.sqlite", 0),
                         self._winner("a2.sqlite", 1))
        # The conservative (latest) bound wins the tie.
        self.assertEqual(self._winner("a3.sqlite", 0), 9000)


class TestEvidenceBinding(T4Case):
    def test_fact_may_not_outgrade_its_evidence(self):
        arc = self.archive()
        ah = arc.ingest_artifact(b"bytes", {"evidence": {
            "grade": "reconstructed", "upper_bound_us": 5000}})
        ev = arc._conn.execute(
            "SELECT evidence_id FROM availability_evidence "
            "WHERE artifact_hash=?", (ah,)).fetchone()[0]
        with self.assertRaises(IngestError):
            self.close_fact(arc, "2025-01-02", 1, 1,
                            "timestamp_verified", "c1",
                            release_upper_us=6000, artifact_hash=ah,
                            evidence_id=int(ev))

    def test_fact_may_not_precede_its_evidence_bound(self):
        arc = self.archive()
        ah = arc.ingest_artifact(b"bytes", {"evidence": {
            "grade": "timestamp_verified", "upper_bound_us": 5000}})
        ev = arc._conn.execute(
            "SELECT evidence_id FROM availability_evidence "
            "WHERE artifact_hash=?", (ah,)).fetchone()[0]
        with self.assertRaises(IngestError):
            self.close_fact(arc, "2025-01-02", 1, 1,
                            "timestamp_verified", "c2",
                            release_upper_us=4000, artifact_hash=ah,
                            evidence_id=int(ev))
        # Matching grade at/after the bound is admitted.
        self.close_fact(arc, "2025-01-02", 1, 1,
                        "timestamp_verified", "c3",
                        release_upper_us=5000, artifact_hash=ah,
                        evidence_id=int(ev))


class TestRestartConsistency(T4Case):
    def _scored_book(self):
        bk = bookmod.Book(self.tmp / "b.sqlite")
        self._open.append(bk)
        bk.create_run("r", {"m": 1}, {"rule": "x"})
        issue = {
            "rule": "x", "instrument_id": "NVDA",
            "origin_session": "2025-01-02", "cutoff_us": 1,
            "slice_id": "s", "spot_int": 100_000_000,
            "legs": {"1": {
                "status": "issued", "horizon": 1,
                "target_session": "2025-01-03",
                "probability_units": [200000] * 5, "p_up_units": 500000,
                "band": {"lo_num": 90_000_000, "lo_den": 1,
                         "hi_num": 110_000_000, "hi_den": 1}}}}
        issue["issue_hash"] = worker.sha256_hex(worker.canonical_bytes(
            {k: v for k, v in issue.items()}))
        bk.commit_issue("r", issue)
        bk.ingest_outcome("NVDA", "2025-01-03", 105_000_000, 10)
        self.assertEqual(len(bk.resolve("r")), 1)
        self.assertTrue(bk.restart("r"))
        return bk

    def test_outcome_tamper_detected_on_restart(self):
        bk = self._scored_book()
        bk.db.execute("UPDATE outcome_version SET close_int=50000000")
        bk.db.commit()
        with self.assertRaises(bookmod.ConflictError):
            bk.restart("r")

    def test_leg_target_tamper_detected_on_restart(self):
        bk = self._scored_book()
        bk.db.execute(
            "UPDATE leg SET target_session='2025-01-06'")
        bk.db.commit()
        with self.assertRaises(bookmod.ConflictError):
            bk.restart("r")


class TestReceiptV2Band(T4Case):
    def test_receipt_recomputes_v2_band_with_v2_construction(self):
        entries = []
        base = 100_000_000
        for i in range(5):
            entries.append({
                "kind": "return", "parent_origin": f"2025-01-0{i + 1}",
                "target_session": f"2025-01-0{i + 2}", "spot_int": base,
                "settled_num": base * (100 + i), "settled_den": 100})
        slice_doc = {
            "slice_version": 1, "instrument_id": "NVDA",
            "origin_session": "2025-02-03", "edition": "PM",
            "cutoff_us": 1,
            "spot": {"session": "2025-02-03", "close_int": 200_000_000,
                     "unit_basis": "x"},
            "closes": [{"session": "2025-02-03",
                        "close_int": 200_000_000}],
            "actions": [],
            "calendar": {"sessions": ["2025-02-03", "2025-02-04"],
                         "notices": []},
            "targets": {"1": {"horizon": 1,
                              "target_session": "2025-02-04"}},
            "lookback": {"1": {"required": 5, "entries": entries}},
            "gaps": []}
        raw = worker.canonical_bytes(slice_doc)
        slice_id = worker.sha256_hex(raw)
        dest = BUILD_ROOT / "data" / "slices" / f"{slice_id}.json"
        dest.parent.mkdir(parents=True, exist_ok=True)
        preexisting = dest.exists()
        if not preexisting:
            dest.write_bytes(raw)
        try:
            sp = self.tmp / "slice.json"
            sp.write_bytes(raw)
            rules = {"rule": "pm-reference-v2-bandfix", "horizons": [1],
                     "lookback": 5, "cuts_pct": [-6, -2, 2, 6],
                     "band_quantiles": [0.10, 0.90],
                     "serialization_units": 1000000}
            issue = worker_v2.forecast(sp, rules)
            bk = bookmod.Book(self.tmp / "b.sqlite")
            self._open.append(bk)
            bk.create_run("rv2", {"m": 1}, rules)
            bk.commit_issue("rv2", issue)
            text = receipt.explain(self.tmp / "b.sqlite", "rv2",
                                   "2025-02-03", 1)
            band = issue["legs"]["1"]["band"]
            lo = Fraction(band["lo_num"], band["lo_den"])
            hi = Fraction(band["hi_num"], band["hi_den"])
            self.assertIn(
                f"${float(lo) / 1e6:,.6f}", text)
            self.assertIn("match: True", text)
            # The v1 (price-level) band for this slice is $100..$104;
            # it must NOT be what the receipt reports for a v2 issue.
            self.assertNotIn("Recomputed band80: [$100.000000", text)
        finally:
            if not preexisting:
                dest.unlink()


if __name__ == "__main__":
    unittest.main()
