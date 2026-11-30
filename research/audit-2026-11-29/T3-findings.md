# T3 — Desk & Forecast Machinery — Audit Findings (2026-11-29)

Worker arm T3, fine-tooth-comb audit, silent-degradation defect class.
Scope code: `hidden_files/desk-tools/website/` (`desk_executor.py`, `forecast_book.py`,
`test_desk_executor.py`, `test_watch.py`, `shadow_compare.py`, `packets/`,
`desk-journal.jsonl`, `desk-outbox.jsonl`), `hidden_files/desk-tools/research/check_form.py`,
forecast book DB `hidden_files/forecast-book/watch.sqlite`, and the second
`forecast_book.py` copy in `~/workspace/stocks-page/`.
All execution tests ran on copies/fixtures in temp dirs. No live desk apply was run.
No append-only record was edited. Desk economics (cost model, caps, playbook rules) unchanged.

---

## 1. Coverage list — every component, with verdict

| Component | Verdict |
|---|---|
| `desk_executor.py` — apply idempotency (re-apply = detected no-op; same opId + different inputHash = journaled conflict halt, contract 2.2) | PASS — covered by `TestPartialFailureRestart`, `TestConflictDetection`; re-verified this run |
| `desk_executor.py` — commit ordering journal → ledger → outbox, crash recovery at both seams | PASS — `TestPartialFailureRestart`, `TestOutboxLossWindow` green; one hazard remains in *when* the publication op fires mid-apply (see T3-F6 note) |
| `desk_executor.py` — outbox drain semantics / pending op OP-ce98a2b3ab1f7fb9cc29 | **DEFECT (design)** — T3-F6: retry is safe against double-posting but the entry can never deliver; default publisher path also broken (T3-F3) |
| `desk_executor.py` — settlement path exit costs | **DEFECT — FIXED** — T3-F1 (silent $0 exit cost) |
| `desk_executor.py` — payload derivation (`_desk_state` / `build_payload`) | **DEFECT — FIXED** — T3-F2 (human base silently dropped after first executor apply) |
| `desk_executor.py` — expiry selection for autonomous slots (HEDGE/INC/Account B) | **DEFECT — FIXED** — T3-F4 (session-day expiry vs D-4) |
| `desk_executor.py` — proposal validation (D-3 defined-risk, caps, D-4), crossed-leg pricing (D-2), T-015 staging, equity walks | PASS — suite + `shadow_compare.py` 26/26 matches, 0 rule gaps, before and after fixes |
| `desk_executor.py` — exception handling | MIXED — plan-level defects are recorded as exception/no-trade ops (good); residual silent-fallback cluster at T3-F9 |
| Cost arithmetic (option legs, stock, settlements) | PASS by hand re-derivation (§4 table), one $0.11 playbook-vs-ledger note — T3-F8 |
| `research/check_form.py` — Account B gate (all-in = 100 × ask + $0.65; 70%-of-equity + cash caps) | PASS — algebraic identity and boundary cases re-derived (§4) |
| `forecast_book.py` — RPS / Brier / Winkler interval / coverage / Murphy decomposition / bucket assignment | PASS — hand-computed fixtures (§4) + `test_watch` suite |
| `forecast_book.py` — `record()` immutability, lookahead and shadow-book guards | PASS — `test_watch` (`test_immutable_retry_and_reopen`, `test_lookahead_and_session_mismatch`) |
| `forecast_book.py` copies (website vs `~/workspace/stocks-page/`) | PASS — byte-identical (`diff` exit 0) before and after the audit; no divergence defect. Both are imported interchangeably by `publish.py` / `desk_executor.py`, which is safe *only because* they are identical — worth a future single-source change, not a defect today |
| `test_watch.py` copies (website vs stocks-page) | **DEFECT — FIXED** — T3-F5 (import baseline); copies byte-identical after the fix |
| `shadow_compare.py` | PASS — non-writing harness; 26/26 MATCH, 0 rule gaps after fixes |
| `packets/packet-2026-11-28.json` | State finding — T3-F7 (Saturday session, duplicate slate) |
| `desk-journal.jsonl` / `desk-outbox.jsonl` | Journal consistent with ledger (§5); outbox entry permanently undeliverable — T3-F6 |
| Ledger/book consistency (paper ledger, journal, site values, forecast ledger, watch.sqlite) | Cross-checked read-only — §5; two explained divergences (T3-F6/F7), one documented historical gap |

---

## 2. Findings register

### T3-F1 — HIGH — FIXED — Settlement silently books $0 exit cost when the final quote is missing from the frozen chain
- **Evidence:** `desk_executor.py`, settlement branch (pre-fix ~line 408): exit cost was
  `sum(leg_cost(found, ...) for found, lg in zip(legs, pos["legs"]) if found is not None)` —
  legs absent from the chain were skipped, i.e. costed at $0, with no error and no exception op.
  Probe (fixture copy): PT-2026-11-24-06's exact position (3× 150P, debit $152, entryCost $50)
  settling with the 2026-11-25 expiry absent from the chain produced
  `exitCost 0.0, netPnl −296.00`. With the quote present the same position nets **−314.45**
  (exit cost $18.45). Silent overstatement: **+$18.45** — the type-specimen pattern
  (data dropped without erroring when the shape drifts). The early-close exit path was
  audited and is *not* exposed: it is reachable only after the mark path's missing-leg and
  `leg_defect` checks. A `'--'` final quote in the settlement path additionally crashed the
  whole plan with an untyped `decimal.InvalidOperation`, losing every op in the packet.
- **Root cause:** settlement uses intrinsic value from the position record, so it bypassed
  both priceability checks the mark path has; the cost sum then treated "no quote" as "no cost".
- **Fix:** in the settlement branch, when no recorded `exitCost` input exists, every leg's
  final quote must be present and defect-free, else the position gets a recorded
  `settle-blocked` exception op (kind `exception`, reason names the leg and
  "exit costs unpriceable (D-1)") and is not settled. A recorded `exitCost` still settles
  without a chain quote (input snapshot wins, as with `entryCost`).
- **Test:** `TestAudit20261129T3.test_settlement_missing_final_quote_blocked_not_zero_cost`
  (blocked case + recorded-exitCost case, net −314.45). Existing settlement tests
  (`TestD1SettlementNets`, Nov 27 walk) unchanged and green.

