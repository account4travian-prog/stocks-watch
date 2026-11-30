# 02 — Data Feasibility: what we can actually pipe into the site

Seat: data-feasibility, site-evolution fleet · Date: 2026-11-27
Method: live probes from the VM (this machine, today, market open) + vendor pricing/docs pages
as read by dated third-party reviewers (Nov 2026) + our own operating history with Finnhub,
the Nasdaq API, and Yahoo. Vendor claims are marked **[vendor claim]**; everything else is
either probed here or reported by a named reviewer with a check date.

## Headline findings

1. **The $0 stack can already do multi-symbol quotes, earnings calendar, and fundamentals.**
   Finnhub free (already integrated) covers quotes/earnings/recommendations/targets at
   60 calls/min; the Nasdaq calendar API (probed today) gives a free per-day earnings
   calendar with consensus EPS; EDGAR and FRED are free and unrestricted enough for us.
2. **Options is the hard part — and the current Nasdaq chain is shallower than it looks.**
   Probed today: one Nasdaq chain call returns **only the nearest 1–2 expiry groups**
   (NVDA: Nov 27 + Nov 30; RBRK: Nov 27 only), with bid/ask/volume/open interest but
   **no IV and no Greeks**. Fine for the desk's near-dated spread sketches; not enough
   for choosing structures 30–45 days out or for any IV-based ranking.
