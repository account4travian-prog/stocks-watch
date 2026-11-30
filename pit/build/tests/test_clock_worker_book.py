"""End-to-end synthetic pipeline tests: Archive -> clock -> worker -> book.

Covers determinism (identical issue/score hashes on re-run), typed skips
on a lookback gap, commit-before-outcome ordering, supplemental scores
after a corrected close, and checkpoint/restart equivalence.
All fixtures are synthetic (fake instrument INST-TEST-001).
"""
import json
import shutil
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pit import calendar as cal  # noqa: E402
from pit import clock, receipt, worker  # noqa: E402
from pit.archive import Archive  # noqa: E402
from pit.book import Book  # noqa: E402
from pit.paths import BUILD_ROOT  # noqa: E402

INST = "INST-TEST-001"
N_SESSIONS = 300
CAL_EARLY = 1_540_000_000_000_000  # before every fixture session


def gen_sessions(n=N_SESSIONS):
    out = []
    d = date(2019, 1, 7)  # a Monday
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def gen_prices(sessions):
    prices = {}
    x = 987654321
    price = 100_000000
    for s in sessions:
        x = (1103515245 * x + 12345) % (1 << 31)
        step_ppm = (x % 4001) - 2000  # +-0.2%
        price = max(1_000000, price * (1_000000 + step_ppm) // 1_000000)
        prices[s] = price
    return prices


class Pipeline:
    """One full synthetic run in a fresh temp dir."""

    def __init__(self, root, missing_close=None):
        self.root = root
        self.sessions = gen_sessions()
        self.prices = gen_prices(self.sessions)
        self.arc = Archive.create(root / "arc.sqlite", root / "cas")
        # Test-only: the archive ingests one transaction per fact; relaxing
        # synchronous durability keeps fixture setup fast (no semantic change).
        self.arc._conn.execute("PRAGMA synchronous = OFF")
        seq = 0
        for s in self.sessions:
            seq += 1
            self.arc.ingest_fact(
                instrument_id=INST, field="session", economic_key=s,
                value_text="regular", source_seq=seq,
                evidence_grade="day_verified", release_upper_us=CAL_EARLY,
                source_id="SYN", source_revision=f"sess-{s}")
        for s in self.sessions:
            if s == missing_close:
                continue
            seq += 1
            self.arc.ingest_fact(
                instrument_id=INST, field="close", economic_key=s,
                value_int=self.prices[s], source_seq=seq,
                evidence_grade="timestamp_verified",
                release_upper_us=cal.session_pm_cutoff_us(s) - 3_600_000_000,
                source_id="SYN", source_revision=f"close-{s}-v1")
        self.book = Book(root / "book.sqlite")
        self.book.create_run("run-1", {"synthetic": True, "instrument": INST},
                             {"rule": "pm-reference-v1"})
        self.issue_hashes = []
        self.issues = {}

    def run_origins(self, origin_sessions):
        results = clock.run_clock(self.arc, INST,
                                  start_session=origin_sessions[0],
                                  end_session=origin_sessions[-1],
                                  slice_dir=self.root / "slices")
        by_session = {r["origin_session"]: r for r in results}
        for s in origin_sessions:
            r = by_session[s]
            if r["status"] != "ok":
                continue
            issue = worker.forecast(r["slice_path"])
            self.book.commit_issue("run-1", issue)
            self.issue_hashes.append(issue["issue_hash"])
            self.issues[s] = issue
        return results

    def resolve_all(self):
        targets = sorted({leg["target_session"]
                          for issue in self.issues.values()
                          for leg in issue["legs"].values()
                          if leg["status"] == "issued"})
        for t in targets:
            for fact in self.arc.fact_history(INST, "close", t):
                if fact["tombstone"] or fact["value_int"] is None:
                    continue
                self.book.ingest_outcome(INST, t, fact["value_int"],
                                         fact["eligible_us"],
                                         fact["source_seq"], fact["fact_id"])
        return self.book.resolve("run-1", archive=self.arc)

    def score_hashes(self):
        rows = self.book.db.execute(
            "SELECT score_hash FROM score WHERE run_id='run-1'"
            " ORDER BY origin_session, horizon, version").fetchall()
        return [r["score_hash"] for r in rows]

    def close(self):
        self.arc.close()
        self.book.close()


class PipelineTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix=".tmp-test-", dir=BUILD_ROOT))
        self.pipes = []

    def tearDown(self):
        for p in self.pipes:
            p.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def make_pipe(self, name, **kw):
        root = self.tmp / name
        root.mkdir(parents=True)
        pipe = Pipeline(root, **kw)
        self.pipes.append(pipe)
        return pipe