### T3-F2 — HIGH — FIXED — `build_payload` silently drops the entire human ledger base after the first executor apply
- **Evidence:** `desk_executor.py` `_desk_state` (pre-fix line ~1741): the branch keyed on
  `"(op OP-" in ledger_text` *before* the human-format branch. The production ledger has
  contained executor lines since the 2026-11-28 apply appended them to
  `paper-trade-ledger.md`, so every later payload was rebuilt from the journal alone.
  Measured on copies of the real ledger + journal + book (pre-fix code): payload history was
  `[{2026-11-28 start, 100000}, {2026-11-28, 96343.65}]` — Nov 24–27 equity history gone —
  and open rows were journal-stub reconstructions instead of the ledger's 18 positions.
  Had the Nov 28 outbox entry ever drained, this gutted block is what would have published.
- **Root cause:** branch order assumed a ledger is *either* human *or* executor format;
  the real ledger became both the day the executor first appended to it.
- **Fix:** human-format parse wins whenever `PT-`/`PB-` content is present (its parser
  ignores executor-format lines); the executor-format parse remains only as the
  no-journal, no-human-content fallback. Journal ops overlay as before.
- **Verification:** post-fix payload on the same copies: history
  `2026-11-24 start 100000 → 99830 → 99798.65 → 99713.25 → 96380.55 → 2026-11-28 96343.65`,
  18 human open positions + journal overlay, 3 closed. Regression test
  `test_payload_human_base_survives_executor_lines`. This fix also flipped the pre-existing
  `test_payload_matches_live_fixture_field_by_field_every_row` failure to PASS (its
  `asOf: 'Sat, Nov 28' != 'Fri, Nov 27 (early close)'` mismatch was this bug, not fixture drift).

### T3-F3 — HIGH — FIXED — Default `publish.py` path resolves to a file that does not exist; every default drain fails
- **Evidence:** `desk_executor.py` (pre-fix lines 1640, 1811): both the default
  `publish_py` and `build_payload`'s `sys.path` insert used
  `Path(__file__).resolve().parents[4] / "stocks-page"` =
  `~/workspace/stocks-page` — **exists: False** (measured). The real tree is
  `parents[5]` (`~/workspace/stocks-page`). Effect: `DeskExecutor(...).drain_outbox()`
  with default configuration runs a nonexistent script, gets a nonzero return, and leaves
  every entry pending forever. The `sys.path` half of the bug was invisible because the
  local `forecast_book.py` copy is byte-identical to the stocks-page one (see §1) — a
  masked divergence hazard: the day the copies diverge, `build_payload` silently scores
  from whichever copy happens to be importable.
- **Fix:** `_stocks_page_dir()` helper (first existing candidate wins, `publish.py`
  presence-checked); used for both the default `publish_py` and the `sys.path` insert.
- **Test:** `test_default_publish_py_resolves_to_existing_file` (pre-fix: path missing).

### T3-F4 — MEDIUM — FIXED — Autonomous slots could enter on the session-day expiry that D-4 forbids
- **Evidence:** `_expiry_for_target` (pre-fix line ~637), used for HEDGE / INC / Account B,
  took no session parameter and returned the latest expiry on/before target — including the
  session-day expiry. Probe: chain listing only `2026-11-27`, session `2026-11-27` →
  `_expiry_for_target(...) = "2026-11-27"` while `required_expiry(...)` (the D-4-clarified
  rule proposals are held to) returns `None`. Same chain, two contradictory expiry policies:
  a D1 proposal at the session-day expiry is rejected to the exception queue, while HEDGE
  would have *entered* a put expiring that day.
- **Fix:** `_expiry_for_target(idx, edition, horizon, expiries, session)` now pools only
  expiries strictly after the session date (keeping the practiced on/before-target
  preference within that pool) and returns `None` when none exist; all callers already
  degrade `None` to a recorded no-trade. `plan_operations` passes the packet session.
- **Test:** `test_autonomous_slots_never_use_session_day_expiry` (only-session-day chain →
  HEDGE/INC/FORM are not entries). Nov 27 replay and slot-coverage tests unchanged, green.

### T3-F5 — MEDIUM — FIXED — Known defect: `test_watch.py` import baseline broken in BOTH copies
Full diagnosis and resolution in §3. Severity is medium, not cosmetic: the suite that
guards the forecast book, `check_form`, walk-forward benchmarks and publication checks
ran **zero tests** — any regression in those paths was invisible.

### T3-F6 — HIGH — NEEDS-DISCLOSURE (design; no code change made) — The pending outbox op can never deliver, and drain failures leave no durable trace
- **The op:** `OP-ce98a2b3ab1f7fb9cc29` (session 2026-11-28 publication),
  `desk-outbox.jsonl`: `{"status": "pending", "payloadHash": "10875fc1b4ccf2311b04654cdde5d265a0306a5e9c8eb4639c25d6d8909636b1", …}`.
- **Can it double-post? No — that half is safe.** `drain_outbox` verifies the rebuilt
  payload's hash against the entry *before* invoking the publisher (contract 2.3, W2
  finding 5), takes the latest record per opId, and appends `delivered` only after a
  reconciled read-back. On any failure the entry stays pending and nothing is posted.
  One residual: if a publish *succeeds* but the read-back fails, a later drain re-POSTs
  the identical payload — the payload carries no opId/idempotency key, so safety rests on
  the publish endpoint's override-replacement semantics (content-identical re-post).
- **Can it ever deliver? No.** The hash is frozen over the *entire* payload (forecastBook
  rows + both desk blocks) at apply time. Measured on copies with a stub publisher and a
  perfect read-back fetcher: recorded `10875fc1…` vs rebuilt `2a10f3f0…` (pre-fix code) →
  `delivered: False, "payloadHash mismatch … entry refused, left pending"`. The book has
  since gained the Nov 28 PM and Nov 29 AM editions (rows 12 → 18) and T3-F2 changed the
  payload again (rebuilt now `22050703…`), so the mismatch is permanent and grows.
  Any registration, ledger append, or executor fix between apply and drain bricks the entry.
