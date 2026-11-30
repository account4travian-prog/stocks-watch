# FREEZE RECORD
Freeze time: 2026-11-28 20:30:26 CST (2026-11-29T02:30:26Z)
Body-SHA-256: 09cbb02bd3d932c49637f24d52440685b83fe4bd0f555a61763fe665601e9331
Verification: split this file at the first occurrence of the marker line `=== PROTOCOL BODY ===`; the body hash is the SHA-256 of all bytes after that line's terminating newline.
Sealed archive seal manifest: b5485a20ece327fd2f470c9ca25abd5160f1b93d9711d559f2b423b9fe483259
=== PROTOCOL BODY ===
# PIT-Replay Evaluation Protocol — Phase 3 (FROZEN)

**Protocol ID:** `pit-replay-eval-v1` · **Freeze time:** 2026-11-28 20:30:26 CST (2026-11-29T02:30:26Z) · **Frozen by:** Phase 3 coordinator, under Jordan's Phase 3 authorization of 2026-11-28.
**Body SHA-256:** the SHA-256 of every byte after the `=== PROTOCOL BODY ===` line, recorded in the header block above that line and in `PHASE-3-STATUS.md`, together with the full-file SHA-256.
**Amendment rule:** this file is never edited after the freeze. Any change is a dated amendment appended under §17, and any run artifact produced before an amendment stays bound to the pre-amendment text. If an amendment changes any definition that affects a number, the affected numbers are recomputed and the report says so.
**Binding scope:** every Phase 3 run, table, test and sentence of interpretation is produced under this protocol. Where this protocol and `PIT-REPLAY-DESIGN.md` §6 differ in wording, this protocol's operational definition governs the computation and the difference is noted in the final report.

## 1. Data under test

- Sealed archive: `build/phase2-archive/` (SQLite + CAS), seal manifest hash `b5485a20ece327fd2f470c9ca25abd5160f1b93d9711d559f2b423b9fe483259`. Every runner must call `Archive.verify_manifest()` before use and refuse to run if it fails (the smoke runner's exit-2 behaviour is the model).
- Contents relied on: 1,760 session facts and 1,760 close facts (one per session, sessions 2019-01-02 → 2025-12-31), 2 split actions (4:1 effective 2021-07-20; 10:1 effective 2024-06-10), grades HOLD per `PHASE-2-EXIT-ADDENDUM.md`. Prices are integer micro-USD in the share units of their own session.
- EDGAR archive: `build/phase2-archive-edgar/edgar-archive.sqlite` (83 filing facts, `day_verified`), used ONLY for the earnings-window slice definition in §11(e).
- No other data. No Databento interaction of any kind. No live-system file is read or written (`~/workspace/stocks-page`, the live forecast book, ledgers and crons are untouched; `pit.scoring` is a reimplementation, parity-tested in Phase 1, and is the scoring code of record).

## 2. Origin set

- Edition: PM only. Cutoff for origin session `s` = 22:00 America/Chicago on `s` (`pit.calendar.session_pm_cutoff_us`), strict-before eligibility, equality defers — exactly as built.
- Origins attempted: every session `s` in the sealed calendar with 2020-01-01 ≤ `s` ≤ 2025-12-31. Expected count **1,508** (2020: 253, 2021: 252, 2022: 251, 2023: 250, 2024: 252, 2025: 250). Enumeration follows `pit.clock.run_clock` candidate sessions in the window; an origin whose session is not in the calendar known at its own cutoff, or whose current close is missing, is an origin skip with the clock's typed reason (`no_vintage` as built) and is reported as such.
- Session existence at the cutoff follows the adopted dual-eligibility rule (Jordan, 2026-11-28): existence from the published calendar as implemented in `pit/calendar.py`; all price facts stay gated at their own `ts_recv`. The `pit/` source tree is frozen for the duration of Phase 3: the run uses the tree as it stands at this protocol's freeze (regression state 109/109). Any change to `build/pit/` after the freeze voids the run and requires an amendment under §17 before re-running.

## 3. The rule under test (exactly as built)

`pm-reference-v1` = `pit.worker.DEFAULT_RULES` verbatim: horizons [1, 5, 21] subsequent sessions; lookback 252; cuts_pct [−6, −2, +2, +6]; band quantiles [0.10, 0.90]; serialization 1,000,000 units. Per horizon leg, per `pit.worker.forecast` on the origin's slice:

- Lookback = the slice's lookback entries for that horizon: settled, split-adjusted, price-only returns of the last 252 consecutive planned parent origins whose horizon target has settled by the origin (chain breaks at the first knowable gap, per `pit.clock._lookback_entries`). A gap entry in the window, or fewer than 252 settled returns, skips the leg with the typed reason the worker emits (`no_vintage` as built, carrying the gap's reason where one exists).
- Buckets: return on a cut enters the upper bucket (`bisect_right` semantics). Bucket masses = exact counts / 252. P(up) = fraction of the 252 returns strictly positive, serialized with the distribution via the largest-remainder 1e6-unit partition over (bucket, direction) cells, ties by ascending bucket then direction ("down" before "up"); all reported probabilities are the serialized units / 1e6.
- Band: nearest-rank 10th/90th percentiles of the 252 settled target values (in origin share units), per `pit.worker.nearest_rank`.
- Targets: the 1st/5th/21st subsequent session in the calendar known at the cutoff (projected target, frozen at issue). Settlement: the target session's official close multiplied by the cumulative split ratio between origin and target sessions (design §3 convention), resolved by `pit.book` under its freeze rule — the latest proved close eligible strictly before 07:00 America/Chicago on the next realized session after the target. Issue is committed to the book before any outcome for the run is ingested (commit-before-outcome, as in the smoke runner).

