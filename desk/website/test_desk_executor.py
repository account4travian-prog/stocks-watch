#!/usr/bin/env python3
"""Offline tests for desk_executor v1 (stdlib unittest, temp dirs only).

Covers the 1B pass-gate incidents: PM-002 row pairing, crossed quotes,
partial-failure restart, reproducibility, slot coverage under
CLEAR/MODERATE/SEVERE overlays, and T-015 staging.
"""
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import desk_executor as dx  # noqa: E402

LEDGER = HERE.parents[1] / "docs" / "paper-trade-ledger.md"
FORECAST_LEDGER = HERE.parents[1] / "docs" / "forecast-ledger.md"
CALENDAR = HERE.parent / "research" / "us-equity-sessions.json"


def leg(strike, typ, bid, ask):
    return {"strike": strike, "type": typ, "bid": bid, "ask": ask}


def nvda_chain(crossed_hedge=False):
    puts = [leg(s, "put", round(max(0.05, (160 - s) * 0.09 - 0.03), 2),
                round(max(0.08, (160 - s) * 0.09 + 0.03), 2))
            for s in (120, 130, 135, 140, 145, 150, 155)]
    calls = [leg(s, "call", round(max(0.05, (s - 140) * 0.09 - 0.03), 2),
                 round(max(0.08, (s - 140) * 0.09 + 0.03), 2))
             for s in (145, 150, 155, 160, 165, 170, 180)]
    if crossed_hedge:  # Nov 27 record: 140P quoted bid 1.79 / ask 1.78
        puts = [leg(140, "put", 1.79, 1.78) if p["strike"] == 140 else p for p in puts]
    return {"NVDA": {"expiries": {"2026-11-30": puts + calls,
                                  "2026-12-04": puts + calls}}}


def edition(overlay="SEVERE", ev1d=0.004, ev1w=-0.01, band1w=(124, 173),
            implied=13.2):
    return {"id": "NVDA-2026-11-27-PM-001", "spot": 150.49,
            "spotAt": "2026-11-27T13:00:00-05:00",
            "issuedAt": "2026-11-27T22:00:00-06:00",
            "source": "test fixture", "trial": "T-000", "selfCheck": "PASS",
            "desk": {"overlay": overlay, "ev": {"1d": ev1d, "1w": ev1w},
                     "impliedMovePct1w": implied},
            "horizons": {
                "1d": {"pUp": 0.52, "band80": [138, 165], "cutsPct": [-8, -2, 2, 7],
                       "probabilities": [0.06, 0.26, 0.30, 0.27, 0.11],
                       "targetClose": "2026-11-30T16:00:00-05:00"},
                "1w": {"pUp": 0.48, "band80": list(band1w), "cutsPct": [-18, -5, 5, 15],
                       "probabilities": [0.10, 0.26, 0.32, 0.23, 0.09],
                       "targetClose": "2026-12-04T16:00:00-05:00"}}}


def packet(session="2026-11-28", overlay="SEVERE", crossed=False, **kw):
    return {"session": session, "edition": edition(overlay=overlay, **kw),
            "spot": 150.49, "close": 150.49,
            "chain": nvda_chain(crossed_hedge=crossed),
            "openPositions": [],
            "accounts": {"main": {"equity": 96417.45},
                         "B": {"equity": 120.37, "cash": 79.35,
                               "benchHeld": True, "formOpen": True}},
            "calendar": str(CALENDAR)}


def by_slot(ops, slot, account=None):
    return [o for o in ops if o["slot"] == slot and (account is None or o["account"] == account)]


class TestPM002RowPairing(unittest.TestCase):
    """PM-002 replay: values read from hidden_files/forecast-ledger.md,
    entry NVDA-2026-11-24-PM-002 (issued 2026-11-24 22:00 CST, spot 155.38):
      1-day: P(up) 44% | 80% band $143-$168 | EV -0.7%
      1-week: P(up) 43% | 80% band $126-$178 | EV -0.9%
    The incident: the published summary paired the 1-day probability with
    the 1-week band. The projection builder must emit each horizon's own
    probability WITH its own band.

    Failure verification: during development the expected band for the 1d
    row was locally mutated to the 1w band [126, 178] and this test failed
    (AssertionError: [143, 168] != [126, 178]); the mutation was reverted.
    Swapping pUp values between rows likewise fails both assertions.
    """

    def test_pm002_rows_correctly_paired(self):
        text = FORECAST_LEDGER.read_text()
        block = text.split("NVDA-2026-11-24-PM-002")[1].split("## ")[0]
        # Parse the true values out of the ledger record itself.
        d1 = re.search(r"1-day: P\(up\) (\d+)% \| 80% band \$(\d+)[–-]\$(\d+)", block)
        d7 = re.search(r"1-week: P\(up\) (\d+)% \| P\(>\+2%\) \d+% \| 80% band \$(\d+)[–-]\$(\d+)", block)
        self.assertIsNotNone(d1, "PM-002 1-day line not found in forecast ledger")
        self.assertIsNotNone(d7, "PM-002 1-week line not found in forecast ledger")
        exp_1d = (int(d1.group(1)) / 100, [int(d1.group(2)), int(d1.group(3))])
        exp_1w = (int(d7.group(1)) / 100, [int(d7.group(2)), int(d7.group(3))])
        # Ground truth as read: 1d 44% / $143-$168; 1w 43% / $126-$178.
        self.assertEqual(exp_1d, (0.44, [143, 168]))
        self.assertEqual(exp_1w, (0.43, [126, 178]))
        record = {"id": "NVDA-2026-11-24-PM-002", "horizons": {
            "1d": {"pUp": exp_1d[0], "band80": exp_1d[1], "probabilities": None},
            "1w": {"pUp": exp_1w[0], "band80": exp_1w[1], "probabilities": None}}}
        rows = dx.build_forecast_rows(record)
        self.assertEqual(len(rows), 2)
        r1d = next(r for r in rows if r["horizon"] == "1d")
        r1w = next(r for r in rows if r["horizon"] == "1w")
        self.assertEqual((r1d["pUp"], r1d["band80"]), exp_1d)
        self.assertEqual((r1w["pUp"], r1w["band80"]), exp_1w)
        self.assertTrue(dx.validate_rows(rows))


class TestCrossedQuoteReplay(unittest.TestCase):
    def test_crossed_140p_prices_hedge_at_mid_flagged(self):
        # UPDATED under D-2 (contract section 7, amending Q7): a crossed
        # leg is priceable at mid with a $0.00 half-spread, flagged on the
        # record. The old version of this test asserted the Q7 reading
        # (crossed = unpriceable no-trade); D-2 reverses that disposition
        # on the practiced record (Nov 27 D1 150C priced at mid 3.40).
        # Spot 150.49 -> Q5 hedge target 0.93*spot = 139.96 -> 140P, crossed
        # 1.79/1.78 -> mid 1.785.
        ops = dx.plan_operations(packet(crossed=True))
        hedge = by_slot(ops, "HEDGE")
        self.assertEqual(len(hedge), 1)
        self.assertEqual(hedge[0]["action"], "entry")
        self.assertAlmostEqual(hedge[0]["debit"], 1.785, places=9)
        self.assertTrue(hedge[0]["crossed"])
        self.assertEqual(hedge[0]["crossedLegs"][0]["strike"], "140")
        # Half-spread floored at $0.00: entry cost is the $0.65 fee only.
        self.assertAlmostEqual(hedge[0]["entryCost"], 0.65, places=9)

    def test_leg_defect_detects_dashes_not_crossed(self):
        # UPDATED under D-2: crossed is no longer a defect; '--'/missing
        # quotes still are.
        self.assertIsNone(dx.leg_defect(leg(140, "put", 1.79, 1.78)))
        self.assertIsNotNone(dx.leg_defect(leg(140, "put", "--", "--")))
        self.assertIsNotNone(dx.leg_defect(leg(140, "put", None, 1.80)))
        self.assertIsNone(dx.leg_defect(leg(140, "put", 1.70, 1.80)))
        self.assertTrue(dx.is_crossed(leg(140, "put", 1.79, 1.78)))
        self.assertFalse(dx.is_crossed(leg(140, "put", 1.70, 1.80)))