- **Silent-degradation angle:** the refusal exists only in `drain_outbox()`'s return value
  (the publish CLI's stdout). Nothing is journaled, so the desk record shows a pending op
  with no recorded reason — the Nov 28 run's "read-back failures" left exactly this trace.
  Compounding: the publication op is not last in apply order (ops sort by
  account/slot/action), and its outbox hash is computed from the full in-flight op list,
  so a mid-apply crash after the outbox append produces the same bricked-entry shape.
- **Recommendation (owner decision; contract 2.3's hash check was a checker-mandated
  control, so T3 did not weaken it):** (1) dispose of OP-ce98 by *superseding* it — a fresh
  publication from current state — never by editing the outbox record; (2) going forward,
  either hash only the desk blocks the entry is responsible for, or make a hash mismatch
  mint a *new* publication op with the mismatch journaled, instead of refusing in
  stdout only; (3) journal every drain outcome. Until then, treat any outbox entry older
  than the latest book registration as undeliverable by construction.

### T3-F7 — MEDIUM — NEEDS-DISCLOSURE (state, not code) — Saturday 2026-11-28 run duplicated the Nov 27 slate; desk records and the published site now disagree
- **Evidence:** 2026-11-28 was a Saturday (no session; spot/close are Friday Nov 27's).
  `packet-2026-11-28.json` carries 20 open positions and proposals for DIR/TWIN/VOL/D1 at
  the same Nov 30 structures, strikes and debits as the Nov 27 slate. The executor has **no
  session-validity gate**: the packet's `calendar` field is documented "optional,
  informational" and is never read by `plan_operations`. The apply therefore entered five
  duplicate positions (journal ops `OP-6274ab8f…` DIR 4× debit 1.035, `OP-0708879e…` TWIN,
  `OP-b13e2fba…` VOL, `OP-86f9543a…` D1, `OP-fafca3de…` HEDGE), charged a second **$36.90**
  of entry costs, and moved main equity **$96,380.55 → $96,343.65** in journal + ledger,
  while the site still publishes $96,380.55 / $47.56 (the Nov 28 publication never
  delivered — T3-F6). Account B unchanged ($47.56; Form occupied, Bench held).
- **Disposition:** history must not be rewritten, and the number Jordan was shown
  ($96,380.55) is the site's. Whether the Nov 28 entries stand as booked (making
  $96,343.65 the desk's true equity) or are reversed by compensating operations is an
  owner decision — flagged, not fixed. Going-forward recommendation: a loud
  non-session-date check at packet intake (fail, not no-trade) — not implemented here
  because what counts as a valid catch-up session is a playbook decision.

### T3-F8 — LOW — NEEDS-DISCLOSURE — Executor stock-cost formula does not reproduce the ledger's $5.00 benchmark cost
- Playbook (`files/PAPER-TRADING.md` line 12): stock cost = half the quoted spread
  (≈$0.02/sh) + 0.02% impact. The executor has no quoted stock spread input and applies
  the approximation literally: `stock_cost(100, 155.38) = $2.00 + $3.1076 = $5.11`
  (to cents). The ledger booked the BH entry cost as a flat **$5.00**. Difference **$0.11**.
  All walks still reconcile because `entryCost` is carried as a recorded input; the gap
  bites only if the executor itself ever opens the benchmark (it would book $5.01–$5.11
  depending on price). Account B's Bench at $0.00 *is* playbook-correct (line 44:
  fractional-stock cost recorded as $0.00) and the executor matches it. No change made —
  desk economics are out of T3's fix authority; the playbook's "≈" needs an owner ruling
  on which figure is canonical.

### T3-F9 — LOW — OPEN (recommendations; no fixes) — Residual silent-fallback cluster
Each item degrades quietly rather than erroring; none produced a wrong booked number
in the records checked, so they are reported as a class sweep result, not patched blind:
1. `_account_b` (line ~899): `except Exception` around the `check_form` import+call turns
   *any* machinery break (module moved, renamed) into a recorded "check_form invalid
   inputs" no-trade — a broken gate masquerading as a market decision, forever.
2. `_t015` (line ~941): a missing/zero `impliedMovePct` silently falls back to an ATM
   straddle estimate, moving both families' anchor strikes with no flag on the op.
3. `edition_ev` (line ~269): EV fallback zips probabilities against 5 bucket
   representatives; a packet edition with ≠5 probabilities (packet editions bypass
   `forecast_book.validate`) truncates silently and misprices EV.
4. Overlay classification (line ~347): substring match (`"SEVERE" in overlay`) — a label
   like "NOT SEVERE" would classify as SEVERE.
5. `chain_index` (line ~236): duplicate (expiry, type, strike) legs overwrite last-wins
   with no flag — the Nasdaq-parser class upstream of the executor.
6. Bounded view: `build_payload` and `publish.py:49` both truncate forecast rows at
   `[:40]`; `_reconcile` checks only the truncated set, so rows beyond 40 vanish from
   publication and from verification together (documented as intentional in publish.py;
   recorded here because the truncation is invisible in every output).
7. `drain_outbox` writes the payload to the fixed path `/tmp/desk-executor-payload.json`
   (line ~1876): two concurrent drains race on the same file.
8. Equity-walk basis inconsistency: a mark-blocked position contributes nothing to the
   delta-basis walk (prior unrealized carried — reasonable) but *vanishes* from the
   cash-basis walk (`cash + open marks + settled proceeds`), silently dropping its value
   from equity. Requires a missing leg plus a cash-supplying packet; no occurrence in
   the Nov 24–28 records.

### Verified clean (swept, no defect found)
- **Idempotency/commit order:** journal-first ordering, exactly-once recovery at both
  crash seams, conflict halt — all covered by named tests, re-run green.
- **`_proposal_max_risk`:** piecewise-linear minimum over S=0/strikes with the
  terminal-call-slope unbounded check is mathematically sound for expiry payoffs.
- **`leg_cost` / D-2:** crossed legs floor the half-spread at $0.00 and keep the $0.65
  fee; verified against the recorded Nov 27 D1 (150C bid 3.45 / ask 3.35 → cost $0.65).
- **`build_forecast_rows` / `validate_rows`:** PM-002 pairing regression green.
- **`forecast_book.record`:** BEGIN IMMEDIATE + equality check makes identical retries
  succeed and conflicting replays raise; T-013 shadow-book exclusivity enforced.

---

## 3. test_watch diagnosis and resolution (T3-F5)

**Baseline symptom (measured, both copies):** the suite ran zero tests.
- Website copy (`desk-tools/website/test_watch.py`): `ModuleNotFoundError: No module named 'fetch_data'` (line 12) — it fails even earlier than the reported error.
- Stocks-page copy (`~/workspace/stocks-page/test_watch.py`): `ModuleNotFoundError: No module named 'check_form'` (line 19) — the reported known defect.

**Root cause:** the header computed `ROOT = Path(__file__).resolve().parents[1]` and
inserted `ROOT/"03-Paper-Trading"` and `ROOT/"04-Research"`. Those paths only resolve in
the legacy Astra export layout, where the file lived in `05-Website-…/` under a
`Stocks and Trade/` root (still visible at
`hidden_files/astra-2026-11-25/Stocks and Trade/`). After the flattening:
`check_form.py` and `walk_forward.py` were merged into `desk-tools/research/`;
`fetch_data.py` / `publish.py` live in `~/workspace/stocks-page/`. Neither copy's `ROOT`
points anywhere near either location, and in the website copy the failing `import
fetch_data` runs *before* the path block entirely.

**Resolution (applied identically to both copies; the copies are byte-identical
after the fix, as they were before):** the header now resolves module locations by
candidate paths and inserts only directories that exist, *before* any guarded import:
the file's own directory, `../research`, the legacy `03-Paper-Trading` / `04-Research`
siblings, `<any parent>/stocks-page`, and
`<any parent>/goals/nvidia-stock-watch-twice-daily/hidden_files/desk-tools/research`.
No module was moved or duplicated; the legacy-layout candidates keep the Astra export
copy's layout working.

**What the suite says once it runs:** **10/10 OK in both copies** — ordered RPS example,
bucket boundaries/tails, edition validation, immutable retry/reopen, lookahead/session
guards, paired-score Murphy identity, publication checks, Account B fee/cash/threshold
boundaries (including the $70.65 not-eligible example), walk-forward matured-label
benchmarks, and failed-refresh file preservation all pass. No latent failures were
hiding behind the import error.

---

## 4. Cost arithmetic — hand re-derivation (sample of real packets)

Per-leg cost = half quoted spread × 100 + $0.65, per contract; crossed → half-spread $0.00.

| Case (source) | Hand arithmetic | Executor/ledger | Verdict |
|---|---|---|---|
| Nov 27 DIR entry, 4× (145P 1.20/1.25; 135P 0.19/0.19) | (2.50+0.65)×4 + (0+0.65)×4 = 12.60+2.60 = **15.20** | 15.20 | ✓ |
| Nov 27 TWIN entry, 2× (150P 2.92/3.05; 140P 0.46/0.46) | (6.50+0.65)×2 + 0.65×2 = **15.60** | 15.60 | ✓ |
| Nov 27 VOL entry, 1× (145P 1.20/1.25; 165C 0.24/0.26) | 3.15 + 1.65 = **4.80** | 4.80 | ✓ |
| Nov 27 D1 entry, crossed 150C 3.45/3.35 | 0.00 + 0.65 = **0.65** | 0.65 | ✓ |
| Nov 25 D1 settlement exit, 3× 150P final 0.71/0.82 | (5.50+0.65)×3 = **18.45**; net = −246.00 − 50.00 − 18.45 = **−314.45** | −314.45 | ✓ |
| Nov 27 D1 settlement exit, 1× 149C final 1.31/1.38 | 3.50+0.65 = **4.15**; net = −191.00 − 10.65 − 4.15 = **−205.80** | −205.80 | ✓ |
| BH stock entry (100 sh @ 155.38) | 100×0.02 + 0.0002×100×155.38 = **5.11** | ledger booked **5.00** | ✗ $0.11 — T3-F8 |
| Account B Bench (fractional) | playbook: recorded $0.00 | 0.00 | ✓ |

**check_form identity:** all-in = mid×100 + (ask−mid)×100 + 0.65 = **100 × ask + 0.65**
exactly. Verified numerically for (2.92, 3.05) → 305.65, (0.68, 0.70) → 70.65,
(1.20, 1.25) → 125.65, and `premium + entryCosts == allIn` in each case; `leg_cost`
agrees with check_form's per-contract cost in each case. The Nov 28 packet's recorded
Form check (equity 47.56, cash 4.35, 2.92/3.05) recomputes exactly: all-in **305.65**,
70% limit **33.292**, eligible **false**. Cap logic: eligible iff all-in ≤ 70% × equity
**and** ≤ cash (boundary tests in `test_watch` pass: 69.65 cash eligible / 69.64 not).
Note: `check_form` *rejects* crossed quotes (ask < bid raises) where the main desk
prices them at mid under D-2 — conservative, recorded as a no-trade by the executor,
and consistent with check_form being the Account B authority; flagged for playbook
clarity under T3-F9's class, no change made.

**Forecast scoring fixtures (hand-computed vs `forecast_book.py`):**
RPS([.2,.4,.2,.2,0], bucket 1) = (.04+.16+.04+0)/4 = **0.06** ✓; uniform [.2]×5 at
bucket 2 = (.04+.16+.16+.04)/4 = **0.10** ✓; degenerate [0,0,1,0,0] scores 0.0 at its
bucket and 0.5 at bucket 0 ✓. Bucket assignment at exact cutoffs (spot 100, cuts
−10/−2/4/10): closes 90/98/104/110 → Bear/Base/Bull/Tail-up via cross-multiplied
thresholds, ties go to the upper bucket ✓. Brier (pUp .4, down outcome) = **0.16** ✓.
Winkler interval80: width 10, close 94 vs band [95,105] → 10 + 10×1 = **20** ✓;
close 90 → **60** ✓. Coverage and the Murphy identity
(brier = reliability − resolution + uncertainty) verified by `test_watch`'s
`test_paired_scores_overlap_and_murphy` and `test_immutable_retry_and_reopen`
(brier .16, RPS .06, coverage 0 on the fixture book) — all green post-fix.

---

## 5. Ledger / book consistency cross-check (read-only; nothing edited)

**Paper desk:**
- Journal ↔ ledger: **32** `apply` events in `desk-journal.jsonl` ↔ **32** `(op OP-…)`
  lines appended in `paper-trade-ledger.md` — 1:1, no orphan either way.
- Human ledger stated equities — main: Nov 24 **99,830**, Nov 25 **99,798.65**,
  Nov 26 **99,713.25**, Nov 27 **96,380.55**; Account B: 98.35 / 120.37 / 120.37 / **47.56** —
  match the site-published history captured 2026-11-28 (test fixture) point for point.
- Realized closes: −314.45 − 205.80 − 205.80 = **−726.05**; the published One-day family
  total −726.70 additionally carries the open Nov 27 D1's −0.65 entry cost — consistent.
- Executor state (journal): Nov 28 main equity **96,343.65** (= 96,380.55 − 36.90),
  B **47.56** — diverges from the published site by exactly the undelivered Nov 28 run
  (T3-F6 + T3-F7). Post-T3-F2 payload rebuilt from copies carries the full
  Nov 24 → Nov 28 history and 23 open rows (18 ledger positions + 5 Nov 28 duplicates).

**Forecast book:**
- `watch.sqlite`: **9 editions, 2 closes**. `forecast-ledger.md`: **11 edition IDs**.
  Missing from the book: `NVDA-2026-11-24-PM-001`, `NVDA-2026-11-24-PM-002` — *explained,
  not a defect*: the ledger itself records that PM-002 "predates the structured book and
  keeps markdown scoring" (forecast-ledger.md line 68); the book's first registration is
  NVDA-2026-11-25-AM-001 (2026-11-25T13:09Z). Consequence to note: those two editions
  can never appear in payload `forecastBook` rows, which derive from the book only.
- Closes agree: sqlite 149.3 @ 2026-11-25T21:00Z and 150.49 @ 2026-11-27T18:00Z match the
  ledgers' Nov 25 ($149.30) and Nov 27 ($150.49) closes.
- Spot checks agree: NVDA-2026-11-27-PM-001 (spot 150.49; 1d 0.52 / [138,165];
  1w 0.48 / [124,173]) and NVDA-2026-11-28-PM-001 (1w 0.47) match between sqlite, the
  desk ledger headers, and `packet-2026-11-28.json`.

---

## 6. Test state before / after

| Suite | Before | After |
|---|---|---|
| `test_desk_executor.py` (website) | 31 tests — **2 failures**: forecast rows `18 != 12`; field-by-field `asOf 'Sat, Nov 28' != 'Fri, Nov 27 (early close)'` | 35 tests (4 new T3 regression tests) — **1 failure**: forecast rows `18 != 12` only |
| `test_watch.py` (website copy) | import error (`fetch_data`) — 0 tests ran | **10/10 OK** |
| `test_watch.py` (stocks-page copy) | import error (`check_form`) — 0 tests ran | **10/10 OK** |
| `shadow_compare.py` | (design baseline: all MATCH) | **26/26 MATCH, 0 rule gaps** — fixes did not move the Nov 27 replay |

The one remaining failure is fixture drift, not a code defect: `test_payload_from_real_ledger_matches_live_shape`
hardcodes the 2026-11-28 live capture's 12 forecast rows, but the append-only book has
since registered two more editions (18 rows). The assertion will break on every future
edition by construction; T3 left it untouched rather than chase a moving count —
recommended follow-up is to derive the expected count from the book fixture at capture
time. The second baseline failure was a symptom of T3-F2 and is fixed by it.

**Files changed:** `desk-tools/website/desk_executor.py` (T3-F1/F2/F3/F4),
`desk-tools/website/test_desk_executor.py` (4 regression tests),
`desk-tools/website/test_watch.py` + `~/workspace/stocks-page/test_watch.py`
(T3-F5, identical). No other files modified; no history rewritten.

---

## Checker verdict (T3)

Independent checker arm, 2026-11-29 (~17:36–17:50 CST). Every claim below was
re-derived by the checker on fixture copies / read-only live reads — the
worker's own probes and test assertions were not taken as evidence. Note: the
C-3 section was **not present** in this file at checker read time (the C-3 arm
was actively editing `desk_executor.py` / `test_desk_executor.py` concurrently;
see the suite note under "Test state"). C-3 was not checked, per assignment.

### Per-finding verdicts

- **T3-F1 — CONFIRMED.** Checker's own probe with different numbers than the
  worker's fixture (2× 140P exp 2026-11-26, debit $80/contract, entryCost
  $7.30, close $138.00): final quote absent from the chain → **0 settlements,
  1 recorded `settle-blocked` exception op** (kind `exception`, reason "final
  quote for leg 140put absent from frozen chain — settlement blocked, exit
  costs unpriceable (D-1)"). A `'--'` final quote also blocks (no
  `InvalidOperation` crash). With a recorded `exitCost` of $21.30 the same
  position settles without a chain quote at net **+$211.40** (hand-computed:
  intrinsic $400 − debit $160 − entry $7.30 − exit $21.30); with the quote
  present (1.90/2.10) it settles at the identical $211.40 with exitCost $21.30
  derived from the quote.
