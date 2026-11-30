# FREEZE RECORD
Freeze time: 2026-11-28 23:00:29 CST (2026-11-29T05:00:29Z)
Body-SHA-256: a2dc8d1729257c07428c427d6807ec55455a4aeaf5eec7615e19d0c6506e9b61
Verification: split this file at the first occurrence of the marker line `=== PROTOCOL BODY ===` (the line consisting solely of that marker); the body hash is the SHA-256 of all bytes after that line's terminating newline.
Sealed archive seal manifest: b5485a20ece327fd2f470c9ca25abd5160f1b93d9711d559f2b423b9fe483259
Frozen by: T-016 coordinator, 2026-11-28, under Jordan's order of the same day ("Fix the issue and continue"). Drafted by T-016 Arm A as `t016/EVALUATION-PROTOCOL-V2-DRAFT.md`; the frozen body is the draft body with only the title parenthetical changed (DRAFT for freeze → FROZEN). Frozen code of record: `build/pit/worker_v2.py` SHA-256 `4cb582a8cb31e7d4eb1ff2ed9d59270f5d8c8965197f8059d1e88bff922b2db6` (spec-fidelity gate PASS, `t016/gate-results.json`). Freeze recorded in `t016/STATUS.md`. No run artifact under this protocol predates this freeze.
=== PROTOCOL BODY ===
# PIT-Replay Evaluation Protocol V2 — T-016 `pm-reference-v2-bandfix` (FROZEN)

