# Phase 3 — Independent Checker Report (PIT-Replay)

**Checker:** independent checker arm, Phase 3, with do-not-ship authority.
**Date:** 2026-11-28 (America/Chicago) / 2026-11-29 UTC.
**Scope:** audit only. No audited artifact was modified. Checker code and
evidence live in `phase3/checker/` (`checker_recompute.py`,
`checker_diff.py`, `checker-evidence.json`, `checker-diff-evidence.json`).
All recomputations use the checker's own arithmetic: `phase3/reporting.py`
was never imported; RPS/Brier/PT/N_eff were re-implemented from the
protocol and the Pesaran–Timmermann (1992) formula as stated in
`phase3/methods-note.md`. Archive closes/sessions were read by raw SQL
from `fact_version` (verified: exactly one non-tombstone, non-quarantined
version per close/session key — 1,760 closes, 1,760 sessions,
2019-01-02 → 2025-12-31, zero duplicate keys).

**Summary: 10/10 checks PASS. Verdict: SHIP** (conditions and notes at the
end; none blocks the Phase 3 report).

---

## Check 1 — Freeze integrity — PASS

(a) **Frozen-body hash.** Using Amendment 2's convention with exact-LINE
boundaries (the header prose mentions the marker string in backticks
before the real marker line, so a substring search lands 274 bytes early —
the checker's first attempt hit exactly that trap and was corrected):
body = bytes after the `=== PROTOCOL BODY ===` line up to the
`=== AMENDMENT LOG` separator line; raw length 23,039 bytes with 2
trailing newlines; normalized (trailing newlines stripped, exactly one
restored) length 23,038 bytes; **SHA-256 =
`09cbb02bd3d932c49637f24d52440685b83fe4bd0f555a61763fe665601e9331` —
exact match** to the required value. Corroboration: the current
full-file SHA-256 is
`e49bf0ce037890f60285499c89d2039aed7124873ac797a32f3949a0f47fd835`,
identical to the post-Amendment-3 full-file hash recorded in
`PHASE-3-STATUS.md`.

(b) **Amendment log.** The log after the separator contains exactly three
`## Amendment` headings — Amendment 1 (2026-11-28 20:33 CST), Amendment 2
(2026-11-28 20:35 CST), Amendment 3 (2026-11-28 21:14 CST) — and no other
`##` heading or appended content after the separator.

(c) **Freeze predates run artifacts.** Freeze = 2026-11-29T02:30:26Z.
Every 2024–25 run artifact postdates it (UTC mtimes): book
`build/phase3-book.sqlite` 03:08:18; `phase3/benchmark-inputs.jsonl`
02:47:29; checkpoints `year-2020..2025.json` 02:55:02 → 02:57:59 (their
embedded `generated_utc` fields agree to <1 s); `phase3/phase3-results.json`
03:09:54 (embedded `generated_utc` 03:09:47); `phase3/issued-origins.json`
and `phase3/run.log` 03:08:18; `phase3/tables.md` 03:09:54. `run.log`
carries no embedded timestamps; its timing evidence is its mtime plus
Arm A's status start line (2026-11-29T02:54:30Z, the resume pass) — both
post-freeze. The methods note (02:34:21) and runner (02:34:42) also
postdate the freeze and predate the run, as Amendment 1 requires.

(d) **Frozen `build/pit/` tree.** All 9 source files predate the freeze;
the newest is `calendar.py` at 2026-11-29T01:58:00Z (the smoke's
dual-eligibility change), then `archive.py` 00:13:22, `book.py` 00:12:05,
`clock.py` 00:11:32, the rest 2026-11-28. The frozen tree is the tree the
run used.

## Check 2 — Plain path — PASS (by inspection; no equivalence proof required)

`phase3/run_phase3.py` was read in full. It drives exactly
`pit.clock.run_clock` → `pit.worker.forecast` (with
`rules = dict(DEFAULT_RULES)`, horizons (1, 5, 21), lookback 252) →
`pit.book.Book` (`commit_issue` for every origin, then a single
`book.resolve` after all commits — commit-before-outcome intact).
Grep confirms: no memoization, no cache/`lru_cache`, no `Calendar`
construction or alternate calendar path anywhere in the runner; the only
`DEFAULT_RULES`/`run_clock`/`forecast` references are the production
calls above. No `pit` semantics are edited by the runner (and Check 1(d)
shows the `pit/` tree itself was untouched after the freeze). No fast
path was used, so this item reduces to this inspection, as briefed.

## Check 3 — Independent score recomputation (full) — PASS

Method (own code): per issued leg, bucket and up were recomputed from the
book's stored settled value (`score.settled_num/settled_den`) and the
issue's stored `spot_int` (return = settled/spot − 1, `bisect_right` on
cuts [−6, −2, +2, +6]%); RPS from the stored `probability_units`/1e6 as
exact Fractions (mean over the first four cumulative masses); Brier from
stored `p_up_units`. Climatology/persistence were rebuilt from
`benchmark-inputs.jsonl` triples with parent spots read from the sealed
archive (weekday-matched subset, n_sub range 44–53 at every horizon;
exclusions 0 — the paired set equals the resolved set at all horizons).
Book counts: 1,508 issues, 4,524 leg rows, 4,473 original score rows,
4,473 sidecar lines.

