# Phase 0 — Arm 2 (Timestamps): Databento timestamp semantics for historical XNAS.ITCH

Scope: public Databento documentation only. $0 spend — no purchases, no enrollment, no API keys, no sign-ups.
Method: pages below were actually opened and read with `browser.open` on 2026-11-28. Every finding cites one of those opened URLs and is labelled DOCUMENTED or NOT FOUND IN PUBLIC DOCS. Search-result snippets that were not opened as pages are not used as evidence.

Pages actually opened:

- https://databento.com/docs/conventions/common-fields-enums-types
- https://databento.com/docs/architecture/timestamping-guide
- https://databento.com/docs/datasets/xnas-itch
- https://databento.com/docs/schemas/statistics
- https://databento.com/docs/examples/algo-trading/latency?lang=http
- https://databento.com/catalog/us-equities
- https://databento.com/blog/nasdaq-historical-data-changes-2026-09
- https://databento.com/docs/conventions/mbo-snapshot

---

## 1. `ts_recv` semantics — what it records, precision, historical assignment

### 1.1 Definition: Databento capture-server receipt time — DOCUMENTED

- Generic field definition, repeated in the schema tables: "`ts_recv` — The capture-server-received timestamp expressed as the number of nanoseconds since the UNIX epoch."
  Source: https://databento.com/docs/schemas/statistics
- XNAS.ITCH-specific statement: "As with all of our datasets, we also collect a `ts_recv` timestamp when the packet was received by our capture server." The feed is received "over UDP multicast in our NY4 data center."
  Source: https://databento.com/docs/datasets/xnas-itch
- In the XNAS.ITCH timestamp mapping table, `ts_recv` maps to TotalView field "N/A" — i.e. it is not a Nasdaq-supplied field; Databento assigns it.
  Source: https://databento.com/docs/datasets/xnas-itch
- Dataset origin line for XNAS.ITCH: "Directly captured at Equinix NY4 (Secaucus, NJ) with an FPGA-based network card and hardware timestamping. Synchronized to UTC with PTP."
  Source: https://databento.com/catalog/us-equities

So `ts_recv` is Databento's own receive/capture time at its NY4 capture server, not an exchange timestamp and not the time a later historical request was fulfilled.

### 1.2 How it is stamped: hardware timestamping, GPS/PTP, monotonic, slewed — DOCUMENTED

- "These receive timestamps rely on hardware timestamping on the network adapter and are synchronized against a GPS clock source using PTP. The clock is corrected by slewing the time, which prevents discrete jumps backwards in time."
- "Unless otherwise specified, Databento receive timestamps, i.e. `ts_recv`, are synchronized against UTC with sub-microsecond accuracy. Moreover, these receive timestamps are always guaranteed to be monotonic for any given symbol."
- "`ts_recv` is also adjusted for leap seconds. The local receive timestamp is not immediately adjusted intraday when a leap second is introduced. Instead, the leap second update is applied at the end of the market session."
  Source (all three bullets): https://databento.com/docs/conventions/common-fields-enums-types

### 1.3 Precision / accuracy / resolution — DOCUMENTED

Databento defines the three terms distinctly in its timestamping guide (precision = max deviation from any reference time; accuracy = max deviation from UTC; resolution = minimum increment):

- Resolution: "All of our timestamps are in nanosecond resolution."
- Precision (for `ts_recv`): "We use hardware timestamping to achieve a precision from 4 to 10 nanoseconds."
- Accuracy (for `ts_recv`): "We use PTP time synchronization against GPS receiver-based time sources that are backed up by rubidium atomic oscillators to ensure holdover accuracy. Our timestamps achieve an accuracy from under 100 nanoseconds to under 1 microsecond, depending on the capture server's location."
- Time source: "At each data center, Databento uses a pair of GPS grandmaster clocks with PTP class 6 and clock accuracy under 25 ns against UTC as the time source. Our data servers achieve sub-microsecond synchronization to these GPS clocks."
- Hardware vs software: "our hardware timestamps achieve a precision from 4 to 10 nanoseconds (depending on the market)", versus software timestamps at "anywhere from 100 nanoseconds to over 10 milliseconds".
  Source (all bullets): https://databento.com/docs/architecture/timestamping-guide

