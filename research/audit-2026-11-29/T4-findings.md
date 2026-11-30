# T4 Findings — PIT Build Audit (fine-tooth-comb, 2026-11-29)

**Arm:** T4 (PIT build). **Scope:** `pit-replay/build/pit/` package, `build/tests/`, Phase 2 statistics adapters, Phase 3 / T-016 artifacts and state.
**Defect class hunted:** silent degradation — data dropped, misread, or mislabeled without error when a shape/format/assumption drifts (type specimens: the Nasdaq expiry-format drop; defect D1).
**Method:** full read of every in-scope module; targeted defect probes run against scratch archives/books inside the build root (real books and sealed archives were only ever read read-only or copied — see §4); test suites re-run before and after fixes.
**Hard limits held:** frozen protocol files byte-identical (§4); sealed archive and real run books never mutated (all book/archive work on copies under `build/data/audit-t4-scratch/`, removed after use); v1 artifacts untouched; no Databento interaction; no formulation changes; T-016 disposition (INCONCLUSIVE; v2 standing by owner decision 2026-11-28; h21 UNPROVEN) treated as record throughout.

**Headline:** 5 defects fixed with regression tests, all latent — **none changes any Phase 3 or T-016 number** (the sealed archive contains none of the triggering shapes; verified in §2, T4-1 note). 0 needs-disclosure items for reported numbers. 5 further items are recommendations / documented limits. One verification route is blocked by environment loss (dual-decoder live re-check, §1).

---

## 1. Coverage list — every module/adapter, with verdict

### pit/ package

| Module | Verdict |
|---|---|
| `paths.py` (44 lines) | **Clean.** Resolved-path containment against the build root, typed refusal; symlink/`..` resolved before the check. |
| `archive.py` (1,051 lines) | **2 defects fixed (T4-2, T4-3); 1 limit noted (T4-8).** As-of semantics verified correct: admitted-grade filter + `eligible_us < cutoff` (strict; equality defers) first, then max-sequence winner, then tombstones. F1 same-sequence conflict exclusion, F2 orphan refusal, F3 content-canonical seal all re-verified by probe (fact tamper breaks the seal; clean copy verifies). Idempotent retry, dependency cycle/future-ancestor refusals read correct. |
| `calendar.py` (409 lines) | **Sound, with 1 documented-heuristic limit (T4-7).** Dual eligibility implemented exactly as the module docstring derives: tape-stamped listings eligible at every cutoff, publication-stamped strictly after their bound, notices at true announcement eligibility; strict-before respected (`bound >= cutoff` excluded). Notice IDs are content-derived (no surrogate leak). Tombstone/never-traded limits are honestly documented in the docstring and confirmed accurate. |
| `clock.py` (284 lines) | **Clean.** Slices contain only closes `<= origin`, actions visible at cutoff, as-known calendar; lookback chain breaks (typed gap) at the first missing parent/target instead of skipping over it; slice IDs are content hashes; surrogate IDs stripped from notices. One dead code path (`fact_history(..., "")` enumeration attempt) — harmless, always empty. |
| `worker.py` (311 lines, **v1, frozen — untouched**) | **Clean as built** (its band construction is defect D1, already recorded and superseded by v2; the file is the as-built record and was not modified). Serialization (largest-remainder over (bucket, direction) cells), nearest-rank, split settlement (`ReturnsTable` cumulative-ratio) all read correct and are parity-tested. |
| `worker_v2.py` (319 lines, **frozen — untouched**) | **Clean.** Diff vs v1 re-verified by hand: exactly the 3 recorded hunks (docstring/rule name + return-quantile band). SHA-256 still `4cb582a8…2db6` (§4). The `forecast()` docstring still saying "pm-reference-v1" is the known cosmetic T16-D3, left byte-stable deliberately. |
| `scoring.py` (110 lines) | **Clean.** Parity suite vs hand fixtures and the `forecast_book` oracle passes; on-cut → upper bucket, flat-return, band-edge and tail fixtures all exact. |
| `book.py` (564 lines) | **2 defects fixed (T4-1, T4-4).** Commit-before-outcome verified: scoring an uncommitted leg raises `NotCommittedError` (probe); both run scripts commit every issue before `resolve()` ingests any outcome. Settlement freeze (strictly before 07:00 Chicago on the next realized session), supplemental-never-rewrite, stray-print bookkeeping (never silently dropped), deterministic outcome ordering all read correct. Checkpoint/restart equivalence verified on copies of both real books (§5). Residual limit: `state_hash` scope (T4-4 note). |
| `receipt.py` (161 lines) | **1 defect fixed (T4-5).** Now dispatches band recomputation on the issue's rule and finds slices under `data/slices-phase3/` as well as `data/slices/`. Verified end-to-end against real runs on book copies: T-016 origin 2024-05-09 h5 — buckets, P(up) and v2 band all `match: True`; Phase 3 same origin — v1 band $406.320000/$878.365000, matching the blind audit file `phase3/audit-recomputation.json` exactly. |