Pooled headline means — checker vs `phase3-results.json`: **maximum
relative deviation 0.0** (bit-identical float64 on all 21 compared
means). Values:

| h | N | RPS worker | RPS climatology | RPS diff | Brier worker | Brier climatology | RPS persistence |
|---|---|---|---|---|---|---|---|
| 1 | 1,507 | 0.10727411625907797 | 0.1085179916505926 | −0.0012438753915146256 | 0.24880119122618446 | 0.25260836865736847 | 0.2149966821499668 |
| 5 | 1,499 | 0.1902094024904091 | 0.1912873261837827 | −0.0010779236933735978 | 0.24823511246583588 | 0.2493965507153946 | 0.3660773849232822 |
| 21 | 1,467 | 0.2335477593025358 | 0.23438499468450857 | −0.0008372353819727967 | 0.24849980458361282 | 0.2492842270331046 | 0.42552828902522155 |

Per-leg cross-check: the checker's recomputed RPS/Brier equal the book's
stored score values on **every** leg (max absolute deviation 0.0), and
recomputed bucket_index/up match the stored values on all 4,473 legs
(0 mismatches).

**2023-only worker means reproduce SMOKE-REPORT §4 exactly** (n = 250 per
horizon): h1 RPS 0.09217768998514199 → 0.09218, Brier 0.249569045006448 →
0.24957; h5 RPS 0.185535851270842 → 0.18554, Brier 0.2525451751138 →
0.25255; h21 RPS 0.219570571293648 → 0.21957, Brier 0.224246842614456 →
0.22425.

**Murphy identity:** from the results file's REL/RES/UNC, REL − RES + UNC
reproduces both the filed BS and the checker's recomputed mean Brier with
residual 0.0 (h1) and 2.78e-17 (h5, h21) — all < 1e-9. PASS.

## Check 4 — N_eff hand-verification, h21 paired set — PASS

From the checker's own chronological paired RPS-difference series
(n = 1,467; γ₀ = 0.00031412478545414215):

- Raw N = **1,467**.
- Greedy chronological non-overlapping window count = **70**;
  floor(unique origins / 21) = floor(1467/21) = floor(69.857…) = **69**;
  non-overlap bound = min(70, 69) = **69**.
- Bartlett inflation through 21 lags (weights 1 − k/22, autocovariances
  with divisor N): unfloored inflation = 1 + 2·Σ w_k·ρ_k =
  **0.3912710844750289** (weighted autocorrelation sum = −0.304364…), so
  the floored inflation = max(1, 0.391271…) = **1.0**; Bartlett-adjusted =
  floor(1467 / 1.0) = **1,467**.
