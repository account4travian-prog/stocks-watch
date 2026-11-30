# Phase 1 Exit — Clock, Archive and Adversarial Fixtures

**Date:** 2026-11-28 · **Build root:** `hidden_files/pit-replay/build/` · **Design:** `PIT-REPLAY-DESIGN.md` §7 Phase 1 row
**Verdict: Phase 1 exit criteria MET** (checker SHIP after one DO-NOT-SHIP cycle, all findings discharged and re-probed).

Phase 1 was built **synthetic-only**: every fixture is hand-built; the Databento account was used zero times; no network data was fetched; no real market data exists anywhere in the build. Per the design, synthetic success permits a **source pilot only** (Phase 2) — nothing in this document is evidence about any real price series.

## What was built

Python 3.12 stdlib only (sqlite3 / hashlib / json / decimal / zoneinfo), package `pit/` in the build root. Times are integer µs UTC; prices integer micro-USD; split ratios integer micro-ratios. All hashes are SHA-256 over canonical JSON (sort_keys, tight separators). A path guard (`pit/paths.py`) refuses — typed `PathRefusedError` — any data path resolving outside the build root, which covers the live forecast book, the website tree, the official ledgers and the paper accounts by construction.

| Module | Lines | Role |
|---|---:|---|
| `pit/paths.py` | 44 | Build-root path guard; every file/DB/CAS open goes through it. |
| `pit/archive.py` | 1,051 | Bitemporal store: all 16 design §3 relations; content-addressed byte store (SHA-256, write-once); fact ingestion with eligible = release-upper-bound + observer delay, idempotent retry, conflict quarantine; evidence grades (timestamp_verified / day_verified admitted; reconstructed quarantined from qualified reads); as-of query — filter admitted + `eligible_at < cutoff` (strict) FIRST, then last eligible revision per economic key by source sequence, tombstones applied; dependency registration (derived eligibility = max parent + delay; cycle / missing-parent / future-ancestor typed refusals); coverage/gap records with auditor-only diagnosis separated; seal + verify over a content-canonical fact digest. |
| `pit/calendar.py` | 247 | Session calendar built from archive facts; `sessions_known_at(cutoff)` preserves the notice asymmetry (a closure announced Dec 30 removes Jan 9 only for later cutoffs); ordinal target projection + timestamped target amendments; notices carry content-derived stable IDs (no surrogate row IDs). |
| `pit/clock.py` | 284 | Simulator clock: PM origins at 22:00 America/Chicago per known session, eligible-time order, holidays advance without origins; snapshot builder writing one canonical `slice.json` per origin containing only observer-knowable content (visible closes, visible actions with content-derived IDs, as-known calendar, settlement-convention lookback returns with gap breaks, knowable gaps). Slice bytes are a pure function of visible content. |
| `pit/worker.py` | 311 | Mechanical forecast worker for `pm-reference-v1`. Reads ONLY a slice file (no archive import, no DB access — verified statically and dynamically). 252-origin lookback rule (suites exercise it at shrunk lookback via rules config on the same code path): gap or short lookback → typed skip; else empirical five-bucket masses at cuts −6/−2/+2/+6 % (on-cut → upper bucket), P(up) = fraction strictly positive, nearest-rank 10/90 band, integer counts + largest-remainder 1e6-unit serialization partitioned by (bucket, up/down). |
| `pit/scoring.py` | 110 | Faithful reimplementation of `forecast_book.score`/`rps` arithmetic (cross-multiplied Decimal thresholds + bisect_right, RPS, Brier, interval80, covered). |
| `pit/book.py` | 564 | Replay book + resolver: commit-before-outcome enforced; idempotent re-emission returns the identical issue hash, conflicts refused; settlement frozen at 07:00 Chicago on the next realized session after target; split-adjusted settlement in origin units; the resolver validates the outcome's session against the realized calendar and the committed (amended) ordinal target — prints stamped with non-sessions are recorded as stray observations, never scored; later corrections append supplemental score versions, originals preserved; per-origin checkpoint with deterministic state hash; restart verifies manifest + state hash. |
| `pit/receipt.py` | 161 | `explain(db, run, origin, horizon)`: recomputes slice hash, bucket counts, P(up), band and scores from stored data, printing stored-vs-recomputed match lines. |
| `pit/__init__.py` | 8 | Package surface. |

Tests: 11 files, 3,298 lines, **95 tests, all passing** (see counts below). Reports: `build/CHECKER-REPORT.md` (original audit), `build/DELTA-CHECK.md` (discharge re-check), running log in `build/STATUS.md`.

## Control matrix (design §5, synthetic subset) — real system vs deliberately leaky variants

All controls run through the normal collector → slice → forecast → book → score path. Variants were implemented as gate subclasses in the checker harness so the variant changes what the worker actually sees.

