# 04 — Architecture: from NVDA tracker to living decision-support site

Written 2026-11-27. Grounded in the code as it stands today:
`~/workspace/stocks-page/src/worker.js` (13.7 KB), `src/page.html` (53 KB),
`build.py`, `publish.py`, `fetch_data.py`, `deploy.sh`, `metadata.json`.
Status labels follow house style: VERIFIED = read in the code this session.

## 0. What exists today (VERIFIED from source)

- **Worker `stocks-watch`** serves one page at `/`, plus `/api/data`,
  `/api/health`, `/api/publish`. `build.py` bakes `page.html`, `candles.json`
  (261 daily bars), `hourly.json` (155 bars), `history.json` (2,513 daily bars,
  130 KB) and `research.json` into `dist/worker.js` (228 KB) as string
  constants. Everything baked is NVDA-only and changes only on redeploy.
- **One Durable Object**, `FeedStore` (`idFromName("main")`), SQLite-backed,
  holds exactly three state keys — `entries[]` (capped at 200, unshift),
  `improvements[]`, `overrides{}` (shallow-merged over the SEED object) — plus
  `edition:<forecastId>` idempotency receipts. `/api/data` merges SEED +
  overrides, applies the legacy `horizonRows()` ledger splice and the
  candles/history splice, and returns **one big JSON** (`cache-control:
  public, max-age=30`). The page does exactly one fetch: `/api/data?v=5`.
- **Writers today**: `publish.py` (Bearer token at
  `~/.config/stocks-publish-token`) POSTs `{entry, improvement, overrides}`;
  with `--book` it validates the payload against the forecast-book SQLite and
  injects `overrides.forecastBook` (≤40 rows). The DO's `/publish` validates
  shape, enforces the NVDA-only forecastId regex
  (`/^NVDA-\d{4}-\d{2}-\d{2}-(AM|PM)-\d{1,20}$/`), and clears a stale `fan`
  when a new edition lands without one. Four VM crons (07:00 / 22:00 / 22:15 /
  22:35 CT) are the only publishers; `fetch_data.py` + `deploy.sh` refresh
  candles weekly.
- **Scripted data sources that provably work from the VM today**:
  Yahoo chart API via curl with a browser UA (`fetch_data.py` — note its
  `conv()` hard-asserts `symbol == 'NVDA'`), and the Nasdaq delayed
  option-chain API (paper-desk runs). There is **no Finnhub API key on the
  VM** (`~/.config` holds only the CF deploy token and the publish token);
  the "Finnhub" figures in editions come from agent-side search tools and
  cannot be scripted at cadence. Any design that needs a keyed API is a
  design that needs Jordan to sign up first — so this design needs none.
- **Page structure today**: one scroll, cards with anchors `#price`,
  `#scenarios`, `#news`, `#ledger`, `#paper` (nav strip links to them),
  canvas charts via `lineChart(id, opts)`, one shared tooltip (`showTip`),
  a `GLOSSARY` system. Initial render depends on the single `/api/data`
  payload — including the 130 KB of baked history inside it.

**Design constraint that follows**: the Worker bundle is already 228 KB of
the free plan's 1 MB script-size ceiling. Baking 25 symbols the NVDA way
(≈130 KB of history each) would need ≈3 MB. *All new data must live in the
Durable Object, not in the bundle.* The bundle stays ~230 KB forever.

## 1. Data model — everything new lives in `FeedStore`, new keys only

Existing keys (`entries`, `improvements`, `overrides`, `edition:*`) are
**not touched**. New keys, all written only by the new ingest route (§3):

