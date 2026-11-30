# T-016 Final Report — `pm-reference-v2-bandfix`: the §6 band, built as specified and measured

**Date:** 2026-11-28 (America/Chicago) · **Order:** Jordan, 2026-11-28 — "Fix the issue and continue" (Phase 3 defect D1). · **Trial:** T-016, registered in `hidden_files/trial-registry.md` before evaluation. · **Protocol:** `EVALUATION-PROTOCOL-V2.md` (`pit-replay-eval-v2`), frozen before the run.
**Status vocabulary:** VERIFIED = read/ran by the named arm or the coordinator · REPORTED = another arm's record · UNKNOWN = not determinable.
**Scope guardrails held (checker-verified):** no Databento interaction of any kind (local files only); no live-system changes (`~/workspace/stocks-page`, the live forecast book, ledgers, crons and the formulation file untouched); v1 artifacts immutable and verified byte-identical at close; **the live formulation is not touched by this run — v2 is research machinery (the mechanical reference yardstick), and nothing in this report changes any live forecast, weight, or band.**

**Verdict: the fix is verified correct; the trial disposition is INCONCLUSIVE.** The spec-fidelity gate — the test whose absence let D1 through — passed 6/6 fixtures with expectations derived from the design §6 text independently of the v2 code. The full-population identity check confirms the band is the *only* behavioral difference from v1 (0 mismatches on every non-band field and on RPS/Brier, tolerance exactly 0.0). The blind band-only hand-audit agrees with the book on all 67 issued legs. The independent checker returns **SHIP** (5/5 checks PASS). On the pre-registered §10 criterion, h1 and h5 coverage land inside their success intervals; h21 coverage (0.7307) falls below the proposal's 0.75 floor while remaining within sampling noise of the 80% nominal at N_eff 69 — so under the frozen rules the trial is neither adopted nor rejected: **INCONCLUSIVE** (§9 below).

## 1. Registry entry (as registered, 2026-11-28, before evaluation)

> **T-016 · pm-reference-v2-bandfix · in trial.** Parent: `pm-reference-v1`. **Single bounded change — the band only:** lo/hi = origin spot × (1 + q), where q are the nearest-rank 10th/90th percentiles of the same 252 lookback **returns** the rule already computes — design §6's text and the v1 worker docstring's stated semantics. Lookback 252, frozen bucket cuts −6/−2/+2/+6%, P(up), origins, targets, settlement and serialization are identical to v1; bucket masses and P(up) must therefore be bit-identical to v1 on every origin, and the evaluation verifies that identity over the full population. **Motivation:** Phase 3 defect D1 — v1's as-built band (nearest-rank quantiles of the 252 parents' settled price *levels*) mixes share-unit bases across the 2021 (4:1) and 2024 (10:1) splits and lags trend; measured coverage of the nominal-80% band was 0.4035 / 0.3796 / 0.3272 (h1/h5/h21). **Evaluation:** fresh replay of the same 1,508 origins under `EVALUATION-PROTOCOL-V2.md`, gated by a spec-fidelity fixture suite whose expected bands are derived from the §6 text independently of the v2 code. **Pre-registered success criterion:** per-horizon empirical coverage of the 80% band inside the intersection of the proposal's [0.75, 0.85] band and the horizon's 95% binomial sampling-noise bound at its headline N_eff; RPS/Brier identical to v1 (identity check, tolerance 0.0).

The disposition is appended to the registry entry (§11 of this report).

## 2. The v2 change (diff summary)

`build/pit/worker_v2.py` (12,368 B; frozen SHA-256 `4cb582a8cb31e7d4eb1ff2ed9d59270f5d8c8965197f8059d1e88bff922b2db6`) is a copy of v1's `worker.py` with exactly three diff hunks (inspectable in `t016/worker-v1-v2.diff`, 2,196 B):

