#!/usr/bin/env python3
"""Shadow comparison harness — Wave 2 re-run (Worker B2), Release 1B.

NON-WRITING: imports desk_executor, runs it in shadow mode (plan() only,
plus one shadow apply() against a TemporaryDirectory to prove nothing is
written), and diffs its outputs against the agent-run desk record in
hidden_files/paper-trade-ledger.md (Nov 24-27, 2026). It never opens the
real ledger, journal, outbox, or forecast book for writing; the book is
not opened at all — edition data below was transcribed from a read-only
(mode=ro) query of watch.sqlite on 2026-11-28 (first shadow run).

Re-run against the FIXED executor (contract section 7, D-1..D-4):
positions now carry entryCost (total $ at entry) and priorUnrealizedNet
(net unrealized at the prior EOD) from the ledger, settlement packets
carry the final quote leg in the chain so exit costs are computed by the
executor's own cost model (no exitCost override is supplied anywhere in
this harness), and the Nov 27 packet carries the desk's recorded slate as
`proposals` (D-3). Every supplied input cites its ledger location in the
comments below. No live market data is fetched.

Position dict convention (desk_executor.plan): pos["debit"] is the
per-contract dollar debit (entry mid x 100), the only reading under
which the executor's settle/mark arithmetic is dimensionally consistent
(settle/mark are dollar totals; unreal = mark - debit*contracts).

Run:  python3 shadow_compare.py            (JSON tally + detail)
      python3 shadow_compare.py --json     (JSON only)
"""
import json
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import desk_executor as dx  # noqa: E402

D = Decimal
CENT = D("0.005")  # half-cent tolerance for cent-exact comparisons


def money(v):
    return D(str(v)).quantize(D("0.01"))


# ---------------------------------------------------------------- editions
# Transcribed from watch.sqlite (mode=ro), 2026-11-28. The book stores no
# desk block; overlay / EV / implied move are transcribed from the ledger
# run headers that cite each edition.
def edition_pm001_nov27():
    return {
        "id": "NVDA-2026-11-27-PM-001", "spot": 150.49,
        "spotAt": "2026-11-27T13:00:00-05:00",
        "issuedAt": "2026-11-27T22:00:00-06:00",
        "source": "watch.sqlite (ro)", "trial": "T-000", "selfCheck": "PASS",
        # Ledger Run 2026-11-27 header: overlay SEVERE CAP 35 (Policy-Risk
        # 72); 1-day EV +0.4%; 1-week EV -1.0%; implied move ~13.2% (text
        # carried in the Nov 25/26/27 run VOL theses).
        "desk": {"overlay": "SEVERE", "ev": {"1d": 0.004, "1w": -0.010},
                 "impliedMovePct1w": 13.2},
        "horizons": {
            "1d": {"pUp": 0.52, "band80": [138, 165], "cutsPct": [-8, -2, 2, 7],
                   "probabilities": [0.06, 0.26, 0.30, 0.27, 0.11],
                   "targetClose": "2026-11-30T16:00:00-05:00"},
            "1w": {"pUp": 0.48, "band80": [124, 173], "cutsPct": [-18, -5, 5, 15],
                   "probabilities": [0.10, 0.26, 0.32, 0.23, 0.09],
                   "targetClose": "2026-12-04T16:00:00-05:00"}}}


def edition_pm001_nov25():
    """NVDA-2026-11-25-PM-001 (book, ro). Desk block from the ledger
    Run 2026-11-25 header: SEVERE CAP 35 (Policy-Risk 68); 1d EV +0.2%;
    1w EV -1.4%; implied ~13.2%."""
    return {
        "id": "NVDA-2026-11-25-PM-001", "spot": 149.30,
        "spotAt": "2026-11-25T16:00:00-05:00",
        "issuedAt": "2026-11-25T22:00:00-06:00",
        "source": "watch.sqlite (ro)", "trial": "T-000", "selfCheck": "PASS",
        "desk": {"overlay": "SEVERE", "ev": {"1d": 0.002, "1w": -0.014},
                 "impliedMovePct1w": 13.2},
        "horizons": {
            "1d": {"pUp": 0.52, "band80": [137, 163], "cutsPct": [-8, -2, 2, 7],
                   "probabilities": [0.06, 0.26, 0.32, 0.26, 0.10],
                   "targetClose": "2026-11-27T13:00:00-05:00"},
            "1w": {"pUp": 0.47, "band80": [124, 172], "cutsPct": [-18, -5, 5, 15],
                   "probabilities": [0.09, 0.27, 0.33, 0.23, 0.08],
                   "targetClose": "2026-12-03T16:00:00-05:00"}}}