### Phase 2 statistics adapters

| Adapter | Verdict |
|---|---|
| `statistics_adapter.py` (819 lines) | **1 defect fixed (T4-6); 1 latent design limit (T4-9).** Census stage is thorough and was hardened by the earlier L1/L2 checker fixes (re-verified: census recomputed from frozen `decoded-rows.jsonl` is byte-equal to frozen `census.json`). UNDEF prices never ingest as prices; sub-micro prices become recorded anomalies; empty-cross sessions become typed gaps. Real-pull shape census: 3,524 records, stat_types {1: 1760, 11: 1760, 16: 4}, update_actions {1: 3524} — no Deletes, no differing prices, no anomalies in the actual data. |
| `dbn_stat_reader.py` (136 lines, stdlib fallback decoder) | **Clean as written; live dual-decoder re-verification BLOCKED (see below).** Records advance by header length word (mixed files skipped safely); truncated/short records raise `DBNFormatError`; UNDEF sentinel handled by callers. |
| `bust_fixture.py`, `handcheck.py`, `replay_smoke.py`, `smoke_2023.py` | **Clean (fixtures/consumers).** Bust fixture is a deliberate-leak control harness (leaky variants are labelled and expected to fail). Smoke runners use v1 as-built — correct for reproducing the recorded smoke runs (§3). |
| `phase2/edgar/pull_edgar.py` (adjacent; outside the statistics scope) | **1 documented deviation noted (T4-10).** |

**Blocked verification (not a defect):** the official-vs-fallback dual-decoder agreement cannot be re-run today — the databento venv lived in `/tmp/dbnvenv` and no longer exists, `zstandard` is not importable in the system interpreter, and all specimen files are `.dbn.zst`. Standing evidence is therefore the frozen decode record: `decode-summary.json` backend `official+fallback-agree` over all 3,524 rows, plus the census reproducibility check above (exact). Restoring the venv would close this; nothing in the current code can be re-proven against the official decoder until then.

---

## 2. Findings register

Severity scale: **High** = can silently corrupt a qualified result on a plausible future input; **Medium** = silent wrong/ misleading output on a real path today, or integrity check that cannot see a real tamper class; **Low** = latent, fail-safe direction, or provenance-only.

### T4-1 — Book resolver ingested reconstructed and quarantined-conflict closes as outcomes — **High (latent), FIXED**
- **Evidence:** `build/pit/book.py`, `ingest_outcomes_from_archive` (pre-fix) skipped only tombstones/`value_int is None` in `fact_history` results. Probe (scratch archive): a `reconstructed` close (200,000,000) and both sides of a quarantined same-sequence conflict (300,000,000 / 999,000,000) were all ingested into `outcome_version`, while `Archive.visible_facts` at the far bound correctly returned only the one admitted close. `fact_history` (archive.py) deliberately returns every version, flagged — the book never read the flags.
- **Root cause:** the resolver path bypassed the archive's qualified-read gate (admitted grades + quarantine) by consuming the auditor-facing history API as if it were a qualified read.
- **Real-data impact: none.** Sealed archive census (read-only): close facts are 1,760 × `timestamp_verified`, **0 reconstructed, 0 quarantined, 0 tombstones, no same-sequence multi-version groups at all** — so no Phase 3 / T-016 outcome could have come from an unqualified version. **Not a needs-disclosure item.**
- **Fix:** `book.py` now skips versions with `quarantined`/`conflict` set or grade outside (`timestamp_verified`, `day_verified`).
- **Test:** `tests/test_audit_t4_fixes.py::TestBookOutcomeGate` — fails pre-fix (probe output above), passes post-fix.

