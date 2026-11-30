# Data-Rights Register — stocks.wardenlog.org

**Date:** 2026-11-28
**Status:** Governing reference for build decisions. When this register and a design
document disagree about whether data may be shown publicly, this register wins until
it is amended with a dated re-verification against the provider's own terms.
**Program steps covered:** 17 (audience + permitted fields per source), 18 (options-data
qualification contract), 19 (CBOE opportunistic-only), 20 (EV / implied-distribution
suppression).
**Source of terms:** `hidden_files/site-evolution/02-data-feasibility.md` (dated
2026-11-27) is the sole source for the vendor terms below. No term in this register
was re-verified against a provider's live terms page for this document. Where
02-data-feasibility.md itself relies on third-party summaries or reviewer reads
rather than the provider's own pages, the row says so — those terms are the weakest
evidence in the register and are the first candidates for re-verification.

## Ruling classes

- **PUBLIC-DISPLAY-OK** — the documented terms permit display of the values on the
  public site and its public JSON endpoints, subject to any attribution noted.
- **INTERNAL-ONLY** — the data may inform internal work and agent judgment (desk
  pricing, research, edition inputs). Its values may **not** be newly displayed on
  the public site or its public JSON endpoints. Pre-existing displays are not
  grandfathered by this register; they are flagged for review in the row.
- **NOT-ESTABLISHED** — permission to display publicly has not been established.
  Treat exactly as INTERNAL-ONLY until re-verified against the provider's own
  terms and the register is amended with a dated entry.

## Standing rules (apply to every source, every build wave)

**(a) No new public display of internal-use data.** No NEW public display of
internal-use-licensed data is permitted. Hiding a table in the frontend does not
protect a public JSON endpoint: if a value is reachable through any public route
(`/api/data`, a Worker fetch-through cache, a published JSON key), it counts as
publicly displayed for the purposes of this register, regardless of whether the
HTML renders it. Audience and permitted fields are decided per source below,
before the surface is built — not by disclaimer text added afterward.

**(b) CBOE is opportunistic-only.** A successful fetch proves access once, never
continuity, rights, or timestamp quality. CBOE data must never become a
load-bearing dependency — no desk rule, plan, score, or page may require it —
without a separate rights + continuity check recorded as a dated amendment to
this register. If CBOE is unreachable, every consumer must degrade to its
non-CBOE path without error or invented values.

**(c) Options-data qualification contract (step 18).** Before any experiment that
needs options data, qualify per experiment — exact listing/contract identity,
required expiry reachable, supported contract terms, quote timestamps or their
explicit absence, uncrossed usable legs, observation alignment, entry/exit
coverage, retained snapshots; reject unsupported contracts rather than building
generalized machinery. Quote-time fields are never manufactured from fetch time:
if the source supplies no quote timestamp, the record states that absence
explicitly; the fetch/retrieval time is stored separately and never relabeled
as the quote time. An experiment whose required expiry, legs, or coverage fail
qualification is a recorded no-trade / not-run, not a reason to substitute a
different contract, expiry, or source silently.

**(d) EV / implied-distribution displays suppressed (step 20).**
EV / implied-distribution displays are SUPPRESSED until an explicit mapping
exists and is tested (a straddle-derived move is not a terminal distribution;
five bucket probabilities do not determine option EV without within-bucket/tail
assumptions and a pre-expiry valuation rule). The implied-move vs
median-realized gap ratio is descriptive context only (show definitions, dates,
N, limitations) and is NEVER a trade selector without its own prospective test;
"tail ticket = worst-EV class" is an unproven label, not a fact, and must not be
rendered as a factual badge or used as a ranking input. Suppression means the
fields are not computed for display, not merely hidden in the frontend (see
rule (a)).

Freshness clocks stay distinct in every record and display governed by this
register: source observation time, retrieval time, and publication time are
three different fields; delay class and quality status travel with the value.

## Per-source register

### 1. Nasdaq delayed options-chain API (api.nasdaq.com option-chain) + Nasdaq calendar/quote APIs

- **Terms as documented in 02-data-feasibility.md:** $0, no key. Undocumented
  endpoint behind nasdaq.com. "No license granted at all — it's their website's
  internal API. Scraping/redistribution not permitted by Nasdaq's data terms."
  Chain call returns only the nearest 1–2 expiry groups; fields per side are
  last, change, bid, ask, volume, open interest; no IV, no Greeks; illiquid rows
  carry `'--'` placeholders; crossed/stale near-expiry rows occur. Delayed
  (website display feed, ~15-min class). Earnings calendar API probed free with
  consensus EPS forecast and estimate counts. These terms are stated in
  02-data-feasibility.md from the fleet's own operating history and live probes,
  not from a Nasdaq terms page read.
