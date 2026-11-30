"""Dual-eligibility tests for the calendar layer (Jordan, 2026-11-28).

Session EXISTENCE derives eligibility from the published exchange
calendar; PRICE facts (closes) stay gated at their own ``ts_recv``.

The fixture mimics the sealed Phase 2 archive's ingest shape: the
statistics adapter stamps each session fact's ``eligible_us`` with that
session's own last ``ts_recv`` (~20:00 UTC on the session day), NOT with
a calendar-publication bound.  Under the old cutoff read, no future
session was visible at any PM origin and every horizon target skipped
``pending_target``.  These tests prove, on the real Archive:

- a late-stamped future session IS in the calendar at an earlier origin
  cutoff and IS projectable as an ordinal target;
- a close for that same future session is NOT visible at that cutoff
  (the price gate is unchanged);
- a closure notice keeps announcement eligibility: eligible after the
  cutoff it does not remove the session at the cutoff, eligible before
  a later cutoff it does;
- ``value_int == 0`` sessions stay excluded, a tombstone-winning session
  key is not listed, and an F1 same-sequence-conflict session key is
  not listed;
- prefix property at the calendar level: appending a later notice
  (eligible after the cutoff) does not change ``sessions_known_at`` at
  the earlier cutoff;
- the two-class existence bound: a listing whose first stamp falls
  OUTSIDE its own session day is publication-stamped and bound-gated
  (a retroactive listing stamped +30 days, or a future calendar file
  stamped next year, is invisible at earlier cutoffs and visible after
  its bound), while a tape-stamped listing (stamp within its own ET
  day) is projectable from origins weeks earlier.

Stdlib unittest, synthetic fixtures only.  Run:
    python3 -m unittest tests.test_dual_eligibility -v
"""
import shutil
import sys
import tempfile
import unittest
from datetime import date, datetime, time, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pit import calendar as cal  # noqa: E402
from pit import clock  # noqa: E402
from pit.archive import Archive  # noqa: E402
from pit.paths import BUILD_ROOT  # noqa: E402

INST = "INST-DUAL-001"
UTC = timezone.utc
ET = ZoneInfo("America/New_York")

# Week of Mon 2025-01-06 .. Fri 2025-01-10 (all weekdays, all sessions).
SESSIONS = ["2025-01-06", "2025-01-07", "2025-01-08",
            "2025-01-09", "2025-01-10"]
ORIGIN = "2025-01-07"
FUTURE = "2025-01-09"


def tape_stamp_us(session):
    """Adapter-style stamp: the session's own last ts_recv, ~20:00 UTC
    on the session day -- always AFTER any earlier origin's PM cutoff
    and after the origin day's own PM cutoff for future sessions."""
    d = date.fromisoformat(session)
    return cal.us_from_dt(datetime.combine(d, time(20, 0), tzinfo=UTC))


def pm_cutoff(session):
    """The clock's PM cutoff for an origin: 22:00 Chicago, exact."""
    return cal.session_pm_cutoff_us(session)


