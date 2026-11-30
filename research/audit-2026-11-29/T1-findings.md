# T1 — Site & Worker audit (fine-tooth comb, 2026-11-29)

Scope: `~/workspace/stocks-page` — `src/worker.js`, `src/page.html`, `build.py`, `deploy.sh`,
POST /api/ingest + POST /api/publish validation, freshness/badge logic, the 2026-11-29
watchlist surface (MDB/CRM/MRVL/SNOW/AVGO), and all displayed NVDA values, checked field by
field against live `https://stocks.wardenlog.org/api/data` (fetched 2026-11-29 ~17:30 CT and
again after deploy). Defect class hunted: silent degradation — data dropped, misread, or
mislabeled without an error when a payload shape/format/assumption drifts.

Frozen files untouched. No formulation changes. Ingest whitelist (unknown keys/blocks
rejected) not weakened — every worker fix below *adds* rejection rules. No published
edition's data was modified; all fixes are going-forward behavior only.

## 1. Coverage list

### Worker (`src/worker.js`)
| Parser / transform / validator | Verdict |
|---|---|
| Ingest auth (SHA-256 digest compare, publish/ingest token separation) | clean (tests ii, iii) |
| `validateIngestBody` — fresh envelope (sourceObs, delayClass, quality, future bound) | clean |
| `validateIngestBody` — null-data ⇔ quality `unavailable` rule | clean (tests viii–xi) |
| `validOhlcvRows` (charts hourly/history) | clean |
| `validateWatchlistBlock` — keys, symbols, cross-field quality rules | **defect F-07** (dates) |
| `validateIngestBody` — forecastMeta (id, issuedAt, horizons) | **defects F-07, F-08-adjacent** (dates, spot, band order) |
| `validateIngestBody` — snapshot/tape/peers/expMove inner payloads | **defect F-06** (was unvalidated) |
| FeedStore `/ingest` sourceObs idempotency (market + watchlist) | clean (tests iv, v) |
| FeedStore `/publish` — envelope + forecastId + edition-receipt digest | **finding F-03** (no content schema; recommendation only) |
| `/api/data` reconcile — `horizonRows`, fan-null rules, candles/history/charts selection | clean (worker tests; live ledger/fan verified) |
| SEED fallback data | clean (renders as Seed badge; see F-15 note) |

### Page (`src/page.html`)
| Transform / renderer | Verdict |
|---|---|
| `fmt` / `money` | **defect F-09** (NaN/Infinity rendered literally) |
| `blockData` / `marketBlock` fallback semantics | clean (null-data ⇒ unavailable paths all handled) |
| Snapshot selection in `renderAll` | **defect F-04** (wholesale replacement dropped edition fields) |
| `freshHTML` badge logic (Seed / Stale / Unavailable) | **defects F-02, F-05** |
| `renderWatchlist` (price, chgPct, earnings, implied move, badges) | **defect F-02** (same stale-freeze); F-14 note |
| `drawScen` (w/m horizons, EV) | **defect F-01** (missing horizon blanks the card — live) |
| `renderLedger` P(up) cell | **defect F-08** (percent-shaped pUp ⇒ 5200%) |
| Tape strip renderer | **defect F-10** (null change ⇒ "▼ 0.00%") |
| `drawDD` hover date | **defect F-11** (viewer-timezone dependent) |
| `drawPrice` / `mergedDaily` / `etDay` / MA alignment / custom range | clean |
| `drawFan` | clean (renders exactly the published points; live fan has 2 points, no "Now" — publisher shape, rendered faithfully) |
| `drawExpMove` | clean rendering; F-13 note (horizon reduction is silent) |
| `drawPeers` | clean (positive/negative scales are equal by construction; all-zero input would divide by zero — no live path, noted only) |
| `drawLayers` / `drawGauge` | clean vs live (per-layer min/max honoured; policyRisk 72 ⇒ "HIGH" ✓; live scenario probabilities sum to 1.0 ✓) |
| `renderPaper` / `renderPaperB` / `renderT015` / `renderFeed` / `renderLedger` (book merge, calib) | clean vs live shapes |
| `renderResearch` | clean vs live (`portfolios['10']`, `scores['5']` exist); fragility noted under F-03 |
| `fmtObs` / `fmtPub` / `fmtIssued` / `fmtYmd` | clean (ET+CT both shown and labeled; ledger issued times CT ✓) |
| `refresh()` polling + failure path | clean |