1. Module docstring: rule name → `pm-reference-v2-bandfix` + the single-change note (the docstring's band line already stated the correct "spot x (1 + r)" semantics in v1 — the code, not the doc, was wrong).
2. `RULE_NAME = "pm-reference-v2-bandfix"` (DEFAULT_RULES derives from it).
3. `_forecast_leg`: the `settled_values` computation (quantiles of settled price *levels*) is removed; the band is now `sorted_rets = sorted(rets)` → `nearest_rank` at 0.10/0.90 → `lo/hi = Fraction(spot_int) * (1 + q_ret)`. Band serialization unchanged.

Everything else — lookback, gaps, buckets, cell counts, `serialize_probabilities`, targets, skip logic, `lookback_hash`, `ReturnsTable` — is byte-identical logic. One cosmetic note (T16-D3, §10): `forecast()`'s one-line docstring inside worker_v2.py still reads "pm-reference-v1"; it has no behavioral effect (the rule name in every output is `pm-reference-v2-bandfix`, gate-verified) and was left untouched so the gated, frozen artifact stayed byte-stable.

## 3. Spec-fidelity gate (Arm B — PASS, before any run)

Expected bands were derived from PIT-REPLAY-DESIGN.md §6 text alone by an arm that never read `worker_v2.py` (existence/hash only; executed it for the gate). Operationalization: entry return = settled/spot − 1 from the slice's own fields; sorted ascending; q10 = rank ceil(0.10·252) = 26, q90 = rank 227 (1-based); band = spot × (1 + q), exact Fractions. Gate rule: exact Fraction equality of lo and hi on every fixture (`t016/gate-results.json`; fixtures `t016/fixtures/fixtures.json`, SHA-256 `aaeddb7c…a2ba`).

| Fixture | Horizon | Spot | Expected band (v2 = §6) | v2 | v1 executed band |
|---|---|---|---|---|---|
| a-trending (synthetic, +0.714% mean pattern) | 1 | $200.00 | **$192.00 / $210.00** | PASS (exact) | $110.45 / $189.37 — lags at historical levels |
| c-flat (synthetic, all returns 0) | 1 | $150.00 | **$150.00 / $150.00** | PASS (exact) | $150.00 / $150.00 — definitions coincide, as designed |
| b-split-2024-06-28 (real slice, spans 10:1) | 21 | $123.54 | **$117.0077 / $162.0528** | PASS (exact) | at pre-split levels ($425.54 / $953.86 computed) |
| b-split-2024-07-24 (real slice, spans 10:1) | 21 | $114.25 | **$107.4248 / $149.8667** | PASS (exact) | at pre-split levels |
| b-split-2021-08-23 (real slice, spans 4:1) | 21 | $219.58 | **$203.5796 / $266.9594** | PASS (exact) | at pre-split levels |
| b-split-2021-07-27 (real slice, spans 4:1) | 5 | $192.08 | **$182.0309 / $208.8540** | PASS (exact) | at pre-split levels |

Discrimination is proven, not assumed: on a-trending, v1's *executed* band exactly equals Arm B's independently computed level-band — the D1 model of v1's defect is itself confirmed — while v2 brackets spot at return scale. On c-flat v1 passes too (the fixture set is not trivially anti-v1). Split-crossed expectations sit at return scale relative to spot (e.g. 2024-06-28 lookback returns ∈ [−16.13%, +46.61%]; band/spot − 1 equals the q10/q90 returns exactly), not off by ~4×/~10×. The checker independently re-derived all six expectations from §6 with its own parser and arithmetic: three-way exact agreement (checker check 2).

## 4. Protocol V2 freeze record

- Protocol: `EVALUATION-PROTOCOL-V2.md`, ID `pit-replay-eval-v2`. **Freeze time 2026-11-28 23:00:29 CST (2026-11-29T05:00:29Z).** Body SHA-256 `a2dc8d1729257c07428c427d6807ec55455a4aeaf5eec7615e19d0c6506e9b61`; full-file SHA-256 `739e9b46f5452afb4ce0f24a7d36160ccb50f185fccd6d4a9d8d56b1a9f938ec`. No amendments.
- Checker-verified (check 1): body hash recomputes exactly; `worker_v2.py` at the frozen hash at start and at final re-check; all 11 run artifacts postdate the freeze (checkpoints 05:02:58–05:10:16Z; book 05:22:57Z; results 05:28:07Z).
- Sealed archive: `build/phase2-archive/`, seal manifest `b5485a20ece327fd2f470c9ca25abd5160f1b93d9711d559f2b423b9fe483259`, `verify_manifest()` gate passed in the runner.

## 5. Run totals (VERIFIED — run arm; coordinator read `t016-results.json`)

- Origins attempted **1,508**, OK **1,508**, origin skips **0** (per year 253/252/251/250/252/250, identical to v1). Single pass, no resume.
- Legs issued **4,473** (h1 1,507 · h5 1,499 · h21 1,467); resolved **4,473/4,473**; unresolved **0**; stray observations **0**. Book `build/t016-book.sqlite` (run_id `t016-v2-bandfix`), final state hash `756cf03d16f9792658f530a183edd93b702845d78aaaa9cfbab04cd1375d45d8`.
- Leg skips **51**, exactly v1's: `no_vintage` ×24 (h5 ×4, h21 ×20 warm-up) + end-of-window `pending_target` ×27 (h1 ×1, h5 ×5, h21 ×21). Zero deviation from v1 expectations.

## 6. Identity check — the band is the only difference (protocol §7 gate)

Full population, v2 book vs v1 book, pairing key (origin session, horizon), tolerance **exactly 0.0**:

- **0 mismatches in every field class** — status, target_session, bucket_counts, cell_counts, probability_units, p_up_units, p_up_count, lookback_hash, skip types — over **4,524** leg keys (4,473 issued + 51 skipped).
- **RPS exact and Brier exact (stored string) over all 4,473 paired score rows**; all **1,508** origin slice_ids identical.
- Bands differ on **4,473/4,473** issued legs (checker check 3): the change took effect everywhere and nowhere else.

Consequence (§8 of the protocol): v2's RPS/Brier ladder position *is* v1's, restated not re-litigated — ahead of climatology on RPS at all horizons (diff −0.00124 / −0.00108 / −0.00084) and on Brier at h1, indistinguishable on Brier at h5/h21, far ahead of persistence, in v1 §13-licensed language. Murphy/PT stand as v1 reported them.

## 7. Coverage and interval score (headline; interval80 in origin-unit micro-USD)

| | h1 | h5 | h21 |
|---|---|---|---|
| Resolved N | 1,507 | 1,499 | 1,467 |
| **v2 coverage of the 80% band** | **0.786330 (1185/1507)** | **0.774516 (1161/1499)** | **0.730743 (1072/1467)** |
| v1 coverage (defective band) | 0.403451 (608/1507) | 0.379586 (569/1499) | 0.327198 (480/1467) |
| Coverage ex-2023 (sensitivity) | 0.764519 (961/1257) | 0.756605 (945/1249) | 0.705834 (859/1217) |
| v2 mean interval80 | 37,328,424.31 | 78,587,791.48 | 174,406,225.97 |
| v1 mean interval80 | 679,527,236.23 | 749,414,826.55 | 1,049,472,375.60 |
| v2 mean band width | 24,430,746.57 | 51,934,425.14 | 115,260,448.05 |
| Headline N_eff (carried from v1) | 1,507 | 299 | 69 |
| §9 language license | calibration | calibration | comparative only |

Per-year coverage (covered/resolved):

| Year | h1 | h5 | h21 |
|---|---|---|---|
| 2020 | 0.758893 (192/253) | 0.742972 (185/249) | 0.686695 (160/233) |
| 2021 | 0.777778 (196/252) | 0.750000 (189/252) | 0.575397 (145/252) |
| 2022 | 0.717131 (180/251) | 0.713147 (179/251) | 0.677291 (170/251) |
| 2023 (rehearsal window, seen) | 0.896000 (224/250) | 0.864000 (216/250) | 0.852000 (213/250) |
| 2024 | 0.742063 (187/252) | 0.757937 (191/252) | 0.753968 (190/252) |
| 2025 | 0.827309 (206/249) | 0.820408 (201/245) | 0.847162 (194/229) |

Split-window slices (descriptive; origins whose (origin, target] span contains the split session): h1 — 1/1 covered at both splits (n=1 each, no inferential weight). h5 — 2021 split 0.800000 (4/5), 2024 split 1.000000 (5/5). h21 — 2021 split **1.000000 (21/21)**, 2024 split 0.619048 (13/21). The split-crossing legs — the exact population D1 corrupted worst — now produce bands in origin units that cover at ordinary rates; the 2024 h21 cell is small-n and sits inside the weak-h21 pattern discussed in §11.

Full tables (incl. per-year interval80 and widths): `t016/tables.md`; all numbers: `t016/t016-results.json`.

## 8. Paired comparison v2 vs v1 (protocol §8)

| | h1 | h5 | h21 |
|---|---|---|---|
| N paired | 1,507 | 1,499 | 1,467 |
| Coverage difference Σ (v2 − v1) | +577 | +592 | +592 |
| Coverage difference mean | +0.38288 | +0.39493 | +0.40354 |
| Interval80 difference mean | −642,198,811.92 | −670,827,035.07 | −875,066,149.62 |
| DM on interval80 differences (L=21) | **−8.4166** (p ≈ 0, float underflow) | **−7.9491** (p 1.78e-15) | **−7.7229** (p 1.13e-14) |

The corrected band is narrower *and* covers far more: mean interval80 falls by ~91% / ~90% / ~83% while coverage roughly doubles. The DM statistics leave no ambiguity that the interval-score improvement is real on this window — as expected, since v1's band was denominated in the wrong units across most of it.

## 9. Disposition under Protocol §10 (pre-registered)

Per horizon, pooled coverage against the frozen intervals — (i) proposal band [0.75, 0.85]; (ii) 95% binomial bound 0.80 ± 1.96·√(0.16/N_eff); intersection (i) ∩ (ii):

| Horizon | Coverage | Bound (ii) | Intersection | Inside intersection? |
|---|---|---|---|---|
| h1 (N_eff 1507) | 0.786330 | [0.779804, 0.820196] | [0.779804, 0.820196] | **Yes** |
| h5 (N_eff 299) | 0.774516 | [0.754660, 0.845340] | [0.754660, 0.845340] | **Yes** |
| h21 (N_eff 69) | 0.730743 | [0.705617, 0.894383] | [0.750000, 0.850000] | **No** — inside (ii), below (i)'s 0.75 floor |

Rules as frozen: ADOPTED requires every horizon inside its intersection — not met (h21). REJECTED requires any horizon outside its binomial bound (ii) — not met (none is). Therefore the disposition is **INCONCLUSIVE**.

Reading, in §9-licensed language: at h1 and h5 (calibration licensed), the corrected band's coverage is consistent with the 80% nominal and inside the proposal's band — the §6 construction calibrates as designed at those horizons. At h21 (comparative language only), coverage finished below climatology-independent expectations set by the proposal band, driven by 2021 (0.575397) and 2022 (0.677291); the ex-2023 pooled sensitivity (0.705834) sits barely above bound (ii)'s lower end (0.705617). At N_eff 69 this trial cannot distinguish "the §6 band still runs narrow at 21 sessions in high-dispersion years" from sampling noise. That distinction — not the construction's correctness, which §§3/6/10 of this report establish independently of any coverage statistic — is what remains open, and it belongs to a future decision under the standing triple-vet path (e.g. a fresh trial aimed at the h21 question), not to this run.

Registry effect: T-016 is concluded as **INCONCLUSIVE**; `pm-reference-v2-bandfix` is **not adopted** as the standing reference variant under the pre-registered criterion, and is **not rejected**. v1 remains the as-built record; neither variant is promoted by this trial. (The §6 band *definition* remains the design's stated semantics — D1 was a build defect, and any future reference variant is built to §6 regardless of this trial's statistical disposition.)

## 10. Hand-ledger audit (protocol §13 — band-only, blind) and defects found in T-016

**Audit.** The auditor recomputed band lo/hi from slices alone for exactly the Phase 3 audit's 24 origins (own Fraction code, no `pit.worker`/`pit.worker_v2` imports), and filed `t016/audit-band-recomputation.json` (SHA-256 `7bde00323e587c0e380ca1bd76c00c3875dd71ca9aac5a4f9fa31bb8190212e1`, filed 2026-11-28 23:36:13 CST) **before** any comparison, with blindness held throughout (attested in `t016/audit-band-status.md`; all 24 slice files' SHA-256 matched their indexed slice_ids). The comparison — run by the coordinator after filing, because the checker arm had already completed its §11 scope before the filing existed; this division is disclosed here rather than smoothed over — diffed every filed field against the T-016 book (`t016/audit-band-comparison.json`, run 2026-11-28 23:36:44 CST): **status 72/72 legs, skip types 5/5, band lo 67/67, band hi 67/67 — zero mismatches.** The sample's skip pattern (2020-01-02 h5/h21 `no_vintage`; 2025-12-30 h5/h21 and 2025-12-15 h21 `pending_target`) matches the run's exactly.