- **What the current system actually uses it for:** the paper desk's options
  chain (daily snapshot at the desk run; fills and marks at mid under the desk
  cost model, labeled mark-based simulations); near-dated spread sketches in
  catalyst scans and the T-015 rehearsals; the earnings/catalyst calendar
  (per-day calls) used by the watch and the catalyst scans; quote info.
- **RULING: NOT-ESTABLISHED.** No permission to display publicly has been
  established, and the documented position affirmatively withholds a license.
  Treat as internal-only: chain values, calendar rows, and quote values from
  this source may drive the desk, scans, and agent judgment; they may not be
  newly published to the public site or its public JSON endpoints. Any proposal
  to display them requires re-verification against Nasdaq's own data terms
  first, recorded as a dated amendment here.

### 2. CBOE delayed chain (cdn.cboe.com delayed-quotes CDN)

- **Terms as documented in 02-data-feasibility.md:** $0, no key. Undocumented
  CDN endpoint; no published limit. ~15-min delayed; open interest is end-of-day
  (true of every source). Full chains in one call per symbol: bid/ask + sizes,
  exchange-computed IV, delta/gamma/theta/vega/rho, OI, volume, all expiries.
  "Cboe data policy requires a license for redistribution; endpoint is
  undocumented and can change/vanish." Probed 2026-11-27 from the VM: HTTP 403
  (bot wall), matching the desk's earlier 403. Reachability from Jordan's PC
  (residential IP) is untested. Field coverage in 02-data-feasibility.md rests
  on three public codebases using the endpoint, i.e. third-party reports, not
  Cboe's own documentation.
- **What the current system actually uses it for:** nothing. It is not
  integrated; the desk attempted it and received 403. It appears in plans only
  as a candidate enrichment (IV/Greeks/all expiries at $0).
- **Tested outcome 2026-11-29 — TESTED-AND-CLOSED:** CBOE free delayed chain — tested 2026-11-29: fetch from the VM returns 403; a scripted fetch from Jordan's PC also returns 403 / an HTML challenge page even with browser headers. Not viable as a pipeline data source from either environment. Status: tested and closed; do not re-probe without a new reason.
- **RULING: NOT-ESTABLISHED** — and, by standing rule (b), **opportunistic-only**
  even for internal use. No continuity, rights, or timestamp quality is
  established. It must never become a load-bearing dependency without a
  separate rights + continuity check. No public display.

### 3. Yahoo chart API (query2.finance.yahoo.com /v8/finance/chart)