# ---------------------------------------------------------------- chain
def L(strike, typ, bid, ask):
    return {"strike": strike, "type": typ, "bid": bid, "ask": ask}


# Nov 27 closing chain — ONLY the legs whose bid/ask the ledger's Nov 27
# run retains (marks + slate lines). The full chain was never archived;
# that absence is itself a finding (see Exercise C of the first report).
# The 2026-11-27 expiry leg (149C 1.31/1.38) is the final quote the ledger
# records for the two D1 settlements (Run 2026-11-27, PT-2026-11-25-05 and
# PT-2026-11-26-05 close lines); it lets the executor compute the $4.15
# exit cost itself under D-1.
CHAIN_NOV27 = {"NVDA": {"expiries": {
    "2026-11-27": [L(149, "call", 1.31, 1.38)],  # final quote, D1 settlements
    "2026-11-30": [L(135, "put", 0.19, 0.19), L(140, "put", 0.46, 0.46),
                   L(145, "put", 1.20, 1.25), L(150, "put", 2.92, 3.05),
                   L(155, "put", 5.90, 6.00), L(165, "call", 0.24, 0.26),
                   L(150, "call", 3.45, 3.35)],  # 150C crossed, as recorded
}}}

# Nov 25 final quote for the PT-2026-11-24-06 settlement: Run 2026-11-25
# close line records "Nov 25 150P (final chain quote bid 0.71 / ask 0.82)".
# Half the $0.11 spread ($5.50) + $0.65 fee, x3 contracts = $18.45 exit
# cost, which the executor must now reproduce from this quote (D-1).
CHAIN_NOV25_FINAL = {"NVDA": {"expiries": {
    "2026-11-25": [L(150, "put", 0.71, 0.82)]}}}


def lg(expiry, typ, strike, sign):
    return {"expiry": expiry, "type": typ, "strike": strike, "sign": sign}


def pos(pid, slot, kind, expiry, contracts, debit_per_contract, legs,
        account="main", **kw):
    d = {"id": pid, "account": account, "slot": slot, "kind": kind,
         "expiry": expiry, "contracts": contracts,
         "debit": debit_per_contract, "legs": legs}
    d.update(kw)
    return d


E30 = "2026-11-30"

# Entry costs (total $ at entry) for the Nov 27 open book. Sources:
# ledger slates 2026-11-24 / 2026-11-25 / 2026-11-26 entry lines, repeated
# in the Run 2026-11-27 mark lines ("net of $X entry costs"); the two
# settling D1s carry the $10.65 recorded in their slate lines and in the
# Run 2026-11-27 close lines.
ENTRY_COST_NOV27 = {
    "PT-2026-11-24-01": 5.00, "PT-2026-11-24-02": 49.00,
    "PT-2026-11-24-03": 47.00, "PT-2026-11-24-04": 16.00,
    "PT-2026-11-24-05": 3.00, "PT-2026-11-25-01": 47.20,
    "PT-2026-11-25-02": 17.60, "PT-2026-11-25-03": 9.30,
    "PT-2026-11-25-04": 0.65, "PT-2026-11-25-05": 10.65,
    "PT-2026-11-26-01": 47.20, "PT-2026-11-26-02": 17.60,
    "PT-2026-11-26-03": 9.30, "PT-2026-11-26-04": 0.65,
    "PT-2026-11-26-05": 10.65,
    "PB-2026-11-24-01": 0.00, "PB-2026-11-24-02": 1.65,
}

