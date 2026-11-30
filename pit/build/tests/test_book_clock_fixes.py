"""Regression tests for checker findings F3 (slice half) and F4.

F3: slice bytes (and every downstream issue / score / state hash) must be
a pure function of visible content -- identical market content ingested
in a different partition order must yield identical slice_ids and issue
hashes, even with a visible corporate action in the market.

F4: the resolver must not score a leg against a print stamped with a
session the realized calendar says never happened (Jan 9 2025 closure,
synthetic fixture of the design's dated example).  The amended target
(Jan 10) scores; the stray Jan 9 print is recorded as a stray/unresolved
observation in bookkeeping.

Stdlib unittest, synthetic fixtures only.  Run:
    python3 -m unittest tests.test_book_clock_fixes -v
"""
import shutil
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pit import calendar as cal  # noqa: E402
from pit import clock, worker  # noqa: E402
from pit.archive import Archive  # noqa: E402
from pit.book import Book  # noqa: E402
from pit.paths import BUILD_ROOT  # noqa: E402

CT = ZoneInfo("America/Chicago")
EARLY = 1_540_000_000_000_000


def weekdays(start, n):
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def price_pattern(i):
    return (1000 + ((i * 37) % 41) - 20) * 100_000


class FixCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix=".tmp-fix-", dir=BUILD_ROOT))
        self._open = []

    def tearDown(self):
        for obj in self._open:
            try:
                obj.close()
            except Exception:
                pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def make_archive(self, name):
        root = self.tmp / name
        root.mkdir(parents=True, exist_ok=True)
        arc = Archive.create(root / "arc.sqlite", root / "cas")
        arc._conn.execute("PRAGMA synchronous = OFF")  # test speed only
        self._open.append(arc)
        return arc, root

    def make_book(self, root, run_id="run-1"):
        book = Book(root / "book.sqlite")
        self._open.append(book)
        book.create_run(run_id, {"synthetic": True},
                        {"rule": "pm-reference-v1"})
        return book

    def run_pipeline(self, arc, root, inst, origins, lookback=5,
                     horizons=(1, 5), book=None, run_id="run-1"):
        results = clock.run_clock(arc, inst, start_session=origins[0],
                                  end_session=origins[-1],
                                  slice_dir=root / "slices",
                                  horizons=horizons, lookback=lookback)
        by_session = {r["origin_session"]: r for r in results}
        issues = {}
        rules = {"lookback": lookback, "horizons": list(horizons)}
        for s in origins:
            r = by_session.get(s)
            if r is None or r["status"] != "ok":
                continue
            issue = worker.forecast(r["slice_path"], rules)
            issues[s] = issue
            if book is not None:
                book.commit_issue(run_id, issue)
        return by_session, issues

    def resolve_from_archive(self, book, arc, inst, targets, run_id="run-1"):
        for t in sorted(set(targets)):
            for fact in arc.fact_history(inst, "close", t):
                if fact["tombstone"] or fact["value_int"] is None:
                    continue
                book.ingest_outcome(inst, t, fact["value_int"],
                                    fact["eligible_us"], fact["source_seq"],
                                    fact["fact_id"])
        return book.resolve(run_id, archive=arc)


# ---------------------------------------------------------------------------
# F3: reversed partition order
# ---------------------------------------------------------------------------