- **Terms as documented in 02-data-feasibility.md:** $0, no key. "Yahoo terms:
  personal use only, automated access not granted; yfinance README says the
  same." Throttling unpublished, at Yahoo's sole discretion; 429s common under
  loops (one reported cutoff ≈950 requests/day). Near-real-time intraday bars;
  endpoint changes have broken consumers before (Jan 2023, Jul 2023, May 2025
  incidents). Yahoo options chains are separately documented as silently
  unreliable (OI ≈ 0 across the ATM band on large ETFs; unreliable IV on
  illiquid strikes) — flag F5 in 02-data-feasibility.md. The limits/breakage
  history in 02-data-feasibility.md is drawn from third-party reviews
  (stockmarketstack.com, Massive's comparison page, yfinance docs).
- **What the current system actually uses it for:** price bars and history —
  `fetch_data.py` (NVDA hourly + 10-year daily), baked into the Worker/chart;
  probed working multi-symbol 2026-11-27. It does **not** supply the desk's
  options decisions, and must not be extended to options chains (flag F5).
- **RULING: INTERNAL-ONLY.** Personal-use terms do not establish public-display
  permission. Bars may inform internal work and the values already baked into
  the existing chart are flagged for review under rule (a) — no NEW public
  display (new symbols, new endpoints, fetch-through quote/chain routes) may
  be built on this source without re-verification. Keep request volume low,
  cache on our side, and never make it the only source for anything
  load-bearing.

### 4. Finnhub free

- **Terms as documented in 02-data-feasibility.md:** $0. 60 calls/min, 30/s
  burst cap, no daily cap; WebSocket 50 symbols; earnings calendar ~1-month
  window; news ~1 year. Quotes real-time (IEX feed — a small single-digit share
  of US volume, so the last trade on an illiquid name can be minutes old while
  the timestamp says now; flag F6). "Personal-use license on all self-serve
  plans; display on a personal site is the grey zone every cheap vendor
  shares." No usable options product: current pricing tables list no options
  plan at any tier; `/stock/candle` is marked Premium in current docs (the
  stack does not depend on it). **Evidence caveat:** the tier contents, limits,
  and licensing in 02-data-feasibility.md come from three third-party reads of
  Finnhub pricing (stockmarketstack.com 2026-09-14, alltradingtools.com
  2026-10-08, fshy.ajam.dev 2026-11-19), not from Finnhub's own terms read
  directly; Sol's review also notes no authenticated Finnhub probe exists in
  the packet and no Finnhub key exists on the VM — Finnhub is integrated in
  the watch's history per 02-data-feasibility.md, but its scriptable
  dependency status should be re-confirmed before new build work leans on it.
- **What the current system actually uses it for:** real-time US quotes,
  company news, earnings calendar, EPS surprises, recommendation trends,
  price targets, profile, key metrics, reported financials, peers — the core
  of the $0 quotes/calendar/fundamentals stack.
- **RULING: INTERNAL-ONLY.** The documented personal-use license does not
  establish permission for new public display on a public site or its public
  JSON endpoints. Values may inform editions, scans, and agent judgment. Any
  new public surface fed by Finnhub requires re-verification against Finnhub's
  own terms first.

### 5. Tradier API

- **Terms as documented in 02-data-feasibility.md:** $0 with a Tradier
  Brokerage account (Lite plan $0/mo; API not billed separately); no account →
  sandbox only. Production: real-time quotes and option chains with Greeks
  (some index data 15-min delayed), even on an unfunded account per field
  reports; sandbox 15-min delayed. "Brokerage-customer data license — for his
  own use; not a redistribution license." REST rate limits not prominently
  published; personal use without Partner status. Field report (Jul 2026):
  load-balanced nodes occasionally served a ~30-min-stale snapshot —
  cross-check timestamps. Terms in 02-data-feasibility.md rest on Tradier's
  docs plus a third-party field report (algodrill.app, verified against
  Tradier pages 2026-07-17).
- **What the current system actually uses it for:** nothing. No Tradier
  account exists. It is a candidate only: the sole $0 route to real-time
  chains with Greeks, at the cost of Jordan opening a brokerage account
  (a Jordan decision, not an agent decision).
- **Qualification attempt (2026-11-29, on Jordan's order to try the $0
  routes):** Atlas reached the Tradier signup form (auth.tradier.com/signup,
  via the developer portal; the legacy developer URL renders blank). The
  initial form requires a full legal name plus email/username/password —
  no SSN, financial, or identity-document fields at that step. Atlas did
  not submit: whose legal name goes on a brokerage's account is the
  owner's decision. Jordan decided the same day to create the account
  himself later ("Ill tackle the sign up on my end later"). Status:
  **pending Jordan's own signup**; the sandbox qualification test (does
  the sandbox chain return IV/Greeks and reach expiries beyond the
  nearest?) runs once the account exists. No account was created by
  Atlas, no token obtained.
- **RULING: INTERNAL-ONLY** (if an account is ever opened). The documented
  customer license is for his own use and is expressly not a redistribution
  license. No public display. Latency claims are per-feed and per-entitlement
  (production real-time / sandbox delayed) and must never be generalized to
  the whole stack.

### 6. MarketData.app

- **Terms as documented in 02-data-feasibility.md:** Free Forever $0; Starter
  $12/mo billed annually ($30 month-to-month); Trader $30/mo annual = real-time
  options. Full OPRA chains with IV + full Greeks and OI; stock
  quotes/candles; earnings endpoint. Free tier: 100 credits/day and 24-hour
  delayed options, a chain costing 1 credit per contract uncached (free tier
  cannot afford full chains). Starter: 10,000 credits/day, cached full chain
  = 1 credit, 15-min delayed options, real-time stocks (non-pro). "All plans
  below Commercial ($333/mo) are internal use only, no redistribution."
  Tested quirk: self-serve keys work from one IP at a time; an IP change
  triggers a 5-min block. The 30-day trial serves prior-session EOD data
  (hands-on test 2026-11-25) — judge the product on the paid tier's spec, not
  the trial's data (flag F8). Pricing/credit terms in 02-data-feasibility.md
  come from MarketData.app's pricing page itself plus the optionsstack.com
  19-API comparison (vendor pages re-read 2026-11-24).
- **What the current system actually uses it for:** nothing. No subscription
  exists. It is the packet's default cheap options upgrade candidate
  ($12/mo annual) — a Jordan spending decision, entered in the project costs
  ledger before it is incurred if ever approved (see
  `hidden_files/PROJECT-COSTS.md`).