# Net unrealized P&L at the prior EOD (Nov 26 end of day) for the equity
# walk. Sources: for positions open before the Nov 26 slate, the Run
# 2026-11-26 mark lines (Nov 25 close carried through; "net of entry
# costs" figures) and the Run 2026-11-25 Account B lines; for positions
# opened BY the Nov 26 slate, the position was marked at its entry mid
# at that EOD, so prior net = -entry cost (slate 2026-11-26 entry lines).
# Cross-check: the 15 main priors sum to +$27.70, and
# $100,000 - $314.45 realized + $27.70 = $99,713.25, the recorded Nov 26
# EOD equity fed in as the packet input — the walk basis reconciles.
PRIOR_NET_NOV27 = {
    "PT-2026-11-24-01": -613.00, "PT-2026-11-24-02": 459.00,
    "PT-2026-11-24-03": 267.00, "PT-2026-11-24-04": -27.00,
    "PT-2026-11-24-05": 112.50, "PT-2026-11-25-01": -47.20,
    "PT-2026-11-25-02": -17.60, "PT-2026-11-25-03": -9.30,
    "PT-2026-11-25-04": -0.65, "PT-2026-11-25-05": -10.65,
    "PT-2026-11-26-01": -47.20, "PT-2026-11-26-02": -17.60,
    "PT-2026-11-26-03": -9.30, "PT-2026-11-26-04": -0.65,
    "PT-2026-11-26-05": -10.65,
    "PB-2026-11-24-01": -0.98, "PB-2026-11-24-02": 21.35,
}


def _enrich(p):
    """Attach the ledger-recorded entryCost / priorUnrealizedNet (D-1)."""
    p = dict(p)
    if p["id"] in ENTRY_COST_NOV27:
        p["entryCost"] = ENTRY_COST_NOV27[p["id"]]
    if p["id"] in PRIOR_NET_NOV27:
        p["priorUnrealizedNet"] = PRIOR_NET_NOV27[p["id"]]
    return p


# Open book at the start of the Nov 27 run (ledger slates Nov 24-26).
# debit = entry mid x 100 per contract, from the ledger entry lines.
OPEN_NOV27 = [_enrich(p) for p in [
    pos("PT-2026-11-24-01", "BH", "stock", "9999-12-31", 1, 0, [],
        shares=100, entryPrice=155.38),
    pos("PT-2026-11-24-02", "DIR", "option", E30, 4, 227.0,
        [lg(E30, "put", 150, 1), lg(E30, "put", 140, -1)], maxGain=773.0),
    pos("PT-2026-11-24-03", "TWIN", "option", E30, 2, 358.0,
        [lg(E30, "put", 155, 1), lg(E30, "put", 145, -1)], maxGain=642.0),
    pos("PT-2026-11-24-04", "VOL", "option", E30, 1, 404.0,
        [lg(E30, "put", 145, 1), lg(E30, "call", 165, 1)]),
    pos("PT-2026-11-24-05", "HEDGE", "option", E30, 1, 197.0,
        [lg(E30, "put", 145, 1)]),
    pos("PT-2026-11-25-01", "DIR", "option", E30, 4, 220.5,
        [lg(E30, "put", 145, 1), lg(E30, "put", 135, -1)], maxGain=779.5),
    pos("PT-2026-11-25-02", "TWIN", "option", E30, 2, 354.0,
        [lg(E30, "put", 150, 1), lg(E30, "put", 140, -1)], maxGain=646.0),
    pos("PT-2026-11-25-03", "VOL", "option", E30, 1, 393.0,
        [lg(E30, "put", 145, 1), lg(E30, "call", 165, 1)]),
    pos("PT-2026-11-25-04", "HEDGE", "option", E30, 1, 178.5,
        [lg(E30, "put", 140, 1)]),
    pos("PT-2026-11-25-05", "D1", "option", "2026-11-27", 1, 340.0,
        [lg("2026-11-27", "call", 149, 1)]),
    pos("PT-2026-11-26-01", "DIR", "option", E30, 4, 220.5,
        [lg(E30, "put", 145, 1), lg(E30, "put", 135, -1)], maxGain=779.5),
    pos("PT-2026-11-26-02", "TWIN", "option", E30, 2, 354.0,
        [lg(E30, "put", 150, 1), lg(E30, "put", 140, -1)], maxGain=646.0),
    pos("PT-2026-11-26-03", "VOL", "option", E30, 1, 393.0,
        [lg(E30, "put", 145, 1), lg(E30, "call", 165, 1)]),
    pos("PT-2026-11-26-04", "HEDGE", "option", E30, 1, 178.5,
        [lg(E30, "put", 140, 1)]),
    pos("PT-2026-11-26-05", "D1", "option", "2026-11-27", 1, 340.0,
        [lg("2026-11-27", "call", 149, 1)]),
    pos("PB-2026-11-24-01", "BENCH", "stock", "9999-12-31", 1, 0, [],
        account="B", shares=0.1609, entryPrice=155.38),
    pos("PB-2026-11-24-02", "FORM", "option", E30, 1, 69.0,
        [lg(E30, "put", 135, 1)], account="B"),
]]

