"""CHECKER ARM — independent adversarial controls for PIT replay Phase 1.

Written from PIT-REPLAY-DESIGN.md sections 2/3/5/6, not from the workers'
summaries.  Every control drives the NORMAL path:
Archive ingest -> clock slice -> worker forecast -> book commit -> resolver
score.  Each control has a known-good fixture on the real system and at
least one deliberately leaky variant (a subclassed gate in THIS harness)
that must make the corresponding assertion FAIL for the intended reason.

Fixtures are synthetic only (fake instrument IDs).  The design's own dated
examples (Jan 9 2025 closure announced Dec 30; split arithmetic) are used
as labeled synthetic fixtures with invented prices.

Lookback is shrunk to 3-5 (production default 252) via the rules/clock
config parameters; the production rule path (pit.clock / pit.worker
pm-reference-v1 code) is what executes.  See CHECKER-REPORT.md.

Run: python3 -m unittest tests.test_controls -v
"""

import ast
import importlib.util
import json
import shutil
import sqlite3
import sys
import tempfile
import unittest
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pit import calendar as cal  # noqa: E402
from pit import clock, worker  # noqa: E402
from pit.archive import Archive, ArchiveError  # noqa: E402
from pit.book import Book  # noqa: E402
from pit.paths import BUILD_ROOT, PathRefusedError, resolve_data_path  # noqa: E402

ET = ZoneInfo("America/New_York")
CT = ZoneInfo("America/Chicago")
EARLY = 1_540_000_000_000_000  # before every fixture session
FAR = 1 << 62


def weekdays(start, n):
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def price_pattern(i):
    """Deterministic varied synthetic closes (micro-USD)."""
    return (1000 + ((i * 37) % 41) - 20) * 100_000


# --------------------------------------------------------------------------
# Leaky gate variants (checker harness only; never in pit/)
# --------------------------------------------------------------------------

def _winners(rows):
    win = {}
    for row in rows:
        key = (row["instrument_id"], row["field"], row["economic_key"])
        cur = win.get(key)
        if cur is None or (row["source_seq"], row["fact_id"]) > (
                cur["source_seq"], cur["fact_id"]):
            win[key] = row
    out = []
    for r in win.values():
        if r["tombstone"]:
            continue
        out.append({k: r[k] for k in (
            "fact_id", "instrument_id", "field", "economic_key", "value_int",
            "value_text", "eligible_us", "source_seq", "evidence_grade",
            "artifact_hash")})
        out[-1]["tombstone"] = False
    out.sort(key=lambda d: (d["instrument_id"], d["field"], d["economic_key"]))
    return out


class _GateVariant(Archive):
    """Base for leaky gates: same winner selection, different time filter."""
    WHERE = ""

    def visible_facts(self, cutoff_us, instrument_id=None, field=None,
                      include_reconstructed=False):
        sql = ("SELECT * FROM fact_version WHERE quarantined = 0 "
               "AND evidence_grade IN ('timestamp_verified','day_verified') "
               f"AND {self.WHERE}")
        params = [int(cutoff_us)]
        if instrument_id is not None:
            sql += " AND instrument_id = ?"
            params.append(instrument_id)
        if field is not None:
            sql += " AND field = ?"
            params.append(field)
        return _winners(self._conn.execute(sql, params).fetchall())


class LeakyEffectiveGate(_GateVariant):
    """Variant 1(a): gate keyed on effective/period time, not eligible time."""
    WHERE = "COALESCE(effective_start_us, eligible_us) < ?"


class LeakyInclusiveGate(_GateVariant):
    """Variant 1(b): inclusive equality, eligible_at <= cutoff."""
    WHERE = "eligible_us <= ?"


class LeakyEarlySupersession(Archive):
    """Variant 2: as-of returns the latest revision regardless of eligibility."""

    def visible_facts(self, cutoff_us, instrument_id=None, field=None,
                      include_reconstructed=False):
        sql = ("SELECT * FROM fact_version WHERE quarantined = 0 "
               "AND evidence_grade IN ('timestamp_verified','day_verified')")
        params = []
        if instrument_id is not None:
            sql += " AND instrument_id = ?"
            params.append(instrument_id)
        if field is not None:
            sql += " AND field = ?"
            params.append(field)
        return _winners(self._conn.execute(sql, params).fetchall())


# --------------------------------------------------------------------------
# Shared harness
# --------------------------------------------------------------------------

class CheckerCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix=".tmp-chk-", dir=BUILD_ROOT))
        self._open = []

    def tearDown(self):
        for obj in self._open:
            try:
                obj.close()
            except Exception:
                pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def make_archive(self, name, cls=Archive):
        root = self.tmp / name
        root.mkdir(parents=True, exist_ok=True)
        arc = cls.create(root / "arc.sqlite", root / "cas")
        arc._conn.execute("PRAGMA synchronous = OFF")  # test speed only
        self._open.append(arc)
        return arc, root

    def make_book(self, root, run_id="run-1"):
        book = Book(root / "book.sqlite")
        self._open.append(book)
        book.create_run(run_id, {"synthetic": True}, {"rule": "pm-reference-v1"})
        return book


def ingest_market(arc, inst, sessions, prices, seq_start=0,
                  close_release=None, extra_facts=()):
    """Sessions (day_verified, early) + closes (eligible 1h before PM cut)."""
    seq = seq_start
    for s in sessions:
        seq += 1
        arc.ingest_fact(
            instrument_id=inst, field="session", economic_key=s,
            value_text="regular", source_seq=seq, evidence_grade="day_verified",
            release_upper_us=EARLY, source_id="SYN",
            source_revision=f"sess-{s}")
    for s in sessions:
        if s not in prices:
            continue
        seq += 1
        rel = (close_release or {}).get(
            s, cal.session_pm_cutoff_us(s) - 3_600_000_000)
        arc.ingest_fact(
            instrument_id=inst, field="close", economic_key=s,
            value_int=prices[s], source_seq=seq,
            evidence_grade="timestamp_verified", release_upper_us=rel,
            source_id="SYN", source_revision=f"close-{s}-v1")
    for kw in extra_facts:
        seq += 1
        base = dict(instrument_id=inst, evidence_grade="timestamp_verified",
                    release_upper_us=EARLY, source_id="SYN", source_seq=seq)
        base.update(kw)
        arc.ingest_fact(**base)
    return seq


