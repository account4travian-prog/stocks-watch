# Phase 1 Delta Check — PIT Replay

**Delta checker (independent re-check), 2026-11-28.** Charter: confirm or
refute discharge of checker findings F1–F4 plus the residual calendar
`fact_id` leak against the CURRENT code, confirm the leaky variants still
fail, and hand-verify one single-origin receipt. No file in `pit/` was
edited. Probes: new suite `tests/test_delta_check.py` (delta-specific
instruments, keys, sequences and prices; the receipt recomputation uses
local arithmetic only, no `pit.scoring` / `pit.worker` helpers).

## Suite counts

| Suite | Result |
|---|---|
| Checker suite, unedited (`python3 -m unittest tests.test_controls`) | **24 ran, 24 PASS, 0 FAIL, 0 ERROR** (69.0 s) — expected 24/24 met |
| Delta probes (`python3 -m unittest tests.test_delta_check`) | **5 ran, 5 PASS** (21.1 s) |

Leaky variants (inside `tests.test_controls`, observed from its output):
all three variant tests PASS, which in this suite's structure means the
variant assertions hold — each variant still fails as intended:

- `test_variant_effective_gate_fails` — ok (effective-time gate still leaks the canary early, caught by assertion)
- `test_variant_inclusive_gate_fails` — ok (inclusive `<=` gate still admits the canary at equality, caught; the slice-level half of `test_slice_level_boundary_real_and_variant` also still shows the revised spot 777_000000 under the variant)
- `test_variant_early_supersession_fails` — ok (latest-regardless-of-eligibility supersession still changes sampled forecasts, caught)

## Per-finding verdicts

### F1 — DISCHARGED

Delta probe `TestDeltaF1` (instrument `INST-DELTA-001`, key `2025-05-12`,
`source_seq=9`, values $111.00 vs $222.00, revision keys
`delta-seq9-a`/`delta-seq9-b`): ingested in both orders AB and BA through
`Archive`. In both orders `visible_facts` returns **no fact for the key**
(excluded, no winner), `fact_history` returns both versions with
`quarantined=true` and `conflict`/`same_sequence_conflict` flags set, and
a `gap` row with reason `ambiguous same-sequence conflict` exists. The
ingest-order coin flip is gone.

### F2 — DISCHARGED

Delta probe `TestDeltaF2`: `ingest_fact` for trade `T-DELTA-9` with
`supersedes_id=424242` (nonexistent). It raises exactly
`pit.archive.UnknownSupersedesError` (verified separately:
MRO `UnknownSupersedesError → MissingParentError → DependencyError →
ArchiveError`; `isinstance(..., sqlite3.Error)` is **False**, so it is
not a raw `sqlite3.IntegrityError`). A gap row with reason
`missing companion: orphaned correction` is recorded, `fact_version`
count is 0 (no partial row), and `fact_history` for the key is empty.

### F3 (slice + seal) — DISCHARGED

Delta probe `TestDeltaF3` (instrument `INST-DELTA-003`, 30 sessions from
2025-01-06, visible 2:1 split action at session 15, closure notice for
2025-03-03): identical content ingested forward vs fully reversed
(source_seq/revision travel with each fact). Non-vacuous guard: the two
archives assign different surrogate `fact_id`s to the same close. Across
orders, all equal: seal `manifest_hash`, all three sampled `slice_id`s,
all three `issue_hash`es, and the book `state_hash`. Slice bytes contain
no `fact_id` key anywhere (recursive walk) and the split action is
present, identified by its content-derived `action_id`.

### Residual calendar leak — DISCHARGED

Same probe: `Calendar.from_archive` at a cutoff after the notice —
`Calendar.notices` canonical JSON bytes are byte-identical across ingest
orders, contain the closure notice for 2025-03-03, and a recursive key
walk finds no `fact_id` in either order's notices (notices carry the
stable content-derived `notice_id` instead). This closes the leak at its
source in `pit/calendar.py`, not only at the clock's downstream strip.