### Build / deploy
| Item | Verdict |
|---|---|
| `build.py` placeholder baking | **defect F-12** (assert omitted `__RESEARCH__`) |
| `test_build_freshness.py` byte-identical guard | clean; extended (F-12) |
| `deploy.sh` | works (deploy verified below); F-16 note (no pre-deploy test gate) |

### Live value cross-check (NVDA surfaces vs `/api/data`, pre-fix fetch)
- Snapshot: market block price 150.49 / chg +1.19 / +0.80% matches candles last bar
  (Fri Nov 27, 2026) ✓. Edition (override) snapshot agrees on price/prevClose but carries
  `after 149.8`, `avgVol 337302958`, `mcapT 3.6`, `target 258.89`, `nextEarnings 2027-02-23`,
  vol 185290234 vs market vol 185759600 (Finnhub vs Yahoo figure — market value kept where
  both exist; see F-04).
- Tape/peers/expMove/charts blocks: values match their sources; expMove block is
  `data:null, quality:"unavailable"` and the page correctly shows "Expected move
  unavailable" ✓.
- Watchlist (live): AVGO partial (earnings 2026-12-09 post, implied null), CRM/MDB/MRVL/SNOW
  ok with implied moves ±10.58/16.55/13.66/14.63% expiring 2026-12-04 — all render as
  stored ✓. Watchlist `fresh.sourceObs` is the refresh *run time* (max of price/earnings/
  implied as-of stamps, per the frozen contract and its tests), not a bar stamp — noted,
  not changed.
- Ledger/calib/fan/layers/policyRisk: unchanged by this audit's deploy (verified
  byte-identical in `/api/data` before/after).

## 2. Findings register

### F-01 — High — 1-month scenarios blank the card (LIVE)
- Evidence: live `/api/data` has `scenarios = { w: [...5 entries...], m: null }` (the
  current edition published a weekly set only). `src/page.html` `drawScen` did
  `list.forEach` unguarded after clearing `#scenList`: clicking "1 month" threw a
  TypeError, leaving an empty scenario list with the previous detail text — no error
  shown to the reader.
- Root cause: page assumed both horizons always present; publish side may omit one.
- Fix: `drawScen` guards a missing/empty horizon and shows "This edition published no
  1-month scenarios." in the detail pane. Regression: `test_page.mjs` source check on
  the guard + message. Verified in suite (below); deployed.

### F-02 — High — "Stale" could never trigger when the whole pipeline stalls
- Evidence: `freshHTML` marked stale only when a block's `sourceObs` ET date was older
  than the last chart bar's date. If refresh stops entirely, charts freeze too, so every
  badge stays "ok" forever while the page presents days-old prices as current. The same
  freeze applied to the watchlist stale check in `renderWatchlist`. (Per-block
  disagreement — the only case that worked — still works.)
- Root cause: staleness defined relative to another data block, never to wall clock.
- Fix: `isStaleByAge()` adds a wall-clock term: source older than 5 days ⇒ Stale. The
  5-day bound sits above the longest legitimate market gap (~96 h: early-close Thursday
  + holiday Friday + weekend), so it cannot false-flag a normal long weekend. Applied
  to all `freshHTML` blocks and the watchlist price badge. Regression: `test_page.mjs`
  "goes Stale on wall-clock age even when every block froze together" (10-day-old block
  + equally old candles) and the recent-block control. Deployed.