| Key | Contents | Est. size | Write pattern |
|---|---|---|---|
| `watchlist` | `[{sym, name, kind: stock\|etf\|index, tags[]}]` — seed = today's tape/peers set (NVDA, AMD, AVGO, INTC, MU, DELL, SMCI, QQQ, SOXX, SMH, S&P) grown to ~25 | ~2 KB | rare, manual/agent |
| `quotes` | One object `{SYM: {price, chg, chgPct, open, high, low, prevClose, vol, ts}}` for all symbols + `asOf` | ~5 KB for 25 syms | one put per sweep (batched — never per-symbol keys) |
| `sym:<SYM>` | Detail bundle: quote, 1y daily candles (252 bars), 1mo hourly bars, profile-lite (name, mcap, sector), next earnings date, implied move if computed | ~20 KB each → ~500 KB for 25 | nightly overwrite |
| `chain:<SYM>` | Latest trimmed chain, all kept expiries: per expiry `{exp, rows: [{strike, cBid, cAsk, pBid, pAsk, cVol, pVol, cOI, pOI}]}` + `asOf`, `spot`, `source: "nasdaq-delayed"` | ~30 KB each → ~750 KB for 25 | overwrite on fetch/pre-warm |
| `calendar` | `[{date, sym\|null, type: earnings\|fomc\|cpi\|jobs\|opex, label, time}]` next 21 days | ~20 KB (~150 events) | nightly overwrite |
| `screener` | Latest catalyst scan: `[{sym, earningsDate, impliedMovePct, spot, note}]` + `asOf` | ~15 KB | nightly overwrite |

**Chain size math** (the number that decides feasibility): the raw Nasdaq
response (`limit=400`) is several hundred KB, but the page needs ~11 fields
per strike row. Trimmed: ~60 strikes × ~110 B ≈ 7 KB per expiry; keep the
nearest 4 expiries ≈ 28 KB per symbol. Trimming happens at write time
(ingest or Worker fetch-through), never at read time — free-plan Workers
get 10 ms CPU per request, so reads must be O(payload), not O(chain).

**Total new storage ≈ 1.3 MB** — noise against SQLite-DO free storage
(GB scale). DO request budget: ingest writes ≈ 26 quote sweeps + ~13 chain
pre-warm rounds + 3 nightly jobs ≈ **<500 writes/day**; reads ≈ 1–3 per
page view. Even 5,000 page views/day stays far under the free 100k
requests/day shared Workers+DO pool.

**Why not KV**: free KV allows only **1,000 writes/day** — a 15-minute
quote sweep for 25 symbols as per-symbol keys (25 × ~26 sweeps = 650/day)
plus chains would sit permanently at the ceiling, and KV's eventual
consistency (60 s+) fights the freshness badges. **Why not R2**: objects
are a worse fit than DO keys for 20 KB JSON blobs read on every view, and
it adds a second binding. **Why not a second DO per symbol**: unnecessary
sharding at this scale; one DO, prefix keys, single-writer simplicity —
the same property that makes today's publish transactional.

`metadata.json` needs **no change**: no new bindings, so the existing
deploy path (`deploy.sh`, Workers-Scripts-edit token) works unmodified.

## 2. Refresh pipeline — the VM fetches, the Worker serves

Principle: **all origin fetching happens on the VM** (curl routes to Yahoo
and Nasdaq are proven from this network; both are unproven — and
historically often 403/429 — from Cloudflare edge IPs), **except** one
opportunistic fetch-through for chains (§3), which is an optimisation,
never the only path. Worker Cron Triggers are deliberately *not* used:
schedules are configured outside the script body, the deploy token's
rights there are unverified, and an edge-side fetcher would still hit the
origin-block risk. VM crons are the fleet Jordan already runs.

