# Arm 1 — Databento XNAS.ITCH dataset & `statistics` schema

Phase 0, point-in-time replay qualification. $0 spend, no account / API key / sign-up.
Method: public Databento documentation only, read via `browser.open` / `browser.search`
on 2026-11-28. Every finding below names the exact URL actually opened and a
confidence label:

- **DOCUMENTED** — the cited page states it.
- **NOT FOUND IN PUBLIC DOCS** — searched Databento public docs; the docs do not state it.

---

## 1. Coverage — XNAS.ITCH start date and schema list

### 1.1 Start date: May 1, 2018 — VERIFIED at dataset level

- **DOCUMENTED** — "Available from, 2018-05-01, UTC" for
  "Nasdaq TotalView-ITCH, Dataset ID: XNAS.ITCH", with the caveat directly
  underneath: "Historical data availability could vary between schemas."
  Source: https://databento.com/catalog/us-equities
- **DOCUMENTED** — "5+ years of historical US equities data, starting from
  May 1, 2018 and continuously available on a T+1 basis." The same post's
  example query uses `dataset='XNAS.ITCH', schema='definition',
  start='2018-05-01'`.
  Source: https://databento.com/blog/nasdaq-totalview-live/
  (published 2023-11-17, updated 2024-07-10)
- **DOCUMENTED** — Per-symbol catalog pages for this dataset repeat
  "Since 2018-05-01 UTC" and "Date added 2018-05-01 UTC"
  (e.g. Citigroup / C page found in search results for this dataset).
  Source: https://databento.com/catalog/us-equities (dataset detail pattern;
  per-symbol pages surfaced in search, e.g.
  https://databento.com/catalog/us-equities/XNAS.ITCH/stocks/C)

**Verdict on the design claim:** May 1, 2018 is correct as the *dataset-level*
documented start.

### 1.2 Schema-specific start for `statistics`: NOT FOUND

- **NOT FOUND IN PUBLIC DOCS** — No public Databento page found states a
  separate / different start date for the `statistics` schema (or for any
  individual XNAS.ITCH schema). The catalog explicitly warns availability
  "could vary between schemas" (above), so a statistics-specific start
  cannot be assumed equal to 2018-05-01 from public docs alone.
- **DOCUMENTED** — The documented way to check actual availability is the
  (authenticated) Historical metadata API: `metadata.get_dataset_range`
  ("discover data availability") and `metadata.get_dataset_condition`,
  which returns per-date condition plus "the date when any schema in the
  dataset on the given day was last generated or modified."
  Those calls require an API key, which was out of scope for this arm
  ($0 / no keys), so the statistics-specific start remains unverified here.
  Source: https://databento.com/docs/api-historical/metadata/metadata-get-dataset-range
  (and the `get_dataset_condition` entry in the same Historical API reference,
  surfaced in search)

### 1.3 Full schema list for XNAS.ITCH

- **DOCUMENTED** — 15 schemas:
  `MBO, MBP-1, MBP-10, BBO-1s, BBO-1m, TBBO, Trades, OHLCV-1s, OHLCV-1m,
  OHLCV-1h, OHLCV-1d, Definition, Statistics, Status, Imbalance`
  Encodings: `DBN, CSV, JSON`. Origin: "Directly captured at Equinix NY4
  (Secaucus, NJ) with an FPGA-based network card and hardware timestamping.
  Synchronized to UTC with PTP." Symbols: 20,000+.
  Source: https://databento.com/catalog/us-equities
- **DOCUMENTED** — Generic schema taxonomy (for context): Statistics is an
  L0 schema, ID `statistics`, "Session or daily statistics, end-of-day
  summary, open interest."
  Source: https://databento.com/docs/schemas/whats-a-schema

---

## 2. The `statistics` schema in detail

### 2.1 What it is

- **DOCUMENTED** — "**Statistics** provides official summary statistics of
  each instrument that's published by the venue. This generally includes
  properties like daily volume, open interest, preliminary and final
  settlement prices, and official open, high, and low prices."
  Databento groups it under L0. Record type (`rtype`) is always 24.
  Source: https://databento.com/docs/schemas/statistics