# Ledger Nov 27 recorded marks: position -> (gross mark $, gross unreal $,
# entry cost $, net unreal $). Gross figures are the ledger's own mark and
# "gross" unrealized; net = gross - entry cost, as the ledger states.
LEDGER_MARKS_NOV27 = {
    "PT-2026-11-24-01": (15049.00, -489.00, 5.00, -494.00),
    "PT-2026-11-24-02": (1010.00, 102.00, 49.00, 53.00),
    "PT-2026-11-24-03": (945.00, 229.00, 47.00, 182.00),
    "PT-2026-11-24-04": (147.50, -256.50, 16.00, -272.50),
    "PT-2026-11-24-05": (122.50, -74.50, 3.00, -77.50),
    "PT-2026-11-25-01": (414.00, -468.00, 47.20, -515.20),
    "PT-2026-11-25-02": (505.00, -203.00, 17.60, -220.60),
    "PT-2026-11-25-03": (147.50, -245.50, 9.30, -254.80),
    "PT-2026-11-25-04": (46.00, -132.50, 0.65, -133.15),
    "PT-2026-11-26-01": (414.00, -468.00, 47.20, -515.20),
    "PT-2026-11-26-02": (505.00, -203.00, 17.60, -220.60),
    "PT-2026-11-26-03": (147.50, -245.50, 9.30, -254.80),
    "PT-2026-11-26-04": (46.00, -132.50, 0.65, -133.15),
    "PB-2026-11-24-01": (24.21, -0.79, 0.00, -0.79),
    "PB-2026-11-24-02": (19.00, -50.00, 1.65, -51.65),
}

ACCOUNTS_NOV27 = {"main": {"equity": 99713.25, "bhHeld": True},
                  "B": {"equity": 120.37, "cash": 4.35,
                        "benchHeld": True, "formOpen": True}}

# The desk's recorded Nov 27 slate as D-3 proposals. Every figure verified
# against ledger slate 2026-11-27 (Run 2026-11-27):
#   PT-2026-11-27-01 DIR:  BUY 4x Nov 30 145P / SELL 4x Nov 30 135P,
#                          debit 1.035, entry costs $15.20, max risk $414
#   PT-2026-11-27-02 TWIN: BUY 2x Nov 30 150P / SELL 2x Nov 30 140P,
#                          debit 2.525, entry costs $15.60, max risk $505
#   PT-2026-11-27-03 VOL:  BUY 1x Nov 30 145P + BUY 1x Nov 30 165C,
#                          debit 1.475, entry costs $4.80, max risk $147.50
#   PT-2026-11-27-05 D1:   BUY 1x Nov 30 150C (bid 3.45 / ask 3.35 crossed,
#                          mid 3.40), entry cost $0.65, max risk $340
# NOTE: the wave brief stated the D1 size as 3x; the ledger records 1x
# (PT-2026-11-27-05). The ledger figure is used — at 3x the max risk
# ($1,020) would also breach the D1 0.5% cap ($498.56 on the packet
# equity) and the executor would reject the proposal outright.
PROPOSALS_NOV27 = [
    {"slot": "DIR", "expiry": E30, "qty": 4,
     "legs": [{"strike": 145, "type": "put", "qty": 1},
              {"strike": 135, "type": "put", "qty": -1}]},
    {"slot": "TWIN", "expiry": E30, "qty": 2,
     "legs": [{"strike": 150, "type": "put", "qty": 1},
              {"strike": 140, "type": "put", "qty": -1}]},
    {"slot": "VOL", "expiry": E30, "qty": 1,
     "legs": [{"strike": 145, "type": "put", "qty": 1},
              {"strike": 165, "type": "call", "qty": 1}]},
    {"slot": "D1", "expiry": E30, "qty": 1,
     "legs": [{"strike": 150, "type": "call", "qty": 1}]},
]


def packet_nov27(open_positions=None, proposals=None):
    pkt = {"session": "2026-11-27", "edition": edition_pm001_nov27(),
           "spot": 150.49, "close": 150.49, "chain": CHAIN_NOV27,
           "openPositions": OPEN_NOV27 if open_positions is None else open_positions,
           "accounts": ACCOUNTS_NOV27}
    if proposals is not None:
        pkt["proposals"] = proposals
    return pkt


def shadow_plan(packet):
    ex = dx.DeskExecutor(shadow=True)
    return ex.plan(packet)