- Headline N_eff = min(69, 1467) = **69**.

Every number equals `phase3-results.json`'s `n_eff_paired` for h21
exactly. (The negative weighted-autocorrelation sum is genuine: worker
and climatology share the realized outcome, so their difference series
is negatively autocorrelated; the worker-only series inflates normally —
see Check 8.)

## Check 5 — PT dual implementation (Amendment 1) — PASS

Counts extracted from the book (legs with P(up) = 0.5 excluded), and the
checker's own Pesaran–Timmermann (1992) S_n with the variance implemented
from the methods-note formula — Var(P̂) = P̂*(1−P̂*)/N;
Var(P̂*) = (2p_y−1)²·p_x(1−p_x)/N + (2p_x−1)²·p_y(1−p_y)/N +
4·p_y·p_x·(1−p_y)(1−p_x)/N²; Var(diff) = Var(P̂) − Var(P̂*) — which is
term-for-term the formula Arm A's methods note states:

| h | N incl. | ties | correct (hits) | p_y (up rate) | p_x (up-call rate) | P̂ | P̂* | S_n checker | S_n filed | p checker | p filed |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1,486 | 21 | 799 | 0.5430686406460296 | 0.9071332436069987 | 0.5376850605652759 | 0.5350693507279245 | 0.3488161848316166 | 0.3488161848316166 | 0.7272273119495973 | 0.7272273119495973 |
| 5 | 1,489 | 10 | 850 | 0.5916722632639355 | 0.9147078576225655 | 0.5708529214237743 | 0.576034415803197 | −0.7284126934341076 | −0.7284126934341076 | 0.4663609953305381 | 0.4663609953305381 |
| 21 | 1,465 | 2 | 882 | 0.6464163822525597 | 0.8764505119453925 | 0.6020477815699659 | 0.6102370441123368 | −0.9965416760397561 | −0.9965416760397561 | 0.31898702813668756 | 0.31898702813668756 |

Agreement: relative deviation **0.0** on statistic, p-value, P̂, P̂*,
p_y, p_x and all three variance components at all horizons — far inside
the <1e-6 Amendment 1 bar. Var(diff) > 0 at all horizons, so the test is
computable everywhere, as filed.

## Check 6 — Audit verification (Protocol §15) — PASS

(a) **Sample agreement.** The 24 origins in `phase3/audit-sample.json`
(Arm B) and the 24 listed in `phase3/drift-status.md` §3 (Arm C) agree
origin-for-origin (sorted sets identical; the drift file's derivation
also matches rule-for-rule).

(b) **Hashes and filing order.** SHA-256 recomputed from disk:
`audit-recomputation.json` =
`bf49b41de30f6bec6770da329b182c19a14421be08bb66458ccd1885897ce3c5`,
`audit-settlement.json` =
`a1ccee69ba8dbbfbaa17b806fbc736e68fb8902956d39e65451f735be1a7a82d` —
both identical to the hashes recorded in `audit-status.md`. Mtimes and
the files' own `filed_at_utc` fields agree: recomputation filed
2026-11-29T03:14:37Z **before** settlement at 2026-11-29T03:15:06Z.

(c) **Blindness grep.** Zero hits for every forbidden reference
(`phase3-book`, `phase3-results`, `tables.md`, `benchmark-inputs`,
`reporting`, `run_phase3` — hyphen and underscore spellings) in
`audit_recompute.py` and `audit_settle.py`. `audit_prepare.py` also has
zero forbidden hits; its only run-output reference is
`issued-origins.json` (2 mentions), plus the permitted `pit.clock` /
`pit.archive` slice route — exactly as allowed.

(d) **Comparison run by the checker** (audit files vs the main book's
stored issue/score rows, 24 origins / 72 leg slots / 67 issued legs):