def run_pipeline(arc, root, inst, origins, lookback=5, horizons=(1, 5),
                 book=None, run_id="run-1"):
    """Normal path: clock -> worker -> (optional) book commit."""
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
    return results, by_session, issues


def resolve_from_archive(book, arc, inst, targets, run_id="run-1"):
    for t in sorted(set(targets)):
        for fact in arc.fact_history(inst, "close", t):
            if fact["tombstone"] or fact["value_int"] is None:
                continue
            book.ingest_outcome(inst, t, fact["value_int"],
                                fact["eligible_us"], fact["source_seq"],
                                fact["fact_id"])
    return book.resolve(run_id, archive=arc)


# ==========================================================================
# Control 1 — future canary + equality boundary
# ==========================================================================

class TestControl1Canary(CheckerCase):
    INST = "INST-CHK-001"
    DAY = date(2025, 3, 14)  # synthetic Friday
    T = cal.us_from_dt(datetime.combine(DAY, time(10, 10), tzinfo=ET))

    def _fixture(self, name, cls=Archive):
        arc, _root = self.make_archive(name, cls)
        # Ordinary fact on its own key, eligible 09:59 ET (before T).
        arc.ingest_fact(
            instrument_id=self.INST, field="close", economic_key="2025-03-13",
            value_int=100_000000, source_seq=1,
            evidence_grade="timestamp_verified",
            release_upper_us=self.T - 11 * 60 * 1_000_000,
            effective_start_us=cal.us_from_dt(
                datetime(2025, 3, 13, tzinfo=ET)),
            source_id="SYN", source_revision="ord-1")
        # Canary: revision of an OLD-period fact, eligible exactly at T.
        arc.ingest_fact(
            instrument_id=self.INST, field="close", economic_key="2025-03-12",
            value_int=100_000000, source_seq=1,
            evidence_grade="timestamp_verified",
            release_upper_us=self.T - 11 * 60 * 1_000_000,
            effective_start_us=cal.us_from_dt(
                datetime(2025, 3, 12, tzinfo=ET)),
            source_id="SYN", source_revision="can-1")
        arc.ingest_fact(
            instrument_id=self.INST, field="close", economic_key="2025-03-12",
            value_int=999_000000, source_seq=2,
            evidence_grade="timestamp_verified",
            release_upper_us=self.T,
            effective_start_us=cal.us_from_dt(
                datetime(2025, 3, 12, tzinfo=ET)),
            source_id="SYN", source_revision="can-2")
        return arc

    def _values(self, arc, cutoff, key):
        return [f["value_int"] for f in arc.visible_facts(
            cutoff, self.INST, "close") if f["economic_key"] == key]

    def assert_canary_gate(self, arc):
        for cutoff in (self.T - 1, self.T, self.T + 1):
            # Ordinary fact visible at all three cutoffs.
            self.assertEqual(self._values(arc, cutoff, "2025-03-13"),
                             [100_000000], f"ordinary at cutoff {cutoff}")
        # Canary revision visible ONLY after T (strict-before cut).
        self.assertEqual(self._values(arc, self.T - 1, "2025-03-12"),
                         [100_000000])
        self.assertEqual(self._values(arc, self.T, "2025-03-12"),
                         [100_000000])  # equality defers the fact
        self.assertEqual(self._values(arc, self.T + 1, "2025-03-12"),
                         [999_000000])

    def test_real_gate(self):
        self.assert_canary_gate(self._fixture("c1-real"))

    def test_variant_effective_gate_fails(self):
        arc = self._fixture("c1-eff", LeakyEffectiveGate)
        with self.assertRaises(AssertionError):
            self.assert_canary_gate(arc)

    def test_variant_inclusive_gate_fails(self):
        arc = self._fixture("c1-inc", LeakyInclusiveGate)
        with self.assertRaises(AssertionError):
            self.assert_canary_gate(arc)

    def _slice_fixture(self, name, cls=Archive):
        """Origin close revised with eligibility exactly at the PM cutoff."""
        arc, root = self.make_archive(name, cls)
        sessions = weekdays(date(2025, 3, 10), 5)  # Mar 10..14
        prices = {s: price_pattern(i) for i, s in enumerate(sessions)}
        ingest_market(arc, self.INST, sessions, prices)
        origin = sessions[-1]
        cutoff = cal.session_pm_cutoff_us(origin)
        arc.ingest_fact(
            instrument_id=self.INST, field="close", economic_key=origin,
            value_int=777_000000, source_seq=900,
            evidence_grade="timestamp_verified", release_upper_us=cutoff,
            source_id="SYN", source_revision="close-rev-at-cutoff")
        return arc, root, origin, prices[origin]

    def test_slice_level_boundary_real_and_variant(self):
        arc, _r, origin, spot = self._slice_fixture("c1-slice-real")
        built = clock.build_slice(arc, self.INST, origin,
                                  horizons=(1,), lookback=3)
        self.assertEqual(built["status"], "ok")
        self.assertEqual(built["slice"]["spot"]["close_int"], spot)
        # Inclusive variant: the worker's slice now carries the revision
        # whose eligibility EQUALS the cutoff -> the spot assertion fails.
        arc2, _r2, origin2, spot2 = self._slice_fixture(
            "c1-slice-inc", LeakyInclusiveGate)
        built2 = clock.build_slice(arc2, self.INST, origin2,
                                   horizons=(1,), lookback=3)
        self.assertEqual(built2["status"], "ok")
        with self.assertRaises(AssertionError):
            self.assertEqual(built2["slice"]["spot"]["close_int"], spot2)
        self.assertEqual(built2["slice"]["spot"]["close_int"], 777_000000)