- **T3-F2 — CONFIRMED.** `build_payload` on copies of the real ledger +
  journal + book: history is the full human base —
  `2026-11-24 start 100000 → 99830 → 99798.65 → 99713.25 → 96380.55 →
  2026-11-28 96343.65` — exactly the worker's claimed sequence; open rows
  begin with the pre-executor human positions (PT-2026-11-24-01…), 23 open
  (18 human + 5 Nov 28 journal entries), 3 closed.
- **T3-F3 — CONFIRMED.** `DeskExecutor().publish_py` =
  `~/workspace/stocks-page/publish.py`, `exists() == True`.
- **T3-F4 — CONFIRMED.** Direct probe of `_expiry_for_target`: expiries
  `["2026-11-27"]` with session `2026-11-27` → `None`; adding `2026-11-30`
  → returns `2026-11-30`. Code pools only expiries strictly after the
  session date; the worker's regression test was green in the checker's
  suite runs.
- **T3-F5 — CONFIRMED.** Checker ran both copies of `test_watch.py`:
  **10/10 OK in each**; the two copies are byte-identical (`diff` clean), as
  are the two `forecast_book.py` copies. The fix is existence-checked
  candidate paths (`_add_path` inserts only directories where `is_dir()`
  holds), including the legacy `03-Paper-Trading` / `04-Research` siblings —
  not a hardcoded path. Checker additionally simulated the legacy Astra
  layout (`05-Website/` copy with a sibling `03-Paper-Trading/` holding
  `check_form.py` / `walk_forward.py`): the suite runs **10/10 OK** there
  too, so the legacy layout still works if it reappears.
