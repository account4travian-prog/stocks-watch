# Phase 2 Exit — Real NVDA Pilot (PARTIAL: blocked on the specimen batch)

**Date:** 2026-11-28 · **Design:** `PIT-REPLAY-DESIGN.md` §4 + §7 Phase 2 row · **Phase 0:** `PHASE-0-QUALIFICATION.md` · **Phase 1:** `PHASE-1-EXIT.md` (SHIP)
**Verdict: Phase 2 exit criteria NOT MET — the specimen batch never arrived.** Everything that does not depend on the specimen is done and checker-verified; everything that does is recorded below as **UNKNOWN / not run**, with the exact runbook to finish it. Per the design's Phase 2 failure actions, no real-data decision (grades hold / degrade / withdraw) is recorded, because there is no real data to decide on. Nothing in this document is evidence about any real NVDA price.

## The blocking fact

`phase2/specimen/` was polled by Arm A for ~1 hour and re-checked by the coordinator and the checker through the end of the run: **0 files at every check**. Atlas's browser-side batch submission (the one authorized Databento usage) produced no files in the drop folder during this run, and no batch receipt (job id, actual cost, credit balance after) reached the coordinator.

- **Batch receipt: UNKNOWN** — no job id, no actual cost, no post-submission credit balance was reported into this run. (The Phase 0 quote stands as the expectation: < $0.01 against the $125 credit, credits auto-applied — `PHASE-0-QUOTE-ADDENDUM.md`.)
- No arm interacted with Databento in any way (checker Check 1: CLEAN, VERIFIED — no API endpoints, no key material, no portal traces anywhere in `phase2/` or the archives). No recovery against the account was attempted, per Jordan's standing rule.

## What was completed

### EDGAR ingest — COMPLETE, checker SHIP (VERIFIED)
- 83 filings targeted / 83 downloaded / **0 failed**; 44,632,280 bytes; forms: 8-K 58, 10-Q 18, 10-K 6, 8-K/A 1 (no 10-Q/A or 10-K/A exist for NVDA in 2020–2025); by year 17/14/14/13/12/13.
- Original primary-document bytes stored via the Phase 1 CAS (`build/phase2-archive-edgar/`); submissions JSON stored as provenance; one availability-evidence fact per filing, release bound = SEC `acceptanceDateTime` (µs UTC), grade **day_verified** (rationale: SEC documents acceptance but expressly lacks a first-public timestamp and some filings disseminate next business day — design §4.4 conservatism; no arbitrary delay added, grade not upgraded). Form 4 excluded entirely.
- Independent checker re-derived the target list from its own EDGAR fetch: accession set exactly equal, 0 field mismatches; 6-filing sample + full 83-fact sweep verified (bounds, grades, CAS hashes recomputed from bytes).
- Pointers: `phase2/edgar/edgar-manifest.json`, `phase2/reports/edgar-report.md`, `phase2/reports/checker-report.md` Check 2.