class DualEligibilityCase(unittest.TestCase):
    """Archive whose sessions (and closes) carry tape-derived stamps,
    plus a closure notice for 2025-01-09 announced 2025-01-08 noon
    Chicago (after the Jan-7 PM cutoff, before the Jan-8 PM cutoff)."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix=".tmp-dual-", dir=BUILD_ROOT))
        self.arc = Archive.create(self.tmp / "a.sqlite", self.tmp / "cas")
        self.arc._conn.execute("PRAGMA synchronous = OFF")  # test speed
        self._seq = 0
        for s in SESSIONS:
            self._ingest_session(s)
            self._ingest_close(s, 100_000000 + SESSIONS.index(s))
        self.notice_us = cal.us_from_dt(
            datetime(2025, 1, 8, 12, 0, tzinfo=cal.CHICAGO))
        self._seq += 1
        self.arc.ingest_fact(
            instrument_id=INST, field="calendar_notice",
            economic_key=FUTURE,
            value_text='{"action": "closure", "session": "2025-01-09",'
                       ' "reason": "synthetic closure"}',
            source_seq=self._seq, evidence_grade="timestamp_verified",
            release_upper_us=self.notice_us,
            source_id="DUAL-TEST", source_revision="notice-2025-01-09")

    def tearDown(self):
        self.arc.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _ingest_session(self, session, **over):
        self._seq += 1
        kw = dict(instrument_id=INST, field="session", economic_key=session,
                  value_text="regular", source_seq=self._seq,
                  evidence_grade="day_verified",
                  release_upper_us=tape_stamp_us(session),
                  source_id="DUAL-TEST",
                  source_revision=f"sess-{session}")
        kw.update(over)
        return self.arc.ingest_fact(**kw)

    def _ingest_close(self, session, value_int):
        self._seq += 1
        return self.arc.ingest_fact(
            instrument_id=INST, field="close", economic_key=session,
            value_int=value_int, source_seq=self._seq,
            evidence_grade="timestamp_verified",
            release_upper_us=tape_stamp_us(session),
            source_id="DUAL-TEST", source_revision=f"close-{session}")


class TestLateStampedSessions(DualEligibilityCase):
    def test_fixture_stamps_really_are_late(self):
        # Guard against a vacuous fixture: the future sessions' stored
        # eligible_us must be AFTER the origin cutoff, and the old
        # cutoff read must indeed hide them.
        cutoff = pm_cutoff(ORIGIN)
        visible = {f["economic_key"] for f in
                   self.arc.visible_facts(cutoff, INST, "session")}
        self.assertNotIn(FUTURE, visible)
        self.assertNotIn("2025-01-08", visible)
        hist = self.arc.fact_history(INST, "session", FUTURE)
        self.assertEqual(len(hist), 1)
        self.assertGreater(hist[0]["eligible_us"], cutoff)

    def test_late_stamped_future_session_is_listed_at_earlier_cutoff(self):
        known = cal.Calendar.sessions_known_at(self.arc, pm_cutoff(ORIGIN))
        self.assertEqual(known, SESSIONS)

    def test_late_stamped_future_session_is_projectable_target(self):
        calendar = cal.Calendar.from_archive(self.arc, pm_cutoff(ORIGIN))
        self.assertEqual(calendar.nth_subsequent_session(ORIGIN, 1),
                         "2025-01-08")
        self.assertEqual(calendar.nth_subsequent_session(ORIGIN, 2),
                         "2025-01-09")
        self.assertEqual(calendar.nth_subsequent_session(ORIGIN, 3),
                         "2025-01-10")
        self.assertIsNone(calendar.nth_subsequent_session(ORIGIN, 4))


class TestPriceGateUnchanged(DualEligibilityCase):
    def test_future_close_not_visible_at_cutoff(self):
        cutoff = pm_cutoff(ORIGIN)
        # Via the Archive's own as-of read on the close field...
        facts = self.arc.visible_facts(cutoff, INST, "close")
        self.assertNotIn(FUTURE, {f["economic_key"] for f in facts})
        # ...and via the clock's price path used by build_slice.
        closes = clock.visible_closes(self.arc, cutoff, INST)
        self.assertNotIn(FUTURE, closes)
        self.assertNotIn("2025-01-08", closes)
        # Positive control: the origin's own close (tape stamp 20:00 UTC
        # on Jan 7, before the Jan-7 PM cutoff) IS visible, so the gate
        # above is a timing gate, not an empty archive.
        self.assertIn(ORIGIN, closes)
        self.assertIn("2025-01-06", closes)

    def test_future_close_visible_only_after_its_own_stamp(self):
        after = tape_stamp_us(FUTURE) + 1
        closes = clock.visible_closes(self.arc, after, INST)
        self.assertIn(FUTURE, closes)


class TestNoticeAnnouncementEligibility(DualEligibilityCase):
    def test_notice_after_cutoff_does_not_remove_session(self):
        # Notice eligible Jan 8 noon Chicago > Jan-7 PM cutoff.
        known = cal.Calendar.sessions_known_at(self.arc, pm_cutoff(ORIGIN))
        self.assertIn(FUTURE, known)
        calendar = cal.Calendar.from_archive(self.arc, pm_cutoff(ORIGIN))
        self.assertEqual(calendar.notices, [])
        self.assertEqual(calendar.nth_subsequent_session(ORIGIN, 2), FUTURE)

    def test_notice_before_later_cutoff_removes_session(self):
        # The same notice is eligible before the Jan-8 PM cutoff.
        known = cal.Calendar.sessions_known_at(
            self.arc, pm_cutoff("2025-01-08"))
        self.assertNotIn(FUTURE, known)
        calendar = cal.Calendar.from_archive(
            self.arc, pm_cutoff("2025-01-08"))
        self.assertEqual(len(calendar.notices), 1)
        self.assertEqual(calendar.notices[0]["kind"], "closure")
        self.assertEqual(calendar.notices[0]["session"], FUTURE)
        self.assertEqual(calendar.notices[0]["eligible_us"], self.notice_us)
        # Ordinal targets move past the closed session.
        self.assertEqual(
            calendar.nth_subsequent_session(ORIGIN, 2), "2025-01-10")


class TestListingSetExclusions(DualEligibilityCase):
    def test_value_int_zero_session_excluded(self):
        self._ingest_session("2025-01-13", value_int=0)
        self.assertNotIn("2025-01-13", cal.Calendar.sessions_known_at(
            self.arc, pm_cutoff(ORIGIN)))
        self.assertNotIn("2025-01-13", cal.Calendar.sessions_known_at(
            self.arc, 1 << 62))

    def test_tombstone_winning_session_not_listed(self):
        self._ingest_session("2025-01-14")
        self.assertIn("2025-01-14", cal.Calendar.sessions_known_at(
            self.arc, pm_cutoff(ORIGIN)))
        self._seq += 1
        self.arc.ingest_fact(
            instrument_id=INST, field="session", economic_key="2025-01-14",
            tombstone=True, source_seq=self._seq,
            evidence_grade="day_verified",
            release_upper_us=tape_stamp_us("2025-01-14"),
            source_id="DUAL-TEST", source_revision="sess-2025-01-14-tomb")
        # The winning version at the listing bound is the tombstone, so
        # the key is not listed (the documented realized-set caveat).
        self.assertNotIn("2025-01-14", cal.Calendar.sessions_known_at(
            self.arc, pm_cutoff(ORIGIN)))

    def test_same_sequence_conflict_session_not_listed(self):
        self._seq += 1
        seq = self._seq
        self.arc.ingest_fact(
            instrument_id=INST, field="session", economic_key="2025-01-15",
            value_text="regular", source_seq=seq,
            evidence_grade="day_verified",
            release_upper_us=tape_stamp_us("2025-01-15"),
            source_id="DUAL-TEST", source_revision="sess-2025-01-15-a")
        self.arc.ingest_fact(
            instrument_id=INST, field="session", economic_key="2025-01-15",
            value_text="early_close", source_seq=seq,
            evidence_grade="day_verified",
            release_upper_us=tape_stamp_us("2025-01-15"),
            source_id="DUAL-TEST", source_revision="sess-2025-01-15-b")
        self.assertNotIn("2025-01-15", cal.Calendar.sessions_known_at(
            self.arc, pm_cutoff(ORIGIN)))


class TestPrefixPropertyNotices(unittest.TestCase):
    """Appending a notice eligible after the cutoff must not change the
    calendar known at that cutoff (notices keep announcement
    eligibility, even though base existence does not use the cutoff)."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix=".tmp-dualpfx-",
                                         dir=BUILD_ROOT))
        self.arc = Archive.create(self.tmp / "a.sqlite", self.tmp / "cas")
        self.arc._conn.execute("PRAGMA synchronous = OFF")  # test speed
        seq = 0
        for s in SESSIONS:
            seq += 1
            self.arc.ingest_fact(
                instrument_id=INST, field="session", economic_key=s,
                value_text="regular", source_seq=seq,
                evidence_grade="day_verified",
                release_upper_us=tape_stamp_us(s),
                source_id="DUAL-TEST", source_revision=f"sess-{s}")
        self._seq = seq

    def tearDown(self):
        self.arc.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_appending_later_notice_leaves_earlier_calendar_unchanged(self):
        cutoff = pm_cutoff(ORIGIN)
        before_sessions = cal.Calendar.sessions_known_at(self.arc, cutoff)
        before = cal.Calendar.from_archive(self.arc, cutoff)
        self.assertEqual(before_sessions, SESSIONS)
        self.assertEqual(before.notices, [])

        self._seq += 1
        self.arc.ingest_fact(
            instrument_id=INST, field="calendar_notice",
            economic_key=FUTURE,
            value_text='{"action": "closure", "session": "2025-01-09",'
                       ' "reason": "appended later"}',
            source_seq=self._seq, evidence_grade="timestamp_verified",
            release_upper_us=cal.us_from_dt(
                datetime(2025, 1, 8, 12, 0, tzinfo=cal.CHICAGO)),
            source_id="DUAL-TEST", source_revision="notice-late")

        after_sessions = cal.Calendar.sessions_known_at(self.arc, cutoff)
        after = cal.Calendar.from_archive(self.arc, cutoff)
        self.assertEqual(after_sessions, before_sessions)
        self.assertEqual(after.notices, [])
        self.assertEqual(after.nth_subsequent_session(ORIGIN, 2), FUTURE)
        # Control: the appended notice is real -- at a cutoff after its
        # eligibility it DOES remove the session.
        later = cal.Calendar.sessions_known_at(
            self.arc, pm_cutoff("2025-01-08"))
        self.assertNotIn(FUTURE, later)