Note the distinction that matters for replay work: nanosecond *resolution* (the encoding granularity) is not nanosecond *accuracy*. The documented accuracy bound for `ts_recv` is sub-microsecond — under 100 ns to under 1 µs depending on capture-server location.

### 1.4 Assignment for historical (non-live) requests — DOCUMENTED in part / explicit preservation statement NOT FOUND

- DOCUMENTED: All schemas have an index timestamp, which is "`ts_recv` if it exists in the schema, otherwise it will be `ts_event`", and "When requesting historical data, the data will be filtered based on the index timestamp." Historical delivery is therefore keyed to the stored `ts_recv` values, not to request time.
  Source: https://databento.com/docs/conventions/common-fields-enums-types
- DOCUMENTED: XNAS.ITCH historical coverage starts 2018-05-01 UTC ("Available from, 2018-05-01, UTC"), and the dataset origin is stated as direct NY4 capture with FPGA hardware timestamping (see 1.1).
  Source: https://databento.com/catalog/us-equities
- NOT FOUND IN PUBLIC DOCS: No opened page contains an explicit sentence of the form "for historical data, `ts_recv` is the original live capture timestamp, preserved unchanged and not re-stamped at download/replay time." That preservation is strongly implied by the capture-time definition (1.1), the index-timestamp filtering rule above, and the dataset origin line, but it is not stated verbatim in the public docs read. A qualification argument should not quote Databento as explicitly guaranteeing it.
- DOCUMENTED exception mechanism: "Any exception to the above for a given dataset is stated in the detail page of the dataset. Such exceptions generally arise when we have to backfill data for other sources or use different hardware for a particular market."
  Source: https://databento.com/docs/architecture/timestamping-guide
  The XNAS.ITCH detail page opened for this arm states no such timestamp exception.
  Source checked: https://databento.com/docs/datasets/xnas-itch

### 1.5 A documented case where `ts_recv` is NOT a wire-capture time — DOCUMENTED

- MBO snapshot records: "All snapshot records are marked with the `F_SNAPSHOT` and `F_BAD_TS_RECV` flags (`ts_recv` is set to the snapshot generation timestamp)." And in the timestamp-field list: "`ts_recv`: set to the snapshot generation timestamp (indicated with the `F_BAD_TS_RECV` flag)".
  Source: https://databento.com/docs/conventions/mbo-snapshot
- This is an MBO-schema behaviour, not a statistics-schema behaviour, but it proves the general rule: a `ts_recv` value cannot be assumed to be a packet-capture time without checking flags / record provenance.

---

## 2. `ts_event` vs `ts_recv` — who assigns what

### 2.1 Definitions — DOCUMENTED

- `ts_event`: "The matching-engine-received timestamp expressed as the number of nanoseconds since the UNIX epoch." In the common-fields prose: for market data it "represents the time that the event is received by the matching engine (tag 60 in FIX encoding)."
  Sources: https://databento.com/docs/schemas/statistics and https://databento.com/docs/conventions/common-fields-enums-types
- `ts_recv`: "The capture-server-received timestamp expressed as the number of nanoseconds since the UNIX epoch." (See §1.)
  Source: https://databento.com/docs/schemas/statistics
- `ts_in_delta`: "The matching-engine-sending timestamp expressed as the number of nanoseconds before `ts_recv`." In prose: the publisher sending time (tag 52 in FIX encoding), encoded as nanoseconds between `ts_recv` and the publisher sending timestamp; recover the sending time as `ts_recv − ts_in_delta`. It "may be negative" because publisher and Databento clocks are "not necessarily synchronized to the same clock source", and it clamps to the int32 range.
  Source: https://databento.com/docs/conventions/common-fields-enums-types
- `ts_out` (live only): Databento gateway-sending timestamp, synced to the same GPS source as `ts_recv`; `ts_out − ts_recv` is time spent in Databento's system.
  Source: https://databento.com/docs/conventions/common-fields-enums-types

### 2.2 Assignment split: exchange assigns `ts_event` / sending time; Databento assigns `ts_recv` — DOCUMENTED

- "The event and publisher sending timestamps are provided by the publisher (or market), and we provide their original values without any adjustment."
  Source: https://databento.com/docs/conventions/common-fields-enums-types
