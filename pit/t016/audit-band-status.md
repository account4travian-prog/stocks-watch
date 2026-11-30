# T-016 Hand-Ledger Audit (Band-Only, Blind) — Auditor Filing Status

Protocol: EVALUATION-PROTOCOL-V2 §13 (and §3), PIT-REPLAY-DESIGN.md §6 band text.

## Filing (before any comparison)

- Recomputation file: `t016/audit-band-recomputation.json`
- SHA-256: `7bde00323e587c0e380ca1bd76c00c3875dd71ca9aac5a4f9fa31bb8190212e1`
- Filed at: 2026-11-28 23:36:13 CST (2026-11-29T05:36:13Z)
- Status: FILED — auditor stops here. No comparison against the T-016 book was run by the auditor; the checker arm runs the comparison after this filing.

## Sample and method

- Sample: exactly the Phase 3 audit's 24 origins from `phase3/audit-sample.json` (9 exception-class + 12 ordinary per-year draws + 3 pooled draws) — VERIFIED against the file read this session.
- Slice location: all 24 origins located via `phase3/audit-slice-index.json` → `phase3/audit-slices/<origin>.json`. Every slice file's SHA-256 (computed from its bytes) matched the `slice_id` recorded in the index — VERIFIED for 24/24. Each slice's `origin_session` field also matched its sampled origin.
- Recomputation: auditor's own code (no `pit.worker` / `pit.worker_v2` import), exact `Fraction` arithmetic. Per origin, per horizon (1, 5, 21):
  - gap entry in the horizon's lookback → skip with the gap's typed reason;
  - fewer than 252 return entries → skip `no_vintage`;
  - no target session → skip `pending_target`;
  - else issued: last 252 return entries, each return = `Fraction(settled_num, settled_den) / spot_int − 1` (entry's own `spot_int`), sorted ascending; `q_lo` at rank 26, `q_hi` at rank 227 (nearest-rank, ceil(0.10·252) / ceil(0.90·252)); band `lo = spot × (1 + q_lo)`, `hi = spot × (1 + q_hi)` with `spot` = the slice's `spot.close_int`; serialized as normalized `lo_num/lo_den/hi_num/hi_den`.

## Counts

- Origins recomputed: 24 / 24
- Legs total: 72 (24 origins × 3 horizons)
- Issued legs: 67 (h1: 24, h5: 22, h21: 21)
- Skipped legs: 5 — `no_vintage`: 2 (2020-01-02, h5 with 248 returns and h21 with 232 returns); `pending_target`: 3 (2025-12-30 h5 and h21; 2025-12-15 h21)
- Gap skips: 0 — no slice in the sample contains a gap entry in any horizon's lookback (all lookback entries are `kind: "return"`; top-level `gaps` lists are empty).

## Origin problems / ambiguities

- None. Every origin's slice was located, hash-verified against the index, and the rule text applied without ambiguity to every leg.
- Note (not an ambiguity in outcome): the skip-precedence order (gap → `no_vintage` → `pending_target`, as specified in the tasking) never had to break a tie — no leg in the sample satisfied more than one skip condition.

## Blindness statement

Blindness HELD. The auditor did not open, read, query, or glob-inspect the contents of `build/t016-book.sqlite`, `t016/t016-results.json`, `t016/tables.md`, `build/phase3-book.sqlite`, `phase3/phase3-results.json`, or any score row or T-016 result artifact at any time before this filing. (A directory listing of `t016/` was taken to confirm the output directory exists; filenames only, no contents.) Inputs used were only: the 24 origins' slice files, `phase3/audit-sample.json`, `phase3/audit-slice-index.json`, EVALUATION-PROTOCOL-V2.md (§13, §3), and PIT-REPLAY-DESIGN.md §6.
