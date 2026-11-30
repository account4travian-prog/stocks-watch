# T-016 Checker Report — `pm-reference-v2-bandfix`

**Byline:** Independent checker arm, T-016 PIT-replay run (protocol `pit-replay-eval-v2`, §11 provisions). This report is the checker's own verdict, written from raw artifacts by the checker's own code; no Arm A or Arm B code was reused for any quantity checked. Checker evidence files: `t016/checker/check12-derivation.json`, `t016/checker/check2-worker-exec.json`, `t016/checker/check3-identity.json`, `t016/checker/check4-coverage.json`, `t016/checker/check15.json`; checker scripts in the same folder.
**Status vocabulary:** VERIFIED = recomputed/read by the checker this session from the named pointer.

## Overall verdict: **SHIP** — all five §11 checks PASS. No FAIL, no BLOCKER.

(The §10 trial disposition itself is the coordinator's to enter; Arm A's results file reports the rule fired as INCONCLUSIVE — h21 coverage 0.7307 inside its binomial bound but below the 0.75 proposal band. The checker verified the h5 inputs to that arithmetic independently under Check 4; h5 pooled coverage 0.7745163442294863 lies inside its §10 intersection [0.754660, 0.845340].)

---

## Check 1 — FREEZE-BEFORE-RUN: **PASS** (VERIFIED)