- **T3-F6 — CONFIRMED (needs-disclosure stands).** On copies of the real
  outbox/ledger/journal/book: recorded payloadHash `10875fc1…` vs checker's
  rebuilt `22050703a5e03d6b9d766438c0f417b054046e2a01e7661084d3dbf9605b716c`
  — the rebuilt value is identical to the worker's claimed post-fix hash.
  `drain_outbox()` on the copies returned `delivered: False` with the
  payloadHash-mismatch refusal; the outbox copy was unchanged afterwards
  (still the single pending record, no `delivered` record appended). Code
  read confirms the hash check runs **before** any publisher invocation, so
  this op can never deliver and cannot double-post. The worker's residual
  note (a publish that succeeds but fails read-back would re-POST an
  identical payload; no idempotency key) is consistent with the drain code
  as read.
- **T3-F7 — PARTIALLY CONFIRMED.** The duplication and the $36.90 are
  confirmed from the records: 2026-11-28 was a **Saturday** (date check);
  the journal holds exactly **5 entry ops** for session 2026-11-28
  (DIR `OP-6274ab8f…`, TWIN `OP-0708879e…`, VOL `OP-b13e2fba…`,
  D1 `OP-86f9543a…`, HEDGE `OP-fafca3de…`) whose structures, 2026-11-30
  expiry, debits and entry costs match the Nov 27 positions carried in
  `packet-2026-11-28.json` 1:1 (e.g. DIR 145/135P ×4, debit $103.50/contract,
  cost $15.20); the five entry costs sum to exactly **$36.90**; the journal
  equity op walks main equity **$96,380.55 → $96,343.65** with
  `newEntryCosts 36.9`, and Account B's equity op is $47.56 → $47.56.
  **The site-side claim is REFUTED as of checker time:** a live read of
  `https://stocks.wardenlog.org/api/data` on 2026-11-29 ~17:40 CST shows
  paper equity **$96,343.65** (not $96,380.55), `asOf "Sat, Nov 28"`, 23
  open rows including the five Nov 28 duplicates, and a history collapsed
  to the two Nov 28 points ($100,000 start → $96,343.65) — i.e. the site no
  longer disagrees with journal equity, but it carries the pre-T3-F2-fix
  (journal-only) payload shape, and it was **not** delivered via OP-ce98
  (still pending — see T3-F6), so a different publish route landed it
  between the worker's run and the checker's read. Attribution is UNKNOWN
  (other audit arms were editing `~/workspace/stocks-page/` concurrently,
  mtimes 23:31–23:33 UTC). The F7 disclosure premise — "the number Jordan
  was shown ($96,380.55) is the site's" — is stale and needs updating
  before this finding is presented.