# ==========================================================================
# Control 2 — prefix invariance
# ==========================================================================

class TestControl2PrefixInvariance(CheckerCase):
    INST = "INST-CHK-002"
    SESSIONS = weekdays(date(2025, 1, 6), 30)
    SAMPLED = [SESSIONS[24], SESSIONS[26], SESSIONS[28]]

    def _base(self, name, cls=Archive):
        arc, root = self.make_archive(name, cls)
        prices = {s: price_pattern(i) for i, s in enumerate(self.SESSIONS)}
        ingest_market(arc, self.INST, self.SESSIONS, prices)
        return arc, root, prices

    def _post_cut_extras(self, arc, prices):
        """Records eligible only AFTER every sampled origin's cutoff:
        a future split factor, a future amendment of a lookback close,
        a future calendar session + its closes (target labels), future
        gap/coverage records, a symbol mapping; plus a deletion
        (tombstone) of one of those future records, ingested scrambled."""
        fut = cal.us_from_dt(datetime(2026, 1, 5, tzinfo=ET))
        facts = [
            dict(field="action", economic_key=self.SESSIONS[29],
                 value_int=3_000000, release_upper_us=fut,
                 source_revision="future-split"),
            dict(field="close", economic_key=self.SESSIONS[20],
                 value_int=prices[self.SESSIONS[20]] * 3, source_seq=950,
                 release_upper_us=fut, source_revision="future-amendment"),
            dict(field="session", economic_key="2025-03-03",
                 value_text="regular", release_upper_us=fut,
                 source_revision="future-session"),
            dict(field="close", economic_key="2025-03-03",
                 value_int=555_000000, release_upper_us=fut,
                 source_revision="future-close"),
            dict(field="listing", economic_key="2025-03-03",
                 value_text="CHKX", release_upper_us=fut,
                 source_revision="future-symbol-map"),
            dict(field="close", economic_key="2025-03-03", value_int=None,
                 tombstone=True, source_seq=960, release_upper_us=fut + 1000,
                 source_revision="future-close-delete"),
        ]
        for kw in facts:  # scrambled order on purpose
            base = dict(instrument_id=self.INST,
                        evidence_grade="timestamp_verified",
                        source_id="SYN", source_seq=940)
            base.update(kw)
            arc.ingest_fact(**base)
        arc.record_gap(reason="source_outage", source_id="SYN",
                       session_date="2025-03-03", instrument_id=self.INST,
                       field="close", first_observable_cutoff_us=fut,
                       auditor_only_diagnosis="future diagnosis")
        arc.record_coverage(source_id="SYN", session_date="2025-03-03",
                            instrument_id=self.INST, field="close",
                            expected_count=1, received_count=0, status="gap",
                            first_observable_cutoff_us=fut)

    def _sampled_hashes(self, arc, root):
        _res, _by, issues = run_pipeline(arc, root, self.INST, self.SAMPLED,
                                         lookback=5, horizons=(1, 5))
        out = {}
        for s in self.SAMPLED:
            self.assertIn(s, issues)
            out[s] = (issues[s]["slice_id"], issues[s]["issue_hash"])
        return out

    def assert_invariance(self, hashes_a, hashes_b):
        self.assertEqual(hashes_a, hashes_b)

    def test_prefix_invariance_real(self):
        arc_a, root_a, _p = self._base("c2-a")
        hashes_a = self._sampled_hashes(arc_a, root_a)
        arc_b, root_b, prices = self._base("c2-b")
        self._post_cut_extras(arc_b, prices)
        hashes_b = self._sampled_hashes(arc_b, root_b)
        self.assert_invariance(hashes_a, hashes_b)
        # Visible fact IDs at a sampled cutoff are also identical.
        cut = cal.session_pm_cutoff_us(self.SAMPLED[0])
        ids_a = sorted(f["fact_id"] for f in arc_a.visible_facts(
            cut, self.INST, "close"))
        ids_b = sorted(f["fact_id"] for f in arc_b.visible_facts(
            cut, self.INST, "close"))
        self.assertEqual(ids_a, ids_b)

    def test_variant_early_supersession_fails(self):
        arc_a, root_a, _p = self._base("c2-va")
        hashes_a = self._sampled_hashes(arc_a, root_a)
        arc_b, root_b, prices = self._base("c2-vb", LeakyEarlySupersession)
        self._post_cut_extras(arc_b, prices)
        hashes_b = self._sampled_hashes(arc_b, root_b)
        with self.assertRaises(AssertionError):
            self.assert_invariance(hashes_a, hashes_b)


# ==========================================================================
# Control 3 — bar / tape revisions
# ==========================================================================

