# T-016 Checker — status

Checker arm (independent, DO-NOT-SHIP authority). Status vocabulary: VERIFIED / REPORTED / UNKNOWN.

## FINAL — all checks complete (VERIFIED)

- Check 1 FREEZE-BEFORE-RUN: **PASS** — protocol body SHA-256 recomputed = a2dc8d1729257c07428c427d6807ec55455a4aeaf5eec7615e19d0c6506e9b61 (exact); worker_v2.py = 4cb582a8cb31e7d4eb1ff2ed9d59270f5d8c8965197f8059d1e88bff922b2db6 (exact); all 11 run artifacts (book, results, issued-origins, run.log, tables.md, 6 checkpoints) postdate freeze 2026-11-29T05:00:29Z.
- Check 2 SPEC FIDELITY: **PASS** — checker independent Fraction re-derivation vs fixtures.json vs executed worker_v2: exact agreement 6/6 fixtures.
- Check 3 IDENTITY: **PASS** — 4,524 leg pairs (4,473 issued), 0 mismatches on all §7 non-band fields; 4,473 score pairs, RPS 0 mismatches, Brier (stored string) 0 mismatches, tolerance 0.0. Bands differ on 4,473/4,473 issued legs.
- Check 4 COVERAGE (h5): **PASS** — pooled 1161/1499, coverage 0.7745163442294863 exact; mean interval80 78587791.48213306 float-equal as stored (exact-Fraction mean); per-year spot checks 2021 (189/252) and 2024 (191/252) exact, all six years match. Path: t016 book bands + checker's own SQL read of sealed archive fact_version closes/actions. (First attempt's checker-side action-table error corrected; documented in report.)
- Check 5 IMMUTABILITY + BOUNDARIES: **PASS** — all 4 baseline hashes (+ archive DB) exact; seal b5485a20…483259 confirmed via t016 book run manifest + archive seal_manifest row; 0 stocks-page files modified in run window; grep for Databento/network in t016 + worker_v2 sources: no matches; regression suite re-run by checker: 109 tests, OK.

## Overall verdict: **SHIP** — full report: `t016/checker/checker-report.md`