| Control | Real system (final) | Leaky variant | Variant result |
|---|---|---|---|
| Future canary + equality boundary (gate and slice level) | **PASS** — revision eligible at T invisible at T−ε and at T (strict-before), visible at T+1µs; ordinary earlier fact visible throughout | Gate keyed on effective/period time | **Fails as intended** (canary leaks early, assertion catches it) |
| | | Inclusive equality (`eligible_at <= cutoff`) | **Fails as intended** (canary admitted at equality; slice-level half shows the revised spot under the variant) |
| Prefix invariance + future metadata (append / mutate / delete / reorder all post-cut records incl. split factors, amendments, calendar files, gap reasons, target labels, symbol mappings) | **PASS** — visible fact IDs, features, slice and forecast hashes identical | Early supersession (latest revision regardless of eligibility) | **Fails as intended** (sampled forecasts change, invariance assertion catches it) |
| Bar and tape revisions (bar close invisible at bar start; trade → correction → cancel sequencing; missing companion → explicit gap; same-sequence conflict → refusal) | **PASS** (same-sequence conflict FAILED pre-fix — finding F1; missing-companion handling FAILED pre-fix — F2; both fixed and re-probed) | — (defect class was in the real system; see Findings) | — |
| Calendar and target (DST both transitions, holiday, early close, closure announced Dec 30 for Jan 9; no synthesized Jan 9 outcome; resolver must not score a print stamped with the cancelled date) | **PASS** (resolver half FAILED pre-fix — F4; fixed and re-probed) | — | — |
| Training, settlement and isolation (worker attempts to read archive DB / book DB / live-book paths; pre-maturity outcome plant; matured-label correction must change a dependent later forecast) | **PASS** — path guard refuses, worker has no DB path (AST + dynamic), issuance byte-identical under the plant, post-maturity correction provably changes the dependent forecast | — | — |
| Coverage, duplication and restart (deleted close → typed skip in denominators; duplicate ingest no-op; conflicting duplicate quarantined; reversed partition order → identical manifest/slice/issue/state hashes; interrupt after commit → restart → identical continuation) | **PASS** (reversed-order half FAILED pre-fix — F3, surrogate IDs in slices/digest/notices; fixed at all three sources and re-probed) | — | — |

## Findings cycle (checker → fixes → delta re-check)

The first checker pass returned **DO NOT SHIP** (suite 20 pass / 3 fail / 1 error) with four findings, each probe-confirmed:

- **F1 HIGH** — same-sequence conflicting closes were a silent ingest-order coin flip in `visible_facts`. Fixed: conflict detected at ingest and query time; key excluded, versions quarantined, gap recorded; order-invariant.
- **F2 MEDIUM** — a correction whose `supersedes_id` pointed nowhere escaped as raw `sqlite3.IntegrityError`. Fixed: typed `UnknownSupersedesError`, gap recorded, no partial row; audit wrapped all remaining raw-exception leaks in the public Archive API.
- **F3 MEDIUM** — surrogate `fact_id`s leaked into slices (clock), the seal digest (archive) and `Calendar.notices`, making every hash ingest-order-dependent. Fixed at all three sources with content-derived stable IDs / content-canonical digest; tamper detection preserved.
- **F4 MEDIUM** — the resolver scored a stray print stamped with the cancelled Jan 9 2025 date against an ordinal target. Fixed: outcome sessions validated against the realized calendar + committed amended target; strays recorded in dedicated bookkeeping, never scored, never dropped silently.

Delta re-check (independent arm, own fixtures): checker suite unedited **24/24 PASS**; all three leaky variants still fail as intended; per-finding probes F1 / F2 / F3 / calendar-leak / F4 all **DISCHARGED**; final bylined verdict **SHIP**.

## Parity, settlement, restart — verified numbers

- **Scoring parity:** 8 worker hand fixtures + 5 independent checker hand fixtures (exact ±cut ties, flat return, both band edges, tail outcomes) agree three ways: hand derivation = `pit/scoring.py` = live `forecast_book.py` loaded read-only as a comparison oracle.
- **Split settlement (from stored book rows, recomputed independently):** design example $1,200 reference, $121 target close across a 10:1 split → **$1,210** in origin units; 4:1 crossing → **$484** on the synthetic $480 → $121 case; announced-but-not-yet-effective ratio does not change origin units; ratios compound across multiple crossings.
- **Restart equivalence:** interrupt after issue commit, restart, continue → issue/score/state hashes identical to the uninterrupted run; re-emission of an existing issue key returns the identical hash.
- **Determinism:** forward vs fully reversed partition ingestion → identical `manifest_hash`, `slice_id`s, issue hashes, score hashes, state hash (with a non-vacuous guard proving the two archives really did assign different surrogate IDs).

## Single-origin receipt (hand-verified by the delta checker)

Synthetic instrument `INST-DELTA-RCP`, 30 sessions from 2025-01-06, lookback 5 (rules config), origin **2025-02-05**, horizon 1 → target 2025-02-06. Produced by `pit/receipt.py::explain()`; the delta checker recomputed every number from the raw stored rows with local arithmetic only (no worker helpers) — **exact match** (bucket Base, RPS 0.04, Brier 0.16, interval80 4,200,000.0, covered False; capture in `build/delta_receipt_capture.json`, full analysis in `build/DELTA-CHECK.md`).