- **T3-F8 — CONFIRMED.** Checker recomputed: executor
  `stock_cost(100, 155.38) = 5.1076` → $5.11; hand arithmetic identical
  ($2.00 + $3.1076). The ledger's BH line (PT-2026-11-24-01) books
  "Entry cost $5" — the $0.11 gap is as claimed. Disclosure-only; no ruling
  made by the checker.
- **Verified-clean spot checks — CONFIRMED.** (a) Account B Nov 28 check,
  run by the checker against `research/check_form.py`:
  `check_form(47.56, 4.35, 2.92, 3.05)` → `allIn 305.650`,
  `equityLimit 33.2920`, `eligible False` (reasons: above 70% of equity,
  insufficient cash); hand check: all-in = 100 × 3.05 + 0.65 = 305.65,
  70% × 47.56 = 33.292. (b) Scoring: the checker's own from-scratch RPS
  implementation matches `forecast_book.rps` and the worker's fixtures on
  all four cases (0.06 / 0.10 / 0.0 / 0.5); Brier per `score()` is
  `(pUp − up)²`, hand value for pUp 0.4 / down outcome = 0.16; Winkler
  interval80 hand values 20 (close 94) and 60 (close 90) match the module's
  width + 10 × overshoot formula.

### Test state (checker's own runs)

- `test_desk_executor.py` at checker start: **35 tests, exactly 1 failure** —
  `test_payload_from_real_ledger_matches_live_shape`, `AssertionError:
  18 != 12` (forecast-row fixture drift), as the worker reported; the other
  baseline failure (field-by-field `asOf`) now passes.
- `shadow_compare.py`: **26/26 MATCH, 0 rule gaps** (A 3 + B 17 + C 6),
  verified twice.
- Concurrency note: during checking, the separate C-3 arm landed work in
  the same files (suite grew 35 → 40 tests; a new failure appeared inside
  its own `TestT015CloseC3` test). That failure is C-3 scope and was not
  checked here. The T3-scoped subset re-run after that edit — all 4
  T3 regression tests plus settlement/drain/publication tests, 9 tests —
  is **OK**, and the only T3-scope failure remains the forecast-row drift.

### Append-only integrity

**CONFIRMED — no append-only record was modified by the worker.** mtimes:
`desk-journal.jsonl`, `desk-outbox.jsonl` and `paper-trade-ledger.md` all
2026-11-29 04:14:25 UTC (the Nov 28 apply); `forecast-ledger.md` and
`watch.sqlite` 2026-11-29 ~13:02 UTC (the Nov 29 AM registration) — all
predate the worker's edit cluster (2026-11-29 23:33 UTC:
`desk_executor.py`, `test_desk_executor.py`, both `test_watch.py` copies).
Content check: **32** journal `apply` events ↔ **32** `(op OP-…)` ledger
lines, opId sets identical in both directions, no orphans; the outbox still
contains exactly the single pending OP-ce98 record.

### Overall verdict: **SHIP** (T3 scope)

