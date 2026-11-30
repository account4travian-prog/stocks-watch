# PROOF — Capability-Proof Tracker

What this program claims, what the evidence in this repository actually
shows, and where each claim stands against the program's own gates. Every
number below is traceable to a file in this repo (Evidence column). Negative
results are listed at the same prominence as positive ones, because the
program's rule is that a failed trial is a result, not an embarrassment —
the trial registry (`docs/trial-registry.md`) is permanent and never
deletes an entry.

**Standing gates (apply to every row):** no skill language before
effective N ≥ 50 per horizon; no calibration claims before effective
N ≥ 100; a challenger must beat climatology by ≥ 2% relative on the primary
metric to earn a promotion hearing. Status vocabulary: a claim is only as
strong as its gate status, not its point estimate.

## Forecast skill — the live formulation

| Claim | Evidence (in-repo path) | Measured numbers | Gate status |
|---|---|---|---|
| The live layered formulation (v1.2) forecasts NVDA with skill | `docs/forecast-ledger.md` (improvement runs, 2026-11-24 → 2026-11-27) | First resolved cluster, 1-day horizon: book RPS **0.0738** (5 book calls), mean Brier 0.2071, band coverage 5/5. Pooled with the one pre-book legacy call: raw N = 6, **effective N ≈ 2** (the calls cover only two distinct sessions — Nov 25 down, Nov 27 up) | **NO SKILL CLAIMED.** N_eff ≈ 2 vs the ≥ 50 gate. The scores are a running record, not evidence of skill, and are published as such |
| The mechanical reference rule (`pm-reference-v1`) beats climatology in PIT replay | `research/pit-replay/PHASE-3-REPORT.md` §3 | RPS edge over same-weekday climatology, relative: **1.15% (h1), 0.56% (h5), 0.36% (h21)** — paired differences −0.00124 / −0.00108 / −0.00084, bootstrap CIs exclude 0, but the magnitudes are small | **BELOW THE PROMOTION FLOOR.** All three edges are under the program's 2% relative-improvement floor for promoting a challenger. Nothing was promoted on this result |
| No formulation change has ever been adopted through the improvement loop | `docs/forecast-ledger.md` (every daily run: "Decision: NO CHANGE"); `docs/trial-registry.md` | Layer 8 changes made since 2026-11-24: **0**. Variants ever scored: 17 (T-000…T-016) | Fact |
| The challenger gate has tested proposed changes | `docs/forecast-ledger.md` (challenger-gate paragraph in every improvement run; mailboxes checked each run) | Challenger packets sent: **0** — because **no formulation change has ever been proposed**, so no challenger packet has ever been sent and nothing is awaiting adoption | Fact — stated plainly: this gate is untested in anger, not passed |

## The band defect and its fix (read before quoting any interval number)

| Claim | Evidence (in-repo path) | Measured numbers | Gate status |
|---|---|---|---|
| **Defect D1:** the v1 reference band was not built as its own documentation describes — it took quantiles of historical settled price *levels* instead of return quantiles applied to spot, mixing share-unit bases across the 2021 (4:1) and 2024 (10:1) splits | `research/pit-replay/PHASE-3-REPORT.md` §9 (D1) | Coverage of the nominal 80% band: **0.404 (h1) / 0.380 (h5) / 0.327 (h21)** instead of ~0.80. Return-based outputs (bucket masses, P(up), RPS, Brier) are unit-free and unaffected | **DEFECT — confirmed and measured.** v1 stands unaltered as the as-built record; its band numbers must not be quoted as interval calibration without this fact attached |
| The v2 bandfix (`pm-reference-v2-bandfix`, trial T-016) builds the band as specified | `research/pit-replay/T-016-REPORT.md` §§3, 6, 10, 11 | Spec-fidelity gate **6/6** (expectations derived from the design text independently of the code); full-population identity check vs v1: **0 mismatches** on every non-band field and on RPS/Brier (tolerance 0.0); blind hand-audit **67/67** legs exact; independent checker **SHIP** | **CONSTRUCTION VERIFIED** — exactly and non-statistically |
| The v2 band is calibrated | `research/pit-replay/T-016-REPORT.md` §§7, 9 | Coverage of the 80% band: **0.786 (h1) / 0.775 (h5) / 0.731 (h21)**. Pre-registered criterion: h1 and h5 inside their success intervals; **h21 (0.731) below the 0.75 proposal floor** while inside its binomial sampling bound at N_eff 69 | **Trial INCONCLUSIVE** under the frozen criterion (neither adopted nor rejected by it). The owner then adopted v2 as the standing reference variant on the construction evidence (2026-11-28); the trial's statistical disposition stands unrewritten, and **h21 calibration remains UNPROVEN** |