class TestF3OrderInvariance(FixCase):
    INST = "INST-FIX-003"
    SESSIONS = weekdays(date(2025, 1, 6), 30)

    def _build(self, name, order):
        arc, root = self.make_archive(name)
        prices = {s: price_pattern(i) for i, s in enumerate(self.SESSIONS)}
        facts = []
        seq = 0
        for s in self.SESSIONS:
            seq += 1
            facts.append(dict(field="session", economic_key=s,
                              value_text="regular", source_seq=seq,
                              source_revision=f"sess-{s}",
                              release_upper_us=EARLY,
                              evidence_grade="day_verified"))
        for s in self.SESSIONS:
            seq += 1
            facts.append(dict(
                field="close", economic_key=s, value_int=prices[s],
                source_seq=seq, source_revision=f"close-{s}-v1",
                release_upper_us=cal.session_pm_cutoff_us(s) - 3_600_000_000,
                evidence_grade="timestamp_verified"))
        seq += 1
        facts.append(dict(field="action", economic_key=self.SESSIONS[15],
                          value_int=2_000000, source_seq=seq,
                          source_revision="split-2for1",
                          release_upper_us=EARLY + 1000,
                          evidence_grade="timestamp_verified"))
        if order == "rev":
            facts = facts[::-1]
        for kw in facts:
            base = dict(instrument_id=self.INST, source_id="SYN")
            base.update(kw)
            arc.ingest_fact(**base)
        book = self.make_book(root)
        origins = self.SESSIONS[22:25]
        _by, issues = self.run_pipeline(arc, root, self.INST, origins,
                                        lookback=5, horizons=(1, 5),
                                        book=book)
        # The split action is visible in every sampled slice, identified
        # only by its stable content-derived action_id.
        for s in origins:
            self.assertIn(s, issues)
        targets = [leg["target_session"] for iss in issues.values()
                   for leg in iss["legs"].values()
                   if leg["status"] == "issued"]
        self.resolve_from_archive(book, arc, self.INST, targets)
        return root, book, issues, origins

    def test_1_reversed_partition_order_identical_slice_and_issue_hashes(self):
        _r, book_f, issues_f, origins = self._build("f3-fwd", "fwd")
        _r2, book_r, issues_r, _o = self._build("f3-rev", "rev")
        self.assertEqual([issues_f[s]["slice_id"] for s in origins],
                         [issues_r[s]["slice_id"] for s in origins])
        self.assertEqual([issues_f[s]["issue_hash"] for s in origins],
                         [issues_r[s]["issue_hash"] for s in origins])
        scores_f = [r["score_hash"] for r in book_f.db.execute(
            "SELECT score_hash FROM score ORDER BY origin_session, horizon, version")]
        scores_r = [r["score_hash"] for r in book_r.db.execute(
            "SELECT score_hash FROM score ORDER BY origin_session, horizon, version")]
        self.assertGreater(len(scores_f), 0)
        self.assertEqual(scores_f, scores_r)
        self.assertEqual(book_f.state_hash("run-1"), book_r.state_hash("run-1"))
        # No surrogate fact_id anywhere in a slice's action entries.
        import json as _json
        for s in origins:
            raw = (self.tmp / "f3-fwd" / "slices"
                   / f"{issues_f[s]['slice_id']}.json").read_bytes()
            doc = _json.loads(raw)
            self.assertTrue(doc["actions"], "split action must be visible")
            for action in doc["actions"]:
                self.assertNotIn("fact_id", action)
                self.assertIn("action_id", action)
            for notice in doc["calendar"]["notices"]:
                self.assertNotIn("fact_id", notice)

    def test_3_restart_state_hashes_order_invariant(self):
        root_f, book_f, _i, _o = self._build("f3-rs-fwd", "fwd")
        root_r, book_r, _i2, _o2 = self._build("f3-rs-rev", "rev")
        want = book_f.state_hash("run-1")
        self.assertEqual(book_r.state_hash("run-1"), want)
        for root, book in ((root_f, book_f), (root_r, book_r)):
            book.close()
            self._open.remove(book)
            reopened = Book.open(root / "book.sqlite")
            self._open.append(reopened)
            self.assertTrue(reopened.restart("run-1"))
            self.assertEqual(reopened.state_hash("run-1"), want)


# ---------------------------------------------------------------------------
# F4: resolver vs cancelled session
# ---------------------------------------------------------------------------