### T4-2 — `visible_facts` tie-break depended on ingest order — **Medium (latent), FIXED**
- **Evidence:** `archive.py` winner selection was `max(at_max, key=fact_id)`. Probe: two versions of one action key, same `source_seq`, identical value triple, eligible bounds 5000/9000 — winner's `eligible_us` was **9000 when ingested A→B and 5000 when ingested B→A**. The method's own docstring promises the result "never depends on ingest order." Downstream, `eligible_us` feeds `pit.clock`'s content-derived action IDs, so slice bytes/hashes could differ for identical content ingested in different partition order (the exact failure class fix F3 eliminated for notices).
- **Root cause:** surrogate row ID used as tie-break among content-identical versions whose non-triple fields (eligible bound) still differ.
- **Real-data impact: none** (no multi-version keys exist in the sealed archive).
- **Fix:** tie-break on content — `(eligible_us, source_revision_key)`, latest bound winning (conservative: a key is never visible earlier than any duplicate's bound).
- **Test:** `TestVisibleFactsTieBreak` (both orders, winner = 9000).

### T4-3 — Fact grade was a caller-asserted label, never checked against its cited evidence — **Medium, FIXED (binding); residual is T4-10**
- **Evidence:** `archive.py::ingest_fact` validated only that `evidence_id` *exists*. Probe: a fact citing evidence graded `reconstructed` was admitted as `timestamp_verified` and returned by qualified reads; a fact could also be made eligible *before* its evidence row's `upper_bound_us`. This is the grade-inflation path the audit was asked to hunt: "can a fact get a stronger grade than its evidence supports on any path?" — yes, on this one.
- **Root cause:** no binding between the fact's `evidence_grade`/`release_upper_us` and the `availability_evidence` row it references.
- **Real-data impact: none** — 0 facts in the sealed archive carry an `evidence_id` at all; grades there were set by the adapters under checker review.
- **Fix:** when `evidence_id` is supplied, ingest now refuses (typed `IngestError`) a grade mismatch or a `release_upper_us` earlier than the evidence's `upper_bound_us`. EDGAR ingest (matching grade, equal bound) is unaffected.
- **Test:** `TestEvidenceBinding` (both refusals + the admitted control).
- **Residual:** a fact citing *no* evidence row still self-asserts its grade; that is the archive's documented trust model (adapters are the grade authority, checker-reviewed). See T4-10 for the one place that model was stretched.

### T4-4 — Book `restart()` could not see leg/outcome tampering — **Medium, FIXED (consistency checks); hash-scope limit remains**
- **Evidence:** `book.py::state_hash` covers only issue/score JSON. Probe: after scoring, `UPDATE outcome_version SET close_int=50000000` → `restart()` still returned `True`. A leg `target_session` rewritten before resolution would likewise score against the wrong session with every hash green.
- **Root cause:** checkpoint hash scope excluded the `leg` and `outcome_version` tables the resolver actually reads.
- **Fix (backward-compatible — `state_hash` itself is unchanged, so every recorded checkpoint hash, including T-016's `756cf03d…`, still verifies):** `restart()` now cross-checks each leg row's status/target columns against its `leg_json`, and each score's recorded `outcome_key`/`outcome_close_int` against the current outcome row; any mismatch raises `ConflictError`. Verified: tamper probes now raise; **copies of both real books still pass `restart()`** (all 4,473 + 4,473 scores consistent).
- **Tests:** `TestRestartConsistency` (outcome tamper, leg-target tamper, clean control).
- **Remaining limit (recommendation):** a tamper that rewrites a leg column *and* its `leg_json` consistently is still invisible. Closing that needs the leg/outcome digests inside a future checkpoint format — deliberately not done here, because changing `state_hash` would invalidate the recorded hashes of the sealed runs.

### T4-5 — Receipt recomputed every band with the v1 construction — **Medium, FIXED**
- **Evidence:** `receipt.py` imported only `pit.worker` and always took nearest-rank quantiles of settled price *levels*. Probe on a synthetic v2 issue (stored band $200–208): the receipt printed "Recomputed band80: [$100.000000, $104.000000] (stored lo=200000000/1, hi=208000000/1)" — the v1 band beside the v2 stored band, with **no mismatch flag** (buckets and P(up) lines both carry `match:` booleans; the band line did not). This is D1's shape in the verification tool itself: since T-016, the standing variant is v2, so the one human-checkable receipt mis-verified exactly the variant now standing. It also could not find Phase 3 / T-016 slices at all (they live in `data/slices-phase3/`, the receipt only looked in `data/slices/` and silently skipped recomputation).
- **Root cause:** receipt written for v1 and never updated when v2 became a rule; band line lacked the match flag the other lines had.
- **Fix:** band recomputation dispatches on `issue["rule"]` (v2: spot × (1 + return quantiles)); the band line now ends `match: True/False`; slice lookup falls back to `data/slices-phase3/`.
- **Verification:** new test `TestReceiptV2Band`; plus real-run checks on book copies — T-016 2024-05-09 h5 band `match: True` under the v2 construction, Phase 3 same origin `match: True` under v1 ($406.320000/$878.365000, identical to the blind audit's filed values).
- **Side effect, disclosed:** `build/delta_receipt_capture.json` is regenerated by `test_delta_check` on every suite run; its receipt text now carries the new `; match: True` suffix on the band line. No assertion depends on the old text (suite green, §5).

### T4-6 — Statistics adapter assumed `update_action` and price sign — **Medium (latent), FIXED**
- **Evidence:** `statistics_adapter.py::_ingest_closes` treated every record with `update_action != 2` as an Add and never checked price sign. Probes: `update_action=99` with a valid price → **ingested as a close**; `price_fixed=-5_000_000_000` with action 1 → **ingested as a −$5.00 close fact**. This is the audit's type-specimen pattern in the build's own adapter: an unexpected enum value or sign drift becomes data, silently. (The Nasdaq specimen dropped data on drift; this one *invents* it.)
- **Root cause:** Databento semantics (Add=1, Delete=2; prices positive) were assumed at the money-path boundary instead of validated — the census stage validates and surfaces these classes, but ingest did not.
- **Real-data impact: none** — the actual pull is 3,524 × action 1, all prices positive (census, §1).
- **Fix:** unknown action → recorded anomaly (`unexpected_update_action`) + never ingested; non-positive non-UNDEF price on an Add → anomaly (`non_positive_price`) + never ingested. Deletes are handled before the price check, so a Delete carrying a garbage price still tombstones. Counts dict gains a `rejected` key; anomalies flow into `ingest-summary.json` as before. A session left with only rejected records now lands in the existing `missing_close` gap path.
- **Test:** `phase2/adapters/test_ingest_validation.py` (script-style, matching `test_census_fixes.py`) — PASS, including Add/Delete/UNDEF controls.

### T4-7 — Calendar tape-stamp heuristic: a same-day *publication* would be misread as a tape stamp — **Low, recommendation only**
- **Evidence:** `calendar.py::_existence_bound_us` classifies a session as tape-stamped (existence eligible at *every* cutoff) when its first listing's stamp falls within the session's own ET day. Probe: a session stamped 2025-06-02 14:00 UTC is present in a calendar built at a **2024-01-01** cutoff. The docstring's premise — such a stamp "could only have been produced by the session's own trading" — fails for a calendar published the morning of the session day (e.g. a special session announced at the open).
- **Why not fixed:** in the sealed archive the classification is *correct for every real session* — all session facts come from the statistics adapter with `release_upper = max(ts_recv)` of the session's own tape. Distinguishing the two stamp origins needs a provenance marker the fact schema doesn't carry; changing the rule would break the Jordan-decided dual-eligibility design (2026-11-28). **Recommendation:** if a second session source is ever ingested, stamp its facts with a distinct `source_id`/basis and gate the tape class on it.

### T4-8 — Archive seal does not cover evidence/dependency/coverage/gap tables — **Low, recommendation only**
- **Evidence:** probe on a scratch archive — after `seal()`, rewriting `availability_evidence` (bounds + grade) leaves `verify_manifest()` returning `True`; rewriting a fact value correctly raises `ManifestError` (positive control). The manifest digests facts (including each fact's grade and release bounds), artifacts/CAS, calendar notices and listings — but not the evidence table's witness/bounds.
- **Impact:** provenance-record integrity only — no read path consults `availability_evidence` (eligibility reads use fact fields), so tampering there changes no computation. **Recommendation:** fold an evidence-table digest into the manifest in the next archive schema version; not done here because changing `_build_manifest` would invalidate the sealed archive's recorded seal (`b5485a20…`, re-verified intact, §4).

### T4-9 — Adapter Delete is record-blind: it tombstones the whole session key — **Low (latent, fail-safe), recommendation only**
- **Evidence:** `_ingest_closes` turns any `update_action=2` record into a tombstone for the session's close key at the Delete's own sequence, ignoring the record's `ts_ref`/sequence target (both are decoded and present in the rows). A Delete aimed at one erroneous print among several would remove the session's close entirely. The `bust_fixture.py` harness explores exactly this semantics.
- **Impact:** none today (0 Deletes in the pull; census counts them explicitly, so a future pull containing Deletes will be visible before ingest). Direction is fail-safe (session becomes a typed gap and origins skip — never a wrong price). **Recommendation:** before any future pull with Deletes is ingested, decide the representation (e.g. re-assert the surviving print at the Delete's sequence) — the archive's one-value-per-key model cannot express a record-level delete directly.

### T4-10 — EDGAR pilot: `day_verified` bound is the acceptance instant — **Low, already disclosed in Phase 2 record; residual of T4-3**
- **Evidence:** `phase2/edgar/pull_edgar.py` ingests filings with `release_upper_us = acceptanceDateTime` at grade `day_verified`. Under the design's grade table, `day_verified` means "admit at the first decision after that local day has fully elapsed"; an acceptance-instant bound makes a filing visible to a same-day PM (or any intraday) decision, and the SEC notes some filings disseminate the next business day. The archive enforces nothing here (T4-3 residual: no evidence cited → no binding check possible).
- **Disposition:** this was a *deliberate, disclosed* choice — `PHASE-2-EXIT.md` records the rationale and the checker SHIPped it; filings never enter the price/scoring path (pilot trace only), so no reported number is affected. Flagged here for completeness of the grade sweep. **Recommendation:** if filing facts are ever consumed by a rule, first round the bound up to the end of the acceptance day ET (or re-grade under the design §4.4 quarantine rule).

### Checked and cleared (no defect)
- **Strict-before at equality:** archive (`eligible_us < cutoff`), calendar publication bound (`>=` excluded), settlement freeze (`< boundary`), worker/book score paths — all strict, all consistent with the design's tie rule; equality-boundary cases are covered by `test_asof`/`test_controls` and pass.
- **Grade upgrades on other paths:** clock, calendar, book and receipt never rewrite a fact's grade; the only grade assignments in the system are at adapter ingest (statistics: closes `timestamp_verified` on receiver time, sessions/actions `day_verified`; EDGAR per T4-10).
- **CAS paths:** write-once, hash-verified on read and on `verify_manifest`; path guard refuses anything outside the build root (`paths.py` and the duplicated guards in `clock.py`/`book.py` agree).
- **Scoring parity:** §5 — hand fixtures + `forecast_book` oracle, exact.
- **Unknown record types in the DBN reader:** non-statistics records are skipped by length and counted (`non_statistics_records` per file; 0 in the real pull); an unknown *stat_type* is counted in the census (`stat_type_counts`) and ignored by ingest — a session with only unknown-type records still gets a session fact + `missing_close` gap via the coverage path, so it degrades loudly, not silently.
- **`worker.nearest_rank` float handling:** quantiles are truncated via `int(q*1e6)`; for the frozen quantiles (0.10/0.90) the products are exact at the truncation boundary — no off-by-one. Noted only because a future quantile like 0.29 would deserve a second look.

---

## 3. v1/v2 reference audit

Rule: a *live default / standing* reference must name **pm-reference-v2-bandfix** (owner adoption 2026-11-28); *historical records* naming v1 are correct as they stand.

| Location | Reference | Judgement |
|---|---|---|
| `files/RECOMMENDATION-ROADMAP.md:38` | "pm-reference-v2 standing" | ✅ Live document, correct |
| `hidden_files/trial-registry.md` (T-016 row + §T-016 + owner adoption) | v2 standing; trial INCONCLUSIVE; h21 UNPROVEN | ✅ Authoritative record, correct and complete |
| `pit-replay/ASTRA-WATCH-NOTES.md:53-54` | v2 standing adoption note | ✅ Correct |
| `pit-replay/t016/run_t016.py` | `pit.worker_v2`, v2 | ✅ The v2 run of record |
| `pit-replay/phase3/run_phase3.py`, `phase3/audit_recompute.py`, `phase3/audit-recomputation.json` | v1 | ✅ Historical — the Phase 3 run under frozen Protocol v1 |
| `pit-replay/phase2/adapters/smoke_2023.py`, `replay_smoke.py`, `smoke-2023-results.json`, `SMOKE-REPORT.md` | v1 as built | ✅ Historical — reproducing the recorded smoke requires v1 |
| `pit-replay/build/STATUS.md:29,58` | describes `pm-reference-v1` as "the reference rule" | ⚠️ Historical Phase 1 build contract, accurate for `worker.py` — but it is the one document a future reader could mistake for the current default. **Recommendation:** append a one-line supersession pointer to T-016 (do not edit the v1 text). Not edited by this arm. |
| `pit-replay/PIT-REPLAY-DESIGN.md:148` | CLI example `--rules pm-reference-v1` | ✅ Historical — design proposal predating T-016 |
| `pit-replay/EVALUATION-PROTOCOL.md` / `-V2.md` | v1 / v2 respectively | ✅ Frozen protocols, correct by construction (§4) |
| `build/pit/worker.py` | v1 | ✅ Frozen as-built artifact |
| `build/pit/worker_v2.py:217` | `forecast()` docstring says "pm-reference-v1" | ✅ Known cosmetic T16-D3; frozen artifact, must stay byte-stable |
| `build/tests/*`, `phase2/reports/checker_smoke_probes.py`, `build/CHECKER-REPORT.md`, `build/DELTA-CHECK.md`, `build/delta_receipt_capture.json`, `PHASE-1-EXIT.md` | v1 in fixtures/captures | ✅ Test fixtures and Phase 1 records |
| `~/workspace/stocks-page/` (live site tree) | no `pm-reference` references at all | ✅ Nothing to update; replay machinery is research-only, as the reports state |

**Conclusion:** every live/standing reference names v2; every v1 reference is a historical record, a frozen artifact, or a test fixture — except the `build/STATUS.md` pointer recommendation above.

---

## 4. Immutability verification (hashes recomputed 2026-11-29 vs recorded values)

| Artifact | Recorded | Recomputed | Result |
|---|---|---|---|
| `EVALUATION-PROTOCOL.md` full file | `e49bf0ce…fd835` (after Amendment 3, PHASE-3-STATUS) | `e49bf0ce037890f60285499c89d2039aed7124873ac797a32f3949a0f47fd835` | ✅ identical |
| `EVALUATION-PROTOCOL.md` frozen body | `09cbb02b…e9331` | `09cbb02bd3d932c49637f24d52440685b83fe4bd0f555a61763fe665601e9331` (Amendment-2 convention: bytes between the marker and amendment-log lines) | ✅ identical |
| `EVALUATION-PROTOCOL-V2.md` full file | `739e9b46…938ec` | `739e9b46f5452afb4ce0f24a7d36160ccb50f185fccd6d4a9d8d56b1a9f938ec` | ✅ identical |
| `EVALUATION-PROTOCOL-V2.md` body | `a2dc8d17…9b61` | `a2dc8d1729257c07428c427d6807ec55455a4aeaf5eec7615e19d0c6506e9b61` (bytes after the standalone marker line) | ✅ identical |
| `PHASE-3-REPORT.md` | `a7d49690…253a` (T-016 checker baseline) | `a7d49690d915e5c9b9943b4da3081e1d0b8c207d7e0819f6a6d35c25f521253a` | ✅ identical |
| `build/pit/worker.py` (v1) | `10546d18…3b6f` | `10546d18fada90bd8df3bd7742ea7e5b481b09a45fc3fa1f6113a25067cb3b6f` | ✅ identical |
| `build/pit/worker_v2.py` | `4cb582a8…2db6` | `4cb582a8cb31e7d4eb1ff2ed9d59270f5d8c8965197f8059d1e88bff922b2db6` | ✅ identical |
| `build/phase3-book.sqlite` | `517f2a1c…65c1` (T-016 checker baseline) | `517f2a1c0ffb44c4368fb72d96c65a6d6d43696034add93a043fc727861a65c1` | ✅ identical |
| `build/phase2-archive/archive.sqlite` | `52d49339…3d48` (T-016 checker baseline) | `52d49339f0badbd67e7231cb6b90df66d6f79c7fd39543fdf259449cf86b3d48` | ✅ identical |
| Archive seal (manifest hash in DB) | `b5485a20…483259` | `b5485a20ece327fd2f470c9ca25abd5160f1b93d9711d559f2b423b9fe483259`; `verify_manifest()` on a copy returns True | ✅ seal holds |
| `t016/fixtures/fixtures.json` | `aaeddb7c…a2ba` | `aaeddb7cb99993128273541d1781ce1484c43ea5108d67080f78f5d004d8a2ba` | ✅ identical |
| `t016/audit-band-recomputation.json` | `7bde0032…e1` | `7bde00323e587c0e380ca1bd76c00c3875dd71ca9aac5a4f9fa31bb8190212e1` | ✅ identical |
| `phase3/audit-recomputation.json` | `bf49b41d…3c5` | `bf49b41de30f6bec6770da329b182c19a14421be08bb66458ccd1885897ce3c5` | ✅ identical |
| `phase3/audit-settlement.json` | `a1ccee69…82d` | `a1ccee69ba8dbbfbaa17b806fbc736e68fb8902956d39e65451f735be1a7a82d` | ✅ identical |
| `build/t016-book.sqlite` | no file hash recorded; state hash `756cf03d…45d8` (T-016 report) | file `3c6f63230293925ab5811b0647efa04fc1f6831280f0cd87df0ca0eeb7c73a81`; state hash recomputed on a copy = `756cf03d16f9792658f530a183edd93b702845d78aaaa9cfbab04cd1375d45d8` | ✅ state hash identical |
| `build/phase3-book.sqlite` state hash | checkpoint row (internal) | recomputed on a copy = `9d36cbfec090543ebd0573b3d745fd1ad490a2f1bf2b1d649b379552b23cc0b6`, `restart()` True | ✅ |
| `build/smoke-2023-book.sqlite` | no recorded baseline found | current file hash `d564cf348f91c5d110e2d5dd3b19365924af0071832c2e827f946cf008f85bad`; never opened by this arm except hashed | ⚠️ no baseline to check against; untouched |

Files changed by this arm (all going-forward code + tests, none frozen/recorded): `build/pit/archive.py`, `build/pit/book.py`, `build/pit/receipt.py`, `phase2/adapters/statistics_adapter.py`; new `build/tests/test_audit_t4_fixes.py`, `phase2/adapters/test_ingest_validation.py`. `build/delta_receipt_capture.json` was regenerated by its own test with the new receipt band-line suffix (T4-5).

---

## 5. Test state before / after

| Suite | Before fixes | After fixes |
|---|---|---|
| `build/tests` (`python3 -m unittest discover -s tests`) | **109 tests, OK** (375 s) — matches the T-016 checker's recorded regression state | **116 tests, OK** (385 s) — 109 + 7 new T4 regression tests, zero regressions |
| `phase2/adapters/test_census_fixes.py` (script) | PASS | PASS |
| `phase2/adapters/test_ingest_validation.py` (script, new) | — (probes demonstrated the defect directly) | PASS |
| `phase2/adapters/test_synthetic_dbn.py` | **cannot run** — needs the databento venv (`/tmp/dbnvenv`, gone) | cannot run (unchanged; see §1 blocked verification) |
| Scoring parity (`test_scoring_parity` within the suite) | OK — hand fixtures + `forecast_book` oracle exact, incl. on-cut/flat/band-edge cases | OK |
| Book checkpoint/restart equivalence | verified on copies of both real books (`restart()` True, state hashes match recorded) | re-verified post-fix on fresh copies (`restart()` True under the added consistency checks) |
| Census reproducibility | recomputed census from frozen decoded rows == frozen `census.json` exactly | unchanged |

All defect probes were run pre-fix and demonstrated each defect on the exact code path the regression test now covers; post-fix, the same probes return the corrected behaviour (adapter probe counts, receipt on real T-016/Phase 3 origins, tamper probes raising `ConflictError`).

---

## Checker verdict (T4)

**Checker:** independent arm (did not do the work). **Method:** every claim re-derived by the checker on copies only (scratch under `build/data/checker-t4-scratch/`, removed after use; real books/archives read read-only or copied, never mutated). **Overall: SHIP.**

### Per-item verification

1. **Suite state — CONFIRMED.** Checker ran `python3 -m unittest discover -s tests` in `build/`: **Ran 116 tests, OK** (340 s). The 7 new T4 tests exist in `tests/test_audit_t4_fixes.py` and pass individually (checker re-ran the module: 7 tests, OK) — 1× TestBookOutcomeGate, 1× TestVisibleFactsTieBreak, 2× TestEvidenceBinding, 2× TestRestartConsistency, 1× TestReceiptV2Band. 116 = 109 + 7 as claimed, zero regressions seen.
2. **T4-1 (High) — CONFIRMED.** Checker's own probe (fresh fixture, different instrument/dates/values from the worker's test): archive with a `timestamp_verified` close (111,000,000), a `day_verified` close (222,000,000), a `reconstructed` close (333,000,000), a same-sequence conflict pair (444,000,000 / 555,000,000 at seq 5), and a tombstone. `visible_facts` at the far bound returned only the two qualified closes, and `book.ingest_outcomes_from_archive` ingested exactly those two — reconstructed, both conflict sides, and the tombstone all excluded; the normally qualified `day_verified` close still ingests. Fix present in `book.py` as described (grade gate + quarantined/conflict skip).
3. **T4-5 — CONFIRMED.** Checker ran `pit.receipt.explain` on copies of both real books for origin 2024-05-09 h5: T-016 (rule pm-reference-v2-bandfix) — buckets match: True, P(up) match: True, band [$844.647265, $979.076478] **match: True** under the v2 construction; Phase 3 (rule pm-reference-v1) — band [$406.320000, $878.365000] **match: True** under the v1 construction, identical to the blind audit's filed values. Slice lookup found the slices under `data/slices-phase3/` as fixed.
4. **Zero-needs-disclosure census — CONFIRMED (load-bearing claim holds).** Checker's independent census of a copy of the sealed archive (`build/phase2-archive/archive.sqlite`, 3,522 fact_versions = 1,760 close + 1,760 session + 2 action): reconstructed-grade facts **0** (closes are 1,760 × `timestamp_verified`; other facts `day_verified`); quarantined facts **0**; tombstones **0**; same-sequence conflict groups **0**; multi-version keys (instrument, field, economic_key) **0**; facts citing an `evidence_id` **0**; close facts with null/non-positive `value_int` **0**. Raw pull (`phase2/adapters/decoded-rows.jsonl`, 3,524 records, independently counted): `update_action` = {1: 3,524} — **update_actions != 1: 0, Delete (action 2) records: 0**, agreeing with frozen `census.json` (`close_delete_records_update_action_2` count 0, `update_action_counts_all` {1: 3524}). Every triggering shape is absent, so no Phase 3 or T-016 number can change from T4-1/T4-2/T4-3/T4-6. No disclosure item arises.
5. **Immutability — CONFIRMED.** Checker recomputed SHA-256: `EVALUATION-PROTOCOL.md` `e49bf0ce…fd835`, `EVALUATION-PROTOCOL-V2.md` `739e9b46…938ec`, `PHASE-3-REPORT.md` `a7d49690…253a`, `worker.py` `10546d18…3b6f`, `worker_v2.py` `4cb582a8…2db6`, `phase3-book.sqlite` `517f2a1c…65c1`, `phase2-archive/archive.sqlite` `52d49339…3d48`, `t016/fixtures/fixtures.json` `aaeddb7c…a2ba`, `t016/audit-band-recomputation.json` `7bde0032…e1`, `phase3/audit-recomputation.json` `bf49b41d…3c5`, `phase3/audit-settlement.json` `a1ccee69…82d` — all identical to the recorded values in §4. Frozen bodies, recomputed by the checker using the standalone marker line: v1 body `09cbb02b…e9331`, v2 body `a2dc8d17…9b61` — both identical. Archive seal on a copy: `verify_manifest()` returned **True**, seal `b5485a20ece327fd2f470c9ca25abd5160f1b93d9711d559f2b423b9fe483259`. Book state hashes on copies: T-016 `756cf03d…45d8`, Phase 3 `9d36cbfec090543e…` — both as recorded.
6. **T4-4 — CONFIRMED.** Checker's own tamper probes on a fresh scored book (different fixture from the worker's test): untampered `restart()` returned True; after `UPDATE outcome_version SET close_int=99000000`, `restart()` raised `ConflictError` (outcome content mismatch); on a second clean book, after `UPDATE leg SET target_session='2025-04-09'`, `restart()` raised `ConflictError` (leg target mismatch). Copies of both real books pass `restart()` under the new checks (T-016 and Phase 3 both True). The documented residual limit (consistent column + `leg_json` rewrite invisible) stands as the worker stated — a recommendation, not a blocker, since closing it would invalidate sealed checkpoint hashes.
7. **Verification blocker — CONFIRMED real.** `/tmp/dbnvenv` does not exist; `import zstandard` in the system interpreter raises `ModuleNotFoundError`. The dual-decoder live re-check cannot execute in this environment; it is a stated limitation, not a defect. Standing evidence (frozen `decode-summary.json` + census reproducibility) is unaffected by anything in this audit.

### Per-finding dispositions

- **T4-1 — CONFIRMED** (fix verified by checker's own probe, item 2).
- **T4-2 — CONFIRMED** (regression test read and run by checker: winner `eligible_us` = 9000 in both ingest orders; census shows no multi-version keys, so no real-data impact, as claimed).
- **T4-3 — CONFIRMED** (both refusal tests + admitted control run and pass; census confirms 0 facts cite evidence in the sealed archive, so the binding change cannot alter recorded numbers).
- **T4-4 — CONFIRMED** (checker's own probes, item 6; hash-scope residual correctly disclosed).
- **T4-5 — CONFIRMED** (end-to-end on real origins under both rules, item 3).
- **T4-6 — CONFIRMED** (checker ran `phase2/adapters/test_ingest_validation.py` → PASS and `test_census_fixes.py` → PASS; census confirms the real pull is 3,524 × action 1, all prices positive, so no real-data impact).
- **T4-7, T4-8, T4-9, T4-10 — CONFIRMED as documented recommendations/limits** (not fixes, not blockers): consistent with the code and docstrings as read, with the census (0 Deletes supports T4-9's "none today"), and with T4-10's prior disclosure in the Phase 2 record. None was refuted; none changes a reported number.
- **§3 v1/v2 reference audit — not refuted.** Spot reading agrees: live/standing references name v2; v1 references are historical records, frozen artifacts, or fixtures; the `build/STATUS.md` supersession-pointer recommendation is reasonable and was correctly left unedited by the worker.

### Missed / notes

- Nothing material missed that the checker could find. One process note: the worker's §5 suite time (385 s) vs the checker's (340 s) is machine variance, not a discrepancy.
- The checker's scratch copies were removed; the only file the checker modified is this findings file (this appended verdict).

**Overall verdict: SHIP.** All five fixes verified independently, the zero-disclosure claim re-derived and holding, frozen artifacts byte-identical, seal intact, and the one blocked verification honestly premised.
