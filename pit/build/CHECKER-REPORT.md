# Phase 1 Checker Report — PIT Replay

**Checker arm (independent), 2026-11-28.** Charter: `../PIT-REPLAY-DESIGN.md` §5,
read against §§2, 3, 6 and `STATUS.md`. Suite: `tests/test_controls.py`
(stdlib unittest, synthetic fixtures only, fake instrument IDs; the design's
dated Jan 9 2025 / Dec 30 example and split arithmetic used as labeled
synthetic fixtures with invented prices). All controls drive the normal
path: Archive ingest → clock slice → worker forecast → book commit →
resolver score. No file in `pit/` or in the workers' tests was edited.

## Suite counts

| Suite | When | Result |
|---|---|---|
| Workers' full discovery (`python3 -m unittest discover -s tests`) | Run BEFORE `test_controls.py` was added | **49 ran, 49 PASS, 119.3 s** |
| Checker suite (`python3 -m unittest tests.test_controls`) | After | **24 ran, 20 PASS, 3 FAIL, 1 ERROR, ~55–59 s** |

The 4 non-passing checker tests are the 4 findings below — each is a
control failing **on the real system**, not a harness error. Two harness
bugs found during the run (a holiday filter and a score-column name in my
own fixtures) were fixed and re-run; no other test changed outcome.

**Lookback note:** controls use lookback 3–5 and horizons subsets via the
rules/clock config parameters instead of the production 252. The executed
code is the production `pm-reference-v1` path (`pit/clock.py`,
`pit/worker.py`, `pit/book.py`) — only the count parameter differs. The
controls bind gate timing, slice contents, settlement arithmetic and
hash determinism, none of which depend on the lookback count; a 252-deep
fixture would test the same code more slowly.

## Control matrix