class TestControl3BarTape(CheckerCase):
    INST = "INST-CHK-003"

    def test_bar_close_absent_at_bar_start(self):
        arc, root = self.make_archive("c3-bar")
        bar_start = cal.us_from_dt(datetime(2025, 4, 7, 9, 30, tzinfo=ET))
        bar_end = cal.us_from_dt(datetime(2025, 4, 7, 16, 0, tzinfo=ET))
        arc.ingest_fact(
            instrument_id=self.INST, field="close", economic_key="2025-04-07",
            value_int=212_500000, source_seq=1,
            evidence_grade="timestamp_verified",
            release_lower_us=bar_end, release_upper_us=bar_end,
            effective_start_us=bar_start, effective_end_us=bar_end,
            source_id="SYN", source_revision="bar-2025-04-07")
        self.assertEqual(arc.visible_facts(bar_start, self.INST, "close"), [])
        self.assertEqual(arc.visible_facts(bar_end, self.INST, "close"), [])
        got = arc.visible_facts(bar_end + 1, self.INST, "close")
        self.assertEqual([f["value_int"] for f in got], [212_500000])
        # Normal path: an origin whose PM cutoff precedes the close's
        # eligibility gets a typed skip, not a slice with a leaked close.
        sessions = weekdays(date(2025, 4, 7), 5)
        prices = {s: price_pattern(i) for i, s in enumerate(sessions)}
        arc2, root2 = self.make_archive("c3-bar2")
        ingest_market(arc2, self.INST, sessions, prices, close_release={
            sessions[0]: cal.session_pm_cutoff_us(sessions[0]) + 1_000_000})
        built = clock.build_slice(arc2, self.INST, sessions[0],
                                  horizons=(1,), lookback=3)
        self.assertEqual(built["status"], "skip")
        self.assertEqual(built["skip"]["type"], "no_vintage")
        # The next origin's slice does carry the (now eligible) close.
        built2 = clock.build_slice(arc2, self.INST, sessions[1],
                                   horizons=(1,), lookback=3)
        self.assertEqual(built2["status"], "ok")
        seen = {c["session"]: c["close_int"] for c in built2["slice"]["closes"]}
        self.assertEqual(seen[sessions[0]], prices[sessions[0]])

    def test_trade_correction_cancel_sequence(self):
        arc, _root = self.make_archive("c3-tape")
        t1, t2, t3 = EARLY + 1000, EARLY + 2000, EARLY + 3000
        arc.ingest_fact(
            instrument_id=self.INST, field="trade", economic_key="T-1001",
            value_int=50_000000, source_seq=1,
            evidence_grade="timestamp_verified", release_upper_us=t1,
            source_id="SYN", source_revision="trade-orig")
        corr = arc.ingest_fact(
            instrument_id=self.INST, field="trade", economic_key="T-1001",
            value_int=55_000000, source_seq=2,
            evidence_grade="timestamp_verified", release_upper_us=t2,
            source_id="SYN", source_revision="trade-corr")
        arc.ingest_fact(
            instrument_id=self.INST, field="trade", economic_key="T-1001",
            value_int=None, tombstone=True, source_seq=3,
            evidence_grade="timestamp_verified", release_upper_us=t3,
            source_id="SYN", source_revision="trade-cancel",
            supersedes_id=corr)

        def visible(cutoff):
            return [f["value_int"] for f in arc.visible_facts(
                cutoff, self.INST, "trade")]
        self.assertEqual(visible(t1 + 1), [50_000000])   # original first
        self.assertEqual(visible(t2 + 1), [55_000000])   # corrected after
        self.assertEqual(visible(t3 + 1), [])            # cancel removes it
        hist = arc.fact_history(self.INST, "trade", "T-1001")
        self.assertEqual(len(hist), 3)
        self.assertTrue(hist[-1]["tombstone"])  # explicit cancel record

    def test_missing_companion_produces_typed_gap_not_silent_value(self):
        """Design sec.5: a correction with a missing companion record must
        produce an explicit gap.  The archive must refuse with a TYPED
        error (its own ArchiveError hierarchy) or record a gap — a raw
        sqlite3.IntegrityError with no gap entry does not meet the
        contract."""
        arc, _root = self.make_archive("c3-companion")
        with self.assertRaises(ArchiveError):
            arc.ingest_fact(
                instrument_id=self.INST, field="trade", economic_key="T-2002",
                value_int=55_000000, source_seq=2,
                evidence_grade="timestamp_verified",
                release_upper_us=EARLY + 2000, source_id="SYN",
                source_revision="corr-without-original", supersedes_id=999999)

    def test_same_sequence_conflict_is_not_a_coin_flip(self):
        """Design sec.3: an ambiguous same-sequence conflict must be
        refused/quarantined.  Two conflicting values under the SAME
        source_seq (different revision keys) must not resolve to
        whichever was ingested last."""
        winners = []
        for name, order in (("c3-seq-ab", ("a", "b")), ("c3-seq-ba", ("b", "a"))):
            arc, _root = self.make_archive(name)
            vals = {"a": 100_000000, "b": 200_000000}
            for tag in order:
                arc.ingest_fact(
                    instrument_id=self.INST, field="close",
                    economic_key="2025-04-07", value_int=vals[tag],
                    source_seq=7, evidence_grade="timestamp_verified",
                    release_upper_us=EARLY + 10, source_id="SYN",
                    source_revision=f"seq7-{tag}")
            vis = arc.visible_facts(EARLY + 100, self.INST, "close")
            winners.append([f["value_int"] for f in vis])
            hist = arc.fact_history(self.INST, "close", "2025-04-07")
            self.assertTrue(
                any(h["quarantined"] for h in hist) or vis == [],
                "same-sequence conflict was neither quarantined nor gapped")
        self.assertEqual(winners[0], winners[1],
                         "winner depends on ingest order (coin flip)")


# ==========================================================================
# Control 4 — calendar / target (DST, holiday, early close, Jan 9 closure)
# ==========================================================================