class TestPartialFailureRestart(unittest.TestCase):
    def test_crash_between_journal_and_ledger_recovers_exactly_once(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            ledger, journal, outbox = td / "ledger.md", td / "journal.jsonl", td / "outbox.jsonl"
            ledger.write_text("# fixture ledger\n")
            ex = dx.DeskExecutor(ledger_path=ledger, journal_path=journal, outbox_path=outbox)
            ops = ex.plan(packet())
            victim = ops[0]["opId"]
            ex._crash_after_journal_for = victim
            with self.assertRaises(RuntimeError):
                ex.apply(ops)
            ex._crash_after_journal_for = None
            result = ex.apply(ops)  # restart + replay
            text = ledger.read_text()
            for op in ops:
                self.assertEqual(text.count(op["opId"]), 1,
                                 f"{op['opId']} must appear exactly once in ledger")
            journal_events = [json.loads(l) for l in journal.read_text().splitlines()]
            self.assertTrue(any(r.get("event") == "recovered" and r["opId"] == victim
                                for r in journal_events))
            out = [json.loads(l) for l in outbox.read_text().splitlines()]
            pubs = [r for r in out if r.get("status") == "pending"]
            self.assertEqual(len(pubs), 1, "exactly one outbox entry per publication")
            again = ex.apply(ops)  # full re-apply is a no-op
            self.assertEqual(again["applied"], [])
            self.assertEqual(ledger.read_text(), text)


class TestReproducibility(unittest.TestCase):
    def test_same_packet_byte_identical_ops(self):
        p = packet()
        a = json.dumps(dx.plan_operations(p), sort_keys=True)
        b = json.dumps(dx.plan_operations(json.loads(json.dumps(p))), sort_keys=True)
        self.assertEqual(a, b)


class TestSlotCoverage(unittest.TestCase):
    def test_all_slots_on_normal_day(self):
        ops = dx.plan_operations(packet(overlay="CLEAR"))
        for slot in ("BH", "DIR", "TWIN", "VOL", "HEDGE", "D1", "INC"):
            self.assertTrue(by_slot(ops, slot, "main"), f"missing op for {slot}")
        self.assertTrue(by_slot(ops, "BENCH", "B"))
        self.assertTrue(by_slot(ops, "FORM", "B"))
        inc = by_slot(ops, "INC")[0]
        self.assertEqual(inc["action"], "entry", "INC must trade when overlay is CLEAR")

    def test_severe_overlay_inc_no_trade_hedge_active(self):
        ops = dx.plan_operations(packet(overlay="SEVERE"))
        self.assertEqual(by_slot(ops, "INC")[0]["action"], "no-trade")
        hedge = by_slot(ops, "HEDGE")[0]
        self.assertEqual(hedge["action"], "entry")
        # Q5: strike nearest 0.93 * 150.49 = 139.96 -> 140
        self.assertEqual(hedge["structure"], [["put", "140", 1]])

    def test_moderate_overlay_inc_blocked_per_q1(self):
        ops = dx.plan_operations(packet(overlay="MODERATE"))
        inc = by_slot(ops, "INC")[0]
        self.assertEqual(inc["action"], "no-trade")
        self.assertIn("MODERATE", inc["reason"])
        self.assertEqual(by_slot(ops, "HEDGE")[0]["action"], "entry")

    def test_shadow_writes_nothing(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            ex = dx.DeskExecutor(ledger_path=td / "l.md", journal_path=td / "j.jsonl",
                                 outbox_path=td / "o.jsonl", shadow=True)
            ex.apply(ex.plan(packet()))
            self.assertEqual(list(td.iterdir()), [])


class TestT015(unittest.TestCase):
    def mdb_packet(self, session):
        p = packet(session=session)
        strikes_p = [leg(s, "put", round(max(0.1, (s - 180) * 0.05), 2),
                         round(max(0.2, (s - 180) * 0.05 + 0.1), 2))
                     for s in (200, 220, 240, 245, 250, 260, 280, 300)]
        strikes_c = [leg(s, "call", round(max(0.1, (400 - s) * 0.05), 2),
                         round(max(0.2, (400 - s) * 0.05 + 0.1), 2))
                     for s in (300, 320, 340, 350, 355, 360, 380, 400)]
        p["t015Chains"] = {"MDB": {"spot": 300.0, "impliedMovePct": 17.2,
                                   "expiries": {"2026-12-04": strikes_p + strikes_c}}}
        return p

    def test_dec1_stages_both_families_within_caps(self):
        ops = dx.plan_operations(self.mdb_packet("2026-12-01"))
        longs = [o for o in ops if o["slot"] == "H2H-L" and o["action"] == "entry"]
        shorts = [o for o in ops if o["slot"] == "H2H-S" and o["action"] == "entry"]
        self.assertEqual(len(longs), 1)
        self.assertEqual(len(shorts), 1)
        self.assertLessEqual(longs[0]["maxRisk"], 750)
        self.assertLessEqual(shorts[0]["maxRisk"], 750)

    def test_non_slate_date_stages_none(self):
        ops = dx.plan_operations(self.mdb_packet("2026-11-28"))
        self.assertFalse([o for o in ops if o["slot"].startswith("H2H")])


def _pos(pid, slot, kind, expiry, contracts, debit, legs, **kw):
    d = {"id": pid, "account": kw.pop("account", "main"), "slot": slot,
         "kind": kind, "expiry": expiry, "contracts": contracts,
         "debit": debit, "legs": legs}
    d.update(kw)
    return d


def _lg(expiry, typ, strike, sign):
    return {"expiry": expiry, "type": typ, "strike": strike, "sign": sign}


def _h2h_pos(pid, slot, expiry, debit, legs, **kw):
    d = {"id": pid, "account": "main", "slot": slot, "kind": "option",
         "expiry": expiry, "contracts": 1, "debit": debit, "legs": legs}
    d.update(kw)
    return d


MDB_L = _h2h_pos("H2H-2026-12-01-MDB-L", "H2H-L", "2026-12-04", 560.0,
                 [_lg("2026-12-04", "put", 245, 1),
                  _lg("2026-12-04", "call", 355, 1)],
                 entryCost=13.0, priorUnrealizedNet=-13.0,
                 entrySpot=300.0, impliedMovePct=17.2, maxRisk=560.0)


class TestT015CloseC3(unittest.TestCase):
    """C-3 (audit 2026-11-29): H2H positions close per the frozen
    protocol — first desk run after the print, at the name's OWN chain
    mid minus exit costs — never via the NVDA-only generic loop."""

    def dec2_packet(self, with_mdb_chain=True):
        p = packet(session="2026-12-02")
        nvda_pos = _pos("PT-2026-11-30-02", "DIR", "option", "2026-12-04",
                        1, 200.0, [_lg("2026-12-04", "put", 150, 1)],
                        entryCost=10.0, priorUnrealizedNet=-10.0)
        p["openPositions"] = [dict(MDB_L), nvda_pos]
        if with_mdb_chain:
            p["t015Chains"] = {"MDB": {
                "spot": 330.0, "impliedMovePct": 17.2,
                "expiries": {"2026-12-04": [leg(245, "put", 0.10, 0.30),
                                            leg(355, "call", 1.90, 2.10)]}}}
        return p

    def test_mdb_pair_closes_dec2_at_own_chain_mid_minus_costs(self):
        ops = dx.plan_operations(self.dec2_packet())
        closes = [o for o in ops if o.get("kind") == "exit"
                  and o.get("positionId") == "H2H-2026-12-01-MDB-L"]
        self.assertEqual(len(closes), 1)
        op = closes[0]
        # Own chain: put245 mid 0.20 + call355 mid 2.00 -> mark $220;
        # gross 220 - 560 = -340; exit costs 2 x (0.10 half-spread x100
        # + $0.65) = $21.30; entry costs $13.00.
        self.assertAlmostEqual(op["mark"], 220.0, places=9)
        self.assertAlmostEqual(op["grossPnl"], -340.0, places=9)
        self.assertAlmostEqual(op["exitCost"], 21.30, places=9)
        self.assertAlmostEqual(op["netPnl"], -374.30, places=9)
        self.assertAlmostEqual(op["netPnl1x"], -374.30, places=9)
        self.assertAlmostEqual(op["netPnl2x"], -408.60, places=9)
        self.assertAlmostEqual(op["netPnl3x"], -442.90, places=9)
        self.assertAlmostEqual(op["realizedMovePct"], 10.0, places=9)
        self.assertAlmostEqual(op["impliedMovePct"], 17.2, places=9)
        # No blocked exception, no NVDA-priced mark for this position.
        self.assertFalse([o for o in ops if o.get("kind") == "exception"
                          and o.get("positionId") == "H2H-2026-12-01-MDB-L"])
        # The NVDA position in the same packet is marked from the NVDA
        # chain exactly as before (150P mid 0.90 -> mark $90).
        marks = [o for o in ops if o.get("kind") == "mark"
                 and o.get("positionId") == "PT-2026-11-30-02"]
        self.assertEqual(len(marks), 1)
        self.assertAlmostEqual(marks[0]["mark"], 90.0, places=9)

    def test_mdb_close_blocked_loudly_without_own_chain(self):
        ops = dx.plan_operations(self.dec2_packet(with_mdb_chain=False))
        mine = [o for o in ops
                if o.get("positionId") == "H2H-2026-12-01-MDB-L"]
        self.assertEqual(len(mine), 1)
        self.assertEqual(mine[0]["kind"], "exception")
        self.assertEqual(mine[0]["action"], "close-blocked")
        self.assertIn("never priced from the NVDA chain", mine[0]["reason"])

    def test_crm_and_ry_close_dec3(self):
        p = packet(session="2026-12-03")
        crm = _h2h_pos("H2H-2026-12-02-CRM-L", "H2H-L", "2026-12-04", 300.0,
                       [_lg("2026-12-04", "put", 90, 1),
                        _lg("2026-12-04", "call", 110, 1)],
                       entryCost=10.0, priorUnrealizedNet=-10.0,
                       entrySpot=100.0, impliedMovePct=11.6, maxRisk=300.0)
        ry = _h2h_pos("H2H-2026-12-02-RY-S", "H2H-S", "2026-12-18", -120.0,
                      [_lg("2026-12-18", "put", 95, -1),
                       _lg("2026-12-18", "call", 105, -1),
                       _lg("2026-12-18", "put", 90, 1),
                       _lg("2026-12-18", "call", 110, 1)],
                      entryCost=22.60, priorUnrealizedNet=-22.60,
                      entrySpot=100.0, impliedMovePct=5.3, maxRisk=380.0,
                      shortPremium=True)
        p["openPositions"] = [crm, ry]
        p["t015Chains"] = {
            "CRM": {"spot": 108.0, "expiries": {"2026-12-04": [
                leg(90, "put", 0.05, 0.15), leg(110, "call", 0.65, 0.85)]}},
            "RY": {"spot": 102.0, "expiries": {"2026-12-18": [
                leg(95, "put", 0.25, 0.35), leg(105, "call", 0.75, 0.85),
                leg(90, "put", 0.05, 0.15), leg(110, "call", 0.15, 0.25)]}}}
        ops = dx.plan_operations(p)
        by_id = {o.get("positionId"): o for o in ops if o.get("kind") == "exit"}
        self.assertAlmostEqual(by_id["H2H-2026-12-02-CRM-L"]["netPnl"],
                               -241.30, places=9)
        self.assertAlmostEqual(by_id["H2H-2026-12-02-CRM-L"]["realizedMovePct"],
                               8.0, places=9)
        # RY condor closes Dec 3 at its own chain — it is NOT settled
        # (expiry Dec 18) and NOT marked against NVDA.
        ry_op = by_id["H2H-2026-12-02-RY-S"]
        self.assertAlmostEqual(ry_op["mark"], -80.0, places=9)
        self.assertAlmostEqual(ry_op["netPnl"], -5.20, places=9)
        self.assertFalse([o for o in ops if o.get("kind") == "settlement"
                          and o.get("positionId") == "H2H-2026-12-02-RY-S"])

    def test_hypotheticals_recorded_without_altering_closes(self):
        close_ops = dx.plan_operations(self.dec2_packet())
        close_op = [o for o in close_ops if o.get("kind") == "exit"
                    and o.get("positionId") == "H2H-2026-12-01-MDB-L"][0]
        entry_op = {"session": "2026-12-01", "kind": "entry", "slot": "H2H-L",
                    "structureKey": "H2H-2026-12-01-MDB-L", "account": "main",
                    "contracts": 1, "debit": 5.60, "expiry": "2026-12-04",
                    "structure": [["put", "245", 1], ["call", "355", 1]],
                    "entryCost": 13.0, "maxRisk": 560.0}
        state = dx._state_apply_ops(dx._empty_desk_state(),
                                    [entry_op, close_op])
        self.assertEqual(len(state["closed"]), 1)
        self.assertAlmostEqual(state["closed"][0]["pnl"], -374.30, places=9)

        p = packet(session="2026-12-04")
        p["t015ClosedPositions"] = [dict(MDB_L)]
        p["t015Chains"] = {"MDB": {
            "spot": 340.0, "expiries": {"2026-12-04": [
                leg(245, "put", 0.01, 0.03), leg(355, "call", 0.02, 0.04)]}}}
        ops = dx.plan_operations(p)
        hypo = [o for o in ops if o.get("kind") == "hypothetical"]
        self.assertEqual(len(hypo), 1)
        self.assertEqual(hypo[0]["positionId"], "H2H-2026-12-01-MDB-L")
        self.assertAlmostEqual(hypo[0]["hypotheticalValue"], 0.0, places=9)
        self.assertAlmostEqual(hypo[0]["hypotheticalNetPnl1x"], -576.30,
                               places=9)
        state2 = dx._state_apply_ops(state, hypo)
        self.assertEqual(len(state2["closed"]), 1)
        self.assertAlmostEqual(state2["closed"][0]["pnl"], -374.30, places=9)
        self.assertEqual(state2["positions"], {})

    def test_g3_cap_excludes_excess_family_never_restruck(self):
        p = packet(session="2026-12-02")
        p["openPositions"] = [
            _h2h_pos("H2H-2026-12-01-MDB-L", "H2H-L", "2026-12-04", 560.0,
                     [], entryCost=13.0, maxRisk=1950.0),
            _h2h_pos("H2H-2026-12-01-MDB-S", "H2H-S", "2026-12-04", -450.0,
                     [], entryCost=20.0, maxRisk=1950.0)]
        strikes_p = [leg(s, "put", round(max(0.1, (s - 180) * 0.05), 2),
                         round(max(0.2, (s - 180) * 0.05 + 0.1), 2))
                     for s in (200, 220, 240, 245, 250, 260, 280, 300)]
        strikes_c = [leg(s, "call", round(max(0.1, (400 - s) * 0.05), 2),
                         round(max(0.2, (400 - s) * 0.05 + 0.1), 2))
                     for s in (300, 320, 340, 350, 355, 360, 380, 400)]
        p["t015Chains"] = {"CRM": {"spot": 300.0, "impliedMovePct": 17.2,
                                   "expiries": {"2026-12-04":
                                                strikes_p + strikes_c}}}
        ops = dx.plan_operations(p)
        # Open sum $3,900 + CRM-LONG risk $560 = $4,460 <= $4,500: staged.
        longs = [o for o in ops if o["slot"] == "H2H-L"
                 and o["action"] == "entry"
                 and o["structureKey"] == "H2H-2026-12-02-CRM-L"]
        self.assertEqual(len(longs), 1)
        self.assertAlmostEqual(longs[0]["capSumAfter"], 4460.0, places=9)
        # + CRM-SHORT risk $450 = $4,910 > $4,500: excluded-for-cap.
        shorts = [o for o in ops if o["structureKey"] == "H2H-2026-12-02-CRM-S"]
        self.assertEqual(len(shorts), 1)
        self.assertEqual(shorts[0]["action"], "no-trade")
        self.assertTrue(shorts[0]["excludedForCap"])
        self.assertIn("excluded-for-cap", shorts[0]["reason"])


CHAIN_NOV27 = {"NVDA": {"expiries": {
    "2026-11-27": [leg(149, "call", 1.31, 1.38)],
    "2026-11-30": [leg(135, "put", 0.19, 0.19), leg(140, "put", 0.46, 0.46),
                   leg(145, "put", 1.20, 1.25), leg(150, "put", 2.92, 3.05),
                   leg(155, "put", 5.90, 6.00), leg(165, "call", 0.24, 0.26),
                   leg(150, "call", 3.45, 3.35)]}}}  # 150C crossed, as recorded


class TestD1SettlementNets(unittest.TestCase):
    """D-1: settlement nets reproduce the ledger's recorded closes from
    their recorded legs (entryCost carried on the position; exit costs
    computed by leg_cost() from the final quote in the frozen chain)."""

    def _settle_op(self, pkt, pid):
        ops = dx.plan_operations(pkt)
        found = [o for o in ops if o.get("kind") == "settlement"
                 and o.get("positionId") == pid]
        self.assertEqual(len(found), 1)
        return found[0]

    def test_nov25_d1_close_net_minus_314_45(self):
        # PT-2026-11-24-06: BUY 3x Nov 25 150P, debit $152/contract,
        # entry costs $50.00 recorded; final quote bid 0.71 / ask 0.82;
        # close $149.30 -> settlement $210, gross -$246.00, exit $18.45.
        p = {"session": "2026-11-25", "edition": edition(),
             "spot": 149.30, "close": 149.30,
             "chain": {"NVDA": {"expiries": {
                 "2026-11-25": [leg(150, "put", 0.71, 0.82)]}}},
             "openPositions": [_pos(
                 "PT-2026-11-24-06", "D1", "option", "2026-11-25", 3, 152.0,
                 [_lg("2026-11-25", "put", 150, 1)], entryCost=50.0)],
             "accounts": {"main": {"equity": 100000.0, "bhHeld": True},
                          "B": {"equity": 98.35, "cash": 4.35,
                                "benchHeld": True, "formOpen": True}}}
        op = self._settle_op(p, "PT-2026-11-24-06")
        self.assertAlmostEqual(op["settlement"], 210.00, places=9)
        self.assertAlmostEqual(op["grossPnl"], -246.00, places=9)
        self.assertAlmostEqual(op["entryCost"], 50.00, places=9)
        self.assertAlmostEqual(op["exitCost"], 18.45, places=9)
        self.assertAlmostEqual(op["netPnl"], -314.45, places=9)

    def test_nov27_d1_close_net_minus_205_80(self):
        # PT-2026-11-25-05: BUY 1x Nov 27 149C, debit $340, entry costs
        # $10.65 recorded; final quote bid 1.31 / ask 1.38; close $150.49
        # -> settlement $149, gross -$191.00, exit $4.15.
        p = {"session": "2026-11-27", "edition": edition(),
             "spot": 150.49, "close": 150.49, "chain": CHAIN_NOV27,
             "openPositions": [_pos(
                 "PT-2026-11-25-05", "D1", "option", "2026-11-27", 1, 340.0,
                 [_lg("2026-11-27", "call", 149, 1)], entryCost=10.65)],
             "accounts": {"main": {"equity": 99713.25, "bhHeld": True},
                          "B": {"equity": 120.37, "cash": 4.35,
                                "benchHeld": True, "formOpen": True}}}
        op = self._settle_op(p, "PT-2026-11-25-05")
        self.assertAlmostEqual(op["settlement"], 149.00, places=9)
        self.assertAlmostEqual(op["grossPnl"], -191.00, places=9)
        self.assertAlmostEqual(op["exitCost"], 4.15, places=9)
        self.assertAlmostEqual(op["netPnl"], -205.80, places=9)


def nov27_packet():
    """Full Nov 27 replay: ledger slates Nov 24-26 as open positions
    (entryCost + priorUnrealizedNet from the ledger's Nov 26 marks),
    the Nov 27 retained chain, and the recorded Nov 27 slate as
    D-3 proposals."""
    e30 = "2026-11-30"
    positions = [
        _pos("PT-2026-11-24-01", "BH", "stock", "9999-12-31", 1, 0, [],
             shares=100, entryPrice=155.38, entryCost=5.0,
             priorUnrealizedNet=-613.0),
        _pos("PT-2026-11-24-02", "DIR", "option", e30, 4, 227.0,
             [_lg(e30, "put", 150, 1), _lg(e30, "put", 140, -1)],
             entryCost=49.0, priorUnrealizedNet=459.0, maxGain=773.0),
        _pos("PT-2026-11-24-03", "TWIN", "option", e30, 2, 358.0,
             [_lg(e30, "put", 155, 1), _lg(e30, "put", 145, -1)],
             entryCost=47.0, priorUnrealizedNet=267.0, maxGain=642.0),
        _pos("PT-2026-11-24-04", "VOL", "option", e30, 1, 404.0,
             [_lg(e30, "put", 145, 1), _lg(e30, "call", 165, 1)],
             entryCost=16.0, priorUnrealizedNet=-27.0),
        _pos("PT-2026-11-24-05", "HEDGE", "option", e30, 1, 197.0,
             [_lg(e30, "put", 145, 1)], entryCost=3.0,
             priorUnrealizedNet=112.5),
        _pos("PT-2026-11-25-01", "DIR", "option", e30, 4, 220.5,
             [_lg(e30, "put", 145, 1), _lg(e30, "put", 135, -1)],
             entryCost=47.2, priorUnrealizedNet=-47.2, maxGain=779.5),
        _pos("PT-2026-11-25-02", "TWIN", "option", e30, 2, 354.0,
             [_lg(e30, "put", 150, 1), _lg(e30, "put", 140, -1)],
             entryCost=17.6, priorUnrealizedNet=-17.6, maxGain=646.0),
        _pos("PT-2026-11-25-03", "VOL", "option", e30, 1, 393.0,
             [_lg(e30, "put", 145, 1), _lg(e30, "call", 165, 1)],
             entryCost=9.3, priorUnrealizedNet=-9.3),
        _pos("PT-2026-11-25-04", "HEDGE", "option", e30, 1, 178.5,
             [_lg(e30, "put", 140, 1)], entryCost=0.65,
             priorUnrealizedNet=-0.65),
        _pos("PT-2026-11-25-05", "D1", "option", "2026-11-27", 1, 340.0,
             [_lg("2026-11-27", "call", 149, 1)], entryCost=10.65,
             priorUnrealizedNet=-10.65),
        _pos("PT-2026-11-26-01", "DIR", "option", e30, 4, 220.5,
             [_lg(e30, "put", 145, 1), _lg(e30, "put", 135, -1)],
             entryCost=47.2, priorUnrealizedNet=-47.2, maxGain=779.5),
        _pos("PT-2026-11-26-02", "TWIN", "option", e30, 2, 354.0,
             [_lg(e30, "put", 150, 1), _lg(e30, "put", 140, -1)],
             entryCost=17.6, priorUnrealizedNet=-17.6, maxGain=646.0),
        _pos("PT-2026-11-26-03", "VOL", "option", e30, 1, 393.0,
             [_lg(e30, "put", 145, 1), _lg(e30, "call", 165, 1)],
             entryCost=9.3, priorUnrealizedNet=-9.3),
        _pos("PT-2026-11-26-04", "HEDGE", "option", e30, 1, 178.5,
             [_lg(e30, "put", 140, 1)], entryCost=0.65,
             priorUnrealizedNet=-0.65),
        _pos("PT-2026-11-26-05", "D1", "option", "2026-11-27", 1, 340.0,
             [_lg("2026-11-27", "call", 149, 1)], entryCost=10.65,
             priorUnrealizedNet=-10.65),
        _pos("PB-2026-11-24-01", "BENCH", "stock", "9999-12-31", 1, 0, [],
             account="B", shares=0.1609, entryPrice=155.38, entryCost=0.0,
             priorUnrealizedNet=-0.98),
        _pos("PB-2026-11-24-02", "FORM", "option", e30, 1, 69.0,
             [_lg(e30, "put", 135, 1)], account="B", entryCost=1.65,
             priorUnrealizedNet=21.35),
    ]
    proposals = [
        {"slot": "DIR", "expiry": e30, "qty": 4,
         "legs": [{"strike": 145, "type": "put", "qty": 1},
                  {"strike": 135, "type": "put", "qty": -1}]},
        {"slot": "TWIN", "expiry": e30, "qty": 2,
         "legs": [{"strike": 150, "type": "put", "qty": 1},
                  {"strike": 140, "type": "put", "qty": -1}]},
        {"slot": "VOL", "expiry": e30, "qty": 1,
         "legs": [{"strike": 145, "type": "put", "qty": 1},
                  {"strike": 165, "type": "call", "qty": 1}]},
        {"slot": "D1", "expiry": e30, "qty": 1,
         "legs": [{"strike": 150, "type": "call", "qty": 1}]},
    ]
    return {"session": "2026-11-27", "edition": edition(),
            "spot": 150.49, "close": 150.49, "chain": CHAIN_NOV27,
            "openPositions": positions, "proposals": proposals,
            "accounts": {"main": {"equity": 99713.25, "bhHeld": True},
                         "B": {"equity": 120.37, "cash": 4.35,
                               "benchHeld": True, "formOpen": True}}}


class TestNov27EquityWalk(unittest.TestCase):
    """D-1/D-3: the Nov 27 walk reproduces the ledger exactly — prior
    recorded equity $99,713.25 (Nov 26 EOD) + the day's operations
    (settlement nets, net marks) = $96,417.45 before the slate, minus
    $36.90 of new entry costs = $96,380.55; Account B = $47.56."""

    def setUp(self):
        self.ops = dx.plan_operations(nov27_packet())

    def test_settlements_and_net_marks(self):
        settles = {o["positionId"]: o for o in self.ops
                   if o.get("kind") == "settlement"}
        self.assertAlmostEqual(settles["PT-2026-11-25-05"]["netPnl"],
                               -205.80, places=9)
        self.assertAlmostEqual(settles["PT-2026-11-26-05"]["netPnl"],
                               -205.80, places=9)
        marks = {o["positionId"]: o for o in self.ops if o.get("kind") == "mark"}
        # Ledger: DIR PT-2026-11-24-02 unrealized +$102 gross -> +$53 net.
        self.assertAlmostEqual(marks["PT-2026-11-24-02"]["unrealizedGross"],
                               102.00, places=9)
        self.assertAlmostEqual(marks["PT-2026-11-24-02"]["unrealized"],
                               53.00, places=9)
        self.assertAlmostEqual(marks["PT-2026-11-24-01"]["unrealized"],
                               -494.00, places=9)

    def test_main_equity_walk(self):
        eq = [o for o in self.ops if o.get("kind") == "equity"
              and o["account"] == "main"]
        self.assertEqual(len(eq), 1)
        self.assertAlmostEqual(eq[0]["priorEquity"], 99713.25, places=9)
        self.assertAlmostEqual(eq[0]["equityBeforeSlate"], 96417.45, places=9)
        self.assertAlmostEqual(eq[0]["newEntryCosts"], 36.90, places=9)
        self.assertAlmostEqual(eq[0]["equity"], 96380.55, places=9)

    def test_account_b_equity_op(self):
        eq = [o for o in self.ops if o.get("kind") == "equity"
              and o["account"] == "B"]
        self.assertEqual(len(eq), 1)
        self.assertAlmostEqual(eq[0]["benchMark"], 24.21, places=9)
        self.assertAlmostEqual(eq[0]["formMark"], 19.00, places=9)
        self.assertAlmostEqual(eq[0]["equity"], 47.56, places=9)

    def test_proposal_entries_match_recorded_slate(self):
        entries = {o["slot"]: o for o in self.ops
                   if o.get("kind") == "entry" and o["account"] == "main"}
        self.assertAlmostEqual(entries["DIR"]["debit"], 1.035, places=9)
        self.assertEqual(entries["DIR"]["contracts"], 4)
        self.assertAlmostEqual(entries["DIR"]["entryCost"], 15.20, places=9)
        self.assertAlmostEqual(entries["TWIN"]["entryCost"], 15.60, places=9)
        self.assertAlmostEqual(entries["VOL"]["entryCost"], 4.80, places=9)
        self.assertAlmostEqual(entries["HEDGE"]["entryCost"], 0.65, places=9)
        self.assertAlmostEqual(entries["D1"]["debit"], 3.40, places=9)
        self.assertTrue(entries["D1"]["crossed"])


class TestProposalsD2D3D4(unittest.TestCase):
    def _packet_with(self, proposals):
        p = packet(session="2026-11-27")
        p["chain"] = CHAIN_NOV27
        p["proposals"] = proposals
        p["accounts"] = {"main": {"equity": 96417.45, "bhHeld": True},
                         "B": {"equity": 120.37, "cash": 4.35,
                               "benchHeld": True, "formOpen": True}}
        return p

    def test_crossed_leg_proposal_prices_at_mid_zero_half_spread(self):
        # Recorded Nov 27 D1: 150C bid 3.45 / ask 3.35 (crossed) -> mid
        # 3.40, half-spread $0.00, entry cost = $0.65 fee only (D-2).
        from decimal import Decimal
        self.assertEqual(dx.leg_cost(leg(150, "call", 3.45, 3.35)),
                         Decimal("0.65"))
        ops = dx.plan_operations(self._packet_with([
            {"slot": "D1", "expiry": "2026-11-30", "qty": 1,
             "legs": [{"strike": 150, "type": "call", "qty": 1}]}]))
        d1 = by_slot(ops, "D1")[0]
        self.assertEqual(d1["action"], "entry")
        self.assertAlmostEqual(d1["debit"], 3.40, places=9)
        self.assertTrue(d1["crossed"])
        self.assertEqual(d1["crossedLegs"][0]["strike"], "150")
        self.assertAlmostEqual(d1["entryCost"], 0.65, places=9)

    def test_session_day_expiry_d1_proposal_rejected_d4(self):
        # Session 2026-11-27; the 1-day horizon targets the Nov 30 close
        # (edition targetClose 2026-11-30). A Nov 27 (session-day) expiry
        # proposal must be rejected with the D-4 reason.
        ops = dx.plan_operations(self._packet_with([
            {"slot": "D1", "expiry": "2026-11-27", "qty": 1,
             "legs": [{"strike": 149, "type": "call", "qty": 1}]}]))
        d1 = by_slot(ops, "D1")[0]
        self.assertEqual(d1["kind"], "exception")
        self.assertIn("D-4", d1["reason"])
        self.assertIn("2026-11-30", d1["reason"])

    def test_over_cap_proposal_rejected(self):
        # 100x the recorded DIR spread: max risk $10,350 vs the 1% cap
        # on $96,417.45 equity ($964.17) -> exception queue (D-3).
        ops = dx.plan_operations(self._packet_with([
            {"slot": "DIR", "expiry": "2026-11-30", "qty": 100,
             "legs": [{"strike": 145, "type": "put", "qty": 1},
                      {"strike": 135, "type": "put", "qty": -1}]}]))
        d = by_slot(ops, "DIR")[0]
        self.assertEqual(d["kind"], "exception")
        self.assertIn("cap", d["reason"])
        self.assertIn("exceeds", d["reason"])

    def test_unbounded_proposal_rejected_not_defined_risk(self):
        ops = dx.plan_operations(self._packet_with([
            {"slot": "D1", "expiry": "2026-11-30", "qty": 1,
             "legs": [{"strike": 150, "type": "call", "qty": -1}]}]))
        d1 = by_slot(ops, "D1")[0]
        self.assertEqual(d1["kind"], "exception")
        self.assertIn("not defined-risk", d1["reason"])

    def test_no_proposal_slots_record_no_proposal_supplied(self):
        ops = dx.plan_operations(self._packet_with([]))
        for slot in ("DIR", "TWIN", "VOL", "D1"):
            found = by_slot(ops, slot, "main")
            self.assertEqual(len(found), 1, slot)
            self.assertEqual(found[0]["action"], "no-trade")
            self.assertEqual(found[0]["reason"], "no proposal supplied")



# ------------------------------------------------------------------
# Live /api/data desk blocks, captured 2026-11-28 with curl from
# https://stocks.wardenlog.org/api/data (read-only). Fixture (not a
# live call) so the suite stays offline; these are the W2 delta
# checker's diff baseline values: equities 96380.55 / 47.56, cash
# 4.35, 18 open + 3 closed main rows, 2 open Account B rows.
LIVE_PAPER_2026_11_28 = {
  "asOf": "Fri, Nov 27 (early close)",
  "closed": [
    {
      "closedOn": "2026-11-27",
      "desc": "Buy 1× Nov 27 149C — settled at intrinsic $1.49 vs the $150.49 close",
      "family": "One-day",
      "id": "PT-2026-11-26-05",
      "note": "Gross −$191.00, minus $10.65 entry and $4.15 exit costs. Base bucket: +0.80% day.",
      "pnl": -205.8
    },
    {
      "closedOn": "2026-11-27",
      "desc": "Buy 1× Nov 27 149C — settled at intrinsic $1.49 vs the $150.49 close",
      "family": "One-day",
      "id": "PT-2026-11-25-05",
      "note": "Gross −$191.00, minus $10.65 entry and $4.15 exit costs. Base bucket: +0.80% day.",
      "pnl": -205.8
    },
    {
      "closedOn": "2026-11-25",
      "desc": "Buy 3× Nov 25 150P — settled at intrinsic $0.70 vs the $149.30 close",
      "family": "One-day",
      "id": "PT-2026-11-24-06",
      "note": "Gross −$246.00, minus $50.00 entry and $18.45 exit costs. Bear bucket: −3.91% day, inside the entry band.",
      "pnl": -314.45
    }
  ],
  "equity": 96380.55,
  "families": [
    {
      "closed": 0,
      "name": "Benchmark",
      "pnl": -494,
      "wins": 0
    },
    {
      "closed": 0,
      "name": "Directional",
      "pnl": -992.6,
      "wins": 0
    },
    {
      "closed": 0,
      "name": "Implied twin",
      "pnl": -274.8,
      "wins": 0
    },
    {
      "closed": 0,
      "name": "Volatility",
      "pnl": -786.9,
      "wins": 0
    },
    {
      "closed": 0,
      "name": "Hedge",
      "pnl": -344.45,
      "wins": 0
    },
    {
      "closed": 3,
      "name": "One-day",
      "pnl": -726.7,
      "wins": 0
    },
    {
      "closed": 0,
      "name": "Income",
      "pnl": 0,
      "wins": 0
    }
  ],
  "history": [
    {
      "d": "2026-11-24 start",
      "v": 100000
    },
    {
      "d": "2026-11-24",
      "v": 99830
    },
    {
      "d": "2026-11-25",
      "v": 99798.65
    },
    {
      "d": "2026-11-26",
      "v": 99713.25
    },
    {
      "d": "2026-11-27",
      "v": 96380.55
    }
  ],
  "note": "Nov 27 run from the PM edition (1-week P(up) 48%, EV −1.0%; 1-day P(up) 52%, EV +0.4%; Policy-Risk 72, SEVERE cap). Close $150.49 (+0.80%, early close): the Nov 30 put structures marked down sharply as spot rose and expiry neared. Two Nov 27 149C one-day positions settled at $1.49 intrinsic, −$205.80 net each. New slate: Nov 30 put spreads, a strangle, a hedge and a Nov 30 long call — all Nov 30 structures settle at Monday's run. Income slot: NO TRADE — no premium selling while the overlay is SEVERE. Fills at chain mid (Nasdaq delayed quotes) minus modeled costs; mark-based simulations. Full IDs, quotes and terms are in the paper-trade ledger.",
  "open": [
    {
      "desc": "Long 100 shares @ $155.38",
      "entry": "$15,538",
      "family": "Benchmark",
      "id": "PT-2026-11-24-01",
      "mark": "$15,049",
      "risk": "Stock exposure",
      "upl": -494
    },
    {
      "desc": "Buy 4× Nov 30 150P / Sell 4× 140P",
      "entry": "Debit $908",
      "family": "Directional",
      "id": "PT-2026-11-24-02",
      "mark": "$1,010",
      "risk": "$908",
      "upl": 53
    },
    {
      "desc": "Buy 2× Nov 30 155P / Sell 2× 145P",
      "entry": "Debit $716",
      "family": "Implied twin",
      "id": "PT-2026-11-24-03",
      "mark": "$945",
      "risk": "$716",
      "upl": 182
    },
    {
      "desc": "Buy 1× Nov 30 145P + 1× 165C (strangle)",
      "entry": "Debit $404",
      "family": "Volatility",
      "id": "PT-2026-11-24-04",
      "mark": "$147.50",
      "risk": "$404",
      "upl": -272.5
    },
    {
      "desc": "Buy 1× Nov 30 145P (protects the 100 shares)",
      "entry": "Debit $197",
      "family": "Hedge",
      "id": "PT-2026-11-24-05",
      "mark": "$122.50",
      "risk": "$197",
      "upl": -77.5
    },
    {
      "desc": "Buy 4× Nov 30 145P / Sell 4× 135P",
      "entry": "Debit $882",
      "family": "Directional",
      "id": "PT-2026-11-25-01",
      "mark": "$414",
      "risk": "$882",
      "upl": -515.2
    },
    {
      "desc": "Buy 2× Nov 30 150P / Sell 2× 140P",
      "entry": "Debit $708",
      "family": "Implied twin",
      "id": "PT-2026-11-25-02",
      "mark": "$505",
      "risk": "$708",
      "upl": -220.6
    },
    {
      "desc": "Buy 1× Nov 30 145P + 1× 165C (strangle)",
      "entry": "Debit $393",
      "family": "Volatility",
      "id": "PT-2026-11-25-03",
      "mark": "$147.50",
      "risk": "$393",
      "upl": -254.8
    },
    {
      "desc": "Buy 1× Nov 30 140P (protects the 100 shares)",
      "entry": "Debit $178.50",
      "family": "Hedge",
      "id": "PT-2026-11-25-04",
      "mark": "$46",
      "risk": "$178.50",
      "upl": -133.15
    },
    {
      "desc": "Buy 4× Nov 30 145P / Sell 4× 135P",
      "entry": "Debit $882",
      "family": "Directional",
      "id": "PT-2026-11-26-01",
      "mark": "$414",
      "risk": "$882",
      "upl": -515.2
    },
    {
      "desc": "Buy 2× Nov 30 150P / Sell 2× 140P",
      "entry": "Debit $708",
      "family": "Implied twin",
      "id": "PT-2026-11-26-02",
      "mark": "$505",
      "risk": "$708",
      "upl": -220.6
    },
    {
      "desc": "Buy 1× Nov 30 145P + 1× 165C (strangle)",
      "entry": "Debit $393",
      "family": "Volatility",
      "id": "PT-2026-11-26-03",
      "mark": "$147.50",
      "risk": "$393",
      "upl": -254.8
    },
    {
      "desc": "Buy 1× Nov 30 140P (protects the 100 shares)",
      "entry": "Debit $178.50",
      "family": "Hedge",
      "id": "PT-2026-11-26-04",
      "mark": "$46",
      "risk": "$178.50",
      "upl": -133.15
    },
    {
      "desc": "Buy 4× Nov 30 145P / Sell 4× 135P",
      "entry": "Debit $414",
      "family": "Directional",
      "id": "PT-2026-11-27-01",
      "mark": "$414",
      "risk": "$414",
      "upl": -15.2
    },
    {
      "desc": "Buy 2× Nov 30 150P / Sell 2× 140P",
      "entry": "Debit $505",
      "family": "Implied twin",
      "id": "PT-2026-11-27-02",
      "mark": "$505",
      "risk": "$505",
      "upl": -15.6
    },
    {
      "desc": "Buy 1× Nov 30 145P + 1× 165C (strangle)",
      "entry": "Debit $147.50",
      "family": "Volatility",
      "id": "PT-2026-11-27-03",
      "mark": "$147.50",
      "risk": "$147.50",
      "upl": -4.8
    },
    {
      "desc": "Buy 1× Nov 30 140P (protects the 100 shares)",
      "entry": "Debit $46",
      "family": "Hedge",
      "id": "PT-2026-11-27-04",
      "mark": "$46",
      "risk": "$46",
      "upl": -0.65
    },
    {
      "desc": "Buy 1× Nov 30 150C",
      "entry": "Debit $340",
      "family": "One-day",
      "id": "PT-2026-11-27-05",
      "mark": "$340",
      "risk": "$340",
      "upl": -0.65
    }
  ],
  "start": 100000
}

LIVE_PAPERB_2026_11_28 = {
  "asOf": "Fri, Nov 27 (early close)",
  "cash": 4.35,
  "closed": [],
  "equity": 47.56,
  "history": [
    {
      "d": "2026-11-24 start",
      "v": 100
    },
    {
      "d": "2026-11-24",
      "v": 98.35
    },
    {
      "d": "2026-11-25",
      "v": 120.37
    },
    {
      "d": "2026-11-26",
      "v": 120.37
    },
    {
      "d": "2026-11-27",
      "v": 47.56
    }
  ],
  "note": "Nov 27: fractional shares $24.21, the Nov 30 135P marked down to $19.00 as spot rose to $150.49, equity $47.56. Form slot is occupied by that put, so no new contract tonight and no pre-entry check was needed; $4.35 stays cash. The Nov 24 Form entry remains flagged as an opening rule exception ($70.65 all-in vs the $70.00 cap). Fractional shares like Cash App / Robinhood; theoretical only.",
  "open": [
    {
      "desc": "Long 0.1609 shares @ $155.38",
      "entry": "$25.00",
      "family": "Bench",
      "id": "PB-2026-11-24-01",
      "mark": "$24.21",
      "upl": -0.79
    },
    {
      "desc": "Buy 1× Nov 30 135P @ $0.69",
      "entry": "$69.00",
      "family": "Form",
      "id": "PB-2026-11-24-02",
      "mark": "$19.00",
      "upl": -51.65
    }
  ],
  "start": 100
}


def _without_notes(obj):
    """Deep-copy with every `note` field removed (block-level and
    per-row): note prose is the ONLY tolerated payload difference."""
    if isinstance(obj, dict):
        return {k: _without_notes(v) for k, v in obj.items()
                if k != "note"}
    if isinstance(obj, list):
        return [_without_notes(v) for v in obj]
    return obj

class TestDeskPublication(unittest.TestCase):
    """W2 checker finding 1: build_payload must produce the nightly
    desk publication — overrides.paper / overrides.paperB in the live
    /api/data field shapes — derived from post-apply state, and the
    read-back reconciliation must verify the desk blocks' equities."""

    PAPER_FIELDS = {"start", "equity", "asOf", "history", "open",
                    "closed", "families", "note"}
    PAPERB_FIELDS = {"start", "equity", "cash", "asOf", "history",
                     "open", "closed", "note"}

    def test_payload_from_real_ledger_matches_live_shape(self):
        import shutil
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            led = td / "ledger.md"
            shutil.copy(LEDGER, led)
            book = HERE.parents[1] / "forecast-book" / "watch.sqlite"
            if not book.exists():
                self.skipTest("requires the operator live forecast book (not shipped)")
            bk = td / "watch.sqlite"
            shutil.copy(book, bk)
            ex = dx.DeskExecutor(ledger_path=led, book_path=bk)
            ov = ex.build_payload()["overrides"]
            self.assertIn("forecastBook", ov)
            # Expected row count is DERIVED from the book fixture at
            # run time (T3 §6 follow-up, fixed 2026-11-29): the old
            # hardcoded 12 broke on every new edition registration by
            # construction. The payload is the book's bounded view:
            # report rows, capped at 40.
            sys.path.insert(0, str(dx._stocks_page_dir()))
            try:
                from forecast_book import open_book, report
                from contextlib import closing
                with closing(open_book(bk, readonly=True)) as db:
                    book_rows = report(db)["rows"]
            finally:
                sys.path.pop(0)
            self.assertEqual(len(ov["forecastBook"]["rows"]),
                             min(len(book_rows), 40))
            self.assertEqual(
                [(r["id"], r["horizon"]) for r in ov["forecastBook"]["rows"]],
                [(r["id"], r["horizon"]) for r in book_rows[:40]])
            paper, paper_b = ov["paper"], ov["paperB"]
            self.assertEqual(set(paper), self.PAPER_FIELDS)
            self.assertEqual(set(paper_b), self.PAPERB_FIELDS)
            # Values as published for the Nov 27 run (live /api/data).
            self.assertEqual(paper["start"], 100000)
            self.assertEqual(paper["equity"], 96380.55)
            self.assertEqual(paper["history"][-1],
                             {"d": "2026-11-27", "v": 96380.55})
            self.assertEqual(paper["history"][0],
                             {"d": "2026-11-24 start", "v": 100000})
            self.assertEqual(len(paper["open"]), 18)
            self.assertEqual(paper["open"][0]["id"], "PT-2026-11-24-01")
            self.assertEqual(paper["open"][0]["mark"], "$15,049")
            self.assertEqual(paper["open"][0]["upl"], -494)
            self.assertEqual(len(paper["closed"]), 3)
            self.assertEqual(paper["closed"][0]["id"], "PT-2026-11-26-05")
            self.assertEqual(paper["closed"][0]["pnl"], -205.8)
            self.assertEqual(paper["closed"][0]["closedOn"], "2026-11-27")
            fams = {f["name"]: f for f in paper["families"]}
            self.assertEqual(fams["One-day"]["closed"], 3)
            self.assertEqual(fams["One-day"]["pnl"], -726.7)
            self.assertEqual(fams["Directional"]["pnl"], -992.6)
            for row in paper["open"]:
                self.assertEqual(set(row), {"desc", "entry", "family", "id",
                                            "mark", "risk", "upl"})
            for row in paper["closed"]:
                self.assertEqual(set(row), {"closedOn", "desc", "family",
                                            "id", "note", "pnl"})
            self.assertEqual(paper_b["start"], 100)
            self.assertEqual(paper_b["equity"], 47.56)
            self.assertEqual(paper_b["cash"], 4.35)
            self.assertEqual(paper_b["history"][-1],
                             {"d": "2026-11-27", "v": 47.56})
            self.assertEqual(len(paper_b["open"]), 2)
            for row in paper_b["open"]:
                self.assertEqual(set(row), {"desc", "entry", "family", "id",
                                            "mark", "upl"})

    def test_payload_matches_live_fixture_field_by_field_every_row(self):
        """Strengthened payload test (W2 delta-checker finding 1): the
        executor payload built from copies of the real ledger+book must
        match the live paper/paperB blocks FIELD BY FIELD FOR EVERY ROW
        — open, closed, families, history — tolerating only `note`
        prose. The previous payload test asserted key sets and the
        first row only, which is how the Hedge entry/risk defect
        shipped; this test compares every row so it cannot recur."""
        import shutil
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            led = td / "ledger.md"
            shutil.copy(LEDGER, led)
            book = HERE.parents[1] / "forecast-book" / "watch.sqlite"
            if not book.exists():
                self.skipTest("requires the operator live forecast book (not shipped)")
            bk = td / "watch.sqlite"
            shutil.copy(book, bk)
            ex = dx.DeskExecutor(ledger_path=led, book_path=bk)
            ov = ex.build_payload()["overrides"]
            compared = 0
            for name, got, want in (
                    ("paper", ov["paper"], LIVE_PAPER_2026_11_28),
                    ("paperB", ov["paperB"], LIVE_PAPERB_2026_11_28)):
                got, want = _without_notes(got), _without_notes(want)
                self.assertEqual(set(got), set(want), f"{name} block keys")
                for field in sorted(set(want) - {"open", "closed",
                                                 "families", "history"}):
                    self.assertEqual(got[field], want[field],
                                     f"{name}.{field}")
                self.assertEqual(got["history"], want["history"],
                                 f"{name}.history (every point)")
                compared += len(want["history"])
                for section in ("open", "closed"):
                    self.assertEqual(len(got[section]), len(want[section]),
                                     f"{name}.{section} row count")
                    for grow, wrow in zip(got[section], want[section]):
                        with self.subTest(block=name, section=section,
                                          row=wrow.get("id")):
                            self.assertEqual(grow, wrow)
                        compared += 1
                if "families" in want:
                    self.assertEqual(got["families"], want["families"],
                                     "paper.families (every family)")
                    compared += len(want["families"])
            # Baseline counts: 18 open + 3 closed main, 2 open B,
            # 7 families, 5 + 5 history points.
            self.assertEqual(compared, 18 + 3 + 2 + 0 + 7 + 5 + 5)
            # The four Hedge rows by name — the delta checker's defect:
            hedge = {r["id"]: r for r in ov["paper"]["open"]
                     if r["family"] == "Hedge"}
            self.assertEqual(
                {pid: (r["entry"], r["risk"]) for pid, r in hedge.items()},
                {"PT-2026-11-24-05": ("Debit $197", "$197"),
                 "PT-2026-11-25-04": ("Debit $178.50", "$178.50"),
                 "PT-2026-11-26-04": ("Debit $178.50", "$178.50"),
                 "PT-2026-11-27-04": ("Debit $46", "$46")})

    def test_replay_payload_equities_and_reconcile(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            ledger = td / "ledger.md"
            ledger.write_text("# fixture ledger\n")
            ex = dx.DeskExecutor(ledger_path=ledger,
                                 journal_path=td / "journal.jsonl",
                                 outbox_path=td / "outbox.jsonl")
            ex.apply(ex.plan(nov27_packet()))
            ov = ex.build_payload()["overrides"]
            self.assertEqual(ov["paper"]["equity"], 96380.55)
            self.assertEqual(ov["paper"]["history"][-1],
                             {"d": "2026-11-27", "v": 96380.55})
            self.assertEqual(ov["paperB"]["equity"], 47.56)
            self.assertEqual(ov["paperB"]["cash"], 4.35)
            closed = ov["paper"]["closed"]
            self.assertEqual([c["id"] for c in closed],
                             ["PT-2026-11-26-05", "PT-2026-11-25-05"])
            self.assertTrue(all(c["pnl"] == -205.8 for c in closed))
            # Read-back: matching desk blocks reconcile; a payload that
            # lands WITHOUT the desk blocks, or with a wrong equity,
            # reads as NOT delivered.
            live_ok = {"paper": {"equity": 96380.55},
                       "paperB": {"equity": 47.56},
                       "forecastBook": {"rows": []}}
            self.assertTrue(dx.DeskExecutor._reconcile([], live_ok, ov))
            self.assertFalse(dx.DeskExecutor._reconcile(
                [], {"forecastBook": {"rows": []}}, ov))
            self.assertFalse(dx.DeskExecutor._reconcile(
                [], {"paper": {"equity": 1.0},
                     "paperB": {"equity": 47.56}}, ov))


class TestOutboxLossWindow(unittest.TestCase):
    """W2 checker finding 2 (contract 2.3/2.4): a crash after the
    publication op's journal+ledger appends but before its outbox
    append must recover on re-apply — the pending entry is recreated
    exactly once."""

    def test_crash_at_ledger_outbox_seam_recovers_exactly_once(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            ledger, journal, outbox = (td / "ledger.md", td / "journal.jsonl",
                                       td / "outbox.jsonl")
            ledger.write_text("# fixture ledger\n")
            ex = dx.DeskExecutor(ledger_path=ledger, journal_path=journal,
                                 outbox_path=outbox)
            ops = ex.plan(packet())
            pub = next(o for o in ops if o.get("kind") == "publication")
            ex._crash_before_outbox_for = pub["opId"]
            with self.assertRaises(RuntimeError):
                ex.apply(ops)
            ex._crash_before_outbox_for = None
            # Staged state: journaled + ledgered, no outbox entry.
            self.assertIn(pub["opId"], ledger.read_text())
            self.assertFalse(outbox.exists() and
                             pub["opId"] in outbox.read_text())
            ex.apply(ops)  # recovery pass
            entries = [json.loads(l) for l in outbox.read_text().splitlines()]
            pend = [r for r in entries if r["opId"] == pub["opId"]
                    and r.get("status") == "pending"]
            self.assertEqual(len(pend), 1, "outbox entry recreated exactly once")
            self.assertIn("payloadHash", pend[0])
            text = ledger.read_text()
            for op in ops:
                self.assertEqual(text.count(op["opId"]), 1)
            again = ex.apply(ops)  # full re-apply stays a pure no-op
            self.assertEqual(again["applied"], [])
            entries = [json.loads(l) for l in outbox.read_text().splitlines()]
            self.assertEqual(len([r for r in entries
                                  if r["opId"] == pub["opId"]
                                  and r.get("status") == "pending"]), 1)


class TestConflictDetection(unittest.TestCase):
    """W2 checker finding 3 (contract 2.2): same opId with a different
    inputHash halts as a conflict — never a silent skip. Same opId with
    the same inputHash remains a clean no-op."""

    def test_same_id_different_inputs_raises_conflict(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            ledger, journal, outbox = (td / "ledger.md", td / "journal.jsonl",
                                       td / "outbox.jsonl")
            ledger.write_text("# fixture ledger\n")
            ex = dx.DeskExecutor(ledger_path=ledger, journal_path=journal,
                                 outbox_path=outbox)
            ops = ex.plan(packet())
            ex.apply(ops)
            again = ex.apply(ops)  # same IDs + same hashes: clean no-op
            self.assertEqual(again["applied"], [])
            victim = next(o for o in ops if o.get("kind") == "equity"
                          and o["account"] == "main")
            tampered = dict(victim, equity=1.00, inputHash="f" * 64)
            with self.assertRaises(ValueError) as ctx:
                ex.apply([tampered])
            self.assertIn("conflict", str(ctx.exception).lower())
            self.assertIn(victim["opId"], str(ctx.exception))
            events = [json.loads(l) for l in journal.read_text().splitlines()]
            self.assertTrue(any(r.get("event") == "conflict"
                                and r["opId"] == victim["opId"]
                                for r in events),
                            "conflict must be recorded in the journal")
            # The tampered op never reached the ledger a second time.
            self.assertEqual(ledger.read_text().count(victim["opId"]), 1)


class TestD4Clarified(unittest.TestCase):
    """W2 checker finding 4 (contract section 7, D-4 clarification):
    a horizon entry's expiry must be strictly after the session date;
    if no listed expiry is after the session date, the slot is a
    recorded exception — the session-day expiry is never used."""

    def _packet_with(self, proposals, chain=None):
        p = packet(session="2026-11-27")
        p["chain"] = chain if chain is not None else CHAIN_NOV27
        p["proposals"] = proposals
        p["accounts"] = {"main": {"equity": 96417.45, "bhHeld": True},
                         "B": {"equity": 120.37, "cash": 4.35,
                               "benchHeld": True, "formOpen": True}}
        return p

    def test_only_session_day_expiry_listed_is_exception(self):
        chain = {"NVDA": {"expiries": {
            "2026-11-27": [leg(149, "call", 1.31, 1.38)]}}}
        ops = dx.plan_operations(self._packet_with(
            [{"slot": "D1", "expiry": "2026-11-27", "qty": 1,
              "legs": [{"strike": 149, "type": "call", "qty": 1}]}], chain))
        d1 = by_slot(ops, "D1")[0]
        self.assertEqual(d1["kind"], "exception")
        self.assertIn("no expiry after the session date", d1["reason"])
        self.assertFalse([o for o in ops if o["slot"] == "D1"
                          and o.get("kind") == "entry"],
                         "the session-day expiry must never be entered")

    def test_latest_post_session_expiry_before_target_accepted(self):
        # Practiced Nov 27 1-week case: target close Dec 4, chain lists
        # only Nov 30 after the session date -> DIR at Nov 30 accepted.
        ops = dx.plan_operations(self._packet_with(
            [{"slot": "DIR", "expiry": "2026-11-30", "qty": 4,
              "legs": [{"strike": 145, "type": "put", "qty": 1},
                       {"strike": 135, "type": "put", "qty": -1}]}]))
        d = by_slot(ops, "DIR")[0]
        self.assertEqual(d["kind"], "entry")
        self.assertEqual(d["expiry"], "2026-11-30")


class TestDrainPayloadHash(unittest.TestCase):
    """W2 checker finding 5: drain_outbox verifies the rebuilt
    payload's hash against the outbox entry's recorded payloadHash
    before delivering; a mismatch refuses the entry loudly."""

    def _setup(self, td):
        ledger, journal, outbox = (td / "ledger.md", td / "journal.jsonl",
                                   td / "outbox.jsonl")
        ledger.write_text("# fixture ledger\n")
        marker = td / "published.marker"
        stub = td / "stub_publish.py"
        stub.write_text(
            "import pathlib, sys\n"
            f"pathlib.Path({str(marker)!r}).write_text('called')\n"
            "sys.exit(0)\n")
        ex = dx.DeskExecutor(ledger_path=ledger, journal_path=journal,
                             outbox_path=outbox, publish_py=stub)
        ex.apply(ex.plan(packet()))
        ov = ex.build_payload()["overrides"]
        live = {"paper": {"equity": ov["paper"]["equity"]},
                "paperB": {"equity": ov["paperB"]["equity"]},
                "forecastBook": {"rows": []}}
        return ex, outbox, marker, (lambda url: live)

    def test_drain_delivers_when_hash_matches(self):
        with tempfile.TemporaryDirectory() as td:
            ex, outbox, marker, fetcher = self._setup(Path(td))
            results = ex.drain_outbox(fetcher=fetcher)
            self.assertEqual(len(results), 1)
            self.assertTrue(results[0]["delivered"])
            self.assertTrue(marker.exists())
            records = [json.loads(l) for l in outbox.read_text().splitlines()]
            self.assertTrue(any(r.get("status") == "delivered"
                                for r in records))

    def test_drain_refuses_tampered_payload_hash(self):
        # UPDATED 2026-11-29 (T3-F6 fix): a hash mismatch still refuses
        # the stale entry itself — it is never published and never
        # marked delivered — but the drain no longer refuses forever:
        # it journals the mismatch, supersedes the bricked entry, mints
        # a fresh publication op from current state, and drains that.
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            ex, outbox, marker, fetcher = self._setup(td)
            records = [json.loads(l) for l in outbox.read_text().splitlines()]
            stale_id = next(r["opId"] for r in records
                            if r.get("status") == "pending")
            for r in records:
                if r.get("status") == "pending":
                    r["payloadHash"] = "0" * 64
            outbox.write_text("".join(json.dumps(r) + "\n" for r in records))
            results = ex.drain_outbox(fetcher=fetcher)
            self.assertEqual(len(results), 2)
            self.assertEqual(results[0]["opId"], stale_id)
            self.assertFalse(results[0]["delivered"])
            self.assertIn("payloadHash", results[0]["error"])
            self.assertIn("superseded", results[0]["error"])
            fresh = results[1]
            self.assertNotEqual(fresh["opId"], stale_id)
            self.assertTrue(fresh["delivered"],
                            "the minted fresh publication must drain")
            self.assertTrue(marker.exists(),
                            "publisher runs for the fresh op, never the stale entry")
            records = [json.loads(l) for l in outbox.read_text().splitlines()]
            self.assertFalse(any(r.get("status") == "delivered"
                                 and r["opId"] == stale_id for r in records),
                             "the refused entry itself must never be delivered")
            self.assertTrue(any(r.get("status") == "superseded"
                                and r["opId"] == stale_id for r in records))
            self.assertTrue(any(r.get("status") == "delivered"
                                and r["opId"] == fresh["opId"] for r in records))
            journal = [json.loads(l) for l in
                       (td / "journal.jsonl").read_text().splitlines()]
            drains = [r for r in journal if r.get("event") == "drain"]
            self.assertTrue(any(r["opId"] == stale_id
                                and r["outcome"] == "refused-hash-mismatch"
                                and r.get("mintedOpId") == fresh["opId"]
                                for r in drains),
                            "the mismatch + minting must be journaled")
            self.assertTrue(any(r["opId"] == fresh["opId"]
                                and r["outcome"] == "delivered"
                                for r in drains),
                            "the fresh delivery must be journaled")


class TestAudit20261129T3(unittest.TestCase):
    """Regression tests for the 2026-11-29 T3 silent-degradation audit."""

    def test_settlement_missing_final_quote_blocked_not_zero_cost(self):
        # T3-F1: a settling option whose final quote is absent from the
        # frozen chain must be a recorded exception — never a settlement
        # with the missing legs' exit costs silently counted as $0.
        # (Pre-fix this settled with exitCost 0.0 and netPnl -296.00;
        # with the quote present the same position nets -314.45.)
        p = {"session": "2026-11-25", "edition": edition(),
             "spot": 149.30, "close": 149.30,
             "chain": {"NVDA": {"expiries": {"2026-11-30": []}}},
             "openPositions": [_pos(
                 "PT-X", "D1", "option", "2026-11-25", 3, 152.0,
                 [_lg("2026-11-25", "put", 150, 1)], entryCost=50.0)],
             "accounts": {"main": {"equity": 100000.0, "bhHeld": True},
                          "B": {"equity": 100.0, "cash": 100.0,
                                "benchHeld": True, "formOpen": True}}}
        ops = dx.plan_operations(p)
        self.assertFalse([o for o in ops if o.get("kind") == "settlement"])
        blocked = [o for o in ops if o.get("action") == "settle-blocked"
                   and o.get("positionId") == "PT-X"]
        self.assertEqual(len(blocked), 1)
        self.assertIn("exit costs unpriceable", blocked[0]["reason"])
        # A recorded exitCost input still settles without a chain quote.
        p["openPositions"][0]["exitCost"] = 18.45
        ops = dx.plan_operations(p)
        settled = [o for o in ops if o.get("kind") == "settlement"]
        self.assertEqual(len(settled), 1)
        self.assertAlmostEqual(settled[0]["netPnl"], -314.45, places=9)

    def test_autonomous_slots_never_use_session_day_expiry(self):
        # T3-F4: with only the session-day expiry listed, HEDGE/INC/FORM
        # record no-trades (D-4 clarified) instead of entering contracts
        # that expire the same day, as proposals already had to.
        chain = {"NVDA": {"expiries": {
            "2026-11-27": [leg(149, "call", 1.31, 1.38),
                           leg(140, "put", 0.46, 0.46)]}}}
        p = packet(session="2026-11-27", overlay="SEVERE")
        p["chain"] = chain
        ops = dx.plan_operations(p)
        for slot in ("HEDGE", "INC"):
            found = by_slot(ops, slot, "main")
            self.assertEqual(len(found), 1, slot)
            self.assertNotEqual(found[0].get("kind"), "entry", slot)
        form = by_slot(ops, "FORM", "B")
        self.assertEqual(len(form), 1)
        self.assertNotEqual(form[0].get("kind"), "entry")

    def test_payload_human_base_survives_executor_lines(self):
        # T3-F2: once executor lines are appended to the human ledger,
        # build_payload must still derive the desk blocks from the
        # human base (positions + equity history), not from the journal
        # alone. Pre-fix the history collapsed to the executor session.
        import shutil
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            led = td / "ledger.md"
            shutil.copy(LEDGER, led)
            book = HERE.parents[1] / "forecast-book" / "watch.sqlite"
            if not book.exists():
                self.skipTest("requires the operator live forecast book (not shipped)")
            bk = td / "watch.sqlite"
            shutil.copy(book, bk)
            journal = HERE / "desk-journal.jsonl"
            jn = td / "journal.jsonl"
            shutil.copy(journal, jn)
            self.assertIn("(op OP-", led.read_text())
            ex = dx.DeskExecutor(ledger_path=led, journal_path=jn,
                                 book_path=bk)
            paper = ex.build_payload()["overrides"]["paper"]
            days = [h["d"] for h in paper["history"]]
            self.assertIn("2026-11-24", days)
            self.assertIn("2026-11-27", days)
            self.assertGreaterEqual(len(paper["open"]), 18)

    def test_default_publish_py_resolves_to_existing_file(self):
        # T3-F3: the default publisher path must exist (pre-fix it
        # resolved to <ws>/goals/stocks-page/publish.py, missing).
        ex = dx.DeskExecutor()
        self.assertTrue(ex.publish_py.exists(), str(ex.publish_py))
        self.assertEqual(ex.publish_py.name, "publish.py")


class TestAuditFix20261129Desk(unittest.TestCase):
    """Regression tests for the 2026-11-29 owner-ordered fix program:
    T3-F7 session gate, T3-F6 drain journaling/minting, T3-F9 cluster."""

    # ---- 1a: session gate (T3-F7)
    def test_no_session_packet_yields_single_exception(self):
        pkt = json.loads((HERE / "fixtures" / "packet-non-session.json")
                         .read_text())
        self.assertIs(pkt["calendar"]["isSession"], False)
        ops = dx.plan_operations(pkt)
        self.assertEqual(len(ops), 1,
                         "a non-session packet must produce exactly one op")
        self.assertEqual(ops[0]["kind"], "exception")
        self.assertEqual(ops[0]["action"], "no-session")
        self.assertIn("isSession", ops[0]["reason"])

    def test_session_true_packet_behaves_as_before(self):
        p = packet()
        p["calendar"] = {"session": "2026-11-28", "isSession": True}
        ops = dx.plan_operations(p)
        self.assertGreater(len(ops), 1)
        self.assertTrue(any(o.get("kind") == "publication" for o in ops))
        self.assertFalse(any(o.get("action") == "no-session" for o in ops))

    def test_absent_calendar_preserves_behavior(self):
        p = packet()
        del p["calendar"]
        ops = dx.plan_operations(p)
        self.assertTrue(any(o.get("kind") == "publication" for o in ops))

    # ---- 1b: drain journaling on the ordinary paths (T3-F6)
    def test_drain_journals_delivered_and_refused_other(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            ledger, journal, outbox = (td / "ledger.md", td / "journal.jsonl",
                                       td / "outbox.jsonl")
            ledger.write_text("# fixture ledger\n")
            stub = td / "stub_publish.py"
            stub.write_text("import sys\nsys.exit(0)\n")
            ex = dx.DeskExecutor(ledger_path=ledger, journal_path=journal,
                                 outbox_path=outbox, publish_py=stub)
            ex.apply(ex.plan(packet()))
            ov = ex.build_payload()["overrides"]
            live = {"paper": {"equity": ov["paper"]["equity"]},
                    "paperB": {"equity": ov["paperB"]["equity"]},
                    "forecastBook": {"rows": []}}
            results = ex.drain_outbox(fetcher=lambda url: live)
            self.assertTrue(results[0]["delivered"])
            drains = [json.loads(l) for l in journal.read_text().splitlines()
                      if json.loads(l).get("event") == "drain"]
            self.assertTrue(any(r["outcome"] == "delivered" for r in drains))
            # A publisher failure is journaled as refused-other, not stdout-only.
            stub.write_text("import sys\nsys.stderr.write('boom')\n"
                            "sys.exit(3)\n")
            ledger2, journal2, outbox2 = (td / "l2.md", td / "j2.jsonl",
                                          td / "o2.jsonl")
            ledger2.write_text("# fixture ledger\n")
            ex2 = dx.DeskExecutor(ledger_path=ledger2, journal_path=journal2,
                                  outbox_path=outbox2, publish_py=stub)
            ex2.apply(ex2.plan(packet()))
            results2 = ex2.drain_outbox(fetcher=lambda url: live)
            self.assertFalse(results2[0]["delivered"])
            drains2 = [json.loads(l) for l in journal2.read_text().splitlines()
                       if json.loads(l).get("event") == "drain"]
            self.assertTrue(any(r["outcome"] == "refused-other"
                                and "boom" in r.get("error", "")
                                for r in drains2))

    def test_drain_uses_unique_temp_file_per_drain(self):
        # T3-F9 item 7: no fixed /tmp/desk-executor-payload.json.
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            seen = td / "seen.txt"
            stub = td / "stub_publish.py"
            stub.write_text(
                "import pathlib, sys\n"
                f"pathlib.Path({str(seen)!r}).open('a')"
                ".write(sys.argv[1] + '\\n')\n"
                "sys.exit(0)\n")
            paths = []
            for i in range(2):
                ledger = td / f"ledger{i}.md"
                ledger.write_text("# fixture ledger\n")
                ex = dx.DeskExecutor(
                    ledger_path=ledger, journal_path=td / f"j{i}.jsonl",
                    outbox_path=td / f"o{i}.jsonl", publish_py=stub)
                ex.apply(ex.plan(packet()))
                ov = ex.build_payload()["overrides"]
                live = {"paper": {"equity": ov["paper"]["equity"]},
                        "paperB": {"equity": ov["paperB"]["equity"]},
                        "forecastBook": {"rows": []}}
                res = ex.drain_outbox(fetcher=lambda url: live)
                self.assertTrue(res[0]["delivered"])
            paths = seen.read_text().splitlines()
            self.assertEqual(len(paths), 2)
            self.assertNotEqual(paths[0], paths[1])
            for pth in paths:
                self.assertNotEqual(pth, "/tmp/desk-executor-payload.json")
                self.assertFalse(Path(pth).exists(),
                                 "temp payload file is cleaned up")

    # ---- 1c(1): _account_b machinery vs invalid inputs (T3-F9.1)
    def _form_packet(self, bid, ask):
        p = packet(session="2026-11-27")
        p["accounts"] = {"main": {"equity": 96417.45, "bhHeld": True},
                         "B": {"equity": 120.37, "cash": 79.35,
                               "benchHeld": True, "formOpen": False}}
        chain = nvda_chain()
        for expiry in chain["NVDA"]["expiries"]:
            chain["NVDA"]["expiries"][expiry] = [
                leg(150, "put", bid, ask) if (l["strike"] == 150
                                              and l["type"] == "put") else l
                for l in chain["NVDA"]["expiries"][expiry]]
        p["chain"] = chain
        return p

    def test_account_b_check_form_invalid_inputs_stay_no_trade(self):
        # Crossed quote: check_form raises ValueError (ask < bid) —
        # genuine invalid inputs keep the recorded no-trade.
        ops = dx.plan_operations(self._form_packet(3.05, 2.92))
        form = by_slot(ops, "FORM", "B")
        self.assertEqual(len(form), 1)
        self.assertEqual(form[0]["kind"], "no-trade")
        self.assertIn("check_form invalid inputs", form[0]["reason"])

    def test_account_b_check_form_machinery_failure_is_exception(self):
        import types
        fake = types.ModuleType("check_form")

        def boom(*a):
            raise RuntimeError("gate machinery exploded")
        fake.check_form = boom
        saved = sys.modules.get("check_form")
        sys.modules["check_form"] = fake
        try:
            ops = dx.plan_operations(self._form_packet(1.20, 1.25))
        finally:
            if saved is None:
                sys.modules.pop("check_form", None)
            else:
                sys.modules["check_form"] = saved
        form = by_slot(ops, "FORM", "B")
        self.assertEqual(len(form), 1)
        self.assertEqual(form[0]["kind"], "exception")
        self.assertIn("machinery failure", form[0]["reason"])
        self.assertNotIn("invalid inputs", form[0]["reason"])

    # ---- 1c(2): _t015 estimated implied move flag (T3-F9.2)
    def test_t015_implied_move_estimate_is_flagged(self):
        t = TestT015()
        p = t.mdb_packet("2026-12-01")
        p["t015Chains"]["MDB"]["impliedMovePct"] = 0  # force the fallback
        ops = dx.plan_operations(p)
        entries = [o for o in ops if o["slot"].startswith("H2H")
                   and o.get("kind") == "entry"]
        self.assertTrue(entries)
        for o in entries:
            self.assertIs(o.get("impliedMoveEstimated"), True)
        p2 = t.mdb_packet("2026-12-01")  # impliedMovePct 17.2 supplied
        ops2 = dx.plan_operations(p2)
        entries2 = [o for o in ops2 if o["slot"].startswith("H2H")
                    and o.get("kind") == "entry"]
        self.assertTrue(entries2)
        for o in entries2:
            self.assertNotIn("impliedMoveEstimated", o)

    # ---- 1c(3): edition_ev probability count (T3-F9.3)
    def test_edition_ev_rejects_nonfive_probabilities(self):
        e = edition()
        del e["desk"]["ev"]  # force the probability-zip fallback path
        e["horizons"]["1w"]["probabilities"] = [0.25, 0.25, 0.25, 0.25]
        with self.assertRaises(ValueError):
            dx.edition_ev(e, "1w")
        e["horizons"]["1w"]["probabilities"] = [0.10, 0.26, 0.32, 0.23, 0.09]
        self.assertIsNotNone(dx.edition_ev(e, "1w"))

    # ---- 1c(4): overlay exact match (T3-F9.4)
    def test_overlay_not_severe_does_not_classify_severe(self):
        ops = dx.plan_operations(packet(overlay="NOT SEVERE"))
        hedge = by_slot(ops, "HEDGE")[0]
        self.assertEqual(hedge["action"], "no-trade")
        self.assertIn("clear", hedge["reason"])
        ops = dx.plan_operations(packet(overlay="SEVERE"))
        self.assertEqual(by_slot(ops, "HEDGE")[0]["action"], "entry")

    # ---- 1c(5): chain_index duplicates (T3-F9.5)
    def test_chain_index_duplicate_leg_raises(self):
        chain = {"NVDA": {"expiries": {"2026-11-30": [
            leg(150, "put", 1.0, 1.1), leg(150, "put", 2.0, 2.1)]}}}
        with self.assertRaises(ValueError):
            dx.chain_index(chain, "NVDA")

    # ---- 1c(6): build_payload truncation surfaced (T3-F9.6)
    def test_build_payload_truncation_is_surfaced(self):
        import contextlib
        import io
        import types
        rows = [{"id": f"E{i}", "horizon": "1d", "pUp": 0.5,
                 "band80": [100, 110], "status": "Open"} for i in range(45)]
        fake = types.ModuleType("forecast_book")
        fake.open_book = lambda path, readonly=True: _FakeBook()
        fake.report = lambda db: {"rows": rows, "byHorizon": {}}
        saved = sys.modules.get("forecast_book")
        sys.modules["forecast_book"] = fake
        try:
            with tempfile.TemporaryDirectory() as td:
                book = Path(td) / "watch.sqlite"
                book.write_bytes(b"fake")
                ex = dx.DeskExecutor(book_path=book)
                err = io.StringIO()
                with contextlib.redirect_stderr(err):
                    payload = ex.build_payload()
        finally:
            if saved is None:
                sys.modules.pop("forecast_book", None)
            else:
                sys.modules["forecast_book"] = saved
        fb = payload["overrides"]["forecastBook"]
        self.assertEqual(len(fb["rows"]), 40, "the cap itself is unchanged")
        self.assertEqual(fb["rowsTruncated"], 5)
        self.assertEqual(fb["rowsTotal"], 45)
        self.assertIn("truncated", err.getvalue())

    # ---- 1c(8): mark-blocked carries prior value in cash walk (T3-F9.8)
    def test_mark_blocked_position_carries_prior_value_in_cash_walk(self):
        p = packet(session="2026-11-28")
        p["openPositions"] = [_pos(
            "PT-BLOCKED", "DIR", "option", "2026-12-04", 1, 200.0,
            [_lg("2026-12-04", "put", 999, 1)],
            entryCost=10.0, priorUnrealizedNet=-10.0)]
        p["accounts"] = {"main": {"equity": 96417.45, "cash": 1000.0,
                                  "bhHeld": True},
                         "B": {"equity": 120.37, "cash": 79.35,
                               "benchHeld": True, "formOpen": True}}
        ops = dx.plan_operations(p)
        blocked = [o for o in ops if o.get("action") == "mark-blocked"
                   and o.get("positionId") == "PT-BLOCKED"]
        self.assertEqual(len(blocked), 1)
        eq = [o for o in ops if o.get("kind") == "equity"
              and o["account"] == "main"][0]
        self.assertEqual(eq["walkBasis"],
                         "cash + open marks + net settlement proceeds")
        # Prior mark = priorNet (-10) + entryCost (10) + debit (200)
        # = $200; cash-basis before-slate = $1,000 cash + $200 carried.
        self.assertAlmostEqual(eq["equityBeforeSlate"], 1200.0, places=9)

    # ---- Step 2 machinery: reversal ops
    def test_reversal_ops_restore_equity_and_open_set(self):
        dup = {"opId": "OP-dup1", "slot": "DIR", "account": "main",
               "structureKey": "DIR-2026-11-28-X", "entryCost": 15.2}
        entry_op = {"session": "2026-11-28", "kind": "entry",
                    "slot": "DIR", "structureKey": "DIR-2026-11-28-X",
                    "account": "main", "contracts": 4, "debit": 1.035,
                    "expiry": "2026-11-30",
                    "structure": [["put", "145", 1], ["put", "135", -1]],
                    "entryCost": 15.2, "maxRisk": 414.0}
        eq_op = {"session": "2026-11-28", "kind": "equity",
                 "slot": "EQUITY", "structureKey": "2026-11-28",
                 "account": "main", "equity": 96343.65}
        state = dx._state_apply_ops(dx._empty_desk_state(),
                                    [entry_op, eq_op])
        self.assertIn("DIR-2026-11-28-X", state["positions"])
        rev = dx.reversal_operations("2026-11-29", [dup], 96343.65,
                                     96358.85)
        self.assertEqual(rev[0]["kind"], "reversal")
        self.assertEqual(rev[0]["reversesOpId"], "OP-dup1")
        state = dx._state_apply_ops(state, rev)
        self.assertNotIn("DIR-2026-11-28-X", state["positions"])
        self.assertEqual(state["closed"], [],
                         "a reversal records no close — it never was a position")
        self.assertAlmostEqual(state["equities"]["main"]["2026-11-29"],
                               96358.85, places=9)


class _FakeBook:
    def close(self):
        pass


if __name__ == "__main__":
    unittest.main()