**Protocol ID:** `pit-replay-eval-v2` · **Trial:** T-016 (`trial-registry.md`, registered 2026-11-28 on Jordan's order, parent `pm-reference-v1`) · **Companion to:** `EVALUATION-PROTOCOL.md` (v1, frozen 2026-11-28 20:30:26 CST, body SHA-256 `09cbb02bd3d932c49637f24d52440685b83fe4bd0f555a61763fe665601e9331`), whose structure this protocol mirrors and whose definitions it incorporates except where it states a difference.
**Amendment rule:** once frozen, this file is never edited. Any change is a dated amendment appended under §15, and any run artifact produced before an amendment stays bound to the pre-amendment text. If an amendment changes any definition that affects a number, the affected numbers are recomputed and the report says so.
**Binding scope:** every T-016 run, table, test and sentence of interpretation is produced under this protocol. Where this protocol and `PIT-REPLAY-DESIGN.md` §6 differ in wording, this protocol's operational definition governs the computation and the difference is noted in the final report.

## 1. Data under test

- Sealed archive: `build/phase2-archive/` (SQLite + CAS), seal manifest hash `b5485a20ece327fd2f470c9ca25abd5160f1b93d9711d559f2b423b9fe483259`. Every runner must call `Archive.verify_manifest()` before use and refuse to run if it fails (v1 protocol §1; the smoke runner's exit-2 behaviour is the model).
- Contents relied on: identical to v1 §1 — 1,760 session facts and 1,760 close facts (sessions 2019-01-02 → 2025-12-31), 2 split actions (4:1 effective 2021-07-20; 10:1 effective 2024-06-10). Prices are integer micro-USD in the share units of their own session.
- EDGAR archive: not used in T-016 (the v1 §12(e) earnings-window slice is not recomputed; §12 of this protocol governs T-016 reporting).
- No other data. No Databento interaction of any kind. No live-system file is read or written (`~/workspace/stocks-page`, the live forecast book, ledgers and crons are untouched; the live formulation file is untouched — §14).
- Code of record: `pit.worker_v2` (rule `pm-reference-v2-bandfix`), SHA-256 `4cb582a8cb31e7d4eb1ff2ed9d59270f5d8c8965197f8059d1e88bff922b2db6` at draft time; the coordinator records the frozen hash in the freeze record / `t016/STATUS.md`. The rest of the `pit/` tree is as it stood at the v1 freeze, plus this one added module; `pit.worker` (v1) is byte-identical to its v1-freeze state (SHA-256 `10546d18fada90bd8df3bd7742ea7e5b481b09a45fc3fa1f6113a25067cb3b6f`, verified at draft time and re-verified by the checker under §11). The inspectable difference between the two workers is `t016/worker-v1-v2.diff`.

## 2. Origin set

Identical to v1 §2, without exception:

- Edition: PM only. Cutoff for origin session `s` = 22:00 America/Chicago on `s` (`pit.calendar.session_pm_cutoff_us`), strict-before eligibility, equality defers — exactly as built.
- Origins attempted: every session `s` in the sealed calendar with 2020-01-01 ≤ `s` ≤ 2025-12-31. Expected count **1,508** (2020: 253, 2021: 252, 2022: 251, 2023: 250, 2024: 252, 2025: 250). Enumeration follows `pit.clock.run_clock`; typed origin skips are reported as in v1.
- Session existence at the cutoff follows the dual-eligibility rule exactly as in v1 §2.
- Warm-up (§4) and end-of-window (§5) rules are v1's, unchanged.

## 3. The rule under test (operational definition)

`pm-reference-v2-bandfix` = `pit.worker_v2.DEFAULT_RULES`: horizons [1, 5, 21] subsequent sessions; lookback 252; cuts_pct [−6, −2, +2, +6]; band quantiles [0.10, 0.90]; serialization 1,000,000 units. Per horizon leg, per `pit.worker_v2.forecast` on the origin's slice:

- Lookback, gaps, skip logic, buckets, P(up), serialization, targets and settlement: **identical to v1 protocol §3 in every particular** (the slice's last 252 settled, split-adjusted, price-only returns; a gap entry or fewer than 252 returns skips the leg with the worker's typed reason; on-cut → upper bucket; largest-remainder 1e6-unit partition over (bucket, direction) cells, ties by ascending bucket then direction).
- **Band (the single change; design §6 definition).** Let `rets` be the leg's 252 lookback returns as exact `Fraction`s (the same returns the bucket/P(up) computation consumes), `sorted_rets` their ascending sort, and `spot_int = slice_doc["spot"]["close_int"]` (the origin close, integer micro-USD in origin share units). Then:
  - `q_lo = nearest_rank(sorted_rets, 0.10)`, `q_hi = nearest_rank(sorted_rets, 0.90)`, where `nearest_rank` is the worker's own function: the first observed return whose cumulative weight reaches the requested probability (rank = ceil(q · n), clamped to [1, n]).
  - `lo = Fraction(spot_int) · (1 + q_lo)`; `hi = Fraction(spot_int) · (1 + q_hi)` — exact `Fraction` arithmetic, no rounding.
  - Serialization is v1's, unchanged: `band = {lo_num, lo_den, hi_num, hi_den}` from the two Fractions' numerators/denominators.
  This replaces v1-as-built's band (nearest-rank quantiles of the 252 parents' settled price *levels*; Phase 3 defect D1). Because returns are unit-free and spot is in origin units, the v2 band is denominated in origin share units by construction, across both splits.
- Issue is committed to the T-016 book (`build/t016-book.sqlite`, run_id `t016-v2-bandfix`) before any outcome for the run is ingested (commit-before-outcome, as in v1).

## 4. Warm-up and the first fully-warmed origins

Identical to v1 §4: the archive's 2019 sessions are the warm-up; first fully-warmed origins are h1 **2020-01-02**, h5 **2020-01-08**, h21 **2020-01-31**. Expected warm-up skips (typed `no_vintage`, counted, not failures): h5 at origins 2020-01-02…2020-01-07 (4 legs); h21 at origins 2020-01-02…2020-01-30 (20 legs — v1 Amendment 3 corrected count). "Post-warm-up" means origins on/after 2020-01-31.

## 5. End-of-window rule

Identical to v1 §5, including the Amendment 3 ruling: legs whose projected target falls after 2025-12-31 surface as `pending_target` skips; end-of-window pending legs (origins within the final 21 sessions of 2025) are counted separately and excluded from skip/failure counts, resolution denominators, and the §13-of-v1 issuance-gate denominators. A leg is **due** iff issued with target session ≤ 2025-12-31.

## 6. Benchmarks

Identical to v1 §6, computed per origin, in-slice, from the same 252 lookback returns: **climatology** (same-weekday sub-window, n_sub < 20 ⇒ unavailable for that pairing), **persistence** (degenerate on the newest settled return's bucket), **0.5 comparator** (Brier only). Neither benchmark involves the band in any way; on the same issued legs their distributions, P(up) values and scores are therefore numerically identical to v1's by construction, and §9's treatment follows from that.

## 7. Scoring

All outcome scoring flows through `pit.book` score rows (`pit.scoring.score` semantics), as in v1 §7:

- **Headline (new in V2): the band.** Per horizon, pooled and per year: empirical coverage of the 80% band (`covered` indicator, lo ≤ settled close ≤ hi, origin units) with raw numerator/denominator beside every rate; and mean `interval80` — (hi − lo) + 10 · max(lo − close, close − hi, 0) in origin-unit price terms (the α = 0.20 Winkler form) — plus mean band width (hi − lo).
- **Identity check (gate, not a result): RPS and directional Brier.** Five-bucket RPS and (P(up) − up)² are functions of the bucket masses, P(up) and the outcome only; none involves the band. They are re-reported for v2 and must equal the v1 book's values (`build/phase3-book.sqlite`) **exactly — tolerance 0.0** — per leg and in every reported mean. The same exact-identity requirement covers, per leg over the full population: status, target_session, bucket_counts, cell_counts, probability_units, p_up_units, p_up_count, lookback_hash. **Any deviation from identity, at any tolerance, is a defect: scoring interpretation stops, the deviation is named and investigated, and no disposition under §10 is entered until it is resolved.** (Pre-run sample evidence: Arm A's identity self-check over 335 origins / 1,005 legs — all 2023 origins plus 2021-06 and 2024-05…2024-07 — found 0 non-band mismatches and bands differing on 1,005/1,005 legs; `t016/identity-selfcheck.json`. The full-population check in the run is the binding one.)
- Murphy decomposition, reliability tables and the Pesaran–Timmermann test are functions of P(up) and outcomes only; they are **not recomputed** in T-016 — v1's values stand and are restated where referenced.

## 8. Paired comparisons

- **v2 vs v1 (primary pairing; pairing key (origin session, horizon), same resolved legs).** Per leg: coverage-indicator difference (v2 − v1, each ∈ {0,1}), `interval80` difference (v2 − v1). Report per horizon: N paired, Σ and mean of each difference, v1 and v2 coverage and mean interval80 beside them. Paired Diebold–Mariano on the `interval80` differences per horizon, computed exactly as v1 §10 (Bartlett long-run variance, weights w_k = 1 − k/(L+1), L = 21, autocovariances with divisor N; two-sided normal p-value). v1's reference values, from `PHASE-3-REPORT.md` §3: coverage 0.4035 / 0.3796 / 0.3272 (h1/h5/h21).
- **v2 vs climatology.** RPS/Brier for v2 are identical to v1's by construction (§7 identity gate), so the v1 ladder position **is** the v2 ladder position and is restated, not re-litigated: worker mean RPS 0.10727 / 0.19021 / 0.23355 vs climatology 0.10852 / 0.19129 / 0.23438 (diff −0.00124 / −0.00108 / −0.00084; DM p 0.0026 / 0.0001 / 0.0038) and vs persistence 0.21500 / 0.36608 / 0.42553; worker mean Brier 0.24880 / 0.24824 / 0.24850 vs climatology 0.25261 / 0.24940 / 0.24928 (DM p 0.0128 / 0.0608 / 0.0814) — ahead of climatology on RPS at all horizons and on Brier at h1, indistinguishable on Brier at h5/h21, far ahead of persistence, in v1 §13-licensed language. No new DM, bootstrap, PT or Murphy computation is run for this pairing in T-016, and no sentence in the T-016 report may strengthen v1's ladder language.

## 9. Effective N and language license

Same origins, same pairing, same resolved sets as v1 (subject to the §7 identity gate), so effective N is **carried from v1**, not re-estimated: headline N_eff (climatology-paired set) **h1 = 1,507, h5 = 299, h21 = 69** (v1 §11: min of the non-overlap bound and the Bartlett-adjusted count; raw paired N 1,507 / 1,499 / 1,467). The §10 success criterion is evaluated at these headline N_eff values. Language license follows v1 §13 keyed to the same N_eff: h1 and h5 (≥ 100) permit calibration language about the v2 band; h21 (69) permits comparative language only — no calibration claim about the h21 band may exceed that license, whatever §10's disposition.

## 10. Success criterion and disposition (pre-registered)

Per horizon, let `cov` be the pooled empirical coverage of the v2 80% band over that horizon's resolved legs. Two intervals are fixed in advance:

- (i) the T-016 proposal's band: **[0.75, 0.85]** (trial registry / PHASE-3-REPORT.md §11);
- (ii) the 95% binomial sampling-noise bound at headline N_eff: **0.80 ± 1.96 · sqrt(0.8 · 0.2 / N_eff)**, computed here at full precision:
  - **h1, N_eff = 1507:** 0.16 / 1507 = 0.0001061712; sqrt = 0.0103039410; 1.96 · sqrt = 0.0201957244; bound = **[0.779804, 0.820196]**.
  - **h5, N_eff = 299:** 0.16 / 299 = 0.0005351171; sqrt = 0.0231325973; 1.96 · sqrt = 0.0453398907; bound = **[0.754660, 0.845340]**.
  - **h21, N_eff = 69:** 0.16 / 69 = 0.0023188406; sqrt = 0.0481543412; 1.96 · sqrt = 0.0943825088; bound = **[0.705617, 0.894383]**.

  Intersections (i) ∩ (ii), full precision: **h1 [0.779804, 0.820196]; h5 [0.754660, 0.845340]; h21 [0.750000, 0.850000].**
  *Rounding note (flagged by Arm A at draft time):* the coordinator's statement of these bounds at 4 decimal places (h1 [0.7798, 0.8202]; h5 [0.7546, 0.8454]; h21 [0.7056, 0.8944]; intersections h1 [0.7798, 0.8202], h5 [0.7546, 0.8454], h21 [0.7500, 0.8500]) is the **outward-rounded** form (lower end rounded down, upper end rounded up). Standard rounding of the h5 bound would give [0.7547, 0.8453]; the difference is a rounding convention only — no material disagreement. **This protocol governs at full precision:** all comparisons in the run use the full-precision bounds above.

Disposition rules (evaluated per horizon on pooled coverage, after the §7 identity gate passes):

- **ADOPTED** (as the standing reference variant — §14 scope) if **every** horizon's coverage falls inside its intersection (i) ∩ (ii).
- **REJECTED** if **any** horizon's coverage falls outside its binomial bound (ii) (below its lower end or above its upper end, full precision).
- **INCONCLUSIVE** otherwise — i.e., some horizon's coverage is inside its binomial bound but outside the [0.75, 0.85] proposal band (possible in practice only at h21, where bound (ii) is wider than (i): coverage in [0.705617, 0.75) or (0.85, 0.894383]), and no horizon is outside bound (ii).

The disposition, the per-horizon coverages with raw counts, and which rule fired are recorded in `T-016-REPORT.md` and appended to the T-016 section of `trial-registry.md`. Mean interval80 (§7) and the §8 paired differences are reported beside the disposition but do not alter it.

## 11. Checker provisions

An independent checker arm, working from raw artifacts by its own method (no reuse of the reporting arm's code for the quantities it checks), verifies and reports before the coordinator enters a disposition:

1. **Freeze-before-run:** this protocol's freeze record (time + body hash in `t016/STATUS.md`) predates every T-016 run artifact; `pit.worker_v2`'s hash at run time equals the frozen hash.
2. **Spec fidelity:** the spec-fidelity fixture suite (Arm B: trending / split-crossed / flat shapes, expected bands derived from design §6 text independently of the v2 code) passes against the frozen `worker_v2.py`; any failure stops the run (T-016 STATUS Step 4 gate).
3. **Identity:** full-population per-leg identity of all §7 non-band fields and of RPS/Brier against the v1 book, tolerance exactly 0.0.
4. **Coverage recompute:** independent recomputation of at least one horizon's pooled coverage and mean interval80 from the T-016 book's stored issues and the archive's proved closes.
5. **Immutability:** v1 artifact hashes (§14) unchanged at the end of the run; seal manifest verified.
The checker holds do-not-ship authority over the T-016 report: a checker FAIL on any of 1–5 blocks the disposition until resolved or explicitly dispositioned as a named defect by the coordinator.

## 12. Reporting slices

- Per horizon, pooled and **per year** (2020–2025): coverage with counts, mean interval80, mean band width. 2023 is flagged "rehearsal window (seen)" wherever per-year numbers appear (v1 §19 carried over), and a pooled sensitivity excluding 2023 accompanies every pooled headline number.
- Split windows (origins whose (origin, target] span contains a split effective session, per horizon): coverage and mean interval80, descriptive.
- v1's other §12 slices (volatility regime, earnings windows, leave-one-year-out, Murphy/reliability) are not recomputed: they are band-independent or P(up)-only and stand as v1 reported them (§§7–8).

## 13. Hand-ledger audit (band-only, blind)

- **Sample:** exactly the Phase 3 audit's **24 origins**, taken from `phase3/audit-sample.json` (9 exception-class + 15 ordinary, as drawn under v1 §15). No new draw.
- **Auditor's inputs:** the origin's slice file, this protocol, and design §6's band text. The auditor must NOT open the T-016 book, the v1 book, any T-016 results file, or any score row before filing.
- **Recomputation (band fields only):** per origin, per issued leg: band lo/hi under §3's operational definition, recomputed from the slice alone in exact Fractions, serialized as lo_num/lo_den/hi_num/hi_den. (Non-band fields were audited in Phase 3 and are covered in T-016 by the §7 full-population identity gate, not by this audit.)
- **Filing before comparison:** the auditor writes its recomputation to `t016/audit-band-recomputation.json` and records its SHA-256; only after that file exists does the comparison run, diffing every recomputed band field against the T-016 book's stored issues. Agreement is reported as exact-match counts over the sample's issued legs. Any mismatch is a named defect with a disposition; zero unexplained mismatches is the pass bar.

## 14. Immutability and scope

- **v1 artifacts are immutable** and read-only throughout T-016: `build/pit/worker.py` (`10546d18fada90bd8df3bd7742ea7e5b481b09a45fc3fa1f6113a25067cb3b6f`), `build/phase3-book.sqlite` (`517f2a1c0ffb44c4368fb72d96c65a6d6d43696034add93a043fc727861a65c1`), `PHASE-3-REPORT.md` (`a7d49690d915e5c9b9943b4da3081e1d0b8c207d7e0819f6a6d35c25f521253a`), `EVALUATION-PROTOCOL.md` (`e49bf0ce037890f60285499c89d2039aed7124873ac797a32f3949a0f47fd835`).
- **The live formulation is untouched.** v2 is research machinery — a candidate mechanical reference yardstick. "Adopted" under §10 means adopted *as the standing reference variant only*; any use beyond that follows the standing triple-vet path and Jordan's decisions. Nothing in T-016 writes to the formulation, the live forecast book, ledgers, `~/workspace/stocks-page`, or any cron.
- The regression suite in `build/tests` must pass on the final tree with `worker_v2.py` present (v1 freeze state: 109/109); the result is recorded in `t016/arm-a-status.md` and cited in `T-016-REPORT.md`.

## 15. Amendments

(appended below the freeze line, dated, each stating what changed and which artifacts it affects; the frozen body above is never edited)

— none at freeze —

## 16. Final report contents (bound)

`T-016-REPORT.md` must contain: this protocol's full-file and body SHA-256 and freeze time; the frozen `worker_v2.py` hash and the `t016/worker-v1-v2.diff` pointer; run totals (origins attempted/OK/skipped by typed reason; legs issued/resolved/unresolved/end-of-window pending, per horizon and pooled); the §7 headline tables (coverage + mean interval80, pooled and per year, with the ex-2023 sensitivity); the §7 identity-check result over the full population; the §8 paired v2-vs-v1 tables including the interval80 DM per horizon; the §10 disposition with the arithmetic as applied; the §13 audit result; the §11 checker verdict; every defect found in T-016 with its disposition; and an explicit "what this does not prove" section (carried from v1 §18 in substance: judgment layers untested, NVDA selected retrospectively, 2024–25 partly seen, the reference rule is a mechanical yardstick not the formulation).