class TestControl4Calendar(CheckerCase):
    INST = "INST-CHK-004"

    def test_dst_pm_edition_stays_2200_chicago(self):
        cases = {  # session -> expected UTC hour of the 22:00 Chicago cut
            "2025-03-07": 4,   # CST (UTC-6): 22:00 -> 04:00 UTC next day
            "2025-03-10": 3,   # CDT (UTC-5) after Mar 9 spring-forward
            "2025-10-31": 3,   # CDT
            "2025-11-03": 4,   # CST after Nov 2 fall-back
        }
        for session, utc_hour in cases.items():
            cut = cal.session_pm_cutoff_us(session)
            local = cal.dt_from_us(cut).astimezone(CT)
            self.assertEqual((local.hour, local.minute), (22, 0), session)
            self.assertEqual(local.date().isoformat(), session)
            utc = cal.dt_from_us(cut)
            self.assertEqual(utc.hour, utc_hour, session)

    def _calendar_fixture(self, name, jan9_close=False):
        arc, root = self.make_archive(name)
        sessions = weekdays(date(2024, 11, 1), 54)
        # Holidays (Dec 25, Jan 1) are weekdays but have no session fact.
        sessions = [s for s in sessions
                    if s <= "2025-01-13"
                    and s not in ("2024-12-25", "2025-01-01")]
        self.assertNotIn("2025-01-01", sessions)
        self.assertIn("2025-01-09", sessions)
        prices = {s: price_pattern(i) for i, s in enumerate(sessions)}
        if not jan9_close:
            # Jan 9 was SCHEDULED (session fact exists) but the market was
            # closed that day: no official close was ever published for it.
            del prices["2025-01-09"]
        seq = ingest_market(arc, self.INST, sessions, prices)
        # Early close Dec 24: re-mark its session fact via a revision.
        seq += 1
        arc.ingest_fact(
            instrument_id=self.INST, field="session",
            economic_key="2024-12-24", value_text="early_close",
            source_seq=seq, evidence_grade="day_verified",
            release_upper_us=EARLY, source_id="SYN",
            source_revision="sess-2024-12-24-early")
        # Closure notice for Jan 9, eligible Dec 30 12:00 Chicago
        # (synthetic fixture of the design's dated example).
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

    def test_closure_amendment_and_no_synthesized_outcome(self):
        arc, root, sessions, _prices = self._calendar_fixture("c4-main")
        before = cal.Calendar.from_archive(
            arc, cal.us_from_dt(datetime(2024, 12, 29, 22, 0, tzinfo=CT)))
        after = cal.Calendar.from_archive(
            arc, cal.us_from_dt(datetime(2024, 12, 31, 22, 0, tzinfo=CT)))
        # Holiday: no session; early close: still a session.
        self.assertNotIn("2025-01-01", before.sessions)
        self.assertIn("2024-12-24", before.sessions)
        self.assertEqual(before.nth_subsequent_session("2024-12-31", 1),
                         "2025-01-02")  # clock advances over the holiday
        # Before the notice, Jan 9 is the 21st subsequent session of Dec 9.
        self.assertEqual(before.nth_subsequent_session("2024-12-09", 21),
                         "2025-01-09")
        self.assertNotIn("2025-01-09", after.sessions)
        amendments = before.target_amendments(after, "2024-12-09", [21])
        self.assertEqual(len(amendments), 1)
        self.assertEqual(amendments[0]["old_target_session"], "2025-01-09")
        self.assertEqual(amendments[0]["new_target_session"], "2025-01-10")
        self.assertEqual(amendments[0]["notice_eligible_us"], self.notice_us)

        # Normal path: the pre-notice origin Dec 9 issues with target
        # Jan 9 (h21); the post-notice origin Jan 8 targets Jan 10 (h1).
        book = self.make_book(root)
        origins = ["2024-12-09", "2025-01-08"]
        _res, _by, issues = run_pipeline(
            arc, root, self.INST, origins, lookback=3, horizons=(1, 5, 21),
            book=book)
        self.assertEqual(issues["2024-12-09"]["legs"]["21"]["target_session"],
                         "2025-01-09")
        self.assertEqual(issues["2025-01-08"]["legs"]["1"]["target_session"],
                         "2025-01-10")
        # No Jan 9 close exists anywhere; resolution must synthesize none.
        targets = [leg["target_session"] for iss in issues.values()
                   for leg in iss["legs"].values()
                   if leg["status"] == "issued"]
        resolve_from_archive(book, arc, self.INST, targets)
        rows = book.db.execute(
            "SELECT COUNT(*) AS n FROM outcome_version"
            " WHERE target_session = '2025-01-09'").fetchone()
        self.assertEqual(rows["n"], 0)
        scored = book.db.execute(
            "SELECT origin_session, horizon FROM score WHERE run_id='run-1'"
        ).fetchall()
        self.assertFalse(any(r["origin_session"] == "2024-12-09"
                             and r["horizon"] == 21 for r in scored),
                         "a Jan 9 outcome was synthesized")
        self.assertTrue(any(r["origin_session"] == "2025-01-08"
                            and r["horizon"] == 1 for r in scored))

    def test_resolver_rejects_print_for_cancelled_session(self):
        """Design sec.2: targets are ORDINAL session counts ('21st
        subsequent session close') and 'the resolver uses the realized
        calendar'.  A stray print stamped with the cancelled Jan 9 date
        is not the 21st session close; the resolver must not score the
        pre-notice leg against it (the amended target is Jan 10)."""
        arc, root, _sessions, _p = self._calendar_fixture(
            "c4-stray", jan9_close=True)
        book = self.make_book(root)
        _res, _by, issues = run_pipeline(
            arc, root, self.INST, ["2024-12-09"], lookback=3,
            horizons=(1, 5, 21), book=book)
        self.assertEqual(issues["2024-12-09"]["legs"]["21"]["target_session"],
                         "2025-01-09")
        # A stray Jan 9 print reaches the resolver (vendor error class).
        book.ingest_outcome(self.INST, "2025-01-09", 123_000000,
                            cal.session_pm_cutoff_us("2025-01-09")
                            - 3_600_000_000, 42, "stray-print")
        book.resolve("run-1", archive=arc)
        scored = book.db.execute(
            "SELECT COUNT(*) AS n FROM score WHERE run_id='run-1'"
            " AND origin_session='2024-12-09' AND horizon=21").fetchone()
        self.assertEqual(scored["n"], 0,
                         "resolver scored a leg against a print for a "
                         "session the realized calendar says never happened")


# ==========================================================================
# Control 5 — training / settlement isolation
# ==========================================================================