**Defects and notes found in T-016** (none affects any reported number):

- **T16-D1 — reporting arm's first-pass column error.** The first reporting attempt read `slice_id` from the issue table (it lives on the origin table); fixed and re-run clean before any artifact was finalized. Disposition: none needed; recorded in `t016/arm-a-status.md`.
- **T16-D2 — checker-side first-attempt fault (in the checker's own report).** The checker's first h5 coverage attempt read split actions from the archive's empty `action` table instead of the `fact_version` rows, producing a false mismatch confined to split years; the checker caught, corrected, and re-ran to exact agreement, documenting the fault in its own report. Disposition: none needed — the episode is the independent-checker pattern working as intended.
- **T16-D3 — cosmetic docstring residue in worker_v2.py.** `forecast()`'s one-line docstring still says "pm-reference-v1" (§2). No behavioral effect; left byte-stable by coordinator decision so the gated/frozen artifact never changed after the gate.
- **T16-D4 — one stray runtime delivery.** One delivery of Arm A's identity self-check showed internally inconsistent counts (338 origins, groups summing to 337); the on-disk file and a second delivery agree exactly, and every downstream verification (gate, full-population identity, checker) ran on on-disk artifacts. Disposition: none; noted for the record.

## 11. Checker verdict (bylined — SHIP)

The independent checker's full report is preserved verbatim at `t016/checker/checker-report.md` and is not summarized away; its verdict: **SHIP — all five §11 checks PASS, no blocking conditions.** Headlines: (1) freeze-before-run exact (body hash, worker hash, all run artifacts postdating the freeze); (2) spec fidelity — independent re-derivation, three-way exact agreement on 6/6 fixtures; (3) identity — 4,524 leg pairs, 0 mismatches on every §7 field, RPS/Brier 0 mismatches over 4,473 score pairs, bands differing on 4,473/4,473 issued legs; (4) coverage recompute (h5) — 1161/1499 = 0.7745163442294863 exact by the checker's own archive read, all six per-year cells matching; (5) immutability + boundaries — all baseline hashes exact, seal confirmed, zero `~/workspace/stocks-page` files modified in the run window, no Databento/network references in any T-016 source, regression suite re-run by the checker on the final tree: **109 tests, OK**.

## 12. What this does not prove / what remains open

- **The construction is fixed; the h21 calibration question is open.** Spec fidelity (§3), identity (§6) and the audit (§10) establish that v2 computes exactly the §6 band. The §10 disposition is INCONCLUSIVE solely because h21 pooled coverage (0.730743) fell below the proposal's 0.75 floor while staying within sampling noise of nominal — concentrated in 2021–2022. Whether a 21-session trailing-empirical band needs a different treatment is a *new* question for a *new* trial; nothing here answers it, and this report does not soften the frozen criterion after the fact.
- **The judgment layers remain untested**, exactly as in Phase 3: this replay measures a mechanical price-history rule only. NVDA was selected retrospectively; 2024–25 was partly seen by prior desk research and the designers; 2023 is flagged as the seen rehearsal window wherever it appears (the ex-2023 sensitivities accompany every pooled headline in §7).
- **The reference rule is a yardstick, not the formulation.** v2's restated RPS/Brier ladder position (§6) is evidence about the mechanical rule on this name and window. The live formulation, its bands (T-003/T-007's territory), and every live parameter are untouched by this run; any further step follows the standing triple-vet path and Jordan's decisions.
- **Options are untouched** — no options, implied distributions, or execution assumptions appear anywhere in T-016.

## Pointers

- Protocol: `EVALUATION-PROTOCOL-V2.md` (freeze record) · Run state: `t016/STATUS.md`.
- Code: `build/pit/worker_v2.py` · diff `t016/worker-v1-v2.diff` · runner `t016/run_t016.py` · book `build/t016-book.sqlite` · checkpoints `t016/checkpoints/year-*.json`.
- Gate: `t016/fixtures/fixtures.json`, `t016/run_gate.py`, `t016/gate-results.json`, `t016/build_fixtures.py`.
- Reporting: `t016/reporting.py`, `t016/t016-results.json`, `t016/tables.md`, `t016/identity-selfcheck.json`, `t016/arm-a-status.md`, `t016/arm-b-status.md`.
- Audit: `t016/audit-band-recomputation.json`, `t016/audit-band-status.md`, `t016/audit-band-comparison.json`.
- Checker: `t016/checker/checker-report.md` (verbatim, bylined SHIP) + `t016/checker/` evidence, `t016/checker-status.md`.
- Registry: `hidden_files/trial-registry.md`, T-016 section (disposition appended at the conclusion of this run).