3. **CBOE's free delayed chain is the richest $0 options source (IV, all Greeks, OI, all
   expiries) — but it is BLOCKED from this VM** (HTTP 403 bot wall, probed today, matching
   the desk's earlier 403). It works from ordinary/residential IPs per multiple public
   projects. Untested from Jordan's PC; that test decides whether it's usable at all.
4. **One cheap subscription fixes options properly:** MarketData.app Starter
   ($12/mo billed annually, $30 month-to-month) or Massive (ex-Polygon) Options Starter
   ($29/mo, $24 annual) — both give 15-minute-delayed full chains **with IV and Greeks**.
   A $0 alternative exists if Jordan opens a Tradier Lite brokerage account (real-time
   chains + Greeks, API free to account holders) — the cost is a brokerage relationship,
   not money.
5. **Finnhub has no usable options product for us.** Current pricing tables (checked
   Oct–Nov 2026 by two reviewers) list no options plan at any tier; one 2025 third-party
   analysis claims a premium basic chain endpoint exists. Either way: not free, no Greeks.
   Do not plan options features on Finnhub.
6. **Freshness is a cron-cadence problem, not a Workers problem.** All candidate sources
   support a 15-minute refresh cycle for a watchlist of ~25 names inside free limits.
   Nothing at $0–$30/mo gives true real-time options quotes except broker-account APIs
   (Tradier/tastytrade) — everything else options is 15-min delayed or worse, and the
   site must say so wherever a chain is shown.

## Live probes from this VM — Fri 2026-11-27 (market open, early close day)

| Probe | Result |
|---|---|
| Nasdaq chain, NVDA (`limit=400` and `limit=9999`) | HTTP 200, ~89 KB, identical either way. 218 records total: strike rows for **Nov 27 and Nov 30 expiries only**. Fields per side: last, change, bid, ask, volume, open interest. **No IV, no Greeks.** Illiquid rows carry `'--'` placeholders (e.g. far-OTM call bid `'--'`). |
| Nasdaq chain, RBRK / MDB | RBRK: 78 records, **Nov 27 expiry only** (Dec 4 not reachable in one call today). MDB: 101 records. Per-symbol cost ≈ 1 call, ~1–3 s, 10–90 KB — polling 25 names is trivial bandwidth; the limit is shallowness, not volume. |
| Nasdaq earnings calendar (`/api/calendar/earnings?date=2026-12-01`) | HTTP 200 with no key. Rows include symbol, company, market cap, fiscal quarter, **consensus EPS forecast, # of estimates**, last-year EPS/date, time (pre/post). One call per day → a week of calendar = 5 calls. This is the same source the catalyst scans already use. |
| CBOE delayed chain (`cdn.cboe.com/.../options/NVDA.json`) | **HTTP 403** (Cloudflare-style block page) from the VM, with and without redirect-following, browser UA. Matches the desk's earlier CBOE 403 (Yahoo options was 401 the same day). Not reachable from current infrastructure. |
| Yahoo chart endpoint (`query2.finance.yahoo.com/v8/finance/chart/MDB`) | HTTP 200, live session data. Confirms the existing `fetch_data.py` route (NVDA hourly + 10-yr daily) generalizes to other symbols from this VM today. |
| SEC EDGAR (`data.sec.gov/submissions/CIK0001045810.json`) | HTTP 200 with a descriptive UA. Full submissions history (1,005 recent-form rows). No key. |
| FRED (`fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10`) | HTTP 200, **no key needed** for the CSV graph endpoint; current values returned (DGS10 4.91–4.92 for Nov 20–24). |
| Stooq quote CSV (`stooq.com/q/l/?s=nvda.us&f=...`) | Returned Stooq's HTML "page does not exist" — the keyless quote endpoint no longer serves from here. See Stooq section: as of early 2026 Stooq requires a free CAPTCHA-obtained API key for CSV downloads and enforces an unpublished daily IP quota. |

## Source-by-source table

| Source | Data we'd use | Cost | Limits | Latency | ToS / republication risk | Verdict |
|---|---|---|---|---|---|---|
| **Finnhub free** (in use) | Real-time US quotes, company news, earnings calendar, EPS surprises, recommendation trends, price targets, profile, key metrics, reported financials, peers | $0 | 60 calls/min, 30/s burst cap, no daily cap; WebSocket 50 symbols; earnings calendar ~1-month window; news ~1 yr | Quotes real-time (IEX feed — see flag F6) | Personal-use license on all self-serve plans; display on a personal site is the grey zone every cheap vendor shares | **Core of the $0 stack** for quotes/calendar/fundamentals. No options, and candles are premium-marked in current docs (our candles come from Yahoo — no dependency) |
| **Nasdaq website API** (in use) | Delayed option chains (bid/ask/vol/OI), earnings calendar, quote info | $0, no key | No published limit; undocumented endpoint behind nasdaq.com. Observed: chain call returns nearest 1–2 expiry groups only | Delayed (website display feed, ~15-min class) | No license granted at all — it's their website's internal API. Scraping/redistribution not permitted by Nasdaq's data terms | **Keep for what it already does** (near-dated desk chains, calendar). Do not build deeper options features on it |
| **CBOE delayed quotes CDN** | Full option chains: bid/ask + sizes, **exchange-computed IV, delta/gamma/theta/vega/rho, OI, volume**, all expiries, one call per symbol; also VIX-family quotes | $0, no key | Undocumented CDN endpoint; no published limit | ~15-min delayed; OI is EOD (true of every source) | Cboe data policy requires a license for redistribution; endpoint is undocumented and can change/vanish | **Best $0 options data that exists — but 403-blocked from the VM.** Viable only if a fetch from Jordan's PC (residential IP) works; untested |
| **Yahoo Finance endpoints** (in use for bars) | Chart bars (intraday + 10-yr daily), quotes; via yfinance also chains/fundamentals | $0, no key | **Unpublished** throttling at Yahoo's sole discretion; 429s common under loops (one reported cutoff ≈950 requests/day) | Near-real-time intraday bars; options data delayed | Yahoo terms: personal use only, automated access not granted; yfinance README says the same. Breaks when Yahoo changes endpoints (Jan 2023, Jul 2023, May 2025 incidents) | **Keep for bars/history** (probed working multi-symbol). Never the only source for anything load-bearing; do not use its options chains for decisions (flag F5) |
| **Stooq** | EOD daily OHLCV (decades), indices/FX/commodities | $0 | Now needs a free API key obtained via CAPTCHA (since early 2026); unpublished daily IP quota; over-quota or bot-flagged requests return an HTML page with HTTP 200 | End-of-day only | No license published; hobbyist-grade | **Backup EOD source only.** The silent-HTML failure mode makes it unsafe unattended without a header check |
| **SEC EDGAR** | Filings (8-K/10-Q/10-K full text), submissions history, company-concept standardized financials (XBRL frames/companyconcept APIs) | $0, no key | Fair access: ≤10 req/s, descriptive UA required | Filings appear within minutes of submission | US government source; no redistribution restriction. The one clean license in this whole report | **Primary for filings/fundamental ground truth.** Already the formulation's verification route |
| **FRED / TreasuryDirect** | Macro series (rates, CPI, payrolls…), daily Treasury par yields | $0 (API key free; fredgraph CSV keyless — probed) | Generous; API key raises JSON limits | Daily (some series monthly) | Free with attribution; a few third-party series carry their own terms | **Primary for macro.** No issues |
| **Massive (formerly Polygon.io)** | Options snapshots with **Greeks + IV** (Starter+), stock snapshots/bars; free Basic = EOD options aggregates, no Greeks | Basic $0; Options Starter **$29/mo ($24 annual)**; Stocks is a *separate* subscription | Basic: 5 calls/min. Paid: unlimited calls | Basic EOD; Starter/Developer 15-min delayed; real-time only on Advanced ($199) | Personal-use pricing on individual plans; business/redistribution plans are $999+/mo | **The robust cheap options upgrade.** Vendor-grade API, published limits. $29/mo is at the top of "cheap" for this project |
| **MarketData.app** | Full OPRA chains with **IV + full Greeks**, OI; stock quotes/candles; earnings endpoint | Free Forever $0; Starter **$12/mo annual ($30 monthly)**; Trader $30/mo annual = real-time options | Free: 100 credits/day and **24-h delayed** options (a chain costs 1 credit *per contract* uncached — free tier can't afford full chains). Starter: 10,000 credits/day, cached full chain = 1 credit, 15-min delayed options, real-time stocks (non-pro) | See limits | All plans below Commercial ($333/mo) are **internal use only, no redistribution**. Tested quirk: self-serve keys work from one IP at a time; an IP change triggers a 5-min block — verify VM egress IP stability in the trial | **Cheapest real options upgrade ($12/mo annual).** Trial first (the 30-day trial serves prior-session EOD data, per a Nov 25, 2026 hands-on test — judge it on the paid tier's spec, not the trial's data) |
| **Tradier API** | **Real-time** quotes, option chains **with Greeks**, expirations/strikes, historical bars, market calendar | $0 with a Tradier Brokerage account (Lite plan $0/mo; API not billed separately). No account → sandbox only | REST rate limits not prominently published; personal use without Partner status | **Production: real-time** (some index data 15-min delayed), even on an unfunded account per field reports. Sandbox: 15-min delayed | Brokerage-customer data license — for his own use; not a redistribution license | **Best $0 options data if Jordan opens the account.** Real-time + Greeks beats every delayed vendor. Costs: KYC, another brokerage relationship. Observed quirk (field report, Jul 2026): load-balanced nodes occasionally served a ~30-min-stale snapshot — cross-check timestamps |
| **tastytrade Open API** | Real-time quotes, chains with Greeks + IV rank/percentile (their market-metrics are genuinely differentiated for options decisions) | $0 with a **funded** tastytrade account | OAuth2 app registration; 15-min access tokens | Real-time (dxFeed) | Customer API terms; personal use | Capable, but **sandbox has no market data (returns 502)** — can't evaluate without funding an account. Heavier lift than Tradier for the same job; second choice |
| **Alpaca Market Data** | Stock quotes/bars (IEX), options chain snapshots **with Greeks + IV** | Basic $0; Algo Trader Plus $99/mo | Basic: 200 calls/min, 30 WS stock symbols / 200 option quotes; recent-data window stops 15 min before now | Basic stocks: IEX real-time / SIP 15-min delayed. **Basic options: "indicative" feed — quotes modified, not real OPRA** | Personal Trading API plans | Free options data is explicitly *indicative* — fine for browsing contracts, **misleading for pricing decisions** (flag F3). $99/mo is out of budget. Not recommended |
| **ThetaData** | Options snapshots/streaming with IV + Greeks; free tier = EOD options (1-day delay, from Jun 2023) per its docs | Free EOD; Value **$40/mo** (real-time snapshots), Standard $80 (streaming + 1st-order Greeks from this tier per comparison table) | Requires running their local "Theta Terminal" app | Real-time on paid tiers | Personal plans | Cheapest *real-time* options snapshots from a pure data vendor, but $40/mo + a local terminal process is a poor fit for the VM-cron architecture. Note only |
| **EODHD options add-on** | EOD option chains with IV + Greeks | $39.99/mo add-on | — | End-of-day only | Personal plans | EOD-only at $40 loses to MarketData.app Starter at $12 (15-min delayed). Note only |
| **Alpha Vantage** | Realtime + historical options chains with Greeks (Premium) | Free key excludes options (25 req/day); Premium from $49.99/mo | 75 req/min at entry Premium | Real-time (after an entitlement step) | Personal plans | Out of budget; free tier useful only as a low-volume stock/fundamentals backup. Note only |

## Notes on individual sources

**Finnhub free (already integrated).** 60 calls/min with no daily cap is plenty: a 25-name
watchlist quote sweep is 25 calls; even a 5-minute refresh cadence across market hours is
~2,000 calls/day against a ~23,000/day theoretical budget at 60/min over 6.5 hours. Free
tier also includes the earnings calendar (~1-month forward window), EPS surprises (last 4
quarters), recommendation trends, consensus price target, company news (1 yr), profile,
key metrics, and as-reported financials — i.e., most of what a "choose investments" page
needs outside options. Two cautions: (a) the `/stock/candle` endpoint is marked Premium
in Finnhub's current docs per two independent Nov-2026 reviews — our stack doesn't depend
on it (bars come from Yahoo), and shouldn't start to; (b) paid packs start at $49.99/mo
*billed quarterly* and buy history/limits, not options — there is no Finnhub upgrade that
helps this project.

**Nasdaq website API (already integrated).** Reliability from our own history: it has
served the desk daily since Nov 24 without a failure, including on names with no weeklies
(RY fell back to the Dec 18 monthly in the catalyst scan). But today's probe pins down its
ceiling: **one call = nearest 1–2 expiry groups**. The Dec 1–3 T-015 names work because
their prints sit inside that window; a standing "show me 30–45 DTE structures" feature
does not. Fields are bid/ask/last/change/volume/OI per side — enough to sketch a spread's
debit and max loss (as the desk and the RBRK rehearsal already do), never enough to rank
by IV or probability. Also expect `'--'` placeholders and occasionally crossed/stale
near-expiry rows (the desk already floors half-spreads at $0 on crossed quotes rather
than inventing prices — keep that rule).

**CBOE delayed quotes.** On paper this is the $0 answer for options: one unauthenticated
call per symbol returns the *entire* chain — every expiry, exchange-computed IV and all
Greeks, real OI — and multiple public projects (chain archives, GEX calculators, an MCP
options cockpit) run on it daily. From this VM it is simply unreachable (403 today; 403
when the desk tried). The difference is almost certainly egress-IP class (datacenter vs
residential). If the fleet wants it, the test is: fetch `cdn.cboe.com/.../options/NVDA.json`
from Jordan's PC. If that works, a PC-side fetch step could feed the VM — but that adds a
PC dependency to a pipeline that currently has none, and CBOE can tighten the wall at any
time. Treat as opportunistic enrichment, never as the primary chain source.

**Yahoo.** The chart endpoint is load-bearing today (hourly + 10-yr history) and probed
healthy for a second symbol. Its failure mode is the risk: unpublished throttles, endpoint
changes that break everyone at once, and ToS that grant personal use only. Mitigation is
architectural, not legal: cache bars on our side (we already bake them into the worker),
keep request volume low (2 calls per symbol per refresh, not per page view), and keep
Stooq/Finnhub-priced fallbacks warm. Do **not** extend Yahoo usage to its options chains:
independent reports document Yahoo returning OI ≈ 0 across the ATM band for large ETFs
and unreliable IV on illiquid strikes — silent wrongness, the worst kind (flag F5).

**Broker-account APIs (Tradier / tastytrade).** These are the only routes to *real-time*
chains with Greeks at $0, because the data fee is bundled into the brokerage relationship.
Tradier is the lighter lift: $0-minimum account, Lite plan $0/mo, production API real-time
even unfunded (field-verified Jul 2026), chains with `greeks=true` in one call, plus a
15-min-delayed sandbox for development *before* any account exists. tastytrade's data is
arguably better for options decisions (IV rank/percentile in market-metrics) but its
sandbox serves no market data at all, and access requires a *funded* account + OAuth app
registration. Both are owner decisions (new financial accounts), not agent decisions.
Webull has no official API — only unofficial libraries that
ride logged-in app endpoints; fragile and ToS-hostile. Not recommended as infrastructure.

**Earnings/catalyst calendars.** Ranked: (1) **Nasdaq calendar API** — free, keyless,
probed today, carries consensus EPS + estimate counts + market cap; cost is one call per
day of coverage. (2) **Finnhub earnings calendar** — free, one call covers a date range
(~1-month window on free), includes EPS *and revenue* estimates; good cross-check, and
it's already how the watch confirms dates. (3) Paid/confirmatory (Earnings Whispers,
Zacks) — not needed at this scale. Company IR pages remain the tiebreaker for
load-bearing dates (the catalyst scans' standing rule). No change needed here — just
point the existing two sources at a watchlist instead of one symbol.

## Recommended data stack

### At $0 (no new accounts, no new subscriptions)

| Function | Primary | Backup / cross-check | Cadence the limits allow |
|---|---|---|---|
| Multi-symbol quotes | **Finnhub free** `/quote` per symbol (real-time, IEX) | Yahoo chart meta (regular-market price) | 25 names every 5 min in market hours ≈ 25 calls/cycle vs 60/min cap |
| Bars & history (charts, trend layer) | **Yahoo chart endpoint** (in production today) | Stooq EOD (with CAPTCHA key + header validation); Massive Basic EOD aggregates (5 calls/min) as a third leg | Daily bake + intraday hourly refresh, as today |
| Earnings / catalyst calendar | **Nasdaq calendar API** (per-day calls) | Finnhub `/calendar/earnings` range call; IR page for load-bearing dates | One sweep each morning covers the next 2 weeks for the whole watchlist |
| Options chains (near-dated only) | **Nasdaq delayed API** — bid/ask/OI for nearest 1–2 expiries; spreads sketched at mid ± cost model, labeled delayed | CBOE **if** the PC fetch test passes (adds IV/Greeks/all expiries) | Per-name on demand or 15-min cycle for a handful of active names |
| IV / Greeks at $0 | **Compute in-house** (Black-Scholes on Nasdaq mids + Finnhub spot + FRED rate) and label "computed from delayed quotes" — or omit | CBOE exchange values if reachable | — |
| Fundamentals | **Finnhub free** (profile, metric, financials-reported, recommendation, price-target) | **EDGAR** companyconcept XBRL for primary-source financials | Daily/weekly refresh; financials change quarterly |
| Filings & catalysts | **EDGAR** full-text + submissions feed per CIK | Finnhub `/stock/filings` index | Poll a watchlist's CIKs a few times/day |
| Macro | **FRED** (CSV keyless / API with free key) + TreasuryDirect yields | Finnhub economic calendar (free tier partial) | Daily |

What $0 cannot honestly do: rank options by IV, show structures beyond the nearest two
expiries, or call anything options-related "live." The site copy must carry the delay and
the expiry-window limit on every options surface.

### At "cheap" (pick ONE — do not stack subscriptions)

| Option | Cost | What it unlocks | Why / why not |
|---|---|---|---|
| **MarketData.app Starter** | **$12/mo billed annually** ($30 month-to-month) | 15-min-delayed **full chains with IV + full Greeks** for every expiry; 10,000 credits/day with cached-chain = 1 credit; real-time stock quotes; earnings endpoint | Cheapest complete fix for the options gap. Risks: internal-use-only license (fine for a personal site, not a product); one-IP-at-a-time key rule — trial it from the VM before paying to confirm the egress IP is stable |
| **Massive Options Starter** | $29/mo ($24 annual) | Same class of data (15-min delayed snapshots, Greeks + IV, unlimited calls, flat files) from the largest retail vendor; stocks cost extra if wanted | More robust vendor, published limits, better history (2 yrs included). ~2.5× the price of MarketData.app for roughly the same decision value at our scale |
| **Tradier Lite account** | $0/mo (account opening; KYC) | **Real-time** chains with Greeks + real-time quotes — the only real-time option in budget | Best data per dollar by far. The price is Jordan opening a brokerage account he may not otherwise want; data is licensed for his own use. Sandbox lets us build/test before he decides |

Recommendation: **build the $0 stack now** (it covers quotes, calendar, fundamentals, and
near-dated spread sketching across a watchlist), and treat the options upgrade as a single
decision for Jordan: MarketData.app Starter ($12/mo annual) as the default pick, Tradier
if he'd rather open an account than pay a subscription. Everything else priced above
($40–$199/mo: ThetaData, EODHD options, Alpha Vantage Premium, Alpaca Plus, Massive
Advanced) buys real-time or history this project doesn't need at $100–$500 scale.

## Flags — what would make options decision support misleading

- **F1. Delayed chains wearing live clothes.** Every $0–$29 options source here is
  15-minute delayed (Nasdaq/CBOE/Massive Starter/MarketData.app Starter), 24-hour delayed
  (MarketData.app free), or EOD. A chain rendered without its timestamp and delay class
  will be read as executable. The desk already labels Nasdaq entries "mark-based
  simulations"; the site needs the same label discipline on every options surface.
- **F2. Stale/crossed quotes inside the Nasdaq feed.** Observed in production: crossed
  near-expiry quotes, `'--'` placeholders on illiquid rows. A mid computed from a crossed
  or hours-old quote produces a confident, wrong debit. Any spread sketch must show the
  quote time and refuse (or visibly degrade) when bid/ask is crossed or missing.
- **F3. "Indicative" options quotes (Alpaca free).** Alpaca's own docs call the free
  options feed *indicative* — prices modified from the real OPRA feed. Fine for contract
  discovery; presenting its bid/ask as the market would misstate every spread's cost.
- **F4. Computed Greeks on delayed inputs.** If we Black-Scholes our own IV/Greeks from
  Nasdaq mids (the $0 path), the outputs inherit the quote delay *and* mid-price error on
  wide spreads — deep-OTM contracts with $0.30-wide markets can yield IVs off by tens of
  points. Label as computed, suppress on wide/crossed markets, never rank candidates by
  computed IV alone.
- **F5. Yahoo options chains.** Documented silent failures (OI ≈ 0 across the ATM band on
  large ETFs; unreliable IV on illiquid strikes). A max-pain or OI-wall feature built on
  Yahoo would sometimes be built on zeros. Do not use.
- **F6. "Real-time" single-exchange quotes.** Finnhub free quotes are real-time but
  IEX-sourced; IEX is a small single-digit share of US volume, so the last trade on an
  illiquid name can be minutes old while the timestamp says now. Fine for NVDA-class
  names; for thin watchlist names, show the trade time, not just the price.
- **F7. Open interest is yesterday's number everywhere.** OI is tallied by the OCC
  overnight; no feed at any price updates it intraday. Any "positioning" display is
  as-of this morning — say so, or a same-day OI wall will be mistaken for live flow.
- **F8. Trial-tier mirage.** MarketData.app's 30-day trial serves prior-session EOD data
  (hands-on tested Nov 25, 2026) and Massive Basic is EOD-only: evaluating either trial
  intraday will make the paid product look worse (or, if unnoticed, make stale data look
  current). Judge trials by spec + one controlled timestamp check at the close.

## Open tests before building on any of this

1. **CBOE from Jordan's PC** — one fetch decides whether the richest free chain source
   exists for us at all. (VM result today: 403.)
2. **MarketData.app trial from the VM** — confirms the one-IP rule doesn't bite our
   egress, and that cached-chain mode returns full chains for 1 credit as documented.
3. **Nasdaq chain window** — confirm the 1–2-expiry window is stable behavior (re-probe
   on a name with monthly-only expiries, e.g. RY, mid-cycle) so features are designed
   against the real window, not today's sample.
4. **Tradier sandbox** — build/test the chain integration on delayed sandbox data at $0,
   so Jordan's account decision is the only remaining step if the fleet picks that route.

## Sources (checked 2026-11-27 unless noted)

- Live probes from this VM: Nasdaq option-chain + earnings-calendar APIs, CBOE CDN,
  Yahoo query2 chart, EDGAR submissions, FRED fredgraph, Stooq CSV (commands and outputs
  in this run's record).
- Finnhub tier contents/limits: Finnhub pricing as read by stockmarketstack.com
  (2026-09-14), alltradingtools.com (checked 2026-10-08), fshy.ajam.dev (checked
  2026-11-19) — three reads agree on 60/min, no daily cap, personal-use licensing, no
  options product in the tables.
- Options API pricing/latency: optionsstack.com 19-API comparison (vendor pages re-read
  2026-11-24) — Massive, MarketData.app, ThetaData, EODHD, Alpha Vantage, Alpaca,
  Tradier rows; MarketData.app pricing page itself (credits, delays, cached chains).
- Tradier: Tradier docs (environments table: production real-time / sandbox 15-min
  delayed; personal use without Partner status) + algodrill.app field report (verified
  against Tradier pages 2026-07-17; stale-node observation).
- tastytrade: developer docs via aistocktradingbots.com (Oct 2026 doc updates; sandbox
  market-data 502) + tastytrade.com Open API/MCP page (real-time chains with Greeks).
- Alpaca: docs.alpaca.markets market-data page (Basic vs Algo Trader Plus tables;
  indicative options feed) + narwhalapi.com review (read 2026-11-15).
- CBOE field coverage/reliability: three public codebases using the delayed-quotes CDN
  in production (chain archive + cross-check tooling; GEX snapshot write-up,
  davidduncan.org) — all describe 15-min delay, full Greeks/OI, undocumented endpoint.
- Yahoo: stockmarketstack.com yfinance review (updated 2026-10-09) + Massive's comparison
  page (breakage history, unpublished limits) + yfinance docs.
- Stooq: financialliterature.com Stooq reference (updated 2026-11-22; CAPTCHA key,
  unpublished daily IP limit, HTML-instead-of-CSV failure mode) + APIs.io provider page.