Forecast recomputation — exact-match counts (integer/Fraction equality):

| field class | match / total |
|---|---|
| slice_id | 24/24 |
| per-leg status | 72/72 |
| skip type (skipped legs) | 5/5 |
| target_session (issued legs) | 67/67 |
| bucket_counts | 67/67 |
| probability_units | 67/67 |
| p_up_units | 67/67 |
| band lo/hi | 67/67 |
| cell_counts (extra class, checked additionally) | 67/67 |

**Mismatches: none.** One representation note, named individually as
required (not a mismatch): for the two `no_vintage` skip legs —
**2020-01-02 h5** (audit slice-projected target 2020-01-09) and
**2020-01-02 h21** (audit slice-projected target 2020-02-03) — the audit
records the slice's projected target in `target_session_from_slice`
while the book stores `target_session = null` for a leg it never issued.
Status and skip type agree exactly on both legs, and the three
`pending_target` skips agree null = null. Disposition: book convention
(no target is stored for an unissued leg); no forecast field differs.

Settlement recomputation — match counts over the 67 issued legs:
bucket_index **67/67**, up **67/67**, RPS **67/67**, Brier **67/67**
(max absolute deviation 0.0 on both scores, inside the <1e-9 bar).
**Mismatches: none.**

## Check 7 — Drift diff (Protocol §16) — PASS

`phase3/drift-rev2-outputs.json` vs the main book's stored issues +
score rows for the same 24 origins (72 leg slots, 67 issued):

| field class | match / total |
|---|---|
| issue_hash | 24/24 |
| slice_id | 24/24 |
| per-leg status | 72/72 |
| skip type | 5/5 |
| target_session (issued + skipped) | 72/72 |
| bucket_counts | 67/67 |
| probability_units | 67/67 |
| p_up_units | 67/67 |
| band lo/hi | 67/67 |
| bucket_index | 67/67 |
| up | 67/67 |
| RPS | 67/67 (max dev 0.0) |
| Brier | 67/67 (max dev 0.0) |
| interval80 | 67/67 (max dev 0.0) |
| covered | 67/67 |

**Differences: none — the rev2 outputs are identical to the main book on
every compared field.**

Seal: the rev2 archive's own `seal_manifest` row reads
`b5485a20ece327fd2f470c9ca25abd5160f1b93d9711d559f2b423b9fe483259`,
equal to the original archive's seal and to the value recorded in
`drift-rev2-outputs.json`. Drift PASS stands.

## Check 8 — Gate arithmetic (§13) — PASS

From `phase3-results.json`'s coverage data, every per-year per-horizon
cell (6 years × 3 horizons = 18 cells) was re-derived from its filed
numerators/denominators: issuance rate (all-fully-warmed), issuance rate
(§5-adjusted), and resolution rate all recompute exactly; issuable =
fully-warmed − end-of-window-pending holds in every cell; **both
issuance rates are published per cell** in the results JSON and both are
rendered per cell in `tables.md` (6 year-lines, each carrying the literal
and the adjusted rate for all three horizons). All 18 cells pass at
≥ 0.95 on the §5-adjusted basis with resolution 1.0000 everywhere; the
single sub-0.95 literal rate is 2025/h21 = 229/250 = 0.9160 (adjusted
229/229 = 1.0000), which is precisely the cell Amendment 3 rules on —
both numbers are public, so the alternative reading (headline withheld)
is re-derivable without re-running anything, as the amendment requires.
Unresolved due legs = **0** (run totals and both pooled coverage blocks
agree), so the regime cluster rule is not triggered (filed
`triggered: false`, verified consistent with 0 unresolved).
`comparative_headline_licensed: true` follows.