- XNAS.ITCH mapping table: `ts_event` ← TotalView "Timestamp" ("The matching-engine-received timestamp"); `ts_recv` ← "N/A" ("The capture-server-received timestamp").
  Source: https://databento.com/docs/datasets/xnas-itch
- Publisher-timestamp quality is explicitly not guaranteed: "There is no guarantee that timestamps embedded by original publisher or market (`ts_event`, `ts_in_delta`) will have high accuracy, precision, or resolution. Some markets still use millisecond resolution timestamps… Many markets will use NTP time synchronization and software timestamps."
  Source: https://databento.com/docs/architecture/timestamping-guide
- `ts_event` non-monotonicity is preserved, not repaired: the exact point where the exchange stamps it "varies with matching engine architecture", gateway clocks "are often not properly synchronized to the same clock source", and "Since we do not adjust the publisher's timestamps, any non-monotonicity in the original data will remain." This contrasts with `ts_recv`, which is guaranteed monotonic per symbol (see 1.2).
  Source: https://databento.com/docs/conventions/common-fields-enums-types

### 2.3 XNAS.ITCH special case: only one exchange timestamp — DOCUMENTED

- "Nasdaq TotalView-ITCH messages received by Databento have at most one timestamp, which has nanosecond precision."
- "The extra field `ts_in_delta` does not convey any additional information for this dataset, and is equivalent to `ts_recv - ts_event`."
  Source: https://databento.com/docs/datasets/xnas-itch

Consequence: for XNAS.ITCH there is no separate exchange *sending* timestamp distinct from `ts_event`. The single Nasdaq timestamp does double duty, so `ts_recv − ts_event` conflates matching-engine processing time and feed transit time; the two cannot be separated for this dataset from Databento fields alone.

### 2.4 Latency decomposition as documented — DOCUMENTED (definitions, no XNAS numbers)

- "The *matching engine latency* is the time between a market event and when the message was sent by the exchange. The *feed latency* is the time between that message being sent by the exchange and when Databento's servers received it."
- The example states it applies to "any schema which contains the `ts_recv` and `ts_in_delta` timestamps", using `ts_event`, `ts_recv`, and `ts_in_delta`.
  Source: https://databento.com/docs/examples/algo-trading/latency?lang=http

For XNAS.ITCH, per §2.3, that decomposition collapses: only the combined `ts_recv − ts_event` is observable.

---

## 3. Era caveats for XNAS.ITCH historical timestamps

### 3.1 No era-by-era timestamp-quality table for XNAS.ITCH — NOT FOUND IN PUBLIC DOCS

No opened Databento page documents a change over time in XNAS.ITCH capture infrastructure, timestamp granularity, or clock quality — e.g. no statement that pre-some-date data was captured on different hardware, at coarser resolution, or with weaker synchronization. The timestamping guide's only era-adjacent mechanism is the per-dataset exception rule (§1.4): exceptions "generally arise when we have to backfill data for other sources or use different hardware for a particular market" and are stated on the dataset detail page. The XNAS.ITCH detail page states no timestamp exception.
Sources: https://databento.com/docs/architecture/timestamping-guide and https://databento.com/docs/datasets/xnas-itch

### 3.2 Documented data-quality flag for bad `ts_recv` — DOCUMENTED

- `F_BAD_TS_RECV` (`1 << 3`, decimal 8): "The `ts_recv` value is inaccurate due to clock issues or packet reordering."
- Neighbouring flags in the same table: `F_SNAPSHOT` (32, "Message sourced from a replay, such as a snapshot server"), `F_MAYBE_BAD_BOOK` (4, "An unrecoverable gap was detected in the channel").
  Source: https://databento.com/docs/conventions/common-fields-enums-types

Any replay qualification that relies on `ts_recv` must therefore screen for `F_BAD_TS_RECV` where a `flags` field exists — and note §5.2 below: the statistics schema's field list contains no `flags` field to screen.

### 3.3 Documented historical-coverage caveats for XNAS.ITCH (not timestamp-clock caveats, but era-relevant) — DOCUMENTED

From Databento's own blog post on the 31 October 2026 historical restatement, which "apply[s] retroactively across the dataset's full history" (live data not affected):

