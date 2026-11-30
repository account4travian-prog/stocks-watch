# Phase 2 Exit — Addendum (COMPLETION RUN: specimen landed, pilot finished)

**Date:** 2026-11-28 (America/Chicago) · **Companion to:** `PHASE-2-EXIT.md` (partial exit, same date) — this addendum completes every item that exit recorded as UNKNOWN / not run, except the replay smoke (see §9).
**Design:** `PIT-REPLAY-DESIGN.md` §4 + §7 Phase 2 row · **Phase 0:** `PHASE-0-QUALIFICATION.md` · **Phase 1:** `PHASE-1-EXIT.md` (SHIP)
**Status vocabulary:** VERIFIED = read/ran in this run · REPORTED = supplied by Atlas/coordinator brief, not independently checkable from inside this run · UNKNOWN = not determinable.

**Verdict: Phase 2 exit criteria MET for the data pilot.** Ten fully hand-checked sessions: **10 PASS / 0 FLAG**. Correction census run on real rows (answer in §4). Full-range ingest sealed and independently re-verified. **Real-data decision: GRADES HOLD** (§8). Independent checker verdict: **SHIP** (§10). The one remaining Phase 2 item — the replay smoke — is not a data problem: it is blocked on the `pending_target` calendar-eligibility decision, which is Jordan's and remains open (§9). Nothing in this document claims anything beyond the pilot: one instrument (NVDA), one source (XNAS.ITCH `statistics`), sessions 2019-01-02 → 2025-12-31, one pull vintage (2026-11-29 batch).

## 1. Batch receipt