# ---------------------------------------------------------------- exercise A
def exercise_a():
    """Settlement replay. Ledger closes: Nov 25 run closed
    PT-2026-11-24-06 (-$314.45 net); Nov 26 run closed NOTHING (ledger:
    'No position expired today ... No closes tonight.'); Nov 27 run closed
    PT-2026-11-25-05 and PT-2026-11-26-05 (-$205.80 net each).

    Re-run form (D-1): each position carries its recorded entryCost and
    the packet chain carries the final quote leg, so the executor must
    compute the exit cost itself. No exitCost override is supplied.
    Prior net for each isolated case is the entry-time baseline
    (-entryCost): each position was marked at its entry mid at the prior
    EOD (slates 2026-11-24 / 2026-11-25 / 2026-11-26)."""
    cases = [
        # (position, session, close, edition, chain, ledger gross,
        #  entry cost, exit cost, ledger net)
        (pos("PT-2026-11-24-06", "D1", "option", "2026-11-25", 3, 152.0,
             [lg("2026-11-25", "put", 150, 1)],
             entryCost=50.00, priorUnrealizedNet=-50.00),
         "2026-11-25", 149.30, edition_pm001_nov25(), CHAIN_NOV25_FINAL,
         -246.00, 50.00, 18.45, -314.45),
        (pos("PT-2026-11-25-05", "D1", "option", "2026-11-27", 1, 340.0,
             [lg("2026-11-27", "call", 149, 1)],
             entryCost=10.65, priorUnrealizedNet=-10.65),
         "2026-11-27", 150.49, edition_pm001_nov27(), CHAIN_NOV27,
         -191.00, 10.65, 4.15, -205.80),
        (pos("PT-2026-11-26-05", "D1", "option", "2026-11-27", 1, 340.0,
             [lg("2026-11-27", "call", 149, 1)],
             entryCost=10.65, priorUnrealizedNet=-10.65),
         "2026-11-27", 150.49, edition_pm001_nov27(), CHAIN_NOV27,
         -191.00, 10.65, 4.15, -205.80),
    ]
    rows = []
    for p, session, close, ed, chain, gross, ecost, xcost, net in cases:
        pkt = {"session": session, "edition": ed, "spot": close, "close": close,
               "chain": chain, "openPositions": [p],
               "accounts": {"main": {"equity": 100000.0},
                            "B": {"equity": 100.0, "cash": 100.0,
                                  "benchHeld": True, "formOpen": True}}}
        ops = shadow_plan(pkt)
        settle = [o for o in ops if o.get("kind") == "settlement"
                  and o.get("positionId") == p["id"]]
        assert len(settle) == 1, f"no settle op for {p['id']}: {ops}"
        op = settle[0]
        ex_gross = D(str(op["grossPnl"]))
        ex_settle = D(str(op["settlement"]))
        ex_entry = D(str(op["entryCost"])) if op.get("entryCost") is not None else None
        ex_exit = D(str(op["exitCost"])) if op.get("exitCost") is not None else None
        ex_net = D(str(op["netPnl"])) if op.get("netPnl") is not None else None
        gross_match = abs(ex_gross - D(str(gross))) <= CENT
        costs_match = (ex_entry is not None and ex_exit is not None
                       and abs(ex_entry - D(str(ecost))) <= CENT
                       and abs(ex_exit - D(str(xcost))) <= CENT)
        net_match = (ex_net is not None
                     and abs(ex_net - D(str(net))) <= CENT)
        ledger_net_check = D(str(gross)) - D(str(ecost)) - D(str(xcost))
        if gross_match and costs_match and net_match:
            verdict = "MATCH"
        elif not gross_match:
            verdict = "RULE GAP"
        else:
            verdict = "RULE GAP"  # gross right, net/costs wrong: cost model
        rows.append({
            "item": p["id"], "session": session,
            "executorSettlement": float(ex_settle),
            "executorGross": float(ex_gross), "ledgerGross": gross,
            "grossVerdict": "MATCH" if gross_match else "DIFF",
            "executorEntryCost": None if ex_entry is None else float(ex_entry),
            "executorExitCost": None if ex_exit is None else float(ex_exit),
            "ledgerEntryCost": ecost, "ledgerExitCost": xcost,
            "costsVerdict": "MATCH" if costs_match else "DIFF",
            "executorNet": None if ex_net is None else float(ex_net),
            "ledgerNet": net, "ledgerNetArithmeticCheck": float(ledger_net_check),
            "netVerdict": "MATCH" if net_match else "RULE GAP",
            "verdict": verdict,
        })
    return rows