class TestControl5Isolation(CheckerCase):
    INST = "INST-CHK-005"
    SESSIONS = weekdays(date(2025, 1, 6), 30)

    def test_worker_module_has_no_archive_or_db_access(self):
        src = (BUILD_ROOT / "pit" / "worker.py").read_text()
        tree = ast.parse(src)
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                imported.add(node.module or "")
        self.assertFalse(any("archive" in m for m in imported), imported)
        self.assertNotIn("sqlite3", imported)
        self.assertFalse(any("forecast_book" in m for m in imported), imported)
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        attrs = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
        self.assertNotIn("sqlite3", names | attrs)

    def test_path_guard_and_typed_dynamic_refusals(self):
        arc, root = self.make_archive("c5-guard")
        book = self.make_book(root)
        live_book = Path.home() / "workspace" / "stocks-page" / "forecast_book.py"
        with self.assertRaises(PathRefusedError):
            resolve_data_path(live_book)
        with self.assertRaises(PathRefusedError):
            Archive.open("/tmp/chk-outside.sqlite", "/tmp/chk-outside-cas")
        with self.assertRaises(Exception):
            Book("/tmp/chk-outside-book.sqlite")
        # Worker handed a DB path as its "slice" fails typed (ValueError
        # family: UnicodeDecodeError / JSONDecodeError), never issues.
        with self.assertRaises(ValueError):
            worker.forecast(root / "arc.sqlite")
        with self.assertRaises(ValueError):
            worker.forecast(root / "book.sqlite")
        with self.assertRaises(Exception):
            clock.run_clock(arc, self.INST, slice_dir="/tmp/chk-slices")

    def _pipeline(self, name):
        arc, root = self.make_archive(name)
        prices = {s: price_pattern(i) for i, s in enumerate(self.SESSIONS)}
        ingest_market(arc, self.INST, self.SESSIONS, prices)
        book = self.make_book(root)
        return arc, root, prices, book

    def test_outcome_plant_before_maturity_does_not_change_issuance(self):
        arc, root, _p, book = self._pipeline("c5-plant")
        origin = self.SESSIONS[24]
        _r, _b, issues = run_pipeline(arc, root, self.INST, [origin],
                                      lookback=5, horizons=(1, 5), book=book)
        issue = issues[origin]
        target5 = issue["legs"]["5"]["target_session"]
        self.assertEqual(target5, self.SESSIONS[29])
        # Plant an extraordinary outcome for the 5-session label in the
        # BOOK, and a post-cutoff archive revision of the target close.
        book.ingest_outcome(self.INST, target5, 10_000_000000,
                            cal.session_pm_cutoff_us(target5) - 1000,
                            999, "plant")
        arc.ingest_fact(
            instrument_id=self.INST, field="close", economic_key=target5,
            value_int=10_000_000000, source_seq=999,
            evidence_grade="timestamp_verified",
            release_upper_us=cal.session_pm_cutoff_us(target5) - 1000,
            source_id="SYN", source_revision="planted-target-close")
        # Re-running clock + worker reproduces the issue byte-identically.
        _r2, _b2, issues2 = run_pipeline(arc, root, self.INST, [origin],
                                         lookback=5, horizons=(1, 5))
        self.assertEqual(issues2[origin]["slice_id"], issue["slice_id"])
        self.assertEqual(issues2[origin]["issue_hash"], issue["issue_hash"])
        self.assertEqual(
            json.dumps(issues2[origin], sort_keys=True),
            json.dumps(issue, sort_keys=True))

    def test_matured_label_correction_changes_subsequent_forecast(self):
        arc_a, root_a, _pa, _ba = self._pipeline("c5-dep-a")
        origin = self.SESSIONS[24]
        _r, _b, issues_a = run_pipeline(arc_a, root_a, self.INST, [origin],
                                        lookback=5, horizons=(1, 5))
        # Archive B: identical, plus an eligible correction to a MATURED
        # lookback label (close of session 20, a parent target), eligible
        # at session 21's PM cutoff — strictly after origin 21's own cut
        # is NOT required; it must simply precede origin 24's cutoff.
        arc_b, root_b, prices_b, _bb = self._pipeline("c5-dep-b")
        arc_b.ingest_fact(
            instrument_id=self.INST, field="close",
            economic_key=self.SESSIONS[20],
            value_int=prices_b[self.SESSIONS[20]] * 2, source_seq=900,
            evidence_grade="timestamp_verified",
            release_upper_us=cal.session_pm_cutoff_us(self.SESSIONS[21]),
            source_id="SYN", source_revision="matured-label-correction")
        _r2, _b2, issues_b = run_pipeline(arc_b, root_b, self.INST, [origin],
                                          lookback=5, horizons=(1, 5))
        self.assertNotEqual(issues_b[origin]["issue_hash"],
                            issues_a[origin]["issue_hash"],
                            "forecast is insensitive to a matured label "
                            "in its dependency list — dependency is fake")


# ==========================================================================
# Control 6 — coverage, duplication, restart
# ==========================================================================

