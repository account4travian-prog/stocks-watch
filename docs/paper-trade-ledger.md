# NVDA Paper-Trade Ledger — theoretical only, immutable entries
Playbook: files/PAPER-TRADING.md. Account: $100,000 paper equity at open (2026-11-24). Fills at chain mid (Nasdaq delayed quotes) or the edition close for stock; cost model: per option leg per contract, half the quoted spread + $0.65; stock half-spread + 0.02% impact. Marks at each desk run; resolutions appended under entries, never edited.

## Slate 2026-11-24 — issued Tue 2026-11-24 ~22:45 CST (first desk run, manual)
Formulation state at issue (ledger PM-002): price $155.38 close; 1-day P(up) 44%, EV −0.7%; 1-week P(up) 43%, EV −0.9%, 80% band $126–$178; Policy-Risk 62 (HIGH); risk overlay SEVERE CAP 35.

- **PT-2026-11-24-01 · Benchmark (BH)** — LONG 100 NVDA @ $155.38. Position value $15,538. Entry cost $5. No exit rule (perpetual control). Mark: $155.38, unrealized $0 before costs.
- **PT-2026-11-24-02 · Directional (DIR)** — BUY 4× Nov 30 150P @ mid 3.40 / SELL 4× Nov 30 140P @ mid 1.13. Debit 2.27 = $908. Entry cost $49. Max risk $908 (0.91% of equity), max gain $3,092, breakeven $147.73. Thesis: our distribution (EV −0.9%, P(up) 43%) vs the spread's breakeven — pays if NVDA falls below $147.73 by Nov 30. Hold to expiry.
- **PT-2026-11-24-03 · Implied twin (TWIN)** — BUY 2× Nov 30 155P @ mid 5.55 / SELL 2× Nov 30 145P @ mid 1.97. Debit 3.58 = $716. Entry cost $47. Max risk $716, max gain $1,284, breakeven $151.42. The market-implied twin of PT-02: ATM-centered strikes, same family, same window — the duel in trade form.
- **PT-2026-11-24-04 · Volatility (VOL)** — BUY 1× Nov 30 145P @ mid 1.97 + BUY 1× Nov 30 165C @ mid 2.07 (long strangle). Debit 4.04 = $404. Entry cost $16. Breakevens $140.96 / $169.04. Thesis: our 1-week 80% band ($126–$178) is wider than the market's implied move, mostly on the downside — tails priced cheap against our table.
- **PT-2026-11-24-05 · Hedge (HEDGE)** — BUY 1× Nov 30 145P @ mid 1.97 = $197. Entry cost $3. Protective put over the benchmark's 100 shares while the SEVERE cap stands; its cost is the measured price of the overlay's caution.
- **PT-2026-11-24-06 · One-day (D1)** — BUY 3× Nov 25 150P @ mid 1.52 = $456. Entry cost $50. Max risk $456 (0.46%). Thesis: 1-day call P(up) 44%, EV −0.7%. Resolves at the Wed Nov 25 close (expiry settlement).
- **PT-2026-11-24-07 · Income (INC)** — NO TRADE. Rule: no premium selling while the risk overlay is SEVERE (Policy-Risk 62, governance cluster unresolved). Recorded as a respected no-trade.

Equity at issue: $100,000 − $170 total entry costs = **$99,830** (all positions marked at entry mids, unrealized $0).
Open max risk (defined-risk slots): $908 + $716 + $404 + $456 = $2,484 (2.5% of starting equity), plus $197 hedge premium and the benchmark's $15,538 stock exposure.

---

# Account B — the $100 account (fractional shares, retail-app style)
Playbook: files/PAPER-TRADING.md, Account B section. Starting equity $100 (2026-11-24). Fractional shares to 4 decimals; single options contracts only, full cost ≤ 70% of equity; no spreads, no margin, no shorting. Same cost model as the main desk (fractional stock cost rounds to $0.00).

## Slate 2026-11-24 — issued Tue 2026-11-24 ~22:50 CST (first Account B run, manual)
Formulation state at issue: same PM-002 edition as the main slate (close $155.38; 1-week P(up) 43%, EV −0.9%; SEVERE CAP 35).