## 4. Warm-up and the first fully-warmed origins

The archive's 2019 sessions (252, from 2019-01-02) are the warm-up. A horizon-`h` leg at origin index `i` (0-based over the archive's sorted session list) needs parents `i−h−251 … i−h`, so the first origin with a full 252-return lookback is:

- h1: origin index 252 = **2020-01-02** (the first origin attempted is already fully warmed at h1);
- h5: origin index 256 = **2020-01-08**;
- h21: origin index 272 = **2020-01-31** — the first origin fully warmed at all horizons.

Expected warm-up skips (typed `no_vintage`, counted, not failures): h5 at origins 2020-01-02…2020-01-07 (4 legs); h21 at origins 2020-01-02…2020-01-30 (21 legs). Any other leg skip is reported individually with its typed reason. "Post-warm-up" in coverage statements means origins on/after 2020-01-31.

## 5. End-of-window rule

The archive's last session is 2025-12-31. A leg whose projected target would fall after 2025-12-31 has no target in the calendar known at any cutoff and surfaces as a `pending_target` skip. In reporting, `pending_target` skips at origins within the final 21 sessions of 2025 are classified **end-of-window pending**: counted separately, excluded from skip/failure counts and from resolution denominators. A leg is **due** iff it was issued and its target session ≤ 2025-12-31. An issued due leg that the book leaves unresolved is an unresolved leg and is reported individually with the book's reason.

## 6. Benchmarks (all computed per origin, in-slice, from the same lookback window)

For every issued leg, the runner also computes, from the exact 252 settled parent returns in that leg's slice lookback window (the same `Fraction` returns the worker consumed):