class TestControl6CoverageDupRestart(CheckerCase):
    INST = "INST-CHK-006"
    SESSIONS = weekdays(date(2025, 1, 6), 30)

    def _market(self, name, missing_close=None, with_split=False, cls=Archive):
        arc, root = self.make_archive(name, cls)
        prices = {s: price_pattern(i) for i, s in enumerate(self.SESSIONS)}
        if missing_close:
            prices = {s: p for s, p in prices.items() if s != missing_close}
        extra = []
        if with_split:
            extra.append(dict(
                field="action", economic_key=self.SESSIONS[15],
                value_int=2_000000, release_upper_us=EARLY + 1000,
                source_revision="split-2for1"))
        ingest_market(arc, self.INST, self.SESSIONS, prices, extra_facts=extra)
        return arc, root, prices

    def test_missing_close_in_volatile_week_typed_skip_in_denominator(self):
        missing = self.SESSIONS[24]
        arc, root, _p = self._market("c6-gap", missing_close=missing)
        book = self.make_book(root)
        origins = self.SESSIONS[22:27]
        results, by, issues = run_pipeline(arc, root, self.INST, origins,
                                           lookback=5, horizons=(1, 5),
                                           book=book)
        planned = [r for r in results
                   if origins[0] <= r["origin_session"] <= origins[-1]]
        self.assertEqual(len(planned), len(origins))  # denominator intact
        skip = by[missing]
        self.assertEqual(skip["status"], "skip")
        self.assertEqual(skip["skip"]["type"], "no_vintage")
        self.assertNotIn(missing, issues)  # no issue for the skipped origin
        rows = book.db.execute(
            "SELECT COUNT(*) AS n FROM issue WHERE run_id='run-1'"
            " AND origin_session = ?", (missing,)).fetchone()
        self.assertEqual(rows["n"], 0)
        self.assertEqual(len(issues), len(origins) - 1)

    def test_duplicate_ingest_noop_identical_hashes(self):
        arc, _root, _p = self._market("c6-dup")
        count1 = arc._conn.execute(
            "SELECT COUNT(*) AS n FROM fact_version").fetchone()["n"]
        seal1 = arc.seal()["manifest_hash"]
        prices = {s: price_pattern(i) for i, s in enumerate(self.SESSIONS)}
        ingest_market(arc, self.INST, self.SESSIONS, prices)  # exact retry
        count2 = arc._conn.execute(
            "SELECT COUNT(*) AS n FROM fact_version").fetchone()["n"]
        self.assertEqual(count1, count2)
        self.assertEqual(arc.seal()["manifest_hash"], seal1)

    def test_conflicting_duplicate_quarantined(self):
        arc, _root = self.make_archive("c6-conflict")
        arc.ingest_fact(
            instrument_id=self.INST, field="close", economic_key="2025-02-03",
            value_int=100_000000, source_seq=1,
            evidence_grade="timestamp_verified", release_upper_us=EARLY + 10,
            source_id="SYN", source_revision="dup-1")
        arc.ingest_fact(
            instrument_id=self.INST, field="close", economic_key="2025-02-03",
            value_int=200_000000, source_seq=1,
            evidence_grade="timestamp_verified", release_upper_us=EARLY + 10,
            source_id="SYN", source_revision="dup-1")  # same key, new value
        hist = arc.fact_history(self.INST, "close", "2025-02-03")
        self.assertEqual(len([h for h in hist if h["quarantined"]]), 1)
        vis = arc.visible_facts(EARLY + 100, self.INST, "close")
        self.assertEqual([f["value_int"] for f in vis], [100_000000])

    def test_reversed_partition_order_identical_state(self):
        """Design sec.5: reversed partition order — all unaffected
        receipts must match a clean run.  This fixture includes a split
        action visible at the sampled origins."""
        hashes = {}
        for name, order in (("c6-fwd", "fwd"), ("c6-rev", "rev")):
            arc, root = self.make_archive(name)
            prices = {s: price_pattern(i)
                      for i, s in enumerate(self.SESSIONS)}
            facts = []
            seq = 0
            for s in self.SESSIONS:
                seq += 1
                facts.append(dict(field="session", economic_key=s,
                                  value_text="regular", source_seq=seq,
                                  source_revision=f"sess-{s}",
                                  release_upper_us=EARLY))
            for s in self.SESSIONS:
                seq += 1
                facts.append(dict(
                    field="close", economic_key=s, value_int=prices[s],
                    source_seq=seq, source_revision=f"close-{s}-v1",
                    release_upper_us=cal.session_pm_cutoff_us(s)
                    - 3_600_000_000))
            seq += 1
            facts.append(dict(field="action", economic_key=self.SESSIONS[15],
                              value_int=2_000000, source_seq=seq,
                              source_revision="split-2for1",
                              release_upper_us=EARLY + 1000))
            if order == "rev":
                facts = facts[::-1]
            for kw in facts:
                base = dict(instrument_id=self.INST,
                            evidence_grade="timestamp_verified",
                            source_id="SYN")
                base.update(kw)
                if kw["field"] == "session":
                    base["evidence_grade"] = "day_verified"
                arc.ingest_fact(**base)
            book = self.make_book(root)
            origins = self.SESSIONS[22:25]
            _r, _b, issues = run_pipeline(arc, root, self.INST, origins,
                                          lookback=5, horizons=(1, 5),
                                          book=book)
            targets = [leg["target_session"] for iss in issues.values()
                       for leg in iss["legs"].values()
                       if leg["status"] == "issued"]
            resolve_from_archive(book, arc, self.INST, targets)
            hashes[order] = (
                [issues[s]["issue_hash"] for s in origins],
                [issues[s]["slice_id"] for s in origins],
                book.state_hash("run-1"))
        self.assertEqual(hashes["fwd"], hashes["rev"],
                         "receipts depend on partition ingest order")

    def test_restart_after_commit_before_resolution_identical(self):
        origins = self.SESSIONS[22:27]
        # Uninterrupted run.
        arc_a, root_a, _p = self._market("c6-full")
        book_a = self.make_book(root_a)
        _r, _b, issues_a = run_pipeline(arc_a, root_a, self.INST, origins,
                                        lookback=5, horizons=(1, 5),
                                        book=book_a)
        targets = [leg["target_session"] for iss in issues_a.values()
                   for leg in iss["legs"].values()
                   if leg["status"] == "issued"]
        resolve_from_archive(book_a, arc_a, self.INST, targets)
        # Interrupted run: commit first two origins, STOP before any
        # resolution, close, reopen, restart, then continue.
        arc_b, root_b, _p2 = self._market("c6-part")
        book_b = self.make_book(root_b)
        run_pipeline(arc_b, root_b, self.INST, origins[:2],
                     lookback=5, horizons=(1, 5), book=book_b)
        book_b.close()
        self._open.remove(book_b)
        reopened = Book.open(root_b / "book.sqlite")
        self._open.append(reopened)
        self.assertTrue(reopened.restart("run-1"))
        _r2, _b2, issues_b = run_pipeline(arc_b, root_b, self.INST, origins,
                                          lookback=5, horizons=(1, 5),
                                          book=reopened)
        resolve_from_archive(reopened, arc_b, self.INST, targets)
        self.assertEqual([issues_b[s]["issue_hash"] for s in origins],
                         [issues_a[s]["issue_hash"] for s in origins])
        self.assertEqual(reopened.state_hash("run-1"),
                         book_a.state_hash("run-1"))


# ==========================================================================
# Control 7 — independent parity + arithmetic (checker's own fixtures)
# ==========================================================================