- **PB-2026-11-24-01 · Bench** — LONG 0.1609 NVDA @ $155.38 = $25.00. Cost $0.00 (fractional; spread cost under a cent). The small-account control: what $25 of "buy the dip" does from here. Held, no churn.
- **PB-2026-11-24-02 · Form** — BUY 1× Nov 30 135P @ mid 0.69 = $69.00. Entry cost $1.65. This is the formulation's bearish view in the only options shape that fits $100: the main desk's 150/140 spread costs $227 and is simply unavailable at this scale; the single far put is cruder and more tail-heavy (pays only below $135, −13.1%, inside our 80% band's lower half). Max risk $69.00 = 69% of starting equity — recorded plainly: at $100, the cheapest meaningful bearish contract eats most of the account. That is the small-account finding, not a sizing error.
- **Cash** — $4.35 uninvested. With EV negative and the cap SEVERE, cash is a position.

Equity at issue: $100.00 − $1.65 costs = **$98.35** (positions marked at entry: $25.00 + $69.00 + $4.35 cash).

### 2026-11-25 · audit annotation for PB-2026-11-24-02

The booked option consumed $70.65 including entry costs, exceeding the $70.00 limit by $0.65. The correct decision for this particular contract was no trade. Retain its actual paper marks and flag the position as an opening rule exception when assessing strategy results. The archive contains no full chain with which to establish whether a different contract would have qualified. The booked cash of $4.35 and equity of $98.35 reconcile. With the same $25.00 benchmark and this candidate declined, the comparison at inception is $75.00 cash and $100.00 equity.

---

# T-015 — Head-to-head earnings structure test (paper pilot, pre-registered 2026-11-25)
Protocol: hidden_files/head-to-head-earnings-test.md (frozen 2026-11-25, Jordan-approved). Two families anchored to the same implied-move edge strikes per name: H2H-LONG (long strangle) vs H2H-SHORT (iron condor, defined-risk only). Max risk target ≤ $500/position, hard ceiling $750, 1 contract per leg. Entries from the print-eve closing chain with full quote provenance, labeled mark-based simulations; both families close at the first desk run after the print; results at 1×/2×/3× costs. Pilot: N = 3 prints, no skill language, no formulation change.

Slate (fixed; no substitutions):
- **H2H-2026-12-01-MDB-L / -S** — MongoDB, prints Tue Dec 1 after close (scan implied ±17.2%, Dec 4 weekly expiry). Entry staged by the Dec 1 desk run from Dec 1's closing chain.
- **H2H-2026-12-02-CRM-L / -S** — Salesforce, prints Wed Dec 2 after close (scan implied ±11.6%, Dec 4 weekly expiry). Entry staged by the Dec 2 desk run from Dec 2's closing chain.
- **H2H-2026-12-02-RY-L / -S** — Royal Bank of Canada, prints Thu Dec 3 before open (scan implied ±5.3%, upper-bound read; Dec 18 monthly expiry — no weeklies). Entry staged by the Dec 2 desk run from Dec 2's closing chain.

Entries, marks, closes and family totals are appended under this section by the nightly desk runs.

---

## Run 2026-11-25 — Wed 2026-11-25 ~22:15 CST (scheduled desk run)
Formulation state at issue (ledger PM-001, issued 2026-11-25 22:00 CST): close $149.30 (Nov 25 session, −3.91% vs $155.38); 1-day (target Fri Nov 27 early close) P(up) 52%, EV +0.2%, 80% band $137–$163; 1-week (target Dec 3) P(up) 47%, EV −1.4%, 80% band $124–$172; Policy-Risk 68; risk overlay SEVERE CAP 35.
Quote provenance for all marks and entries below: Nasdaq delayed option-chain API (api.nasdaq.com/api/quote/NVDA/option-chain), fetched at the desk run; market timestamp = Nov 25 close (chain header "LAST TRADE: $149.3 (AS OF NOV 25, 2026)"); decision timestamp = 2026-11-25 ~22:15 CST. All option entries/marks below are mark-based simulations priced from these closing/delayed quotes; the archive cannot establish fill availability after the decision. Several delayed quotes are crossed by a cent (bid ≥ ask, noted per leg); for those legs the cost model floors the half-spread at $0.00 and charges the $0.65 fee only.
T-015: no action tonight — Nov 25 is outside the protocol's Dec 1, 2, 3, 4 and Dec 18 run dates.

### Main desk — marks at the Nov 25 close ($149.30)
- **PT-2026-11-24-01 · Benchmark (BH)** — LONG 100 @ $155.38 marked at the $149.30 close = $14,930. Unrealized −$608, −$613 net of the $5 entry cost. Held (perpetual control, no exit rule).
- **PT-2026-11-24-02 · Directional (DIR)** — Nov 30 150P bid 5.25 / ask 5.40 (mid 5.325); Nov 30 140P bid 1.79 / ask 1.78 (mid 1.785, crossed by $0.01). Spread mark 3.54 = $1,416 (4 contracts). Unrealized +$508 gross, +$459 net of $49 entry costs. Early-close check: 16% of max gain — hold.
- **PT-2026-11-24-03 · Implied twin (TWIN)** — Nov 30 155P bid 7.95 / ask 8.60 (mid 8.275); Nov 30 145P bid 3.05 / ask 3.20 (mid 3.125). Spread mark 5.15 = $1,030 (2 contracts). Unrealized +$314 gross, +$267 net of $47 entry costs. Early-close check: 24% of max gain — hold.
- **PT-2026-11-24-04 · Volatility (VOL)** — Nov 30 145P mid 3.125 + Nov 30 165C bid 0.80 / ask 0.81 (mid 0.805). Strangle mark 3.93 = $393. Unrealized −$11 gross, −$27 net of $16 entry costs. Hold.
- **PT-2026-11-24-05 · Hedge (HEDGE)** — Nov 30 145P mid 3.125 = $312.50. Unrealized +$115.50 gross, +$112.50 net of $3 entry costs. Held to its horizon.
- **PT-2026-11-24-06 · One-day (D1) — CLOSED at expiry settlement.** Nov 25 150P (final chain quote bid 0.71 / ask 0.82) settled at intrinsic value vs the $149.30 close: $0.70/sh = $210 (3 contracts). Gross P&L = $210 − $456 debit = −$246.00. Entry costs $50.00; exit costs per the cost model from the expiry quote (half the $0.11 spread = $5.50 + $0.65 fee, per contract ×3) = $18.45. **Net realized P&L −$314.45.** Scenario bucket: Bear — the close fell −3.91% on the day, inside the $143–$168 band carried at entry; the bearish put paid intrinsic but not enough to cover the debit and costs.

Main-desk equity before today's new slate: $100,000 − $115.95 total net P&L (realized −$314.45 + unrealized +$198.50) = **$99,884.05**.

### Main desk — slate 2026-11-25 (from PM-001; fills at chain mid minus modeled entry costs; mark-based simulations)
Benchmark: already open (PT-2026-11-24-01) — not re-bought.

- **PT-2026-11-25-01 · Directional (DIR)** — BUY 4× Nov 30 145P (bid 3.05 / ask 3.20, mid 3.125) / SELL 4× Nov 30 135P (bid 0.89 / ask 0.95, mid 0.92). Debit 2.205 = $882.00. Entry costs $47.20 (long leg $8.15 + short leg $3.65 per contract). Max risk $882.00 (0.88% of equity), max gain $3,118, breakeven $142.80. Thesis: 1-week EV −1.4%, P(up) 47% — bearish put spread with strikes from our scenario table (long strike just below spot, short strike near the Bear-bucket lower edge). Hold to expiry; early-close rules apply.
- **PT-2026-11-25-02 · Implied twin (TWIN)** — BUY 2× Nov 30 150P (bid 5.25 / ask 5.40, mid 5.325) / SELL 2× Nov 30 140P (bid 1.79 / ask 1.78, mid 1.785; crossed by $0.01, half-spread floored at $0 in the cost model). Debit 3.54 = $708.00. Entry costs $17.60 (long leg $8.15 + short leg $0.65 per contract). Max risk $708.00, max gain $1,292, breakeven $146.46. The market-implied, ATM-centered twin of PT-2026-11-25-01, same family and window.
- **PT-2026-11-25-03 · Volatility (VOL)** — BUY 1× Nov 30 145P (bid 3.05 / ask 3.20, mid 3.125) + BUY 1× Nov 30 165C (bid 0.80 / ask 0.81, mid 0.805), long strangle. Debit 3.93 = $393.00. Entry costs $9.30 ($8.15 + $1.15). Max risk $393.00 (0.39% of equity, under the 0.75% cap). Breakevens $141.07 / $168.93. Thesis: our 1-week 80% band ($124–$172, ~32% wide) is wider than the market-implied move carried in the editions (~13.2% each way) — tails cheap per our view, so long volatility.
- **PT-2026-11-25-04 · Hedge (HEDGE)** — BUY 1× Nov 30 140P (bid 1.79 / ask 1.78, mid 1.785; crossed by $0.01, half-spread floored at $0) = $178.50. Entry cost $0.65. Protective put over the benchmark's 100 shares while the SEVERE cap stands (strike ~6% below spot, matching the first slate's hedge offset); its cost is the measured price of the overlay's caution.
- **PT-2026-11-25-05 · One-day (D1)** — BUY 1× Nov 27 149C (bid 3.30 / ask 3.50, mid 3.40) = $340.00. Entry cost $10.65. Max risk $340.00 (0.34% of equity, under the 0.5% cap). Breakeven $152.40. Thesis: 1-day call flipped slightly bullish — P(up) 52%, EV +0.2% for the Fri Nov 27 early-close session (market closed Thu Nov 26) after the Nov 25 intraday reversal off $141.17 and a +1.29% after-hours print. Resolves at the Nov 27 close (expiry settlement).
- **PT-2026-11-25-06 · Income (INC)** — NO TRADE. Rule: no premium selling while the risk overlay is SEVERE (Policy-Risk 68, SEVERE CAP 35). Recorded as a respected no-trade.

