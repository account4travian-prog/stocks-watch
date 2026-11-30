# Arm 3 — Pricing: Databento historical, XNAS.ITCH `statistics`, NVDA, 2019-01-01 → 2025-12-31

Scope: dataset `XNAS.ITCH` (Nasdaq TotalView-ITCH), schema `statistics`, one symbol (NVDA),
2019-01-01 (warm-up) through 2025-12-31. Spend during this research: $0. No account, no API key,
no sign-up, no credential-gated estimator call was made. All sources below are public pages
actually opened with browser.open on 2026-11-28.

Labels: **DOCUMENTED** = stated on a Databento page opened for this arm (URL given).
**NOT FOUND** = searched for, not present in the public pages opened.
**ASSUMED** = my input to an estimate, with its basis stated. It is not a Databento figure.

---

## 1. Documented historical pricing model

**DOCUMENTED — billed per GB of uncompressed binary size, NOT per record and NOT per million records.**

- "All of our data is priced ($/GB) by the data's uncompressed size (GB) in binary encoding."
  CSV/JSON transcoding is free; compression choice does not affect cost; cost is
  "consistently proportional to the number of data records consumed" only because record
  size is fixed per schema.
  Source: https://databento.com/pricing?ref=alpaca.markets (Pricing page, FAQ section)
- "Historical data is priced in $/GB. Every month, you pay only for the historical data that
  you've used. There is no monthly subscription fee for usage-based historical data."
  "Historical data is billed per byte consumed. Databento meters data by its uncompressed
  size in binary encoding."
  Source: https://databento.com/docs/faqs/usage-pricing-and-data-credits
- Same model in the Historical API docs: "Databento only charges for the data that you use.
  You can find rates (per GB) for the various datasets… We meter the data by its uncompressed
  size in binary encoding." Streaming is billed per outbound byte actually sent; a batch
  download is billed once and may be re-downloaded for 30 days at no extra charge.
  "You will only be billed for usage of time series data. Access to metadata, symbology, and
  account management is free."
  Source: https://databento.com/docs/api-historical/metadata/metadata-get-cost
  (Historical API reference, Metered pricing / Billing sections on that page)

**Does schema / dataset affect the rate? DOCUMENTED — YES.**
Unit price is per dataset × per schema × per feed mode, returned by
`metadata.list_unit_prices` as "unit prices in US dollars per gigabyte" keyed by schema.
Source: https://databento.com/docs/api-historical/metadata/metadata-get-cost
(`metadata.list_unit_prices` section on that page)

### Published rates actually found in public pages

| Rate | Value | Applies to | Label |
|---|---|---|---|
| US Equities historical, "from" floor | **from $0.40 / GB** | Databento US Equities service / Nasdaq TotalView-ITCH card: "Since 2018, 20,000+ symbols, Historical, from $0.40/GB" — a floor across schemas, NOT the `statistics` rate | DOCUMENTED — https://databento.com/stocks |
| `statistics`, historical mode | **$11.00 / GB** | **OPRA.PILLAR only** — this is the worked example dataset for `list_unit_prices` in the API docs (`dataset=OPRA.PILLAR` in every example on that page). It is NOT documented as the XNAS.ITCH rate and must not be transferred to XNAS.ITCH as a quote. | DOCUMENTED (for OPRA.PILLAR example) — https://databento.com/docs/api-historical/metadata/metadata-get-cost |
| `statistics`, historical-streaming | $11.00 / GB | Same OPRA.PILLAR example as above | DOCUMENTED (OPRA example) — same URL |
| `statistics`, live | $13.20 / GB | Same OPRA.PILLAR example; live is out of scope here | DOCUMENTED (OPRA example) — same URL |
| Highest schema rate in that same OPRA example (for a worst-case bound) | $600.00 / GB (`ohlcv-1d`, historical); $280.00 / GB (`trades`, `ohlcv-1s/1m`) | OPRA.PILLAR example only — used below only as a deliberate over-bound, not as an XNAS rate | DOCUMENTED (OPRA example) — same URL |
| XNAS.ITCH `statistics` historical $/GB | — | **NOT FOUND** in any public static page opened. The catalog page for Databento US Equities shows the usage-based tier only as "Pricing: Estimated - GB" with no number in the fetched text, and the Pricing page FAQ says: "You can find estimated pricing by searching for various datasets in our Data catalog. You can get exact pricing by customizing a specific download request with our Batch download tool. You can also programmatically get exact pricing through our various integration methods, like our APIs and client libraries." — i.e. the exact rate lives in the portal / authenticated API, not in static public docs. | NOT FOUND — https://databento.com/catalog/us-equities and https://databento.com/pricing?ref=alpaca.markets |