- **Databento Request ID: `SPECIMEN-BATCH`** (VERIFIED from the specimen itself: `metadata.json` job_id and `manifest.json` job_id agree).
- Query (VERIFIED from `metadata.json`): dataset XNAS.ITCH, schema `statistics`, symbols [NVDA], start 2019-01-01T00:00Z, end 2026-01-01T00:00Z (exclusive), encoding DBN, compression zstd, split_duration day.
- **Cost: < $0.01, billed against the account's credits** (REPORTED — Atlas's portal verification; the Phase 0 quote addendum recorded the same figure pre-submission).
- **Billing re-verification by Atlas: no card charge; the sub-cent cost fell within the new-user signup credit** (REPORTED from Atlas; this run had no account interaction of any kind and could not re-check it — the checker's no-Databento audit of this run is CLEAN, §10).
- Delivered artifact: the specimen zip, 1,742,433 B, sha256 `886e1458c5bf9b9b960883868edf58f31948a03a7e470b394364f3282cb1761d` (hash re-confirmed by coordinator and Arm A).

## 2. Specimen verification (VERIFIED)

- Extracted tree `phase2/specimen/raw/`: **1,763 entries** = 1,760 daily `xnas-itch-YYYYMMDD.statistics.dbn.zst` (2019-01-02 → 2025-12-31) + `condition.json` + `manifest.json` + `metadata.json`. Zip entry names == extracted names exactly.
- Against the vendor `manifest.json`: **1,762 / 1,762 listed files present, size + sha256 match, 0 mismatches.** The manifest lists 1,762 files because it does not list itself; the sole unlisted extracted file is `manifest.json`. No content is missing.
- `condition.json` disposition: 1,954 date entries — 1,951 `available`, **3 `degraded`: 2021-07-07, 2021-10-26, 2022-09-19**. All three dates have hash-verified files that decode cleanly (dual-decoder agreement) and appear as ordinary exactly-one-close sessions (closes $814.87 / $247.17 / $133.82, all Add records; the checker independently decoded all three with the same result). The degraded flag had **no observable effect** on the statistics records. Reconciliation: 194 condition dates have no file (127 Saturdays + 67 weekday closures, all flagged "available"); 0 files lack a condition entry.
- One code change was required and is disclosed prominently in `phase2/reports/adapter-completion-report.md`: `statistics_adapter.py` line 51, `SPECIMEN_DIR` → `phase2/specimen/raw` (the run-1 code expected files directly in `specimen/` and would have duplicated every file via its zip-extraction path). The checker proved it is **one line only**: reverting just that line in a scratch copy yields source whose compiled disassembly is byte-identical to the retained pre-change `.pyc`. No logic or policy changed; the §5 ingest policy decided before seeing real data was followed exactly.

## 3. June 2024 proof (VERIFIED — real data)

Ingested June 2024 first into a fresh `build/phase2-archive/`; the proof passed, which gated the full ingest.

- 2024-06-07 (last old-unit session) as-published close: **$1,208.88** — exact against the Phase 0 expectation.
- 2024-06-10 (first new-unit session) as-published close: **$121.79**; settled in Jun-7 units: $1,217.90.
- Split-adjusted return across the boundary: **+0.746%**; naive (no-action) return: **−89.925%** — the unit trap exists in real data and the split-action fact is what removes it.
- Split action invisible at the 2024-05-21 PM cutoff, visible at the 2024-05-23 PM cutoff; the Jun 7 close is not visible before its own `ts_recv`.
- Supplementary 2021 boundary (from the full ingest): 2021-07-19 $751.19 → 2021-07-20 $186.12; adjusted return −0.893%, naive −75.223%.
- The checker recomputed both June returns as exact fractions (451/60444 and −108709/120888) from its own raw decode: identical.

## 4. Correction census — THE ANSWER (VERIFIED, independently re-derived)

**Question (Phase 0's central open risk): does any session's close (stat_type 11) ever get followed by another record for the same session — a correction, a cancellation (Delete), or a republication?**

**Answer: No. Never — not once in 1,760 sessions.** Every session in the pull has **exactly one** stat_type-11 record, and it is an Add.

| Census measure (whole pull, 3,524 records) | Count |
|---|---:|
| Sessions with ≥ 1 stat_type-11 record | 1,760 |
| Sessions with exactly 1 | **1,760** |
| Sessions with > 1 (multi-record listing) | **0** (the listing is the empty set) |
| `update_action = 2` (Delete) among stat_type-11 | **0** |
| `update_action = 2` among ALL records | **0** (all 3,524 records are Add) |
| Differing-price sessions (L1 definition, Deletes excluded) | **0** |
| Empty-cross sessions (UNDEF price, qty 0) | **0** |
| UNDEF-price anomaly records (UNDEF price, qty > 0; L2 class) | **0** |
| stat_type 1 records | 1,760 (exactly 1 per session, 0 multi) |
| stat_type 16 records | 4 — 2020-03-09 $240.42, 2020-03-12 $223.00, 2020-03-16 $209.03, 2020-03-18 $193.00 (March 2020 halt uncrossings) |
| Weekday dates with no records | 66 — every one coincides with a condition.json weekday no-file closure date (incl. 2025-01-09, the national day of mourning) |

**In the design's terms: the estimand STANDS.** Phase 0 caveat 1 defined the estimand as the *first published closing-cross price* unless the pilot proved a supersession path exists in-feed. The pilot proves the opposite for this source: **no supersession path exists in-feed** — no corrected close is ever re-published, deleted, or replaced in XNAS.ITCH `statistics` for NVDA across 2019–2025. In this source the first published close is the *only* published close. The archive's multi-version / tombstone machinery was never triggered by real data; it stays in place, proven on synthetic fixtures (including the BRK.A bust fixture, run 1), for any future source or period where corrections do occur. Scope of this answer: this instrument, this schema, this window, this pull vintage — nothing broader is claimed.

## 5. Full-range ingest + grade census (VERIFIED)

- Archive: `build/phase2-archive/` — **3,522 facts**: close 1,760, session 1,760, action 2 (the two split actions). Ingest ran 2019 warm-up through 2025-12-31; coverage "ok" in every year (252 / 253 / 252 / 251 / 250 / 252 / 250 = 1,760 sessions); gaps 0; anomalies none.
- **Grade census for the ingested statistics facts:**
  - `timestamp_verified`: **1,760** — every close fact, eligibility bound = its own record's `ts_recv` (the Phase 0 §(a) #1/#3 *Timestamp verified — conditional* disposition).
  - `day_verified`: **1,762** — all 1,760 session facts + both split-action facts.
  - `reconstructed`: 0 — no fact anywhere sits above or below its Phase 0 disposition (checker global sweep, joined to its own decode: 0 mismatches).
- Seal: manifest hash `b5485a20ece327fd2f470c9ca25abd5160f1b93d9711d559f2b423b9fe483259`; `verify_manifest()` true, and the checker reproduced the fact digest (`4d08e990…`) and manifest hash with its own independent digest implementation from a read-only open.
- Census-vs-`fact_history` cross-check: **0 mismatches** — Arm A on a 24-session sample; the checker globally (stronger): all 1,760 close keys have exactly 1 fact version, 0 tombstones, 0 quarantined.
- (Run-1 companion result, unchanged: the EDGAR archive holds 83 filing facts, all `day_verified`, checker SHIP.)

## 6. Ten-session hand-check (VERIFIED — 10 PASS / 0 FLAG)

`phase2/adapters/handcheck.py` ran unmodified against the sealed archive (exit 0), and Arm B independently re-read the raw decoded row and archive fact for each session — script verdict and raw record agree in all ten. Full table in `phase2/reports/handcheck-completion-report.md`.

| Session | Class | Close (as-published) | ts_recv bound (UTC) | Grade | Verdict |
|---|---|---:|---|---|---|
| 2020-09-16 | ordinary (2020 control) | $500.58 | 2020-09-16T20:00:00.410752Z | timestamp_verified | PASS |
| 2023-04-19 | ordinary (2023 rehearsal control) | $279.31 | 2023-04-19T20:00:00.153573Z | timestamp_verified | PASS |
| 2021-06-21 | split record date (control) | $737.09 | 2021-06-21T20:00:00.365573Z | timestamp_verified | PASS |
| 2021-07-19 | last old-unit session, 4:1 | $751.19 | 2021-07-19T20:00:00.502843Z | timestamp_verified | PASS |
| 2021-07-20 | first new-unit session, 4:1 | $186.12 | 2021-07-20T20:00:00.961370Z | timestamp_verified | PASS |
| 2024-06-07 | last old-unit session, 10:1 | $1,208.88 | 2024-06-07T20:00:00.052043Z | timestamp_verified | PASS |
| 2024-06-10 | first new-unit session, 10:1 | $121.79 | 2024-06-10T20:00:00.069493Z | timestamp_verified | PASS |
| 2024-07-03 | half-day (13:00 ET close) | $128.28 | 2024-07-03T17:00:00.143351Z | timestamp_verified | PASS |
| 2024-11-29 | half-day (13:00 ET close) | $138.25 | 2024-11-29T18:00:00.375042Z | timestamp_verified | PASS |
| 2025-12-24 | half-day (13:00 ET close) | $188.61 | 2025-12-24T18:00:00.133220Z | timestamp_verified | PASS |

Every session: exactly 1 stat_type-11 Add record, 1 archive version, 0 tombstones; archive `eligible_us` = `ts_recv_ns // 1000`, `release_lower_us` = `ts_event_ns // 1000`, `source_seq` = venue `sequence` — exact at integer level for all ten. Split-pair raw ratios 4.036× (2021) and 9.926× (2024) — residuals vs exactly 4×/10× are the ordinary overnight moves. All three half-days key off 13:00 ET (17:00Z under EDT, 18:00Z under EST — the ET-local check is the correct one). Coordinator's own spot-decode of 2023-04-19 from raw bytes reproduced $279.31, sequence 355103028, bound 2023-04-19T20:00:00.153573Z independently of both arms.

## 7. Discrepancies

1. **June adjusted return +0.746% vs run 1's +9.09%** — not a real-data discrepancy. The +9.09% was the *synthetic* June proof's value (synthetic Jun 10 close $131.88), proving machinery only. The real Jun 10 close is $121.79, and +0.746% is the real adjusted return. The proof's pass criteria (exact Jun 7 anchor, unit-trap removal, visibility bounds) all hold on real data.
2. **Manifest lists 1,762 files vs 1,763 extracted** — reconciled: the vendor manifest does not list itself (§2). No content missing.
3. **Phase 0 approximate expectations vs real closes** — 2021-07-19 expected "~$750, ~4× retro-adjusted": real $751.19, consistent. 2024-06-07 expected ~$1,208.88: real exactly $1,208.88. No discrepancy.
4. **condition.json "degraded" dates (3)** — dispositioned in §2: no observable effect on any statistics record. Not an error; Databento's own condition flag, recorded for provenance.
5. **Run 1's headline discrepancy (expected ~1,763 files vs 0 present) is CLOSED** by this run: the batch landed and matches the quoted shape (1,760 daily files + 3 batch-metadata files).
6. No other discrepancies: every census number, hash, grade, and return reconciled exactly under independent re-derivation (checker: "Numbers that disagreed: NONE").

## 8. Real-data decision (design §7 Phase 2 exit)

**GRADES HOLD.** The evidence grades assigned under the Phase 0 dispositions survive contact with real data:

- Every one of the 1,760 close facts is bound by its own record's `ts_recv` on a global sweep (not a sample) — the operational content of `timestamp_verified` is exactly true in the archive.
- Each close was published exactly once, as a single Add — there is no supersession ambiguity for the grade to hide (§4). The estimand stands as the first published closing-cross price, which in this source is the only published close.
- The June proof and all ten hand-checks pass on real data under these grades, including both split boundaries in as-published units.

Carried caveats (unchanged from Phase 0; they condition the grade, they do not defeat it):
- **C1 (checker finding, Low):** the "conditional" in *Timestamp verified — conditional* is prose-only — the archive's grade vocabulary has no conditional token, so the condition (Databento's preservation of the original live-capture `ts_recv` in historical files is strongly implied, not verbatim documented) must travel with the grade wherever the statistics archive is consumed, or the grade will be over-read.
- `ts_recv` remains an observer bound (Databento NY4 capture), not a public-dissemination proof — Phase 0 caveat 2.
- **C3 (checker finding, Low):** "all 66 weekday holes are exchange closures" is strictly UNKNOWN without an independent calendar; the condition.json reconciliation supports it and it affects no ingested fact.

## 9. Still open — replay-smoke eligibility decision (NOT run)

The replay smoke (`phase2/adapters/replay_smoke.py`, written and synthetic-proven in run 1) remains **not run**, by instruction: it depends on the `pending_target` session-calendar eligibility disposition — whether session/calendar facts carry a calendar-publication eligibility bound (knowable in advance, per design §4.3) rather than the session's own `ts_recv`. That is an ingest-policy decision reserved to **Jordan**. It is recorded in full in `PHASE-2-EXIT.md`. The census, ingest, June proof, and hand-check in this addendum do not depend on it. **Status: OPEN.**

## 10. Checker verdict (bylined)

From `phase2/reports/checker-completion-report.md` (the checker's only write; read-only elsewhere):

- **B1 (census re-derivation, independent stdlib decode + own grouping): PASS** — every census number agrees with `census.json`; per-file row counts matched on all 1,760 files, no decoder tiebreak triggered; L1/L2 fixes confirmed present and their proofs re-run PASS.
- **B2 (spot-recompute 2021-07-19 / 2024-06-07 / 2023-04-19 from raw bytes): PASS** — every field matches the archive facts exactly; no DO-NOT-SHIP trigger.
- **B3 (June proof + seal): PASS** — returns recomputed as exact fractions, identical; seal reproduced by the checker's own digest implementation; global version-count cross-check 0 mismatches.
- **Grade sweep: PASS. Code-change audit: one line only, proven. No-Databento audit: CLEAN.**
- Findings: C1, C2, C3 — all Low / informational, none blocking. (C2: the seal's CAS component is vacuous for the statistics archive — 0 artifacts, empty CAS; the fact digest is the substantive seal and it verifies.)
- **Overall verdict: SHIP — Independent Checker, 2026-11-28.**
- Checker recommendation on the real-data decision: **GRADES HOLD** (adopted in §8).

## Pointers

- Arm A: `phase2/reports/adapter-completion-report.md`; outputs `phase2/adapters/census.json`, `census.md`, `june-proof.json`, `ingest-summary.json`, `decoded-rows.jsonl`, `decode-summary.json`, `phase2/specimen-manifest.json`.
- Arm B: `phase2/reports/handcheck-completion-report.md`; script outputs `phase2/adapters/handcheck.json` / `handcheck.md`.
- Checker: `phase2/reports/checker-completion-report.md` (this run); `phase2/reports/checker-report.md` (run 1, incl. the B1–B3 pre-registration).
- Archive: `build/phase2-archive/` (statistics, sealed) · `build/phase2-archive-edgar/` (EDGAR, run 1).
- Run state: `phase2/STATUS.md`.