| Feed | Fetcher | Cadence | Source | Politeness / limits |
|---|---|---|---|---|
| Quotes + intraday | new VM script `ingest_quotes.py` + cron | Every 15 min, Mon–Fri 08:00–15:45 CT (market hours + shoulders); one off-hours sweep at 18:00 | Yahoo v8 chart per symbol (`range=1d&interval=5m` gives quote + intraday in one call), browser UA as in `fetch_data.py` | 25 calls/sweep ≈ 650/day; ≥10 min spacing; on 429/403: exponential backoff, skip sweep, serve stale. Yahoo is unofficial — treat as best-effort, never a single point of failure for the page |
| Symbol bundles | generalise `fetch_data.py` (parameterise `conv()`'s symbol assert) | Nightly 21:30 CT | Yahoo v8 (`range=1y&interval=1d`, `range=1mo&interval=60m`) | 50 calls/night, sequential, 1 s apart |
| Chains (floor) | VM script `ingest_chains.py` + cron | Every 30 min market hours, top-10 watchlist symbols only | Nasdaq delayed chain API, as the paper desk already calls it | 10 syms × 13 rounds = 130 calls/day; full 25-symbol sweep only nightly |
| Chains (on demand) | Worker fetch-through, §3 | On page request when cache older than TTL | Same Nasdaq API from the edge, browser UA | DO cache TTL 120 s market hours / 30 min off-hours is enforced *before* any origin call — page views can never stampede the origin |
| Catalyst calendar | VM script `ingest_calendar.py` + cron | Nightly 21:45 CT | Nasdaq calendar API (`/api/calendar/earnings?date=…`, same API family as chains) for +21 days, watchlist-filtered; macro dates (FOMC/CPI/jobs) from a small hand-maintained JSON in the goal workspace, reviewed monthly | 21 calls/night |
| Screener | VM script `ingest_screener.py` + cron | Nightly 22:50 CT (after the improvement loop) | Nasdaq earnings calendar ∩ baked large-cap universe (~200 tickers, static JSON) → chains for qualifiers only (cap 25/night) → implied move = ATM straddle ÷ spot from the trimmed chain | ≤ ~50 chain calls/night. This productises the *mechanical* part of the agent catalyst scans; the agent scans (T-015 slate work etc.) continue unchanged as the deep version |
| Editions / paper / improvement | **unchanged** | 07:00 / 22:00 / 22:15 / 22:35 CT | existing crons → `publish.py` → `/api/publish` | untouched, see §6 |

Every ingest payload carries `asOf` (source timestamp) and the ingester's
own timestamp; the DO stores both. A failed sweep writes nothing — the
previous value and its age are the fallback (§3, failure behaviour).

*Optional upgrade, not a dependency*: if Jordan takes a free Finnhub API
key (60 calls/min), `ingest_quotes.py` can switch its source flag and the
quote cadence can tighten to 5 minutes. The design works without it.

## 3. API surface

Existing routes are frozen: `/`, `/api/data`, `/api/health`, `/api/publish`
behave byte-for-byte as today (the four crons and `publish.py --book`
validation depend on them). New routes are additive:

| Route | Returns | Cache | Notes |
|---|---|---|---|
| `GET /api/symbols` | `{watchlist, quotes, asOf, stale}` | `public, max-age=15` | one DO read of `watchlist` + `quotes` |
| `GET /api/symbol/<SYM>` | the `sym:<SYM>` bundle + live quote merged in | `public, max-age=30` | 404 JSON `{error:"unknown symbol"}` for symbols not on the watchlist — never an HTML error |
| `GET /api/chain/<SYM>?exp=<date>` | one expiry's trimmed rows + `asOf`, `stale`, `source` | `public, max-age=60` | cache-first from `chain:<SYM>`; on miss/stale-past-TTL, Worker fetch-through to Nasdaq (single flight via a DO-held lock timestamp), trims, writes back, serves. If the edge fetch fails: serve the stale cache with `stale:true`; if no cache exists: `200 {rows:[], unavailable:true, reason}` — the UI renders an explicit "chain unavailable, delayed feed down" card, never a spinner forever |
| `GET /api/calendar?days=14` | events slice of `calendar` | `public, max-age=300` | |
| `GET /api/screener` | `screener` key verbatim | `public, max-age=300` | |
| `POST /api/ingest` | `{ok:true}` / 400 / 401 | — | same Bearer token as `/api/publish`. Body `{kind: "quotes"\|"symbol"\|"chain"\|"calendar"\|"screener"\|"watchlist", …}`; the DO validates kind, symbol membership (must be on `watchlist`, except the `watchlist` kind itself), and per-kind size caps (quotes ≤ 64 KB, symbol ≤ 128 KB, chain ≤ 256 KB) before a transactional put. Rejected ingests change nothing |

DO additions are new `FeedStore.fetch` paths (`/ingest`, `/symbols`,
`/symbol`, `/chain`, `/calendar`, `/screener`) — the existing `/get`,
`/publish`, `/version` handlers are not edited.

**Failure behaviour (a page rule, not a hope)**: every data response
carries `asOf`; the page computes age and shows a freshness pill —
green "live · 3m ago" inside TTL, amber "stale · 2h ago" past it. A failed
fetch in the page keeps the last good in-memory payload and re-renders
nothing; a section that has never loaded shows a labelled empty state.
This generalises what the worker already does in miniature (503 on DO
failure for `/api/data`, stale-fan clearing on new editions) — except new
endpoints prefer **200-with-stale over 503** whenever a cached value
exists, because a decision page that blanks is worse than one that
admits its age.

## 4. Page structure — one file, hash routes with a slash

`page.html` stays a single file (the build pipeline bakes exactly one
page; splitting is a Phase 5 decision, §5). Routing rule that protects
every existing link and bookmark:

- Plain hashes (`#price`, `#scenarios`, `#news`, `#ledger`, `#paper`)
  keep today's behaviour exactly — they are element ids on the home view
  and the nav strip is untouched.
- New views use **slash hashes**: `#/sym/NVDA`, `#/scan`, `#/calendar`.
  A `hashchange` listener routes only when the hash starts with `#/`;
  anything else is left to the browser's anchor jump. Returning to a
  plain anchor (or `#`) shows home.

Views are hidden `<section>` containers appended after the existing home
markup, rendered lazily on first open from their own endpoint — the home
view's initial load (one `/api/data?v=5` fetch) is byte-identical to
today until Jordan taps something new. New UI reuses what exists:
`lineChart(id, opts)` for per-symbol charts (its signature lesson is
already paid for), `showTip` with the touch-offset fix, the `GLOSSARY`
`data-g` chips for new terms (implied move, open interest), the existing
card CSS grid classes.

- **Watchlist tape** (home, top): the SEED `tape` concept made live —
  a horizontally scrolling chip strip fed by `/api/symbols`, polled every
  60 s while the page is visible (`visibilitychange`-gated). Tap a chip →
  `#/sym/<SYM>`. The existing peers card can later read from the same
  quotes object (Phase 1), falling back to today's `overrides.peers`.
- **Symbol view** (`#/sym/<SYM>`): quote header + freshness pill; range
  chart (1D intraday / 1W / 1M / 6M / 1Y reusing the price-chart controls
  pattern); session snapshot + 52-week range bars (same components as
  home); catalyst card (next earnings, implied move, days-to); chain
  card (expiry pills → `/api/chain`, strike table with bid/ask/mid and
  spread %, "delayed quotes" label, and a desk-style readout — max loss /
  breakeven for a tapped call+put pair is Phase 3 stretch, table first);
  for NVDA only, a link back to the home forecast sections.
- **Scan view** (`#/scan`): the screener table — earnings in the next 7
  days, implied move, spot — tap a row → that symbol's view.
- **Calendar view** (`#/calendar`): 14 days grouped by date; earnings
  rows link to symbol views; macro rows are plain.

Phone-first constraints kept explicit: no view may block first paint of
home; tables render inside swipe-scroll containers (the pattern the
paper tables already use); all polling stops when the tab is hidden.

## 5. Phased build order — each phase ships and can be reverted alone

Effort in agent-hours (build + tests + live read-back verification, the
house standard). Revert for every phase = redeploy the previous
`dist/worker.js` + remove that phase's cron; DO keys are additive and
can simply be left unread.

| Phase | Contents | Effort | Ships |
|---|---|---|---|
| **0 — Plumbing** | `POST /api/ingest` + DO new-key handlers + `GET /api/symbols`; `watchlist` seeded from today's tape/peers; `ingest_quotes.py` + 15-min market-hours cron; home page gains only an "updated HH:MM" pill on the tape. Worker tests extended for ingest validation (bad kind, oversize, non-watchlist symbol → 400, state unchanged) | 2–3 h | Freshness plumbing live, no visual change beyond one pill |
| **1 — Live tape & peers** | Tape strip rendered from `/api/symbols` with 60 s visible-only polling and stale pill; peers card reads quotes with fallback to current overrides | 2–4 h | Home stops being stale between editions |
| **2 — Symbol views** | Nightly symbol-bundle ingest for ~25 symbols (generalised `fetch_data.py`); hash router + symbol view (chart, snapshot, catalyst card). **Includes a 30-min spike**: one throwaway Worker route test to learn whether Nasdaq/Yahoo answer from Cloudflare edge IPs — decides if Phase 3 fetch-through is real or pre-warm-only | 6–9 h | Per-symbol pages |
| **3 — Chains on demand** | `GET /api/chain` (cache-first, fetch-through if the Phase 2 spike passed, else pre-warm-only with honest TTL badges); `ingest_chains.py` pre-warm cron (top 10, 30 min); chain UI with expiry pills + table | 5–8 h | Options chains |
| **4 — Calendar & screener** | `ingest_calendar.py` + calendar view; `ingest_screener.py` + scan view | 4–6 h | Catalyst calendar + nightly scan |
| **5 — Hardening (optional)** | Edge-cache tuning; split page JS to a baked `/app.js` route **if** `page.html` passes ~110 KB; Finnhub-key source swap if Jordan signs up; watchlist-move alerts reusing the existing `entries` alert flag | 3–5 h | Scale headroom |

Total ≈ **22–35 agent-hours**. Phases 0–1 alone remove the "stale"
complaint for the home page; Jordan can stop after any phase and keep
everything already shipped.

## 6. Risks and compatibilities

- **Current publish flow — protected by construction.** `/api/publish`,
  `publish.py` (including `--book` validation and `forecastBook`
  injection), the DO `/publish` transaction, the forecastId regex, the
  fan-clearing rule, and the `horizonRows()` splice are not modified.
  Ingest is a separate route with separate DO handlers and separate keys;
  a broken ingester can write stale market data but cannot corrupt
  editions, the ledger projection, or either paper desk. One caution for
  implementers: the forecastId regex is NVDA-specific — ingest payloads
  must never be routed through it; ingest has its own validation.
- **Free-tier ceilings.** Workers+DO: 100k requests/day (we project
  <20k on a heavy day). Worker size 1 MB: bundle frozen at ~230 KB
  *because* all new data is in the DO — any proposal to bake per-symbol
  data into `src/*.json` breaks this and must be rejected at review.
  CPU 10 ms/request: reads serve pre-trimmed JSON; the only heavy merge
  remains today's `/api/data` path, unchanged. DO storage ~1.3 MB new —
  no risk. KV was rejected on its 1,000 writes/day cap (§1).
- **Token scope.** The deploy token is Workers-Scripts-edit only, no
  DNS. Everything here is script-internal (routes, DO keys) plus VM
  crons — no DNS, no new bindings, no `metadata.json` change, no Worker
  Cron Triggers (whose API rights under this token are unverified).
  The publish token is reused for `/api/ingest`; rotating it later means
  updating one VM file and one Worker secret, same as today.
- **Unofficial upstreams.** Yahoo chart and Nasdaq delayed APIs are
  unauthenticated public endpoints used politely (browser UA, capped
  cadence, backoff). Either can change or block without notice; the
  stale-badge design (§3) is the mitigation — the page degrades to
  labelled old data, never to blank or to invented numbers. Chain data
  is delayed and must be labelled "delayed" in the UI wherever shown.
- **Single-file page growth.** 53 KB today; Phases 1–4 add an estimated
  25–35 KB of view code. Risks: one JS error kills everything after it
  in the renderer (a lesson already learned on this page), and first
  paint grows. Mitigations: lazy view rendering, home render path
  untouched until Phase 1's tape swap (which ships behind the existing
  tape as fallback), `test_watch.py` + `test_worker.mjs` green plus a
  live read-back before any phase is called done, and the Phase 5 split
  trigger at ~110 KB.
- **Freshness honesty.** Intraday quotes at 15-minute cadence are
  "fresher", not real-time; the UI pill shows actual age so Jordan is
  never misled about which. Editions remain the only *analysis* —
  fresher data feeds the existing formulation editions and desks; the
  site does not grow a second, unscored opinion anywhere.