## PIT replay integrity (the machinery, as distinct from the rule)

| Claim | Evidence (in-repo path) | Measured numbers | Gate status |
|---|---|---|---|
| The replay ran the full population with no lookahead and no unresolved outcomes | `research/pit-replay/PHASE-3-REPORT.md` §§1–2 | **1,508 origins** (2020-01-02…2025-12-31), **4,473 legs issued and 4,473 resolved, 0 unresolved**; evaluation protocol frozen (hash-recorded) before any 2024–25 run; every runner gated on the sealed archive's manifest hash | Verified — independent checker recomputed every headline mean bit-identically (max deviation 0.0) |
| The book agrees with an independent blind recomputation | `research/pit-replay/PHASE-3-REPORT.md` §5 | Hand-ledger audit of **24 origins** (exception-class + seeded draws), auditor blind to the book: **zero mismatches in every field class** (forecast and settlement) | Verified |
| The pipeline is deterministic end to end | `research/pit-replay/PHASE-3-REPORT.md` §7 | Archive rebuilt from the local specimen only: seal manifest hash identical, fact census identical (3,522 facts, empty diff), 24 audit origins re-run with **0 differences in every field class** | Verified — drift: PASS |
| Leak controls actually bite | `pit/` (Phase 1/2 exit records, negative-control fixtures, checker reports) | Deliberately defective variants (leaky/early information sets) **fail as designed**; the audit sweep additionally found and fixed a resolver path that bypassed the archive's evidence gate (`research/audit-2026-11-29/AUDIT-REPORT.md`, T4-1) | Verified — with the audit caveat that controls are re-tested, not assumed |

## Registered trials that failed their own criteria

| Claim | Evidence (in-repo path) | Measured numbers | Gate status |
|---|---|---|---|
| T-013 (joint vol-scaled scenario paths) improves on its baseline | `docs/trial-registry.md` (T-013 section; November 25 disposition) | Five-session NVDA RPS gain **0.85%** vs the pre-registered **2%** floor | **MISSED — exploratory only.** No live parameter touched |
| T-014 (retail paper policy driven by T-013 scenarios) beats holding SPY | `docs/trial-registry.md` (T-014 section) | Finished **below SPY at both modeled cost levels** (10 and 30 bps per side); a fixed 50%-SPY comparison allocation also finished ahead | **FALSIFIED** as specified. Retained in the registry as a result |
| T-015 (head-to-head earnings structures: long strangle vs iron condor at the same implied-move edges; MDB / CRM / RY, Dec 1–3 2026) | `docs/head-to-head-earnings-test.md` (protocol frozen 2026-11-25); `docs/T-015-STUDY-RECORD.md` | Protocol frozen before any print; N = 3 events, one week — effective N reported as ≤ 3 by the protocol's own counting rule | **IN PROGRESS — no results yet.** Entries stage in the Dec 1–2 desk runs; any result will be one pilot observation, with no skill language permitted by the protocol |

## The paper desk