```
RECEIPT  run=run-1  origin=2025-02-05  horizon=1
Rule: pm-reference-v1   Cutoff (us UTC): 1738814400000000
Instrument: INST-DELTA-RCP   Spot (origin close): $95.100000 (95100000 micro-USD)
Slice: b98fd764463961b517e4f77ae699c7f01ca32785899c498335348acafe05fdce.json  slice_id=b98fd764463961b517e4f77ae699c7f01ca32785899c498335348acafe05fdce
Slice hash verified: True (recomputed sha256 of file bytes)
Slice contents: 23 visible closes (2025-01-06..2025-02-05), 0 visible actions, calendar of 30 sessions as known at cutoff, 0 knowable gaps.
Parent returns: 5 settled returns (required 5).
  parent 2025-01-29 -> target 2025-01-30: spot $93.700000, settled $96.800000, return +3.3084%
  parent 2025-01-30 -> target 2025-01-31: spot $96.800000, settled $95.200000, return -1.6529%
  parent 2025-01-31 -> target 2025-02-03: spot $95.200000, settled $93.600000, return -1.6807%
  parent 2025-02-03 -> target 2025-02-04: spot $93.600000, settled $96.700000, return +3.3120%
  parent 2025-02-04 -> target 2025-02-05: spot $96.700000, settled $95.100000, return -1.6546%
Recomputed bucket counts: [0, 0, 3, 2, 0] (stored: [0, 0, 3, 2, 0]; match: True)
Recomputed P(up): 2/5 strictly positive; serialized p_up_units=400000 (stored: 400000; match: True)
Recomputed band80: [$93.600000, $96.800000] (stored lo=93600000/1, hi=96800000/1)
Probability units (x1e6): [0, 0, 600000, 400000, 0] (stored: [0, 0, 600000, 400000, 0])
Target session: 2025-02-06
Score v1 (original): outcome close $93.500000 (eligible 1738897200000000), settled in origin units $93.500000; realized bucket Base; RPS=0.040000 (stored 0.04), Brier=0.16 (stored 0.16), interval80=4200000.0000 (stored 4200000.0), covered=False.
```

## Test counts (all from the build root, `python3 -m unittest`)

| Suite | Tests | Result | Run by |
|---|---:|---|---|
| Workers' suites (archive, as-of, scoring parity, settlement, calendar, clock/worker/book) | 49 | PASS | Workers, coordinator (110 s), checker |
| Checker control suite (`test_controls.py`) | 24 | PASS (post-fix; pre-fix 20/3/1) | Checker, both fix arms, delta checker (69 s), coordinator |
| Fix regression suites (archive fixes 9, book/clock fixes 3, calendar ID leak 5) | 17 | PASS | Fix arms, coordinator |
| **Coordinator full discovery (all of the above)** | **90** | **PASS** (243.8 s) | Coordinator |
| Delta-checker probes (`test_delta_check.py`) | 5 | PASS | Delta checker |

## Known limits

- **Lookback exercised at reduced size.** Suites run `pm-reference-v1` with lookback 3–5 via rules config (the production 252 constant is a config value on the same code path). A full-252 synthetic run is a Phase 3 scale exercise, not a Phase 1 gate — recorded here so nobody mistakes the fixture size for the rule.
- **Calendar/actions ride the fact store.** The archive's dedicated `calendar_notice`/`action` DDL tables exist but have no ingest API; calendar and clock consume field-named facts through `visible_facts` (names match the tables). Faithful to the information contract; a dedicated-table API is optional future tidying.
- **Resolver without an archive** falls back to the committed target without realized-calendar validation (no calendar source available). Every production-shaped path passes the archive; the fallback is documented in `book.py` and covered by no claim in this exit.
- **Stable action/notice IDs** derive from visible content; `visible_facts` does not expose `source_revision_key`, so that one field currently contributes `None` to the derivation and the remaining content fields pin identity. If the archive later exposes the key, both derivations pick it up automatically.
- **Lookback parent targets** are computed on the calendar known at the current origin's cutoff (documented simplification in `pit/worker.py`/`pit/clock.py`).
- **Seal values are not stable across the F3 fix** by design (digest definition changed); there are no production seals — all data is synthetic — so nothing needs re-sealing.
- **Performance:** the 90-test discovery takes ~244 s wall on this VM, dominated by per-test SQLite file creation on the overlay filesystem (~1 s CPU). This says nothing about replay throughput; the design's 15-minute operating target for a sealed 1,508-origin run remains UNVERIFIED until Phase 3 measures it.
- **Scope fence restated:** no real data, no account use, no live-system writes occurred in Phase 1. The path guard makes the live book/site/ledgers unreachable as data paths from this code.

## Checker verdicts (bylined)

- Independent checker, 2026-11-28: **DO NOT SHIP** — findings F1 (HIGH), F2, F3, F4 (MEDIUM ×3). (`build/CHECKER-REPORT.md`)
- Delta checker, 2026-11-28: **SHIP — Phase 1 exit.** All findings discharged under independent probes; variants still fail as intended; receipt hand-verified exactly. (`build/DELTA-CHECK.md`)

**Phase 1 exit: MET.** The next gate is Phase 2 (real NVDA pilot) under its own authorization — the specimen batch was not submitted and the Databento account was not touched.
