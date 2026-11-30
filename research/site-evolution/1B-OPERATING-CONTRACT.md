# 1B Operating Contract — bounded operating migration

**Date:** 2026-11-28
**Release:** 1B (Sol 6.2 review §8: one canonical packet and projection path,
enforced validation, retained snapshots, software execution of the current desk
rules).
**Program steps covered:** 11 (canonical record per domain), 12 (partial-failure
recovery), 13 (boundary validation), 14 (cadence-observability audit).
**Authority:** This contract is written so a later build wave can implement
against it without further design decisions. Where the playbook does not specify
behavior, §5 records a policy question — the implementing agent may not fill it
in silently (Sol review §1). Economic rules and historical records stay frozen;
this contract authorizes changes to the executor only, with one active writer
and a tested handoff (Sol review §2).

Playbook under contract: `files/PAPER-TRADING.md` v1.0 (adopted 2026-11-24),
plus the frozen T-015 protocol in `hidden_files/head-to-head-earnings-test.md`
(registered 2026-11-25). Data rights for every input are governed by
`files/DATA-RIGHTS-REGISTER.md` (2026-11-28).

---

## 1. Canonical record per domain (step 11)

| Domain | Canonical record | Everything else is |
|---|---|---|
| Forecasts / editions | The SQLite forecast book: `hidden_files/forecast-book/watch.sqlite` | Projections and renderings |
| Paper desk (main $100,000 desk, Account B $100 desk, T-015 families) | `hidden_files/paper-trade-ledger.md` (append-only; entries appended, resolutions appended under them, never edited) | Projections and renderings |
| Public website state | **No canonical role.** The site's Durable Object is a PROJECTION only. | — |

Rules:

1. **A website overwrite must never become a historical trade/forecast edit.**
   No write path runs from the site, its Durable Object, or any published JSON
   back into the forecast book or the paper-trade ledger. If the projection and
   the canonical record disagree, the canonical record wins and the projection
   is rebuilt from it.
2. **Snapshots and rule versions are part of the record.** Each forecast/edition
   record retains its issue input snapshot and the formulation version that
   produced it. Each desk entry/exit retains its input snapshot (chain
   bid/ask per leg, spot/close, source, market and decision timestamps, cost
   model version) and the playbook/protocol version in force. A record without
   its snapshot and rule version is incomplete and may not be scored.
3. **A latest-chain cache is not a research archive.** Caches hold the latest
   observation for freshness display only. Research, scoring, and replay read
   the retained per-record snapshots, never the cache. Overwriting a cache
   entry destroys nothing canonical; overwriting a snapshot is prohibited.
4. **One active writer per canonical record.** Shadow computation (§2.4) reads
   canonical records and writes only to its own comparison store. Cutover names
   a single instant after which the new executor is the sole writer; before
   that instant the existing process is the sole writer. Two writers appending
   official results is a contract violation, not a race to be reconciled later.
5. Identity is software-owned: forecast IDs, ledger entry IDs (including
   Account B `PB-` IDs and T-015 `H2H-` IDs), and operation IDs (§2) are
   minted and checked by code. The agent proposes interpretations and uncertain
   inputs with cited evidence; deterministic code applies declared
   transformations and records the formulation version and input packet
   (Sol review §1).

## 2. Partial-failure recovery (step 12)

Registration, ledger append, scoring, and remote publication span different
stores. The contract pattern is one local canonical journal with a durable
outbox; no distributed platform is required.

### 2.1 Stable operation IDs

- Every desk/book operation carries a **stable operation ID**, minted before
  the operation's first side effect and recorded with the operation: forecast
  registration, edition issue, desk entry, desk exit/mark, Account B Form
  check + entry, T-015 entry/exit, scoring append, and publication.
- The ID is a function of the operation's identity (domain + record ID +
  transition), never of wall-clock retry time, so a retry computes the same ID.

### 2.2 Replay-safe transitions

- Re-running an operation with the same ID is a **no-op or a detected
  conflict, never a duplicate**: if the recorded inputs match, the transition
  returns the existing result without appending again; if the inputs differ
  under the same ID, the operation halts as a conflict and surfaces for
  disposition — it does not overwrite and does not append a second record.
