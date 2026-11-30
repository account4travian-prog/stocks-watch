"""DELTA CHECKER probes — independent discharge confirmation for F1-F4
plus a hand-verified single-origin receipt.

Written by the delta checker from CHECKER-REPORT.md's findings, not by
copying the fix arms' suites: fixtures use delta-specific instruments,
keys, sequences and prices, and the receipt recomputation is done from
raw stored rows with local arithmetic only (no pit.scoring / pit.worker
helpers).

Stdlib unittest, synthetic fixtures only.  Run:
    python3 -m unittest tests.test_delta_check -v
"""
import json
import shutil
import sqlite3
import sys
import tempfile
import unittest
from bisect import bisect_right
from datetime import date, datetime, timedelta
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pit import calendar as cal  # noqa: E402
from pit import clock, receipt, worker  # noqa: E402
from pit.archive import Archive, ArchiveError  # noqa: E402
from pit.book import Book  # noqa: E402
from pit.paths import BUILD_ROOT  # noqa: E402

CT = ZoneInfo("America/Chicago")
EARLY = 1_540_000_000_000_000
T0 = 1_700_000_000_000_000
BUCKET_NAMES = ("Tail-down", "Bear", "Base", "Bull", "Tail-up")


def weekdays(start, n):
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def delta_price(i):
    return (950 + ((i * 31) % 47) - 23) * 100_000


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True).encode("utf-8")


