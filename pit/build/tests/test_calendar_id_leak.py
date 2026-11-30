"""Regression test for the F3 residual: Calendar.notices fact_id leak.

``pit/calendar.py::_parse_notice`` used to embed the Archive's surrogate
``fact_id`` into every ``Calendar.notices`` entry.  ``fact_id`` is a DB
row ID assigned in ingest order, so identical calendar content ingested
in a different order produced different notice structures -- and any
consumer of ``Calendar.notices`` (not just the slice builder, which
stripped it downstream) received an ingest-order-dependent identifier.

The fix derives a stable content-based ``notice_id`` (SHA-256 of the
canonical JSON of the notice's own visible content) and drops the
surrogate.  This suite builds the SAME synthetic calendar content --
sessions plus a closure notice and an open notice -- in forward and
fully reversed ingest order and requires:

- the two archives really do assign different ``fact_id`` values to the
  notice facts (otherwise the comparison below would be vacuous),
- ``Calendar.notices`` canonical JSON bytes are identical across orders
  at every cutoff,
- no ``fact_id`` key appears anywhere in the notices structure,
- ``sessions_known_at`` results are identical across orders at cutoffs
  before, between, and after the notices.

Stdlib unittest, synthetic fixtures only.  Run:
    python3 -m unittest tests.test_calendar_id_leak -v
"""
import hashlib
import json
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
CLOSURE_AT = datetime(2024, 12, 30, 12, 0, tzinfo=cal.CHICAGO)
OPEN_AT = datetime(2024, 12, 31, 12, 0, tzinfo=cal.CHICAGO)


def canonical_bytes(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("utf-8")


def walk_keys(obj):
    """Every dict key appearing anywhere in a nested structure."""
    keys = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            keys.add(k)
            keys |= walk_keys(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            keys |= walk_keys(v)
    return keys


def fixture_facts():
    """The synthetic calendar content as ingest kwargs, in forward order.

    Each fact's ``source_seq`` / ``source_revision`` travel with the fact,
    so reversing the list changes ONLY the ingest (DB row) order.
    """
    facts = []
    seq = 0
    for s in SESSIONS:
        seq += 1
        facts.append(dict(
            instrument_id=INST, field="session", economic_key=s,
            value_text="early_close" if s == "2024-12-24" else "regular",
            source_seq=seq, evidence_grade="day_verified",
            release_upper_us=cal.us_from_dt(EARLY),
            source_id="CAL-TEST", source_revision=f"sess-{s}"))
    seq += 1
    facts.append(dict(
        instrument_id=INST, field="calendar_notice",
        economic_key="2025-01-09",
        value_text='{"action": "closure", "session": "2025-01-09",'
                   ' "reason": "national day of mourning"}',
        source_seq=seq, evidence_grade="timestamp_verified",
        release_upper_us=cal.us_from_dt(CLOSURE_AT),
        source_id="CAL-TEST", source_revision="notice-2025-01-09"))
    seq += 1
    facts.append(dict(
        instrument_id=INST, field="calendar_notice",
        economic_key="2025-01-11",
        value_text='{"action": "open", "session": "2025-01-11",'
                   ' "reason": "special Saturday session"}',
        source_seq=seq, evidence_grade="timestamp_verified",
        release_upper_us=cal.us_from_dt(OPEN_AT),
        source_id="CAL-TEST", source_revision="notice-2025-01-11"))
    return facts


class CalendarIdLeakTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix=".tmp-calid-", dir=BUILD_ROOT))
        self.archives = {}
        for name, order in (("fwd", False), ("rev", True)):
            arc = Archive.create(self.tmp / f"{name}.sqlite",
                                 self.tmp / f"cas-{name}")
            arc._conn.execute("PRAGMA synchronous = OFF")  # test speed only
            facts = fixture_facts()
            if order:
                facts = facts[::-1]
            for kw in facts:
                arc.ingest_fact(**kw)
            self.archives[name] = arc

    def tearDown(self):
        for arc in self.archives.values():
            arc.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def cutoff(self, y, m, d):
        return cal.us_from_dt(datetime(y, m, d, 22, 0, tzinfo=cal.CHICAGO)) + 1

    # Before both notices / between them / after both.
    CUTOFFS = ("before", "between", "after")

    def cutoff_for(self, label):
        return {"before": self.cutoff(2024, 12, 29),
                "between": self.cutoff(2024, 12, 30),
                "after": self.cutoff(2025, 1, 2)}[label]


