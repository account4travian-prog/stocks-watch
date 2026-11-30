# T-016 Arm B status — spec-fidelity fixtures + gate

Arm B: fixtures derived from PIT-REPLAY-DESIGN.md §6 TEXT ALONE + slice fields.
worker_v2.py has NOT been read by Arm B (execution only, for the gate).

## Log

- 2026-11-28 ~22:53 CST — started. Read t016/STATUS.md (VERIFIED).
- §6 confirmed verbatim in PIT-REPLAY-DESIGN.md (VERIFIED, read this session):
  "The band uses nearest-rank empirical quantiles applied to current spot in
  its own units." + "Quantiles use the unrounded empirical weights and the
  first observed return whose cumulative weight reaches the requested
  probability." With equal weights 1/252: q10 rank = ceil(0.10*252) = 26,
  q90 rank = ceil(0.90*252) = 227 (1-based, ascending returns).
  Entry return = settled_num/settled_den / spot_int - 1 (VERIFIED against
  worker.py v1 `entry_return` + ReturnsTable.entry slice schema).
  Band: lo = spot*(1+q10), hi = spot*(1+q90), exact Fractions,
  spot = origin session close_int.
- v1 defect shape (VERIFIED in worker.py v1 `_forecast_leg`): band =
  nearest-rank quantiles of sorted settled price LEVELS, not spot*(1+r).
- Slice schema (VERIFIED on real slice 0022ae7d…, origin 2025-07-28):
  origin_session, spot{close_int}, targets per horizon, lookback per
  horizon with exactly 252 kind="return" entries
  {parent_origin, target_session, spot_int, settled_num, settled_den}.
- Slice scan (VERIFIED, all 1,508 slices): split-crossing candidates —
  2024 h21: origin 2024-06-28 (252 parents pre-split, 14 returns cross
  2024-06-10, spot post-split) and 2024-07-24 (242 pre / 10 post parents,
  21 crossing). 2021 h21: origin 2021-08-23 (248 pre / 4 post parents,
  21 crossing 2021-07-20). 2021 h5: origin 2021-07-27 (251 pre / 1 post,
  5 crossing).
- Fixtures: DONE (VERIFIED). t016/fixtures/fixtures.json (sha256
  aaeddb7cb99993128273541d1781ce1484c43ea5108d67080f78f5d004d8a2ba) +
  slice-trending.json + slice-flat.json; builder t016/build_fixtures.py.
  6 fixtures: a-trending, c-flat, b-split-2024-06-28-h21,
  b-split-2024-07-24-h21, b-split-2021-08-23-h21, b-split-2021-07-27-h5.
  Expected values in the return to the coordinator / fixtures.json.
- Gate: DONE — OVERALL PASS (VERIFIED, t016/gate-results.json via
  t016/run_gate.py). All 6 fixtures: v2 band == expected as exact
  Fractions; v2 runtime rule name "pm-reference-v2-bandfix".
  Discrimination (VERIFIED by executing v1): v1 FAILS a-trending
  (v1 band [110453600, 189365500] == Arm B's independently computed
  level-band exactly, != expected [192000000, 210000000]); v1 PASSES
  c-flat (definitions coincide), as designed.
  Independent re-derivation of b-split-2024-06-28-h21 by a separate code
  path reproduced the fixture fractions exactly.
  v1 immutability: worker.py sha256 still
  10546d18fada90bd8df3bd7742ea7e5b481b09a45fc3fa1f6113a25067cb3b6f
  (matches STATUS.md baseline).
- Hand-audit: NOT started (per tasking; awaits coordinator follow-up).