### F-03 — High — POST /api/publish has no content schema (recommendation; NOT fixed)
- Evidence: `FeedStore` `/publish` (`src/worker.js`) checks only that entry/improvement/
  overrides are non-array objects and that `forecastId` matches a regex. Any inner shape
  is stored and later rendered: e.g. the live overrides ledger row carries `pUp: 52`
  (percent shape; the forecast book's rows use 0.52 — see F-08), and a malformed
  `overrides.ledger` (non-array) would make `/api/data` throw on `flatMap`. Page
  renderers (`renderResearch`, `renderPaper`, scenario/layer shapes) likewise trust
  published shapes completely.
- Why not fixed here: the four edition/desk cron flows publish through this route and
  are explicitly out of bounds; a strict allowlist schema risks rejecting a legitimate
  desk payload shape I cannot enumerate from this scope.
- Recommendation: add a per-key override validator (snapshot/scenarios/fan/layers/
  ledger/calib/paper/paperB/forecastBook/research) built from `publish.py`'s actual
  payload shapes, plus array/type guards in `/api/data` so one bad override cannot
  500 the whole feed. Page-side hardening that *was* safe landed as F-08/F-09.

### F-04 — Medium — Market snapshot silently dropped edition fields (LIVE)
- Evidence: `renderAll` used `blockData('snapshot', …)`, i.e. the market block
  *wholesale*. Live market snapshot (Yahoo-sourced, `refresh_market.build_snapshot`)
  omits `after/afterPct/avgVol/mcapT/target/nextEarnings` by design, so the published
  edition's after-hours line ($149.80, −0.46%), average volume, market cap, consensus
  target ($258.89) and next-earnings date vanished from the page even though they are
  present in `/api/data`'s top-level snapshot, and the header fell back to the bare
  label "Close · Fri Nov 27, 2026 ET" instead of the edition's context label.
- Root cause: two sources for one conceptual snapshot, page treated them as exclusive.
- Fix: `snapForDisplay(market, edition)` — when (and only when) price **and**
  prevClose match (same session), edition fields fill keys the market block lacks;
  market values win where present; the edition `tsLabel` wins for context. A moved
  price (newer session) merges nothing, so stale edition fields can never ride along.
  Unavailable market data still renders "Snapshot unavailable". Regression:
  `test_page.mjs` snapForDisplay tests (merge, no-merge on session change, null).
  Deployed. Going-forward display correction only — it restores fields the current
  edition itself published; no published number was changed.

### F-05 — Medium — Freshness line mislabeled the session open as the observation time
- Evidence: live snapshot/tape/peers/charts `sourceObs` = 1795789800 = Fri Nov 27,
  2026 **9:30 AM ET** (the Yahoo daily bar's open stamp), while the values are that
  session's *close*. `freshHTML` printed "as of Nov 27, 2026, 9:30 AM ET ·
  delayed-daily · published …", telling the reader the close price was observed at
  the open.
- Fix: for `delayClass` `daily-close`/`delayed-daily`, `freshHTML` now prints
  "as of session of Fri, Nov 27, 2026 · delayed-daily · published …" (publishedAt,
  a real instant, still shows its full ET/CT time). Regression: `test_page.mjs`
  freshHTML tests assert "session of" and the absence of "9:30". Deployed;
  going-forward label wording only.

### F-06 — Medium — Ingest accepted any inner shape for snapshot/tape/peers/expMove
- Evidence: `validateIngestBody` checked only the fresh envelope and charts OHLCV;
  snapshot data could be an array or `{price: "200"}`, tape/peers rows any shape,
  expMove entries anything — all stored, then rendered by the page as `$NaN`, blank,
  or a thrown renderer. Same silent-drift class as the type specimen, one layer up.
- Fix (`src/worker.js`): snapshot must be a plain object; its known numeric fields,
  when present and non-null, must be finite numbers (price > 0); `tsLabel`/
  `nextEarnings` typed. Tape rows `[label, price|null, pct|null]`, peers rows
  `[label, pct|null]` with finite-or-null values. expMove entries must be
  `{h: 1D|1W|1M|EARN, pct: finite > 0}`. The exact shapes `refresh_market.py` emits
  (including null tape prices, cf. SEED SOXX/SMH) still pass — verified against the
  existing ingest fixtures and a new valid-shape control. Regression: `test_ingest.mjs`
  "ingest rejects drifted inner payload shapes…". Deployed (worker-side; stored data
  unaffected).

### F-07 — Medium — Impossible calendar dates passed ingest validation
- Evidence: watchlist `nextEarnings` / `impliedMove.expiry` and forecastMeta horizon
  `target` were checked with a `\d{4}-\d{2}-\d{2}` regex only. `2026-02-30`,
  `2026-13-01`, `2027-02-29` all passed; the page's `fmtYmd` builds
  `new Date(s + 'T12:00:00Z')`, which silently rolls Feb 30 over to Mar 2 — a wrong
  earnings/expiry date displayed with no error anywhere.
- Fix: `isRealDate()` in the worker (leap-year aware) now gates all three fields.
  Regression: `test_ingest.mjs` impossible-date matrix + real leap day `2028-02-29`
  accepted. Deployed.

### F-08 — Medium — Ledger P(up) rendered percent-shaped values as 5200% (dormant live)
- Evidence: live overrides ledger row `NVDA-2026-11-29-AM-001` carries `pUp: 52`;
  forecast-book rows carry `pUp: 0.52`. `renderLedger` did `Math.round(r.pUp*100)+'%'`
  unconditionally. Today the row is shadowed by the forecast book (same id), so
  nothing wrong is displayed — but any ledger row that reaches the table in percent
  shape (book absent, new id, legacy row) renders 5200%.
- Fix: `pupPct()` normalizes both shapes (≤1 ⇒ fraction, >1 ⇒ already percent) and
  dashes non-finite values; `renderLedger` uses it. Also in the worker's forecastMeta
  validation: `spot` must now be > 0 and horizon bands must be ordered
  (`band[0] <= band[1]`) — reversed/zero shapes previously passed. Regression:
  `test_page.mjs` pupPct tests; `test_ingest.mjs` spot/band test. Deployed.
  No needs-disclosure: the affected row was never rendered in the wrong form.

### F-09 — Low — `fmt()` printed "NaN" / "Infinity" for non-finite inputs
- Fix: `fmt` returns "—" for any non-finite `Number(n)`. Regression: `test_page.mjs`.
  Deployed. (Defence-in-depth behind F-03/F-06.)

### F-10 — Low — Tape rendered a null change as "▼ 0.00%"
- Evidence: SEED tape legitimately carries null *prices* (SOXX/SMH); a null *change*
  fell through to the down-arrow branch with `Math.abs(null) = 0`.
- Fix: extracted `tapeHTML()`; null change renders a plain dash, no arrow.
  Regression: `test_page.mjs` tapeHTML test. Deployed.

### F-11 — Low — Drawdown hover date depended on the viewer's timezone
- Evidence: `drawDD` hover used `toLocaleDateString('en-US', {…})` with no
  `timeZone`, while its axis formatter and every other daily label pin UTC. Viewers
  ahead of UTC could see the drawdown date shifted a day from the price chart's.
- Fix: `timeZone:'UTC'` added. Regression: `test_page.mjs` source check. Deployed.

### F-12 — Low — `build.py` assert omitted the `__RESEARCH__` placeholder
- Evidence: the post-build assert checked PAGE/CANDLES/HOURLY/HISTORY/INGEST_SHA256
  but not RESEARCH. A renamed/dropped `__RESEARCH__` replacement would bake a literal
  token into the worker (ReferenceError at SEED evaluation ⇒ dead `/api/data`).
- Fix: assert extended; `test_build_freshness.py` gains
  `test_fresh_build_has_no_unreplaced_placeholders` (any `__TOKEN__` pattern in a
  fresh build fails). Deployed via the rebuilt dist.

### F-13 — Low — Expected-move horizons silently shrink when the market block is live (note)
- The SEED expMove has 4 horizons (1D/1W/1M/EARN); a live market block carries only
  the nearest-expiry bucket (by the frozen refresh contract), so the chart shows a
  single bar with no note that the other horizons are absent. No fix in scope (the
  producer contract is frozen); recommendation: page note "nearest options expiry
  only" when a market expMove block is present.

### F-14 — Low — Watchlist partial/block freshness gaps (note)
- A `partial` entry with a missing implied move (live AVGO) renders "—" with no
  marker distinguishing "unavailable" from "not applicable", and the watchlist
  block's own `fresh` is never surfaced (per-row as-of only). The F-02 wall-clock
  fix covers the stale case. Cosmetic labelling left as a recommendation.

### F-15 — Low — Charts "Unavailable" badge vs baked chart display (note)
- When the charts block is `data:null / unavailable`, the freshness line says
  Unavailable while the price chart still draws the baked HISTORY dataset. The badge
  does warn the reader, and the baked history is real historical data, but the two
  signals sit in tension. Left as-is; noted for the coordinator.

### F-16 — Low — Process notes (recommendations)
- `deploy.sh` runs no tests before deploying; consider gating on the suites below.
- Producer observation (outside T1 scope, for the refresh owner): `refresh_market.
  ts_label()` emits "Close · Fri Nov 27, 2026 ET" with no close time and no
  early-close marker for 1:00 PM ET sessions; the edition label carries that context,
  which F-04 now preserves on the page.

## 3. Test-suite state

Before (baseline, 2026-11-29):
- `node --test test_worker.mjs test_ingest.mjs` → 25 pass, 0 fail, 1 skipped
  (Chromium dashboard test, `WATCH_TEST_BROWSER` unset — no browser on this VM).
- `python3 -m unittest test_freshness test_build_freshness` → 36 pass.
  (`test_watch.py` fails to import — pre-existing `ModuleNotFoundError: check_form`,
  unrelated module outside this scope; unchanged.)

After (with fixes + new tests):
- `node --test test_worker.mjs test_ingest.mjs test_page.mjs` → **36 pass, 0 fail,
  1 skipped** (same Chromium skip). New: 3 ingest tests (inner shapes, impossible
  dates, spot/band), 8 page tests (fmt, pupPct, tapeHTML, snapForDisplay ×1,
  freshHTML ×2, drawScen guard, drawDD UTC).
- `python3 -m unittest test_freshness test_build_freshness` → **37 pass**
  (new placeholder test).
- `python3 build.py` → dist rebuilt, 257,439 bytes; build-freshness guard passes
  (dist byte-identical to a fresh build).

## 4. Deploy

- Command: `./deploy.sh` (existing route, unmodified).
- Result: `deployed: stocks-watch fcb14867a993470d893d118bb726f530`;
  `/api/health` → `{ok: true, service: "stocks-watch", version: "v1.2"}`.
- Post-deploy verification: live `/` contains the new page code (`snapForDisplay`,
  `STALE_AGE_SEC`, "session of", scenario guard); live `/api/data` compared
  field-by-field with the pre-deploy fetch — snapshot, ledger, calib, version, fan,
  layers, policyRisk **unchanged**; market snapshot price still 150.49; watchlist
  still the five symbols. No published number changed.

## Needs-disclosure
None. F-04/F-05 change going-forward *display* (restoring edition-published fields
and correcting a freshness label); F-08's wrong form was never displayed. No
historical edition data was altered.

## Blocked / out of scope
- F-03 (publish content schema) — recommendation only; fixing it safely requires
  enumerating the desk/edition publish payloads, which sit behind the hard limit on
  the four cron flows.
- Chromium page-render test remains skipped (no browser binary available to this
  arm); page fixes are covered by the extracted-function tests in `test_page.mjs`.

## Checker verdict (T1)

Independent checker arm, 2026-11-29 ~17:35–17:50 CT. Method: fetched live
`/api/data`, `/api/health`, and `/` myself; read `src/worker.js` and
`src/page.html` raw; re-ran all suites; ran my own probe scripts (15 ingest
probes, 20 page-logic probes) against the built worker and the page's
extracted functions — none of the worker's tests were taken on trust, and
nothing was POSTed to the live site.

### Per-finding verdicts (High / Medium)

- **F-01 (High) — CONFIRMED.** Live `/api/data` scenarios has only the `w`
  horizon (5 entries); the served page (byte-identical to `src/page.html`,
  md5 8953df873b01a423523d3e6dad45e7b7) contains the guard
  `if(!list||!list.length)` plus the "This edition published no 1-month
  scenarios." message in `drawScen`. One evidence-wording correction: live
  `scenarios.m` is not `null` — the `m` key is **absent entirely**. The guard
  handles both shapes, so the failure mode and fix are as claimed.
- **F-02 (High) — CONFIRMED.** `STALE_AGE_SEC = 5*86400` and the wall-clock
  term are in the deployed page. My own probes with a frozen-together data
  set: a 6-day stall → `isStaleByAge` true and `freshHTML` renders the Stale
  badge; boundary is strict (`5d−1m` clean, `5d+1m` stale). False-positive
  check: source stamped Fri Nov 27, 2026 09:30 ET (the live `sourceObs`
  1795789800) viewed Mon Nov 30 is 62.5h old at 00:00 ET, 70.5h at the
  08:00 ET edition hour, 72h at the open — badge stays clean at every Mon
  time probed. The longest real NYSE gaps measured from the open stamp —
  Thu early-close → Mon open (Christmas 2026) and Fri → Tue (MLK 2027) —
  are 96h, a full 24h under the bound; the worker's "~96h" rationale checks
  out. Tightness note, not a defect: a Wed→Mon gap (two consecutive market
  holidays, which the NYSE calendar does not schedule) would sit exactly at
  120h at Mon's open.
- **F-03 (High) — CONFIRMED as a finding; correctly NOT fixed.** I read the
  `FeedStore /publish` handler in `src/worker.js`: it checks only that
  entry/improvement/overrides are non-array objects and that `forecastId`
  matches a regex — no content schema exists. The claimed crash path is
  real: a non-array `overrides.ledger` reaches `data.ledger.flatMap(...)`
  in `/api/data` and throws a TypeError (reproduced). Publish behavior is
  unchanged by T1: the handler contains no new validator, `publish.py` is
  untouched (mtime 2026-11-25), and the pre-existing publish tests in
  `test_worker.mjs` still pass. This remains an open, pre-existing High —
  carried forward by the scope ruling, not introduced or worsened here.
- **F-04 (Medium) — CONFIRMED.** `snapForDisplay` merges only when
  `price` **and** `prevClose` strictly match; market non-null values win;
  edition fills only missing/null keys; edition `tsLabel` wins. My probes
  added the case the worker's test missed — a prevClose-only mismatch also
  blocks the merge — plus null-fill and market-wins controls, all correct.
  One theoretical edge, documented not blocking: two consecutive sessions
  with identical price *and* prevClose would merge the edition's
  `tsLabel`/`after`; that requires a perfectly flat repeat close and no
  wrong price can result (market price fields still win).
- **F-05 (Medium) — CONFIRMED.** Live `sourceObs` 1795789800 is Fri Nov 27,
  2026 09:30 ET (the bar's open stamp), as claimed. The deployed page's
  `freshHTML` prints "session of Fri, Nov 27, 2026" for
  `daily-close`/`delayed-daily` classes and no longer prints the 9:30 time;
  the worker's regression test asserting the absence of "9:30" passes in my
  re-run.
- **F-06 (Medium) — CONFIRMED.** The new inner-shape validation is present
  in `validateIngestBody` (snapshot plain-object + finite-number fields +
  price > 0, tape/peers row widths and finite-or-null values, expMove
  `{h, pct > 0}`). The worker's new ingest test passes, and my 15 own
  probes — boolean snapshot price, numeric-string `chgPct`, boolean tape
  price, string expMove pct, string band element, string spot, string
  watchlist price — were all rejected with 400 locally, while valid
  controls were accepted.
- **F-07 (Medium) — CONFIRMED.** `isRealDate()` (leap-aware) gates
  watchlist `nextEarnings`, `impliedMove.expiry`, and forecastMeta horizon
  `target` in the worker source. My own date matrix — 2026-11-31,
  2026-00-10, 2026-02-29, 2026-12-32, non-padded 2026-1-05, and the century
  case 2100-02-29 — all rejected; 2000-02-29 (divisible-by-400 leap day)
  correctly accepted, so the fix is not over-rejecting.
- **F-08 (Medium) — CONFIRMED.** `pupPct()` is in the deployed page and
  normalizes both shapes. Live data confirms the dormant setup exactly as
  described: the overrides ledger row `NVDA-2026-11-29-AM-001` carries
  `pUp: 52` and is shadowed by forecast-book rows with `pUp: 0.52` (1d) /
  `0.47` (1w) under the same id. Worker-side spot > 0 and band-ordering
  checks are in `validateIngestBody`; my equal-band [190,190] probe was
  accepted (ordering is `<=`, not over-strict).

Low findings F-09–F-12 were spot-checked in source and in the passing
suites (fmt dash, tapeHTML null-change dash, drawDD `timeZone:'UTC'`,
`build.py` assert now includes `__RESEARCH__`); F-13–F-16 are notes and
need no verdict.

### Regression (my own runs)

- `node --test test_worker.mjs test_ingest.mjs test_page.mjs` →
  **36 pass, 0 fail, 1 skipped** (Chromium dashboard test) — matches the
  claimed "after" exactly; the claimed "before" (25) is arithmetically
  consistent (25 + 8 new page tests + 3 new ingest tests = 36).
- `python3 -m unittest test_freshness test_build_freshness` → **37 pass** —
  matches the claimed "after".
- `test_watch.py`: at T1's baseline it failed to import with
  `ModuleNotFoundError: check_form`, as claimed. By checker time it runs
  **10 tests, OK** — the file's own header attributes the path fix to
  audit item T3-F5 and its mtime postdates T1's work. **T1 did not touch
  it**; T3 has since fixed its own item.

### Live state / no published number changed (my fetch, 2026-11-29 ~17:34 CT)

- `/api/health` → `{"ok":true,"service":"stocks-watch","version":"v1.2"}`,
  exactly as claimed. The deployment id `fcb14867a993470d893d118bb726f530`
  is **REPORTED only** — no public endpoint exposes it — but it does not
  need trust: the live `/` page is byte-identical to the audited
  `src/page.html`, and `dist/worker.js` passes the build-freshness guard
  (byte-identical to a fresh build of the audited sources).
- `/api/data` values match the findings: snapshot price **150.49**
  (top-level and market block; market vol 185759600 vs edition 185290234,
  as described), forecast-book rows for NVDA-2026-11-29-AM-001 **0.52 /
  [138,165]** (1d) and **0.47 / [124,173]** (1w), fan b80 [138,165] /
  [124,173], **policyRisk 72**, watchlist still the five symbols with AVGO
  partial. No published number changed.

### Minor items the worker missed (non-blocking)

1. F-01 evidence wording: `scenarios.m` is absent, not `null` (above).
2. Snapshot validation still accepts an empty `{}` snapshot object and
   unknown extra keys inside snapshot/expMove entries. These degrade to
   dashes on the page rather than wrong numbers — below finding threshold,
   noted for the F-03 schema work.
3. The F-04 flat-close coincidence edge (above).

### Overall

**SHIP** — every High/Medium fix claimed by T1 is confirmed in the
deployed code and live data, all suites pass at the claimed counts, and no
published number changed. The one open High, **F-03** (no `/api/publish`
content schema), is pre-existing, unchanged by this work, and was
explicitly scoped as recommendation-only; it is the blocking item for any
future claim that the site has no open Highs, and should be scheduled as
its own job — it does not block this change set.