- **RULING: INTERNAL-ONLY.** The documented term is explicit: below the
  Commercial plan the data is internal use only, with no redistribution.
  A subscription would solve coverage; it would not create any public-display
  permission. No public display on the public site or its public JSON
  endpoints under Free, Starter, or Trader terms as documented.

### 7. Massive (formerly Polygon.io)

- **Terms as documented in 02-data-feasibility.md:** Basic $0; Options Starter
  $29/mo ($24 annual); Stocks is a separate subscription. Basic: EOD options
  aggregates, no Greeks, 5 calls/min. Starter/Developer: 15-min delayed
  options snapshots with Greeks + IV, unlimited calls; real-time only on
  Advanced ($199/mo). "Personal-use pricing on individual plans;
  business/redistribution plans are $999+/mo." Terms in
  02-data-feasibility.md come from the optionsstack.com 19-API comparison
  (vendor pages re-read 2026-11-24) — a third-party summary, not Massive's
  own terms read directly.
- **What the current system actually uses it for:** nothing. No subscription
  exists. It appears in the $0 stack design only as a possible third-leg EOD
  backup (Basic aggregates) and as the more expensive alternative options
  upgrade to MarketData.app Starter.
- **RULING: INTERNAL-ONLY.** Individual-plan pricing as documented is
  personal-use; redistribution belongs to $999+/mo business plans this
  project does not hold. No public display.

### 8. SEC EDGAR

- **Terms as documented in 02-data-feasibility.md:** $0, no key. Fair access:
  ≤10 req/s, descriptive User-Agent required. Filings appear within minutes
  of submission. "US government source; no redistribution restriction. The one
  clean license in this whole report." Probed 2026-11-27: HTTP 200 with a
  descriptive UA; full submissions history returned.
- **What the current system actually uses it for:** filings and fundamental
  ground truth — 8-K/10-Q/10-K full text, submissions history, company-concept
  standardized financials (XBRL); the formulation's primary-source verification
  route for load-bearing facts.
- **RULING: PUBLIC-DISPLAY-OK.** Filing facts, filing text excerpts, and
  XBRL-derived financials sourced from EDGAR may be displayed on the public
  site and its public JSON endpoints. Respect the fair-access limits (≤10
  req/s, descriptive UA) on every fetcher.

### 9. FRED (Federal Reserve Economic Data) / TreasuryDirect

- **Terms as documented in 02-data-feasibility.md:** $0 (API key free;
  fredgraph CSV keyless — probed 2026-11-27, HTTP 200, current values
  returned). Generous limits; API key raises JSON limits. Daily cadence (some
  series monthly). "Free with attribution; a few third-party series carry
  their own terms."
- **What the current system actually uses it for:** macro series (rates, CPI,
  payrolls, and related series) and daily Treasury par yields — the primary
  macro input to editions and the risk-free rate used in desk/research math.
- **RULING: PUBLIC-DISPLAY-OK, with attribution.** FRED/Treasury values may be
  displayed publicly with source attribution and the series' as-of date. The
  exception travels with the rule: a third-party series redistributed through
  FRED that carries its own terms is INTERNAL-ONLY until that series' terms
  are checked; when in doubt, display the FRED series ID and value date, not
  a republished third-party table.

## Summary table

| Source | Ruling | Public display? |
|---|---|---|
| Nasdaq delayed options-chain API | NOT-ESTABLISHED | No — treat as internal-only |
| CBOE delayed chain | NOT-ESTABLISHED (opportunistic-only) | No |
| Yahoo chart API | INTERNAL-ONLY | No new display |
| Finnhub free | INTERNAL-ONLY | No new display |
| Tradier | INTERNAL-ONLY (no account held) | No |
| MarketData.app | INTERNAL-ONLY (no subscription held) | No |
| Massive / Polygon | INTERNAL-ONLY (no subscription held) | No |
| SEC EDGAR | PUBLIC-DISPLAY-OK | Yes (fair-access limits apply) |
| FRED / TreasuryDirect | PUBLIC-DISPLAY-OK (with attribution) | Yes, except own-terms third-party series |

Only EDGAR and FRED clear public display on the terms documented in
02-data-feasibility.md. Every options source in the current and candidate
stack is internal-only or not-established for display. Any build that needs a
public options, quote, or chain surface must first produce a dated
re-verification against the chosen provider's own terms and amend this
register — the build does not proceed on a third-party summary.

## Amendment rule

An amendment must state: the source, the provider's own terms page/document
relied on (not a reviewer summary), the date read, the exact fields and
audience cleared, and the new ruling. Until such an amendment exists, the
rulings above govern.
