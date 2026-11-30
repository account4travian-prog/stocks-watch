"""Calendar tests against Worker A's real Archive.

Scenario (design section 5 calendar case, synthetic dates): a closure of
2025-01-09 announced 2024-12-30.  Origins decided before the notice still
project Jan 9 as an ordinal target; after the notice, a timestamped target
amendment moves the target.  Jan 1 is a holiday (no session, no origin);
2024-12-24 is an early close but still a session.
"""
import shutil
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pit import calendar as cal  # noqa: E402
from pit.archive import Archive  # noqa: E402
from pit.paths import BUILD_ROOT  # noqa: E402

INST = "INST-TEST-001"
SESSIONS = ["2024-12-24", "2024-12-26", "2024-12-27", "2024-12-30",
            "2024-12-31", "2025-01-02", "2025-01-03", "2025-01-06",
            "2025-01-07", "2025-01-08", "2025-01-09", "2025-01-10",
            "2025-01-13"]
EARLY = datetime(2024, 12, 1, 0, 0, tzinfo=cal.CHICAGO)
NOTICE_AT = datetime(2024, 12, 30, 12, 0, tzinfo=cal.CHICAGO)


class CalendarTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix=".tmp-test-", dir=BUILD_ROOT))
        self.arc = Archive.create(self.tmp / "a.sqlite", self.tmp / "cas")
        seq = 0
        for s in SESSIONS:
            seq += 1
            self.arc.ingest_fact(
                instrument_id=INST, field="session", economic_key=s,
                value_text="early_close" if s == "2024-12-24" else "regular",
                source_seq=seq, evidence_grade="day_verified",
                release_upper_us=cal.us_from_dt(EARLY),
                source_id="CAL-TEST", source_revision=f"sess-{s}")
        self.notice_eligible = cal.us_from_dt(NOTICE_AT)
        self.arc.ingest_fact(
            instrument_id=INST, field="calendar_notice",
            economic_key="2025-01-09",
            value_text='{"action": "closure", "session": "2025-01-09",'
                       ' "reason": "national day of mourning"}',
            source_seq=100, evidence_grade="timestamp_verified",
            release_upper_us=cal.us_from_dt(NOTICE_AT),
            source_id="CAL-TEST", source_revision="notice-2025-01-09")

    def tearDown(self):
        self.arc.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def cutoff(self, y, m, d):
        return cal.us_from_dt(datetime(y, m, d, 22, 0, tzinfo=cal.CHICAGO)) + 1


class TestClosureAsymmetry(CalendarTestCase):
    def test_before_notice_jan9_is_a_session_and_target(self):
        known = cal.Calendar.sessions_known_at(self.arc, self.cutoff(2024, 12, 29))
        self.assertIn("2025-01-09", known)
        before = cal.Calendar.from_archive(self.arc, self.cutoff(2024, 12, 29))
        self.assertEqual(
            before.nth_subsequent_session("2025-01-02", 5), "2025-01-09")

    def test_after_notice_jan9_removed_and_target_moves(self):
        known = cal.Calendar.sessions_known_at(self.arc, self.cutoff(2024, 12, 31))
        self.assertNotIn("2025-01-09", known)
        after = cal.Calendar.from_archive(self.arc, self.cutoff(2024, 12, 31))
        self.assertEqual(
            after.nth_subsequent_session("2025-01-02", 5), "2025-01-10")

    def test_target_amendment_appended_with_notice_timestamp(self):
        before = cal.Calendar.from_archive(self.arc, self.cutoff(2024, 12, 29))
        after = cal.Calendar.from_archive(self.arc, self.cutoff(2024, 12, 31))
        amendments = before.target_amendments(after, "2025-01-02", [5])
        self.assertEqual(len(amendments), 1)
        a = amendments[0]
        self.assertEqual(a["type"], "target_amendment")
        self.assertEqual(a["old_target_session"], "2025-01-09")
        self.assertEqual(a["new_target_session"], "2025-01-10")
        self.assertEqual(a["notice_eligible_us"], self.notice_eligible)


class TestSessionKinds(CalendarTestCase):
    def test_holiday_is_not_a_session(self):
        known = cal.Calendar.sessions_known_at(self.arc, self.cutoff(2024, 12, 29))
        self.assertNotIn("2025-01-01", known)
        c = cal.Calendar.from_archive(self.arc, self.cutoff(2024, 12, 29))
        # The clock advances over the holiday without a session: the first
        # session after Dec 31 is Jan 2.
        self.assertEqual(c.nth_subsequent_session("2024-12-31", 1), "2025-01-02")

    def test_early_close_is_still_a_session(self):
        known = cal.Calendar.sessions_known_at(self.arc, self.cutoff(2024, 12, 29))
        self.assertIn("2024-12-24", known)


if __name__ == "__main__":
    unittest.main()