def walk_keys(obj):
    keys = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            keys.add(k)
            keys |= walk_keys(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            keys |= walk_keys(v)
    return keys


class DeltaCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix=".tmp-delta-", dir=BUILD_ROOT))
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
        arc._conn.execute("PRAGMA synchronous = OFF")
        self._open.append(arc)
        return arc, root

    def make_book(self, root, run_id="run-1"):
        book = Book(root / "book.sqlite")
        self._open.append(book)
        book.create_run(run_id, {"synthetic": True, "delta": True},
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
# F1 — same-sequence conflict
# ---------------------------------------------------------------------------

class TestDeltaF1(DeltaCase):
    INST = "INST-DELTA-001"

    def test_conflict_both_orders(self):
        for name, order in (("f1-ab", ("a", "b")), ("f1-ba", ("b", "a"))):
            arc, _root = self.make_archive(name)
            vals = {"a": 111_000000, "b": 222_000000}
            for tag in order:
                arc.ingest_fact(
                    instrument_id=self.INST, field="close",
                    economic_key="2025-05-12", value_int=vals[tag],
                    source_seq=9, evidence_grade="timestamp_verified",
                    release_upper_us=T0 + 10, source_id="DELTA",
                    source_revision=f"delta-seq9-{tag}")
            vis = arc.visible_facts(T0 + 100, self.INST, "close")
            self.assertEqual(vis, [], f"order {order}: key must be excluded")
            hist = arc.fact_history(self.INST, "close", "2025-05-12")
            self.assertEqual(len(hist), 2)
            for h in hist:
                self.assertTrue(h["quarantined"], h)
                self.assertTrue(
                    h.get("conflict") or h.get("same_sequence_conflict"), h)
            gaps = arc._conn.execute("SELECT * FROM gap").fetchall()
            self.assertTrue(
                any("same-sequence" in g["reason"] for g in gaps),
                [dict(g) for g in gaps])


# ---------------------------------------------------------------------------
# F2 — dangling supersedes_id
# ---------------------------------------------------------------------------

class TestDeltaF2(DeltaCase):
    INST = "INST-DELTA-002"

    def test_dangling_supersedes_typed_gap_no_partial(self):
        arc, _root = self.make_archive("f2")
        caught = None
        try:
            arc.ingest_fact(
                instrument_id=self.INST, field="trade",
                economic_key="T-DELTA-9", value_int=77_000000, source_seq=3,
                evidence_grade="timestamp_verified",
                release_upper_us=T0 + 3000, source_id="DELTA",
                source_revision="delta-orphan-corr", supersedes_id=424242)
        except Exception as exc:  # noqa: BLE001 - type asserted below
            caught = exc
        self.assertIsNotNone(caught, "dangling supersedes_id was accepted")
        self.assertIsInstance(caught, ArchiveError)
        self.assertNotIsInstance(caught, sqlite3.IntegrityError)
        self.assertNotIsInstance(caught, sqlite3.Error)
        gaps = arc._conn.execute("SELECT * FROM gap").fetchall()
        self.assertTrue(
            any("orphaned correction" in g["reason"] for g in gaps),
            [dict(g) for g in gaps])
        n = arc._conn.execute(
            "SELECT COUNT(*) AS n FROM fact_version").fetchone()["n"]
        self.assertEqual(n, 0, "partial fact row left behind")
        self.assertEqual(arc.fact_history(self.INST, "trade", "T-DELTA-9"), [])


# ---------------------------------------------------------------------------
# F3 — ingest-order invariance incl. split + closure notice + seal
# ---------------------------------------------------------------------------

class TestDeltaF3(DeltaCase):
    INST = "INST-DELTA-003"
    SESSIONS = weekdays(date(2025, 1, 6), 30)

    def _build(self, name, order):
        arc, root = self.make_archive(name)
        prices = {s: delta_price(i) for i, s in enumerate(self.SESSIONS)}
        facts = []
        seq = 0
        for s in self.SESSIONS:
            seq += 1
            facts.append(dict(field="session", economic_key=s,
                              value_text="regular", source_seq=seq,
                              source_revision=f"d-sess-{s}",
                              release_upper_us=EARLY,
                              evidence_grade="day_verified"))
        for s in self.SESSIONS:
            seq += 1
            facts.append(dict(
                field="close", economic_key=s, value_int=prices[s],
                source_seq=seq, source_revision=f"d-close-{s}",
                release_upper_us=cal.session_pm_cutoff_us(s) - 3_600_000_000,
                evidence_grade="timestamp_verified"))
        seq += 1
        facts.append(dict(field="action", economic_key=self.SESSIONS[15],
                          value_int=2_000000, source_seq=seq,
                          source_revision="d-split-2for1",
                          release_upper_us=EARLY + 1000,
                          evidence_grade="timestamp_verified"))
        seq += 1
        facts.append(dict(
            field="calendar_notice", economic_key="2025-03-03",
            value_text='{"action": "closure", "session": "2025-03-03",'
                       ' "reason": "delta probe closure"}',
            source_seq=seq, source_revision="d-notice-2025-03-03",
            release_upper_us=EARLY + 2000,
            evidence_grade="timestamp_verified"))
        if order == "rev":
            facts = facts[::-1]
        for kw in facts:
            base = dict(instrument_id=self.INST, source_id="DELTA")
            base.update(kw)
            arc.ingest_fact(**base)
        book = self.make_book(root)
        origins = self.SESSIONS[22:25]
        _by, issues = self.run_pipeline(arc, root, self.INST, origins,
                                        lookback=5, horizons=(1, 5),
                                        book=book)
        for s in origins:
            self.assertIn(s, issues)
        targets = [leg["target_session"] for iss in issues.values()
                   for leg in iss["legs"].values()
                   if leg["status"] == "issued"]
        self.resolve_from_archive(book, arc, self.INST, targets)
        return arc, root, book, issues, origins

    def test_order_invariance_all_hashes_and_notices(self):
        arc_f, _rf, book_f, issues_f, origins = self._build("f3-fwd", "fwd")
        arc_r, _rr, book_r, issues_r, _o = self._build("f3-rev", "rev")
        # Non-vacuous: surrogate fact_ids really were assigned differently.
        id_f = arc_f.fact_history(self.INST, "close", self.SESSIONS[0])[0]["fact_id"]
        id_r = arc_r.fact_history(self.INST, "close", self.SESSIONS[0])[0]["fact_id"]
        self.assertNotEqual(id_f, id_r)
        # Seal.
        self.assertEqual(arc_f.seal()["manifest_hash"],
                         arc_r.seal()["manifest_hash"])
        # Slices + issues + state.
        self.assertEqual([issues_f[s]["slice_id"] for s in origins],
                         [issues_r[s]["slice_id"] for s in origins])
        self.assertEqual([issues_f[s]["issue_hash"] for s in origins],
                         [issues_r[s]["issue_hash"] for s in origins])
        self.assertEqual(book_f.state_hash("run-1"), book_r.state_hash("run-1"))
        # Split action really visible in slices, identified without fact_id.
        raw = (_rf / "slices" / f"{issues_f[origins[0]]['slice_id']}.json").read_bytes()
        doc = json.loads(raw)
        self.assertTrue(doc["actions"])
        self.assertNotIn("fact_id", walk_keys(doc))
        # Calendar notices: canonical bytes equal, no fact_id anywhere.
        cut = cal.session_pm_cutoff_us(origins[-1]) + 1
        cal_f = cal.Calendar.from_archive(arc_f, cut, self.INST)
        cal_r = cal.Calendar.from_archive(arc_r, cut, self.INST)
        self.assertTrue(cal_f.notices, "closure notice must be present")
        self.assertTrue(any(n["session"] == "2025-03-03"
                            and n["kind"] == "closure" for n in cal_f.notices))
        self.assertEqual(canon(cal_f.notices), canon(cal_r.notices))
        self.assertNotIn("fact_id", walk_keys(cal_f.notices))
        self.assertNotIn("fact_id", walk_keys(cal_r.notices))


# ---------------------------------------------------------------------------
# F4 — stray print on a cancelled session
# ---------------------------------------------------------------------------

class TestDeltaF4(DeltaCase):
    INST = "INST-DELTA-004"

    def _fixture(self, name, jan9_close=False):
        arc, root = self.make_archive(name)
        sessions = weekdays(date(2024, 11, 1), 54)
        sessions = [s for s in sessions
                    if s <= "2025-01-13"
                    and s not in ("2024-12-25", "2025-01-01")]
        prices = {s: delta_price(i) for i, s in enumerate(sessions)}
        if not jan9_close:
            del prices["2025-01-09"]
        seq = 0
        for s in sessions:
            seq += 1
            arc.ingest_fact(
                instrument_id=self.INST, field="session", economic_key=s,
                value_text="regular", source_seq=seq,
                evidence_grade="day_verified", release_upper_us=EARLY,
                source_id="DELTA", source_revision=f"d-sess-{s}")
        for s in sessions:
            if s not in prices:
                continue
            seq += 1
            arc.ingest_fact(
                instrument_id=self.INST, field="close", economic_key=s,
                value_int=prices[s], source_seq=seq,
                evidence_grade="timestamp_verified",
                release_upper_us=cal.session_pm_cutoff_us(s) - 3_600_000_000,
                source_id="DELTA", source_revision=f"d-close-{s}")
        seq += 1
        arc.ingest_fact(
            instrument_id=self.INST, field="calendar_notice",
            economic_key="2025-01-09",
            value_text='{"action": "closure", "session": "2025-01-09",'
                       ' "reason": "national day of mourning"}',
            source_seq=seq, evidence_grade="timestamp_verified",
            release_upper_us=cal.us_from_dt(
                datetime(2024, 12, 30, 12, 0, tzinfo=CT)),
            source_id="DELTA", source_revision="d-notice-jan9")
        return arc, root, sessions, prices

    def test_stray_never_scores_amended_target_does(self):
        # A: pre-notice Dec 9 h21 leg committed to Jan 9 (cancelled).
        arc, root, _s, _p = self._fixture("f4-a", jan9_close=True)
        book = self.make_book(root)
        _by, issues = self.run_pipeline(arc, root, self.INST, ["2024-12-09"],
                                        lookback=3, horizons=(1, 5, 21),
                                        book=book)
        self.assertEqual(issues["2024-12-09"]["legs"]["21"]["target_session"],
                         "2025-01-09")
        book.ingest_outcome(self.INST, "2025-01-09", 999_000000,
                            cal.session_pm_cutoff_us("2025-01-09")
                            - 3_600_000_000, 77, "delta-stray")
        book.resolve("run-1", archive=arc)
        n = book.db.execute(
            "SELECT COUNT(*) AS n FROM score WHERE run_id='run-1'"
            " AND origin_session='2024-12-09' AND horizon=21").fetchone()["n"]
        self.assertEqual(n, 0, "stray Jan 9 print scored the cancelled leg")
        strays = book.stray_observations("run-1")
        self.assertTrue(any(st["stamped_session"] == "2025-01-09"
                            and st["status"] == "stray" for st in strays),
                        strays)
        self.assertEqual(book.unresolved_observations("run-1"), strays)

        # B: post-notice Jan 8 h1 leg's amended target is Jan 10.
        arc2, root2, _s2, prices2 = self._fixture("f4-b")
        book2 = self.make_book(root2)
        _by2, issues2 = self.run_pipeline(arc2, root2, self.INST,
                                          ["2025-01-08"], lookback=3,
                                          horizons=(1, 5, 21), book=book2)
        self.assertEqual(issues2["2025-01-08"]["legs"]["1"]["target_session"],
                         "2025-01-10")
        book2.ingest_outcome(self.INST, "2025-01-09", 999_000000,
                             cal.session_pm_cutoff_us("2025-01-09")
                             - 3_600_000_000, 77, "delta-stray")
        book2.resolve("run-1", archive=arc2)
        n2 = book2.db.execute(
            "SELECT COUNT(*) AS n FROM score WHERE run_id='run-1'"
            " AND origin_session='2025-01-08' AND horizon=1").fetchone()["n"]
        self.assertEqual(n2, 0, "stray scored the amended-target leg early")
        book2.ingest_outcome(
            self.INST, "2025-01-10", prices2["2025-01-10"],
            cal.session_pm_cutoff_us("2025-01-10") - 3_600_000_000,
            78, "delta-jan10")
        new = book2.resolve("run-1", archive=arc2)
        h1 = [s for s in new if s["horizon"] == 1]
        self.assertEqual(len(h1), 1)
        self.assertEqual(h1[0]["target_session"], "2025-01-10")
        self.assertEqual(h1[0]["outcome_close_int"], prices2["2025-01-10"])
        strays2 = book2.stray_observations("run-1")
        self.assertTrue(any(st["stamped_session"] == "2025-01-09"
                            and st["status"] == "stray" for st in strays2),
                        strays2)


# ---------------------------------------------------------------------------
# Receipt — hand recomputation from raw stored rows
# ---------------------------------------------------------------------------

def hand_score_from_rows(spot_int, leg, settled_num, settled_den):
    """Delta checker's own arithmetic: no pit imports."""
    spot = Decimal(spot_int)
    settled = Fraction(settled_num, settled_den)
    price = Decimal(settled.numerator) / Decimal(settled.denominator)
    thresholds = [spot * c for c in (-6, -2, 2, 6)]
    bucket = bisect_right(thresholds, (price - spot) * 100)
    up = int(price > spot)
    probs = [Decimal(u) / Decimal(1_000_000) for u in leg["probability_units"]]
    p_up = Decimal(leg["p_up_units"]) / Decimal(1_000_000)
    cum, total = Decimal(0), Decimal(0)
    for i, p in enumerate(probs[:-1]):
        cum += p
        total += (cum - int(i >= bucket)) ** 2
    rps = float(total / 4)
    brier = (p_up - up) ** 2
    lo = Decimal(Fraction(leg["band"]["lo_num"], leg["band"]["lo_den"]).numerator) / \
        Decimal(Fraction(leg["band"]["lo_num"], leg["band"]["lo_den"]).denominator)
    hi = Decimal(Fraction(leg["band"]["hi_num"], leg["band"]["hi_den"]).numerator) / \
        Decimal(Fraction(leg["band"]["hi_num"], leg["band"]["hi_den"]).denominator)
    interval = float(hi - lo + 10 * max(lo - price, price - hi, 0))
    return {"bucket_index": bucket, "bucket": BUCKET_NAMES[bucket],
            "up": up, "rps": rps, "brier": brier,
            "interval80": interval, "covered": lo <= price <= hi,
            "settled": settled}


class TestDeltaReceipt(DeltaCase):
    INST = "INST-DELTA-RCP"
    SESSIONS = weekdays(date(2025, 1, 6), 30)

    def test_single_origin_receipt_hand_verified(self):
        arc, root = self.make_archive("rcp")
        prices = {s: delta_price(i) for i, s in enumerate(self.SESSIONS)}
        seq = 0
        for s in self.SESSIONS:
            seq += 1
            arc.ingest_fact(
                instrument_id=self.INST, field="session", economic_key=s,
                value_text="regular", source_seq=seq,
                evidence_grade="day_verified", release_upper_us=EARLY,
                source_id="DELTA", source_revision=f"r-sess-{s}")
        for s in self.SESSIONS:
            seq += 1
            arc.ingest_fact(
                instrument_id=self.INST, field="close", economic_key=s,
                value_int=prices[s], source_seq=seq,
                evidence_grade="timestamp_verified",
                release_upper_us=cal.session_pm_cutoff_us(s) - 3_600_000_000,
                source_id="DELTA", source_revision=f"r-close-{s}")
        book = self.make_book(root)
        origins = self.SESSIONS[22:25]
        _by, issues = self.run_pipeline(arc, root, self.INST, origins,
                                        lookback=5, horizons=(1, 5),
                                        book=book)
        targets = [leg["target_session"] for iss in issues.values()
                   for leg in iss["legs"].values()
                   if leg["status"] == "issued"]
        self.resolve_from_archive(book, arc, self.INST, targets)

        origin, horizon = origins[0], 1
        # Receipt locates slices under build/data/slices by slice_id.
        slice_id = issues[origin]["slice_id"]
        dest = BUILD_ROOT / "data" / "slices" / f"{slice_id}.json"
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(root / "slices" / f"{slice_id}.json", dest)
        text = receipt.explain(root / "book.sqlite", "run-1", origin, horizon)
        self.assertIn("Slice hash verified: True", text)

        # Independent recomputation from the raw stored rows.
        db = sqlite3.connect(str(root / "book.sqlite"))
        db.row_factory = sqlite3.Row
        issue = json.loads(db.execute(
            "SELECT issue_json FROM issue WHERE run_id='run-1'"
            " AND origin_session=?", (origin,)).fetchone()["issue_json"])
        leg = json.loads(db.execute(
            "SELECT leg_json FROM leg WHERE run_id='run-1'"
            " AND origin_session=? AND horizon=?",
            (origin, horizon)).fetchone()["leg_json"])
        srow = db.execute(
            "SELECT * FROM score WHERE run_id='run-1' AND origin_session=?"
            " AND horizon=? AND version=1", (origin, horizon)).fetchone()
        db.close()
        self.assertIsNotNone(srow)
        stored = json.loads(srow["score_json"])
        hand = hand_score_from_rows(issue["spot_int"], leg,
                                    srow["settled_num"], srow["settled_den"])
        # Hand vs stored score row: exact.
        self.assertEqual(hand["bucket_index"], stored["bucket_index"])
        self.assertEqual(hand["bucket"], stored["bucket"])
        self.assertEqual(hand["up"], stored["up"])
        self.assertEqual(hand["rps"], stored["rps"])
        self.assertEqual(str(hand["brier"]), stored["brier"])
        self.assertEqual(hand["interval80"], stored["interval80"])
        self.assertEqual(hand["covered"], stored["covered"])
        # Hand vs receipt text: the receipt prints RPS %.6f, Brier as the
        # Decimal string, interval80 %.4f, and the bucket name.
        self.assertIn(f"realized bucket {hand['bucket']}", text)
        self.assertIn(f"RPS={hand['rps']:.6f}", text)
        self.assertIn(f"Brier={hand['brier']}", text)
        self.assertIn(f"interval80={hand['interval80']:.4f}", text)
        self.assertIn(f"covered={hand['covered']}", text)
        # Capture for DELTA-CHECK.md.
        capture = {
            "origin": origin, "horizon": horizon,
            "target_session": leg["target_session"],
            "spot_int": issue["spot_int"],
            "settled_num": srow["settled_num"],
            "settled_den": srow["settled_den"],
            "hand": {"bucket_index": hand["bucket_index"],
                     "bucket": hand["bucket"], "up": hand["up"],
                     "rps": hand["rps"], "brier": str(hand["brier"]),
                     "interval80": hand["interval80"],
                     "covered": hand["covered"]},
            "stored": {k: stored[k] for k in
                       ("bucket_index", "bucket", "up", "rps", "brier",
                        "interval80", "covered")},
            "receipt_text": text,
        }
        (BUILD_ROOT / "delta_receipt_capture.json").write_text(
            json.dumps(capture, indent=2, sort_keys=True), encoding="utf-8")


if __name__ == "__main__":
    unittest.main()