1. "New `instrument_id` assignments for data before November 28, 2023" — synthetic instrument IDs introduced in November 2023 were extended back to earlier data; Nasdaq's original Stock Locate value remains in `raw_instrument_id` in the definition schema.
2. "A fix for missing after-hours data during winter months (EST)" — historical data previously ended at 00:00 UTC while the EST extended session runs to 01:00 UTC, so "the final hour of after-hours trading is omitted" in the pre-restatement history.
3. "New midnight UTC snapshots" — 00:00 UTC snapshot records added for the MBO, definition, and status schemas.
  Source (all three): https://databento.com/blog/nasdaq-historical-data-changes-2026-09

Implication for a point-in-time replay: a pull made before vs after 2026-10-31 is not the same historical dataset for XNAS.ITCH, even at identical `ts_recv` ranges. The pull/restatement vintage must be recorded. None of the three changes is described as altering `ts_recv` values themselves.

### 3.4 Clock-synchronization statements — DOCUMENTED (current architecture; no historical effective dates)

- GPS grandmaster pair, PTP class 6, under 25 ns against UTC; capture servers sub-microsecond to those clocks; rubidium holdover; hardware (FPGA/NIC) timestamping. (Full quotes in §§1.2–1.3.)
  Sources: https://databento.com/docs/architecture/timestamping-guide and https://databento.com/docs/conventions/common-fields-enums-types
- NOT FOUND IN PUBLIC DOCS: any effective date for this clock architecture, or any statement that the same synchronization held for the earliest XNAS.ITCH history (from 2018-05-01). The docs describe the architecture in the present tense only.

---

## 4. Upper availability bound: can docs support "this statistics record was public by `ts_recv`"?

### 4.1 What the docs do support — DOCUMENTED

- `ts_recv` is the time Databento's NY4 capture server received the packet carrying the record (§1.1), stamped in hardware with documented sub-microsecond accuracy to UTC (§§1.2–1.3), and guaranteed monotonic per symbol.
  Sources: https://databento.com/docs/datasets/xnas-itch , https://databento.com/docs/conventions/common-fields-enums-types , https://databento.com/docs/architecture/timestamping-guide
- Feed latency is defined as exchange-send → Databento-receive (§2.4), i.e. Databento receipt is downstream of exchange sending by construction.
  Source: https://databento.com/docs/examples/algo-trading/latency?lang=http
- The catalog describes both source and Databento resolution for XNAS.ITCH as "Immediate publication, nanosecond-resolution timestamps".
  Source: https://databento.com/catalog/us-equities

Taken together, the narrow claim the docs support is: **the Nasdaq message carrying this record had been sent by Nasdaq and had arrived at a third-party capture server in the same data center (Equinix NY4) by `ts_recv`** (subject to the §3.2 flag caveat, the §1.5 snapshot exception, and the sub-microsecond accuracy bound). That is a defensible *upper bound on dissemination over the TotalView-ITCH feed itself*, because receipt cannot precede sending.

### 4.2 What the docs do NOT support — NOT FOUND IN PUBLIC DOCS

- No opened page states that Databento receipt equals, or bounds, "public" dissemination in any broader sense — e.g. availability to all market participants, to SIP/consolidated-tape consumers, or to the general public. TotalView-ITCH is documented only as Nasdaq's proprietary full depth-of-book feed disseminated over MoldUDP64 multicast, received by Databento in NY4; no equivalence with public dissemination is asserted.
  Source checked: https://databento.com/docs/datasets/xnas-itch
- No opened page gives a documented numeric latency (typical, median, or maximum) between Nasdaq publication/sending and Databento receipt for XNAS.ITCH. The latency example teaches users to *compute* per-record latency from the fields; it publishes no XNAS.ITCH latency figure or guarantee.
  Source checked: https://databento.com/docs/examples/algo-trading/latency?lang=http
- No opened page addresses differential receipt timing — i.e. that another NY4 participant could have received the same multicast packet earlier or later than Databento. A claim of the form "no one could have known this before `ts_recv`" or "everyone knew this by `ts_recv`" is therefore not supported; only "Databento had it by `ts_recv`" is.
- The catalog's historical *API* release times ("Historical: Delayed 10 minutes" / "Historical: Next day 00:00 EST/EDT" in the dataset details) describe when Databento makes historical data available to API customers, not feed dissemination timing, and must not be conflated with `ts_recv`.
  Source: https://databento.com/catalog/us-equities

