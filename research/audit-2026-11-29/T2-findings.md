# T2 — Data Pipeline — Audit Findings (2026-11-29)

Worker arm T2, fine-tooth-comb audit, silent-degradation defect class.
Scope code: `~/workspace/stocks-page/` — `refresh_market.py`, `fetch_data.py`,
`publish.py`, and every fetcher/parser they use. Live payloads were captured
Sun 2026-11-29 (market closed; Fri Nov 27 closes are the latest data) and are
filed under `fixtures/` in this folder. Frozen protocol files, append-only
records, desk economics and the `/api/publish` contract were not touched.
`publish.py`'s contract is unchanged.

---

## 1. Coverage list — every fetcher/parser in scope, with verdict

| # | Component | Verdict |
|---|---|---|
| 1 | Nasdaq option-chain parser `_exp_move_core` / `parse_exp_move` / `parse_exp_move_detail` (NVDA + AVGO/CRM/MDB/MRVL/SNOW) | **DEFECTS — FIXED** — T2-F3 (unparseable group silently dropped → later expiry priced as nearest), T2-F4 (spot outside strike range → edge strike priced as ATM), T2-F5 (`"nan"`/`"inf"` quotes parsed as numbers → NaN straddle). Error-body status now checked (T2-F2 companion). Crossed-quote guard verified CORRECT live (T2-F8) |
| 2 | Nasdaq earnings-calendar parser `sweep_next_earnings` / `map_earnings_time` | **DEFECT — FIXED** — T2-F2 (HTTP-200 error body / wrong-day payload read as an empty calendar day and cached as a completed no-match for 20h). Time mapping itself PASS on live values (`time-pre-market`/`time-after-hours`/`time-not-supplied`) |
| 3 | Watchlist cache `load/save_watchlist_cache`, `get_next_earnings` (20h TTL) | PASS with fixes — aborted sweep writes no cache (pre-existing, test-covered); error-body poisoning closed by T2-F2. Non-atomic cache write and session-days-only scan noted as Lows (T2-F10) |
| 4 | Watchlist block assembly `collect_watchlist_block` (priceAsOf / earningsAsOf / impliedAsOf, block sourceObs) | **DEFECT — FIXED** — T2-F1 (block sourceObs was a fetch time, re-stamping Friday closes as fresh all weekend; VERIFIED in live /api/data). Per-entry quality degradation (ok/partial/unavailable) PASS |
| 5 | Yahoo chart parser `fetch_data.conv` (candles/hourly/history production path) | PASS after hardening — symbol assert, OHLCV validation, completeness guards all present; chart-error payload now raises a typed ValueError instead of a bare TypeError (T2-F6 companion). `fetch_data.main` regression/completeness guards PASS |
| 6 | Yahoo chart parser `refresh_market.conv_generic` + `fetch_symbol_rows` (tape/peers/snapshot/watchlist prices) | **DEFECT — FIXED** — T2-F6 (no symbol check: a payload for another ticker would be labelled as the requested symbol; chart-error payload crashed with TypeError) |
| 7 | `refresh_market.fetch_charts` (hourly + 10y history for the charts block) | **DEFECT — FIXED** — T2-F7 (no completeness guard: a truncated/range-limited Yahoo response would silently publish a shrunken chart; `fetch_data.main` had the guard, this path did not) |
| 8 | Implied-move computation (ATM straddle mid ÷ spot, `exp_move_bucket`) | PASS — method unchanged; nearest-expiry-only is the documented design. Guards around it fixed per #1. Wide-spread ATM quotes are not sanity-checked beyond crossed/missing — accepted residual, see T2-F8 note |
| 9 | Snapshot/tape/peers assembly `build_snapshot`, `chg_fields`, `collect_market_blocks` | PASS with notes — failures degrade to recorded `failures` + unavailable blocks; tape/peers partial-symbol loss is logged to stderr but the block still carries quality `"ok"` because the worker contract has no `partial` quality for market blocks (T2-F10, cross-team) |
| 10 | Forecast-meta builder `build_forecast_meta` / `load_forecast_meta` | **DEFECT — FIXED** — T2-F9 (a horizon leg missing `band80` raised KeyError, which `run()` did not catch — one malformed book edition would crash the whole refresh with a traceback instead of omitting forecastMeta) |
| 11 | Session/date handling: `session_close_epochs`, `latest_completed_session`, `is_session_open`, `detect_no_change`, `target_session_date` vs `us-equity-sessions.json` | PASS — verified against Thanksgiving (no Nov 26 session) and the Nov 27 early close (18:00Z) in tests and live; calendar covers 2026-01-02 → 2027-12-31 (502 closes), so the 130-day earnings scan window is fully covered |
| 12 | Staleness semantics: priceAsOf / earningsAsOf / impliedAsOf / block sourceObs | MIXED — block sourceObs fixed (T2-F1). priceAsOf is the daily bar's 09:30 ET open stamp while the price is that session's close: **T2-F11, needs-disclosure / cross-team recommendation** (fix requires T1 coordination). earningsAsOf = scan completion time and impliedAsOf = fetch time are honest as labelled (the calendar/chain sources carry no observation timestamp; the chain's `lastTrade` text and the calendar's `asOf` are date-only) |
| 13 | HTTP publish/verify seam `_curl_transport`, `http_post_ingest`, `http_get_data`, keep-rule verification in `run()` | PASS — transport failures, HTTP errors and verify mismatches all fail the run loudly with no publish; covered by NetworkFailureTests |
| 14 | `publish.py` — `publication()` book-consistency checks + `/api/publish` POST | PASS with one Low — T2-F10 (fan-point labels that don't map to a known horizon are silently skipped by the band check). Snapshot-price / scenario-probability / edition-label checks all raise loudly. Contract unchanged |
| 15 | Finnhub reads | NOT PRESENT in scope code — no Finnhub fetch/parse exists in `refresh_market.py`, `fetch_data.py` or `publish.py` (grep-verified, including the desk cron bodies). The only Finnhub reference in the pipeline's outputs is a text label on the page ("Finnhub via the watch", `src/page.html` — T1 surface) |
| 16 | Numbers formatted then re-parsed | PASS — the only string→number re-parse is Nasdaq's native string quotes via `_num` (comma-stripping; non-finite now rejected, T2-F5). Earnings `eps`/`marketCap` strings are never parsed by the sweep (only `symbol`/`time` are read). Yahoo values are native JSON numbers, validated finite in both converters |

---

## 2. Findings register

### T2-F1 — HIGH — FIXED — Watchlist block sourceObs was a fetch time: Friday closes re-stamped "fresh" on every weekend refresh
- **Evidence (live, this audit):** stored `/api/data` watchlist block `fresh.sourceObs = 1795994129` (Sun 2026-11-29 23:15 UTC) while every entry's `priceAsOf = 1795789800` (Fri Nov 27 14:30 UTC) — the block claimed an observation ~57 hours newer than any price it contains. `collect_watchlist_block` set block sourceObs to `max(priceAsOf, earningsAsOf, impliedAsOf)`; `impliedAsOf` is `int(now_ts)` (fetch time) and `earningsAsOf` is a scan time, so any refresh — even with zero new market data — produced a strictly newer block that the server's keep rule accepted, defeating the honest-age design every other block follows (snapshot/charts/tape/peers/expMove all use bar timestamps).
- **Root cause:** mixing source-observation times and fetch times into one `max()`.
- **Fix:** block sourceObs is now the max `priceAsOf` (fetch/scan times remain on their per-entry fields, where they are honest). Entries carrying any asOf always carry a priceAsOf (earnings/chain are fetched only after a successful price fetch), so the fallback is defensive only.
- **Regression test:** two pre-existing assertions that encoded the defect were corrected (`test_freshness` watchlist block/run tests now expect sourceObs = newest price bar ts, with the reason recorded in a comment).
- **Verification:** post-fix live refresh run: exit 0, `{"ok": true, "accepted": [], "kept": [..., "watchlist"], "verified": true, "note": "no-change"}` — the corrected block was correctly KEPT because the stored block still carries the old fetch-time sourceObs (1795994129). **Transition note:** the corrected watchlist block first lands with the Mon Nov 30 session bar (its price-based sourceObs, 1796115000, exceeds the stored fetch-time value). No numbers change; only the freshness stamp stops advancing on non-session days. **Needs-disclosure: the freshness label behaviour changes going forward (see §5).**

### T2-F2 — HIGH — FIXED — Earnings sweep read HTTP-200 error bodies and wrong-day payloads as empty calendar days, then cached the false no-match for 20h
- **Evidence:** `sweep_next_earnings` (pre-fix) did `rows = ((payload.data or {}).rows) or []` with no shape validation. A Nasdaq error body (`{"data": null, "status": {"rCode": 400, ...}}` — the shape both Nasdaq endpoints return, see fixtures' `status` fields) yields `[]` for every day, so the sweep "completed" with no match and `get_next_earnings` cached `{date: null}` for the 20h TTL — earnings silently vanished for up to 20h per symbol. A stale/wrong-day payload (Nasdaq serving a neighbouring day's calendar) was likewise accepted at face value. The live payload carries `data.asOf` ("Fri, Nov 27, 2026") and `status.rCode`, both ignored pre-fix.
- **Fix:** new `earnings_rows(payload, day_str)` validator used by the sweep: non-dict payload, missing `data` object, `rCode != 200`, a `rows` field that is neither list nor null, an unparseable `asOf`, or an `asOf` date ≠ the requested day all raise `ValueError` → the sweep aborts → no cache write, `earningsAsOf` None (the pre-existing abort semantics). A legitimately empty day is rCode 200 with `rows: null` — probed live for 2026-12-25 (Christmas) and preserved as `[]`.
- **Regression tests:** `test_pipeline_shapes.EarningsShapeTests` (error body aborts + no cache write; wrong-day asOf raises; rows-null empty day accepted; rows-of-wrong-type raises) + live-fixture validation of all five captured calendars.

### T2-F3 — HIGH — FIXED — Chain parser silently dropped an expiry group whose header date format drifted, and priced a LATER expiry as the expected move
- **Evidence:** pre-fix `_exp_move_core` skipped any group whose expiry string failed `"%B %d, %Y"` / `"%b %d, %Y"` / ISO parsing (`continue`). Reproduction against the transcribed pre-fix logic: a payload whose nearest header reads `"12/04/2026"` (a plausible format drift of the same class as the type specimen) with a valid Dec 11 group returned **('1M', 12.0%, 2026-12-11)** — a number published with no error, for the wrong expiry. This is the type-specimen pattern one step removed: the earlier fix stopped rows being dropped; groups could still be.
- **Fix:** an unparseable group expiry now fails the whole chain (returns None → expMove/watchlist implied badged unavailable). Additionally, strike rows whose own `expiryDate` parses to a different date than their open group (rows merged into the wrong group) fail the chain instead of being silently merged.
- **Regression tests:** `test_pipeline_shapes.ChainShapeTests.test_unparseable_group_date_fails_loud_not_later_expiry`, `test_rows_merged_into_wrong_group_fail_loud`.

### T2-F4 — MEDIUM — FIXED — Spot outside the chain group's strike range priced the edge strike as "ATM"
- **Evidence:** pre-fix code took `min(chain_rows, key=|strike − spot|)` unconditionally. With the `limit=400` truncation (live: MDB totalRecord 468 vs 400 rows returned; MRVL 413 vs 400), a group cut before its ATM strikes — or a spot that gapped beyond the listed range — would price a far edge strike as the ATM straddle. Reproduction (pre-fix logic): spot 320 against strikes {90, 95} returned **('1W', 1.78%)** instead of unusable.
- **Fix:** the chosen group's strikes must bracket the spot (`min ≤ spot ≤ max`), else the chain is unusable (None).
- **Regression test:** `test_spot_outside_strike_range_is_unusable`. Live chains for all six symbols bracket their spots and parse (or fail for the verified crossed-quote reason, T2-F8).

### T2-F5 — MEDIUM — FIXED — `"nan"`/`"inf"` quote strings parsed as numbers and poisoned the straddle
- **Evidence:** `_num("nan")` returned `float('nan')` (it is a valid float literal). NaN bid/ask pass every guard (all NaN comparisons are false, so `bid > ask` and `bid <= 0` never fire), producing `pct = nan` (reproduced against pre-fix logic). Downstream, `http_post_ingest` serializes with `allow_nan=False`, so the run would have died with an unhandled ValueError mid-publish; in the watchlist path the NaN would sit in the block until the same crash.
- **Fix:** `_num` returns None for non-finite results (placeholder semantics, same as `"--"`).
- **Regression tests:** `test_nan_quote_is_placeholder_not_a_price` (chain-level and `_num`-level).

### T2-F6 — MEDIUM — FIXED — `conv_generic` never verified the payload's symbol; Yahoo error payloads crashed with a bare TypeError
- **Evidence:** `fetch_data.conv` asserts `meta.symbol == "NVDA"`, but its sibling `conv_generic` — used for every tape/peer/snapshot/watchlist price — had no symbol check at all: a Yahoo payload for a different ticker (wrong-symbol response, redirect, symbol remap) would be published under the requested symbol's label. And the live error shape (`{"chart": {"result": null, "error": {"code": "Not Found", ...}}}`, captured in `fixtures/yahoo-chart-INVALID.json`) made both converters raise `TypeError: 'NoneType' object is not subscriptable` — loud, but untyped and indistinguishable in logs from a code bug.
- **Fix:** `conv_generic(d, symbol=...)` raises `ValueError` on a chart `error`, a missing/empty `result`, or a `meta.symbol` mismatch; `fetch_data.conv` raises the same typed error for error/missing-result payloads (its NVDA assert is unchanged).
- **Regression tests:** `test_pipeline_shapes.YahooShapeTests` (mismatch rejected, match accepted, error payload rejected by both converters).

### T2-F7 — MEDIUM — FIXED — `fetch_charts` had none of `fetch_data.main`'s completeness guards
- **Evidence:** the file-writing path refuses a history under 2,000 bars / 9 years and an hourly feed under 5 distinct days; the hourly refresh path (`fetch_charts`) published whatever `conv` returned — a truncated or range-limited Yahoo response would silently shrink the published 10-year chart and 5-session hourly chart, with sourceObs (last bar) unchanged if the truncation cut the middle/old end.
- **Fix:** identical guards in `fetch_charts`; failure is critical (nothing published), matching `collect_market_blocks` semantics.
- **Regression test:** `test_fetch_charts_rejects_truncated_history`. Consequence for the existing suite: run-level stubs in `test_freshness` that served 3-bar payloads for every URL were made URL-realistic (`realistic_chart` helper: full 3,400-bar history for `range=10y`, 6-day hourly for `interval=60m`); no assertion changed.

### T2-F8 — INFORMATIONAL — VERIFIED CORRECT LIVE — Weekend crossed ATM quotes make NVDA/AVGO implied moves unavailable; this is the guard working, not a defect
- **Evidence (live fixtures, Sun 2026-11-29):** NVDA ATM (strike 150) call is bid 3.45 / ask 3.35 — crossed; AVGO ATM put (strike 312.50) is bid 5.95 / ask 5.65 — crossed. `parse_exp_move` therefore returns None for both, the stored expMove block is `quality: "unavailable"`, and AVGO's watchlist entry is `partial` with `impliedMove: null` — all read back from live `/api/data` this audit. CRM/MDB/MRVL/SNOW parse normally (Dec 4 expiry, 1W bucket; MDB 16.55% at its own fixture). The alternative — pricing a crossed straddle — would publish a fabricated number; the fail-to-unavailable behaviour is the honest one and was left exactly as designed. Note the desk-side chain handling differs by design (D-2 prices crossed legs at mid in the executor); the two are separate contracts and were not harmonised.

### T2-F9 — MEDIUM — FIXED — One malformed forecast-book edition crashed the entire refresh
- **Evidence:** `build_forecast_meta` indexed `leg["band80"]` directly; a horizon leg without `band80` raises `KeyError`, and `run()`'s forecast-book handler caught only `(OSError, sqlite3.Error, ValueError)` — so one bad edition would take down the whole hourly refresh with a traceback, instead of forecastMeta being omitted as the handler intends.
- **Fix:** legs whose `band80` is missing/not a list are omitted from that edition's meta; `run()` also catches `KeyError`/`TypeError` around `load_forecast_meta`.
- **Regression test:** `test_pipeline_shapes.ForecastMetaShapeTests.test_leg_without_band80_is_omitted_not_a_crash`.

### T2-F10 — LOW — recommendations, not fixed
- **publish.py fan check skips unrecognised labels:** `publication()` maps fan point labels `{"1 day", "1 week", "1 month", "To earnings"}` and silently skips any other label, so a renamed label would bypass the registered-band check instead of failing. Recommend raising on an unmapped label in the brief path (left unchanged: the fan payload's producers are outside T2 scope and a new label could be legitimate).
- **Tape/peers partial loss is not reader-badged:** when a tape/peer symbol fails, the block is published with the remaining symbols and quality `"ok"` (the failure is printed to stderr and recorded in `failures`). The worker contract (`QUALITY_VALUES = ok/stale/unavailable`) has no `partial` for market blocks, so badging needs a T1 contract change; recommend it there.
- **Watchlist cache write is non-atomic** (`write_text`): a crash mid-write corrupts the cache; the loader tolerates it (falls back to `{}` and rescans), so impact is one rescan — recommend tmp-file + rename if the file is ever touched again.
- **Earnings scan only queries session days** (from the calendar): an earnings date falling on a non-session day would never be queried. Earnings dates are session days in practice and the calendar is verified through 2027; left as designed, noted for the record.
- **Chain `limit=400` truncation is not surfaced:** MDB (468) and MRVL (413) totalRecords exceed the 400 rows returned. Only the nearest group is consumed and T2-F4 now guards its completeness around the spot, so correctness holds; if a future use consumes later groups, the truncation must be handled first.

### T2-F11 — MEDIUM — NEEDS-DISCLOSURE / cross-team recommendation — priceAsOf (and the bar-based sourceObs values) are the session's 09:30 ET open stamp, not the close observation time
- **Evidence:** Yahoo daily bars are stamped at the 09:30 ET open; the price carried is the session's close (or latest intraday price). Live: NVDA's Fri Nov 27 bar ts is 1795789800 (14:30 UTC = 09:30 ET) while Yahoo's own `meta.regularMarketTime` for that session is 1795802400 (18:00 UTC = the 13:00 ET early close) — a 3.5-hour understatement on an early-close day, 6.5 hours on a regular day. The page renders this as "as of Fri, Nov 27, 9:30 AM ET" for a closing price. Date-level staleness logic is unaffected (all consumers compare ET dates), and no price number is wrong — the mislabel is in the timestamp semantics only, which is precisely this audit's defect class.
- **Why not fixed here:** the honest observation time exists (`meta.regularMarketTime`) but plumbing it through changes published sourceObs/priceAsOf values and interacts with the worker's keep rule and the page's freshness rendering (T1 surface). **Recommendation to coordinator/T1:** thread `regularMarketTime` from the Yahoo payload through `conv`/`conv_generic` as the last bar's observation time for snapshot/tape/peers/watchlist priceAsOf and block sourceObs. Flagged needs-disclosure because the correction changes timestamps Jordan has already been shown; numbers (prices, changes, moves) do not change.

---

## 3. Fixture inventory (`fixtures/` in this folder, captured Sun 2026-11-29 ~17:29–17:35 CST)

| File | Shape captured |
|---|---|
| `nasdaq-chain-{NVDA,AVGO,CRM,MDB,MRVL,SNOW}.json` | Real delayed chain payloads: header rows with full-date `expirygroup` + strike-less quotes, option rows with short `expiryDate` ("Dec 4"), `"--"` placeholders, `status.rCode 200`, `data.totalRecord` (MDB 468 / MRVL 413 vs 400 rows — limit truncation), `data.lastTrade` text. NVDA/AVGO ATM quotes crossed (weekend) |
| `nasdaq-earnings-2026-11-27.json`, `-11-30`, `-12-01`, `-12-02` | Real calendar payloads: `data.asOf` ("Fri, Nov 27, 2026"), `data.rows` with `time` ∈ {`time-pre-market`, `time-after-hours`, `time-not-supplied`}, string money fields |
| `nasdaq-earnings-2026-12-25.json` | Legitimately empty day: rCode 200, `rows: null` (Christmas) |
| `yahoo-chart-NVDA-5d-1d.json`, `yahoo-chart-GSPC-5d-1d.json` | Real chart payloads incl. `meta.symbol`, `meta.regularMarketTime` (1795802400 = Nov 27 early close) vs bar timestamps (09:30 ET stamps) |
| `yahoo-chart-NVDA-1mo-60m.json` | Real hourly payload (152 bars) |
| `yahoo-chart-INVALID.json` | Real error payload (HTTP 404): `{"chart": {"result": null, "error": {"code": "Not Found", ...}}}` |

Shape tests in `~/workspace/stocks-page/test_pipeline_shapes.py` load these
fixtures (skipping if absent) and pin: live chain parse results per symbol,
the crossed-quote evidence for NVDA, limit-400 truncation for MDB/MRVL,
earnings validation for all five calendars, and the NVDA fixture's final
close (150.49).

## 4. Test state before / after

| Suite | Before | After |
|---|---|---|
| `test_freshness` (stocks-page) | 34 tests OK | 34 tests OK (2 assertions corrected where they encoded T2-F1; chart stubs made URL-realistic for T2-F7 — no other assertion changed) |
| `test_pipeline_shapes` (stocks-page, NEW) | — | 17 tests OK (chain/earnings/Yahoo/forecast shape regressions + live-fixture pins) |
| `test_build_freshness` (stocks-page) | not run at baseline | 3 tests OK (dist untouched by this arm) |
| `test_watch` (stocks-page copy) | import error at baseline (`check_form` module not found — its `03-Paper-Trading`/`04-Research` sys.path entries do not exist in this tree) | T3 arm reports fixing the import baseline (their T3-F5); T2 did not rely on it. `publish.publication` smoke-tested directly by this arm (no-book passthrough OK) |
| `test_desk_executor` (website) | 35 tests, 1 pre-existing failure (forecast rows 18 != 12, fixture drift — see T3-findings §6) | 40 tests (5 new C-3/C-4 regressions), same single pre-existing failure |
| Live refresh (`refresh_market.py`, post-fix) | — | exit 0, verified, no-change (see T2-F1 transition note) |

Regression validity: the T2-F3/F4/F5 reproductions were run against the
pre-fix logic transcribed verbatim from the original file read at audit
start — old code returned (1M, 12.0%) / (1W, 1.78%) / pct=NaN where the
fixed code returns None (unavailable).

**Files changed by T2:** `~/workspace/stocks-page/refresh_market.py`,
`~/workspace/stocks-page/fetch_data.py`, `~/workspace/stocks-page/test_freshness.py`
(stub realism + 2 corrected assertions), `~/workspace/stocks-page/test_pipeline_shapes.py`
(new), `hidden_files/desk-tools/website/desk_executor.py` + `test_desk_executor.py`
(C-3/C-4, see T3-findings §7 addendum), fixtures above. Frozen protocols and
append-only records untouched.

## 5. Needs-disclosure summary
- **T2-F1:** watchlist freshness stamps stop advancing on non-session days (label correction only; first corrected block lands with the Nov 30 session bar). No published price/move numbers change.
- **T2-F11:** priceAsOf/sourceObs timestamps are 09:30 ET open stamps for closing prices — disclosed, not yet corrected (needs T1 coordination; Yahoo `regularMarketTime` is the correct source).
- **C-3 (in T3-findings §7):** the Dec 2/3 H2H closes are now mechanically possible; the desk cron's packet contract items (a)–(c) must be confirmed before the Dec 2 run or the closes will record loud close-blocked exceptions and slip.

---

## Checker verdict (T2)

Independent checker arm (did not do the work). Every claim below was
re-derived: live `/api/data` fetched by the checker, pipeline functions
imported and probed with checker-built payloads (not only the worker's
tests), all three suites re-run, frozen-file hash recomputed.

- **T2-F1 — CONFIRMED (one number in the transition note is wrong).**
  Live fetch by checker: stored watchlist `fresh.sourceObs = 1795994129`
  (Sun 2026-11-29 18:15 EST) while all five entries carry
  `priceAsOf = 1795789800` (Fri 2026-11-27 09:30 EST) — a 56.8h gap,
  matching the finding. Code read: `collect_watchlist_block` now sets
  `block_obs = max(price_as_ofs)` with fetch/scan times kept per-entry
  only. Numbers unchanged: the stored block is still the pre-fix block
  (it was KEPT, never republished), and its values match the fixtures —
  NVDA snapshot price 150.49 = fixture final close; MDB implied 16.55%
  (Dec 4, 1W); AVGO 312.34 / partial / implied null. **Correction to the
  findings' transition note:** the Nov 30 session bar's priceAsOf will
  be 1796049000 (Mon Nov 30 09:30 EST), not 1796115000 (which is Tue
  Dec 1 03:50 EST). The conclusion still holds — 1796049000 > the stored
  1795994129, so the corrected block does land with the Nov 30 bar —
  but the printed timestamp is not derivable and should be corrected
  in the record.
- **T2-F2 — CONFIRMED.** `earnings_rows()` read in code and probed
  directly: error body (`rCode 400`, `data: null`) raises ValueError;
  wrong-day `asOf` (Nov 27 payload for a Nov 30 request) raises
  ValueError; `rows` of wrong type raises ValueError; legit empty day
  (`rCode 200`, `rows: null`, matching `asOf`) returns `[]`.
  End-to-end via `get_next_earnings` with checker fetch stubs: error
  body → (None, None, None) with cache still `{}` (no cache write);
  wrong-day → same, cache `{}`; all-empty legitimate sweep → completed
  no-match cached as `{date: null}` with `earningsAsOf` set. Exactly
  the claimed semantics.
- **T2-F3 — CONFIRMED.** Code read: an unparseable group expiry returns
  None for the whole chain (no silent `continue`), and strike rows
  whose own expiry parses to a different date than their group also
  fail the chain. Checker-built drift case: valid Dec 4 group whose
  header reads `"12/04/2026"` plus a valid Dec 11 group priced at 12%
  → `parse_exp_move_detail` returned (None, None), i.e. unavailable,
  NOT the later expiry. Baseline control with the proper
  `"December 4, 2026"` header returned (1W, 10.0%, 2026-12-04) as
  constructed. Suites re-run by checker: `test_pipeline_shapes`
  17 OK, `test_freshness` 34 OK, `test_build_freshness` 3 OK.
- **T2-F4 — CONFIRMED.** Checker probe: spot 320 against strikes
  {90, 95} → None (unusable); control spot 92.5 inside the same range
  → priced (1W, 10.81%). Code: `min(strikes) <= spot <= max(strikes)`
  required before the nearest-strike pick.
- **T2-F5 — CONFIRMED.** `_num` probed directly: `"nan"`, `"inf"`,
  `"-inf"`, `"NaN"`, `"Infinity"` all → None; `"--"` → None;
  `"1,234.5"` → 1234.5. Chain-level probe with ATM call bid `"nan"`
  (and each non-finite variant) → chain unusable (None), no NaN pct.
  Code: non-finite results rejected via `math.isfinite`.
- **T2-F11 — CONFIRMED (factual claim).** From the captured fixture
  `yahoo-chart-NVDA-5d-1d.json`, re-read by the checker: last daily bar
  timestamp 1795789800 = Fri Nov 27 09:30 EST (open stamp) with close
  150.49, while `meta.regularMarketTime` = 1795802400 = 13:00 EST
  (that day's early close) — a 3.5h understatement, exactly as stated.
  Needs-disclosure / not-fixed disposition is appropriate for T2 scope.
- **publish.py contract — CONFIRMED unchanged.** Read in full by the
  checker: `publication()` book-consistency checks and the
  `/api/publish` POST (Bearer token from `~/.config/stocks-publish-token`,
  `allow_nan=False`, exit 0 iff `ok:true`) are the pre-existing
  contract; the file's mtime (2026-11-25) predates the audit, while
  the T2-touched files carry 2026-11-29 mtimes.
- **Frozen files — CONFIRMED untouched.**
  `hidden_files/head-to-head-earnings-test.md` sha256 recomputed by
  the checker:
  `4907d051cc23a50c5e1b49a2d8fef74c05e83d467e3497f5b7f42069f28ecb30`
  — exact match to the required value.
- **Findings not independently re-verified by this checker** (outside
  the assigned verification list; no evidence against them): T2-F6,
  F7, F8, F9, F10. The suites that cover F6/F7/F9 regressions were
  re-run green above, but the checker did not build separate probes
  for them.

**Overall: SHIP** — with one record correction required (not a code
blocker): fix the T2-F1 transition-note timestamp 1796115000 →
1796049000 in §2/T2-F1. All assigned defect claims (F1–F5, F11) were
reproduced or re-derived independently and hold; no refutation of any
fix was found.

## Coordinator erratum (2026-11-29)
The T2 checker refuted one number in T2-F1's transition note: the corrected watchlist block's expected price-based sourceObs was printed as 1796115000 (Tue Dec 1 03:50 EST). The Nov 30 session bar's priceAsOf will be 1796049000 (Mon Nov 30 09:30 EST), which still exceeds the stored 1795994129 — the conclusion (first corrected block lands with the Nov 30 session) is unchanged; only the printed timestamp was wrong. Recorded here rather than editing the worker's text.