def hand_score(spot, close, probs, p_up, band):
    """Independent re-derivation from the design text (no pit imports):
    thresholds cross-multiplied, on-cut -> upper bucket; RPS = mean of
    (cum - 1[i>=bucket])^2 over first four cumulatives; Brier on
    strictly-positive; interval80 = width + 10 x outside distance."""
    from bisect import bisect_right as br
    spot_d, close_d = Decimal(spot), Decimal(close)
    thresholds = [spot_d * c for c in (-6, -2, 2, 6)]
    bucket = br(thresholds, (close_d - spot_d) * 100)
    up = int(close_d > spot_d)
    cum, total = Decimal(0), Decimal(0)
    for i, p in enumerate(probs[:-1]):
        cum += Decimal(str(p))
        total += (cum - int(i >= bucket)) ** 2
    rps = float(total / 4)
    lo, hi = Decimal(band[0]), Decimal(band[1])
    interval = float(hi - lo + 10 * max(lo - close_d, close_d - hi, 0))
    return {"bucket_index": bucket, "up": up,
            "brier": (Decimal(str(p_up)) - up) ** 2, "rps": rps,
            "covered": lo <= close_d <= hi, "interval80": interval}


class TestControl7Parity(CheckerCase):
    INST = "INST-CHK-007"
    SPOT, PROBS, P_UP, BAND = 250, [0.05, 0.25, 0.40, 0.20, 0.10], 0.45, [230, 275]
    # close -> (bucket_index, note)
    CASES = [(255, 3),   # exactly +2% cut -> upper bucket (Bull)
             (250, 2),   # flat return -> Base, up = 0
             (275, 4),   # +10%: Tail-up, exactly on band hi edge -> covered
             (235, 1),   # exactly -6% cut -> upper bucket (Bear)
             (200, 0)]   # tail below band -> interval penalty

    def test_hand_fixtures_vs_pit_and_oracle(self):
        from pit import scoring
        oracle = None
        oracle_path = Path.home() / "workspace" / "stocks-page" / "forecast_book.py"
        if oracle_path.exists():
            spec = importlib.util.spec_from_file_location(
                "forecast_book_checker_oracle", oracle_path)
            oracle = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(oracle)
        for close, want_bucket in self.CASES:
            with self.subTest(close=close):
                want = hand_score(self.SPOT, close, self.PROBS, self.P_UP,
                                  self.BAND)
                self.assertEqual(want["bucket_index"], want_bucket)
                got = scoring.score(self.SPOT, [-6, -2, 2, 6], self.PROBS,
                                    self.P_UP, self.BAND, close)
                self.assertEqual(got["bucket_index"], want["bucket_index"])
                self.assertEqual(got["up"], want["up"])
                self.assertEqual(got["brier"], want["brier"])
                self.assertAlmostEqual(got["rps"], want["rps"], places=12)
                self.assertEqual(got["covered"], want["covered"])
                self.assertAlmostEqual(got["interval80"], want["interval80"],
                                       places=9)
                if oracle is not None:
                    edition = {"spot": self.SPOT}
                    leg = {"cutsPct": [-6, -2, 2, 6],
                           "probabilities": self.PROBS, "pUp": self.P_UP,
                           "band80": self.BAND, "implied": None}
                    ref = oracle.score(edition, leg, close)
                    self.assertEqual(got["bucket"], ref["bucket"])
                    self.assertEqual(got["up"], ref["up"])
                    self.assertAlmostEqual(got["rps"], ref["rps"], places=12)
                    self.assertEqual(got["covered"], ref["covered"])
                    self.assertAlmostEqual(got["interval80"],
                                           ref["interval80"], places=9)

    def _split_pipeline(self, name, ratio_micro, spot, target_close):
        arc, root = self.make_archive(name)
        sessions = weekdays(date(2025, 2, 3), 16)
        prices = {s: 100_000000 for s in sessions}
        origin, target = sessions[12], sessions[13]
        prices[origin] = spot
        prices[target] = target_close
        extra = [dict(field="action", economic_key=target,
                      value_int=ratio_micro, release_upper_us=EARLY + 1000,
                      source_revision=f"split-{ratio_micro}")]
        ingest_market(arc, self.INST, sessions, prices, extra_facts=extra)
        book = self.make_book(root)
        _r, _b, issues = run_pipeline(arc, root, self.INST, [origin],
                                      lookback=3, horizons=(1,), book=book)
        self.assertEqual(issues[origin]["legs"]["1"]["status"], "issued")
        resolve_from_archive(book, arc, self.INST, [target])
        row = book.db.execute(
            "SELECT settled_num, settled_den, score_json FROM score"
            " WHERE run_id='run-1' AND origin_session=? AND horizon=1",
            (origin,)).fetchone()
        self.assertIsNotNone(row)
        return {"settled_num": row["settled_num"],
                "settled_den": row["settled_den"],
                "outcome_close_int":
                    json.loads(row["score_json"])["outcome_close_int"]}

    def test_split_settlement_from_stored_book_rows(self):
        # Design example: $1,200 reference, $121 target across 10:1
        # settles at $1,210 in origin units — read from the book's own
        # stored outcome/score rows, recomputed by hand here.
        row = self._split_pipeline("c7-10for1", 10_000000,
                                   1200_000000, 121_000000)
        self.assertEqual(row["outcome_close_int"], 121_000000)
        settled = Fraction(row["settled_num"], row["settled_den"])
        self.assertEqual(settled, Fraction(121 * 10 * 1_000000))  # by hand
        self.assertEqual(settled, Fraction(1210_000000))
        # One 4:1 crossing, hand arithmetic: $121 x 4 = $484.
        row4 = self._split_pipeline("c7-4for1", 4_000000,
                                    480_000000, 121_000000)
        settled4 = Fraction(row4["settled_num"], row4["settled_den"])
        self.assertEqual(settled4, Fraction(121 * 4 * 1_000000))
        self.assertEqual(settled4, Fraction(484_000000))


if __name__ == "__main__":
    unittest.main()