### F4 — DISCHARGED

Delta probe `TestDeltaF4` (instrument `INST-DELTA-004`, Jan 9 2025
closure fixture, stray print $999.00 — a delta-specific price):

- Scenario A: pre-notice origin 2024-12-09, horizon 21, committed target
  2025-01-09. After ingesting the stray Jan 9 print and resolving, the
  score count for that leg is **0**; the stray appears in
  `book.stray_observations("run-1")` with `stamped_session=2025-01-09`,
  `status=stray` (and `unresolved_observations` returns the same rows).
- Scenario B: post-notice origin 2025-01-08, horizon 1, committed target
  is the amended **2025-01-10**. The Jan 9 stray does not score it
  (score count 0 after first resolve); after the Jan 10 print is
  ingested, resolve produces exactly one new h1 score with
  `target_session=2025-01-10` and `outcome_close_int` equal to the Jan 10
  fixture close; the Jan 9 stray is in the bookkeeping.

## Single-origin receipt — hand-verified

Assembled system run (delta probe `TestDeltaReceipt`): instrument
`INST-DELTA-RCP`, 30 sessions from 2025-01-06, lookback 5, horizons
(1, 5), origins 2025-02-05 / 2025-02-06 / 2025-02-07, resolved from the
archive. Picked origin **2025-02-05**, horizon **1** (target
2025-02-06). Receipt produced by `pit/receipt.py::explain()`; capture in
`delta_receipt_capture.json`.

Full receipt text:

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

Independent recomputation (delta harness, from the raw stored book rows
only — issue_json spot, leg_json probability units / p_up units / band,
score row settled_num/settled_den — with local Decimal/Fraction
arithmetic, no worker helpers):

- Inputs: spot = 95,100,000 micro-USD; settled = 93,500,000/1 micro-USD
  (no split between origin and target, so settled = outcome close);
  probs = [0, 0, 0.6, 0.4, 0]; p_up = 0.4; band = [93,600,000, 96,800,000].
- Bucket: return = 93.5/95.1 − 1 ≈ −1.682%, between the −2% and +2%
  cuts → **Base, index 2**. Cross-multiplied-threshold + bisect_right
  computation agrees.
- RPS: cumulatives 0, 0, 0.6, 1.0 vs indicators 0, 0, 1, 1 →
  (0 + 0 + 0.16 + 0)/4 = **0.04**.
- Brier: up = 0 (93.5 < 95.1); (0.4 − 0)² = **0.16**.
- interval80: width 3,200,000 + 10 × distance below band
  (93,600,000 − 93,500,000 = 100,000) = 3,200,000 + 1,000,000 =
  **4,200,000.0**; covered = **False**.

Comparison: hand values match the stored score row **exactly**
(bucket_index 2, bucket Base, up 0, RPS 0.04, Brier "0.16",
interval80 4200000.0, covered False) and match the receipt text at its
printed precision (`RPS=0.040000`, `Brier=0.16`,
`interval80=4200000.0000`, `realized bucket Base`, `covered=False`).
The receipt's own stored-vs-recomputed lines for bucket counts, P(up)
and the slice hash also all report match/True.

## Final verdict

**SHIP — Phase 1 exit.**

— Delta checker, 2026-11-28

Reason: every original finding is discharged against the current code
under independent probes with fresh fixtures (F1 key excluded in both
ingest orders with quarantine + gap; F2 typed
`UnknownSupersedesError` with gap and no partial row; F3 manifest,
slice, issue and state hashes all ingest-order-invariant with a visible
split and a closure notice, and `Calendar.notices` byte-identical and
`fact_id`-free; F4 stray print never scores, amended target's print
does, stray is bookkeeping-visible). The checker's own suite passes
24/24 unedited with all three leaky variants still failing as intended,
and one resolved origin's receipt was reproduced by hand from raw
stored rows with exact agreement.