class TestDeterminism(PipelineTestCase):
    def test_rerun_identical_hashes(self):
        origins = gen_sessions()[280:290]
        a = self.make_pipe("a")
        a.run_origins(origins)
        scores_a = a.resolve_all()
        b = self.make_pipe("b")
        b.run_origins(origins)
        scores_b = b.resolve_all()
        self.assertEqual(a.issue_hashes, b.issue_hashes)
        self.assertEqual(len(scores_a), len(scores_b))
        self.assertGreater(len(scores_a), 0)
        self.assertEqual(a.score_hashes(), b.score_hashes())
        self.assertEqual(a.book.state_hash("run-1"), b.book.state_hash("run-1"))

    def test_receipt_recomputes(self):
        origins = gen_sessions()[280:285]
        a = self.make_pipe("a")
        a.run_origins(origins)
        a.resolve_all()
        # Receipt locates slices under build/data/slices by slice_id; the
        # clock wrote this run's slices under the pipe root, so copy the
        # origin's slice into the canonical location first.
        slice_id = a.issues[origins[0]]["slice_id"]
        dest_dir = BUILD_ROOT / "data" / "slices"
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(a.root / "slices" / f"{slice_id}.json",
                    dest_dir / f"{slice_id}.json")
        text = receipt.explain(a.root / "book.sqlite", "run-1", origins[0], 5)
        self.assertIn("RECEIPT", text)
        self.assertIn("Slice hash verified: True", text)
        self.assertIn("match: True", text)
        self.assertIn("Target session:", text)
        self.assertIn("Score v1 (original)", text)


class TestGapSkip(PipelineTestCase):
    def test_gap_in_lookback_typed_skip_no_issue_leg(self):
        sessions = gen_sessions()
        missing = sessions[100]
        pipe = self.make_pipe("gap", missing_close=missing)
        origins = sessions[280:283]
        pipe.run_origins(origins)
        issue = pipe.issues[origins[0]]
        for h in ("1", "5", "21"):
            self.assertEqual(issue["legs"][h]["status"], "skip")
            self.assertEqual(issue["legs"][h]["skip"]["type"], "no_vintage")
        scores = pipe.resolve_all()
        self.assertEqual(scores, [])


class TestCommitBeforeOutcome(PipelineTestCase):
    def test_resolve_before_commit_scores_nothing(self):
        sessions = gen_sessions()
        pipe = self.make_pipe("order")
        origins = sessions[280:283]
        # Ingest outcomes first: resolver still cannot score uncommitted legs.
        for t in sessions:
            pipe.book.ingest_outcome(INST, t, pipe.prices[t],
                                     cal.session_pm_cutoff_us(t) - 3_600_000_000,
                                     1, "early")
        self.assertEqual(pipe.book.resolve("run-1", archive=pipe.arc), [])
        pipe.run_origins(origins)
        scores = pipe.resolve_all()
        self.assertGreater(len(scores), 0)


class TestSupplementalScore(PipelineTestCase):
    def test_corrected_close_appends_supplemental_original_kept(self):
        sessions = gen_sessions()
        pipe = self.make_pipe("supp")
        origins = sessions[280:282]
        pipe.run_origins(origins)
        pipe.resolve_all()
        before = pipe.book.db.execute(
            "SELECT version, kind, score_hash FROM score WHERE run_id='run-1'"
            " AND horizon=1 ORDER BY origin_session, version").fetchall()
        self.assertTrue(before)
        self.assertTrue(all(r["version"] == 1 and r["kind"] == "original"
                            for r in before))
        v1_hash_origin0 = pipe.book.db.execute(
            "SELECT score_hash FROM score WHERE run_id='run-1' AND horizon=1"
            " AND origin_session=? AND version=1", (origins[0],)
        ).fetchone()["score_hash"]
        # Correct one target close, eligible well after the freeze boundary.
        issue = pipe.issues[origins[0]]
        target = issue["legs"]["1"]["target_session"]
        pipe.book.ingest_outcome(INST, target, pipe.prices[target] + 5_000000,
                                 1_900_000_000_000_000, 999, "correction")
        new = pipe.book.resolve("run-1", archive=pipe.arc)
        supp = [s for s in new if s["kind"] == "supplemental"]
        self.assertEqual(len(supp), 1)
        after = pipe.book.db.execute(
            "SELECT version, kind, score_hash FROM score WHERE run_id='run-1'"
            " AND horizon=1 AND origin_session=? ORDER BY version",
            (origins[0],)).fetchall()
        self.assertEqual([r["version"] for r in after], [1, 2])
        self.assertEqual(after[0]["score_hash"], v1_hash_origin0)


class TestCheckpointRestart(PipelineTestCase):
    def test_restart_mid_run_identical_continuation(self):
        sessions = gen_sessions()
        origins = sessions[280:290]
        full = self.make_pipe("full")
        full.run_origins(origins)
        full.resolve_all()

        part = self.make_pipe("part")
        part.run_origins(origins[:4])
        part.book.close()
        reopened = Book.open(part.root / "book.sqlite")
        part.book = reopened
        self.assertTrue(reopened.restart("run-1"))
        # Re-emission of an existing issue returns the identical hash.
        again = worker.forecast(
            str(part.root / "slices" / f"{part.issues[origins[0]]['slice_id']}.json"))
        self.assertEqual(reopened.commit_issue("run-1", again),
                         part.issues[origins[0]]["issue_hash"])
        part.run_origins(origins[4:])
        part.resolve_all()
        self.assertEqual(part.issue_hashes, full.issue_hashes)
        self.assertEqual(part.score_hashes(), full.score_hashes())
        self.assertEqual(part.book.state_hash("run-1"),
                         full.book.state_hash("run-1"))


if __name__ == "__main__":
    unittest.main()