- **Climatology (primary paired benchmark).** Restrict the window to parent origins whose session's America/New_York weekday equals the origin session's weekday. Distribution = empirical bucket counts / n_sub over the frozen cuts; P(up) = (# strictly positive) / n_sub. If n_sub < 20, climatology is **unavailable** for that origin/horizon: the origin is excluded from every climatology-paired statistic for that horizon, and the exclusion is counted per horizon and per year. (Expected n_sub ≈ 50.)
- **Persistence (secondary benchmark).** Degenerate distribution: mass 1.0 on the bucket of the newest settled return in the window (the last lookback entry); P(up) = 1.0 if that return > 0, else 0.0. Defined for every issued leg.
- **0.5 comparator.** Brier only: (0.5 − up)². Not an RPS benchmark.

Benchmarks are scored on the same resolved outcome (realized bucket / up indicator) as the worker leg they pair with. Pairing key: (origin session, horizon). No benchmark uses any datum outside the origin's slice lookback window; the smoke run's fixed pre-2023 climatology pool is NOT used anywhere in Phase 3.

## 7. Scoring

All outcome scoring flows through `pit.book` score rows (`pit.scoring.score` semantics, parity-verified in Phase 1):

- **RPS** (headline): five-bucket ranked probability score, mean over the first four cumulative masses of (cum − 1{i ≥ bucket})², range [0, 1], lower is better.
- **Directional Brier**: (P(up) − up)², up = 1 iff settled target close > origin spot (strictly), in origin units.
- **Interval**: the book's `interval80` — (hi − lo) + 10 · max(lo − close, close − hi, 0) in origin-unit price terms (the α = 0.20 Winkler form) — plus the `covered` indicator (lo ≤ close ≤ hi). Report mean interval80, mean band width (hi − lo), and empirical coverage against the 80% nominal.
- Scores are computed for the worker and, on their paired sets, for climatology (RPS + Brier) and persistence (RPS + Brier). Raw sums and counts are reported beside every mean (numerator/denominator discipline).

## 8. Murphy decomposition and reliability (worker Brier, per horizon)

On the worker's resolved legs for the horizon (full resolved set, not only the climatology-paired set):

- Exact-group Murphy decomposition of the Brier score: group legs by their distinct serialized P(up) value; with group sizes n_k, group mean forecast f_k (= the P(up) value), group outcome rate ō_k, and overall outcome rate ō over N legs: REL = Σ (n_k/N)(f_k − ō_k)², RES = Σ (n_k/N)(ō_k − ō)², UNC = ō(1 − ō); report BS = REL − RES + UNC and check it reproduces the mean Brier to <1e-9 (report the residual).
- Fixed-bin reliability table: bins [0.0,0.1), [0.1,0.2), …, [0.8,0.9), [0.9,1.0]; per bin: count, mean forecast, empirical up-frequency. Bins with count 0 are shown as empty, never dropped silently.

## 9. Direction test (Pesaran–Timmermann, per horizon)

On the worker's resolved legs: call = up iff P(up) > 0.5, down iff P(up) < 0.5; legs with P(up) exactly 0.5 are excluded and counted. With P̂ = fraction of calls matching the realized direction, p_y = realized up-rate among included legs, p_x = up-call rate among included legs, P̂* = p_y·p_x + (1−p_y)(1−p_x): PT = (P̂ − P̂*) / sqrt( [P̂*(1−P̂*) − (2p_y −1)²·p_x(1−p_x)·(something)] / N ) — the implementation must use the standard Pesaran–Timmermann (1992) variance estimator Var(P̂ − P̂*) = P̂*(1−P̂*)/N − (2p_y−1)² p_x(1−p_x)/N ... stated operationally: Var = (1/N)·[ P̂*(1−P̂*) − (2·p_y − 1)² · p_x · (1−p_x) ] is NOT assumed; the coder implements PT exactly as in Pesaran & Timmermann (1992, eq. for the S_n statistic) and the checker re-derives it from an independent source formula on the same counts. Report N included, ties excluded, P̂, P̂*, the statistic, and the two-sided normal p-value. If the variance estimate is ≤ 0 the test is reported as not computable with the counts shown.

## 10. Paired comparison (Diebold–Mariano, per horizon)

On the climatology-paired resolved legs, in chronological origin order: loss differences d_i = RPS_worker,i − RPS_climatology,i (primary) and d_i = Brier_worker,i − Brier_climatology,i (secondary). Report Σd_i, N, mean d̄. DM statistic = d̄ / sqrt(LRV/N) where LRV is the Bartlett long-run variance of {d_i} with weights w_k = 1 − k/(L+1), L = 21: LRV = γ_0 + 2·Σ_{k=1..21} w_k·γ_k, γ_k the lag-k autocovariance of {d_i} (divisor N). Two-sided normal p-value. The same computation is run against persistence as a secondary pairing (persistence is defined on all issued legs; the pairing set is the resolved legs, exclusions = none beyond resolution).

## 11. Effective N and bootstrap (per horizon)

For (a) the climatology-paired set and (b) the worker's full resolved set, report three numbers:

1. **Raw N** — the count of legs in the set.
2. **Non-overlap bound** — min(greedy chronological non-overlapping spot-to-target window count over the set (the smoke runner's rule: select earliest origin, then the next whose calendar index ≥ the previous selected leg's target index), floor(unique origin sessions / h)).
3. **Bartlett-adjusted** — floor(N / inflation), inflation = max(1, 1 + 2·Σ_{k=1..21} (1 − k/22)·ρ_k), ρ_k the lag-k autocorrelation of the series (for the paired set: the RPS loss-difference series in chronological order; for the full set: the worker RPS loss series). If the series variance is 0, inflation := 1 and the fact is flagged.

**Headline N_eff** = min(bound 2, adjusted 3). Arithmetic noted in advance: at h21 the non-overlap bound cannot exceed floor(1508/21) = 71, so h21 can never license calibration language under §13 regardless of outcome; at h5 the bound cannot exceed 301, at h1 it is at most the paired N.

**Bootstrap:** circular block bootstrap over the paired set's chronological origin sequence, per horizon: blocks of 21 consecutive paired origins (sensitivity: 42), 10,000 replicates, RNG = Python `random.Random(20261128)` (seed frozen here). Statistics per replicate: mean RPS difference (worker − climatology) and mean worker RPS. Report percentile 95% CIs for both, at both block lengths. The identical procedure at block 21 is applied to the Brier difference as a secondary statistic.

## 12. Slices (all reported per horizon; scores are means over the slice's resolved legs with counts)

- **(a) Year:** origin's calendar year, 2020–2025, full §7 metric set + Murphy for the pooled-by-year worker legs where N permits (Murphy is reported pooled and per year; per-year Murphy with N < 30 is shown but flagged sparse).
- **(b) Volatility regime (trailing, in-slice definition):** let R_s be the split-adjusted h1 settled return of session s (settle(s−1 → s) / close(s−1) − 1) under the realized calendar. vol_t = sample standard deviation (ddof = 1) of the 21 most recent R_s with s ≤ t. Cut points q33/q66 = nearest-rank 33⅓/66⅔ percentiles of {vol_s} over the 252 sessions preceding t (s in [t−252, t−1] by session index). Regime(t) = Low if vol_t ≤ q33, High if vol_t > q66, else Mid. Origins lacking the history (fewer than 21 returns, or fewer than 252 preceding vol values — possible only in early 2020) are `unclassified` and counted. Report coverage (legs issued/resolved) and mean RPS/Brier for worker and climatology per regime.
- **(c) Split windows:** per split (effective session E ∈ {2021-07-20, 2024-06-10}) and horizon: origins whose span (origin index, target index] contains E's index. Report counts and mean scores.
- **(d) 2022 drawdown:** origins with session in calendar 2022 (the year slice (a) restated as the named drawdown slice; no separate computation).
- **(e) Earnings windows:** earnings sessions = the America/New_York dates of the acceptance instants of the 24 periodic-report filings (forms 10-Q and 10-K) in the sealed EDGAR archive. An origin is in an earnings window iff its session index (realized calendar) lies within [idx(e) − 1, idx(e) + 2] for some earnings session e. The 8-K earnings releases are not item-tagged in the archive and are NOT used; this limitation is stated wherever the slice appears. Coverage counts and mean scores, descriptive only.
- **(f) Leave-one-year-out:** for each year Y, recompute the pooled per-horizon mean worker RPS, mean climatology RPS, and mean RPS difference excluding origins of year Y; report each alongside the full-sample value and the signed change. A horizon whose verdict language under §13 would change under any single year's exclusion is flagged as year-driven.

## 13. Coverage gates and permitted language

- Report, per calendar year and pooled, whole-window and post-warm-up (origins ≥ 2020-01-31): origins attempted, origins with ≥ 1 issued leg, per-horizon legs issued / due / resolved / unresolved / end-of-window pending / skipped by typed reason.
- The pooled comparative headline (the §14 ladder verdicts) is licensed only if, for every year 2020–2025: per-horizon issuance among that year's fully-warmed origins ≥ 95%, AND due-leg resolution ≥ 95%. Cluster rule: if any single §12(b) regime slice holds > 50% of all unresolved due legs while holding < 25% of issued legs, the headline is withheld even at 95%. If the headline is withheld, the report says so at the top and all numbers are presented as per-year/per-slice descriptives.
- **Language license, per horizon, keyed to headline N_eff (§11, paired set):** N_eff ≥ 100 → calibration language permitted for that horizon (Murphy/reliability may be described as calibration evidence about the reference rule). 50 ≤ N_eff < 100 → comparative language only (statements of the form "on the paired set the reference rule's mean RPS was above/below climatology's; DM p = …; bootstrap CI = …"), no calibration or weight claims. N_eff < 50 → descriptive only (numbers with counts; no better/worse claims beyond the arithmetic itself). No sentence in the final report may exceed the license of the horizon it describes. Skill language about the live formulation is never licensed by this replay (design §6 table): at most, a falsification or a bounded calibration proposal for the mechanical rule, filed as a trial-registry proposal under §16.

## 14. Benchmark ladder (verdict form, per horizon)

For each horizon, the final report states, in §13-licensed language only: the worker's mean RPS beside climatology's and persistence's on their paired sets, the DM statistic and p for the climatology pairing, the bootstrap CI for the mean RPS difference, the PT result, Murphy BS with REL/RES/UNC, mean interval score and coverage, headline N_eff (all three numbers shown), and the ladder position sentence: which of {climatology, persistence} the reference rule finished ahead of, behind, or statistically indistinguishable from (DM p ≥ 0.05 ⇒ "indistinguishable at the 5% level" is the strongest permitted phrasing for a difference whose CI covers 0).

## 15. Hand-ledger audit (independent; blind)

- **Sample — exactly 24 origins**, drawn by these frozen rules:
  - *Ordinary (15):* for each year 2020–2025, from that year's origins with ≥ 1 issued leg that are NOT exception-class (below), draw 2 without replacement using `random.Random(20261128)` (one RNG stream, years in ascending order, candidate lists sorted ascending); then draw 3 more from the pooled remaining ordinary origins across all years with the same stream.
  - *Exception-class (9), first matching origin by rule:* (1) 2020-01-02 (first origin of the run); (2) 2020-01-31 (first fully-warmed origin); (3) first origin whose h21 target span contains 2021-07-20; (4) first origin whose h21 target span contains 2024-06-10; (5) 2023-11-24 (half-day); (6) 2024-07-03 (half-day); (7) 2024-12-30 (closure-projection origin); (8) first origin with session in March 2022 (drawdown-year ordinary); (9) 2025-12-30 (last origin with an in-window h1 target).
- **Auditor's inputs:** the origin's slice file, this protocol, and `pit/worker.py`'s rule text. The auditor must NOT open the Phase 3 book, the Phase 3 results file, or any score row before filing. The auditor recomputes per origin, from the slice alone: target sessions per horizon; per-horizon bucket counts, serialized probability units, P(up) units, band lo/hi; and — using the archive's proved closes under the §3 settlement freeze (the auditor may read the archive through `pit.book`'s outcome path or the Phase 2 decoded rows, after the forecast recomputation is filed) — the realized bucket, up indicator, RPS and Brier per issued leg.
- **Filing before comparison:** the auditor writes its recomputation to `phase3/audit-recomputation.json` and records its SHA-256; only after that file exists does the comparison run, diffing every recomputed field against the book's stored issue/score rows. Agreement is reported per field class (targets, bucket counts, probability units, P(up), band, settlement, scores) as exact-match counts over the 24 origins. Any mismatch is a named defect with a disposition; zero unexplained future fields is the pass bar (design §5).

## 16. Drift replay (local rebuild only)

- Rebuild the archive from the LOCAL specimen (`phase2/specimen/`) through the Phase 2 statistics adapter into a fresh directory `build/phase3-archive-rev2/`, seal it, and record: seal manifest hash, fact counts by field and grade, session set hash. Compare against the original archive's census (`phase2/adapters/census.json` + addendum §5/§6): identical census or every difference named.
- Re-run the fixed subset = the §15 audit's 24 origins through clock + worker on rev2; diff every issue field (issue_hash, per-leg status, target_session, bucket_counts, probability_units, p_up_units, band) against the Phase 3 book's stored issues; re-resolve those legs on rev2 and diff the scores. Identical outputs ⇒ drift PASS. Any difference is a named defect with a disposition (defect in rebuild determinism, adapter, or book — say which, with evidence).
- No new Databento pull, no portal, no API: the rebuild consumes only files already on disk. Jordan's card rule is not engaged.

## 17. Amendments

(appended below the freeze line, dated, each stating what changed and which artifacts it affects; the frozen body above is never edited)

— none at freeze —

## 18. Final report contents (bound)

`PHASE-3-REPORT.md` must contain: this protocol's full-file and body SHA-256 and freeze time; run totals (origins attempted/OK/skipped by typed reason; legs issued/resolved/unresolved/end-of-window pending, per horizon and pooled); the §7–§11 tables per horizon (pooled and per year); the §12 slices; the §13 coverage gates and whether the comparative headline is licensed; the §14 ladder verdict per horizon in licensed language; the §15 audit result; the §16 drift result; every defect found anywhere in Phase 3 with its disposition; an explicit "what this does not prove" section (judgment layers untested — industry/moat, sentiment, discretionary vetoes, news synthesis; options fills modeled-not-simulated and untested here; NVDA selected retrospectively; the reference rule is a mechanical yardstick, not the formulation; 2024–25 was partly seen by prior desk research and the designers, so this is retrospective evidence, not a prospective trial); and any formulation implication stated ONLY as a trial-registry proposal for Jordan (proposed trial ID, parent, frozen change, evidence packet pointer) — never applied, never written into the formulation or the registry by this phase.

## 19. Treatment of 2023 (consumed rehearsal window)

Calendar 2023 was the smoke window: the smoke team saw its scores (SMOKE-REPORT.md §4). No rule parameter was tuned on it — the smoke changed only calendar-eligibility code, under Jordan's adopted decision — but the window is treated as **seen**. 2023 is included in every pooled table and flagged "rehearsal window (seen)" wherever per-year numbers appear; a pooled sensitivity excluding 2023 accompanies every pooled headline number. No conclusion may rest on 2023 alone.

=== AMENDMENT LOG (appended after freeze; NOT part of the frozen body) ===

Verification convention from this point on: the frozen body is the byte range after the `=== PROTOCOL BODY ===` marker line and before the `=== AMENDMENT LOG` line above; its SHA-256 remains `09cbb02bd3d932c49637f24d52440685b83fe4bd0f555a61763fe665601e9331`. The full-file SHA-256 after each amendment is recorded in `PHASE-3-STATUS.md`. No frozen line is ever edited; amendments only append here and only clarify or extend — an amendment that would change a computed number requires the affected numbers to be recomputed and the final report to say so.

## Amendment 1 — 2026-11-28 20:33 CST (before any Phase 3 run artifact exists)

§9's inline variance sketch contains a drafting placeholder and is declared NON-OPERATIVE. The operative definition of the direction test is: the S_n statistic of Pesaran & Timmermann (1992), computed from the counts §9 specifies (inclusion rule, tie exclusion, P̂, P̂*, p_y, p_x). The reporting arm must write the exact variance formula it implements, with a citable source, into its methods note (`phase3/methods-note.md`) BEFORE the test is computed on Phase 3 data; the checker arm independently implements the same statistic from the same paper and the two statistics must agree to <1e-6 relative on identical counts, else the test is reported as not computable with the counts shown. All other §9 provisions stand.

## Amendment 2 — 2026-11-28 20:35 CST (verification convention; before any Phase 3 run artifact exists)

The amendment append inserted one blank line between the frozen body's final line and the `=== AMENDMENT LOG` separator. Verification convention, precisely: let `i` = the offset just after the `=== PROTOCOL BODY ===` marker line, and `j` = the offset of the `=== AMENDMENT LOG` separator line. The frozen body is `bytes[i:j]` with trailing newline bytes stripped and exactly one trailing newline restored; its SHA-256 is `09cbb02bd3d932c49637f24d52440685b83fe4bd0f555a61763fe665601e9331` (coordinator-verified at this amendment's writing). Future amendments append below this one and do not disturb the convention.

## Amendment 3 — 2026-11-28 21:14 CST (coordinator ruling on a §13 reading; run artifacts already exist under the reading ruled here)

Question: §13's issuance gate ("per-horizon issuance among that year's fully-warmed origins ≥ 95%") versus §5 (end-of-window pending legs "excluded from skip/failure counts and from resolution denominators"). In 2025 at h21, 21 fully-warmed origins in the final 21 sessions structurally cannot issue (their targets fall after the window's last session); the literal-denominator rate is 229/250 = 0.9160, the §5-adjusted rate is 229/229 = 1.0000. RULING: §5 governs — the issuance gate is a skip/failure count, and end-of-window pending origins are excluded from its denominator. The comparative headline therefore stands as LICENSED. Both rates are published per cell in `phase3/phase3-results.json` and `tables.md`, so any reader can re-derive the alternative outcome (headline withheld on that single cell) without re-running anything. This amendment records an interpretation of the frozen text; it changes no definition and no computed number. Also recorded: §4's expected h21 warm-up skip count "×21" was an expectation typo — the stated date range (2020-01-02..30) contains 20 sessions and the run skipped exactly those 20; §4's index arithmetic (first fully-warmed h21 origin = 2020-01-31) is what the run followed.