- State transitions are append-only. A position opened once can be published
  twice only as the same projection rebuilt from the same canonical record —
  never as two ledger events.

### 2.3 Durable outbox for publications

Publication follows exactly: **record intent → publish → read-back receipt
reconciled against `/api/data`**.

1. Before any remote publish, the executor appends a pending-publication entry
   to the durable outbox: operation ID, canonical record reference(s), payload
   hash, and intended target.
2. The publish call is made. Its HTTP/API success response alone is not a
   receipt.
3. The executor reads back the published state from `/api/data` and reconciles
   it row by row against the canonical records (forecast ID, horizon,
   probabilities, bands, desk rows). Only a matching read-back marks the
   outbox entry delivered. A mismatch or a failed read-back leaves the entry
   pending and visible; it is never silently dropped.
4. **Crash between ledger append and publish must be recoverable by replaying
   the outbox, never by re-deciding the trade.** On restart, the executor
   drains pending outbox entries by re-publishing the already-recorded
   canonical records. It does not re-run slot selection, re-price an entry, or
   re-decide any trade to "catch up" — the decision already happened and is in
   the canonical record; only its projection is missing.

### 2.4 Shadow and cutover

- Shadow computation produces comparison evidence only: same frozen inputs,
  no positions opened, no official results appended.
- The 1B pass gate (program step 16) must demonstrate, before cutover: replay
  of the known row/horizon and crossed-quote incidents; restart after partial
  failure with no duplicate ledger events; retry/conflict handling per §2.2;
  reproducible outcomes from frozen inputs; and a non-writing shadow
  comparison over the transitions the rules actually exercise. Then cut over
  one writer (§1 rule 4). A redeploy alone does not cut over and cannot undo
  ledger events or a cron that remains active.

### 2.5 Least-privilege note for the build wave

The ingester/publisher credential split is a build requirement carried from
Sol review §4: an unattended ingester holds only the write authority it
needs. Ingest and publish must not share one token that grants both; separate
routes with a shared token do not restrict a client to ingestion. (Build
detail belongs to step 15; the contract requirement is recorded here so the
executor is not built around a single shared credential.)

## 3. Boundary validation (step 13)

Validation is enforced at the **receiving boundary** — the publish endpoint
and the book writer — so no alternate client can bypass it by skipping a
convenience wrapper. A payload that fails any guarantee is refused whole; the
boundary never partially applies it and never repairs it by invention.

### 3.1 Guarantees enforced at the receiving boundary

1. **forecastId format + book registration.** The ID matches the registered
   format and resolves to an existing entry in the canonical forecast book.
   Unregistered IDs are refused. Shadow records cannot supply the official
   forecast book.
2. **Probability sums.** Each horizon's five scenario probabilities are
   present, in the canonical bucket set/order, and sum to the registered
   total (exactly 100% as registered; the boundary compares against the book,
   not against a recomputed rounding).
3. **Band ordering.** Every fan/band row is internally ordered
   (P10 ≤ P25 ≤ P50 ≤ P75 ≤ P90; the 80% band's low ≤ high; 50/80/95% bands
   nest) and agrees with the registered band for its horizon.
4. **Row/horizon pairing.** Every displayed row's probabilities, P(up), and
   band belong to the same horizon as the row's label. A one-day probability
   beside a one-week band is a boundary refusal, not a rendering bug.
5. **Snapshot/book spot agreement.** Any snapshot price in the payload agrees
   with the spot registered in the book for that forecast. A payload may not
   carry a fresher spot into a frozen forecast's rows; the latest market
   observation is a separate, labeled field beside the frozen reference
   price, issue time, target close, and pending/resolved state.
6. **AM/PM and edition identity agreement.** Edition labels in the payload
   agree with the registered edition identity they claim.

### 3.2 Display rows are derived, never assembled

**Display rows are DERIVED from canonical records by code, never assembled by
an agent into matching copies.** The publisher builds the public forecast-book
view (rows + by-horizon summary) from the SQLite book at publish time; the
desk display is built from the ledger records. An agent never hand-copies a
probability, band, or P&L figure into a second place where it can drift from
the canonical record. Corrections are made in the canonical record by the
append-only discipline (dated, linked to the original) and re-derived.