Dataset facts needed for scope:
- XNAS.ITCH available from **2018-05-01**, schemas include `Statistics`; so the full
  2019-01-01 → 2025-12-31 window is inside documented coverage. DOCUMENTED —
  https://databento.com/catalog/us-equities
- For XNAS.ITCH, the `statistics` schema publishes only three stat types: `1` Opening price,
  `11` Close price, `16` Uncrossing price (checkmarks for XNAS.ITCH in the by-dataset table).
  DOCUMENTED — https://databento.com/docs/schemas/statistics

Subscription alternatives (not required for historical usage-based): Databento US Equities
Standard $199/month, Plus $1,500/month (annual contract), Unlimited $4,000/month (annual
contract). DOCUMENTED — https://databento.com/catalog/us-equities

---

## 2. Metadata cost endpoint — `GET /metadata/get_cost`

Endpoint as documented: `GET https://hist.databento.com/v0/metadata.get_cost`
Source for everything in this section:
https://databento.com/docs/api-historical/metadata/metadata-get-cost

**Auth verdict: DOCUMENTED — an API key / account IS required to call it.**
- The page's Authentication section: "Databento uses API keys to authenticate requests. You
  can view and manage your keys on the API keys page of your portal. Each API key is a
  32-character string starting with `db-`. Our HTTP API authenticates requests using the HTTP
  basic auth scheme… Use your API key as the username and leave the password blank."
- Every `get_cost` example on the page authenticates: HTTP example
  `curl -G 'https://hist.databento.com/v0/metadata.get_cost' -u $YOUR_API_KEY: …`;
  Python example `client = db.Historical("$YOUR_API_KEY")`.
- The call itself is **free of charge once authenticated**: "Access to metadata, symbology,
  and account management is free" and "The metadata.get_cost endpoint can be used to
  determine cost before you request any data." (same page). Free-of-charge ≠ callable
  without credentials: at $0 with no account there is no key to present, so the endpoint
  cannot be called at all under this arm's limits. No unauthenticated / public variant is
  documented. (NOT FOUND: any public, key-less cost estimator for a scoped request.)

**Parameters (DOCUMENTED, HTTP variant on that page):**

| Parameter | Required | Notes |
|---|---|---|
| `dataset` | required | Dataset code, e.g. `XNAS.ITCH` |
| `start` | required | Inclusive start; ISO 8601 string or UNIX ns; UTC assumed |
| `symbols` | optional | Up to 2,000 symbols; `ALL_SYMBOLS` / omitted = all symbols |
| `schema` | optional, default `trades` | e.g. `statistics` |
| `end` | optional | Exclusive end; defaults to forward-filled `start` |
| `stype_in` | optional, default `raw_symbol` | `raw_symbol` / `instrument_id` / `parent` / `continuous` |
| `limit` | optional | Max records; none if unspecified |

Returns: a single `number` — "The cost in US dollars." It "respects any discounts provided
by flat rate plans" and "may be overstated unless the start and end are aligned to 10-minute
boundaries"; billed amount is based on actual bytes sent.
Worked examples on the page (GLBX.MDP3, not our scope): HTTP example returns `4.923090054095`;
Python example returns `2.587353944778`.

**Exactly what an account would unlock (precise blocker content):**
1. A `db-…` API key (portal → API keys page), obtained by signing up. With that key, at no
   charge to the metadata call itself, the account holder can call, for our exact scope
   (`dataset=XNAS.ITCH, symbols=NVDA, schema=statistics, start=2019-01-01, end=2026-01-01`):
   - `metadata.get_cost` → the exact USD quote for this request;
   - `metadata.get_record_count` → the exact record count (endpoint documented on the same
     page: `GET https://hist.databento.com/v0/metadata.get_record_count`);
   - `metadata.get_billable_size` → the exact billable (uncompressed binary) bytes;
   - `metadata.list_unit_prices` with `dataset=XNAS.ITCH` → the exact XNAS.ITCH
     `statistics` $/GB unit price that is NOT FOUND in static public docs.