### Statistics adapter — BUILT and synthetic-proven, checker SHIP-WITH-FINDINGS (findings since fixed)
- Decoder: official `databento` 0.91.0 package (venv `/tmp/dbnvenv`, local file decoding only, no API key) **plus** an independent stdlib fallback reader (`phase2/adapters/dbn_stat_reader.py`) written from the published DBN spec; the adapter decodes every file with both and aborts on disagreement. Coordinator re-ran the agreement proof: PASS (v1, v1+zstd, v3, field-by-field).
- Spec finding worth keeping: XNAS.ITCH is DBN **v1** per Databento's dataset list, and the official decoder reads one StatMsg wire layout regardless of version stamp (quantity i32 @ body 24, sequence u32 @ 28); the spec's v3 "64-bit quantity" note does not match the decoder's actual wire reading. Any future hand-rolled reader must follow the decoder, not that note.
- Ingest policy (Arm A, checker-reviewed): multi-close sessions become separate fact versions, last-by-sequence visible; `update_action=2` → tombstone (Phase 0 §(a) #11 interpretation risk flagged — Deletes are documented only as "used with some stat_types"); empty-cross (UNDEF price) → typed gap, never a price; both split actions specified (2024 10:1 effective 2024-06-10, announced 2024-05-22; 2021 4:1 effective 2021-07-20).
- End-to-end synthetic proof through the real `pit/clock.py` path passed, including the June split machinery (synthetic Jun 7 $1,208.88 → Jun 10 $131.88; split-adjusted return +9.09% vs naive −89.09%; split invisible at May 21 PM cutoff, visible May 23 PM; seal verifies; census-vs-`fact_history` cross-check 0 mismatches). **These are synthetic values proving machinery only.**
- Checker findings L1/L2 (both Low) in the census logic were fixed and regression-tested during this run (coordinator re-ran `test_census_fixes.py`: PASS): differing-price flag now excludes Delete records; UNDEF-price + quantity>0 records now surface as their own census anomaly class; ingest keeps any-UNDEF = never-a-price. L3 (the "conditional" in timestamp_verified is prose-only, not machine-readable in the Phase 1 grade vocabulary) is informational.
- Pointers: `phase2/adapters/statistics_adapter.py`, `phase2/reports/adapter-report.md` (incl. §7 runbook + fix log).

### BRK.A-style bust fixture — PASS (VERIFIED, synthetic)
- Correct adapter path: **10/10 assertions** — the erroneous print IS in the pre-ruling information set (not retro-erased), strict-before holds at both the print's and the ruling's eligibility instants, after ruling eligibility it no longer stands as valid, the original valid print is unaffected at every cutoff, and history preserves [priced, tombstone].
- Both deliberately leaky variants FAIL as intended: drop-at-ingest 4/10, bust-at-print-time 6/10 — caught by the pre-ruling assertions, exactly the leak class the fixture exists to catch.
- Coordinator verified the counts from `phase2/adapters/bust-fixture-results.json` directly. Synthetic instrument/prices throughout (the real BRK.A data is not in this pull and was not fetched). Pointers: `phase2/adapters/bust_fixture.py`, `phase2/reports/handcheck-report.md`.

## What is NOT done (all blocked on the specimen)

| Item | State |
|---|---|
| Specimen inventory + batch identity (`phase2/specimen-manifest.json`) | NOT RUN — 0 files |
| **Correction census on real rows** (does any session's stat_type-11 close ever get followed by another record for the same session?) | **UNKNOWN** — census code built, checker-reviewed, L1/L2-fixed, synthetic-proven; never run on real data |
| June 2024 real proof (2024-06-07 / 2024-06-10 as-published closes through the real clock) | NOT RUN |
| Full-range ingest 2019–2025 + seal (`build/phase2-archive/` was never created) | NOT RUN |
| Grade census for the ingested statistics range | NOT APPLICABLE — no ingest. (EDGAR grade census exists: 83 facts, all day_verified.) |
| Ten-session hand-check table (real rows) | NOT RUN — `phase2/adapters/handcheck.py` written and verified READY-AND-WAITING (exit 3, creates nothing); its mechanics were verified on a throwaway synthetic archive (10 PASS / 0 FLAG) and the artifacts deleted so no synthetic output sits in real paths |
| Replay smoke on real slices | NOT RUN — `phase2/adapters/replay_smoke.py` written, ready-and-waiting; chain verified end-to-end on synthetic archive (132 pilot scores). See also the `pending_target` decision below, which blocks the real smoke even once data lands |
| Checker B1 (independent census re-derivation), B2 (spot-recompute 2021-07-19 / 2024-06-07 / 2023-04-19), B3 (June proof + seal verification) | BLOCKED-ON-SPECIMEN — procedures pre-registered in `phase2/reports/checker-report.md` |
| **Real-data decision (grades hold / degrade / withdraw)** | **NOT RECORDED** — cannot be, without data |

## Open decision — session-calendar eligibility (`pending_target`)

Found by Arm C's smoke preparation (mechanism verified by code read + synthetic A/B): `pit/clock.py` projects target sessions from the calendar known at the origin cutoff, but Arm A's ingest makes each session fact eligible only at that session's own last `ts_recv` — so no future session is ever knowable and every lookback-satisfied leg skips with typed skip `pending_target`. Synthetic A/B on identical data: adapter eligibility → 0 issued / 134 `pending_target`; calendar-ahead eligibility → 132 scored.

This is an ingest-policy decision, not a code bug: the design (§4.3) seeds sessions from exchange-published calendars — knowable in advance — with exception notices (e.g., the Jan 9, 2025 closure announced Dec 30, 2024) carrying their own announcement-time eligibility, which is exactly what Phase 1's `sessions_known_at` models. Deriving session existence from the tape but stamping it with the session's own close time conflates the calendar with the tape. **Recommended disposition (for the coordinator/Jordan, not applied here):** when the real ingest runs, session/calendar facts get a calendar-publication eligibility bound, close facts keep `ts_recv` eligibility, and exception notices ride as separate facts with announcement bounds. Changing it silently would re-open a leak class the Phase 1 controls were built to catch, so it is recorded here instead. The hand-check and census do not depend on this decision; the replay smoke does.

## Discrepancies

1. **Specimen: expected ~1,763 files (REPORTED from the portal quote) vs 0 files present.** The headline discrepancy of this run; cause UNKNOWN from inside this run (the submission lives in Atlas's browser session, outside the arms' visibility).
2. DBN spec vs decoder wire layout (v3 quantity note) — recorded under Adapter above; disposition: follow the decoder.
3. No other discrepancies: EDGAR counts, hashes, grades, and fixture counts all reconciled exactly under independent re-derivation. Phase 0's approximate expected closes (~$750 for 2021-07-19; $1,208.88 for 2024-06-07) remain untested against real rows.

## Known limits

- The Phase 1 lookback caveat carries forward: the reference worker's production 252-origin lookback is exercised at reduced size via config; the pilot smoke is bounded-window by design.
- `ts_recv` remains an observer bound (Databento NY4 receipt), not a public-dissemination proof — Phase 0 caveat 2, unchanged by anything in this run.
- The estimand remains the **first published closing-cross price** unless the real census proves a supersession path exists in-feed — Phase 0 caveat 1; the census that would settle it is the first thing the runbook runs.
- EDGAR evidence is acceptance-bounded at day grade; SEC dissemination lag beyond acceptance remains UNKNOWN by design.

## Checker verdicts (bylined, `phase2/reports/checker-report.md`)

- EDGAR ingest: **SHIP**.
- Adapter readiness: **SHIP-WITH-FINDINGS** (L1/L2 fixed + regression-tested after the verdict; checker re-probe rides with B1 when the specimen lands; L3 informational).
- Phase 2 real-data verdict: **explicitly not issuable** until the specimen lands and B1–B3 run.

## To finish Phase 2 when the batch lands

1. Place the downloaded files in `phase2/specimen/` (do not re-submit anything on Databento from this runbook — if the batch is missing/corrupt, stop and report, per the standing rule).
2. Run Arm A's §7 runbook (`phase2/reports/adapter-report.md`): inventory → decode → census → June ingest + proof → full ingest + seal. The June stage refuses to proceed to full ingest if its proof fails.
3. Run `phase2/adapters/handcheck.py` (ten-session table) and — after the `pending_target` disposition is decided — `phase2/adapters/replay_smoke.py`.
4. Checker runs B1–B3 (pre-registered procedures) and issues the real-data verdict; only then is the Phase 2 decision (grades hold / degrade / withdraw) recorded, as an addendum to this doc.
