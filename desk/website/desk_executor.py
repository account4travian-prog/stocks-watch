#!/usr/bin/env python3
"""Paper-desk executor v1 — Release 1B operating contract implementation.

Deterministic, offline executor for the NVDA paper desk (playbook v1.0).
Input is ONE frozen packet JSON; the executor NEVER fetches live data.

Dispositions implemented (contract 1B-OPERATING-CONTRACT.md, appendix + §7):
  Q1-Q8 (2026-11-28) and the shadow-gate dispositions D-1..D-4:
  D-1 cost model applied in settlements, marks (net), entries and the
      equity walk (both accounts); D-2 crossed legs are priceable at mid
      with a $0.00 half-spread and are flagged on the operation record;
  D-3 DIR/TWIN/VOL/D1 are proposal-driven (validated mechanically, never
      selected autonomously); D-4 horizon entries use the nearest listed
      expiry on or after the horizon's target session close, with the
      D-4 CLARIFICATION (contract section 7, final bullet): the expiry
      must be strictly after the session date; if no listed expiry is
      after the session date the slot is a recorded exception — the
      session-day expiry is never used.

Packet schema (all inputs frozen by the caller):
  {
    "session": "2026-11-28",                      # desk-run session date
    "edition": { ...forecast-book edition object...,
                 "desk": {"overlay": "SEVERE"|"MODERATE"|"CLEAR",
                          "ev": {"1d": -0.007, "1w": -0.009},
                          "impliedMovePct1w": 13.2} },   # optional desk block
    "spot": 150.49, "close": 150.49,
    "chain": {"NVDA": {"expiries": {"2026-11-30": [
        {"strike": 145, "type": "put", "bid": 1.20, "ask": 1.25}, ...]}}},
    "t015Chains": {"MDB": {...same chain shape..., "spot": 300.0,
                           "impliedMovePct": 17.2, "expiry": "2026-12-04"}},
    "t015ClosedPositions": [ ...already-closed H2H position dicts, same
                           shape as openPositions; read ONLY on T-015
                           expiry runs (Dec 4 / Dec 18) to record the
                           hold-to-expiry hypotheticals... ],
    "openPositions": [ {position dicts, see below} ],
    "proposals": [ {proposal dicts, see below} ],       # D-3, optional
    "accounts": {"main": {"equity": 100000.0, "cash": ...},
                 "B": {"equity": 100.0, "cash": 75.0,
                       "benchHeld": false, "formOpen": false}},
    "calendar": "path/to/us-equity-sessions.json"   # optional, informational
  }

openPositions format (one dict per open position):
  {
    "id": "PT-2026-11-24-02",          # ledger position ID
    "account": "main" | "B",           # default "main"
    "slot": "DIR",                     # originating slot (BH/DIR/.../BENCH/FORM)
    "kind": "option" | "stock",
    "expiry": "2026-11-30",            # option expiry; stock uses a far date
    "contracts": 4,                    # option contracts (1 for stock)
    "debit": 227.0,                    # PER-CONTRACT dollar debit:
                                       # entry mid x 100. Total debit paid
                                       # = debit x contracts. (Stock: omit
                                       # or 0; use shares/entryPrice.)
    "legs": [{"expiry": "2026-11-30", "type": "put"|"call",
              "strike": 150, "sign": 1|-1}, ...],   # [] for stock
    "entryCost": 49.0,                 # optional: TOTAL $ entry costs
                                       # recorded at entry (all legs, all
                                       # contracts). Used for net marks,
                                       # settlement nets and the equity
                                       # walk. If absent: stock positions
                                       # use the stock cost rule; options
                                       # default to $0 (the recorded cost
                                       # is an input snapshot, contract
                                       # section 1 rule 2).
    "exitCost": 18.45,                 # optional: TOTAL $ exit costs for a
                                       # settling position. If absent, exit
                                       # costs are computed from the frozen
                                       # chain's final quote per leg.
    "priorUnrealizedNet": 459.0,       # optional: net unrealized P&L at the
                                       # prior end-of-day mark. The main
                                       # equity walk is prior equity + the
                                       # day's change in net unrealized /
                                       # realized net; supply this for an
                                       # exact walk. If absent, the entry-
                                       # time baseline (-entryCost) is used.
    "shares": 100, "entryPrice": 155.38,   # stock positions only
    "maxGain": 773.0,                  # optional, PER CONTRACT max gain $
                                       # (close-observed exit rules 16/17)
    "shortPremium": false,             # optional, rule 16 applies
    "daysToExpiry": 3                  # optional, rule 17 applies
  }

proposals format (D-3; DIR/TWIN/VOL/D1 only):
  "proposals": [
    {"slot": "DIR", "expiry": "2026-11-30", "qty": 4,
     "legs": [{"strike": 145, "type": "put", "qty": 1},
              {"strike": 135, "type": "put", "qty": -1}]}, ...]
  - "slot": one of DIR / TWIN / VOL / D1.
  - "expiry": listed expiry for every leg; validated against D-4.
  - "legs[].qty": SIGNED relative quantity per structure unit
    (+1 = long one contract per unit, -1 = short one per unit; other
    magnitudes are ratio legs).
  - "qty": number of structure units (contracts multiplier), default 1.
  A dict form {"DIR": {...}, ...} is also accepted. The executor validates
  each proposal (defined-risk only, playbook cap for the slot, legs
  priceable per D-2, expiry per D-4) and executes it mechanically with
  costs, or records an exception. A slot with no proposal is a recorded
  no-trade ("no proposal supplied"); there is NO autonomous fallback.

Chain leg bid/ask may be the string "--" (Nasdaq placeholder) or null:
such a leg is unpriceable. A leg with bid > ask is crossed: PRICEABLE at
mid under D-2, its cost uses a $0.00 half-spread, and the operation
record flags the leg in "crossedLegs".

Operations are deterministic: same frozen packet -> same operation IDs and
byte-identical operation lists. Apply order per contract section 2:
(a) append-only journal (JSONL), (b) canonical records (ledger appends in
the existing format; book updates only through forecast_book.py functions
when a book path is configured), (c) outbox entry for publication.
Re-applying an operation ID is a detected no-op (journal lookup).

CLI:
  desk_executor.py plan  packet.json [--shadow]
  desk_executor.py apply packet.json --ledger L --journal J --outbox O [--book B]
  desk_executor.py publish --outbox O --ledger L [--book B] [--api-base URL]
Import interface (used by the shadow harness):
  DeskExecutor(ledger_path, journal_path, outbox_path, book_path=None,
               shadow=False); .plan(packet) -> [op,...]; .apply(ops);
  .build_payload(); .drain_outbox(); module fns plan_operations(packet),
  build_forecast_rows(edition_like), operation_id(...).
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import urllib.request
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

RULE_VERSION = "playbook-v1.0+contract-2026-11-28-d1d4-f3"
FEE_PER_LEG = Decimal("0.65")
START_EQUITY_MAIN = Decimal("100000")
BENCH_DOLLARS_B = Decimal("25.00")  # Q8 disposition
CENT = Decimal("0.01")

# Playbook risk caps per proposal slot (D-3: caps are caps, never targets).
CAPS = {"DIR": Decimal("0.01"), "TWIN": Decimal("0.01"),
        "VOL": Decimal("0.0075"), "D1": Decimal("0.005")}
PROPOSAL_SLOTS = ("DIR", "TWIN", "VOL", "D1")
SLOT_HORIZON = {"DIR": "1w", "TWIN": "1w", "VOL": "1w", "D1": "1d"}

T015_SLATE = {  # frozen protocol: entry session -> (symbol, expiry)
    "2026-12-01": [("MDB", "2026-12-04")],
    "2026-12-02": [("CRM", "2026-12-04"), ("RY", "2026-12-18")],
}
# Frozen protocol §Exit: both families on a name CLOSE at the first desk
# run after its print (MDB print Dec 1 after close -> Dec 2 run; CRM
# print Dec 2 after close and RY print Dec 3 before open -> Dec 3 run).
T015_CLOSE_RUNS = {"2026-12-02": ("MDB",), "2026-12-03": ("CRM", "RY")}
# Frozen protocol §Exit: hold-to-expiry hypotheticals are computed at
# each name's expiry run, for comparison only.
T015_EXPIRY_RUNS = {"2026-12-04": ("MDB", "CRM"), "2026-12-18": ("RY",)}
# Appendix A G3 portfolio cap: planned sum of per-position max risks
# <= $3,000 target; hard ceiling $4,500 — staging that would exceed the
# hard ceiling records the excess family excluded-for-cap.
T015_TARGET_CAP = Decimal("3000")
T015_HARD_CAP = Decimal("4500")
_H2H_ID = re.compile(r"^H2H-\d{4}-\d{2}-\d{2}-([A-Z]+)-[LS]$")


# ---------------------------------------------------------------- helpers
def _d(v):
    return Decimal(str(v))


def _cents(v):
    return _d(v).quantize(CENT, rounding=ROUND_HALF_UP)


def frozen_hash(packet):
    blob = json.dumps(packet, sort_keys=True, allow_nan=False).encode()
    return hashlib.sha256(blob).hexdigest()


def operation_id(session, account, slot, action, structure_key):
    raw = f"{session}|{account}|{slot}|{action}|{structure_key}"
    return "OP-" + hashlib.sha256(raw.encode()).hexdigest()[:20]


def _quote_numbers(leg):
    """(bid, ask) as Decimals, or None if either is missing/'--'/non-numeric."""
    if leg is None:
        return None
    bid, ask = leg.get("bid"), leg.get("ask")
    if bid in (None, "--", "") or ask in (None, "--", ""):
        return None
    try:
        return _d(bid), _d(ask)
    except Exception:
        return None


def is_crossed(leg):
    """D-2: a leg with bid > ask (both present) is crossed."""
    nums = _quote_numbers(leg)
    return bool(nums and nums[0] > nums[1])


def leg_defect(leg):
    """Return a defect string if the leg is unpriceable, else None.

    D-2 (amending Q7): crossed legs (bid > ask, both present) are
    priceable at mid and are NOT a defect. Missing/'--'/non-numeric
    quotes and non-positive asks remain unpriceable.
    """
    if leg is None:
        return "missing leg in frozen chain"
    bid, ask = leg.get("bid"), leg.get("ask")
    if bid in (None, "--", "") or ask in (None, "--", ""):
        return f"leg {leg.get('strike')}{leg.get('type')} carries '--'/missing quote"
    nums = _quote_numbers(leg)
    if nums is None:
        return f"leg {leg.get('strike')}{leg.get('type')} quote not numeric"
    if nums[1] <= 0:
        return f"leg {leg.get('strike')}{leg.get('type')} has non-positive ask"
    return None


def crossed_info(legs):
    """Operation-record flag entries for every crossed leg (D-2)."""
    out = []
    for leg in legs:
        if leg is not None and is_crossed(leg):
            out.append({"strike": str(leg.get("strike")), "type": leg.get("type"),
                        "bid": float(_d(leg["bid"])), "ask": float(_d(leg["ask"]))})
    return out


def mid(leg):
    return (_d(leg["bid"]) + _d(leg["ask"])) / 2


def leg_cost(leg, contracts=1):
    """Desk cost model per leg per contract: half quoted spread + $0.65.

    D-2: for a crossed leg the half-spread is $0.00 (floored, never
    negative); the $0.65 fee still applies.
    """
    spread = _d(leg["ask"]) - _d(leg["bid"])
    half = spread / 2 if spread > 0 else Decimal(0)
    return (half * 100 + FEE_PER_LEG) * contracts


def stock_cost(shares, price):
    """Stock cost rule: half-spread (~$0.02/sh) + 0.02% impact."""
    sh, px = _d(shares), _d(price)
    return Decimal("0.02") * sh + Decimal("0.0002") * sh * px


def chain_index(chain, symbol="NVDA"):
    """{(expiry, type, strike): leg} from the frozen chain snapshot.

    Duplicate (expiry, type, strike) legs raise loudly — last-wins
    overwriting silently repriced positions upstream of the executor
    (audit 2026-11-29 T3-F9 item 5)."""
    out = {}
    book = (chain or {}).get(symbol, {})
    for expiry, legs in sorted(book.get("expiries", {}).items()):
        for leg in legs:
            key = (expiry, leg["type"], _d(leg["strike"]))
            if key in out:
                raise ValueError(
                    f"duplicate chain leg {key} for {symbol} in frozen "
                    f"chain — refusing to overwrite silently (T3-F9)")
            out[key] = dict(leg, expiry=expiry)
    return out


def strikes_for(idx, expiry, typ):
    return sorted(k for (e, t, k) in idx if e == expiry and t == typ)


def nearest_strike(strikes, target):
    if not strikes:
        return None
    return min(strikes, key=lambda s: (abs(s - target), s))


def edition_ev(edition, horizon):
    desk = edition.get("desk", {})
    ev = (desk.get("ev") or {}).get(horizon)
    if ev is not None:
        return _d(ev)
    leg = edition["horizons"][horizon]
    probs = [_d(p) for p in leg["probabilities"]]
    if len(probs) != 5:
        # Packet editions bypass forecast_book.validate, so a malformed
        # probability vector reached this zip and truncated silently,
        # mispricing EV (audit 2026-11-29 T3-F9 item 3). Loud, never
        # a silent truncation.
        raise ValueError(
            f"edition {edition.get('id')} horizon {horizon}: "
            f"probabilities count {len(probs)} != 5 — EV computation "
            f"refused rather than silently truncated (T3-F9)")
    cuts = [_d(c) for c in leg["cutsPct"]]
    # Representative return per bucket: midpoints; tails extended by the
    # adjacent bucket width (deterministic convention, recorded here).
    reps = [cuts[0] - (cuts[1] - cuts[0]) / 2,
            (cuts[0] + cuts[1]) / 2, (cuts[1] + cuts[2]) / 2,
            (cuts[2] + cuts[3]) / 2, cuts[3] + (cuts[3] - cuts[2]) / 2]
    return sum(p * r for p, r in zip(probs, reps)) / 100


def required_expiry(idx, edition, horizon, session=None):
    """D-4 as CLARIFIED (contract section 7, final bullet): a horizon
    entry's expiry must be strictly after the session date. Among listed
    expiries after the session date, pick the nearest on or after the
    horizon's target session close; if none is on/after the target, the
    latest listed expiry after the session date is used (the practiced
    Nov 27 1-week case: target Dec 4, chain listed Nov 30, desk used
    Nov 30). If NO listed expiry is after the session date, return None
    — the caller records an exception ("no expiry after the session
    date"); the session-day expiry is never used."""
    expiries = sorted({e for (e, _, _) in idx})
    if not expiries:
        return None
    if session:
        after = [e for e in expiries if e > session]
        if not after:
            return None
    else:
        after = expiries
    leg = (edition.get("horizons") or {}).get(horizon) or {}
    target = str(leg.get("targetClose", ""))[:10]
    if target:
        on_or_after = [e for e in after if e >= target]
        if on_or_after:
            return on_or_after[0]
    return after[-1]


def position_entry_cost(pos):
    """Total $ entry costs for an open position (D-1 resolution order:
    recorded entryCost input wins; stock falls back to the stock cost
    rule; options without a recorded cost default to $0)."""
    for key in ("entryCost", "entryCosts"):
        if pos.get(key) is not None:
            return _d(pos[key])
    if pos.get("kind") == "stock":
        return stock_cost(pos.get("shares", 100), pos.get("entryPrice", 0))
    return Decimal(0)


def position_prior_net(pos, entry_cost):
    """Net unrealized at the prior EOD mark (equity-walk baseline)."""
    if pos.get("priorUnrealizedNet") is not None:
        return _d(pos["priorUnrealizedNet"])
    return -entry_cost  # entry-time baseline: marked at entry, net of costs


def _prior_mark_value(pos, entry_cost, prior_net):
    """The position's prior EOD mark value, reconstructed from its
    carried inputs (mark = prior net unrealized + entry costs + entry
    basis). A mark-blocked position contributes this carried value to
    the cash-basis equity walk, exactly as the delta-basis walk
    carries it implicitly by leaving prior equity untouched — before
    the T3-F9 item 8 fix the position vanished from the cash-basis
    walk and its value silently dropped out of equity."""
    if pos.get("kind") == "stock":
        basis = _d(pos.get("entryPrice", 0)) * _d(pos.get("shares", 100))
    elif _is_h2h_position(pos):
        basis = _h2h_basis(pos) * int(pos.get("contracts", 1))
    else:
        basis = _d(pos.get("debit", 0)) * int(pos.get("contracts", 1))
    return prior_net + entry_cost + basis


# ---------------------------------------------------------------- ops
def make_op(packet, account, slot, action, structure_key, **fields):
    op = {"opId": operation_id(packet["session"], account, slot, action, structure_key),
          "session": packet["session"], "account": account, "slot": slot,
          "action": action, "structureKey": structure_key,
          "ruleVersion": RULE_VERSION, "inputHash": frozen_hash(packet)}
    op.update(fields)
    return op


def no_trade(packet, account, slot, reason, structure_key="none"):
    return make_op(packet, account, slot, "no-trade", structure_key,
                   reason=reason, kind="no-trade")


def exception_op(packet, account, slot, structure_key, reason, **fields):
    return make_op(packet, account, slot, "exception", structure_key,
                   kind="exception", reason=reason, **fields)


# ---------------------------------------------------------------- planner
def plan_operations(packet):
    session = packet["session"]
    # Session gate (audit 2026-11-29 T3-F7, owner fix-all order): a
    # packet whose calendar declares a non-session is refused at
    # intake with a single recorded exception — the 2026-11-28 packet
    # was a Saturday (calendar.isSession false) yet the executor
    # entered a duplicate slate because the calendar was never read.
    # A packet with NO calendar dict (older packets/tests) keeps the
    # previous behavior.
    calendar = packet.get("calendar")
    if isinstance(calendar, dict) and calendar.get("isSession") is False:
        return [make_op(
            packet, "main", "INTAKE", "no-session", session,
            kind="exception",
            reason=f"packet calendar declares {session} is not a "
                   f"trading session (isSession: false) — intake "
                   f"refused, no operations planned (T3-F7 session gate)")]
    edition = packet["edition"]
    spot = _d(packet.get("spot", edition["spot"]))
    close = _d(packet.get("close", spot))
    desk = edition.get("desk", {})
    # Exact whole-value classification (audit T3-F9 item 4): the old
    # substring match classified "NOT SEVERE" as SEVERE. The values in
    # use are exactly SEVERE / MODERATE / CLEAR (retained packets).
    raw_overlay = str(desk.get("overlay", "CLEAR")).strip().upper()
    overlay = raw_overlay if raw_overlay in ("SEVERE", "MODERATE") else "CLEAR"
    accounts = packet.get("accounts", {})
    main_eq = _d(accounts.get("main", {}).get("equity", START_EQUITY_MAIN))
    idx = chain_index(packet.get("chain", {}), "NVDA")
    expiries = sorted({e for (e, _, _) in idx})
    ops = []

    # Per-account equity-walk accumulators (D-1).
    walk = {a: {"delta": Decimal(0), "open_mark": Decimal(0),
                "settled_proceeds": Decimal(0), "settled_net": Decimal(0),
                "stock_mark": Decimal(0), "option_mark": Decimal(0)}
            for a in ("main", "B")}
    new_entry_costs = {"main": Decimal(0), "B": Decimal(0)}

    def note_entry_cost(op):
        if op.get("kind") == "entry" and op.get("entryCost") is not None:
            new_entry_costs[op["account"]] += _d(op["entryCost"])
        elif op.get("kind") == "entry" and op.get("cost") is not None:
            new_entry_costs[op["account"]] += _d(op["cost"])

    # ---- settlements + exit-rule closes + marks for open positions
    open_positions = packet.get("openPositions", [])
    # T-015 H2H positions are partitioned OUT of the generic loop: it
    # prices everything from the NVDA chain/close, which would misprice
    # (or mark-block) positions on MDB/CRM/RY. They are handled by
    # _t015_position_ops against each name's own chain (audit C-3).
    h2h_positions = [p for p in open_positions if _is_h2h_position(p)]
    for pos in sorted(h2h_positions, key=lambda p: p["id"]):
        ops.extend(_t015_position_ops(packet, pos, walk))
    open_h2h_risk = sum((_h2h_max_risk(p) for p in h2h_positions),
                        Decimal(0))
    for pos in sorted((p for p in open_positions
                       if not _is_h2h_position(p)), key=lambda p: p["id"]):
        acct = pos.get("account", "main")
        w = walk.setdefault(acct, {"delta": Decimal(0), "open_mark": Decimal(0),
                                    "settled_proceeds": Decimal(0),
                                    "settled_net": Decimal(0),
                                    "stock_mark": Decimal(0),
                                    "option_mark": Decimal(0)})
        legs = []
        defect = None
        for lg in pos["legs"]:
            found = idx.get((lg["expiry"], lg["type"], _d(lg["strike"])))
            if found is None and lg["expiry"] != session and pos["expiry"] > session:
                defect = f"leg {lg['strike']}{lg['type']} absent from frozen chain"
                break
            legs.append(found)
        contracts = int(pos.get("contracts", 1))
        entry_cost = position_entry_cost(pos)
        prior_net = position_prior_net(pos, entry_cost)
        crossed = crossed_info([l for l in legs if l is not None])
        if pos["expiry"] <= session:  # settlement at intrinsic vs close
            if pos["kind"] != "stock" and pos.get("exitCost") is None:
                # Exit costs are computed from the frozen chain's final
                # quote per leg (D-1). A missing or defective final quote
                # must BLOCK the settlement as a recorded exception —
                # never settle with the missing legs' costs silently
                # counted as $0 (audit 2026-11-29 T3-F1: a settlement
                # whose final quote was absent from the chain booked
                # exitCost $0.00 and overstated net P&L by the full
                # exit cost).
                bad = None
                for found, lg in zip(legs, pos["legs"]):
                    if found is None:
                        bad = (f"final quote for leg {lg['strike']}{lg['type']} "
                               f"absent from frozen chain — settlement blocked, "
                               f"exit costs unpriceable (D-1)")
                        break
                    bad = leg_defect(found)
                    if bad:
                        bad = (f"final quote unpriceable: {bad} — settlement "
                               f"blocked, exit costs unpriceable (D-1)")
                        break
                if bad:
                    ops.append(make_op(packet, acct, pos["slot"], "settle-blocked",
                                       pos["id"], kind="exception",
                                       positionId=pos["id"], reason=bad))
                    continue
            if pos["kind"] == "stock":
                shares = Decimal(pos.get("shares", 100))
                settle = close * shares
                gross = settle - _d(pos.get("entryPrice", spot)) * shares
                exit_cost = stock_cost(shares, close)
            else:
                settle = sum(
                    (max(close - _d(lg["strike"]), Decimal(0)) if lg["type"] == "call"
                     else max(_d(lg["strike"]) - close, Decimal(0))) * int(lg["sign"])
                    for lg in pos["legs"]) * 100 * contracts
                gross = settle - _d(pos["debit"]) * contracts
                if pos.get("exitCost") is not None:
                    exit_cost = _d(pos["exitCost"])
                else:  # exit costs from the final quote per leg (D-1)
                    exit_cost = sum(
                        (leg_cost(found, contracts * abs(int(lg["sign"])))
                         for found, lg in zip(legs, pos["legs"]) if found is not None),
                        Decimal(0))
            net = gross - entry_cost - exit_cost
            fields = dict(kind="settlement", positionId=pos["id"],
                          settlement=float(settle), grossPnl=float(gross),
                          entryCost=float(entry_cost), exitCost=float(exit_cost),
                          costs=float(entry_cost + exit_cost), netPnl=float(net),
                          net=float(net),
                          note="expiry settlement at intrinsic vs close (close-observed); "
                               "net of entry+exit costs (D-1)")
            if crossed:
                fields["crossedLegs"] = crossed
                fields["crossed"] = True
            ops.append(make_op(packet, acct, pos["slot"], "settle", pos["id"], **fields))
            w["delta"] += net - prior_net
            w["settled_proceeds"] += settle - exit_cost
            w["settled_net"] += net
            continue
        if defect:
            ops.append(make_op(packet, acct, pos["slot"], "mark-blocked", pos["id"],
                               kind="exception", positionId=pos["id"], reason=defect))
            # T3-F9 item 8: the blocked position's carried prior value
            # still belongs in the cash-basis walk (the delta-basis
            # walk carries it via unchanged prior equity).
            w["open_mark"] += _prior_mark_value(pos, entry_cost, prior_net)
            continue
        if pos["kind"] == "stock":
            mark = close * Decimal(pos.get("shares", 100))
            unreal_gross = mark - _d(pos.get("entryPrice", spot)) * Decimal(pos.get("shares", 100))
        else:
            bad = next((leg_defect(l) for l in legs if leg_defect(l)), None)
            if bad:
                ops.append(make_op(packet, acct, pos["slot"], "mark-blocked", pos["id"],
                                   kind="exception", positionId=pos["id"], reason=bad))
                w["open_mark"] += _prior_mark_value(pos, entry_cost, prior_net)
                continue
            mark = sum(mid(l) * int(lg["sign"]) for l, lg in zip(legs, pos["legs"])) * 100 * contracts
            unreal_gross = mark - _d(pos["debit"]) * contracts
        unreal_net = unreal_gross - entry_cost  # D-1: marks are net of entry costs
        # close-observed exit rules (contract lines 16/17; thresholds on
        # gross gain, as practiced in the ledger's early-close checks)
        closed = False
        if pos["kind"] not in ("stock",) and pos.get("maxGain") is not None:
            max_gain = _d(pos["maxGain"]) * contracts
            gain = mark - _d(pos["debit"]) * contracts
            days_left = pos.get("daysToExpiry", 99)
            reason = None
            if pos.get("shortPremium") and max_gain > 0 and gain >= Decimal("0.5") * max_gain:
                reason = "close-observed: >=50% of max profit at tonight's mark (rule 16)"
            elif max_gain > 0 and days_left <= 1 and gain >= Decimal("0.8") * max_gain:
                reason = "close-observed: >=80% of max gain with <=1 day left (rule 17)"
            if reason:
                exit_cost = sum(
                    (leg_cost(found, contracts * abs(int(lg["sign"])))
                     for found, lg in zip(legs, pos["legs"]) if found is not None),
                    Decimal(0))
                net = gain - entry_cost - exit_cost
                fields = dict(kind="exit", positionId=pos["id"], mark=float(mark),
                              grossPnl=float(gain), entryCost=float(entry_cost),
                              exitCost=float(exit_cost), costs=float(entry_cost + exit_cost),
                              netPnl=float(net), reason=reason)
                if crossed:
                    fields["crossedLegs"] = crossed
                    fields["crossed"] = True
                ops.append(make_op(packet, acct, pos["slot"], "close", pos["id"], **fields))
                w["delta"] += net - prior_net
                w["settled_proceeds"] += mark - exit_cost
                w["settled_net"] += net
                closed = True
        if not closed:
            fields = dict(kind="mark", positionId=pos["id"], mark=float(mark),
                          unrealized=float(unreal_net),
                          unrealizedGross=float(unreal_gross),
                          unrealizedNet=float(unreal_net),
                          entryCost=float(entry_cost))
            if crossed:
                fields["crossedLegs"] = crossed
                fields["crossed"] = True
            ops.append(make_op(packet, acct, pos["slot"], "mark", pos["id"], **fields))
            w["delta"] += unreal_net - prior_net
            w["open_mark"] += mark
            if pos["kind"] == "stock":
                w["stock_mark"] += mark
            else:
                w["option_mark"] += mark

    if not expiries:
        _equity_ops(packet, ops, walk, new_entry_costs, main_eq)
        for slot in ("DIR", "TWIN", "VOL", "HEDGE", "D1", "INC"):
            ops.append(no_trade(packet, "main", slot, "chain feed failed/empty: price nothing (rule 3)"))
        ops.append(no_trade(packet, "B", "FORM", "chain feed failed/empty: price nothing (rule 3)"))
        return _finish(packet, ops)

    expiry_1w = _expiry_for_target(idx, edition, "1w", expiries, session)
    leg1w = edition["horizons"]["1w"]
    ev1w = edition_ev(edition, "1w")

    # ---- BH benchmark (open once)
    bh_open = any(p["slot"] == "BH" for p in open_positions)
    if not bh_open and not accounts.get("main", {}).get("bhHeld"):
        bh_cost = stock_cost(100, close)  # stock cost rule (D-1)
        op = make_op(packet, "main", "BH", "entry", f"BH-{session}",
                     kind="entry", structure="LONG 100 shares",
                     price=float(close), cost=float(_cents(bh_cost)),
                     entryCost=float(_cents(bh_cost)),
                     note="benchmark opened once, perpetual control (rule 7)")
        ops.append(op)
        note_entry_cost(op)
    else:
        ops.append(no_trade(packet, "main", "BH", "benchmark already open — held, not re-bought"))

    # ---- DIR / TWIN / VOL / D1: proposal-driven (D-3)
    proposals = _normalize_proposals(packet.get("proposals"))
    for slot in PROPOSAL_SLOTS:
        op = _proposal_op(packet, idx, edition, slot, proposals.get(slot), main_eq)
        ops.append(op)
        note_entry_cost(op)

    # ---- HEDGE (Q5; behavior unchanged, costs + crossed per D-1/D-2)
    op = _hedge(packet, idx, expiry_1w, spot, overlay, main_eq)
    ops.append(op)
    note_entry_cost(op)

    # ---- INC (Q1: MODERATE and SEVERE block)
    if overlay in ("MODERATE", "SEVERE"):
        ops.append(no_trade(packet, "main", "INC",
                            f"risk overlay {overlay}: desk sells no premium (Q1 disposition)"))
    else:
        op = _inc(packet, idx, expiry_1w, spot, leg1w, main_eq)
        ops.append(op)
        note_entry_cost(op)

    # ---- Account B
    for op in _account_b(packet, idx, expiry_1w, spot, ev1w):
        ops.append(op)
        note_entry_cost(op)

    # ---- T-015 staging (protocol dates only; G3 cap counts the
    # max risk of H2H positions already open plus this run's staging)
    for op in _t015(packet, open_risk=open_h2h_risk):
        ops.append(op)
        note_entry_cost(op)

    # ---- T-015 hold-to-expiry hypotheticals (expiry runs only;
    # comparison only, never touch the walk or the recorded closes)
    ops.extend(_t015_hypothetical_ops(packet))

    # ---- equity marks (D-1): after the slate, so new entry costs deduct
    _equity_ops(packet, ops, walk, new_entry_costs, main_eq)

    return _finish(packet, ops)


def _equity_ops(packet, ops, walk, new_entry_costs, main_eq):
    """Equity operations for both accounts (D-1).

    Main walk: prior EOD equity + the day's change (each open position
    contributes net-unrealized-today minus its prior net unrealized; each
    settlement/close contributes its net P&L minus its prior net
    unrealized) = equity before today's slate; minus today's new entry
    costs = end-of-day equity. This reproduces the ledger walk exactly
    when positions carry priorUnrealizedNet and entryCost.

    Account B walk (ledger form): cash + Bench mark + Form marks (each
    mark rounded to cents as the ledger states them) + net settlement
    proceeds, minus today's new entry costs. The founding Bench is the
    $25.00 Q8 position; Form marks are net of their recorded entry costs
    in the walk's unrealized terms (cash already carries the debit and
    entry cost, so gross marks + cash is the ledger's own arithmetic).
    """
    accounts = packet.get("accounts", {})
    w = walk["main"]
    main_acct = accounts.get("main", {})
    if main_acct.get("cash") is not None:
        before = _d(main_acct["cash"]) + w["open_mark"] + w["settled_proceeds"]
        walk_basis = "cash + open marks + net settlement proceeds"
    else:
        before = main_eq + w["delta"]
        walk_basis = "prior equity + day's net-unrealized/realized changes"
    after = before - new_entry_costs["main"]
    ops.append(make_op(packet, "main", "EQUITY", "mark", packet["session"],
                       kind="equity", equity=float(_cents(after)),
                       equityBeforeSlate=float(_cents(before)),
                       priorEquity=float(main_eq),
                       realizedNetToday=float(w["settled_net"]),
                       newEntryCosts=float(new_entry_costs["main"]),
                       walkBasis=walk_basis,
                       note="equity marked once daily at the close (rule 2); "
                            "realized P&L net of costs booked, open entry costs "
                            "deducted (D-1)"))
    b_acct = accounts.get("B", {})
    wb = walk["B"]
    b_prior = _d(b_acct.get("equity", "100"))
    if b_acct.get("cash") is not None:
        b_before = (_d(b_acct["cash"])
                    + sum((_cents(m) for m in _b_mark_components(wb)), Decimal(0))
                    + wb["settled_proceeds"])
        b_basis = "cash + Bench/Form marks (cent-rounded) + net settlement proceeds"
    else:
        b_before = b_prior + wb["delta"]
        b_basis = "prior equity + day's net-unrealized/realized changes"
    b_after = b_before - new_entry_costs["B"]
    ops.append(make_op(packet, "B", "EQUITY", "mark", packet["session"],
                       kind="equity",
                       equity=float(_cents(b_after)),
                       equityBeforeSlate=float(_cents(b_before)),
                       priorEquity=float(b_prior),
                       cash=float(_d(b_acct["cash"])) if b_acct.get("cash") is not None else None,
                       benchMark=float(_cents(wb["stock_mark"])),
                       formMark=float(_cents(wb["option_mark"])),
                       benchDollars=float(BENCH_DOLLARS_B),
                       realizedNetToday=float(wb["settled_net"]),
                       newEntryCosts=float(new_entry_costs["B"]),
                       walkBasis=b_basis,
                       note="Account B equity: founding $25.00 Bench (Q8), Form "
                            "marks net of trade costs via cash, marked daily "
                            "with the main desk (rules 24-29; D-1)"))


def _b_mark_components(wb):
    # Ledger states each Account B mark rounded to cents before summing.
    comps = []
    if wb["stock_mark"]:
        comps.append(wb["stock_mark"])
    if wb["option_mark"]:
        comps.append(wb["option_mark"])
    return comps


def _finish(packet, ops):
    ops.append(make_op(packet, "main", "PUBLISH", "publish", packet["session"],
                       kind="publication",
                       note="durable outbox publication; reconcile vs /api/data (contract 2.3)"))
    # Deterministic order: by opId of the identity tuple (stable across runs).
    return sorted(ops, key=lambda o: (o["account"], o["slot"], o["action"], o["structureKey"]))


def _expiry_for_target(idx, edition, horizon, expiries, session=None):
    # D-4 clarified applies to every horizon entry, not only proposals:
    # the session-day expiry is never used (audit 2026-11-29 T3-F4 —
    # this helper previously returned the session-day expiry for the
    # autonomous HEDGE/INC/Account-B slots while required_expiry()
    # rejected the same expiry for proposal slots). Among listed
    # expiries strictly after the session date, keep the practiced
    # preference: the latest on or before the horizon's target close,
    # else the latest listed. None when nothing is listed after the
    # session date — callers record a no-trade.
    pool = [e for e in expiries if session is None or e > session]
    if not pool:
        return None
    leg = edition.get("horizons", {}).get(horizon)
    if leg:
        target_date = leg["targetClose"][:10]
        before = [e for e in pool if e <= target_date]
        if before:
            return before[-1]
    return pool[-1]


# ---------------------------------------------------------------- proposals (D-3)
def _normalize_proposals(raw):
    """Normalize the packet's proposals to {slot: proposal dict}."""
    out = {}
    if not raw:
        return out
    if isinstance(raw, dict):
        items = raw.items()
    else:
        items = ((p.get("slot"), p) for p in raw)
    for slot, prop in items:
        if slot and isinstance(prop, dict):
            out[str(slot).upper()] = prop
    return out


def _proposal_payoff(units, terminal):
    """Per-share payoff at terminal price. units: [(type, strike, qty)]."""
    total = Decimal(0)
    for typ, strike, qty in units:
        if typ == "call":
            total += qty * max(terminal - strike, Decimal(0))
        else:
            total += qty * max(strike - terminal, Decimal(0))
    return total


def _proposal_max_risk(units, debit_per_share):
    """Max loss per structure unit ($ per contract), or None if the
    structure is not defined-risk (unbounded loss). Payoff is piecewise
    linear, so the minimum P&L over S >= 0 occurs at S=0, at a strike,
    or is unbounded when the terminal call slope is negative."""
    call_slope = sum(q for typ, _, q in units if typ == "call")
    if call_slope < 0:
        return None
    points = {Decimal(0)} | {s for _, s, _ in units}
    min_pnl = min(_proposal_payoff(units, p) - debit_per_share for p in points)
    return max(-min_pnl, Decimal(0)) * 100


def _proposal_op(packet, idx, edition, slot, prop, equity):
    key_base = f"{slot}-{packet['session']}"
    if prop is None:
        return no_trade(packet, "main", slot, "no proposal supplied",
                        structure_key=f"{key_base}-none")
    horizon = SLOT_HORIZON[slot]
    expiry = prop.get("expiry")
    legs_in = prop.get("legs") or []
    qty = prop.get("qty", 1)
    struct_key = f"{key_base}-{expiry}-" + "-".join(
        f"{l.get('strike')}{str(l.get('type', ''))[:1].upper()}{l.get('qty')}"
        for l in legs_in) + f"x{qty}"

    def reject(reason, **kw):
        return exception_op(packet, "main", slot, struct_key, reason,
                            positionId=None, **kw)

    if not legs_in:
        return reject(f"proposal for {slot} carries no legs — rejected (D-3 validation)")
    try:
        qty = int(qty)
        if qty <= 0:
            raise ValueError
    except Exception:
        return reject(f"proposal for {slot} has non-positive qty {prop.get('qty')!r} — rejected (D-3 validation)")
    units = []
    found_legs = []
    for lg in legs_in:
        typ = str(lg.get("type", "")).lower()
        if typ not in ("call", "put"):
            return reject(f"proposal leg has invalid type {lg.get('type')!r} — rejected (D-3 validation)")
        try:
            strike = _d(lg["strike"])
            unit_qty = int(lg["qty"])
            if unit_qty == 0:
                raise ValueError
        except Exception:
            return reject(f"proposal leg {lg!r} has invalid strike/qty — rejected (D-3 validation)")
        found = idx.get((expiry, typ, strike)) if expiry else None
        if found is None:
            return reject(f"proposal leg {strike}{typ} not listed at expiry {expiry} "
                          f"in frozen chain — recorded exception (D-3/Q7)")
        bad = leg_defect(found)
        if bad:
            return reject(f"proposal leg unpriceable: {bad} — recorded exception (D-3/Q7)")
        units.append((typ, strike, unit_qty))
        found_legs.append(found)
    # D-4 expiry validation (clarified rule: expiry strictly after the
    # session date; no post-session expiry at all = recorded exception).
    required = required_expiry(idx, edition, horizon, packet["session"])
    target = str((edition.get("horizons") or {}).get(horizon, {})
                 .get("targetClose", ""))[:10]
    if required is None:
        return reject(f"D-4 expiry rule: no expiry after the session date "
                      f"{packet['session']} is listed for the {horizon} horizon "
                      f"(target session close {target}) — recorded exception; "
                      f"the session-day expiry is never used (D-4 clarified)")
    if expiry != required:
        return reject(f"D-4 expiry rule: proposal expiry {expiry} is not the nearest "
                      f"listed expiry on or after the {horizon} target session close "
                      f"{target} (required {required}) — rejected to exception queue")
    debit_per_share = sum(uq * mid(l) for (_, _, uq), l in zip(units, found_legs))
    max_risk_unit = _proposal_max_risk(units, debit_per_share)
    if max_risk_unit is None:
        return reject("proposal is not defined-risk: unbounded max loss "
                      "(short call exposure without cover) — rejected (D-3 validation)")
    max_risk = max_risk_unit * qty
    cap = CAPS[slot] * equity
    if max_risk > cap:
        return reject(f"proposal max risk ${max_risk} exceeds {slot} cap "
                      f"${cap} ({CAPS[slot]} of equity) — rejected to exception queue (D-3)",
                      maxRisk=float(max_risk), cap=float(cap))
    entry_cost = sum((leg_cost(l, qty * abs(uq))
                      for (_, _, uq), l in zip(units, found_legs)), Decimal(0))
    crossed = crossed_info(found_legs)
    fields = dict(kind="entry", source="proposal",
                  structure=[[t, str(s), q] for t, s, q in units],
                  expiry=expiry, contracts=qty,
                  debit=float(debit_per_share),
                  maxRisk=float(max_risk),
                  netMaxRisk=float(max_risk + entry_cost),
                  entryCost=float(entry_cost), costs=float(entry_cost),
                  note="agent-proposed structure, validated and executed "
                       "mechanically (D-3); costs per D-1")
    if debit_per_share < 0:
        fields["credit"] = float(-debit_per_share)
        fields["shortPremium"] = True
    if crossed:
        fields["crossedLegs"] = crossed
        fields["crossed"] = True
    return make_op(packet, "main", slot, "entry", struct_key, **fields)


# ---------------------------------------------------------------- retained slots
def _hedge(packet, idx, expiry, spot, overlay, equity):
    if overlay == "CLEAR":
        return no_trade(packet, "main", "HEDGE", "risk overlay clear — hedge slot rests (rule 11)")
    target = spot * Decimal("0.93")  # Q5 disposition
    s = nearest_strike(strikes_for(idx, expiry, "put"), target)
    leg = idx.get((expiry, "put", s)) if s is not None else None
    if leg is None:
        return no_trade(packet, "main", "HEDGE", "no listed put near 0.93x spot at 1-week expiry")
    bad = leg_defect(leg)
    if bad:
        return no_trade(packet, "main", "HEDGE", f"hedge leg defect: {bad}")
    premium = mid(leg) * 100
    if premium > Decimal("0.01") * equity:  # Q5: exception queue, not execution
        return make_op(packet, "main", "HEDGE", "exception", f"HEDGE-{packet['session']}-{s}P",
                       kind="exception", positionId=None,
                       reason=f"hedge premium {premium} exceeds 1% of equity — exception queue (Q5)",
                       premium=float(premium))
    entry_cost = leg_cost(leg, 1)
    fields = dict(kind="entry", structure=[["put", str(s), 1]], expiry=expiry,
                  debit=float(mid(leg)), contracts=1, premium=float(premium),
                  entryCost=float(entry_cost), costs=float(entry_cost),
                  note="protective put, strike nearest 0.93x spot (Q5); premium recorded, no cap in playbook")
    crossed = crossed_info([leg])
    if crossed:
        fields["crossedLegs"] = crossed
        fields["crossed"] = True
    return make_op(packet, "main", "HEDGE", "entry", f"HEDGE-{packet['session']}-{s}P", **fields)


def _inc(packet, idx, expiry, spot, leg1w, equity):
    target = _d(leg1w["band80"][0])
    s = nearest_strike(strikes_for(idx, expiry, "put"), target)
    leg = idx.get((expiry, "put", s)) if s is not None else None
    if leg is None or leg_defect(leg):
        return no_trade(packet, "main", "INC", f"income leg defect: {leg_defect(leg) if leg else 'no strike at favored level'}")
    credit = mid(leg)
    entry_cost = leg_cost(leg, 1)
    fields = dict(kind="entry", structure=[["put", str(s), -1]], expiry=expiry,
                  credit=float(credit), contracts=1, shortPremium=True,
                  cashSecured=float(s * 100),
                  entryCost=float(entry_cost), costs=float(entry_cost),
                  note="cash-secured put at formulation-favored level; overlay below MODERATE")
    crossed = crossed_info([leg])
    if crossed:
        fields["crossedLegs"] = crossed
        fields["crossed"] = True
    return make_op(packet, "main", "INC", "entry", f"INC-{packet['session']}-{s}P", **fields)


def _account_b(packet, idx, expiry, spot, ev1w):
    ops = []
    acct = packet.get("accounts", {}).get("B", {})
    equity = _d(acct.get("equity", "100"))
    cash = _d(acct.get("cash", acct.get("equity", "100")))
    if not acct.get("benchHeld"):
        shares = (BENCH_DOLLARS_B / spot).quantize(Decimal("0.0001"))
        ops.append(make_op(packet, "B", "BENCH", "entry", f"BENCH-{packet['session']}",
                           kind="entry", structure=f"LONG {shares} shares",
                           dollars=float(BENCH_DOLLARS_B), shares=float(shares),
                           price=float(spot), cost=0.0, entryCost=0.0,
                           note="founding Bench $25.00 (Q8 disposition PB-2026-11-24-01)"))
        cash -= BENCH_DOLLARS_B
    else:
        ops.append(no_trade(packet, "B", "BENCH", "Bench already held — no churn (rule 24)"))
    if acct.get("formOpen"):
        ops.append(no_trade(packet, "B", "FORM", "Form slot occupied — cash stays a position"))
        return ops
    typ = "put" if ev1w < 0 else "call"
    s = nearest_strike(strikes_for(idx, expiry, typ), spot)
    leg = idx.get((expiry, typ, s)) if s is not None else None
    if leg is None or leg_defect(leg):
        ops.append(no_trade(packet, "B", "FORM", f"Form leg defect: {leg_defect(leg) if leg else 'no strike'}"))
        return ops
    # Gate via check_form.py's rule, imported (playbook Account B pre-entry check).
    # T3-F9 item 1: a machinery failure (module moved/renamed, call
    # raising anything other than check_form's own ValueError) must be
    # recorded as a machinery EXCEPTION — never as a "check_form
    # invalid inputs" no-trade, which masquerades as a market decision.
    # check_form's genuine invalid-input signal is ValueError (its
    # documented validation raises); only that keeps the no-trade.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research"))
    try:
        from check_form import check_form
    except Exception as exc:
        ops.append(exception_op(
            packet, "B", "FORM", f"FORM-{packet['session']}-machinery",
            f"check_form machinery failure (import): {exc!r} — the "
            f"Account B gate itself is broken; recorded as an "
            f"exception, not a market no-trade (T3-F9)"))
        return ops
    finally:
        sys.path.pop(0)
    try:
        result = check_form(equity, cash, _d(leg["bid"]), _d(leg["ask"]))
        eligible = bool(result["eligible"])
        all_in = float(result["allIn"])
    except ValueError as exc:  # genuine invalid inputs -> recorded no-trade, never a fill
        ops.append(no_trade(packet, "B", "FORM", f"check_form invalid inputs: {exc}"))
        return ops
    except Exception as exc:
        ops.append(exception_op(
            packet, "B", "FORM", f"FORM-{packet['session']}-machinery",
            f"check_form machinery failure (call): {exc!r} — the "
            f"Account B gate itself is broken; recorded as an "
            f"exception, not a market no-trade (T3-F9)"))
        return ops
    if not eligible:
        ops.append(no_trade(packet, "B", "FORM",
                            f"check_form: single contract all-in {all_in} does not fit 70% equity / cash limits"))
        return ops
    entry_cost = leg_cost(leg, 1)
    fields = dict(kind="entry", structure=[[typ, str(s), 1]], expiry=expiry,
                  debit=float(mid(leg)), contracts=1, allIn=all_in,
                  entryCost=float(entry_cost), costs=float(entry_cost),
                  note="single long contract gated by check_form.py (rule 28)")
    crossed = crossed_info([leg])
    if crossed:
        fields["crossedLegs"] = crossed
        fields["crossed"] = True
    ops.append(make_op(packet, "B", "FORM", "entry", f"FORM-{packet['session']}-{s}{typ[0].upper()}", **fields))
    return ops


def _t015(packet, open_risk=Decimal(0)):
    ops = []
    session = packet["session"]
    # Appendix A G3: running planned max-risk sum for the study —
    # positions already open plus families staged in this run. A family
    # whose staging would exceed the $4,500 hard ceiling is recorded
    # excluded-for-cap instead of entered (never oversized/re-struck).
    cap_running = _d(open_risk)

    def stage(op):
        nonlocal cap_running
        risk = _d(op["maxRisk"])
        if cap_running + risk > T015_HARD_CAP:
            blocked = no_trade(
                packet, "main", op["slot"],
                f"T-015: excluded-for-cap — staging this family would take "
                f"the study's planned max-risk sum to "
                f"${cap_running + risk} over the $4,500 hard ceiling "
                f"(Appendix A G3); recorded excluded-for-cap, never "
                f"oversized or re-struck",
                structure_key=op["structureKey"])
            blocked["excludedForCap"] = True
            blocked["maxRisk"] = float(risk)
            blocked["capSumBefore"] = float(cap_running)
            blocked["capHardCeiling"] = float(T015_HARD_CAP)
            ops.append(blocked)
            return
        cap_running += risk
        op["capSumAfter"] = float(cap_running)
        if cap_running > T015_TARGET_CAP:
            # Planned cap ($3,000) exceeded but hard ceiling not hit:
            # G3's exclusion sentence names the hard ceiling, so the
            # family still stages — the breach of the planned sum is
            # recorded on the op, never silent.
            op["capPlannedExceeded"] = True
            op["capPlannedTarget"] = float(T015_TARGET_CAP)
        ops.append(op)
    for symbol, expiry in T015_SLATE.get(session, []):
        spec = (packet.get("t015Chains") or {}).get(symbol)
        fam_key = f"{session}-{symbol}"
        if not spec:
            for fam in ("L", "S"):
                ops.append(no_trade(packet, "main", f"H2H-{fam}",
                                    f"T-015 {symbol}: no frozen chain in packet — recorded no-trade, slate shrinks",
                                    structure_key=f"H2H-{fam_key}-{fam}"))
            continue
        spot = _d(spec["spot"])
        idx = chain_index({"X": spec}, "X")
        implied = _d(spec.get("impliedMovePct", "0")) / 100
        implied_estimated = False
        if implied == 0:
            cs = strikes_for(idx, expiry, "call")
            c = idx.get((expiry, "call", nearest_strike(cs, spot))) if cs else None
            p = idx.get((expiry, "put", nearest_strike(strikes_for(idx, expiry, "put"), spot))) if cs else None
            if c and p and not leg_defect(c) and not leg_defect(p):
                implied = (mid(c) + mid(p)) / spot
                # T3-F9 item 2: the ATM-straddle fallback moves both
                # families' anchor strikes — the estimate must be
                # visible on the recorded ops, never silent.
                implied_estimated = True
        lo = nearest_strike(strikes_for(idx, expiry, "put"), spot * (1 - implied))
        hi = nearest_strike(strikes_for(idx, expiry, "call"), spot * (1 + implied))
        lp = idx.get((expiry, "put", lo)) if lo else None
        lc = idx.get((expiry, "call", hi)) if hi else None
        bad = None
        if not lp or not lc:
            bad = "edge leg missing from frozen chain"
        else:
            bad = leg_defect(lp) or leg_defect(lc)
        if bad:
            for fam in ("L", "S"):
                ops.append(no_trade(packet, "main", f"H2H-{fam}",
                                    f"T-015 {symbol}: unusable chain — {bad}; recorded no-trade for both families",
                                    structure_key=f"H2H-{fam_key}-{fam}"))
            continue
        # H2H-LONG strangle, protocol sizing: step out once if debit > $500.
        debit = (mid(lp) + mid(lc)) * 100
        used_lo, used_hi = lo, hi
        used_lp, used_lc = lp, lc
        if debit > 500:
            puts = strikes_for(idx, expiry, "put")
            calls = strikes_for(idx, expiry, "call")
            lo2 = max([s for s in puts if s < lo], default=None)
            hi2 = min([s for s in calls if s > hi], default=None)
            lp2 = idx.get((expiry, "put", lo2)) if lo2 else None
            lc2 = idx.get((expiry, "call", hi2)) if hi2 else None
            if lp2 and lc2 and not leg_defect(lp2) and not leg_defect(lc2):
                debit2 = (mid(lp2) + mid(lc2)) * 100
                if debit2 <= 750:
                    debit, used_lo, used_hi = debit2, lo2, hi2
                    used_lp, used_lc = lp2, lc2
        if debit > 750:
            ops.append(no_trade(packet, "main", "H2H-L",
                                f"T-015 {symbol}: strangle debit {debit} over $750 ceiling after step-out",
                                structure_key=f"H2H-{fam_key}-L"))
        else:
            entry_cost = leg_cost(used_lp, 1) + leg_cost(used_lc, 1)
            fields = dict(kind="entry", symbol=symbol, expiry=expiry,
                          structure=[["put", str(used_lo), 1], ["call", str(used_hi), 1]],
                          debit=float(debit / 100), contracts=1, maxRisk=float(debit),
                          entryCost=float(entry_cost), costs=float(entry_cost),
                          note="T-015 H2H-LONG strangle at implied-move edges; caps $500 target / $750 ceiling; fills at mid minus desk cost model (D-1)")
            if implied_estimated:
                fields["impliedMoveEstimated"] = True
            crossed = crossed_info([used_lp, used_lc])
            if crossed:
                fields["crossedLegs"] = crossed
                fields["crossed"] = True
            stage(make_op(packet, "main", "H2H-L", "entry", f"H2H-{fam_key}-L", **fields))
        # H2H-SHORT iron condor on the same edges; narrowest wings fitting caps.
        puts = strikes_for(idx, expiry, "put")
        calls = strikes_for(idx, expiry, "call")
        chosen = None
        for wing_p in sorted([s for s in puts if s < lo], reverse=True):
            for wing_c in sorted([s for s in calls if s > hi]):
                wp = idx[(expiry, "put", wing_p)]
                wc = idx[(expiry, "call", wing_c)]
                if leg_defect(wp) or leg_defect(wc):
                    continue
                credit = (mid(lp) + mid(lc) - mid(wp) - mid(wc)) * 100
                width = max(lo - wing_p, wing_c - hi) * 100
                risk = width - credit
                if credit > 0 and risk <= 500:
                    chosen = (wing_p, wing_c, credit, risk, wp, wc)
                    break
                if credit > 0 and risk < 750 and chosen is None:
                    chosen = (wing_p, wing_c, credit, risk, wp, wc)
            if chosen and chosen[3] <= 500:
                break
        if chosen is None:
            ops.append(no_trade(packet, "main", "H2H-S",
                                f"T-015 {symbol}: no wing spacing keeps condor max risk under $750 ceiling",
                                structure_key=f"H2H-{fam_key}-S"))
        else:
            wing_p, wing_c, credit, risk, wp, wc = chosen
            entry_cost = (leg_cost(lp, 1) + leg_cost(lc, 1)
                          + leg_cost(wp, 1) + leg_cost(wc, 1))
            fields = dict(kind="entry", symbol=symbol, expiry=expiry,
                          structure=[["put", str(lo), -1], ["call", str(hi), -1],
                                     ["put", str(wing_p), 1], ["call", str(wing_c), 1]],
                          credit=float(credit / 100), contracts=1, maxRisk=float(risk),
                          shortPremium=True,
                          entryCost=float(entry_cost), costs=float(entry_cost),
                          note="T-015 H2H-SHORT iron condor, same edges as LONG; caps $500/$750; fills at mid minus desk cost model (D-1)")
            if implied_estimated:
                fields["impliedMoveEstimated"] = True
            crossed = crossed_info([lp, lc, wp, wc])
            if crossed:
                fields["crossedLegs"] = crossed
                fields["crossed"] = True
            stage(make_op(packet, "main", "H2H-S", "entry", f"H2H-{fam_key}-S", **fields))
    return ops


# ---------------------------------------------------------------- T-015 positions
def _is_h2h_position(pos):
    return (pos.get("slot") in ("H2H-L", "H2H-S")
            or bool(_H2H_ID.match(str(pos.get("id", "")))))


def _h2h_symbol(pos):
    if pos.get("symbol"):
        return str(pos["symbol"])
    m = _H2H_ID.match(str(pos.get("id", "")))
    return m.group(1) if m else None


def _t015_spec(packet, symbol):
    """The frozen chain spec for a T-015 name in this packet: the
    t015Chains entry wins; the main chain book is the fallback (a desk
    run may file a name's closing chain in either place). None when the
    packet carries no chain for the name at all."""
    if not symbol:
        return None
    spec = (packet.get("t015Chains") or {}).get(symbol)
    if spec is None:
        spec = (packet.get("chain") or {}).get(symbol)
    return spec


def _spec_close(spec):
    """The name's own session close from its chain spec ("close" wins
    over "spot" when both are carried), or None when the spec carries
    no usable price — callers record a blocked exception rather than
    crash or borrow another name's close."""
    for key in ("close", "spot"):
        if spec.get(key) is not None:
            try:
                return _d(spec[key])
            except Exception:
                return None
    return None


def _h2h_basis(pos):
    """Per-contract $ entry basis: debit positive, credit negative
    (a position may carry "debit" or "credit", per-contract dollars,
    the same convention as the generic loop's pos["debit"])."""
    if pos.get("debit") is not None:
        return _d(pos["debit"])
    if pos.get("credit") is not None:
        return -_d(pos["credit"])
    return Decimal(0)


def _h2h_max_risk(pos):
    if pos.get("maxRisk") is not None:
        return _d(pos["maxRisk"])
    basis = _h2h_basis(pos)
    if basis:
        return abs(basis) * int(pos.get("contracts", 1))
    return Decimal(750)  # unknown risk counts at the per-position ceiling


def _t015_cost_levels(gross, entry_cost, exit_cost):
    """Net P&L at 1x/2x/3x modeled costs (protocol §Scoring)."""
    total = entry_cost + exit_cost
    return {f"netPnl{k}x": float(gross - k * total) for k in (1, 2, 3)}


def _t015_position_ops(packet, pos, walk):
    """Ops for ONE open T-015 H2H position, priced ONLY from the
    position's own name's frozen chain/close (packet t015Chains) —
    never from the NVDA chain or the NVDA close (audit C-3: the
    generic loop is NVDA-only, so H2H positions are partitioned out
    of it before it runs).

    Schedule (frozen protocol §Exit): close at the first desk run
    after the print (T015_CLOSE_RUNS) at that session's chain mid
    minus exit costs; expiry settlement at intrinsic vs the name's
    own close if a position somehow reaches expiry still open; the
    50%-of-max-profit early close for short premium on any earlier
    run that carries the name's chain; otherwise a mark. A missing or
    unpriceable own chain is a recorded blocked exception — the
    position is never priced from another name's chain."""
    ops = []
    session = packet["session"]
    acct = pos.get("account", "main")
    w = walk.setdefault(acct, {"delta": Decimal(0), "open_mark": Decimal(0),
                               "settled_proceeds": Decimal(0),
                               "settled_net": Decimal(0),
                               "stock_mark": Decimal(0),
                               "option_mark": Decimal(0)})
    symbol = _h2h_symbol(pos)
    slot = pos.get("slot") or ("H2H-S" if str(pos.get("id", "")).endswith("-S")
                               else "H2H-L")
    contracts = int(pos.get("contracts", 1))
    entry_cost = position_entry_cost(pos)
    prior_net = position_prior_net(pos, entry_cost)
    basis = _h2h_basis(pos)
    spec = _t015_spec(packet, symbol)
    settling = pos["expiry"] <= session
    closing = (not settling and symbol is not None
               and symbol in T015_CLOSE_RUNS.get(session, ()))

    def blocked(action, reason):
        # T3-F9 item 8 (same class as the generic loop): a blocked H2H
        # position stays open, so its carried prior value belongs in
        # the cash-basis walk just as the delta-basis walk carries it.
        w["open_mark"] += _prior_mark_value(pos, entry_cost, prior_net)
        return make_op(packet, acct, slot, action, pos["id"],
                       kind="exception", positionId=pos["id"], reason=reason)

    if symbol is None:
        ops.append(blocked("mark-blocked",
                           "T-015 position carries no identifiable symbol "
                           "(no symbol field, id not H2H-<date>-<SYM>-<fam>) "
                           "— cannot price it from any chain"))
        return ops
    if spec is None:
        action = ("settle-blocked" if settling else
                  "close-blocked" if closing else "mark-blocked")
        why = ("its expiry settlement" if settling else
               "its protocol close (first desk run after the print)"
               if closing else "a mark")
        ops.append(blocked(action,
                           f"T-015 {symbol}: no frozen {symbol} chain in "
                           f"packet — {why} is blocked, never priced from "
                           f"the NVDA chain"))
        return ops
    idx = chain_index({"X": spec}, "X")
    own_close = _spec_close(spec)
    if own_close is None:
        action = ("settle-blocked" if settling else
                  "close-blocked" if closing else "mark-blocked")
        ops.append(blocked(action,
                           f"T-015 {symbol}: frozen chain spec carries no "
                           f"spot/close for the name — blocked, never "
                           f"priced from the NVDA close"))
        return ops
    legs, bad = [], None
    for lg in pos["legs"]:
        found = idx.get((lg["expiry"], lg["type"], _d(lg["strike"])))
        if found is None:
            bad = (f"leg {lg['strike']}{lg['type']} absent from frozen "
                   f"{symbol} chain")
            break
        bad = leg_defect(found)
        if bad:
            bad = f"leg unpriceable in frozen {symbol} chain: {bad}"
            break
        legs.append(found)
    if bad:
        action = ("settle-blocked" if settling else
                  "close-blocked" if closing else "mark-blocked")
        ops.append(blocked(action, f"T-015 {symbol}: {bad}"))
        return ops
    crossed = crossed_info(legs)
    exit_cost = sum((leg_cost(f, contracts * abs(int(lg["sign"])))
                     for f, lg in zip(legs, pos["legs"])), Decimal(0))

    if settling:  # intrinsic vs the name's OWN close (never NVDA's)
        settle = sum(
            (max(own_close - _d(lg["strike"]), Decimal(0)) if lg["type"] == "call"
             else max(_d(lg["strike"]) - own_close, Decimal(0)))
            * int(lg["sign"]) for lg in pos["legs"]) * 100 * contracts
        gross = settle - basis * contracts
        net = gross - entry_cost - exit_cost
        fields = dict(kind="settlement", positionId=pos["id"], symbol=symbol,
                      settlement=float(settle), grossPnl=float(gross),
                      entryCost=float(entry_cost), exitCost=float(exit_cost),
                      costs=float(entry_cost + exit_cost), netPnl=float(net),
                      net=float(net),
                      note=f"T-015 {symbol} expiry settlement at intrinsic "
                           f"vs its own close (close-observed); net of "
                           f"entry+exit costs (D-1)")
        fields.update(_t015_cost_levels(gross, entry_cost, exit_cost))
        if crossed:
            fields["crossedLegs"] = crossed
            fields["crossed"] = True
        ops.append(make_op(packet, acct, slot, "settle", pos["id"], **fields))
        w["delta"] += net - prior_net
        w["settled_proceeds"] += settle - exit_cost
        w["settled_net"] += net
        return ops

    mark = sum(mid(l) * int(lg["sign"])
               for l, lg in zip(legs, pos["legs"])) * 100 * contracts
    gain = mark - basis * contracts
    early = None
    if not closing and (pos.get("shortPremium") or slot == "H2H-S"):
        max_gain = ((_d(pos["maxGain"]) if pos.get("maxGain") is not None
                     else -basis) * contracts)
        if max_gain > 0 and gain >= Decimal("0.5") * max_gain:
            early = ("close-observed: >=50% of max profit at tonight's mark "
                     "(rule 16; T-015 protocol: applies before the "
                     "post-print run)")
    if closing or early:
        net = gain - entry_cost - exit_cost
        reason = (f"T-015 protocol exit: first desk run after the {symbol} "
                  f"print — close at this session's {symbol} chain mid "
                  f"minus exit costs (D-1)" if closing else early)
        fields = dict(kind="exit", positionId=pos["id"], symbol=symbol,
                      mark=float(mark), grossPnl=float(gain),
                      entryCost=float(entry_cost), exitCost=float(exit_cost),
                      costs=float(entry_cost + exit_cost), netPnl=float(net),
                      reason=reason)
        fields.update(_t015_cost_levels(gain, entry_cost, exit_cost))
        entry_spot = pos.get("entrySpot")
        if entry_spot:
            fields["realizedMovePct"] = float(
                _cents((own_close / _d(entry_spot) - 1) * 100))
        if pos.get("impliedMovePct") is not None:
            fields["impliedMovePct"] = float(_d(pos["impliedMovePct"]))
        if crossed:
            fields["crossedLegs"] = crossed
            fields["crossed"] = True
        ops.append(make_op(packet, acct, slot, "close", pos["id"], **fields))
        w["delta"] += net - prior_net
        w["settled_proceeds"] += mark - exit_cost
        w["settled_net"] += net
        return ops
    unreal_gross = gain
    unreal_net = unreal_gross - entry_cost
    fields = dict(kind="mark", positionId=pos["id"], symbol=symbol,
                  mark=float(mark), unrealized=float(unreal_net),
                  unrealizedGross=float(unreal_gross),
                  unrealizedNet=float(unreal_net),
                  entryCost=float(entry_cost))
    if crossed:
        fields["crossedLegs"] = crossed
        fields["crossed"] = True
    ops.append(make_op(packet, acct, slot, "mark", pos["id"], **fields))
    w["delta"] += unreal_net - prior_net
    w["open_mark"] += mark
    w["option_mark"] += mark
    return ops


def _t015_hypothetical_ops(packet):
    """Hold-to-expiry hypotheticals (frozen protocol §Exit), computed
    at each name's expiry run from packet["t015ClosedPositions"]
    (the already-closed H2H positions, in openPositions shape) and
    that name's expiry-session chain/close in t015Chains. kind
    "hypothetical": _state_apply_ops has no branch for it, so it can
    never alter the recorded close — comparison only."""
    ops = []
    session = packet["session"]
    symbols = T015_EXPIRY_RUNS.get(session, ())
    if not symbols:
        return ops
    for pos in packet.get("t015ClosedPositions") or []:
        if not _is_h2h_position(pos):
            continue
        symbol = _h2h_symbol(pos)
        if symbol not in symbols:
            continue
        acct = pos.get("account", "main")
        slot = pos.get("slot") or ("H2H-S" if str(pos.get("id", "")).endswith("-S")
                                   else "H2H-L")
        spec = _t015_spec(packet, symbol)
        if spec is None:
            ops.append(make_op(
                packet, acct, slot, "hypothetical-blocked", pos["id"],
                kind="exception", positionId=pos["id"],
                reason=f"T-015 {symbol}: no frozen {symbol} chain in "
                       f"packet at its expiry run — hold-to-expiry "
                       f"hypothetical blocked, never priced from the "
                       f"NVDA chain"))
            continue
        idx = chain_index({"X": spec}, "X")
        own_close = _spec_close(spec)
        if own_close is None:
            ops.append(make_op(
                packet, acct, slot, "hypothetical-blocked", pos["id"],
                kind="exception", positionId=pos["id"],
                reason=f"T-015 {symbol}: frozen chain spec carries no "
                       f"spot/close for the name at its expiry run — "
                       f"hold-to-expiry hypothetical blocked, never "
                       f"priced from the NVDA close"))
            continue
        contracts = int(pos.get("contracts", 1))
        legs, bad = [], None
        for lg in pos["legs"]:
            found = idx.get((lg["expiry"], lg["type"], _d(lg["strike"])))
            if found is None:
                bad = (f"final quote for leg {lg['strike']}{lg['type']} "
                       f"absent from frozen {symbol} chain")
                break
            bad = leg_defect(found)
            if bad:
                bad = f"final quote unpriceable: {bad}"
                break
            legs.append(found)
        if bad:
            ops.append(make_op(
                packet, acct, slot, "hypothetical-blocked", pos["id"],
                kind="exception", positionId=pos["id"],
                reason=f"T-015 {symbol}: {bad} — hold-to-expiry "
                       f"hypothetical blocked, exit costs unpriceable (D-1)"))
            continue
        value = sum(
            (max(own_close - _d(lg["strike"]), Decimal(0)) if lg["type"] == "call"
             else max(_d(lg["strike"]) - own_close, Decimal(0)))
            * int(lg["sign"]) for lg in pos["legs"]) * 100 * contracts
        entry_cost = position_entry_cost(pos)
        exit_cost = sum((leg_cost(f, contracts * abs(int(lg["sign"])))
                         for f, lg in zip(legs, pos["legs"])), Decimal(0))
        gross = value - _h2h_basis(pos) * contracts
        fields = dict(kind="hypothetical", positionId=pos["id"],
                      symbol=symbol, hypotheticalValue=float(value),
                      hypotheticalGrossPnl=float(gross),
                      entryCost=float(entry_cost),
                      exitCost=float(exit_cost),
                      note=f"T-015 {symbol}: hypothetical hold-to-expiry "
                           f"value at intrinsic vs its own expiry close — "
                           f"comparison only; the recorded close stands")
        for k, v in _t015_cost_levels(gross, entry_cost, exit_cost).items():
            fields["hypothetical" + k[0].upper() + k[1:]] = v
        ops.append(make_op(packet, acct, slot, "hold-to-expiry",
                           pos["id"], **fields))
    return ops


# ---------------------------------------------------------------- projection
def build_forecast_rows(edition_like):
    """Derive display rows from a canonical edition/ledger record.

    PM-002 class guard (contract 3.1 guarantee 4): each row's pUp and band80
    come from THAT row's own horizon — never paired across horizons.
    Accepts either a book edition object (horizons dict) or a parsed
    ledger record with the same shape.
    """
    horizons = edition_like["horizons"]
    rows = []
    for horizon in ("1d", "1w", "1m", "earnings"):
        leg = horizons.get(horizon)
        if not leg:
            continue
        rows.append({"id": edition_like.get("id"), "horizon": horizon,
                     "pUp": leg["pUp"], "band80": list(leg["band80"]),
                     "probabilities": list(leg["probabilities"]) if leg.get("probabilities") else None,
                     "status": leg.get("status", "Open")})
    return rows


def validate_rows(rows):
    """Boundary assertions over derived rows (contract 3.1): pairing, band
    ordering, probability sums. Raises ValueError on any violation."""
    for row in rows:
        lo, hi = row["band80"]
        if not lo <= hi:
            raise ValueError(f"band disordered for {row['id']}/{row['horizon']}")
        if not 0 <= row["pUp"] <= 1:
            raise ValueError(f"pUp out of range for {row['id']}/{row['horizon']}")
        probs = row.get("probabilities")
        if probs is not None and abs(sum(probs) - 1.0) > 1e-9:
            raise ValueError(f"probabilities do not sum to 1 for {row['id']}/{row['horizon']}")
    return True


def ledger_line(op):
    """Render one operation as a ledger append line in the existing style."""
    base = (f"- **{op['structureKey']} · {op['slot']}** — {op['action']}"
            f" (op {op['opId']}, rules {op['ruleVersion']})")
    detail = op.get("reason") or op.get("note") or ""
    extra = {k: op[k] for k in ("debit", "credit", "contracts", "maxRisk", "mark",
                                "settlement", "premium", "allIn", "equity",
                                "grossPnl", "netPnl", "entryCost", "exitCost",
                                "equityBeforeSlate", "netPnl1x", "netPnl2x",
                                "netPnl3x", "realizedMovePct", "impliedMovePct",
                                "hypotheticalValue", "hypotheticalGrossPnl",
                                "hypotheticalNetPnl1x", "hypotheticalNetPnl2x",
                                "hypotheticalNetPnl3x", "excludedForCap",
                                "capSumBefore", "capHardCeiling",
                                "capSumAfter", "capPlannedExceeded",
                                "capPlannedTarget", "reversesOpId",
                                "reversedEntryCost", "supersedes")
             if k in op}
    if extra:
        detail += " " + json.dumps(extra, sort_keys=True)
    return base + (f" — {detail}" if detail else "")


def reversal_operations(fix_session, dup_ops, prior_main_equity,
                        restored_main_equity):
    """Compensating reversal ops for wrongly-entered duplicate
    positions (audit 2026-11-29 T3-F7 disposition, owner fix-all
    order): one kind="reversal" op per duplicate entry — each cites
    the op it reverses (reversesOpId) and credits back that entry's
    recorded entry cost — plus one main EQUITY op restating equity
    from prior_main_equity to restored_main_equity. Append-only: the
    original journal/ledger lines are never edited or deleted; the
    reversal removes the position from the projected state without
    recording a close (it was never a real position)."""
    stub = {"session": fix_session, "fixProgram": "audit-2026-11-29"}
    ops = []
    total = Decimal(0)
    for dup in dup_ops:
        cost = _d(dup.get("entryCost", 0) or 0)
        total += cost
        ops.append(make_op(
            stub, dup.get("account", "main"), dup["slot"], "reversal",
            f"REVERSAL-{dup['structureKey']}", kind="reversal",
            positionId=dup["structureKey"], reversesOpId=dup["opId"],
            reversedEntryCost=float(cost),
            note=f"reversal of duplicate entry {dup['opId']} "
                 f"(2026-11-28 Saturday non-session slate, T3-F7): "
                 f"position closed by compensation and its entry cost "
                 f"credited back; original record stands, append-only"))
    ops.append(make_op(
        stub, "main", "EQUITY", "mark", fix_session, kind="equity",
        equity=float(_d(restored_main_equity)),
        equityBeforeSlate=float(_d(prior_main_equity)),
        priorEquity=float(_d(prior_main_equity)),
        newEntryCosts=float(-total),
        note=f"equity restated by the 2026-11-29 reversal of the five "
             f"duplicate Nov 28 entries: ${prior_main_equity} + "
             f"${total} credited entry costs = ${restored_main_equity} "
             f"(T3-F7; append-only correction, no history rewritten)"))
    return ops


# ---------------------------------------------------------------- desk publication state
# build_payload derives the nightly desk publication (paper / paperB
# overrides, in the exact field shapes the live /api/data blocks carry)
# from the executor's post-apply state: the journal's operation records
# overlaid on the canonical ledger. The human-format ledger supplies the
# pre-executor base (positions, closes, equity history before the
# executor era); journal operations win wherever both describe a record.
SLOT_FAMILY = {"BH": "Benchmark", "DIR": "Directional", "TWIN": "Implied twin",
               "VOL": "Volatility", "HEDGE": "Hedge", "D1": "One-day",
               "INC": "Income", "BENCH": "Bench", "FORM": "Form",
               "H2H-L": "H2H-LONG", "H2H-S": "H2H-SHORT"}
FAMILY_ORDER = ["Benchmark", "Directional", "Implied twin", "Volatility",
                "Hedge", "One-day", "Income", "Bench", "Form",
                "H2H-LONG", "H2H-SHORT"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _num(v):
    """JSON number in the live blocks' style: int when integral, else
    rounded to cents."""
    f = round(float(v), 2)
    return int(f) if f == int(f) else f


def _money_main(v):
    v = float(v)
    return f"${v:,.0f}" if v == int(v) else f"${v:,.2f}"


def _money_b(v):
    return f"${float(v):,.2f}"


def _signed_money(v):
    v = float(v)
    body = f"{abs(v):,.0f}" if abs(v) == int(abs(v)) else f"{abs(v):,.2f}"
    return ("-$" if v < 0 else "$") + body


def _fmt_price(v):
    f = float(v)
    return f"{f:,.0f}" if f == int(f) else f"{f:,.2f}"


def _expiry_label(expiry):
    try:
        y, m, d = str(expiry)[:10].split("-")
        return f"{MONTHS[int(m) - 1]} {int(d)}"
    except Exception:
        return str(expiry)


def _asof_label(session, suffix=""):
    try:
        import datetime as _dt
        d = _dt.date.fromisoformat(str(session)[:10])
        return f"{d.strftime('%a, %b')} {d.day}{suffix}"
    except Exception:
        return str(session) + suffix


def _legs_desc(structure, contracts, expiry, slot=None):
    """Published-shape description for an option structure:
    [[type, strike, qty], ...] with signed per-unit quantities."""
    label = _expiry_label(expiry)
    parts = []
    for typ, strike, q in structure:
        verb = "Buy" if int(q) > 0 else "Sell"
        sf = float(strike)
        s = f"{sf:,.0f}" if sf == int(sf) else f"{sf:g}"
        parts.append(f"{verb} {int(contracts) * abs(int(q))}× {label} {s}"
                     f"{'C' if typ == 'call' else 'P'}")
    if len(parts) > 1 and all(int(q) > 0 for _, _, q in structure) \
            and len({t for t, _, _ in structure}) > 1:
        desc = " + ".join(parts)
        if {t for t, _, _ in structure} == {"put", "call"}:
            desc += " (strangle)"
    else:
        desc = " / ".join(parts)
    if slot == "HEDGE" and len(parts) == 1:
        desc += " (protects the 100 shares)"
    return desc


def _empty_desk_state():
    return {"positions": {}, "closed": [], "equities": {"main": {}, "B": {}},
            "cashB": None, "families_seen": [], "last_session": None,
            "asof": None, "start_dates": {}}


def _state_apply_ops(state, ops):
    """Overlay operation dicts (journal records / synthesized ops) onto
    the desk state. Deterministic: ops are grouped by session and, within
    a session, settlements/exits apply before marks before entries."""
    by_session = {}
    for op in ops:
        by_session.setdefault(op.get("session"), []).append(op)
    b_eq_cash, b_flows = {}, {}

    def pos_stub(pid, op):
        pos = state["positions"].get(pid)
        if pos is None:
            fam = SLOT_FAMILY.get(op.get("slot"), op.get("slot") or "")
            pos = {"id": pid, "account": op.get("account", "main"),
                   "family": fam, "desc": f"{fam} position {pid}".strip(),
                   "entry": "", "risk": "", "markVal": 0.0, "upl": 0.0,
                   "contracts": None}
            state["positions"][pid] = pos
        return pos

    prio = {"settlement": 0, "exit": 1, "mark": 2, "entry": 3,
            "reversal": 3, "equity": 4}
    for session in sorted(s for s in by_session if s):
        todays = sorted(by_session[session],
                        key=lambda o: (prio.get(o.get("kind"), 5),
                                       o.get("slot", ""),
                                       o.get("structureKey", ""),
                                       o.get("opId", "")))
        for op in todays:
            kind = op.get("kind")
            slot = op.get("slot")
            fam = SLOT_FAMILY.get(slot, slot or "")
            if fam and fam not in state["families_seen"] and (
                    kind in ("entry", "settlement", "exit", "mark")
                    or slot == "INC"):
                state["families_seen"].append(fam)
            if kind == "equity":
                acct = op.get("account", "main")
                state["equities"][acct][session] = float(op["equity"])
                if acct == "B" and op.get("cash") is not None:
                    b_eq_cash[session] = float(op["cash"])
                continue
            if kind == "entry":
                acct = op.get("account", "main")
                key = op.get("structureKey")
                entry_cost = float(op.get("entryCost", op.get("cost", 0)) or 0)
                if slot in ("BH", "BENCH") and acct == "main" and \
                        op.get("shares") is None:
                    # BH benchmark stock entry. Classification keys on
                    # the op's slot (family/kind), never on the
                    # structure/description string (same defect class
                    # as the human-ledger "shares" check fixed in f3).
                    price = float(op.get("price", 0))
                    pos = {"id": key, "account": acct, "family": fam,
                           "desc": f"Long 100 shares @ ${_fmt_price(price)}",
                           "entry": _money_main(price * 100),
                           "risk": "Stock exposure", "markVal": price * 100,
                           "upl": -entry_cost, "contracts": 1}
                elif op.get("shares") is not None:
                    # Account B Bench fractional stock entry.
                    shares, price = op["shares"], float(op.get("price", 0))
                    dollars = float(op.get("dollars", shares * price))
                    pos = {"id": key, "account": acct, "family": fam,
                           "desc": f"Long {shares} shares @ ${_fmt_price(price)}",
                           "entry": _money_b(dollars), "risk": None,
                           "markVal": dollars, "upl": -entry_cost,
                           "contracts": 1}
                    b_flows[session] = b_flows.get(session, 0.0) - dollars
                else:
                    contracts = int(op.get("contracts", 1) or 1)
                    debit = op.get("debit")
                    credit = op.get("credit")
                    if debit is not None:
                        total = float(debit) * 100 * contracts
                        entry_val = total
                        entry_str = (f"Debit {_money_main(total)}"
                                     if acct == "main" else _money_b(total))
                    elif credit is not None:
                        total = float(credit) * 100 * contracts
                        entry_val = -total
                        entry_str = (f"Credit {_money_main(total)}"
                                     if acct == "main" else _money_b(-total))
                    else:
                        total, entry_val, entry_str = 0.0, 0.0, ""
                    if acct == "main":
                        if op.get("maxRisk") is not None:
                            risk = _money_main(op["maxRisk"])
                        elif slot == "HEDGE" and op.get("premium") is not None:
                            risk = _money_main(op["premium"])
                        elif debit is not None:
                            risk = _money_main(total)
                        elif op.get("cashSecured") is not None:
                            risk = _money_main(op["cashSecured"])
                        else:
                            risk = _money_main(total)
                    else:
                        risk = None
                        b_flows[session] = (b_flows.get(session, 0.0)
                                            - (total + entry_cost))
                    pos = {"id": key, "account": acct, "family": fam,
                           "desc": _legs_desc(op.get("structure") or [],
                                              contracts, op.get("expiry"), slot),
                           "entry": entry_str, "risk": risk,
                           "markVal": entry_val, "upl": -entry_cost,
                           "contracts": contracts}
                state["positions"][key] = pos
                continue
            if kind == "reversal":
                # Compensating reversal of a wrongly-entered position
                # (T3-F7): the position leaves the open set WITHOUT a
                # closed row — it was never a real position — and the
                # accompanying equity op restates equity.
                state["positions"].pop(op.get("positionId"), None)
                continue
            if kind == "mark":
                pos = pos_stub(op.get("positionId"), op)
                pos["markVal"] = float(op.get("mark", pos["markVal"]))
                if op.get("unrealized") is not None:
                    pos["upl"] = float(op["unrealized"])
                continue
            if kind in ("settlement", "exit"):
                pid = op.get("positionId")
                pos = state["positions"].pop(pid, None) or pos_stub(pid, op)
                if any(c["id"] == pid for c in state["closed"]):
                    continue
                base_desc = pos.get("desc") or pid
                if kind == "settlement":
                    per_share = None
                    if pos.get("contracts"):
                        per_share = float(op.get("settlement", 0)) / \
                            (100 * int(pos["contracts"]))
                    desc = base_desc + (f" — settled at intrinsic "
                                        f"${per_share:.2f}"
                                        if per_share is not None
                                        else " — settled at expiry")
                    note = (f"Gross {_signed_money(op.get('grossPnl', 0))}, "
                            f"minus {_money_main(op.get('entryCost', 0))} entry "
                            f"and {_money_main(op.get('exitCost', 0))} exit costs.")
                else:
                    desc = base_desc + " — closed early at tonight's mark"
                    note = (f"{op.get('reason', '')} Gross "
                            f"{_signed_money(op.get('grossPnl', 0))}, minus "
                            f"{_money_main(op.get('entryCost', 0))} entry and "
                            f"{_money_main(op.get('exitCost', 0))} exit costs.")
                state["closed"].append(
                    {"closedOn": session, "desc": desc,
                     "family": pos.get("family") or fam, "id": pid,
                     "note": note, "pnl": float(op.get("netPnl", 0))})
                if pos.get("account") == "B":
                    proceeds = (float(op.get("settlement", op.get("mark", 0)))
                                - float(op.get("exitCost", 0)))
                    b_flows[session] = b_flows.get(session, 0.0) + proceeds
                continue
        if session and (state["last_session"] is None
                        or session > state["last_session"]):
            state["last_session"] = session
            state["asof"] = _asof_label(session)
    # Account B cash walk: each session's packet cash (carried on the B
    # equity op) is the start-of-day cash; the session's entry outflows
    # and settlement proceeds then apply.
    if b_eq_cash or b_flows:
        running = 100.0
        cash_session = None
        for session in sorted(set(b_eq_cash) | set(b_flows)):
            if session in b_eq_cash:
                running = b_eq_cash[session]
            running += b_flows.get(session, 0.0)
            cash_session = session
        if cash_session and (state["cashB"] is None
                             or cash_session >= state["cashB"][0]):
            state["cashB"] = (cash_session, round(running, 2))
    return state


def _parse_money(s):
    return float(str(s).replace("−", "-").replace("$", "")
                 .replace(",", "").replace(" ", ""))


def _state_from_human_ledger(text):
    """Parse the canonical human-format paper-trade ledger into desk
    state (the pre-executor base for build_payload)."""
    import re as _re
    state = _empty_desk_state()
    m = _re.search(r"paper equity at open \((\d{4}-\d{2}-\d{2})\)", text)
    if m:
        state["start_dates"]["main"] = m.group(1)
    m = _re.search(r"Starting equity \$100 \((\d{4}-\d{2}-\d{2})\)", text)
    if m:
        state["start_dates"]["B"] = m.group(1)
    cur_date, section = None, "entry"
    early_close = False
    in_b_section = False
    entry_re = _re.compile(
        r"^- \*\*((?:PT|PB)-[\d-]+) · ([^*(]+?)(?: \(([A-Z0-9-]+)\))?"
        r"(?: — CLOSED[^*]*)?\*\*(?: — | )(.*)$", _re.M)
    for line in text.splitlines():
        hdr = _re.match(r"^## (?:Run|Slate) (\d{4}-\d{2}-\d{2})", line)
        if hdr:
            cur_date = hdr.group(1)
            early_close = "early close" in line
            section = "entry"
            if state["last_session"] is None or cur_date >= state["last_session"]:
                state["last_session"] = cur_date
                state["asof"] = _asof_label(
                    cur_date, " (early close)" if early_close else "")
            continue
        if line.startswith("### "):
            low = line.lower()
            section = "mark" if ("marks" in low or "account b — run" in low) \
                else "entry" if "slate" in low else section
            continue
        if line.startswith("# Account B"):
            section = "entry"
            in_b_section = True
            continue
        if line.startswith("# ") or (line.startswith("## ")
                                     and not line.startswith("### ")):
            in_b_section = False
        em = entry_re.match(line)
        if em and cur_date:
            pid, fam, slot, rest = em.group(1), em.group(2).strip(), \
                em.group(3), em.group(4)
            acct = "B" if pid.startswith("PB-") else "main"
            if fam not in state["families_seen"]:
                state["families_seen"].append(fam)
            if section == "entry" and pid not in state["positions"] \
                    and not rest.startswith("NO TRADE") \
                    and not any(c["id"] == pid for c in state["closed"]):
                first = _re.split(r"\.\s|\s=\s\$", rest)[0]
                desc = first
                if acct == "B":
                    desc = _re.sub(r" @ mid ([\d.]+)", r" @ $\1", desc)
                else:
                    desc = _re.sub(r" @ mid [\d.]+", "", desc)
                desc = desc.replace("LONG 100 NVDA", "Long 100 shares")
                desc = _re.sub(r"LONG ([\d.]+) NVDA", r"Long \1 shares", desc)
                desc = _re.sub(r"^BUY", "Buy", desc)
                desc = desc.replace("SELL", "Sell")
                desc = _re.sub(r"\+ BUY", "+ ", desc)
                desc = desc.replace("(long strangle)", "(strangle)")
                # Published descs drop the quote parentheticals and the
                # repeated expiry label on later legs.
                desc = _re.sub(r"\s*\((?:bid|final)[^)]*\)", "", desc)
                desc = desc.replace(", long strangle", " (strangle)")
                lab = _re.search(r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|"
                                 r"Oct|Nov|Dec) \d+", desc)
                if lab:
                    desc = desc[:lab.end()] + \
                        desc[lab.end():].replace(lab.group(0) + " ", "")
                desc = _re.sub(r"\s+", " ", desc).strip()
                if slot == "HEDGE":
                    desc += " (protects the 100 shares)"
                total_m = (_re.search(r"Debit [\d.]+ = \$([\d,]+\.?\d*)", rest)
                           or _re.search(r"Position value \$([\d,]+)", rest)
                           or _re.search(r"= \$([\d,]+\.?\d*)", rest))
                total = _parse_money(total_m.group(1)) if total_m else 0.0
                cost_m = _re.search(r"Entry costs? \$([\d,]+\.?\d*)", rest)
                entry_cost = _parse_money(cost_m.group(1)) if cost_m else 0.0
                qty_m = _re.search(r"(\d+)×", desc)
                # Classification keys on the position's family/slot —
                # NEVER on description substrings. A Hedge desc
                # legitimately contains the word "shares" ("protects
                # the 100 shares", appended above), and keying on it
                # rendered every Hedge row as stock (W2 delta-checker
                # finding 1). The only stock families in the ledger are
                # Benchmark (slot BH) and Bench (slot BENCH).
                is_stock = slot in ("BH", "BENCH") \
                    or fam in ("Benchmark", "Bench")
                if acct == "main":
                    entry_str = _money_main(total) if is_stock \
                        else f"Debit {_money_main(total)}"
                    risk = "Stock exposure" if is_stock else _money_main(total)
                else:
                    entry_str, risk = _money_b(total), None
                state["positions"][pid] = {
                    "id": pid, "account": acct, "family": fam, "desc": desc,
                    "entry": entry_str, "risk": risk, "markVal": total,
                    "upl": -entry_cost,
                    "contracts": int(qty_m.group(1)) if qty_m else 1}
            elif section == "mark":
                pos = state["positions"].get(pid)
                if "CLOSED" in line and pos is not None:
                    pnl_m = _re.search(r"Net realized P&L\s*([−\-+]?\$\s*[\d,]+\.?\d*)", rest)
                    gross_m = _re.search(r"Gross P&L = (.*?)\.\s*Entry costs", rest)
                    gross_txt = ""
                    if gross_m:
                        monies = _re.findall(r"[−\-+]?\$\s*[\d,]+\.?\d*", gross_m.group(1))
                        if monies:
                            gross_txt = monies[-1].replace(" ", "")
                    ec_m = _re.search(r"Entry costs?\s*\$([\d,]+\.?\d*)", rest)
                    xc_m = (_re.search(r"exit costs.*? = \$([\d,]+\.?\d*)\.\s*\*\*Net", rest)
                            or _re.search(r"exit costs\s*\$([\d,]+\.?\d*)", rest))
                    st_m = _re.search(
                        r"settled at intrinsic value vs the \$([\d,]+\.?\d*) close: "
                        r"\$([\d,]+\.?\d*)/sh", rest)
                    base = pos["desc"]
                    desc = (f"{base} — settled at intrinsic ${st_m.group(2)} "
                            f"vs the ${st_m.group(1)} close") if st_m \
                        else base + " — settled at expiry"
                    note = (f"Gross {gross_txt}, minus "
                            f"${ec_m.group(1) if ec_m else '0'} entry and "
                            f"${xc_m.group(1) if xc_m else '0'} exit costs.")
                    state["closed"].append({
                        "closedOn": cur_date, "desc": desc, "family": fam,
                        "id": pid, "note": note,
                        "pnl": _parse_money(pnl_m.group(1)) if pnl_m else 0.0})
                    del state["positions"][pid]
                elif pos is not None:
                    mark_m = _re.search(r"= \$([\d,]+\.?\d*)", rest)
                    if mark_m:
                        pos["markVal"] = _parse_money(mark_m.group(1))
                    upl_m = (_re.search(r"Unrealized\s+([−\-+]?\$\s*[\d,]+\.?\d*)(?:\s+gross)?,\s*([−\-+]?\$\s*[\d,]+\.?\d*)\s+net", rest)
                             or _re.search(r"Unrealized\s+([−\-+]?\$\s*[\d,]+\.?\d*)", rest))
                    if upl_m:
                        pos["upl"] = _parse_money(upl_m.group(upl_m.lastindex))
            continue
        eq_m = _re.search(r"Main-desk equity after today's slate:.*?\*\*\$([\d,]+\.?\d*)\*\*", line)
        if eq_m and cur_date:
            state["equities"]["main"][cur_date] = _parse_money(eq_m.group(1))
            continue
        eq_m = _re.search(r"Equity at issue: .*?=\s*\*\*\$([\d,]+\.?\d*)\*\*", line)
        if eq_m and cur_date:
            state["equities"]["B" if in_b_section else "main"][cur_date] = \
                _parse_money(eq_m.group(1))
            continue
        eq_m = _re.search(r"Account B equity:.*?\*\*\$([\d,]+\.?\d*)\*\*", line)
        if eq_m and cur_date:
            state["equities"]["B"][cur_date] = _parse_money(eq_m.group(1))
            continue
        cash_m = _re.search(r"Cash\*\* — \$([\d,]+\.?\d*)", line)
        if cash_m and cur_date:
            state["cashB"] = (cur_date, _parse_money(cash_m.group(1)))
    return state


def _state_from_executor_ledger(text):
    """Best-effort state from executor-format ledger lines (used only
    when no journal exists): op identity, slot and the JSON extras the
    ledger line carries."""
    import re as _re
    ops = []
    for line in text.splitlines():
        m = _re.match(r"^- \*\*(.+?) · (\S+)\*\* — (\S+) \(op (OP-[0-9a-f]+),", line)
        if not m:
            continue
        key, slot, action = m.group(1), m.group(2), m.group(3)
        extras = {}
        j = line.find("{")
        if j >= 0:
            try:
                extras = json.loads(line[j:])
            except Exception:
                extras = {}
        dm = _re.search(r"(\d{4}-\d{2}-\d{2})", key)
        kind = {"settle": "settlement", "close": "exit"}.get(action, action)
        op = {"opId": m.group(4), "session": dm.group(1) if dm else None,
              "slot": slot, "kind": kind, "structureKey": key,
              "account": "B" if slot in ("BENCH", "FORM") or
              key.startswith("PB-") else "main"}
        op.update(extras)
        if kind in ("settlement", "exit", "mark"):
            op["positionId"] = key
        if kind == "mark" and op.get("unrealized") is None and \
                op.get("mark") is not None:
            pass  # upl stays at the entry baseline in this fallback
        ops.append(op)
    state = _empty_desk_state()
    return _state_apply_ops(state, ops)


def _render_desk_blocks(state):
    """Render (paper, paperB) in the live /api/data field shapes."""
    def history(acct, start):
        eqs = state["equities"][acct]
        if not eqs:
            return []
        first = sorted(eqs)[0]
        start_date = state["start_dates"].get(acct) or first
        pts = [{"d": f"{start_date} start", "v": int(start)}]
        pts += [{"d": s, "v": _num(eqs[s])} for s in sorted(eqs)]
        return pts

    def open_rows(acct):
        rows = []
        for pos in state["positions"].values():
            if pos["account"] != acct:
                continue
            if acct == "main":
                rows.append({"desc": pos["desc"], "entry": pos["entry"],
                             "family": pos["family"], "id": pos["id"],
                             "mark": _money_main(pos["markVal"]),
                             "risk": pos["risk"] if pos["risk"] is not None else "",
                             "upl": _num(pos["upl"])})
            else:
                rows.append({"desc": pos["desc"], "entry": pos["entry"],
                             "family": pos["family"], "id": pos["id"],
                             "mark": _money_b(pos["markVal"]),
                             "upl": _num(pos["upl"])})
        return rows

    def closed_rows(acct):
        rows = [c for c in state["closed"]
                if (c["id"].startswith("PB-") if acct == "B"
                    else not c["id"].startswith("PB-"))]
        return [{"closedOn": c["closedOn"], "desc": c["desc"],
                 "family": c["family"], "id": c["id"], "note": c["note"],
                 "pnl": _num(c["pnl"])} for c in reversed(rows)]

    fams = {}
    for pos in state["positions"].values():
        if pos["account"] == "main":
            f = fams.setdefault(pos["family"],
                                {"closed": 0, "name": pos["family"],
                                 "pnl": 0.0, "wins": 0})
            f["pnl"] += pos["upl"]
    for c in state["closed"]:
        if c["id"].startswith("PB-"):
            continue
        f = fams.setdefault(c["family"],
                            {"closed": 0, "name": c["family"],
                             "pnl": 0.0, "wins": 0})
        f["closed"] += 1
        f["wins"] += 1 if c["pnl"] > 0 else 0
        f["pnl"] += c["pnl"]
    for fam in state["families_seen"]:
        if fam not in fams and fam in FAMILY_ORDER[:7]:
            fams[fam] = {"closed": 0, "name": fam, "pnl": 0.0, "wins": 0}
    fam_list = [fams[f] for f in FAMILY_ORDER if f in fams]
    fam_list += [f for n, f in fams.items() if n not in FAMILY_ORDER]
    for f in fam_list:
        f["pnl"] = _num(f["pnl"])

    asof = state["asof"] or ""
    main_eqs = state["equities"]["main"]
    main_equity = main_eqs[sorted(main_eqs)[-1]] if main_eqs else 100000
    paper = {"start": 100000, "equity": _num(main_equity), "asOf": asof,
             "history": history("main", 100000),
             "open": open_rows("main"), "closed": closed_rows("main"),
             "families": fam_list,
             "note": (f"{asof} desk run — equity {_money_main(main_equity)}; "
                      f"{len(open_rows('main'))} open, "
                      f"{len(closed_rows('main'))} closed. Fills at chain mid "
                      f"(Nasdaq delayed quotes) minus modeled costs; "
                      f"mark-based simulations. Full IDs, quotes and terms "
                      f"are in the paper-trade ledger.")}
    b_eqs = state["equities"]["B"]
    b_equity = b_eqs[sorted(b_eqs)[-1]] if b_eqs else 100
    b_cash = state["cashB"][1] if state["cashB"] else 100
    paper_b = {"start": 100, "equity": _num(b_equity),
               "cash": _num(b_cash), "asOf": asof,
               "history": history("B", 100),
               "open": open_rows("B"), "closed": closed_rows("B"),
               "note": (f"{asof}: equity {_money_b(b_equity)}; cash "
                        f"{_money_b(b_cash)}. Fractional shares like Cash App "
                        f"/ Robinhood; theoretical only.")}
    return paper, paper_b


def _payload_hash(payload):
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True).encode()).hexdigest()