2. The portal equivalents: Browse / dataset detail page (estimated quote) and the Data
   request page ("For a definitive quote, select and then customize your data request on
   the Data request page" — DOCUMENTED, https://databento.com/docs/faqs/usage-pricing-and-data-credits).
3. The $125 new-user credit (see §5), which is only issued upon signup.

Nothing else is needed: no subscription is required to get the quote — usage-based
historical has no monthly fee (DOCUMENTED, §1/§5).

---

## 3. Worked examples / record-volume evidence for `statistics`, one symbol

- **Per-symbol-per-day `statistics` record count for XNAS.ITCH: NOT FOUND.** No Databento
  page, example, or rate card opened states how many `statistics` records one symbol
  produces per day, per year, or for any sample request. `get_record_count` exists precisely
  to answer this, and it is credential-gated (§2).
- The only frequency evidence in public docs is indirect and DOCUMENTED:
  XNAS.ITCH `statistics` carries only stat types 1 (Opening price), 11 (Close price) and
  16 (Uncrossing price) — https://databento.com/docs/schemas/statistics — and the stocks
  page classifies `statistics` as "Daily: Daily stats with indicative open/close prices"
  — https://databento.com/stocks. That bounds the *kind* of events (open/close are
  once-per-session events; uncrossing is for auctions that are neither the official
  opening nor the official closing auction, per the same statistics page) but it does
  NOT state a count. Any number used below is therefore ASSUMED, with that basis.
- Record size: the official statistics field list (types/sizes per field) is DOCUMENTED at
  https://databento.com/docs/schemas/statistics, but Databento's schema page does not state
  a total record byte size. A total of **64 bytes** for the DBN `StatMsg` record (v1/v2;
  a v3 variant is 80 bytes) comes from the public `dbn` crate documentation summaries
  found in search (docs.rs / DeepWiki) — treated here as ASSUMED for the estimate, with
  both 64 B and 80 B carried through the arithmetic so the conclusion does not depend on it.
- `get_cost` worked examples exist only for GLBX.MDP3 (see §2); no XNAS.ITCH, NVDA, or
  `statistics` worked example with a dollar figure was found. NOT FOUND.

---

## 4. Result — classification

**(a) Exact scoped quote from public docs alone: NOT OBTAINABLE.** The XNAS.ITCH
`statistics` $/GB unit price is not published in static public docs (§1), and the only
documented exact-quote routes (`get_cost`, portal Data request page) require an account /
API key (§2).

**Primary deliverable: (c) precise blocker, supported by a (b) bounded documented-rate estimate.**

### (c) Blocker statement
At $0 and without an account, the exact cost of XNAS.ITCH / `statistics` / NVDA /
2019-01-01 → 2025-12-31 cannot be obtained, because (i) the dataset×schema unit price for
XNAS.ITCH is served only by the authenticated `metadata.list_unit_prices` API and the
portal catalog, and (ii) the exact record count / billable size for the scoped request is
served only by the authenticated `metadata.get_record_count` / `get_billable_size` /
`get_cost` endpoints. An account (signup → `db-…` API key) unlocks all four calls, which
are themselves free, plus the portal Data request page for a definitive quote, plus $125
of new-user credits. No subscription or payment is documented as required for those calls.

### (b) Bounded estimate (supporting evidence — every input labeled)

Inputs:
- Trading days, 2019–2025: **1,764 — ASSUMED** (252 trading days/yr × 7 yr, a round
  planning figure; the exact exchange calendar count was not taken from a Databento page).
- Records per symbol per day: **2 to 3 — ASSUMED.** Basis: DOCUMENTED stat-type set for
  XNAS.ITCH is only {1 Opening, 11 Close, 16 Uncrossing} (§3); 2 = open + close once per
  session, 3 = that plus one uncrossing record per day as a simple upper case.
- Total records: 1,764 × 2 = **3,528** to 1,764 × 3 = **5,292**.
- Record size: **64 B (80 B sensitivity) — ASSUMED** (see §3).
- Billable size: 3,528 × 64 B = 225,792 B = **0.000226 GB** to
  5,292 × 64 B = 338,688 B = **0.000339 GB** (GB = 10⁹ B, ASSUMED decimal; using GiB
  changes nothing at this scale). At 80 B: 0.000282–0.000423 GB.
  (Excludes any DBN file/metadata overhead — ASSUMED negligible; even a 100× overhead
  would not change the headline bound below.)