# ---------------------------------------------------------------- exercise B
def exercise_b(ops27):
    """Marks are now compared NET (D-1): executor unrealizedNet vs the
    ledger's recorded net unrealized, with the gross figures carried for
    the record. Equities are the executor's own equity operations — main
    AND Account B (D-1 added the B op) — against the recorded Nov 27 EOD
    equities $96,380.55 / $47.56. The packet is the with-proposals packet:
    the after-slate equity deducts the slate's entry costs, which exist
    only when the slate's proposals are supplied (D-3)."""
    rows = []
    mark_ops = {o["positionId"]: o for o in ops27 if o.get("kind") == "mark"}
    for pid, (mark, gross_unreal, ecost, net_unreal) in LEDGER_MARKS_NOV27.items():
        op = mark_ops.get(pid)
        if op is None:
            rows.append({"item": pid, "verdict": "RULE GAP",
                         "note": "executor produced no mark op"})
            continue
        ex_mark = D(str(op["mark"]))
        ex_gross = D(str(op["unrealizedGross"]))
        ex_net = D(str(op["unrealizedNet"]))
        ex_ecost = D(str(op["entryCost"]))
        mark_ok = abs(ex_mark - D(str(mark))) <= D("0.01")  # ledger rounds to cents
        gross_ok = abs(ex_gross - D(str(gross_unreal))) <= D("0.01")
        net_ok = abs(ex_net - D(str(net_unreal))) <= D("0.01")
        ecost_ok = abs(ex_ecost - D(str(ecost))) <= CENT
        rows.append({
            "item": pid, "executorMark": float(ex_mark), "ledgerMark": mark,
            "executorUnrealGross": float(ex_gross), "ledgerUnrealGross": gross_unreal,
            "executorUnrealNet": float(ex_net), "ledgerUnrealNet": net_unreal,
            "executorEntryCost": float(ex_ecost), "ledgerEntryCost": ecost,
            "verdict": "MATCH" if (mark_ok and gross_ok and net_ok and ecost_ok) else "DIFF",
            "note": "executor mark, gross and net unrealized all reproduce the ledger"
                    if (mark_ok and gross_ok and net_ok and ecost_ok) else "see fields"})
    # Ledger self-recomputation (arithmetic cross-check, unchanged from
    # the first run): equities recomputed from the ledger's own recorded
    # marks / realized / entry costs.
    realized_net = D("-314.45") + D("-205.80") + D("-205.80")
    open_net = sum(D(str(v[3])) for k, v in LEDGER_MARKS_NOV27.items()
                   if k.startswith("PT-"))
    eq_before = D("100000") + realized_net + open_net
    new_costs = D("15.20") + D("15.60") + D("4.80") + D("0.65") + D("0.65")
    eq_after = eq_before - new_costs
    b_eq = D("24.21") + D("19.00") + D("4.35")
    # Executor equity operations, selected by account (the fixed executor
    # emits one per account; the first run's executor emitted main only).
    eq_ops = {o["account"]: o for o in ops27 if o.get("kind") == "equity"}
    main_op = eq_ops.get("main")
    b_op = eq_ops.get("B")
    ex_main_before = D(str(main_op["equityBeforeSlate"])) if main_op else None
    ex_main_after = D(str(main_op["equity"])) if main_op else None
    ex_main_costs = D(str(main_op["newEntryCosts"])) if main_op else None
    ex_b_after = D(str(b_op["equity"])) if b_op else None
    ex_b_before = D(str(b_op["equityBeforeSlate"])) if b_op else None
    main_ok = (main_op is not None
               and abs(ex_main_before - D("96417.45")) <= CENT
               and abs(ex_main_after - D("96380.55")) <= CENT)
    b_ok = (b_op is not None and abs(ex_b_after - D("47.56")) <= CENT)
    equity = {
        "mainRecomputedBeforeSlate": float(eq_before), "mainRecordedBeforeSlate": 96417.45,
        "mainRecomputedAfterSlate": float(eq_after), "mainRecordedAfterSlate": 96380.55,
        "recomputationVerdict": "MATCH" if eq_after == D("96380.55") else "DIFF",
        "bRecomputed": float(b_eq), "bRecorded": 47.56,
        "bRecomputationVerdict": "MATCH" if b_eq == D("47.56") else "DIFF",
        "executorMainEquityBeforeSlate": None if ex_main_before is None else float(ex_main_before),
        "executorMainEquity": None if ex_main_after is None else float(ex_main_after),
        "executorMainNewEntryCosts": None if ex_main_costs is None else float(ex_main_costs),
        "executorMainWalkBasis": main_op.get("walkBasis") if main_op else None,
        "executorMainVerdict": "MATCH" if main_ok else "RULE GAP",
        "executorBEquityBeforeSlate": None if ex_b_before is None else float(ex_b_before),
        "executorBEquity": None if ex_b_after is None else float(ex_b_after),
        "executorBVerdict": "MATCH" if b_ok else "RULE GAP",
    }
    return rows, equity