| Claim | Evidence (in-repo path) | Measured numbers | Gate status |
|---|---|---|---|
| The desk executor runs the playbook mechanically | `desk/` (executor, journal, shadow-compare harness); `research/audit-2026-11-29/AUDIT-REPORT.md` (T3) | First executor-backed run: **2026-11-28**. Shadow-compare: **26/26 MATCH, 0 rule gaps** | Verified for the rules exercised; see the next row for what the first run also did |
| **The first executor run duplicated a slate.** The 2026-11-28 (Saturday, non-session) run staged a duplicate of the Nov 27 slate — the executor had no session-validity gate | `docs/paper-trade-ledger.md`; `research/audit-2026-11-29/AUDIT-REPORT.md` (T3-F7) | **5 duplicate entries, $36.90 in entry costs.** Corrected 2026-11-29 by append-only reversal operations (5 reversals + an equity restatement; no history edited or deleted) plus a session gate in the executor | **DEFECT — found by audit, corrected, regression-tested.** Post-correction state: main equity **$96,380.55**, 18 open positions, 3 closed |
| One-day (D1) family record | `docs/paper-trade-ledger.md`; `docs/forecast-ledger.md` (2026-11-27 run) | **3 closed, 0 wins, −$726.05 realized** (−$314.45, −$205.80, −$205.80). All three lost on direction-correct, in-band days: the debit plus modeled costs needed a move the Base bucket does not deliver | Recorded as trade-space magnitude/cost evidence — a desk-structure question if the pattern reaches ~30 closes, never a forecast-weight change. No other desk family had a closed trade at this point |
| Account B ($100 feasibility probe) | `docs/paper-trade-ledger.md` (Account B sections) | Equity **$47.56** from a $100 start at the 2026-11-29 restatement — the bearish view was expressible only as a single far put whose mark fell from $92 to $19 on a +0.80% day | Feasibility evidence only, as designed: at $100 the view can be expressed, but in a shape dominated by distance-to-strike and decay. Its results are never merged into the main desk's record |

## System audit (2026-11-29)

| Claim | Evidence (in-repo path) | Measured numbers | Gate status |
|---|---|---|---|
| A five-team swarm audit swept the whole system for the silent-degradation defect class (data dropped, misread, or mislabeled with no error) | `research/audit-2026-11-29/AUDIT-REPORT.md` | **59 findings: 1 Critical, 13 High, 23 Medium, 21 Low, 1 Informational.** The class was present in every subsystem swept. **33 findings fixed inside the audit itself**, each with a regression test and an independent checker's SHIP verdict per team | Verified |
| The follow-on fix program completed the audit's package | `research/audit-2026-11-29/FIX-PROGRAM-REPORT.md` | Package items (desk-cron T-015 packet contract, duplicate reversal, superseded publication, cron validation texts, close-time stamps, publish content schema) plus **17 further register items** fixed, all checker-verified SHIP. Final suite state: site Node 44 pass / 0 fail / 1 pre-existing skip; site Python 77 OK; desk executor **54/54**; test_watch 10/10 in both copies; shadow-compare 26/26; PIT **116 OK** | Verified |
| Five items stay open, deliberately | `research/audit-2026-11-29/FIX-PROGRAM-REPORT.md` (Cluster 6, "Stayed open" — each reason independently confirmed valid by the checker) | (1) Tape/peers partial badging — the Worker's market-block quality contract has no `partial` state; badging needs a contract change, and no number is silently wrong meanwhile. (2) Earnings sweep scans session days only — as designed; earnings dates are session days in practice; documented limit, no observed miss. (3) PIT calendar tape-stamp heuristic — correct for every real session in the sealed archive; changing it would break the owner-decided dual-eligibility design. (4) Archive seal does not digest the evidence table — provenance-only gap; extending the digest would invalidate the recorded seal. (5) EDGAR `day_verified` bound is the acceptance instant — already disclosed in the Phase 2 record; filings never enter scoring | **OPEN — with reasons.** None affects a published number |

## What this tracker does not claim

- The judgment layers of the formulation (industry, sentiment, risk vetoes,
  news synthesis) are **untested by the replay** — a 2026 reader cannot
  become a blind 2020 analyst, and no layer may cite the replay as support.
- NVDA was selected retrospectively; nothing here supports stock-selection
  or typical-investor inference.
- The replay contains no options and no implied benchmark; no options
  conclusion may be drawn from it. Desk options results are mark-based
  simulations from delayed quotes under a modeled cost model.
- 2024–25 in the replay is a held-back window, not a pristine holdout
  (partly seen by prior desk research and the designers; 2023 was the
  rehearsal window and is flagged as seen wherever it appears).