- Protocol body hash, recomputed by the checker (split at the line consisting solely of `=== PROTOCOL BODY ===`, SHA-256 of all bytes after that line's terminating newline): `a2dc8d1729257c07428c427d6807ec55455a4aeaf5eec7615e19d0c6506e9b61` — exact match to the frozen value. Full-file SHA-256 `739e9b46f5452afb4ce0f24a7d36160ccb50f185fccd6d4a9d8d56b1a9f938ec`, matching `t016/STATUS.md`. Re-verified again after all checker work: unchanged.
- Frozen code of record: `build/pit/worker_v2.py` SHA-256 = `4cb582a8cb31e7d4eb1ff2ed9d59270f5d8c8965197f8059d1e88bff922b2db6` — exact match, at first read and at final re-check.
- Run-artifact mtimes, all strictly after the freeze time 2026-11-29T05:00:29Z (11/11 postdate):
  - `build/t016-book.sqlite` 2026-11-29T05:22:57Z; `t016/t016-results.json` 2026-11-29T05:28:07Z; `t016/issued-origins.json` 05:22:57Z; `t016/run.log` 05:22:57Z; `t016/tables.md` 05:28:07Z.
  - Checkpoints `t016/checkpoints/year-2020.json` … `year-2025.json`: 05:02:58Z, 05:04:12Z, 05:05:32Z, 05:06:58Z, 05:08:36Z, 05:10:16Z — all postdate.
- Arm B's fixtures/gate artifacts and Arm A's identity self-check predate the freeze, as the tasking states is legitimate (gate artifacts under the trial registration); they were not counted as run artifacts.

## Check 2 — SPEC FIDELITY (independent re-derivation): **PASS** (VERIFIED)

Method: the checker's own JSON parser over each fixture's slice file alone; per entry, return = Fraction(settled_num, settled_den) / spot_int − 1 in exact `Fraction` arithmetic; ascending sort; nearest-rank with rank = ceil(q·n), n = 252 → ranks 26 (q=0.10) and 227 (q=0.90) on every fixture; band lo/hi = origin spot × (1 + q). No import of `pit.worker_v2` for expectations; Arm B's `build_fixtures.py` not reused.

Three-way agreement — checker derivation vs `fixtures.json` expected vs frozen `worker_v2.py` executed output — **exact on all 6/6 fixtures** (lo_num/lo_den/hi_num/hi_den identical):

| Fixture | Horizon | Checker q10 / q90 returns | Band lo | Band hi |
|---|---|---|---|---|
| a-trending | 1 | −1/25 / 1/20 | 192000000/1 | 210000000/1 |
| c-flat | 1 | 0 / 0 | 150000000/1 | 150000000/1 |
| b-split-2024-06-28-h21 | 21 | −4727/89398 / 18665/59873 | 5230127670000/44699 | 9702584520000/59873 |
| b-split-2024-07-24-h21 | 21 | −5536/92669 / 18665/59873 | 9954945250000/92669 | 8972966500000/59873 |
| b-split-2021-08-23-h21 | 21 | −4422/60685 / 12479/57834 | 2470845908000/12137 | 7719664270000/28917 |
| b-split-2021-07-27-h5 | 5 | −1069/20433 / 2443/27975 | 75906880000/417 | 233707577600/1119 |

Each slice carried exactly 252 return entries, 0 gaps; slice spot matched the fixture's stated spot on 6/6. Executed `worker_v2` legs were all status `issued`, rule `pm-reference-v2-bandfix`.

## Check 3 — IDENTITY (full population): **PASS** (VERIFIED)

Method: checker's own read-only SQLite reads of both books (schemas read directly; `leg_json` / `score_json` parsed by the checker), pairing key (origin_session, horizon), tolerance exactly 0.0.

- Leg key sets: 4,524 keys in each book (1,508 origins × 3 horizons), sets identical; 4,524 leg pairs compared in full, of which 4,473 issued pairs.
- Non-band issue fields on issued pairs — status, target_session, bucket_counts, cell_counts, probability_units, p_up_units, p_up_count, lookback_hash: **0 mismatches in every field class** (also 0 mismatches on the status/target_session columns across all 4,524 pairs including skips).
- Score rows: 4,473 pairs compared; **RPS mismatches 0; Brier mismatches 0** (Brier compared as the exact stored string in `score_json`). Extras also compared, 0 mismatches: settled_num/settled_den, up, bucket_index, outcome_close_int, target_session.
- Bands (excluded from identity by design) differ on 4,473/4,473 issued legs — the band change took effect everywhere, and nowhere else.

This independently confirms Arm A's reported identity check (4,524 legs / 4,473 scores / 0 mismatches) — agreement between two independent computations, not a reuse of theirs.

## Check 4 — COVERAGE RECOMPUTE (horizon h5): **PASS** (VERIFIED)

Method / path (stated per tasking): bands taken from the T-016 book's stored issues (`leg.leg_json` band Fractions, h5 issued legs); proved closes read by the checker's own SQL directly from the sealed archive `build/phase2-archive/archive.sqlite` — `fact_version` close facts (1,760 closes) and the two split actions stored as `fact_version` field='action' rows (2021-07-20 ratio_micro 4,000,000; 2024-06-10 ratio_micro 10,000,000). Settlement per design §3 in exact Fractions: settled = target close × C(target)/C(origin). Coverage = lo ≤ settled ≤ hi; interval80 per protocol §7: (hi − lo) + 10·max(lo − settled, settled − hi, 0), summed in exact Fractions.

- Pooled h5: resolved **1,499**, covered **1,161**, coverage **0.7745163442294863** — exact match to `t016-results.json` (counts and rate).
- Mean interval80: checker exact-Fraction mean converted to float = **78587791.48213306** — float-equal to Arm A's stored value, exactly. (A naive float running-sum gives …305, 1 ulp lower; the exact-arithmetic mean is the one that matches as stored. Noted for the record; not a discrepancy.)
- Per-year h5 spot checks (both exact): **2021: 189/252 = 0.75**; **2024: 191/252 = 0.7579365079365079**. In fact all six per-year cells match Arm A exactly (2020: 185/249; 2022: 179/251; 2023: 216/250; 2025: 201/245).
- Cross-sanity: the checker's archive-derived settled closes match the T-016 book's score-row settled values on 1,499/1,499 h5 legs, and the covered flags on 1,499/1,499.
- Checker-side incident, disclosed: the first recompute attempt read split actions from the archive's (empty) `action` table instead of the `fact_version` action rows, producing a false mismatch confined to split years (2021 −4, 2024 −5 covered; 10 settled mismatches). The pattern localized the fault to the checker's own path; after correcting the source table the recompute matches exactly on every quantity. No audited artifact was implicated or touched.

## Check 5 — IMMUTABILITY + BOUNDARIES: **PASS** (VERIFIED)

- SHA-256 vs `t016/STATUS.md` baselines, all exact matches (checked at start and re-checked after the regression run):
  - `build/pit/worker.py` `10546d18fada90bd8df3bd7742ea7e5b481b09a45fc3fa1f6113a25067cb3b6f`
  - `build/phase3-book.sqlite` `517f2a1c0ffb44c4368fb72d96c65a6d6d43696034add93a043fc727861a65c1`
  - `PHASE-3-REPORT.md` `a7d49690d915e5c9b9943b4da3081e1d0b8c207d7e0819f6a6d35c25f521253a`
  - `EVALUATION-PROTOCOL.md` `e49bf0ce037890f60285499c89d2039aed7124873ac797a32f3949a0f47fd835`
  - (extra) `build/phase2-archive/archive.sqlite` `52d49339f0badbd67e7231cb6b90df66d6f79c7fd39543fdf259449cf86b3d48`
- Archive seal: verified via the task-sanctioned alternative route — the T-016 book's run manifest carries `archive_seal_manifest_hash = b5485a20ece327fd2f470c9ca25abd5160f1b93d9711d559f2b423b9fe483259` with `archive_seal_verified: true`, equal to the STATUS.md baseline seal; the archive's own `seal_manifest` table (checker's direct read) holds the same hash `b5485a20…483259`; and the archive DB hash above is unchanged from baseline. (`Archive.verify_manifest()` was not run against the original: its constructor executes DDL + commit and its path guard refuses locations outside the build root, so running it on the original would itself write to an audited artifact, contrary to the checker's read-only constraint. Arm A's run log line `seal_verified=True` with the same hash is REPORTED corroboration.)
- Live system untouched: **0 files** under `~/workspace/stocks-page` modified in the run window 2026-11-29T05:00:29Z–05:35Z (latest mtime anywhere in that tree: 2026-11-28T11:03:52Z, a `__pycache__` file, ~18 h before the run).
- No network/Databento in the run paths: grep over all `t016/*.py` sources and `build/pit/worker_v2.py` for `databento|urllib|requests|http.|socket|urlopen|network` (case-insensitive) — **no matches**.
- Regression suite re-run by the checker on the final tree (`python3 -m unittest discover -s tests` from `build/`): **109 tests ran, OK** — matching the v1 freeze state of 109/109 with `worker_v2.py` present.

---

## Findings

- No defects found in any audited artifact. No check required a disposition.
- Transparency notes (not defects): (1) the 1-ulp float running-sum vs exact-Fraction mean difference in Check 4 — Arm A's stored mean equals the exact-arithmetic value; (2) the checker's own first-pass Check 4 source-table error, corrected and re-run to exact agreement, documented above; (3) seal verification used the protocol-sanctioned manifest-hash route rather than a live `Archive.verify_manifest()` call on the original, for the read-only reason stated.

## Verdict summary

| Check | Verdict |
|---|---|
| 1 Freeze-before-run | PASS |
| 2 Spec fidelity | PASS |
| 3 Identity (full population) | PASS |
| 4 Coverage recompute (h5) | PASS |
| 5 Immutability + boundaries | PASS |

**Overall: SHIP.** The checker raises no block on the T-016 report or on the coordinator entering the §10 disposition from Arm A's reported numbers, whose h5 inputs this report independently verified.

— Independent checker arm, T-016. Report completed after Arm A's `t016-results.json` (generated 2026-11-29T05:28:07Z) and after the checker's own regression re-run (109/109 OK).