All four code fixes (F1–F4) and the test-suite fix (F5) are independently
confirmed; the needs-disclosure items F6 and F8 are confirmed as described.
The one refuted element is F7's site-state premise, overtaken by a publish
from another route during the audit window — it changes what the owner
disclosure should say, not the correctness of the T3 fixes. Flagged for the
owner/parent: (1) update the F7 disclosure to the live site state measured
above ($96,343.65, gutted history shape, non-OP-ce98 route, attribution
unknown); (2) the live site's collapsed history means the F2 fix has not
reached the published payload — a fresh publication from current code
(the worker's F6 recommendation) would repair both the history and the
closed-rows count (live shows 0 closed; the rebuilt payload carries 3).

---

## 7. ADDENDUM by the T2 arm (coordinator priority assignment, 2026-11-29 evening) — C-3 / C-4

### C-3 — CRITICAL — FIXED — No H2H close was possible; the generic open-position loop is NVDA-only
- **Confirmed as assigned.** Frozen protocol (`head-to-head-earnings-test.md` §Exit, byte-identical, read-only throughout) requires both families on a name to CLOSE at the first desk run after its print — MDB in the Dec 2 run, CRM and RY in the Dec 3 run — at that session's chain mid minus exit costs, with hold-to-expiry hypotheticals recorded at the expiry runs (Dec 4 for MDB/CRM, Dec 18 for RY). Pre-fix `desk_executor.py`: `_t015` only staged entries; no H2H close op and no hypothetical logic existed anywhere. Worse, the generic open-position loop prices every position from `chain_index(packet chain, "NVDA")` and settles intrinsic against the NVDA `close`, so a staged H2H position would have hit the leg-absent mark-blocked path on Dec 2/3, and any expiry settlement would have been priced against NVDA's close rather than the name's own.
- **Fix (desk_executor.py, machinery only — no formulation/economics change; exit pricing is the existing chain-mid-minus-D-1-cost model):**
  - H2H positions (slot `H2H-L`/`H2H-S` or id `H2H-<date>-<SYM>-<L|S>`) are partitioned OUT of the generic loop in `plan_operations` and handled by new `_t015_position_ops`, priced ONLY from the position's own name's frozen chain/close (`packet.t015Chains[symbol]`, `chain_index({"X": spec})`, underlying = spec `spot`).
  - Frozen schedule tables: `T015_CLOSE_RUNS = {2026-12-02: (MDB), 2026-12-03: (CRM, RY)}`, `T015_EXPIRY_RUNS = {2026-12-04: (MDB, CRM), 2026-12-18: (RY)}`. On a close run: `kind="exit"` op at own-chain mid minus exit costs, with `netPnl1x/2x/3x` (protocol §Scoring cost levels), `realizedMovePct` (when the position carries `entrySpot`) and `impliedMovePct` recorded. The playbook 50%-of-max-profit early close for short premium is evaluated on any earlier run carrying the name's chain. If a position reaches expiry still open, it settles at intrinsic vs its OWN close, with the T3-F1 D-1 rule (missing/defective final quote → recorded `settle-blocked`, never $0 exit cost). A missing/unpriceable own chain on any path is a recorded `close-blocked`/`settle-blocked`/`mark-blocked` exception — never a silent skip, never NVDA pricing.
  - Hypotheticals: new `_t015_hypothetical_ops` runs on the expiry runs over `packet.t015ClosedPositions` (new packet field, same position shape) and emits `kind="hypothetical"` ops (`hypotheticalValue`, `hypotheticalGrossPnl`, `hypotheticalNetPnl1x/2x/3x`) at intrinsic vs the name's own expiry close. `_state_apply_ops` has no branch for kind `hypothetical`, so a hypothetical can never alter the recorded close (proven by test). Missing own chain/final quote → recorded `hypothetical-blocked` exception.
  - `ledger_line` now carries the new scoring fields (`netPnl1x/2x/3x`, `realizedMovePct`, `impliedMovePct`, `hypothetical*`, cap fields) into the ledger record; keys are emitted only when present, so existing op lines are unchanged.
- **Regression tests** (`test_desk_executor.TestT015CloseC3`, 5 tests, all passing): MDB pair closes in a simulated Dec 2 run at its own chain mid minus exit costs (mark $220.00, gross −$340.00, exit $21.30, net1x −$374.30 / 2x −$408.60 / 3x −$442.90, realized +10.0% vs implied 17.2%); Dec 2 run without the MDB chain → single `close-blocked` exception, no NVDA pricing; CRM (−$241.30) and RY condor (−$5.20, closed not settled, expiry Dec 18) close Dec 3 at their own chains; Dec 4 hypothetical for MDB recorded (value $0, hypothetical net1x −$576.30) with the recorded close and closed-list provably unchanged after state application; an NVDA DIR position in the same Dec 2 packet is marked from the NVDA chain exactly as before ($90.00).
- **Packet contract the desk cron (T5) must satisfy — coordinator to confirm before Dec 2:** (a) Dec 2 packet carries `t015Chains.MDB`, Dec 3 packet carries `t015Chains.CRM` and `t015Chains.RY` (that session's chains, same shape as entry); (b) openPositions entries for H2H positions carry `legs` (with `expiry/type/strike/sign`), `debit` (per-contract $; negative for the condor credit, or a `credit` field), `entryCost`, and ideally `symbol`, `entrySpot`, `impliedMovePct`, `maxRisk` (symbol/entrySpot fallbacks: symbol parses from the position id; realized-move fields are omitted if `entrySpot` is absent — the close itself does not depend on them); (c) Dec 4 packet carries `t015ClosedPositions` = the two closed MDB positions + two closed CRM positions and Dec 18 the two RY positions, plus those names' expiry-session `t015Chains`. If (a) is missing, the executor now records a loud close-blocked exception instead of mispricing — the run will show it, but the protocol close would slip a day, so (a) is the critical path.
- **Verification:** `test_desk_executor` 40 tests (35 + 5 new): only failure is the pre-existing fixture-drift failure documented in §6 above (forecast rows 18 != 12), unchanged. Nov 28 retained packet replay: 32 ops, 0 H2H ops (unchanged). `test_watch` (website) 10/10.

### C-4 — MEDIUM — FIXED (executor layer) — Appendix A G3 portfolio cap was checked nowhere
- **Confirmed:** neither the desk cron nor the executor checked the study-wide cap (planned sum of max risks ≤ $3,000 target, hard ceiling $4,500; excess family recorded excluded-for-cap). Per the assignment, the defective proposed cron-body text was NOT relied on; the check now lives in the executor, the sound layer.
- **Fix:** `_t015(packet, open_risk=...)` — `plan_operations` passes the summed max risk of H2H positions already open (`maxRisk` field; fallback |basis| × contracts; unknown risk counts at the $750 per-position ceiling). A running sum accumulates each staged family's `maxRisk`; a family whose staging would take the sum over $4,500 is NOT entered and NOT re-struck — instead a `no-trade` op is recorded with `excludedForCap: true`, `capSumBefore`, `capHardCeiling` and a reason naming Appendix A G3 (the ledger line carries these fields; transcription of the exclusion into `T-015-STUDY-RECORD.md` remains the desk report's step — the executor never writes study records). Successful entries record `capSumAfter`. With protocol sizing (≤$500 target / ≤$750 ceiling per position), the full slate's planned sum is ≤ $4,500 by construction, so the check is a guard, not an expected Dec 1/2 event.
- **Regression test:** `TestT015CloseC3.test_g3_cap_excludes_excess_family_never_restruck` — open sum $3,900 (synthetic) + CRM-LONG $560 = $4,460 staged (`capSumAfter` 4460); + CRM-SHORT $450 = $4,910 > $4,500 → no-trade with `excludedForCap` true and no entry op for the family.

---

## Checker verdict (C-3/C-4 fix)

Independent checker arm, 2026-11-29 evening. Every item below was verified
with the checker's own runs and fixture probes (probe script run against
fixture copies / in-memory packets only — no live apply against real desk
state, journal, or book). The worker's test assertions were not taken as
evidence; where the checker's fixtures differ from the worker's, that is
stated.

### Per-item verdicts

- **Item 1 — Suite state — CONFIRMED.** Checker's own run of
  `test_desk_executor.py`: **40 tests, exactly 1 failure** —
  `test_payload_from_real_ledger_matches_live_shape`,
  `AssertionError: 18 != 12` (the known forecast-row fixture drift).
  All 5 `TestT015CloseC3` tests pass (MDB pair close, close-blocked
  without own chain, CRM/RY Dec 3 closes, hypotheticals, G3 cap).

- **Item 2 — Hand-verified MDB Dec 2 close — CONFIRMED.** Checker's own
  arithmetic from the fixture inputs (MDB-L: debit $560.00, entryCost
  $13.00, 1 contract; Dec 2 own chain: 245P 0.10/0.30, 355C 1.90/2.10,
  spot 330 vs entrySpot 300): put mid 0.20 + call mid 2.00 → mark
  $220.00; gross = 220 − 560 = −$340.00; exit cost per leg = half-spread
  $0.10 × 100 + $0.65 = $10.65, × 2 legs = $21.30; net1x =
  −340 − 13 − 21.30 = **−$374.30**, exactly the worker's claimed figure.
  Cost levels also recompute: net2x = −340 − 2×(13 + 21.30) = −$408.60;
  net3x = −340 − 3×34.30 = −$442.90; realized move = 330/300 − 1 =
  +10.0% vs implied 17.2%. All match the executor's op.