**Bottom line for §4:** "Public by `ts_recv`" is defensible only if "public" is explicitly defined as "disseminated on the Nasdaq TotalView-ITCH feed and received at Databento's NY4 capture point". As an unqualified claim about public availability, it is NOT FOUND / not supported in the public docs.

---

## 5. Timestamp assignment for the statistics schema specifically

### 5.1 Same fields, same definitions — no statistics-specific timestamp treatment — DOCUMENTED

- The statistics schema field list defines `ts_recv` and `ts_event` with exactly the generic definitions ("The capture-server-received timestamp… See ts_recv" / "The matching-engine-received timestamp… See ts_event"), plus `ts_in_delta` with the generic sending-delta definition. Rtype is always 24 in this schema.
  Source: https://databento.com/docs/schemas/statistics
- Statistics are "official summary statistics of each instrument that's published by the venue" and "Databento doesn't compute these statistics" (contrast: Databento's own OHLCV summaries, which it derives itself).
  Source: https://databento.com/docs/schemas/statistics
- NOT FOUND IN PUBLIC DOCS: any statement that statistics records' `ts_recv` is assigned differently from trades/MBO records — no separate clock, no batch/end-of-day stamping, no delayed-publication timestamp rule for statistics.

### 5.2 For XNAS.ITCH, statistics come from Cross Trade messages — DOCUMENTED

- "TotalView provides information about the execution price and shares matched on completion of a cross event in their *Cross Trade* message. Databento normalizes each message into a record in the statistics schema." Categories: Opening price (Nasdaq Opening Cross), Closing price (Nasdaq Closing Cross), Uncrossing price (EMC Cross — Halt/IPO). If no shares matched, the statistics record is still produced (it is the *only* representation of a zero-match cross in that case), with `quantity` 0 and `price` UNDEF_PRICE.
- "At the conclusion of the Opening Cross at 9:30 and the Closing Cross at 16:00, a statistics record will be published with the official opening/closing price."
  Source: https://databento.com/docs/datasets/xnas-itch
- The statistics-by-dataset table confirms XNAS.ITCH publishes only stat_types 1 (Opening price), 11 (Close price), and 16 (Uncrossing price).
  Source: https://databento.com/docs/schemas/statistics

Consequence: an XNAS.ITCH statistics record inherits its timestamps from the underlying Cross Trade packet exactly as a trade record would — `ts_event` from that message's single Nasdaq timestamp, `ts_recv` from Databento's capture of that packet (per §§1–2). There is no documented second, later "official publication" timestamp for the official open/close beyond the feed message itself.

### 5.3 Caveat observed from the schema field list: no `flags` field on statistics records — DOCUMENTED (field list) + inference labelled

- The statistics schema's published field list is: `ts_recv`, `ts_event`, `rtype`, `publisher_id`, `instrument_id`, `ts_ref`, `price`, `quantity`, `sequence`, `ts_in_delta`, `stat_type`, `channel_id`, `update_action`, `stat_flags`. There is no `flags` field. (`stat_flags` is a different, statistic-specific field: "Additional flags associated with certain stat types and datasets.")
  Source: https://databento.com/docs/schemas/statistics
- Inference (labelled as such, not a Databento statement): because there is no `flags` field, the `F_BAD_TS_RECV` data-quality signal defined for other schemas (§3.2) has no carrier on a statistics record. A replay that treats statistics `ts_recv` as a hard upper bound cannot screen individual statistics records for known-bad receive timestamps the way it can for MBO records. Databento does not state this consequence in the docs read.

---

## Summary of NOT FOUND items (searched, not in the public docs read)

1. Explicit verbatim guarantee that historical `ts_recv` is the preserved original live-capture value (§1.4).
2. Any era-by-era / date-bounded statement of XNAS.ITCH capture-infrastructure or timestamp-quality changes, including whether the current GPS/PTP/FPGA architecture held back to 2018-05-01 (§§3.1, 3.4).
3. Any statement equating Databento receipt (`ts_recv`) with public dissemination, and any numeric exchange→Databento latency figure or guarantee for XNAS.ITCH (§4.2).
4. Any statistics-specific deviation in timestamp assignment (§5.1).

*Arm 2 deliverable — Phase 0, point-in-time replay qualification. Public docs only, $0 spend.*