# ---------------------------------------------------------------- exercise C
# Recorded Nov 27 slate: slot -> (action, structure, debit/share, qty,
# max risk $, entry cost $). HEDGE is executor-autonomous (Q5), not a
# proposal slot; INC is the overlay no-trade. Sources: ledger slate
# 2026-11-27 lines PT-2026-11-27-01..06.
RECORDED_NOV27_SLATE = {
    "DIR": ("entry", [["put", "145", 1], ["put", "135", -1]], 1.035, 4, 414.00, 15.20),
    "TWIN": ("entry", [["put", "150", 1], ["put", "140", -1]], 2.525, 2, 505.00, 15.60),
    "VOL": ("entry", [["put", "145", 1], ["call", "165", 1]], 1.475, 1, 147.50, 4.80),
    "HEDGE": ("entry", [["put", "140", 1]], 0.46, 1, 46.00, 0.65),
    "D1": ("entry", [["call", "150", 1]], 3.40, 1, 340.00, 0.65),
    "INC": ("no-trade", None, None, None, None, None),
}


def _slot_op(ops, slot):
    cands = [o for o in ops if o["slot"] == slot and o["account"] == "main"
             and o.get("kind") in ("entry", "no-trade", "exception")]
    return cands[0] if cands else None


def exercise_c(ops27, ops27_noprop):
    rows = []
    for slot, (action, structure, debit, contracts, risk, ecost) in RECORDED_NOV27_SLATE.items():
        op = _slot_op(ops27, slot)
        ex_desc = None
        if op is not None:
            ex_desc = {"action": op["action"], "kind": op.get("kind"),
                       "structure": op.get("structure"),
                       "expiry": op.get("expiry"), "debit": op.get("debit"),
                       "contracts": op.get("contracts"), "maxRisk": op.get("maxRisk"),
                       "premium": op.get("premium"),
                       "entryCost": op.get("entryCost"), "source": op.get("source"),
                       "crossed": op.get("crossed", False),
                       "crossedLegs": op.get("crossedLegs"),
                       "reason": op.get("reason")}
        match = False
        if op is not None and op["action"] == action:
            if action == "no-trade":
                match = True
            else:
                # HEDGE (autonomous, Q5) carries its $46 as `premium`, not
                # `maxRisk`; for a long put the two are the same dollars.
                # Proposal entries carry `maxRisk`. Either field counts.
                ex_risk = op.get("maxRisk")
                if ex_risk is None:
                    ex_risk = op.get("premium")
                if (op.get("structure") == structure
                        and abs(D(str(op.get("debit", 0))) - D(str(debit))) <= CENT
                        and op.get("contracts") == contracts
                        and ex_risk is not None
                        and abs(D(str(ex_risk)) - D(str(risk))) <= CENT
                        and abs(D(str(op.get("entryCost", 0))) - D(str(ecost))) <= CENT):
                    match = True
        # D1 carries the D-2 crossed-quote proof: mid 3.40 + crossed flag.
        if slot == "D1" and match:
            match = bool(op.get("crossed")) and abs(D(str(op["debit"])) - D("3.40")) <= CENT
        rows.append({"item": f"PT-2026-11-27 {slot}",
                     "recorded": {"action": action, "structure": structure,
                                  "debit": debit, "contracts": contracts,
                                  "maxRisk": risk, "entryCost": ecost,
                                  "expiry": "2026-11-30" if slot != "INC" else None},
                     "executor": ex_desc,
                     "verdict": "MATCH" if match else "RULE GAP"})
    # Without proposals (D-3 intended v1 behavior): the four proposal
    # slots must record a no-trade with reason "no proposal supplied".
    noprop = {}
    for slot in ("DIR", "TWIN", "VOL", "D1"):
        op = _slot_op(ops27_noprop, slot)
        noprop[slot] = {
            "action": op["action"] if op else None,
            "kind": op.get("kind") if op else None,
            "reason": op.get("reason") if op else None,
            "verdict": "MATCH" if (op is not None and op["action"] == "no-trade"
                                   and "no proposal supplied" in (op.get("reason") or ""))
                      else "DIFF"}
    aux = {
        "BH": [o["action"] for o in ops27 if o["slot"] == "BH" and o.get("kind") == "no-trade"],
        "B_BENCH": [o["action"] for o in ops27 if o["slot"] == "BENCH" and o.get("kind") == "no-trade"],
        "B_FORM": [o["action"] for o in ops27 if o["slot"] == "FORM" and o.get("kind") == "no-trade"],
        "T015_ops": [o["slot"] for o in ops27 if o["slot"].startswith("H2H")],
        "settlements": [o["positionId"] for o in ops27 if o.get("kind") == "settlement"],
        "earlyCloses": [o["positionId"] for o in ops27 if o.get("kind") == "exit"],
        "noProposalRun": noprop,
    }
    return rows, aux