- **Item 3 — H2H priced only from its own name's chain — CONFIRMED.**
  Checker's probe was adversarial in a way the worker's was not: the
  Dec 2 packet's NVDA chain was loaded with the MDB position's exact
  strikes (245P and 355C at 9.90/10.10 — a borrowed price would have
  produced a ~$2,000 mark/exit). With no MDB chain the position produced
  exactly one op: `kind="exception"`, `action="close-blocked"`, no mark,
  no netPnl, reason "never priced from the NVDA chain". Variants also
  confirmed: `t015Chains` carrying only a CRM chain (with MDB strikes in
  it) → still `close-blocked`; a non-close day (Dec 1 session) → single
  `mark-blocked`; expiry day (Dec 4 session) → single `settle-blocked`.
  In no variant was an NVDA price used.

- **Item 4 — Hypotheticals cannot alter a recorded close — CONFIRMED.**
  Checker built desk state from a fixture entry + the Dec 2 MDB close
  op (recorded close pnl −$374.30), snapshotted `closed`, `positions`
  and `equities` as JSON, then planned the Dec 4 expiry packet
  (hypothetical op emitted: value $0, hypothetical net1x −$576.30 /
  2x −$592.60 / 3x −$608.90 — the checker's 2x/3x recompute: gross
  −560 − k×(13 + 3.30) matches) and applied the hypothetical ops via
  `_state_apply_ops`. After application, `closed`, `positions` and
  `equities` are byte-identical to the snapshots; the recorded close
  stands at −$374.30. (`_state_apply_ops` has no branch for
  `kind="hypothetical"`, as the worker claimed.)

- **Item 5 — G3 cap — CONFIRMED (full match, not partial).** Checker's
  own scenarios, distinct from the worker's numbers:
  (a) Over-ceiling: open sum $3,900 (2 × $1,950 synthetic) + CRM-LONG
  $560 = $4,460 → staged (`capSumAfter` 4460); + CRM-SHORT $450 =
  $4,910 > $4,500 → exactly one op for the family, `action="no-trade"`,
  `excludedForCap: true`, `capSumBefore` 4460, `capHardCeiling` 4500,
  no entry op, no re-strike.
  (b) Exact boundary: open sum $3,490 (2 × $1,745) + $560 = $4,050,
  + $450 = **exactly $4,500** → both families stage as entries,
  the second with `capSumAfter` 4500.0 and no exclusion. The ceiling
  is a strict `>` comparison, as Appendix A requires ("exceed the
  hard ceiling").
  (c) Planned $3,000 tier: the code does more than the assignment's
  fallback expectation. `T015_TARGET_CAP = 3000` exists; any staged op
  whose running sum crosses $3,000 (but not $4,500) is still staged —
  matching G3's text, whose exclusion sentence names only the hard
  ceiling — and carries `capPlannedExceeded: true` +
  `capPlannedTarget: 3000.0`, which `ledger_line` renders into the
  ledger record (checker verified the rendered lines for both the
  staged-over-planned entry and the excluded-for-cap no-trade). A
  Dec 1 MDB staging under the planned sum (capSumAfter 560 → 1010)
  carries no planned-exceeded flag. Judged against Appendix A G3's
  text, the implementation matches the protocol: hard ceiling excludes,
  planned tier is recorded/reported, never silently crossed.

- **Item 6 — Nov 28 packet replay unchanged — CONFIRMED.** Checker's
  own replay: `plan_operations` on the retained
  `packets/packet-2026-11-28.json` produces **32 ops, 0 H2H ops**,
  exactly as claimed.

- **Item 7 — No append-only real records written — CONFIRMED.**
  Read-only checks against the T3 checker's recorded state:
  `desk-journal.jsonl` — 32 lines, 32 `apply` events, mtime
  2026-11-29 04:14:25 UTC (the Nov 28 apply);
  `desk-outbox.jsonl` — 1 line, still the single pending
  `OP-ce98a2b3ab1f7fb9cc29` record, same mtime;
  `paper-trade-ledger.md` — same mtime, 32 `(op OP-…)` lines.
  All predate the fix work; only `desk_executor.py` and
  `test_desk_executor.py` carry today's fix-cluster mtimes
  (23:39–23:40 UTC).

- **Item 8 — Missing `t015Chains` degrades safely — CONFIRMED.**
  Checker's Dec 2 fixture packet with H2H open positions and the
  `t015Chains` key absent entirely (verified absent, not empty):
  `plan_operations` completes with no exception/crash and no silent
  skip — the MDB position yields the recorded `close-blocked`
  exception of Item 3, and the Dec 2 staging side (CRM/RY) yields
  recorded `no-trade` ops ("no frozen chain in packet — recorded
  no-trade, slate shrinks") for both families of both names.
  One lesser gap, named for the record (not a ship blocker): if the
  Dec 4 / Dec 18 packet omits `t015ClosedPositions` entirely, the
  hypothetical path emits **no op at all** — no blocked exception —
  because it iterates the field's contents. Hypotheticals are
  comparison-only under the protocol and cannot affect any close,
  equity, or score, so the silence costs a comparison record, never a
  wrong number; but it is the one place in the new code where a
  missing packet field is silent rather than loud.

### Packet-contract risk (checker's judgment)

The executor side is safe under contract failure: every missing-field
path the Dec 2 run depends on degrades to a recorded exception or
no-trade, never to a crash, a silent skip, or a borrowed NVDA price.
The residual risk is therefore entirely on the packet-production side
(the T5 desk cron), and it is a *timeliness* risk, not a correctness
risk: if the Dec 2 packet lacks `t015Chains.MDB` (or carries H2H
openPositions without `legs`/`debit`/`entryCost`), the run will show a
loud `close-blocked` but the protocol close slips a day and must be
recovered by amendment, since the frozen schedule keys closes to the
session date. The Dec 2 packet carrying (a) `t015Chains.MDB` from that
session's chain and (b) the two MDB openPositions with legs, debit
(negative-via-`credit` also accepted), and entryCost is the critical
path and should be preflight-checked before the run. The
`t015ClosedPositions` silence noted in Item 8 should be on the Dec 4
packet checklist for the same reason, at lower stakes.

### Overall verdict: **SHIP** (C-3/C-4 scope, for the Dec 2 desk run)

No item refuted. The C-3 close machinery prices H2H positions only
from their own names' chains, blocks loudly when it cannot, records
hold-to-expiry hypotheticals without touching recorded closes, and
the C-4 executor-layer G3 check enforces the $4,500 hard ceiling with
the $3,000 planned tier recorded — all independently re-derived by
the checker, including the −$374.30 MDB close by hand. The Dec 2 run
can execute the frozen protocol correctly with this code, conditional
only on the packet contract above, which is a cron-side preflight
matter, not a defect in this fix.