Arithmetic at each candidate rate (rate × billable GB):

| Rate used | Label | Cost at 64 B, 2/day | Cost at 64 B, 3/day |
|---|---|---|---|
| $0.40 / GB | DOCUMENTED floor, US Equities "from" (not the statistics rate) | $0.00009 | $0.00014 |
| $11.00 / GB | DOCUMENTED for OPRA.PILLAR `statistics` example only — illustrative, NOT the XNAS rate | $0.0025 | $0.0037 |
| $600.00 / GB | DOCUMENTED highest schema rate in the OPRA example (`ohlcv-1d`) — deliberate over-bound | $0.135 | $0.203 |

At 80 B and $600/GB and 3/day, the over-bound is $0.254.

**Headline: the scoped request is a sub-dollar request under every documented rate
examined — plausibly under $0.01 at statistics-like rates, and under ~$0.26 even at the
highest documented schema rate in the docs' own example table.** This is a bound, not a
quote: the true XNAS.ITCH `statistics` rate is NOT FOUND publicly, so the exact figure
remains behind the (c) blocker above. If an account is ever created, the documented $125
new-user credit would cover this scoped cost many times over (credit terms in §5).

---

## 5. Free credits, minimum charge, subscription requirement

- **Free credits: DOCUMENTED.** "All new users receive $125 in free credits upon signup.
  Credits can be used on historical data, or can be used towards the cost of the first
  month of a subscription plan. These credits are shared across your team and expire after
  6 months. Each team is eligible for one set of credits. Credits are automatically applied
  before any charges are made to the user."
  Source: https://databento.com/docs/faqs/usage-pricing-and-data-credits
  Also on the pricing page: "Sign up today and get $125 in free credits."
  Source: https://databento.com/pricing?ref=alpaca.markets
  Note: the credit requires signup — it is not available at $0-with-no-account in the
  sense of this arm's limits (no sign-ups were performed).
- **Free sample / free tier: NOT FOUND.** No permanently free tier and no free sample
  dataset for XNAS.ITCH historical data is documented on the pages opened; the $125
  signup credit is the only documented free mechanism. (Catalog product pages show
  "Sample data" previews for individual symbols, e.g. a few MBO rows — that is a web
  preview, not a documented free download of `statistics` data.)
- **Minimum charge for historical usage-based data: NOT FOUND.** No minimum per-request,
  per-month, or per-GB charge is stated in the pricing page or the usage-pricing FAQ
  opened. What IS documented is the opposite framing: "you pay only for the historical
  data that you've used" / "There is no monthly subscription fee for usage-based
  historical data."
  Sources: https://databento.com/docs/faqs/usage-pricing-and-data-credits ,
  https://databento.com/pricing?ref=alpaca.markets
- **Subscription requirement for historical data: DOCUMENTED — none.** Usage-based
  historical data is standalone ("Historical data only", "Pay as you go"); subscriptions
  (Standard/Plus/Unlimited) are for live data and included-history bundles. Live data
  "requires a Standard, Plus, or Unlimited subscription plan" — historical does not.
  Source: https://databento.com/docs/faqs/usage-pricing-and-data-credits

---

## Sources actually opened (browser.open)

1. https://databento.com/pricing?ref=alpaca.markets — pricing model, FAQ, $125 credit, where exact pricing lives
2. https://databento.com/docs/api-historical/metadata/metadata-get-cost — Historical API reference: authentication, metered pricing, `metadata.get_cost`, `metadata.get_record_count`, `metadata.list_unit_prices` (OPRA.PILLAR example)
3. https://databento.com/docs/faqs/usage-pricing-and-data-credits — $/GB model, no monthly fee, credits, definitive-quote route
4. https://databento.com/catalog/us-equities — XNAS.ITCH from 2018-05-01, schemas incl. Statistics, US Equities plan prices, "Estimated - GB" (no numeric rate)
5. https://databento.com/docs/schemas/statistics — statistics fields; XNAS.ITCH stat types {1, 11, 16}
6. https://databento.com/stocks — US Equities "Historical, from $0.40/GB"; statistics classified as Daily

Third-party pages were used only for search context (e.g. DBN record-size summaries);
no third-party rate was used as a Databento rate anywhere above.