- **DOCUMENTED** — "The key distinction of the `statistics` schema is these
  are official summary statistics provided by the venue — Databento doesn't
  compute these statistics." Databento's own OHLCV is separately derived
  and "may vary" from official statistics for stated reasons (opaque venue
  methodology, auction/block/RFQ volume included by venues, double
  counting, UTC-midnight cutoff in Databento's derivation).
  Source: https://databento.com/docs/schemas/statistics

### 2.2 Full StatType enumeration (generic, all datasets)

Source for the whole table: https://databento.com/docs/schemas/statistics
("Types of statistics"). Columns are `stat_type`, whether `price` /
`quantity` / `stat_flags` / `ts_ref` are populated, and the description
as written on that page.

| stat_type | Name | price | quantity | stat_flags | ts_ref | Description (as documented) |
|---|---|---|---|---|---|---|
| 1 | Opening price | ✓ | ✓ |  |  | "The price of the first trade of an instrument. The quantity is set when provided by the venue." |
| 2 | Indicative opening price | ✓ | ✓ |  |  | "The probable price of the first trade of an instrument published during pre-open." |
| 3 | Settlement price | ✓ |  | ✓ | ✓ | "The settlement price of an instrument. Flags will indicate whether the price is final or preliminary and actual or theoretical." |
| 4 | Trading session low price | ✓ |  |  |  | "The lowest trade price of an instrument during the trading session." |
| 5 | Trading session high price | ✓ |  |  |  | "The highest trade price of an instrument during the trading session." |
| 6 | Cleared volume |  | ✓ |  | ✓ | "The number of contracts cleared for an instrument on the previous trading date." |
| 7 | Lowest offer | ✓ |  |  |  | "The lowest offer price for an instrument during the trading session." |
| 8 | Highest bid | ✓ |  |  |  | "The highest bid price for an instrument during the trading session." |
| 9 | Open interest |  | ✓ |  | ✓ | "The current number of outstanding contracts of an instrument." |
| 10 | Fixing price | ✓ |  |  | ✓ | "The volume-weighted average price (VWAP) for a fixing period." |
| 11 | Close price | ✓ | ✓ |  |  | "The last trade price and quantity during a trading session." |
| 12 | Net change | ✓ |  |  |  | "The change in price from the close price of the previous session to the most recent close price." |
| 13 | Volume-weighted average price | ✓ | ✓ |  |  | "The volume-weighted average price (VWAP) during the trading session." |
| 14 | Volatility | ✓ |  |  | ✓ | "The implied volatility associated with the settlement price." |
| 15 | Delta | ✓ |  |  | ✓ | "The options delta associated with the settlement price." |
| 16 | Uncrossing price | ✓ | ✓ |  |  | "The auction uncrossing price and quantity. This is used for auctions that are neither the official opening auction nor the official closing auction." |
| 17 | Upper price limit | ✓ |  |  |  | "The upper price limit for an instrument for the trading session." |
| 18 | Lower price limit | ✓ |  |  |  | "The lower price limit for an instrument for the trading session." |
| 19 | Block volume |  | ✓ |  |  | "The total number of block contracts traded for the day." |
| 20 | Indicative close price | ✓ |  |  |  | "The probable price of the last trade of an instrument published during the trading session." |
| 21 | MWCB Level 1 | ✓ |  |  |  | "The Market-Wide Circuit Breaker (MWCB) Level 1 threshold (7%), expressed as S&P 500 index points." |
| 22 | MWCB Level 2 | ✓ |  |  |  | "The Market-Wide Circuit Breaker (MWCB) Level 2 threshold (13%), expressed as S&P 500 index points." |
| 23 | MWCB Level 3 | ✓ |  |  |  | "The Market-Wide Circuit Breaker (MWCB) Level 3 threshold (20%), expressed as S&P 500 index points." |
| 24 | Auction collar reference price | ✓ |  |  |  | "The reference price used to derive the auction collar bounds." |
| 25 | Auction collar upper price | ✓ |  |  |  | "The upper bound of the auction collar." |
| 26 | Auction collar lower price | ✓ |  |  |  | "The lower bound of the auction collar." |
| 10001 | Venue-specific volume 1 |  | ✓ |  |  | "A venue-specific volume field. Refer to venue documentation for details." |
| 10002 | Venue-specific price 1 | ✓ |  |  |  | "A venue-specific price field. Refer to venue documentation for details." |

### 2.3 StatTypes actually published for XNAS.ITCH — only 3

- **DOCUMENTED** — In the "Types of statistics by dataset" table, the
  `XNAS.ITCH` row has checkmarks only under `stat_type` **1, 11, and 16**.
  `XNAS.BASIC` by contrast has only 1 and 11 (no 16).
  Source: https://databento.com/docs/schemas/statistics
- **DOCUMENTED** — The XNAS.ITCH feed-spec page maps those three directly
  to Nasdaq cross events. Under "Statistics normalization":

  > "TotalView provides information about the execution price and shares
  > matched on completion of a cross event in their *Cross Trade* message.
  > Databento normalizes each message into a record in the statistics
  > schema. Statistics are categorized by the following cross events:
  > - Opening price: Nasdaq Opening Cross
  > - Closing price: Nasdaq Closing Cross
  > - Uncrossing price: EMC Cross (Halt/IPO)"

  Source: https://databento.com/docs/datasets/xnas-itch

### 2.4 The closing cross / official closing price — answer

**There is NO dedicated, separate "official closing cross" stat_type.**
The official closing price is carried by **`stat_type = 11`, Close price**,
for XNAS.ITCH.

Evidence chain:

1. **DOCUMENTED** — XNAS.ITCH statistics are normalized *Cross Trade*
   messages, categorized as Opening price / Closing price / Uncrossing
   price (quoted in §2.3).
   Source: https://databento.com/docs/datasets/xnas-itch
2. **DOCUMENTED** — Only stat_types 1, 11, 16 exist for XNAS.ITCH
   (§2.3), so by elimination + naming: Opening Cross → **1**,
   Closing Cross → **11 (Close price)**, EMC/Halt/IPO Cross → **16
   (Uncrossing price)**. The generic definition of 16 confirms this
   split: it is explicitly for auctions that are *neither* the official
   opening *nor* the official closing auction.
   Source: https://databento.com/docs/schemas/statistics
3. **DOCUMENTED** — "At the conclusion of the Opening Cross at 9:30 and
   the Closing Cross at 16:00, a statistics record will be published with
   the official opening/closing price."
   Source: https://databento.com/docs/datasets/xnas-itch
   (section "Opening/Closing Cross", under Imbalance normalization)
4. **DOCUMENTED — caution on the generic wording:** the generic
   statistics table describes stat_type 11 only as "The last trade price
   and quantity during a trading session." For XNAS.ITCH specifically,
   the feed-spec page (§2.3) overrides that generic reading: the value is
   the *Cross Trade* execution price / shares matched at the Closing
   Cross, i.e. the official close — not simply the last continuous-market
   trade. A replay must use the XNAS.ITCH-specific mapping, not the
   generic one-liner.
   Sources: https://databento.com/docs/schemas/statistics and
   https://databento.com/docs/datasets/xnas-itch
5. **DOCUMENTED — empty cross case:** "Nasdaq will always send a *Cross
   Trade* message following an opening, closing, or EMC cross event for
   an instrument. If no shares are matched during a cross event,
   `quantity` will be `0` and `price` will be `UNDEF_PRICE`
   (`0x7fffffffffffffff`, `9223372036854775808`)."
   Note: the same XNAS.ITCH page elsewhere defines `UNDEF_PRICE` via the
   common-fields page as `INT64_MAX` = 9223372036854775807 in fixed-point
   integer format — the two pages differ by one in the printed decimal;
   treat the sentinel as "max int64 / null price", do not hard-code the
   last digit from prose.
   Sources: https://databento.com/docs/datasets/xnas-itch and
   https://databento.com/docs/conventions/common-fields-enums-types
6. **NOT APPLICABLE / NOT PUBLISHED for XNAS.ITCH** — `stat_type = 20`,
   Indicative close price ("probable price of the last trade …
   published during the trading session"), is **not** in the XNAS.ITCH
   row. Do not expect an indicative-close statistics record from this
   dataset; pre-close indicative information for the Closing Cross is in
   the separate `imbalance` (NOII) schema instead.
   Sources: https://databento.com/docs/schemas/statistics and
   https://databento.com/docs/datasets/xnas-itch

**Replay filter that follows:** official close for a symbol/day =
`statistics` record with `stat_type = 11`; official open = `stat_type = 1`;
halt/IPO/EMC uncrossing = `stat_type = 16` (must not be mistaken for a
close). Handle `quantity = 0` + `price = UNDEF_PRICE` as "cross ran, no
shares matched — no official price".

### 2.5 Fields carried by every `statistics` record

- **DOCUMENTED** — 14 fields, from the field table on the statistics
  schema page. Source: https://databento.com/docs/schemas/statistics

| # | Field | Type | Description (as documented) |
|---|---|---|---|
| 1 | `ts_recv` | uint64_t | "The capture-server-received timestamp expressed as the number of nanoseconds since the UNIX epoch." |
| 2 | `ts_event` | uint64_t | "The matching-engine-received timestamp expressed as the number of nanoseconds since the UNIX epoch." |
| 3 | `rtype` | uint8_t | "A sentinel value indicating the record type. Always 24 in the statistics schema." |
| 4 | `publisher_id` | uint16_t | "The publisher ID assigned by Databento, which denotes the dataset and venue." |
| 5 | `instrument_id` | uint32_t | "The numeric instrument ID." |
| 6 | `ts_ref` | uint64_t | "The reference timestamp expressed as the number of nanoseconds since the UNIX epoch." (For XNAS.ITCH stat_types 1/11/16 the types table shows `ts_ref` is **not** populated — see §2.2 checkmarks.) |
| 7 | `price` | int64_t | "The value for price statistics where every 1 unit corresponds to 1e-9, i.e. 1/1,000,000,000 or 0.000000001." |
| 8 | `quantity` | int64_t | "The value for non-price statistics. Will be `INT64_MAX` when unused." For XNAS.ITCH crosses, this is shares matched (see §2.4.5). |
| 9 | `sequence` | uint32_t | "The message sequence number assigned at the venue." |
| 10 | `ts_in_delta` | int32_t | "The matching-engine-sending timestamp expressed as the number of nanoseconds before `ts_recv`." For XNAS.ITCH specifically: "`ts_in_delta` does not convey any additional information for this dataset, and is equivalent to `ts_recv - ts_event`." (https://databento.com/docs/datasets/xnas-itch) |
| 11 | `stat_type` | uint16_t | "The type of statistic value contained in the message." See §2.2 / §2.3. |
| 12 | `channel_id` | uint16_t | "The channel ID within the venue." |
| 13 | `update_action` | uint8_t | "Indicates if the statistic is newly added (`1`) or deleted (`2`). (Deleted is only used with some stat_types)" — see §4. |
| 14 | `stat_flags` | uint8_t | "Additional flags associated with certain stat types and datasets. Refer to the Venues and datasets section for details." For XNAS.ITCH stat_types 1/11/16 the types table shows no `stat_flags` population. |

- **DOCUMENTED** — Null handling: "Some fields are not applicable
  depending on the type of statistic. Null, invalid or inapplicable
  values are represented by the maximum value of the field's type. For
  example, null is represented by `2^64-1` for `ts_event`… In cases where
  the value is actually zero or null has the same meaning as zero, zero
  is used instead."
  Source: https://databento.com/docs/schemas/statistics
- **DOCUMENTED** — There is **no native `symbol` field in the DBN record
  itself** in this field list; symbol is supplied via Databento symbology
  resolution on top of `instrument_id` / `publisher_id`. (Inference from
  the field list above plus the symbology description in the common-fields
  page — labelled as inference, not a quoted statement.)
  Sources: https://databento.com/docs/schemas/statistics and
  https://databento.com/docs/conventions/common-fields-enums-types

---

## 3. Definitions / glossary for the key fields

All from https://databento.com/docs/conventions/common-fields-enums-types
unless otherwise noted. **DOCUMENTED** throughout this section.

- **`instrument_id`** — "All of our schemas contain an `instrument_id`
  field which is a numeric ID that maps to a given instrument. In most
  cases, this numeric ID is assigned by the publisher. For publishers
  that do not assign this value, we create a synthetic mapping for it.
  `instrument_id` is only guaranteed to be unique within a given day.
  Some publishers provide a different instrument ID on different days for
  the same underlying instrument. Other publishers may use the same
  instrument ID for different underlying instruments at different points
  in time."
  *Replay implication (documented fact, not advice from the page): joins
  across days must not key on `instrument_id` alone.*
- **`publisher_id`** — "a unique numeric ID assigned by Databento to each
  publisher" (a publisher = a specific venue from a specific dataset);
  full list via `metadata.list_publishers`.
- **`ts_event`** — "For market data, this represents the time that the
  event is received by the matching engine (tag 60 in FIX encoding)."
  Publisher timestamps are provided "without any adjustment"; any
  non-monotonicity in the original data remains. For XNAS.ITCH, the
  feed-spec maps `ts_event` to the TotalView "Timestamp" field
  (https://databento.com/docs/datasets/xnas-itch).
- **`ts_recv`** — Databento receive timestamp; "synchronized against UTC
  with sub-microsecond accuracy… always guaranteed to be monotonic for
  any given symbol"; relies on hardware timestamping + GPS/PTP.
  "All schemas have a primary timestamp that should be used for sorting…
  This index timestamp will be `ts_recv` if it exists in the schema…
  When requesting historical data, the data will be filtered based on
  the index timestamp." So historical `statistics` requests are
  filtered/sorted on `ts_recv`, not `ts_event`.
- **`ts_in_delta`** — publisher sending timestamp encoded as nanoseconds
  between `ts_recv` and the publisher sending timestamp
  (sending time = `ts_recv - ts_in_delta`); may be negative; int32,
  clamped to INT32_MIN/MAX. XNAS.ITCH caveat in §2.5 applies.
- **`rtype`** — "an unsigned 8-bit discriminant in the header of every
  DBN record… Each schema has one rtype"; Statistics = `0x18` = 24.
- **Prices** — "Prices are expressed as signed integers in
  fixed-precision format, whereby every 1 unit corresponds to 1e-9…
  a price of 5411750000000 corresponds to 5411.75." `UNDEF_PRICE` denotes
  a null/undefined price, equal to 9223372036854775807 (`INT64_MAX`) in
  integer format, `null` in JSON, `""` in CSV.
- **Timestamps generally** — all are nanoseconds since the UNIX epoch;
  `UNDEF_TIMESTAMP` (`UINT64_MAX`, 18446744073709551615) denotes null.
- **`stat_flags` for XNAS.ITCH statistics specifically** —
  **NOT FOUND IN PUBLIC DOCS.** The statistics page defers to the
  "Venues and datasets" section, but the XNAS.ITCH feed-spec page gives
  no `stat_flags` value table for statistics records. Its only flags
  note is: "The `F_PUBLISHER_SPECIFIC` flag provides no additional
  meaning in this dataset and can be safely ignored" — that concerns the
  generic record `flags`, not a documented `stat_flags` vocabulary for
  the closing/opening/uncrossing stats.
  Sources: https://databento.com/docs/schemas/statistics and
  https://databento.com/docs/datasets/xnas-itch

---

## 4. Correction / cancel semantics for statistics

### 4.1 The only documented in-record mechanism: `update_action`

- **DOCUMENTED** — `update_action` (uint8_t): "`1` = newly added,
  `2` = deleted. (Deleted is only used with some stat_types)".
  There is **no documented "modified / corrected / updated" value** —
  the enumeration as published has exactly two values, Add and Delete.
  Source: https://databento.com/docs/schemas/statistics
- **NOT FOUND IN PUBLIC DOCS** — Which stat_types the Delete value is
  actually used with is not specified on the statistics page, and the
  XNAS.ITCH feed-spec page does not say Delete is ever emitted for
  stat_types 1 / 11 / 16. Do not assume a closing-price record can be
  deleted via `update_action = 2` on this dataset without a live sample
  check (out of scope here).

### 4.2 No documented "official close update" message for XNAS.ITCH

- **NOT FOUND IN PUBLIC DOCS** — Searched Databento docs for a corrected /
  updated / revised official-close message, a stat-correction flag, or
  Cross Trade correction handling for XNAS.ITCH / statistics. None is
  documented:
  - The XNAS.ITCH feed-spec page's Statistics normalization section
    describes only the one-way normalization *Cross Trade → statistics
    record* (§2.3). It contains no mention of corrected cross trades,
    broken trades, re-sent Cross Trade messages, or superseding
    statistics records.
    Source: https://databento.com/docs/datasets/xnas-itch
  - The statistics schema page contains no "correction", "revision", or
    "supersede" language at all; its only update semantics are
    `update_action` Add/Delete (§4.1).
    Source: https://databento.com/docs/schemas/statistics
- Context (native feed, **not** a Databento statistics claim): Nasdaq
  TotalView-ITCH itself has a *Broken Trade* message type for clearly
  erroneous executions. The Databento XNAS.ITCH page does **not**
  document how, or whether, a Broken Trade affects an already-published
  statistics (closing price) record. Treat any such effect as
  undocumented, not as absent in reality.

### 4.3 Historical-file level: restatement / regeneration is possible in principle

- **DOCUMENTED** — The Historical metadata API exposes per-date dataset
  condition including "the date when any schema in the dataset on the
  given day was last generated or modified", i.e. Databento's own
  machinery contemplates historical data being regenerated/modified
  after first publication, and gives a (key-gated) way to detect it.
  Source: https://databento.com/docs/api-historical/metadata/metadata-get-dataset-range
  (get_dataset_condition description in the same reference)
- **NOT FOUND IN DATABENTO PUBLIC DOCS** — A specific XNAS.ITCH
  historical restatement notice (dates, affected schemas, instrument-ID
  changes) was not found on a databento.com page opened in this arm.
  A third-party article (FinzData, not Databento) reports a Databento
  XNAS.ITCH restatement announced for 31 Oct 2026 affecting pre-28 Nov
  2023 instrument IDs and after-hours data; that report is **not**
  counted as Databento documentation here and was not relied on for any
  finding above. A replay design should therefore not assume a
  once-downloaded historical file is immutable — re-pull / condition
  checks are the documented detection route.

**Correction-semantics verdict:** For a point-in-time replay, the public
docs support exactly this model and no more: one statistics record per
cross event, Add-only as far as XNAS.ITCH is documented, no documented
correction/supersession path for an official close after publication,
and no documented guarantee that the historical file itself will never
be regenerated. Any "official close was later corrected" handling must
be treated as an open qualification risk, not a solved case.

---

## 5. Licensing / rights — historical retention and derived results

Only what public pages actually say. No account terms were accepted and
no License Manager (portal, login-gated) content was read.

- **DOCUMENTED** — Pricing FAQ, "Can I redistribute your data?":
  "Your redistribution rights depend on the dataset. Databento doesn't
  apply any redistribution restrictions. However, for each dataset, we
  have to pass through the licensing restrictions from the original
  publisher. Most of our datasets can be redistributed internally or
  externally after 24 hours. You can look up the licensing terms and
  redistribution rights for each dataset with our Data catalog, or
  choose your specific licensing requirements in the License manager."
  Source: https://databento.com/pricing
- **DOCUMENTED** — Licensing guide (general, all venues):
  "You need a license to access real-time (live, intraday) market data
  if you're a professional user or if you're distributing data
  externally within 24 hours of receipt. You do NOT need a license to
  access historical (T+1) data." §1.7: "Databento users don't need a
  license to access historical data, which we define as 24 hours into
  the past." Exceptions where a license **is** needed for historical
  data: "You plan to redistribute the data", exotic OTC data, raw ICE
  PCAPs.
  Source: https://app0.databento.com/blog/guide-market-data-licensing
  (Databento blog / licensing guide, surfaced in search and read in
  search-result text; the canonical guide is linked from databento.com)
- **DOCUMENTED** — XNAS.ITCH **live** access is more restrictive than
  historical: "This dataset is only available to commercial users with
  a business entity, and a license agreement with Nasdaq is required.
  Nasdaq doesn't permit non-professional or individual users to start
  a license." (Stated in the live-data launch post, about activating
  live data.)
  Source: https://databento.com/blog/nasdaq-totalview-live/
- **DOCUMENTED** — Catalog release-time table for XNAS.ITCH lists Live =
  Real-time, Historical = Delayed 10 minutes, and Historical = Next day
  00:00 EST/EDT as access/release rows. The rendered table does not
  cleanly separate a per-row "license required" value in text form, so
  no per-row license claim is made from it here.
  Source: https://databento.com/catalog/us-equities
- **NOT FOUND IN PUBLIC DOCS** — All of the following were searched for
  and are **not stated** on the readable public pages above:
  1. A maximum or minimum **retention period** for downloaded historical
     XNAS.ITCH files (how long raw records may be kept).
  2. An express right to **retain derived results** (e.g. extracted
     official closing prices, replay outputs, backtest results) after
     an account ends, or any duty to delete data on termination.
  3. Dataset-specific (Nasdaq-specific) redistribution terms for
     XNAS.ITCH historical data beyond the general "pass-through /
     most datasets after 24 hours" statement — the per-dataset terms
     live in the portal Data catalog / License Manager, which requires
     an account (out of scope).
  4. The Databento User Agreement body text: the page
     https://databento.com/legal/databento-user-agreement was opened
     and rendered only its heading ("1. Databento Platform Access and
     Third-Party Data") with no readable body in text fetch
     (script-drawn page). Its retention/termination clauses are
     therefore recorded here as NOT FOUND (unreadable), not as absent.

**Licensing verdict:** Public docs support "no separate exchange license
needed merely to *access* historical (≥24 h old) XNAS.ITCH data, with
redistribution as the key exception, and Databento imposing no
redistribution restriction of its own beyond publisher pass-through."
They do **not**, on readable public pages, grant or describe durable
retention rights or derived-results rights. Those two points must be
closed via the dataset's License Manager terms / written confirmation
before a replay project relies on keeping raw files or publishing
derived closes indefinitely.

---

## 6. Pages actually opened (cited)

1. https://databento.com/datasets/XNAS.ITCH — dataset marketing page (thin; no dates/schemas in text render)
2. https://databento.com/docs/datasets/xnas-itch — XNAS.ITCH feed specifications (statistics/imbalance normalization)
3. https://databento.com/docs/schemas/statistics — statistics schema, fields, StatType tables, by-dataset table
4. https://databento.com/catalog/us-equities — US Equities catalog, XNAS.ITCH "Available from 2018-05-01 UTC", 15-schema list
5. https://databento.com/blog/nasdaq-totalview-live/ — May 1, 2018 / T+1 statement; live-license restriction
6. https://databento.com/docs/conventions/common-fields-enums-types — field/timestamp/price/rtype definitions
7. https://databento.com/docs/schemas/whats-a-schema — schema taxonomy, Statistics = L0
8. https://databento.com/pricing — redistribution FAQ
9. https://databento.com/docs/api-historical/metadata/metadata-get-dataset-range — metadata availability/condition API (key-gated)
10. https://databento.com/legal/databento-user-agreement — opened; body not readable in text fetch (see §5)

Search-only sources (not counted as opened Databento documentation):
Databento licensing guide via app0.databento.com search text (§5),
FinzData restatement article (§4.3, explicitly not relied on).