class TestF4CancelledSession(FixCase):
    INST = "INST-FIX-004"

    def _calendar_fixture(self, name, jan9_close=False):
        arc, root = self.make_archive(name)
        sessions = weekdays(date(2024, 11, 1), 54)
        sessions = [s for s in sessions
                    if s <= "2025-01-13"
                    and s not in ("2024-12-25", "2025-01-01")]
        prices = {s: price_pattern(i) for i, s in enumerate(sessions)}
        if not jan9_close:
            del prices["2025-01-09"]
        seq = 0
        for s in sessions:
            seq += 1
            arc.ingest_fact(
                instrument_id=self.INST, field="session", economic_key=s,
                value_text="regular", source_seq=seq,
                evidence_grade="day_verified", release_upper_us=EARLY,
                source_id="SYN", source_revision=f"sess-{s}")
        for s in sessions:
            if s not in prices:
                continue
            seq += 1
            arc.ingest_fact(
                instrument_id=self.INST, field="close", economic_key=s,
                value_int=prices[s], source_seq=seq,
                evidence_grade="timestamp_verified",
                release_upper_us=cal.session_pm_cutoff_us(s) - 3_600_000_000,
                source_id="SYN", source_revision=f"close-{s}-v1")
        self.notice_us = cal.us_from_dt(
            datetime(2024, 12, 30, 12, 0, tzinfo=CT))
        seq += 1
        arc.ingest_fact(
            instrument_id=self.INST, field="calendar_notice",
            economic_key="2025-01-09",
            value_text='{"action": "closure", "session": "2025-01-09",'
                       ' "reason": "national day of mourning"}',
            source_seq=seq, evidence_grade="timestamp_verified",
            release_upper_us=self.notice_us, source_id="SYN",
            source_revision="notice-2025-01-09")
        return arc, root, sessions, prices

    def test_2_stray_print_on_cancelled_session_never_scores(self):
        # Scenario A (the checker's F4): the pre-notice Dec 9 origin's
        # horizon-21 leg was committed with target Jan 9.  A stray print
        # stamped Jan 9 must NOT score it, and must be bookkeeping-visible.
        arc, root, _sessions, _p = self._calendar_fixture(
            "f4-stray", jan9_close=True)
        book = self.make_book(root)
        _by, issues = self.run_pipeline(
            arc, root, self.INST, ["2024-12-09"], lookback=3,
            horizons=(1, 5, 21), book=book)
        self.assertEqual(issues["2024-12-09"]["legs"]["21"]["target_session"],
                         "2025-01-09")
        book.ingest_outcome(self.INST, "2025-01-09", 123_000000,
                            cal.session_pm_cutoff_us("2025-01-09")
                            - 3_600_000_000, 42, "stray-print")
        book.resolve("run-1", archive=arc)
        scored = book.db.execute(
            "SELECT COUNT(*) AS n FROM score WHERE run_id='run-1'"
            " AND origin_session='2024-12-09' AND horizon=21").fetchone()
        self.assertEqual(scored["n"], 0,
                         "stray Jan 9 print scored a cancelled-session leg")
        strays = book.stray_observations("run-1")
        self.assertTrue(
            any(st["stamped_session"] == "2025-01-09"
                and st["status"] == "stray" for st in strays),
            f"stray print not in bookkeeping: {strays}")

        # Scenario B: the post-notice Jan 8 origin's horizon-1 ordinal
        # position was Jan 9 before the amendment; as committed at issue
        # its target is the amended Jan 10.  The Jan 9 stray must not
        # score it; the Jan 10 print scores it.
        arc2, root2, _s2, prices2 = self._calendar_fixture("f4-amended")
        book2 = self.make_book(root2)
        _by2, issues2 = self.run_pipeline(
            arc2, root2, self.INST, ["2025-01-08"], lookback=3,
            horizons=(1, 5, 21), book=book2)
        self.assertEqual(issues2["2025-01-08"]["legs"]["1"]["target_session"],
                         "2025-01-10")
        book2.ingest_outcome(self.INST, "2025-01-09", 123_000000,
                             cal.session_pm_cutoff_us("2025-01-09")
                             - 3_600_000_000, 42, "stray-print")
        book2.resolve("run-1", archive=arc2)
        scored2 = book2.db.execute(
            "SELECT COUNT(*) AS n FROM score WHERE run_id='run-1'"
            " AND origin_session='2025-01-08' AND horizon=1").fetchone()
        self.assertEqual(scored2["n"], 0,
                         "leg scored before its realized Jan 10 print")
        # The Jan 10 print arrives and scores the leg.
        book2.ingest_outcome(
            self.INST, "2025-01-10", prices2["2025-01-10"],
            cal.session_pm_cutoff_us("2025-01-10") - 3_600_000_000,
            43, "jan10-print")
        new = book2.resolve("run-1", archive=arc2)
        h1 = [s for s in new if s["horizon"] == 1]
        self.assertEqual(len(h1), 1)
        self.assertEqual(h1[0]["target_session"], "2025-01-10")
        self.assertEqual(h1[0]["outcome_close_int"], prices2["2025-01-10"])
        strays2 = book2.stray_observations("run-1")
        self.assertTrue(
            any(st["stamped_session"] == "2025-01-09"
                and st["status"] == "stray" for st in strays2),
            f"stray print not in bookkeeping: {strays2}")


if __name__ == "__main__":
    unittest.main()
