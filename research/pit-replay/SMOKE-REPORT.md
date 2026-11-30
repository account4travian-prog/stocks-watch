# PIT-Replay Smoke Report — dual eligibility + calendar-2023 real-archive run

**Date:** 2026-11-28 (America/Chicago) · **Decision implemented:** Jordan, 2026-11-28 19:39 CT — session EXISTENCE facts derive eligibility from the published exchange calendar; all PRICE facts (closes) stay gated at their own `ts_recv`. Nothing about price eligibility loosened.
**Design:** `PIT-REPLAY-DESIGN.md` §2/§3/§5/§6 · **Predecessors:** `PHASE-1-EXIT.md` (SHIP), `PHASE-2-EXIT.md` §9 (the `pending_target` finding), `PHASE-2-EXIT-ADDENDUM.md` (sealed archive, GRADES HOLD, checker SHIP).
**Status vocabulary:** VERIFIED = read/ran by the named arm · REPORTED = another arm's record · UNKNOWN = not determinable.
**Scope guardrails held:** no Databento interaction of any kind (local files only); no live-system changes (`~/workspace/stocks-page`, live book, ledgers, crons untouched); the sealed archive's stored facts were never rewritten (the checker's before/after SHA-256 of the archive file is unchanged); no skill language anywhere in this report — the smoke describes mechanics, not merit.

**Verdict: the smoke PASSES.** The `pending_target` block is removed by the adopted decision, the full regression is green, the independent checker returns **SHIP**, and the production reference rule ran end-to-end over a full calendar year of real data with zero skips and zero typed failures.

## 1. Implementation — dual eligibility (Worker A; coordinator- and checker-verified)

**One source file changed:** `build/pit/calendar.py`, plus one new test file `build/tests/test_dual_eligibility.py` (14 tests). `pit/archive.py`, `pit/clock.py`, `pit/worker.py`, `pit/book.py`, the Phase 2 adapter, and all stored facts are unchanged.

**The defect it fixes.** `Calendar.from_archive` built the session set from `archive.visible_facts(cutoff, field="session")`, and the Phase 2 statistics adapter had stamped each session fact's `eligible_us` = that session's own last `ts_recv` (~20:00 UTC on the session day). At any PM origin cutoff no future session was visible, so `nth_subsequent_session` returned None for every horizon and every worker leg skipped `pending_target` (Phase 2 run-1 A/B: 0 issued vs 132 scored under calendar-ahead eligibility).