Main-desk equity after today's slate: $99,884.05 − $85.40 new entry costs = **$99,798.65** (day change vs Nov 24's $99,830: −$31.35; since start: −$201.35).
Open max risk added today (defined-risk slots): $882 + $708 + $393 + $340 = $2,323, plus $178.50 hedge premium. Carried open defined-risk from Nov 24 (ex-D1, now closed): $908 + $716 + $404, plus $197 hedge premium and the $14,930 benchmark stock mark.

### Account B — run 2026-11-25 (PB- section of this run)
Marks at the Nov 25 close ($149.30); option quote source and timestamps as in the main-desk header above (Nasdaq delayed chain, Nov 25 close; decision ~22:15 CST 2026-11-25). Mark-based simulation.
- **PB-2026-11-24-01 · Bench** — LONG 0.1609 NVDA marked at $149.30 = $24.02. Unrealized −$0.98. Held — no churn, no top-ups.
- **PB-2026-11-24-02 · Form** — Nov 30 135P bid 0.89 / ask 0.95, mid 0.92 = $92.00. Unrealized +$23.00 gross, +$21.35 net of the $1.65 entry cost. (Opening rule exception from the 2026-11-25 audit annotation still stands against this position's entry; its marks are retained as booked.)
- **Form slot:** occupied by PB-2026-11-24-02 — no new Form contract tonight, so no check_form.py pre-entry check was required or run. Cash stays a position.
- **Cash** — $4.35 uninvested.

Account B equity: $24.02 + $92.00 + $4.35 = **$120.37** (day change vs Nov 24's $98.35: +$22.02; since start: +$20.37).

---

## Run 2026-11-26 — Thu 2026-11-26 ~22:15 CST (scheduled desk run; Thanksgiving — market closed)
Formulation state at issue (ledger PM-001, issued 2026-11-26 22:00 CST): spot basis $149.30 close Nov 25 (market closed Thu Nov 26); 1-day (target Fri Nov 27 early close) P(up) 52%, EV +0.5%, 80% band $137–$163; 1-week (target Dec 3) P(up) 47%, EV −1.2%, 80% band $124–$172; Policy-Risk 72; risk overlay SEVERE CAP 35.
Quote provenance for all marks and entries below: Nasdaq delayed option-chain API (api.nasdaq.com/api/quote/NVDA/option-chain), fetched at the desk run; market timestamp = Nov 25 close (chain header "LAST TRADE: $149.3 (AS OF NOV 25, 2026)") — there was no Nov 26 session, so tonight's chain is the Nov 25 closing chain, unchanged; decision timestamp = 2026-11-26 ~22:15 CST. All option entries/marks below are mark-based simulations priced from these closing/delayed quotes; the archive cannot establish fill availability after the decision. Several delayed quotes are crossed by a cent (bid ≥ ask, noted per leg); for those legs the cost model floors the half-spread at $0.00 and charges the $0.65 fee only. Because spot and quotes are unchanged, all marks are unchanged from the Nov 25 run, and tonight's new slate overlaps the Nov 25 slate's windows and expiries (same target sessions) — effective N rises by less than the raw count.
T-015: no action tonight — Nov 26 is outside the protocol's Dec 1, 2, 3, 4 and Dec 18 run dates.

### Main desk — marks at the Nov 25 close carried through Nov 26 ($149.30; no Nov 26 session)
- **PT-2026-11-24-01 · Benchmark (BH)** — LONG 100 @ $155.38 marked at $149.30 = $14,930. Unrealized −$608, −$613 net of the $5 entry cost. Held (perpetual control, no exit rule).
- **PT-2026-11-24-02 · Directional (DIR)** — Nov 30 150P bid 5.25 / ask 5.40 (mid 5.325); Nov 30 140P bid 1.79 / ask 1.78 (mid 1.785, crossed by $0.01). Spread mark 3.54 = $1,416 (4 contracts). Unrealized +$508 gross, +$459 net of $49 entry costs. Early-close check: 16% of max gain — hold.
- **PT-2026-11-24-03 · Implied twin (TWIN)** — Nov 30 155P bid 7.95 / ask 8.60 (mid 8.275); Nov 30 145P bid 3.05 / ask 3.20 (mid 3.125). Spread mark 5.15 = $1,030 (2 contracts). Unrealized +$314 gross, +$267 net of $47 entry costs. Early-close check: 24% of max gain — hold.
- **PT-2026-11-24-04 · Volatility (VOL)** — Nov 30 145P mid 3.125 + Nov 30 165C bid 0.80 / ask 0.81 (mid 0.805). Strangle mark 3.93 = $393. Unrealized −$11 gross, −$27 net of $16 entry costs. Hold.
- **PT-2026-11-24-05 · Hedge (HEDGE)** — Nov 30 145P mid 3.125 = $312.50. Unrealized +$115.50 gross, +$112.50 net of $3 entry costs. Held to its horizon.
- **PT-2026-11-25-01 · Directional (DIR)** — Nov 30 145P mid 3.125 / Nov 30 135P mid 0.92. Spread mark 2.205 = $882 (4 contracts). Unrealized $0 gross, −$47.20 net of entry costs. Hold.
- **PT-2026-11-25-02 · Implied twin (TWIN)** — Nov 30 150P mid 5.325 / Nov 30 140P mid 1.785 (crossed by $0.01). Spread mark 3.54 = $708 (2 contracts). Unrealized $0 gross, −$17.60 net of entry costs. Hold.
- **PT-2026-11-25-03 · Volatility (VOL)** — Nov 30 145P mid 3.125 + Nov 30 165C mid 0.805. Strangle mark 3.93 = $393. Unrealized $0 gross, −$9.30 net of entry costs. Hold.
- **PT-2026-11-25-04 · Hedge (HEDGE)** — Nov 30 140P mid 1.785 = $178.50. Unrealized $0 gross, −$0.65 net of entry costs. Held to its horizon.
- **PT-2026-11-25-05 · One-day (D1)** — Nov 27 149C bid 3.30 / ask 3.50 (mid 3.40) = $340. Unrealized $0 gross, −$10.65 net of entry costs. Expires Fri Nov 27 (early close); 0% of max gain — hold to expiry settlement.
- No position expired today (no Nov 26 expiry exists) and no early-close rule triggered. No closes tonight.

Main-desk equity before today's new slate: **$99,798.65** (unchanged from the Nov 25 run — same close, same marks; realized −$314.45 on PT-2026-11-24-06 plus open net marks +$113.10).

### Main desk — slate 2026-11-26 (from PM-001 2026-11-26; fills at chain mid minus modeled entry costs; mark-based simulations)
Benchmark: already open (PT-2026-11-24-01) — not re-bought.

- **PT-2026-11-26-01 · Directional (DIR)** — BUY 4× Nov 30 145P (bid 3.05 / ask 3.20, mid 3.125) / SELL 4× Nov 30 135P (bid 0.89 / ask 0.95, mid 0.92). Debit 2.205 = $882.00. Entry costs $47.20 (long leg $8.15 + short leg $3.65 per contract). Max risk $882.00 (0.88% of equity), max gain $3,118, breakeven $142.80. Thesis: 1-week EV −1.2%, P(up) 47% — bearish put spread, long strike just below spot, short strike near the Bear-bucket lower edge. Hold to expiry; early-close rules apply.
- **PT-2026-11-26-02 · Implied twin (TWIN)** — BUY 2× Nov 30 150P (bid 5.25 / ask 5.40, mid 5.325) / SELL 2× Nov 30 140P (bid 1.79 / ask 1.78, mid 1.785; crossed by $0.01, half-spread floored at $0 in the cost model). Debit 3.54 = $708.00. Entry costs $17.60 (long leg $8.15 + short leg $0.65 per contract). Max risk $708.00, max gain $1,292, breakeven $146.46. The market-implied, ATM-centered twin of PT-2026-11-26-01, same family and window.
- **PT-2026-11-26-03 · Volatility (VOL)** — BUY 1× Nov 30 145P (bid 3.05 / ask 3.20, mid 3.125) + BUY 1× Nov 30 165C (bid 0.80 / ask 0.81, mid 0.805), long strangle. Debit 3.93 = $393.00. Entry costs $9.30 ($8.15 + $1.15). Max risk $393.00 (0.39% of equity, under the 0.75% cap). Breakevens $141.07 / $168.93. Thesis: our 1-week 80% band ($124–$172, ~32% wide) is wider than the market-implied move carried in the editions (~13.2% each way) — tails cheap per our view, so long volatility.
- **PT-2026-11-26-04 · Hedge (HEDGE)** — BUY 1× Nov 30 140P (bid 1.79 / ask 1.78, mid 1.785; crossed by $0.01, half-spread floored at $0) = $178.50. Entry cost $0.65. Protective put over the benchmark's 100 shares while the SEVERE cap stands (strike ~6% below spot); its cost is the measured price of the overlay's caution.
- **PT-2026-11-26-05 · One-day (D1)** — BUY 1× Nov 27 149C (bid 3.30 / ask 3.50, mid 3.40) = $340.00. Entry cost $10.65. Max risk $340.00 (0.34% of equity, under the 0.5% cap). Breakeven $152.40. Thesis: 1-day call P(up) 52%, EV +0.5% for the Fri Nov 27 early-close session. Resolves at the Nov 27 close (expiry settlement).
- **PT-2026-11-26-06 · Income (INC)** — NO TRADE. Rule: no premium selling while the risk overlay is SEVERE (Policy-Risk 72, SEVERE CAP 35). Recorded as a respected no-trade.

Main-desk equity after today's slate: $99,798.65 − $85.40 new entry costs = **$99,713.25** (day change vs Nov 25's $99,798.65: −$85.40, all entry costs on a no-session day; since start: −$286.75).
Open max risk added today (defined-risk slots): $882 + $708 + $393 + $340 = $2,323, plus $178.50 hedge premium. Carried open defined-risk from Nov 24–25 slates: $908 + $716 + $404 + $882 + $708 + $393 + $340, plus $197 + $178.50 hedge premiums and the $14,930 benchmark stock mark.

### Account B — run 2026-11-26 (PB- section of this run)
Marks at the Nov 25 close carried through Nov 26 ($149.30; no Nov 26 session); option quote source and timestamps as in the main-desk header above (Nasdaq delayed chain, Nov 25 close; decision ~22:15 CST 2026-11-26). Mark-based simulation.
- **PB-2026-11-24-01 · Bench** — LONG 0.1609 NVDA marked at $149.30 = $24.02. Unrealized −$0.98. Held — no churn, no top-ups.
- **PB-2026-11-24-02 · Form** — Nov 30 135P bid 0.89 / ask 0.95, mid 0.92 = $92.00. Unrealized +$23.00 gross, +$21.35 net of the $1.65 entry cost. (Opening rule exception from the 2026-11-25 audit annotation still stands against this position's entry; its marks are retained as booked.)
- **Form slot:** occupied by PB-2026-11-24-02 — no new Form contract tonight, so no check_form.py pre-entry check was required or run. Cash stays a position.
- **Cash** — $4.35 uninvested.

Account B equity: $24.02 + $92.00 + $4.35 = **$120.37** (day change vs Nov 25's $120.37: $0.00 — no session today; since start: +$20.37).

---

## Run 2026-11-27 — Fri 2026-11-27 ~22:15 CST (scheduled desk run; Friday early close 13:00 ET)
Formulation state at issue (ledger PM-001, issued 2026-11-27 22:00 CST): close $150.49 (Nov 27 early-close session, +0.80% vs $149.30); 1-day (target Mon Nov 30) P(up) 52%, EV +0.4%, 80% band $138–$165; 1-week (target Dec 4) P(up) 48%, EV −1.0%, 80% band $124–$173; Policy-Risk 72; risk overlay SEVERE CAP 35.
Quote provenance for all marks and entries below: Nasdaq delayed option-chain API (api.nasdaq.com/api/quote/NVDA/option-chain), fetched at the desk run; market timestamp = Nov 27 close (chain header "LAST TRADE: $150.49 (AS OF NOV 27, 2026)"); decision timestamp = 2026-11-27 ~22:15 CST. All option entries/marks below are mark-based simulations priced from these closing/delayed quotes; the archive cannot establish fill availability after the decision. The chain returned only Nov 27 and Nov 30 expiries, so the 1-week slots use the Nov 30 expiry as in the prior slates. Several delayed quotes are crossed (bid ≥ ask, noted per leg); for those legs the cost model floors the half-spread at $0.00 and charges the $0.65 fee only.
T-015: no action tonight — Nov 27 is outside the protocol's Dec 1, 2, 3, 4 and Dec 18 run dates.

### Main desk — marks at the Nov 27 close ($150.49)
- **PT-2026-11-24-01 · Benchmark (BH)** — LONG 100 @ $155.38 marked at the $150.49 close = $15,049. Unrealized −$489 gross, −$494 net of the $5 entry cost. Held (perpetual control, no exit rule).
- **PT-2026-11-24-02 · Directional (DIR)** — Nov 30 150P bid 2.92 / ask 3.05 (mid 2.985); Nov 30 140P bid 0.46 / ask 0.46 (mid 0.46). Spread mark 2.525 = $1,010 (4 contracts). Unrealized +$102 gross, +$53 net of $49 entry costs. Early-close check: 3% of max gain — hold.
- **PT-2026-11-24-03 · Implied twin (TWIN)** — Nov 30 155P bid 5.90 / ask 6.00 (mid 5.95); Nov 30 145P bid 1.20 / ask 1.25 (mid 1.225). Spread mark 4.725 = $945 (2 contracts). Unrealized +$229 gross, +$182 net of $47 entry costs. Early-close check: 18% of max gain — hold.
- **PT-2026-11-24-04 · Volatility (VOL)** — Nov 30 145P mid 1.225 + Nov 30 165C bid 0.24 / ask 0.26 (mid 0.25). Strangle mark 1.475 = $147.50. Unrealized −$256.50 gross, −$272.50 net of $16 entry costs. Hold.
- **PT-2026-11-24-05 · Hedge (HEDGE)** — Nov 30 145P mid 1.225 = $122.50. Unrealized −$74.50 gross, −$77.50 net of $3 entry costs. Held to its horizon.
- **PT-2026-11-25-01 · Directional (DIR)** — Nov 30 145P mid 1.225 / Nov 30 135P bid 0.19 / ask 0.19 (mid 0.19). Spread mark 1.035 = $414 (4 contracts). Unrealized −$468 gross, −$515.20 net of entry costs. Hold.
- **PT-2026-11-25-02 · Implied twin (TWIN)** — Nov 30 150P mid 2.985 / Nov 30 140P mid 0.46. Spread mark 2.525 = $505 (2 contracts). Unrealized −$203 gross, −$220.60 net of entry costs. Hold.
- **PT-2026-11-25-03 · Volatility (VOL)** — Nov 30 145P mid 1.225 + Nov 30 165C mid 0.25. Strangle mark 1.475 = $147.50. Unrealized −$245.50 gross, −$254.80 net of entry costs. Hold.
- **PT-2026-11-25-04 · Hedge (HEDGE)** — Nov 30 140P mid 0.46 = $46.00. Unrealized −$132.50 gross, −$133.15 net of entry costs. Held to its horizon.
- **PT-2026-11-25-05 · One-day (D1) — CLOSED at expiry settlement.** Nov 27 149C (final chain quote bid 1.31 / ask 1.38) settled at intrinsic value vs the $150.49 close: $1.49/sh = $149.00 (1 contract). Gross P&L = $149.00 − $340.00 debit = −$191.00. Entry costs $10.65; exit costs per the cost model from the expiry quote (half the $0.07 spread = $3.50 + $0.65 fee) = $4.15. **Net realized P&L −$205.80.** Scenario bucket: Base — the close rose +0.80% on the day, inside the entry editions' bands; the call paid intrinsic but not enough to cover the debit and costs.
- **PT-2026-11-26-01 · Directional (DIR)** — Nov 30 145P mid 1.225 / Nov 30 135P mid 0.19. Spread mark 1.035 = $414 (4 contracts). Unrealized −$468 gross, −$515.20 net of entry costs. Hold.
- **PT-2026-11-26-02 · Implied twin (TWIN)** — Nov 30 150P mid 2.985 / Nov 30 140P mid 0.46. Spread mark 2.525 = $505 (2 contracts). Unrealized −$203 gross, −$220.60 net of entry costs. Hold.
- **PT-2026-11-26-03 · Volatility (VOL)** — Nov 30 145P mid 1.225 + Nov 30 165C mid 0.25. Strangle mark 1.475 = $147.50. Unrealized −$245.50 gross, −$254.80 net of entry costs. Hold.
- **PT-2026-11-26-04 · Hedge (HEDGE)** — Nov 30 140P mid 0.46 = $46.00. Unrealized −$132.50 gross, −$133.15 net of entry costs. Held to its horizon.
- **PT-2026-11-26-05 · One-day (D1) — CLOSED at expiry settlement.** Nov 27 149C (final chain quote bid 1.31 / ask 1.38) settled at intrinsic value vs the $150.49 close: $1.49/sh = $149.00 (1 contract). Gross P&L = $149.00 − $340.00 debit = −$191.00. Entry costs $10.65; exit costs $4.15 (as PT-2026-11-25-05). **Net realized P&L −$205.80.** Scenario bucket: Base (+0.80% day), as above.

Main-desk equity before today's new slate: $100,000 − $3,582.55 total net P&L (realized −$726.05 including the earlier D1 close, plus open net marks −$2,856.50) = **$96,417.45**.

### Main desk — slate 2026-11-27 (from PM-001 2026-11-27; fills at chain mid minus modeled entry costs; mark-based simulations)
Benchmark: already open (PT-2026-11-24-01) — not re-bought.

- **PT-2026-11-27-01 · Directional (DIR)** — BUY 4× Nov 30 145P (bid 1.20 / ask 1.25, mid 1.225) / SELL 4× Nov 30 135P (bid 0.19 / ask 0.19, mid 0.19). Debit 1.035 = $414.00. Entry costs $15.20 (long leg $3.15 + short leg $0.65 per contract). Max risk $414.00 (0.43% of equity, under the 1% cap), max gain $3,586, breakeven $143.97. Thesis: 1-week EV −1.0%, P(up) 48% — bearish put spread, long strike just below spot, short strike near the Bear-bucket lower edge. Hold to expiry; early-close rules apply.
- **PT-2026-11-27-02 · Implied twin (TWIN)** — BUY 2× Nov 30 150P (bid 2.92 / ask 3.05, mid 2.985) / SELL 2× Nov 30 140P (bid 0.46 / ask 0.46, mid 0.46). Debit 2.525 = $505.00. Entry costs $15.60 (long leg $7.15 + short leg $0.65 per contract). Max risk $505.00, max gain $1,495, breakeven $147.48. The market-implied, ATM-centered twin of PT-2026-11-27-01, same family and window.
- **PT-2026-11-27-03 · Volatility (VOL)** — BUY 1× Nov 30 145P (bid 1.20 / ask 1.25, mid 1.225) + BUY 1× Nov 30 165C (bid 0.24 / ask 0.26, mid 0.25), long strangle. Debit 1.475 = $147.50. Entry costs $4.80 ($3.15 + $1.65). Max risk $147.50 (0.15% of equity, under the 0.75% cap). Breakevens $143.53 / $166.48. Thesis: our 1-week 80% band ($124–$173, ~33% wide) is wider than the market-implied move carried in the editions (~13.2% each way) — tails cheap per our view, so long volatility.
- **PT-2026-11-27-04 · Hedge (HEDGE)** — BUY 1× Nov 30 140P (bid 0.46 / ask 0.46, mid 0.46) = $46.00. Entry cost $0.65. Protective put over the benchmark's 100 shares while the SEVERE cap stands (strike ~7% below spot); its cost is the measured price of the overlay's caution.
- **PT-2026-11-27-05 · One-day (D1)** — BUY 1× Nov 30 150C (bid 3.45 / ask 3.35, mid 3.40; crossed by $0.10, half-spread floored at $0 in the cost model) = $340.00. Entry cost $0.65. Max risk $340.00 (0.35% of equity, under the 0.5% cap). Breakeven $153.40. Thesis: 1-day call P(up) 52%, EV +0.4% for the Mon Nov 30 session. Resolves at the Nov 30 close (expiry settlement).
- **PT-2026-11-27-06 · Income (INC)** — NO TRADE. Rule: no premium selling while the risk overlay is SEVERE (Policy-Risk 72, SEVERE CAP 35). Recorded as a respected no-trade.

Main-desk equity after today's slate: $96,417.45 − $36.90 new entry costs = **$96,380.55** (day change vs Nov 26's $99,713.25: −$3,332.70; since start: −$3,619.45).
Open max risk added today (defined-risk slots): $414 + $505 + $147.50 + $340 = $1,406.50, plus $46.00 hedge premium. Carried open defined-risk from Nov 24–26 slates (ex the two D1s closed today): $908 + $716 + $404 + $882 + $708 + $393 + $882 + $708 + $393, plus $197 + $178.50 + $178.50 hedge premiums and the $15,049 benchmark stock mark. All Nov 30 structures expire Monday — the next desk run settles them.

### Account B — run 2026-11-27 (PB- section of this run)
Marks at the Nov 27 close ($150.49); option quote source and timestamps as in the main-desk header above (Nasdaq delayed chain, Nov 27 close; decision ~22:15 CST 2026-11-27). Mark-based simulation.
- **PB-2026-11-24-01 · Bench** — LONG 0.1609 NVDA marked at $150.49 = $24.21. Unrealized −$0.79. Held — no churn, no top-ups.
- **PB-2026-11-24-02 · Form** — Nov 30 135P bid 0.19 / ask 0.19, mid 0.19 = $19.00. Unrealized −$50.00 gross, −$51.65 net of the $1.65 entry cost. (Opening rule exception from the 2026-11-25 audit annotation still stands against this position's entry; its marks are retained as booked.)
- **Form slot:** occupied by PB-2026-11-24-02 — no new Form contract tonight, so no check_form.py pre-entry check was required or run. Cash stays a position.
- **Cash** — $4.35 uninvested.

Account B equity: $24.21 + $19.00 + $4.35 = **$47.56** (day change vs Nov 26's $120.37: −$72.81; since start: −$52.44).
- **PB-2026-11-24-01 · BENCH** — mark (op OP-b13b62618aa09791c828, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) —  {"entryCost": 0.0, "mark": 24.213841}
- **none · BENCH** — no-trade (op OP-fd0620fc13a501703d31, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) — Bench already held — no churn (rule 24)
- **2026-11-28 · EQUITY** — mark (op OP-06c2fea7270fade9b157, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) — Account B equity: founding $25.00 Bench (Q8), Form marks net of trade costs via cash, marked daily with the main desk (rules 24-29; D-1) {"equity": 47.56, "equityBeforeSlate": 47.56}
- **PB-2026-11-24-02 · FORM** — mark (op OP-46bafcd8cdb1c9374753, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) —  {"entryCost": 1.65, "mark": 19.0}
- **none · FORM** — no-trade (op OP-4768baf770d2938586e5, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) — Form slot occupied — cash stays a position
- **PT-2026-11-24-01 · BH** — mark (op OP-83f6d8679efec1f81ab7, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) —  {"entryCost": 5.0, "mark": 15049.0}
- **none · BH** — no-trade (op OP-7ad077140619d3d09ef6, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) — benchmark already open — held, not re-bought
- **D1-2026-11-28-2026-11-30-150C1x1 · D1** — entry (op OP-86f9543a5fac1cc94338, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) — agent-proposed structure, validated and executed mechanically (D-3); costs per D-1 {"contracts": 1, "debit": 3.4, "entryCost": 0.65, "maxRisk": 340.0}
- **PT-2026-11-27-05 · D1** — mark (op OP-5a86b83c5ccf560c4e20, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) —  {"entryCost": 0.65, "mark": 340.0}
- **DIR-2026-11-28-2026-11-30-145P1-135P-1x4 · DIR** — entry (op OP-6274ab8f56db18780dbd, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) — agent-proposed structure, validated and executed mechanically (D-3); costs per D-1 {"contracts": 4, "debit": 1.035, "entryCost": 15.2, "maxRisk": 414.0}
- **PT-2026-11-24-02 · DIR** — mark (op OP-cd510f7647a1f4897f88, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) —  {"entryCost": 49.0, "mark": 1010.0}
- **PT-2026-11-25-01 · DIR** — mark (op OP-345a19290060af0dd4d8, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) —  {"entryCost": 47.2, "mark": 414.0}
- **PT-2026-11-26-01 · DIR** — mark (op OP-a15383eb53306c8f8a86, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) —  {"entryCost": 47.2, "mark": 414.0}
- **PT-2026-11-27-01 · DIR** — mark (op OP-66ffc352550452fc2eb7, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) —  {"entryCost": 15.2, "mark": 414.0}
- **2026-11-28 · EQUITY** — mark (op OP-8053b0a3de5ddf3d15f5, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) — equity marked once daily at the close (rule 2); realized P&L net of costs booked, open entry costs deducted (D-1) {"equity": 96343.65, "equityBeforeSlate": 96380.55}
- **HEDGE-2026-11-28-140.0P · HEDGE** — entry (op OP-fafca3dea4dbf36a445f, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) — protective put, strike nearest 0.93x spot (Q5); premium recorded, no cap in playbook {"contracts": 1, "debit": 0.46, "entryCost": 0.65, "premium": 46.0}
- **PT-2026-11-24-05 · HEDGE** — mark (op OP-6253b55a3d82948b4fbb, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) —  {"entryCost": 3.0, "mark": 122.5}
- **PT-2026-11-25-04 · HEDGE** — mark (op OP-a14cdd60adc896bcafea, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) —  {"entryCost": 0.65, "mark": 46.0}
- **PT-2026-11-26-04 · HEDGE** — mark (op OP-6e1244896a20b662d53e, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) —  {"entryCost": 0.65, "mark": 46.0}
- **PT-2026-11-27-04 · HEDGE** — mark (op OP-d173d5280fef9046ed68, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) —  {"entryCost": 0.65, "mark": 46.0}
- **none · INC** — no-trade (op OP-3bd997e780a2b258c1d9, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) — risk overlay SEVERE: desk sells no premium (Q1 disposition)
- **2026-11-28 · PUBLISH** — publish (op OP-ce98a2b3ab1f7fb9cc29, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) — durable outbox publication; reconcile vs /api/data (contract 2.3)
- **TWIN-2026-11-28-2026-11-30-150P1-140P-1x2 · TWIN** — entry (op OP-0708879e8c0f050d0054, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) — agent-proposed structure, validated and executed mechanically (D-3); costs per D-1 {"contracts": 2, "debit": 2.525, "entryCost": 15.6, "maxRisk": 505.0}
- **PT-2026-11-24-03 · TWIN** — mark (op OP-cf8cbecbb259906a9448, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) —  {"entryCost": 47.0, "mark": 945.0}
- **PT-2026-11-25-02 · TWIN** — mark (op OP-afe2a5b699e87ba5077c, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) —  {"entryCost": 17.6, "mark": 505.0}
- **PT-2026-11-26-02 · TWIN** — mark (op OP-4d009e0b94e76f637fe5, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) —  {"entryCost": 17.6, "mark": 505.0}
- **PT-2026-11-27-02 · TWIN** — mark (op OP-e8089f322ef460ab82f2, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) —  {"entryCost": 15.6, "mark": 505.0}
- **VOL-2026-11-28-2026-11-30-145P1-165C1x1 · VOL** — entry (op OP-b13e2fba26dccb61eb7f, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) — agent-proposed structure, validated and executed mechanically (D-3); costs per D-1 {"contracts": 1, "debit": 1.475, "entryCost": 4.8, "maxRisk": 147.5}
- **PT-2026-11-24-04 · VOL** — mark (op OP-8109e21987177bbb6025, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) —  {"entryCost": 16.0, "mark": 147.5}
- **PT-2026-11-25-03 · VOL** — mark (op OP-ae73815380c655959653, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) —  {"entryCost": 9.3, "mark": 147.5}
- **PT-2026-11-26-03 · VOL** — mark (op OP-f2592d0249f8e4cd727a, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) —  {"entryCost": 9.3, "mark": 147.5}
- **PT-2026-11-27-03 · VOL** — mark (op OP-ed668c82689c72dab4c6, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) —  {"entryCost": 4.8, "mark": 147.5}

## Correction note — 2026-11-29 (audit item T3-F8, BH benchmark entry cost)

Correction note (appended 2026-11-29 under Jordan's 2026-11-29 fix-all order, closing audit item T3-F8; the original entry above is NOT edited): the BH benchmark entry (PT-2026-11-24-01, 100 shares at $155.38) was booked with an entry cost of $5.00. The executor cost-model arithmetic for the same entry is $5.11 — half-spread of about $0.02 per share ($2.00 on 100 shares) plus 0.02% impact ($3.11 on 100 shares at $155.38) — a difference of $0.11. Going forward the canonical figure is the executor formula (stock_cost: $0.02 per share half-spread plus 0.02% impact). Booked equity is unchanged: every equity walk reconciles via the carried recorded entryCost ($5.00 for this entry), so no booked number moves.
- **REVERSAL-DIR-2026-11-28-2026-11-30-145P1-135P-1x4 · DIR** — reversal (op OP-005be9fe2935bb585c35, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) — reversal of duplicate entry OP-6274ab8f56db18780dbd (2026-11-28 Saturday non-session slate, T3-F7): position closed by compensation and its entry cost credited back; original record stands, append-only {"reversedEntryCost": 15.2, "reversesOpId": "OP-6274ab8f56db18780dbd"}
- **REVERSAL-TWIN-2026-11-28-2026-11-30-150P1-140P-1x2 · TWIN** — reversal (op OP-790ef4791bbcbb9f0454, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) — reversal of duplicate entry OP-0708879e8c0f050d0054 (2026-11-28 Saturday non-session slate, T3-F7): position closed by compensation and its entry cost credited back; original record stands, append-only {"reversedEntryCost": 15.6, "reversesOpId": "OP-0708879e8c0f050d0054"}
- **REVERSAL-VOL-2026-11-28-2026-11-30-145P1-165C1x1 · VOL** — reversal (op OP-4f6d2dd01d638fe3903e, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) — reversal of duplicate entry OP-b13e2fba26dccb61eb7f (2026-11-28 Saturday non-session slate, T3-F7): position closed by compensation and its entry cost credited back; original record stands, append-only {"reversedEntryCost": 4.8, "reversesOpId": "OP-b13e2fba26dccb61eb7f"}
- **REVERSAL-D1-2026-11-28-2026-11-30-150C1x1 · D1** — reversal (op OP-5aadbdcb87878607e561, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) — reversal of duplicate entry OP-86f9543a5fac1cc94338 (2026-11-28 Saturday non-session slate, T3-F7): position closed by compensation and its entry cost credited back; original record stands, append-only {"reversedEntryCost": 0.65, "reversesOpId": "OP-86f9543a5fac1cc94338"}
- **REVERSAL-HEDGE-2026-11-28-140.0P · HEDGE** — reversal (op OP-f1ee0aec049c15df20df, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) — reversal of duplicate entry OP-fafca3dea4dbf36a445f (2026-11-28 Saturday non-session slate, T3-F7): position closed by compensation and its entry cost credited back; original record stands, append-only {"reversedEntryCost": 0.65, "reversesOpId": "OP-fafca3dea4dbf36a445f"}
- **2026-11-29 · EQUITY** — mark (op OP-4c86591ad69cef22c45d, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) — equity restated by the 2026-11-29 reversal of the five duplicate Nov 28 entries: $96343.65 + $36.90 credited entry costs = $96380.55 (T3-F7; append-only correction, no history rewritten) {"equity": 96380.55, "equityBeforeSlate": 96343.65}
- **2026-11-29-superseding-OP-ce98a2b3ab1f7fb9cc29 · PUBLISH** — publish (op OP-90fcf0addee0ea670453, rules playbook-v1.0+contract-2026-11-28-d1d4-f3) — fresh publication minted from current state, superseding bricked outbox entry OP-ce98a2b3ab1f7fb9cc29 (superseded under the 2026-11-29 audit fix program, step 3); the stale entry was never published (T3-F6) {"supersedes": "OP-ce98a2b3ab1f7fb9cc29"}