def main():
    # Non-writing proof: shadow apply() against a temp dir writes nothing.
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        ex = dx.DeskExecutor(ledger_path=td / "l.md", journal_path=td / "j.jsonl",
                             outbox_path=td / "o.jsonl", shadow=True)
        res = ex.apply(ex.plan(packet_nov27(proposals=PROPOSALS_NOV27)))
        assert res["shadow"] and not list(td.iterdir()), "shadow apply wrote files"

    a = exercise_a()
    ops27 = shadow_plan(packet_nov27(proposals=PROPOSALS_NOV27))
    ops27_noprop = shadow_plan(packet_nov27())
    b_rows, b_equity = exercise_b(ops27)
    c_rows, c_aux = exercise_c(ops27, ops27_noprop)

    b_matches = (sum(1 for r in b_rows if r["verdict"] == "MATCH")
                 + (1 if b_equity["executorMainVerdict"] == "MATCH" else 0)
                 + (1 if b_equity["executorBVerdict"] == "MATCH" else 0))
    b_rule_gaps = ((len(b_rows) - sum(1 for r in b_rows if r["verdict"] == "MATCH"))
                   + (0 if b_equity["executorMainVerdict"] == "MATCH" else 1)
                   + (0 if b_equity["executorBVerdict"] == "MATCH" else 1))
    tally = {
        "ruleVersion": dx.RULE_VERSION,
        "A": {"items": len(a),
              "grossMatches": sum(1 for r in a if r["grossVerdict"] == "MATCH"),
              "matches": sum(1 for r in a if r["verdict"] == "MATCH"),
              "inputGaps": 0,
              "ruleGaps": sum(1 for r in a if r["verdict"] == "RULE GAP"),
              "nov26ClosesVerified": "none (ledger Run 2026-11-26: 'No closes tonight.')"},
        "B": {"markItems": len(b_rows),
              "matches": b_matches, "inputGaps": 0, "ruleGaps": b_rule_gaps,
              "notReconstructible": []},
        "C": {"items": len(c_rows),
              "matches": sum(1 for r in c_rows if r["verdict"] == "MATCH"),
              "inputGaps": 0,
              "ruleGaps": sum(1 for r in c_rows if r["verdict"] == "RULE GAP"),
              "noProposalSlotsVerified": sum(
                  1 for v in c_aux["noProposalRun"].values() if v["verdict"] == "MATCH"),
              "aux": c_aux},
    }
    tally["totals"] = {
        "matches": tally["A"]["matches"] + tally["B"]["matches"] + tally["C"]["matches"],
        "inputGaps": 0,
        "ruleGaps": tally["A"]["ruleGaps"] + tally["B"]["ruleGaps"] + tally["C"]["ruleGaps"],
        "note": "Exercise A is tallied on the net-P&L basis the task specifies "
                "(gross also reported per item). Exercise B matches = 15 net marks "
                "+ 2 executor equity operations (main + Account B). Exercise C "
                "matches/rule gaps cover the six recorded Nov 27 slate operations "
                "in the with-proposals run; the without-proposals run's four "
                "'no proposal supplied' no-trades are verified separately as "
                "intended D-3 behavior, not counted as gaps."}
    out = {"tally": tally, "exerciseA": a, "exerciseB": b_rows,
           "exerciseBEquity": b_equity, "exerciseC": c_rows}
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