def _stocks_page_dir():
    """Locate the stocks-page tree (publish.py / forecast_book.py).

    This file lives at <ws>/goals/<goal>/hidden_files/desk-tools/website/,
    so the tree is parents[5]/"stocks-page". The previous parents[4]
    base resolved to <ws>/goals/stocks-page, which does not exist: the
    default publish.py path pointed at a missing file (every default
    drain failed) and build_payload's sys.path insert was a no-op
    masked by the identical local forecast_book copy (audit
    2026-11-29 T3-F3). First existing candidate wins."""
    here = Path(__file__).resolve()
    # Public-repo layout note: in this repository the site tree is the
    # sibling "site/" directory (desk/website/../../site). The original
    # "stocks-page" name is still accepted for the operator's layout.
    for parent in here.parents:
        for name in ("stocks-page", "site"):
            cand = parent / name
            if (cand / "publish.py").exists():
                return cand
    return here.parent / "site"


# ---------------------------------------------------------------- executor
class DeskExecutor:
    def __init__(self, ledger_path=None, journal_path=None, outbox_path=None,
                 book_path=None, shadow=False, publish_py=None, api_base="https://stocks.wardenlog.org"):
        self.ledger_path = Path(ledger_path) if ledger_path else None
        self.journal_path = Path(journal_path) if journal_path else None
        self.outbox_path = Path(outbox_path) if outbox_path else None
        self.book_path = Path(book_path) if book_path else None
        self.shadow = shadow
        self.publish_py = Path(publish_py) if publish_py else _stocks_page_dir() / "publish.py"
        self.api_base = api_base
        self._crash_after_journal_for = None  # test hook
        self._crash_before_outbox_for = None  # test hook: crash at the
        # publication op's ledger->outbox seam (contract 2.3 window)

    def plan(self, packet):
        return plan_operations(packet)

    # -- journal/outbox stores
    def _journal(self):
        if not self.journal_path or not self.journal_path.exists():
            return []
        return [json.loads(l) for l in self.journal_path.read_text().splitlines() if l.strip()]

    def _append_jsonl(self, path, record):
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a") as fh:
            fh.write(json.dumps(record, sort_keys=True) + "\n")

    def _outbox(self):
        if not self.outbox_path or not self.outbox_path.exists():
            return []
        return [json.loads(l) for l in self.outbox_path.read_text().splitlines() if l.strip()]

    # -- outbox helpers
    def _ensure_outbox(self, op, ops_context=None):
        """Append the pending outbox entry for a publication op if it
        has none. Returns True when an entry was (re)created. This is
        the recovery for the crash window between the publication op's
        journal+ledger appends and its outbox append (contract 2.3/2.4):
        the intent is recreated exactly once, never re-decided."""
        oid = op["opId"]
        existing = {r["opId"] for r in self._outbox()}
        if oid in existing:
            return False
        payload = self.build_payload(ops_context)
        self._append_jsonl(self.outbox_path,
                           {"opId": oid, "status": "pending",
                            "payloadHash": _payload_hash(payload),
                            "target": self.api_base + "/api/data"})
        return True

    def _recover_missing_outbox(self, ops_context=None):
        """Recreate pending outbox entries for every journaled
        publication op that lacks one (exactly once each). Used on
        re-apply and at drain time."""
        recovered = []
        outboxed = {r["opId"] for r in self._outbox()}
        for rec in self._journal():
            if rec.get("event") != "apply":
                continue
            op = rec.get("op") or {}
            if op.get("kind") == "publication" and rec["opId"] not in outboxed:
                if self._ensure_outbox(op, ops_context):
                    recovered.append(rec["opId"])
                    outboxed.add(rec["opId"])
        return recovered

    def apply(self, ops):
        """Apply in contract order: journal -> ledger -> outbox.
        Re-applying an op ID with the same inputHash is a detected
        no-op; the same ID with a DIFFERENT inputHash is a fatal
        conflict (contract 2.2) — recorded in the journal and raised,
        never silently skipped. A crash between journal and ledger is
        recovered on re-run; a crash between the publication op's
        ledger append and its outbox append is recovered by recreating
        the pending outbox entry exactly once."""
        if self.shadow:
            return {"applied": [], "skipped": [o["opId"] for o in ops], "shadow": True}
        applied, skipped = [], []
        journal_records = self._journal()
        journaled = {r["opId"] for r in journal_records if r.get("event") == "apply"}
        journaled_hashes = {r["opId"]: r.get("inputHash")
                            for r in journal_records if r.get("event") == "apply"}
        ledger_text = self.ledger_path.read_text() if self.ledger_path and self.ledger_path.exists() else ""
        outboxed = {r["opId"] for r in self._outbox()}
        for op in ops:
            oid = op["opId"]
            if oid in journaled_hashes and \
                    journaled_hashes[oid] != op.get("inputHash"):
                self._append_jsonl(self.journal_path,
                                   {"event": "conflict", "opId": oid,
                                    "recordedInputHash": journaled_hashes[oid],
                                    "incomingInputHash": op.get("inputHash"),
                                    "note": "contract 2.2: same operation ID with "
                                            "different inputs — halted as a conflict"})
                raise ValueError(
                    f"conflict: operation {oid} already journaled with "
                    f"inputHash {journaled_hashes[oid]}, incoming op carries "
                    f"{op.get('inputHash')} — contract 2.2 halt, not a skip")
            in_ledger = oid in ledger_text
            if oid in journaled and in_ledger:
                if op.get("kind") == "publication" and oid not in outboxed:
                    # Crash window: journal+ledger landed, outbox did not.
                    if self._ensure_outbox(op, ops):
                        outboxed.add(oid)
                        applied.append(oid)
                        continue
                skipped.append(oid)
                continue
            recovered = oid in journaled and not in_ledger
            if oid not in journaled:
                self._append_jsonl(self.journal_path,
                                   {"event": "apply", "opId": oid, "op": op,
                                    "inputHash": op["inputHash"], "ruleVersion": op["ruleVersion"]})
                journaled.add(oid)
                journaled_hashes[oid] = op.get("inputHash")
                if self._crash_after_journal_for == oid:
                    raise RuntimeError(f"injected crash after journal append for {oid}")
            if not in_ledger and self.ledger_path:
                with self.ledger_path.open("a") as fh:
                    fh.write(ledger_line(op) + "\n")
                ledger_text += oid
            if recovered:
                self._append_jsonl(self.journal_path,
                                   {"event": "recovered", "opId": oid,
                                    "note": "journal existed without ledger append; appended exactly once on re-run"})
            if op.get("kind") == "publication" and oid not in outboxed:
                if getattr(self, "_crash_before_outbox_for", None) == oid:
                    raise RuntimeError(f"injected crash before outbox append for {oid}")
                if self._ensure_outbox(op, ops):
                    outboxed.add(oid)
            applied.append(oid)
        return {"applied": applied, "skipped": skipped}

    # -- payload assembly: rows DERIVED from canonical records (contract 3.2)
    def _desk_state(self, ops_context=None):
        """Post-apply desk state: the canonical ledger (human format =
        pre-executor base; executor format = fallback when no journal)
        overlaid with every journaled operation, plus any operations
        from the in-flight apply call not yet journaled."""
        state = _empty_desk_state()
        ledger_text = ""
        if self.ledger_path and self.ledger_path.exists():
            ledger_text = self.ledger_path.read_text()
        journal_ops = [r["op"] for r in self._journal()
                       if r.get("event") == "apply" and r.get("op")]
        if ledger_text:
            if "PT-" in ledger_text or "PB-" in ledger_text:
                # Human-format base wins even after executor lines have
                # been appended to the same ledger (the production
                # shape since the 2026-11-28 apply): the human parser
                # ignores executor-format lines, and journaled ops are
                # overlaid below. The previous branch order keyed on
                # "(op OP-" first, so one executor apply silently
                # dropped the entire human base — positions, closes and
                # equity history — from every later payload (audit
                # 2026-11-29 T3-F2).
                state = _state_from_human_ledger(ledger_text)
            elif "(op OP-" in ledger_text and not journal_ops:
                state = _state_from_executor_ledger(ledger_text)
        seen = {o.get("opId") for o in journal_ops}
        all_ops = list(journal_ops)
        for op in ops_context or []:
            if op.get("opId") not in seen:
                all_ops.append(op)
                seen.add(op.get("opId"))
        if all_ops:
            _state_apply_ops(state, all_ops)
        return state

    def build_payload(self, ops_context=None):
        """The nightly publication: forecastBook rows derived from the
        book (as before) PLUS the paper/paperB desk blocks derived from
        the executor's post-apply state, in the exact field shapes the
        live /api/data blocks carry. publish.py passes the overrides
        through and injects its own forecastBook view when a book is
        supplied; the desk blocks are the executor's to produce."""
        payload = {"overrides": {}}
        if self.book_path and self.book_path.exists():
            sys.path.insert(0, str(_stocks_page_dir()))
            try:
                from forecast_book import open_book, report
                from contextlib import closing
                with closing(open_book(self.book_path, readonly=True)) as db:
                    result = report(db)
                all_rows = result["rows"]
                rows = [{k: r[k] for k in ("id", "horizon", "pUp", "band80", "status")}
                        for r in all_rows[:40]]
                validate_rows([{**r, "probabilities": None} for r in rows])
                fb_block = {"rows": rows, "byHorizon": result["byHorizon"]}
                if len(all_rows) > 40:
                    # The 40-row cap is intentional (documented in
                    # publish.py), but the truncation must not be
                    # invisible in every output (audit T3-F9 item 6):
                    # surface it on stderr and in the payload itself.
                    print(f"WARNING: forecastBook rows truncated at 40 "
                          f"of {len(all_rows)} — {len(all_rows) - 40} "
                          f"row(s) not published (bounded view, T3-F9)",
                          file=sys.stderr)
                    fb_block["rowsTotal"] = len(all_rows)
                    fb_block["rowsTruncated"] = len(all_rows) - 40
                payload["overrides"]["forecastBook"] = fb_block
            finally:
                sys.path.pop(0)
        paper, paper_b = _render_desk_blocks(self._desk_state(ops_context))
        payload["overrides"]["paper"] = paper
        payload["overrides"]["paperB"] = paper_b
        return payload

    def _journal_drain(self, op_id, outcome, **fields):
        """Durable trace of EVERY drain outcome (audit 2026-11-29
        T3-F6): before this, a refusal existed only in drain_outbox's
        return value (stdout) and the desk record showed a pending op
        with no recorded reason."""
        if not self.journal_path:
            return
        record = {"event": "drain", "opId": op_id, "outcome": outcome}
        record.update(fields)
        self._append_jsonl(self.journal_path, record)

    def _mint_publication_op(self, superseded_op_id, detail):
        """Mint a FRESH publication op from current state, superseding
        a bricked outbox entry (T3-F6 going-forward fix). The contract
        2.3 hash check itself is kept — the stale entry is never
        published; the fresh op carries the current payload and its
        own hash, computed by the normal apply path."""
        import datetime as _dt
        state = self._desk_state()
        session = state.get("last_session") or _dt.date.today().isoformat()
        stub = {"session": session, "supersedes": superseded_op_id}
        return make_op(
            stub, "main", "PUBLISH", "publish",
            f"{session}-superseding-{superseded_op_id}",
            kind="publication", supersedes=superseded_op_id,
            note=f"fresh publication minted from current state, "
                 f"superseding bricked outbox entry {superseded_op_id} "
                 f"({detail}); the stale entry was never published "
                 f"(T3-F6)")

    def drain_outbox(self, fetcher=None):
        """Publish pending outbox entries via publish.py, then reconcile by
        reading /api/data back. Mismatch leaves the entry pending.

        Before delivering an entry, the rebuilt payload's hash is
        verified against the entry's recorded payloadHash (contract
        2.3). A mismatch refuses THAT entry — it is never published —
        but instead of refusing forever it is superseded: a fresh
        publication op is minted from current state, journaled, and
        drained in its place (T3-F6). Every drain outcome (delivered /
        refused-hash-mismatch / refused-other) is journaled. Journaled
        publication ops whose outbox entry was lost (crash at the
        ledger->outbox seam) get their entry recreated first."""
        self._recover_missing_outbox()
        # Latest record per opId wins: an entry later marked delivered
        # (or superseded) is no longer pending.
        latest = {}
        for r in self._outbox():
            latest[r["opId"]] = r
        queue = [r for r in latest.values() if r.get("status") == "pending"]
        results = []
        minted_ids = set()
        while queue:
            entry = queue.pop(0)
            payload = self.build_payload()
            rebuilt_hash = _payload_hash(payload)
            if entry.get("payloadHash") != rebuilt_hash:
                detail = (f"payloadHash mismatch: outbox entry records "
                          f"{entry.get('payloadHash')}, rebuilt payload "
                          f"hashes to {rebuilt_hash}")
                if entry["opId"] in minted_ids:
                    # A publication minted during THIS drain already
                    # mismatched — refuse loudly, never mint in a loop.
                    self._journal_drain(entry["opId"],
                                        "refused-hash-mismatch",
                                        error=detail)
                    results.append({"opId": entry["opId"],
                                    "delivered": False,
                                    "error": detail + " — entry refused, left pending"})
                    continue
                fresh = self._mint_publication_op(entry["opId"], detail)
                self._journal_drain(entry["opId"],
                                    "refused-hash-mismatch",
                                    error=detail, mintedOpId=fresh["opId"])
                self.apply([fresh])
                self._append_jsonl(self.outbox_path,
                                   {"opId": entry["opId"],
                                    "status": "superseded",
                                    "supersededBy": fresh["opId"]})
                minted_ids.add(fresh["opId"])
                results.append({"opId": entry["opId"], "delivered": False,
                                "error": detail + f" — entry refused and "
                                         f"superseded by fresh publication "
                                         f"{fresh['opId']}"})
                for r in self._outbox():
                    latest[r["opId"]] = r
                fresh_entry = latest.get(fresh["opId"])
                if fresh_entry and fresh_entry.get("status") == "pending":
                    queue.append(fresh_entry)
                continue
            # Unique temp file per drain (T3-F9 item 7): the fixed
            # /tmp path raced concurrent drains on the same file.
            fd, tmp_path = tempfile.mkstemp(
                prefix="desk-executor-payload-", suffix=".json")
            try:
                with open(fd, "w") as fh:
                    json.dump(payload, fh, sort_keys=True)
                cmd = [sys.executable, str(self.publish_py), tmp_path]
                if self.book_path:
                    cmd += ["--book", str(self.book_path)]
                proc = subprocess.run(cmd, capture_output=True, text=True)
            finally:
                Path(tmp_path).unlink(missing_ok=True)
            if proc.returncode != 0:
                err = proc.stderr.strip()
                self._journal_drain(entry["opId"], "refused-other",
                                    error=err)
                results.append({"opId": entry["opId"], "delivered": False, "error": err})
                continue
            try:
                if fetcher is not None:
                    live = fetcher(self.api_base + "/api/data")
                else:
                    with urllib.request.urlopen(self.api_base + "/api/data", timeout=30) as r:
                        live = json.load(r)
            except Exception as exc:
                err = f"read-back failed: {exc}"
                self._journal_drain(entry["opId"], "refused-other",
                                    error=err)
                results.append({"opId": entry["opId"], "delivered": False, "error": err})
                continue
            expected = payload["overrides"].get("forecastBook", {}).get("rows", [])
            ok = self._reconcile(expected, live, payload["overrides"])
            if ok:
                self._append_jsonl(self.outbox_path, {"opId": entry["opId"], "status": "delivered"})
                self._journal_drain(entry["opId"], "delivered",
                                    note="read-back reconciled")
            else:
                self._journal_drain(entry["opId"], "refused-other",
                                    error="read-back mismatch — entry left pending")
            results.append({"opId": entry["opId"], "delivered": bool(ok),
                            "note": "read-back reconciled" if ok else "read-back mismatch — entry left pending"})
        return results

    @staticmethod
    def _reconcile(expected_rows, live, expected_overrides=None):
        """Read-back reconciliation: forecastBook rows AND the desk
        blocks. A payload that lands without its paper/paperB blocks —
        or with different equity values — reads as NOT delivered."""
        if not isinstance(live, dict):
            return False
        fb = live.get("forecastBook") or (live.get("overrides") or {}).get("forecastBook") or {}
        live_rows = fb.get("rows", []) if isinstance(fb, dict) else []
        if expected_rows:
            live_by_key = {(r.get("id"), r.get("horizon")): r for r in live_rows}
            for row in expected_rows:
                got = live_by_key.get((row["id"], row["horizon"]))
                if got is None or got.get("pUp") != row["pUp"] or list(got.get("band80", [])) != list(row["band80"]):
                    return False
        if expected_overrides:
            for key in ("paper", "paperB"):
                exp = expected_overrides.get(key)
                if not exp:
                    continue
                live_block = live.get(key) or (live.get("overrides") or {}).get(key)
                if not isinstance(live_block, dict):
                    return False
                if live_block.get("equity") != exp.get("equity"):
                    return False
        return True


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("plan", "apply"):
        p = sub.add_parser(name)
        p.add_argument("packet", type=Path)
        p.add_argument("--ledger", type=Path)
        p.add_argument("--journal", type=Path)
        p.add_argument("--outbox", type=Path)
        p.add_argument("--book", type=Path)
        p.add_argument("--shadow", action="store_true")
    pub = sub.add_parser("publish")
    pub.add_argument("--ledger", type=Path)
    pub.add_argument("--outbox", type=Path, required=True)
    pub.add_argument("--book", type=Path)
    args = ap.parse_args()
    if args.cmd == "publish":
        ex = DeskExecutor(ledger_path=args.ledger, outbox_path=args.outbox, book_path=args.book)
        print(json.dumps(ex.drain_outbox(), indent=2))
        return
    packet = json.loads(args.packet.read_text())
    ex = DeskExecutor(ledger_path=args.ledger, journal_path=args.journal,
                      outbox_path=args.outbox, book_path=args.book, shadow=args.shadow)
    ops = ex.plan(packet)
    if args.cmd == "plan" or args.shadow:
        print(json.dumps(ops, indent=2, sort_keys=True))
    else:
        print(json.dumps(ex.apply(ops), indent=2))


if __name__ == "__main__":
    main()