class TestTwoClassExistenceBound(unittest.TestCase):
    """The refined derivation: the FIRST listing's stamp classifies the
    session.  Within its own ET day -> tape-stamped (eligible at every
    cutoff).  Outside -> publication-stamped (eligible strictly after
    the stamp, which is the publication bound of the calendar version
    that first listed it)."""

    def _make_archive(self, name, session_stamps):
        """session_stamps: list of (session, release_upper_us)."""
        tmp = Path(tempfile.mkdtemp(prefix=f".tmp-dual2-{name}-",
                                    dir=BUILD_ROOT))
        arc = Archive.create(tmp / "a.sqlite", tmp / "cas")
        arc._conn.execute("PRAGMA synchronous = OFF")  # test speed only
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        self.addCleanup(arc.close)
        seq = 0
        for session, stamp in session_stamps:
            seq += 1
            arc.ingest_fact(
                instrument_id=INST, field="session", economic_key=session,
                value_text="regular", source_seq=seq,
                evidence_grade="day_verified", release_upper_us=stamp,
                source_id="DUAL-TEST", source_revision=f"sess-{session}")
        return arc

    def test_retroactive_listing_is_bound_gated(self):
        # (i) Session 2025-02-14 first listed 30 days AFTER its own day:
        # publication-stamped, so invisible before/at its bound and
        # visible strictly after it.
        retro = "2025-02-14"
        stamp = tape_stamp_us(retro) + 30 * 24 * 3600 * 1_000_000
        arc = self._make_archive(
            "retro", [(s, tape_stamp_us(s)) for s in SESSIONS]
            + [(retro, stamp)])
        self.assertNotIn(retro, cal.Calendar.sessions_known_at(
            arc, pm_cutoff(ORIGIN)))
        # Equality defers (strict-before): at the bound itself, still
        # not listed.
        self.assertNotIn(retro, cal.Calendar.sessions_known_at(arc, stamp))
        self.assertIn(retro, cal.Calendar.sessions_known_at(arc, stamp + 1))
        # The tape-stamped January sessions are unaffected throughout.
        self.assertEqual(
            [s for s in cal.Calendar.sessions_known_at(arc, stamp + 1)
             if s in SESSIONS], SESSIONS)

    def test_tape_stamped_session_projectable_from_weeks_earlier(self):
        # (ii) Weekly sessions, all tape-stamped (20:00 UTC on their own
        # day): the Jan-28 session is projectable from the Jan-7 origin,
        # three weeks before its own tape stamp exists.
        weekly = ["2025-01-06", "2025-01-07", "2025-01-14",
                  "2025-01-21", "2025-01-28"]
        arc = self._make_archive(
            "tape", [(s, tape_stamp_us(s)) for s in weekly])
        cutoff = pm_cutoff(ORIGIN)
        self.assertGreater(tape_stamp_us("2025-01-28"), cutoff)  # guard
        calendar = cal.Calendar.from_archive(arc, cutoff)
        self.assertEqual(calendar.sessions, weekly)
        self.assertEqual(calendar.nth_subsequent_session(ORIGIN, 3),
                         "2025-01-28")

    def test_future_session_extra_does_not_change_earlier_calendar(self):
        # (iii) Control-2 shape in miniature: base archive (Phase-1
        # style EARLY publication stamps) vs base + a future session
        # first published next year -> identical sessions_known_at at a
        # sampled cutoff before that publication bound.
        early = cal.us_from_dt(datetime(2024, 12, 1, 0, 0,
                                        tzinfo=cal.CHICAGO))
        base_sessions = SESSIONS + ["2025-01-13", "2025-02-07"]
        future_stamp = cal.us_from_dt(datetime(2026, 1, 5, tzinfo=ET))
        arc_a = self._make_archive(
            "mini-a", [(s, early) for s in base_sessions])
        arc_b = self._make_archive(
            "mini-b", [(s, early) for s in base_sessions]
            + [("2025-03-03", future_stamp)])
        cutoff = pm_cutoff("2025-02-07")
        known_a = cal.Calendar.sessions_known_at(arc_a, cutoff)
        known_b = cal.Calendar.sessions_known_at(arc_b, cutoff)
        self.assertEqual(known_b, known_a)
        self.assertNotIn("2025-03-03", known_b)
        # Control: the extra listing is bound-gated, not ignored -- after
        # its publication bound it IS in B's calendar (and never in A's).
        self.assertIn("2025-03-03", cal.Calendar.sessions_known_at(
            arc_b, future_stamp + 1))
        self.assertNotIn("2025-03-03", cal.Calendar.sessions_known_at(
            arc_a, future_stamp + 1))
        # The base sessions' stamps precede their own days' ends by
        # weeks (EARLY = Dec 1), so they are publication-stamped with a
        # bound before every sampled cutoff: listed in both archives.
        self.assertEqual(known_a, sorted(base_sessions))


if __name__ == "__main__":
    unittest.main()