class TestNoticeIdLeak(CalendarIdLeakTestCase):
    def test_archives_assign_different_fact_ids(self):
        # Guard against a vacuous test: reversed ingest MUST give the
        # closure notice a different surrogate fact_id in each archive.
        ids = {}
        for name, arc in self.archives.items():
            hist = arc.fact_history(INST, "calendar_notice", "2025-01-09")
            self.assertEqual(len(hist), 1)
            ids[name] = hist[0]["fact_id"]
        self.assertNotEqual(ids["fwd"], ids["rev"])

    def test_notices_byte_identical_and_fact_id_free(self):
        expected_counts = {"before": 0, "between": 1, "after": 2}
        for label in self.CUTOFFS:
            cut = self.cutoff_for(label)
            cals = {name: cal.Calendar.from_archive(arc, cut)
                    for name, arc in self.archives.items()}
            self.assertEqual(len(cals["fwd"].notices),
                             expected_counts[label], label)
            # Byte-identical notices across ingest orders.
            self.assertEqual(canonical_bytes(cals["fwd"].notices),
                             canonical_bytes(cals["rev"].notices), label)
            self.assertEqual(cals["fwd"].sessions, cals["rev"].sessions,
                             label)
            for name, c in cals.items():
                # No surrogate key anywhere in the structure.
                self.assertNotIn("fact_id", walk_keys(c.notices),
                                 f"{name}/{label}")
                for notice in c.notices:
                    self.assertEqual(
                        set(notice),
                        {"kind", "session", "eligible_us", "notice_id",
                         "reason"}, f"{name}/{label}")
                    # Stable ID shape: a SHA-256 hex digest.
                    self.assertEqual(len(notice["notice_id"]), 64)
                    int(notice["notice_id"], 16)
        # The two distinct notices carry distinct stable IDs.
        after = cal.Calendar.from_archive(self.archives["fwd"],
                                          self.cutoff_for("after"))
        self.assertEqual(len({n["notice_id"] for n in after.notices}), 2)
        kinds = {n["session"]: n["kind"] for n in after.notices}
        self.assertEqual(kinds, {"2025-01-09": "closure",
                                 "2025-01-11": "open"})

    def test_notice_id_matches_content_derivation(self):
        # The ID is exactly the documented derivation: SHA-256 of the
        # canonical JSON of the notice's visible content (the
        # visible_facts dicts expose no source_revision_key, so None).
        c = cal.Calendar.from_archive(self.archives["fwd"],
                                      self.cutoff_for("after"))
        closure = next(n for n in c.notices if n["kind"] == "closure")
        payload = {
            "instrument_id": INST,
            "session": "2025-01-09",
            "kind": "closure",
            "eligible_us": cal.us_from_dt(CLOSURE_AT),
            "reason": "national day of mourning",
            "source_revision_key": None,
        }
        self.assertEqual(closure["notice_id"],
                         hashlib.sha256(canonical_bytes(payload)).hexdigest())

    def test_sessions_known_at_identical_across_orders(self):
        expectations = {
            # (jan9 present, jan11 present) per cutoff label.
            "before": (True, False),
            "between": (False, False),
            "after": (False, True),
        }
        for label in self.CUTOFFS:
            cut = self.cutoff_for(label)
            known = {name: cal.Calendar.sessions_known_at(arc, cut)
                     for name, arc in self.archives.items()}
            self.assertEqual(known["fwd"], known["rev"], label)
            jan9, jan11 = expectations[label]
            self.assertEqual("2025-01-09" in known["fwd"], jan9, label)
            self.assertEqual("2025-01-11" in known["fwd"], jan11, label)

    def test_target_amendments_identical_across_orders(self):
        amendments = {}
        for name, arc in self.archives.items():
            before = cal.Calendar.from_archive(arc, self.cutoff_for("before"))
            after = cal.Calendar.from_archive(arc, self.cutoff_for("after"))
            amendments[name] = before.target_amendments(
                after, "2025-01-02", [5])
        self.assertEqual(canonical_bytes(amendments["fwd"]),
                         canonical_bytes(amendments["rev"]))
        self.assertEqual(len(amendments["fwd"]), 1)
        a = amendments["fwd"][0]
        self.assertEqual(a["old_target_session"], "2025-01-09")
        self.assertEqual(a["new_target_session"], "2025-01-10")
        self.assertEqual(a["notice_eligible_us"], cal.us_from_dt(CLOSURE_AT))


if __name__ == "__main__":
    unittest.main()