### 3.3 What `publish.py` already performs vs what the executor must add

Read 2026-11-28: `~/workspace/stocks-page/publish.py` (with
`forecast_book.py`), operating when `--book` is supplied.

**Already performed by `publish.py` today:**

- Refuses to publish if the book contains the shadow table
  (`atlas_shadow_t013`): shadow records cannot supply the official book.
- For `kind == "brief"` entries: requires `entry.forecastId` to resolve to a
  registered row in `editions` ("book-backed brief requires a registered
  entry.forecastId").
- Checks the AM/PM label in the payload against the registered edition ID.
- Checks a snapshot override's price against the registered spot
  ("snapshot price disagrees with registered spot") — when a snapshot
  override is present.
- For the 1-week and 1-month horizons: requires exactly 5 scenarios whose
  per-bucket probabilities equal the registered probabilities, in canonical
  `BUCKETS` order.
- For fan points with a recognized horizon label: requires `b80` to equal the
  registered 80% band for that horizon.
- Derives the public `forecastBook` view (bounded rows: id, horizon, pUp,
  band80, status; plus by-horizon summary) from the book's `report()` at
  publish time and injects it into the payload — derivation, not agent
  assembly, for that view.

**Gaps the executor must add (not performed by `publish.py` today):**

- **forecastId format validation** as a format rule (today: existence only,
  and only on the brief path). Non-brief payload kinds receive no book checks
  at all; the boundary must validate every kind that carries forecast data.
- **An explicit probability-sum guarantee** at the book writer and the
  boundary. Today sums hold only indirectly, by exact equality with the
  registered probabilities on the 1w/1m scenario path; the 1-day and
  to-earnings horizons, and any non-scenario probability field (e.g. pUp
  consistency with its horizon's distribution), are not checked.
- **Band ordering** (monotonic quantiles, low ≤ high, nesting). Today only
  exact equality of `b80` on labeled fan points is checked; an internally
  disordered band that is not on that path passes.
- **Row/horizon pairing for all rows**, including the derived forecast-book
  rows and desk rows, as a boundary assertion — today pairing is checked only
  for the payload's own scenario/fan overrides, not asserted over the final
  published document as read back (the read-back reconciliation in §2.3 is
  what closes this; the executor must implement it).
- **Spot agreement on every path**: today the spot check fires only when a
  snapshot override is present on a brief. The boundary must refuse any
  payload — any kind, override or not — whose carried price disagrees with
  the registered spot for its forecast.
- **Bypass resistance**: `publish.py` is a client-side wrapper; its checks
  are skipped by any caller that posts to `/api/publish` directly or omits
  `--book`. The executor must enforce §3.1 at the receiving endpoint/book
  writer itself, so the wrapper is a convenience, not the gate.

## 4. Cadence-observability audit (step 14)

**Cadence under audit:** the desk runs nightly. Its observations are the
closing options chain and the close, taken at the desk run. There is no
intraday observation in the current operating process.

**Classes:**

- **OBSERVABLE** — the rule can be evaluated exactly as written from the
  closing chain / close at the nightly desk run.
- **OBSERVABLE-AS-CLOSE-OBSERVED** — the rule as practiced is evaluated at
  tonight's mark: the executor checks the condition against the nightly
  closing observation and acts at that run. The contract names it honestly
  as such; it is not the intraday rule the words alone might promise.
- **NOT OBSERVABLE** — the rule needs an intraday observation the nightly
  cadence cannot supply. **The executor implements only the first two
  classes. NOT-OBSERVABLE rules are excluded from executor v1 and named in
  §4.3. "Tonight's mark" is never silently substituted for a promised
  intraday rule.**

Counting unit: one audited rule = one numbered line in the tables below.
Playbook rules are lines 1–36 (§4.1) plus line 37 (§4.3, the T-015
threshold rule, placed there because its intraday reading is excluded);
design-report future rules are lines 38–39 (§4.3). The split is kept
explicit so the playbook total is never inflated by future design.

### 4.1 Playbook rules — OBSERVABLE and OBSERVABLE-AS-CLOSE-OBSERVED

| # | Rule (source) | Class |
|---|---|---|
| 1 | Account: $100,000 paper equity; defined-risk only; no naked short options; no margin interest modeled (Account) | OBSERVABLE |
| 2 | Equity marked once daily at the close by the desk run (Account) | OBSERVABLE |
| 3 | Chain = Nasdaq delayed snapshot at the desk run; if the feed fails, price nothing that day and report the failure — no invented chain (Data & fills) | OBSERVABLE |
| 4 | Fills at the mid of the quoted bid/ask at snapshot time; stock fills at the edition's close price (Data & fills) | OBSERVABLE |
| 5 | Cost model on entry and exit: per option leg per contract, half the quoted spread + $0.65 fee; stock half-spread (≈$0.02/sh) + 0.02% impact; weekly summary also at 2×/3× costs (Data & fills) | OBSERVABLE |
| 6 | Marks: options at mid of the fresh chain; at expiry, intrinsic value vs the close; stock at the close (Data & fills) | OBSERVABLE |
| 7 | BH benchmark: long 100 shares, opened once, held as perpetual control; no exit rule (Slate 1; Exit rules) | OBSERVABLE |
| 8 | DIR: highest-EV defined-risk structure for the 1-week horizon (vertical spread, or single long option when the spread's reward/risk is worse); direction from the sign of EV; strikes from the band/scenario table; max risk ≤ 1% of equity (Slate 2) | OBSERVABLE |
| 9 | TWIN: same structure family as DIR, strikes from the market-implied (ATM-centered) distribution (Slate 3) | OBSERVABLE |
| 10 | VOL: compare our 80% band width with the implied move — wider → long strangle/straddle; narrower → iron condor (defined-risk only); debit or max risk ≤ 0.75% of equity (Slate 4) | OBSERVABLE |
| 11 | HEDGE: when the risk overlay is MODERATE or SEVERE, buy protective puts (1 contract per 100 shares, expiry matched to the 1-week horizon); when the overlay is clear, the slot rests (Slate 5) | OBSERVABLE |
| 12 | D1: small directional option on the 1-day call, nearest expiry; max risk ≤ 0.5% of equity (Slate 6) | OBSERVABLE |
| 13 | INC (income rule): cash-secured put or covered call at a formulation-favored level, gated by the risk overlay (see §5 Q1 for the MODERATE ambiguity); a blocked slot is a recorded no-trade (Slate 7) | OBSERVABLE |
| 14 | Any slot that cannot be filled under its rule is recorded as a no-trade with the reason (Slate preamble) | OBSERVABLE |
| 15 | Options structures hold to expiry, as the default (Exit rules) | OBSERVABLE |
| 16 | Short-premium structures (condor, cash-secured put) close at 50% of max profit (Exit rules) | OBSERVABLE-AS-CLOSE-OBSERVED — as practiced: if tonight's closing mark shows ≥50% of max profit captured, close at tonight's run |
| 17 | Any defined-risk structure closes early if it reaches 80% of max gain with ≤1 day left (Exit rules) | OBSERVABLE-AS-CLOSE-OBSERVED — as practiced: evaluated on tonight's closing mark on the run(s) with ≤1 day left |
| 18 | No stop-losses on defined-risk long structures (Exit rules) | OBSERVABLE |
| 19 | HEDGE expires with its horizon (Exit rules) | OBSERVABLE |
| 20 | Every close records exit price, realized P&L gross, costs, net, and the scenario bucket landed in (Exit rules) | OBSERVABLE |
| 21 | Per-family scoring: closed count, win rate, net P&L (1× costs), expectancy, max drawdown contribution; no skill language before ~30 closed trades per family; overlapping windows noted (Scoring) | OBSERVABLE |
| 22 | Improvement loop reads desk results nightly as secondary evidence only; a trade result alone never earns a formulation weight change (Scoring) | OBSERVABLE |
| 23 | Desk changes (new structures, size rules) follow the triple-vet gate and get trial numbers (Scoring) | OBSERVABLE |
| 24 | Account B Bench: fractional long position, bought once and held as control; no churn; fractional shares to 4 dp, $1 minimum; no margin; no fractional shorting (Account B) | OBSERVABLE |
| 25 | Account B Form: a single long option contract only, full cost (premium + modeled costs) ≤ 70% of current equity; spreads, short premium, multi-leg out; if nothing fits, recorded no-trade and cash stays (Account B) | OBSERVABLE |
| 26 | Account B: cash is a position — with a negative-EV edition and a SEVERE cap, unspent cash is the honest output, not a failed trade (Account B) | OBSERVABLE |
| 27 | Account B costs: fractional stock ≈ $0, recorded as $0.00 with its note; options use the main desk cost model (Account B) | OBSERVABLE |
| 28 | Account B pre-entry check: before recording a new Form contract, run `check_form.py --equity E --cash C --bid B --ask A` with pre-entry balances and observed quotes; record quote timestamp and source, all-in debit, equity limit, eligibility result; exit 0 = fits both limits, 1 = no trade, 2 = invalid inputs; for a standard 100-share contract the all-in cost is exactly `100 × ask + $0.65` (Account B) | OBSERVABLE |
| 29 | Account B marked daily with the main desk; reported on the same page card in its own section; read by the improvement loop as the small-account lens (Account B) | OBSERVABLE |
| 30 | T-015 structure: H2H-LONG long strangle vs H2H-SHORT iron condor (defined-risk only) on the same implied distribution at the same anchor strikes (implied-move edges, nearest listed strikes) (T-015; protocol) | OBSERVABLE |
| 31 | T-015 sizing: target max risk ≤ $500 per position, hard ceiling $750; one contract per leg; LONG steps both strikes one strike further out if the debit exceeds $500, no-trade if still over $750; SHORT picks wing spacing keeping max risk ≤ $500 where one exists, else narrowest under $750, else no-trade (Protocol) | OBSERVABLE |
| 32 | T-015 entry: staged by the nightly desk run from the entry (print-eve) session's closing chain, with full quote provenance, labeled mark-based simulation, fills at mid minus the desk cost model (T-015; protocol) | OBSERVABLE |
| 33 | T-015 exit: both families on a name close at the first desk run after the print, at that session's chain mid minus exit costs (T-015; protocol) | OBSERVABLE |
| 34 | T-015 comparison-only record: each closed position's hypothetical hold-to-expiry value is computed at its expiry run and never changes the actual close (Protocol) | OBSERVABLE |
| 35 | T-015 scoring and pilot discipline: net P&L at 1×/2×/3× costs; realized move vs implied move; N = 3 prints — no skill language, no formulation change, no real-money implication; slate substitutions forbidden; an unusable chain is a recorded no-trade for both families and the slate shrinks (T-015; protocol) | OBSERVABLE |
| 36 | T-015 segregation: the test does not relax the NVDA Income rule; H2H-SHORT is a segregated measurement family, not a strategy adoption (T-015) | OBSERVABLE |

**Playbook subtotal for lines 1–36: 34 OBSERVABLE, 2
OBSERVABLE-AS-CLOSE-OBSERVED (lines 16, 17), 0 NOT-OBSERVABLE.** The third
close-observed rule — T-015's 50%-of-max-profit early close in its practiced
reading — is line 37 in §4.3, where its excluded intraday reading is also
recorded. Full totals are in §4.4.

### 4.2 Reading of the close-observed class

Lines 16, 17, and 37 are threshold rules. At nightly cadence the executor can
only know the threshold state at the close. A position that crossed 50% of
max profit intraday and retraced by the close will not be closed by the
executor, and a position first observed past the threshold at the close is
closed one observation later than an intraday monitor would close it. That
is the honest meaning of the rules as practiced, and every executor report
must describe them as close-observed. Renaming them to the intraday promise
("closes at 50%") without the qualifier is a contract violation.

### 4.3 NOT-OBSERVABLE rules — excluded from executor v1

These rules appear in the design report
`hidden_files/site-evolution/03-decision-support-design.md` for future plan
cards. They are **not** playbook rules today. They are audited here because
executor v1 must explicitly exclude them rather than approximate them.

| # | Rule (source) | Class |
|---|---|---|
| 37 | T-015 / short-premium 50%-of-max-profit early close, **as an intraday trigger** — the protocol sentence "applies if reached before the post-print run" read as continuous monitoring (Protocol, Exit). At nightly cadence only the close-observed form (§4.1) is implementable; the intraday-trigger reading is NOT OBSERVABLE and is excluded. | NOT OBSERVABLE (intraday reading) / OBSERVABLE-AS-CLOSE-OBSERVED (practiced reading, counted in §4.4 totals) |
| 38 | 10 AM invalidator: plan invalidator of the form "print moves < half the implied move by 10 AM" (03-design §F4 card schema example) — requires a 10 AM observation of the move. | NOT OBSERVABLE |
| 39 | Intraday 50%-of-max-profit checks for future plan cards: any plan-card exit rule evaluated as an intraday threshold trigger, including the F10 Decision Board's "exit rule or invalidator triggered" state read as an intraday firing (03-design §F4 exit rule, §F10). The close-observed restatement ("flagged at tonight's run because tonight's mark crossed the rule") is a different, permitted rule and must be worded that way. | NOT OBSERVABLE |

**Design-report subtotal: 2 rules audited as NOT-OBSERVABLE in their own
right (lines 38, 39), plus line 37 recording the intraday reading of a
playbook threshold rule as excluded. Executor v1 implements none of lines
37 (intraday reading), 38, or 39.**

### 4.4 Audit totals

- **OBSERVABLE: 34** (playbook lines 1–36 except lines 16, 17)
- **OBSERVABLE-AS-CLOSE-OBSERVED: 3** (playbook lines 16, 17, and the
  practiced reading of the T-015 50% early close, line 37)
- **NOT OBSERVABLE: 2 standalone future rules** (line 38: 10 AM
  invalidator; line 39: intraday 50%-profit checks for future plan cards),
  plus the intraday reading of the playbook's 50% early-close rules
  (line 37), excluded with them.
- **Total audited lines: 39** (36 playbook lines in §4.1 + 3 lines in §4.3).
- Executor v1 scope = the 37 implementable lines (34 + 3). Excluded =
  §4.3's intraday rules, named above.

## 5. Open policy questions (dated 2026-11-28)

Per Sol review §1: converting the playbook to code exposes behavior the
playbook does not specify. Each item below is a **POLICY QUESTION to record
and version in this contract**. The implementing agent may not fill any of
them in silently; each needs a dated disposition (decision + decider) added
here before the affected rule is coded. Until disposition, the executor
implements the conservative reading noted, or leaves the slot a recorded
no-trade where no conservative reading exists.

- **Q1 — INC at MODERATE.** Slate 7 says INC trades "only when the risk
  overlay is below MODERATE," and separately that "under a SEVERE cap this
  slot is a recorded no-trade." Read literally, the first sentence also
  blocks MODERATE; the second names only SEVERE. Does MODERATE permit INC
  or block it? (HEDGE, by contrast, is explicit: it activates at MODERATE
  or SEVERE.) Conservative reading until disposition: MODERATE blocks INC.
- **Q2 — Threshold semantics for lines 16/17/37.** The playbook does not
  state whether the 50%/80% thresholds are close-observed or intraday.
  This contract adopts close-observed (§4.2). Disposition needed: confirm
  close-observed as the versioned rule, so no later reader mistakes the
  executor for an intraday monitor.
- **Q3 — DIR candidate selection details.** "Highest-EV" does not specify:
  the candidate strike set searched, tie-breaking between near-equal EVs,
  or what happens when the best candidate's legs are crossed or carry `'--'`
  placeholders in the Nasdaq feed. No silent invention: crossed/missing legs
  make that candidate unpriceable, not priceable at a floored spread.
- **Q4 — VOL equality case.** VOL branches on our band wider vs narrower
  than the implied move. Exactly equal (within rounding) is unspecified.
  Conservative reading until disposition: recorded no-trade with the
  equality as the reason.
- **Q5 — HEDGE strike and cost bound.** HEDGE specifies quantity (1 per 100
  shares) and expiry (matched to the 1-week horizon) but no strike-selection
  rule and no premium/risk cap. The executor may not invent either; the slot
  needs a versioned strike rule before unattended execution.
- **Q6 — D1 strike/direction mechanics.** D1 says "a small directional
  option on the 1-day call" with a 0.5% risk cap, but does not specify the
  strike-selection rule or how the 1-day scenario table maps to a strike.
  Same disposition requirement as Q5.
- **Q7 — Partial chain failure.** Rule 3 covers total feed failure (price
  nothing). It does not specify the per-structure case: a chain that loads
  with some legs crossed, stale, or `'--'`. Contract position (§3, Q3):
  affected structures are unpriceable and recorded as no-trades with the
  leg defect as the reason; unaffected slots proceed. Disposition needed to
  confirm this is policy, not an implementer's choice.
- **Q8 — Account B Bench purchase size.** Bench is "a fractional long
  position, bought once" — the playbook does not state the dollar amount or
  fraction of the $100 equity the founding purchase used/would use on a
  reset. Historical fact may answer this from the ledger; if it does not,
  it is a policy question, not a default.

No other unspecified behavior was found in the audit. If the build wave
finds more, it appends them here as dated Q-items before coding past them.

## 6. Executor v1 scope statement

Executor v1 implements: §1 (canonical records + projection discipline), §2
(operation IDs, replay-safe transitions, durable outbox with `/api/data`
read-back), §3 (boundary validation, including the §3.3 additions), and the
37 implementable cadence lines of §4. It does not implement any §4.3
intraday rule, any §5 question's invented answer, or any structure, slot, or
family not in the playbook/protocol as frozen. Changes to economic rules
require the playbook's own triple-vet gate and a new contract version.

---

## Appendix — §5 dispositions (2026-11-28, decider: W2 wave coordinator)

Recorded by Worker A, Wave 2 (Release 1B build), 2026-11-28. Existing §5 text
unchanged. Each disposition below is the versioned policy the executor v1
(`hidden_files/desk-tools/website/desk_executor.py`, rule version
`playbook-v1.0+contract-2026-11-28`) implements.

- **Q1 — INC at MODERATE: MODERATE blocks INC.** Evidence: the playbook's own
  T-015 paragraph (files/PAPER-TRADING.md, Head-to-head section): "the desk
  still sells no premium on NVDA while the overlay is MODERATE or SEVERE."
  A MODERATE or SEVERE overlay therefore makes INC a recorded no-trade.
- **Q2 — Threshold semantics: close-observed CONFIRMED** as the versioned
  semantics for the 50%/80% rules (contract §4.1 lines 16/17 and the practiced
  reading of line 37). The executor evaluates thresholds only against the
  nightly closing observation and describes them as close-observed.
- **Q3 — DIR candidate selection: mechanical convention v1.** Candidate set =
  all listed strikes for the target expiry in the frozen chain snapshot.
  A candidate with a crossed leg (bid > ask) or a `'--'`/missing leg is
  unpriceable and is never floored or priced. EV ties within 0.5% of equity
  break to lower max risk, then to narrower width, then to lower strike.
- **Q4 — VOL equality: recorded no-trade, reason "band equals implied".**
  When our 80% band width equals the implied move within rounding, VOL is a
  recorded no-trade with that reason (no silent branch choice).
- **Q5 — HEDGE strike rule.** HEDGE strike = the listed strike nearest
  0.93 × spot at the 1-week expiry. Reconstructed from the desk's two
  practiced entries: 145P at spot 155.38 on Nov 24 (145/155.38 = 0.933) and
  140P at spot ~150 on Nov 27 (140/150.49 = 0.930) — see
  hidden_files/paper-trade-ledger.md, slates 2026-11-24 (PT-2026-11-24-05)
  and 2026-11-27 (PT-2026-11-27-04). No premium cap exists in the playbook,
  so v1 imposes none but records premium paid; if premium ever exceeds 1%
  of equity the operation routes to the exception queue instead of
  executing.
- **Q6 — D1 strike/direction mechanics.** D1 strike = listed strike nearest
  spot at the nearest expiry; direction = call if the edition's 1-day
  EV > 0, put if EV < 0, recorded no-trade if EV == 0 or the contract is
  unpriceable. Practiced entries cited: 149C at spot 149.30
  (PT-2026-11-25-05, 1-day EV +0.2%) and 150C at spot 150.49
  (PT-2026-11-27-05, 1-day EV +0.4%) — hidden_files/paper-trade-ledger.md.
- **Q7 — Partial chain failure: CONFIRMED as policy.** Per-structure
  unpriceable → recorded no-trade with the leg defect as the reason;
  unaffected slots proceed. (Total feed failure still prices nothing, per
  playbook rule 3.)
- **Q8 — Account B Bench founding size: $25.00.** Ledger fact:
  PB-2026-11-24-01, 0.1609 sh @ 155.38 = $25.00
  (hidden_files/paper-trade-ledger.md, Account B slate 2026-11-24).
  A future reset uses $25.00 unless Jordan rules otherwise.

## 7. Shadow-gate dispositions (coordinator, 2026-11-28 — evidence: build/SHADOW-REPORT.md)

The first shadow comparison (19 matches / 0 pure input gaps / 8 rule-gap operations)
surfaced four items requiring disposition before the executor can pass the gate.
Recorded here per this contract's own process (decision + decider + evidence):

- **D-1 — Cost model and equity walk are defects, not policy questions.** The
  playbook's cost model is explicit (per option leg per contract: half the quoted
  spread + $0.65; stock: half-spread + 0.02% impact), and the ledger's equity is
  defined net of realized P&L and costs. The executor applied no costs anywhere
  (`leg_cost()` defined, never called) and its equity op booked no realized P&L;
  no Account B equity op existed. FIX IN CODE: apply the cost model in
  settlements, marks-to-net, entries, and the equity walk (both accounts).
- **D-2 — Q7 amended for crossed quotes.** The Q7 disposition (crossed =
  unpriceable) contradicts the practiced record: the desk priced crossed legs at
  mid with the half-spread floored at $0.00 (proof case: Nov 27 D1, 150C quoted
  bid 3.45 / ask 3.35, traded at mid 3.40, ledger-recorded). AMENDED RULE:
  a crossed leg is priceable at mid, its cost uses a $0.00 half-spread, and the
  operation record flags the leg as crossed. Missing or '--' quotes remain
  unpriceable (recorded no-trade with the defect as reason). This amendment
  governs crossed quotes only.
- **D-3 — Structure selection for DIR / TWIN / VOL / D1 is agent-proposed in
  v1.** The shadow showed the executor's autonomous selection conventions
  (EV from bucket midpoints; sizing up to the risk cap as if it were a target;
  band-edge VOL strikes) do not reproduce the desk's practiced selections, and
  the practiced record (four sessions) does not specify a selection rule
  completely enough to codify honestly — per Sol §1 these are uncertain inputs,
  not mechanics. V1 RULE: the frozen packet carries the agent's proposed
  structure per slot; the executor VALIDATES it (defined-risk only; the playbook
  risk caps are caps, never targets — quantity comes from the proposal and any
  over-cap proposal is rejected to the exception queue; legs priceable per D-2;
  costs per D-1; Account B via check_form) and executes it mechanically. A slot
  with no proposal is a recorded no-trade ("no proposal supplied").
  Executor-autonomous selection is deferred until the practiced record
  specifies it; it would return as a new versioned disposition, not a patch.
- **D-4 — Horizon entries use the nearest expiry on or after the target
  session.** The executor bought the session-day expiry for D1 (Nov 27 149C
  expiring that day); the 1-day horizon targets the NEXT session's close, and
  every practiced D1 entry used the next session's expiry (Nov 30 contracts
  bought Nov 27). RULE: for any horizon-targeted entry, expiry = nearest listed
  expiry on or after the horizon's target session close; the executor validates
  proposal expiries against this rule.

- **D-4 clarification (coordinator, 2026-11-28 — evidence: W2 Checker finding 4).**
  The "latest listed expiry" fallback as implemented is REJECTED: with only the
  session-day expiry listed, it executed a D1 entry on the expiring contract,
  recreating shadow gap #6, and the fallback was never in this disposition.
  CLARIFIED RULE: a horizon entry's expiry must be strictly after the session
  date. Among listed expiries after the session date, choose the nearest on or
  after the horizon's target session close; if none is on/after the target, the
  latest listed expiry after the session date is used (this is the practiced
  Nov 27 1-week case: target Dec 4, chain listed Nov 30, desk used Nov 30). If
  NO listed expiry falls after the session date, the slot is a recorded
  exception ("no expiry after the session date") — never the session-day expiry.