**The mechanism, as built** (`Calendar.from_archive`, two steps):
1. **Listed-ness gate.** Session keys are enumerated from `visible_facts` at a far-future bound, applying the Archive's own winner/tombstone/quarantine semantics: a key whose winning version is a tombstone, or that is excluded by the F1 same-sequence-conflict rule, is not listed; `value_int == 0` winners are excluded.
2. **Two-class existence bound.** For each listed key, the earliest non-tombstone version's stamp (via `fact_history`, in source-sequence order) is classified:
   - **Tape-stamped** — the stamp falls within the session's own America/New_York day. The record exists because the session traded (the adapter stamps `release_upper` = the session's own last `ts_recv`); the listing it evidences is the standing published exchange calendar, whose publication bound precedes the replay window. Existence is eligible at **every** cutoff.
   - **Publication-stamped** — the stamp falls outside the session's own ET day (Phase 1 fixtures' advance bounds; any retroactive listing). The stamp IS the publication bound of the calendar version that first lists the session: existence is eligible only **strictly after** it (equality defers, per the design's strict-before cut).
   Notices (`calendar_notice` facts) are unchanged: read at the true cutoff, applied in deterministic content order — closure discards, open adds — so an announced-later closure still removes its session only from its announcement onward.
   Price paths are untouched: `clock.visible_closes` still reads `field="close"` at the true cutoff, and closes remain eligible exactly at their own `ts_recv`. Target resolution and origin enumeration may use existence-eligibility; slice price content may not, and does not.

**The derivation, in one paragraph.** The sealed session facts carry no calendar-publication bound — their stored `eligible_us` is a tape stamp, not a publication time. The calendar layer therefore derives existence-eligibility from the *kind* of stamp: a stamp produced by the session's own trading (within its own ET day) cannot be a publication bound — a calendar published in advance is never stamped by the trading it lists — so such a listing inherits the standing calendar's bound, which precedes every origin that can project it. A stamp at any other time is treated as what it is: the publication bound of the calendar version that first listed the session, gated strict-before like every other fact. This is the design's own model (§2/§4.3: sessions seeded from exchange-published calendars, knowable in advance; exception notices carry announcement-time eligibility), and it is why the Phase 1 fixtures — which stamp session facts with publication bounds directly — behave identically before and after the change.

**Fix history (recorded, not smoothed over).** The first implementation read the listing set at the far bound with no per-listing bound at all. Worker B's post-change re-run caught it: `test_controls.TestControl2PrefixInvariance.test_prefix_invariance_real` FAILED (slice hashes differed at origin 2025-02-07) because the control appends a session listing for 2025-03-03 stamped eligible 2026-01-05 — a later calendar version — and the blunt read made it visible to Feb-2025 origins, violating the design §5 prefix rule for future calendar files. The two-class refinement above is the fix: the retroactive listing is publication-stamped and bound-gated. The checker's independent probe confirms the A/B slices at the sampled origin are now identical in **every** field (the blunt version differed only in `calendar.sessions`).

## 2. Regression (Worker B baseline; Worker B2 post-change — both VERIFIED by their own runs; coordinator spot re-run below)

| Suite | Baseline (pre-change) | Post-change (final tree) |
|---|---|---|
| Phase 1: `python3 -m unittest discover -s tests` from `build/` | 95 tests — OK | **109 tests — OK** (95 + 14 new dual-eligibility), 0 failures/errors |
| Phase 2: `test_census_fixes.py` (direct run) | PASS | **PASS** (all five L1/L2 probes + controls) |
| Phase 2: `test_synthetic_dbn.py` (official venv) | PASS | **PASS** (v1 / v1+zstd / v3 dual-decoder agreement) |

The interim prefix-invariance failure does not reproduce on the final tree. Coordinator's own verification: re-ran `tests.test_dual_eligibility` + `tests.test_calendar` on the final tree — 19 tests OK; read `smoke-2023-results.json` directly (values below match it exactly).

## 3. Independent checker — verdict SHIP (bylined, `phase2/reports/checker-smoke-report.md`)

- **(a) No early price exposure — PASS.** 15 sampled origins across the sealed range; **16,968 closes** enumerated from the slices and checked via `fact_history`: every close's `eligible_us` is strictly before its origin's PM cutoff (tightest margin ≈ 7.0 hours), and no slice contains a close after its origin session. The checker's own equality fixture: a revision eligible exactly at origin 2025-03-13's PM cutoff is absent from that slice and present in 2025-03-14's. Existing canary/equality suites (`test_controls`, `test_asof`) re-run by the checker: 34/34 OK.
- **(b) Cancelled session — PASS.** Fixture on the real Dec-2024/Jan-2025 session dates with tape-stamped listings including 2025-01-09, plus a closure notice stamped 2024-12-30T17:00Z (checker's fixture choice, labeled). Before the notice (PM 2024-12-27): Jan 9 is in the calendar, is the h=5 target from 2025-01-02, and a worker leg targeting it is issued and book-committed. After the notice (PM 2024-12-31): Jan 9 is out of the calendar, building it as an origin returns a typed `no_vintage` skip, and h=5 from Jan 2 lands on 2025-01-10. The pre-notice slice recomputed after the notice exists is **byte-identical** (same `slice_id`) — forecasts issued before the amendment stand as issued.
- **(c) Prefix invariance, independent fixture — PASS.** The checker's own 30-session market vs the same market + later records (future listing stamped 2026, future close amendment, future split, future-close tombstone): slice IDs and issue hashes identical at all 3 sampled origins, zero differing fields.
- **(d) Grades/bounds unchanged — PASS.** All 16,968 probe-(a) closes carry grade `timestamp_verified`; 43 closes cross-checked against `phase2/adapters/decoded-rows.jsonl` across eras: `eligible_us == ts_recv_ns // 1000` and values exact, 0 mismatches — the sealed census (addendum §5/§6) is what the slices actually consume.
- The checker also verified the sealed archive file's SHA-256 is unchanged across the run and its manifest verifies. Its one REPORTED-not-verified note: the "archive/worker/book untouched" claim rests on the coordinator record + consistent mtimes, as no baseline hashes existed for it to prove independently. (Coordinator note: Worker A's changes were confined to `calendar.py` + the new test file by its brief and mtime record; Worker B/B2 touched no `pit/` source.)

## 4. Smoke run — calendar 2023, production rule (Worker B2; results `phase2/adapters/smoke-2023-results.json`; book `build/smoke-2023-book.sqlite`)

**Method.** All PM origins with origin session in 2023 (2023-01-03 → 2023-12-29) over the sealed archive (`verify_manifest()` passed before the run; manifest hash `b5485a20…`). Rule `pm-reference-v1` **as built** — horizons 1/5/21, lookback 252, no reduced-lookback pass. Warm-up comes from the archive's 2019–2022 history through the normal slice path. Every issue was committed to a fresh book before outcomes were ingested; resolution and scoring went through `pit.book` unchanged. Wall clock 298 s.

**Totals (VERIFIED, cross-checked two ways).** Origins attempted **250**, origins OK **250**, origin skips **0**. Legs issued **750** (250 per horizon), legs skipped by typed reason **none at any horizon**, legs resolved **750**, legs unresolved **0**. §3 failure-contract typed failures encountered: **none**. Worker B2 independently re-read the book DB: score rows 250/250/250 per horizon, 750 leg rows all `issued`, 250 issues, 0 stray observations, and recomputed mean RPS/Brier from the stored `score_json` rows — agreement with the results JSON to <1e-9 on every horizon.

**Per-horizon scores** (paired on the same 250 resolved legs per horizon; benchmarks defined below). These are descriptive mechanics for one window — see the N_eff column and §5 before reading anything into them.

| Horizon | Mean RPS — worker | Mean RPS — climatology | Mean Brier — worker | Mean Brier — 0.5 comparator | Mean Brier — climatology P(up) | Raw paired N | N_eff upper bound |
|---|---|---|---|---|---|---|---|
| 1 | 0.09218 | 0.09024 | 0.24957 | 0.25 | 0.24636 | 250 | 250 |
| 5 | 0.18554 | 0.17273 | 0.25255 | 0.25 | 0.23542 | 250 | 50 |
| 21 | 0.21957 | 0.17429 | 0.22425 | 0.25 | 0.17706 | 250 | 11 |

**Benchmark definitions (as computed by the runner).** Climatology per horizon = the empirical five-bucket distribution (cuts −6/−2/+2/+6) and P(up) (fraction strictly positive) of that horizon's split-adjusted settled returns over all parent origins strictly before 2023-01-01 — 1,008 returns per horizon (h1 buckets [36, 178, 547, 206, 41], P(up) 0.5367; h5 [137, 167, 257, 234, 213], P(up) 0.5734; h21 [227, 75, 132, 101, 473], P(up) 0.6419) — held fixed across the window and scored on the same realized buckets as the worker. The 0.5 comparator is the design §6 binary-direction comparator (valid for Brier only). N_eff upper bound per design §6: min(non-overlapping spot-to-target window count, floor(unique resolved origin sessions / horizon)) — h21's bound of 11 is set by the floor term (non-overlap count 12). Arithmetic facts, stated without interpretation: the worker's mean RPS is above climatology's at all three horizons in this window; the worker's mean Brier is above climatology P(up)'s at all three horizons and above the 0.5 comparator at h5 only.

## 5. Known limits

- **Descriptive only.** Per design §6, N_eff below 50 permits descriptive scores only and below 100 no calibration claim; h21 (≤11) and h5 (≤50) sit at/under those floors, and this is a single 12-month window, one instrument, one source, one pull vintage. The smoke proves the path runs correctly on real data under the adopted decision — it is not evidence about the reference rule's quality, and no parameter, weight, or formulation element may change on its basis.
- **Realized-listing-set caveats (from the derivation).** (i) A session key whose winning version is a tombstone, or that is F1-conflict-excluded, is unlisted at *every* cutoff — including cutoffs before the tombstone's own eligibility; the designed removal channel is the calendar notice, which is cutoff-relative. No tombstone or conflict exists in the sealed archive (0 verified), so this is a stated limit, not an observed effect. (ii) A closure announced later for a session that never traded (2025-01-09 in the real archive — no tape, hence no session fact) is absent at every cutoff rather than removed at announcement; pre-announcement origins in late Dec 2024 therefore project targets on the realized calendar. Probe (b) proves the amendment mechanism where a listing and a notice both exist.
- **First-stamp classification.** The tape/publication class keys on the *first* listing's stamp only (the decision's "calendar version that first lists the session," implemented literally); a later re-stamp does not reclassify.
- **`ts_recv` remains an observer bound** (Databento NY4 capture), not a public-dissemination proof — Phase 0 caveat 2, unchanged. The "conditional" on the closes' `timestamp_verified` grade (addendum C1) still travels with the grade.
- **Performance.** `from_archive` issues one `fact_history` query per listed session per call; the 250-origin smoke took 298 s end-to-end. A full-range clock run will scale roughly linearly in origins; a per-archive memo is a known, trivial follow-up if Phase 3 timing bites. Not optimized now, by the minimal-change rule.
- **Warm-up note.** No early-2023 origin skipped for lookback: the 2019–2022 archive history satisfies the 252-return chain at all horizons from the window's first origin. (In a window starting nearer the archive's 2019 start, typed `no_vintage` skips would be the expected, honest result.)