Language licenses from the headline N_eff values verified in Checks 3–4
(§13 thresholds: ≥100 calibration; 50–99 comparative only; <50
descriptive): h1 N_eff 1,507 → **calibration** ✓; h5 N_eff 299 →
**calibration** ✓; h21 N_eff 69 → **comparative_only** ✓ — all as filed.
Spot-verification of h1/h5 by the full Check-4 method (not just the
bound): h1 — raw N 1,507, greedy 1,507, floor(1507/1) = 1,507, bound
1,507, unfloored Bartlett inflation 0.8923653697857987 → floored 1.0,
adjusted 1,507, headline **1,507** ✓; h5 — raw N 1,499, greedy 300,
floor(1499/5) = 299, bound 299, unfloored inflation 0.6138094905104043 →
floored 1.0, adjusted 1,499, headline **299** ✓. The full-set N_eff
values also reproduce exactly (h1 430 with inflation 3.500464952279752;
h5 299 with 3.961770750239055; h21 69 with 9.931416097373363), confirming
the paired-set flooring is a property of the difference series, not a
computation error.

## Check 9 — Regression — PASS

- Phase 1 suite, run once by the checker on the final tree
  (`cd build && python3 -m unittest discover -s tests`): **Ran 109
  tests — OK** (0 failures, 0 errors), exactly the expected count and
  result.
- Phase 2 census fixes, run directly by the checker
  (`python3 phase2/adapters/test_census_fixes.py`): **PASS** — all five
  L1/L2 probes + controls, exit 0 ("CENSUS FIXES PROOF: PASS").

## Check 10 — Boundary integrity — PASS

**Databento.** `phase3/*.py`: zero mentions of `databento` at all, and
zero `http` mentions. The Arm C rebuild path (`phase2/adapters/`
statistics adapter + DBN reader): the only Databento uses are
`import databento` + `databento.DBNStore.from_file(...)` (local file
decoding of on-disk `.dbn.zst` specimen files) and two documentation
URLs in the reader's header comments. Grep for network/API surface
(`Historical`, `timeseries`, `get_range`, `api_key`, `requests.`,
`urllib`, `socket`, `portal`) across the adapter and all `phase3/*.py`:
**zero hits**. Distinction, stated explicitly as required: the
`databento` / `databento-dbn` packages here are a **local DBN file
decoder library** reading files already on disk — that is expected and
is not account interaction; no Databento account, API, portal, or
network call exists anywhere in the Phase 3 or Arm C code paths.

**Live-system files.** No file under `~/workspace/stocks-page` (27 files;
newest mtime 2026-11-28T11:03:52Z), no file in the goal's `files/`
(9 files, including the formulation
`STOCK-ANALYSIS-FORMULATION.md` at 2026-11-25T09:10:32Z; newest
`PIT-REPLAY-PROBLEM-PACKAGE.md` at 2026-11-28T22:31:18Z), and not
`hidden_files/trial-registry.md` (2026-11-25T23:12:11Z) was modified
during Phase 3 — every mtime predates the freeze
(2026-11-29T02:30:26Z), hence also predates every Phase 3 run artifact.

---

## Notes (non-blocking)

1. The two `no_vintage` skip-leg target representations in Check 6(d)
   (audit slice-projected target vs book null) are a storage convention,
   named here so the final report can footnote it; no issued field
   differs anywhere in the audit or the drift diff.
2. `run.log` contains both runner passes (initial pass + idempotent
   resume after the runtime interruption) concatenated; its evidence
   value is via mtime + the checkpoint `generated_utc` fields, all
   verified post-freeze. The resume is fully accounted for in
   `arm-a-status.md` and the book state (0 re-commits on resume,
   commit-before-outcome intact — consistent with the checker's book
   reads: 1,508 issues, 4,473/4,473 resolved, 0 unresolved).

## Verdict

**SHIP** — the Phase 3 report may be assembled on these artifacts.
Every check passes; the audit comparison and the drift diff are exact
(0 mismatches in every field class); all headline numbers reproduce
bit-identically under independent recomputation.

— Independent Checker, Phase 3 PIT-Replay (byline: checker arm,
2026-11-28 CST)