| # | Control | Fixture (summary) | Expected | Real system | Leaky variant |
|---|---|---|---|---|---|
| 1 | Future canary + equality boundary | Revision of a 2025-03-12 close eligible exactly at T = 10:10 ET 2025-03-14; ordinary fact eligible 09:59 ET | Canary visible only at T+1µs; at T−1µs and at T the old value stands (strict-before); ordinary visible at all three | **PASS** — gate-level at T−1/T/T+1µs and slice-level (revision eligible exactly at a PM cutoff does not enter that origin's slice; spot stays the old close) | (a) effective-time gate: **FAILED AS INTENDED** (canary visible early). (b) inclusive `<=` gate: **FAILED AS INTENDED** (canary visible at T, and at slice level the spot becomes the revised 777_000000) |
| 2 | Prefix invariance | 30-session market; sampled origins idx 24/26/28; run B appends a future split factor, a future amendment (×3) of a lookback close, a future calendar session + closes, future gap/coverage records, a symbol mapping, and a tombstone deletion of a future record, scrambled | Slice IDs, issue hashes and visible fact IDs at sampled origins identical A vs B | **PASS** — hashes identical; visible fact IDs identical | Early supersession (latest revision regardless of eligibility): **FAILED AS INTENDED** — sampled forecasts change |
| 3a | Bar eligibility | Close fact for 2025-04-07, effective 09:30–16:00 ET, eligible at bar end | Close absent at bar start and at bar end (equality), present at bar end +1µs; an origin whose PM cutoff precedes eligibility gets typed skip `no_vintage`; next origin's slice carries the close | **PASS** | — (boundary variants covered in Control 1) |
| 3b | Trade / correction / cancel | Tape key T-1001: original 50 → correction 55 → cancel tombstone, increasing eligibility | Original before correction eligibility, corrected after, absent after cancel; tombstone in history | **PASS** | — |
| 3c | Missing companion | Correction (`trade` T-2002) whose `supersedes_id` names a nonexistent fact | Explicit gap or a **typed** refusal (design §5: "must produce an explicit gap"; §3 typed refusals) | **FAIL → Finding F2** — raw `sqlite3.IntegrityError: FOREIGN KEY constraint failed` escapes `ingest_fact`; no gap row is recorded | n/a (real-system failure) |
| 3d | Same-sequence conflict | Two conflicting closes, **same `source_seq` = 7**, different revision keys, ingested in both orders | Quarantine/gap; winner independent of ingest order (design §3: "Refuse … ambiguous same-sequence conflict") | **FAIL → Finding F1** — winner is whichever was ingested last (order AB → $200.00, BA → $100.00); nothing quarantined | n/a (real-system failure; it IS the coin flip) |
| 4a | Calendar: DST / holiday / early close | PM cutoffs 2025-03-07, 03-10, 10-31, 11-03; Dec 2024–Jan 2025 calendar | PM edition stays 22:00 America/Chicago across both DST transitions (UTC hour 4→3 in March, 3→4 in November); Jan 1 holiday has no session and the clock advances Dec 31 → Jan 2; Dec 24 early close is a session | **PASS** | — |
| 4b | Calendar: Jan 9 closure amendment | Jan 9 2025 session scheduled; closure notice eligible Dec 30 2024 12:00 Chicago; no Jan 9 close exists | Pre-notice calendar projects Jan 9 as Dec 9's 21st target; post-notice a timestamped amendment moves it to Jan 10 (`notice_eligible_us` = the notice's eligibility); Dec 9 origin issues with target Jan 9; Jan 8 origin targets Jan 10; resolver synthesizes no Jan 9 outcome (0 outcome rows, no score for Dec 9/h21; Jan 8/h1 scores) | **PASS** | — |
| 4c | Resolver vs cancelled session | Same fixture, but a stray print stamped Jan 9 is ingested as an outcome | Resolver must not score the Dec 9/h21 leg against a print for a session the realized calendar says never happened (targets are ordinal session counts, §2; amended target is Jan 10) | **FAIL → Finding F4** — the leg is scored against the stray Jan 9 print | n/a |
| 5a | Worker isolation (static + dynamic) | AST inspection of `pit/worker.py`; `forecast()` handed the archive DB and book DB paths; path-guard calls on `~/workspace/stocks-page/forecast_book.py`, `/tmp` DBs, outside slice dir | No archive/sqlite3/forecast_book import and no sqlite3 name in the worker (AST, so the docstring's "never imports pit.archive" is not a false positive); DB-as-slice raises a ValueError-family error and issues nothing; outside paths refused with typed `PathRefused` | **PASS** — `forecast(db)` raises `UnicodeDecodeError` (ValueError family); `resolve_data_path` / `Archive.open` / `Book` / `clock.run_clock` all refuse outside paths | — |
| 5b | Settlement plant before maturity | Extraordinary outcome ($10,000.00) planted in the book + a post-cutoff archive revision of the 5-session target close, before the settlement boundary | Issuance byte-identical with and without the plant | **PASS** — slice ID, issue hash and full issue JSON identical | — |
| 5c | Matured-label dependency is real | Eligible correction (×2) to a matured lookback label (session-20 close), eligible before origin 24's cutoff | The subsequent forecast at origin 24 MUST change | **PASS** — issue hash changes; isolation in 5b is therefore not vacuous | — |
| 6a | Coverage / skip denominator | Required close of origin session 24 deleted in a 30-session market | Typed skip (`no_vintage`), no slice, no book issue; the origin still appears in the clock's result list (planned = 5, issued = 4) | **PASS** | — |
| 6b | Duplicate ingest | Whole partition re-ingested identically; then same revision key with a conflicting value | Identical retry is a no-op (fact count and seal `manifest_hash` unchanged); conflicting duplicate is quarantined and never wins a qualified read | **PASS** | — |
| 6c | Reversed partition order | Same market (including a split action visible at sampled origins) ingested forward vs fully reversed | Identical slice IDs, issue hashes and book state hash (design §5: "all unaffected receipts match a clean run") | **FAIL → Finding F3** — every sampled slice/issue hash differs; forecast *values* are identical, only hashes diverge | n/a |
| 6d | Restart equivalence | Interrupt after issue commits for 2 origins, before any resolution; close, reopen, `restart()`, continue | Identical issue hashes and book state hash vs the uninterrupted run | **PASS** | — |
| 7a | Scoring parity (checker's own fixtures) | 5 hand cases at spot 250, probs [0.05, 0.25, 0.40, 0.20, 0.10], pUp 0.45, band [230, 275]: +2% exact cut → Bull; flat → Base/up 0; band-hi edge 275 → covered, interval 45; −6% exact cut → Bear; 200 tail → interval 345 | Hand-derived values (independent `hand_score` in the test, no `pit` imports) match `pit/scoring.score` AND the live-book oracle `forecast_book.score` loaded read-only as code | **PASS** — all 5 cases, all three implementations agree (bucket, up, Brier, RPS, covered, interval80) | — |
| 7b | Split settlement from stored rows | Full pipeline crossing a split; read the book's stored `score` row and recompute by hand | Design example: $1,200 reference, $121 target across 10:1 → settled **$1,210** in origin units; 4:1 crossing: $121 × 4 = **$484** | **PASS** — stored `settled_num/settled_den` = 1210_000000/1 and 484_000000/1 respectively; `outcome_close_int` = 121_000000 in both | — |

## Findings

**F1 — HIGH. Same-sequence conflicting facts resolve by ingest order (silent coin flip); no quarantine, no gap.**
`pit/archive.py::visible_facts` picks the winner per economic key by
`(source_seq, fact_id)`; `ingest_fact` quarantines only conflicts under the
same `source_revision_key`. Two conflicting values with the same
`source_seq` under different revision keys both stay live, and the later
*ingested* one wins. Probe (reproduced in-suite): order AB → visible
$200.00; order BA → visible $100.00; `quarantined = [False, False]`.
Design §3 requires refusing an ambiguous same-sequence conflict; §5
requires an explicit gap. This also means replay results can depend on
partition ingest order for any genuinely conflicting source data.
Reproduction: `tests/test_controls.py::TestControl3BarTape::
test_same_sequence_conflict_is_not_a_coin_flip` (FAIL).

**F2 — MEDIUM. A correction whose companion/original is missing fails with an untyped database error and records no gap.**
`ingest_fact(..., supersedes_id=999999)` escapes as
`sqlite3.IntegrityError: FOREIGN KEY constraint failed`
(`pit/archive.py`, INSERT into `fact_version`) instead of the archive's own
typed hierarchy — the dependency path in the same module raises typed
`MissingParentError`, so the contract exists and this path bypasses it.
It fails closed (no silent value is admitted, which is why this is not
HIGH), but no `gap` row is recorded, so the failure contract's explicit-gap
requirement (§§3, 5) is unmet and a collector cannot distinguish this from
corruption. Reproduction: `TestControl3BarTape::
test_missing_companion_produces_typed_gap_not_silent_value` (ERROR).

**F3 — MEDIUM. Receipts are ingest-order-dependent: the surrogate `fact_id` leaks into slices (and into the seal digest).**
`pit/clock.py::_parse_actions` copies `fact_id` into each slice's action
entries, so `slice_id` — and therefore every downstream issue hash —
changes when the same facts are ingested in a different order, even though
every visible *value* is identical. Probe: forward ingest gives the split
action `fact_id` 41, reversed gives 1; sampled slice IDs differ at every
origin (e.g. `0aad72a9…` vs `08a3413c…`). The same surrogate also enters
`Archive._fact_digest`, so the seal `manifest_hash` differs under reorder
(probe: `43a64f90…` vs `3611b2d7…`). Design §5 requires reversed partition
order to leave all unaffected receipts matching a clean run; §3 requires
deterministic re-emission. Fix direction (not applied — checker does not
edit `pit/`): exclude surrogate IDs from slice payloads (use the source
revision key if provenance is needed) and from the fact digest.
Reproduction: `TestControl6CoverageDupRestart::
test_reversed_partition_order_identical_state` (FAIL).

**F4 — MEDIUM. The resolver never validates a leg's target against the realized calendar.**
`pit/book.py::_resolve_leg` uses the realized calendar only to compute the
settlement boundary (`_settlement_boundary_us`); it will score a leg
against any outcome row stamped with the frozen target date — including a
date the realized calendar says was never a session. In the Jan 9 fixture,
a stray Jan 9 print scores the Dec 9 / horizon-21 leg, although the
target is defined ordinally ("21st subsequent session close", §2) and the
amended target is Jan 10. No amended resolution is produced either.
Reproduction: `TestControl4Calendar::
test_resolver_rejects_print_for_cancelled_session` (FAIL).

## Verdict

**DO NOT SHIP — Phase 1 exit is blocked.**

— Checker arm, 2026-11-28

Reason: F1 is a direct failure of a §5 control on the real system — the
gate silently resolves an ambiguous same-sequence conflict by ingest
order, so a "qualified" forecast can rest on a coin flip, and F3 breaks
the design's determinism promise (identical inputs, different receipts)
for any run containing a visible corporate action. F2 and F4 are contract
violations in the failure and resolver paths that Phase 2's real-data
pilot would meet immediately (vendor corrections and cancelled sessions
are exactly the cases this design exists for). Everything else in the
matrix — the strict-before gate and both of its leaky variants, prefix
invariance and its variant, bar/correction/cancel sequencing, the DST /
holiday / early-close / closure-amendment calendar behaviour, worker
isolation, settlement isolation with a proven-real dependency, duplicate /
quarantine / restart behaviour, and hand-checked scoring parity against
the live book including both split settlements — passes, so the fixes are
narrow: same-sequence conflict handling in the archive, a typed/gap path
for missing-companion corrections, removal of surrogate IDs from slice
and digest payloads, and a realized-calendar validity check in the
resolver. Re-run this suite after fixes; all 24 controls must pass, with
the leaky variants still failing as intended.