## 6. What Phase 3 would still need (NOT authorized — nothing here was started)

Phase 3 per the design is the full 2020–2025 replay plus the drift/final reporting layer. Outstanding, in dependency order:

1. **A Phase 3 authorization and a frozen evaluation protocol before any run.** Design §6's walk-forward discipline (2020–22 engineering/exploratory, 2023 rehearsal, implementation frozen before a single 2024–25 evaluation) must be reconciled with the fact that this smoke has now consumed calendar 2023 as its window — 2023 can serve as the rehearsal year, but that designation, the freeze point, and the treatment of split-boundary-crossing pairs in fold summaries must be written down *before* the 2024–25 data is scored, not after.
2. **Full-range run machinery at scale:** ~1,508 origins × 3 horizons through clock → worker → book, with the performance question in §5 answered (memoize the calendar's per-key bound derivation per archive open, or accept the linear cost with a measured estimate), plus checkpoint/restart exercised at that scale.
3. **The full reporting layer of design §6:** Murphy reliability/resolution/uncertainty decomposition with group sizes, fixed-bin reliability tables, paired denominators with exclusions named, coverage by trailing-volatility regime and earnings windows known at the time, leave-one-year-out results, and the §6 effective-N machinery (Bartlett inflation through 21 lags, 21-session block bootstrap with manifest seed) — the smoke computed only the simple N_eff upper bound.
4. **The independent hand-ledger audit** (design §5): ≥24 origins spanning all six years including each exception class, checker blinded to scores until timing verdicts are signed. The smoke's checker probes are gate-integrity evidence, not this audit.
5. **Drift replay:** re-running settled windows under later archive revisions to measure score drift per the formulation's Layer 9 drift tiers — requires a second archive revision to drift against (e.g., a future data pull or a corrected vintage), which does not exist yet; any new Databento pull remains subject to Jordan's per-action go and the card rule.
6. **Registry/trial hygiene:** if — and only if — the full replay motivates a proposed change, it goes through the existing gates (trial number, triple-vet, blind challenger, Jordan's go) before anything touches the formulation. The smoke proposes no change.

## Pointers

- Implementation: `build/pit/calendar.py` (module docstring, DERIVATION) · tests: `build/tests/test_dual_eligibility.py`.
- Regression record: `phase2/reports/smoke-regression-baseline.md` (baseline + post-change comparison).
- Checker: `phase2/reports/checker-smoke-report.md` (+ `checker_smoke_probes.py`, `checker-smoke-results.json`).
- Smoke: runner `phase2/adapters/smoke_2023.py` · results `phase2/adapters/smoke-2023-results.json` · book `build/smoke-2023-book.sqlite` · slices `build/data/slices-smoke-2023/`.
- Run state: `phase2/SMOKE-STATUS.md`.
