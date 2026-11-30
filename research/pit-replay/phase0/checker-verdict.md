# Independent Checker Verdict — Phase 0 Qualification Report (PIT Replay)

**Checker role:** Independent checker, DO-NOT-SHIP authority. I did not write the report or any arm file.
**Report under review:** `PHASE-0-QUALIFICATION.md` (draft, 2026-11-28)
**Evidence re-read:** Every load-bearing provider page cited below was re-opened by me on 2026-11-28 via `browser.open` (public pages only, $0 spend, no accounts/keys). Estimate arithmetic was recomputed independently; weekdays were verified with `date -d` in America/New_York.
**Date of check:** 2026-11-28

---

## Overall verdict: **SHIP WITH CAVEATS**

The report's factual core is unusually clean: I found **no false provider claim, no arithmetic error, and no invented rate** in the draft. Almost every load-bearing statement traces to the cited page, and the draft is generally *more* careful than a typical qualification report (it correctly labels the exact quote NOT OBTAINABLE, the XNAS.ITCH `statistics` rate NOT FOUND, and correction lineage inside the schema as undocumented).

It does not ship clean, because its two headline quantitative/grading claims are stated one notch stronger than the evidence the arms actually established, and two caveats present in the arm files were dropped or weakened in the draft. All four are wording/grading fixes, not research redo. The PROCEED recommendation survives — see §4 — provided the fixes in Findings F-1 and F-2 are applied, because PROCEED as written leans on both overstated claims.

**Finding counts:** High 2 · Medium 2 · Low 4 · Arithmetic errors 0

---

## Findings

### F-1 — HIGH — "Timestamp verified" grade for the closing-cross price overstates what was established

- **Draft claim:** §(a) #1 grades `price` on stat_type 11 "**Timestamp verified** (as the first-published cross value, bound by `ts_recv`)"; §(a) #3 grades `ts_recv` "Timestamp verified (receiver record)"; §(e) calls this "a defensible first-published-close record."
- **What the pages actually say:** The timestamping guide and common-fields page document what `ts_recv` *is* (NY4 capture-server receipt, hardware/FPGA timestamping, GPS/PTP, precision 4–10 ns, accuracy under 100 ns to under 1 µs vs UTC, monotonic per symbol, historical requests filtered on it as index timestamp). **No page I re-opened states that historical `ts_recv` is the preserved original live-capture value.** Arm 2 §1.4 labels this exactly: "explicit preservation statement NOT FOUND… strongly implied… not stated verbatim." The draft itself records this as limit (i) in #3 — and then assigns the unqualified "Timestamp verified" grade anyway. That is internally inconsistent: under the report's own grade definition ("trustworthy receiver record with documented precision/zone/sequence"), the preservation link is the one element that is implied, not documented. Two further documented gaps compound it, both correctly noted in the draft but not reflected in the grade: statistics records carry **no `flags` field** (confirmed in the schema field list I re-read), so `F_BAD_TS_RECV` cannot be screened per-record; and no specimen pull exists yet, so "first published" (i.e., that the earliest-`ts_recv` stat_type-11 record in a pull is the first dissemination, with no earlier/later sibling) is a definition the pilot will impose, not a fact Phase 0 observed.
- **URLs re-read:** https://databento.com/docs/architecture/timestamping-guide · https://databento.com/docs/conventions/common-fields-enums-types · https://databento.com/docs/schemas/statistics · https://databento.com/docs/datasets/xnas-itch
- **Required fix:** Downgrade #1 and #3 to a conditional grade (e.g., "Timestamp verified — conditional on historical `ts_recv` preservation, which is strongly implied but not stated verbatim; specimen confirmation pending"), and in §(e) replace "defensible first-published-close record" with the weaker claim the evidence supports: "a Databento-received Closing Cross value, bound by a documented-accuracy receiver timestamp, whose status as the *first published* value the pilot specimen must confirm." The narrowed estimand already in §(e) caveat 1 ("first published closing-cross price unless the pilot proves otherwise") is the right framing — the grade table must match it.

### F-2 — HIGH — The "sub-dollar bound" is not a bound; the true rate has no documented ceiling

- **Draft claim:** §(b) headline: "the scoped request is sub-dollar under every documented rate examined"; §(e): "The scoped request is **bounded as sub-dollar** under every documented rate (§(b))… cost is a non-issue"; §(e) caveat 3: "the eventual data spend is expected to be under $1."
- **What the pages actually say:** The XNAS.ITCH `statistics` $/GB rate is **not published anywhere** (catalog shows only "Estimated - GB" — confirmed on the catalog page I re-read), and the exact-quote routes (`get_cost`, `get_record_count`, `get_billable_size`, `list_unit_prices`) are API-key-gated (confirmed on the get-cost API page: HTTP Basic auth, `db-…` key). The $11/GB and $600/GB figures are from the `list_unit_prices` **worked example for `dataset=OPRA.PILLAR`** (confirmed in the example response I re-read: historical `statistics: 11`, `ohlcv-1d: 600`) — the draft labels them correctly as example-only in §(b). But an example table for a *different dataset* is not a ceiling for XNAS.ITCH. Nothing documented caps the XNAS.ITCH `statistics` rate. At the maximum billable size in the estimate (0.000423 GB, 80 B case), a rate above ≈ $2,364/GB would break $1, and above ≈ $590,000/GB would break the $250 ceiling. The first threshold is not excluded by any documented fact; only the second is implausible on its face. Two supporting assumptions also lost their labels between Arm 3 and the draft: Arm 3 states billable size "excludes any DBN file/metadata overhead — ASSUMED negligible," and records/day 2–3 is an ASSUMED planning case with **no documented per-day maximum** (stat_type 16 uncrossing records are event-driven). The draft §(b) drops the overhead assumption entirely.
- **Arithmetic check (no error):** I recomputed from the stated inputs — 1,764 × 2–3 = 3,528–5,292 records; × 64 B = 225,792–338,688 B = 0.000226–0.000339 GB; × $0.40 = $0.00009–$0.00014; × $11 = $0.0025–$0.0037; × $600 = $0.135–$0.203; 80 B / $600 / 3-per-day = $0.254. Every figure in §(b) and Arm 3 reproduces. The inputs are labeled ASSUMED/DOCUMENTED as the draft claims (trading days ASSUMED 252×7; record size ASSUMED from DBN crate docs; $0.40 floor DOCUMENTED on the stocks page; $11/$600 DOCUMENTED for the OPRA example only). The defect is purely in calling the result a *bound*.
- **URLs re-read:** https://databento.com/docs/api-historical/metadata/metadata-get-cost (incl. the OPRA.PILLAR `list_unit_prices` example) · https://databento.com/catalog/us-equities · https://databento.com/pricing · https://databento.com/docs/faqs/usage-pricing-and-data-credits · https://databento.com/stocks
- **Required fix:** Replace "bounded as sub-dollar" / "expected to be under $1" with: "sub-dollar under every documented rate examined, including a deliberate over-bound taken from another dataset's example table; the true XNAS.ITCH rate is unpublished and has no documented ceiling, so sub-dollar is an expectation, not a bound." Restore Arm 3's overhead label. If a robustness claim is wanted for the $250 ceiling, make the honest version: even at 100× the highest example rate ($60,000/GB) the scoped pull costs ≈ $20–$25 — that, not sub-dollar, is what makes cost a non-issue against $250.

### F-3 — MEDIUM — BRK.A bust specifics are not supported by the article the draft cites; Arm 4's sourcing caveat was dropped

- **Draft claim:** §(c) fixture 4: "erroneous $185.10 print… NYSE busted all BRK.A trades 09:50–09:51 ET at/below $603,718.30 (~40 symbols affected)," cited to the nasdaq.com article in §(f).
- **What the page actually says:** The cited article as fetched today (https://www.nasdaq.com/articles/nyse-resolves-glitch-showed-99-percent-drops-barrick-gold-other-stocks) is an Investing News Network syndication that confirms the June 3, 2024 LULD glitch, the near-100% BRK.A display drop, and that GOLD and SMR were affected — but contains **none** of the $185.10 figure, the $603,718.30 threshold, the 09:50–09:51 window, or the ~40-symbol count. Arm 4 was honest about this: it labelled the threshold/time corroboration "search-result only, not opened." The draft dropped that label and presents all specifics under the one citation. (My own search corroborates $185.10, $603,718.30, and ~40 symbols in other public reporting, so the facts appear true — but the draft's citation does not carry them, and a reader re-opening it will not find them.)
- **URL re-read:** https://www.nasdaq.com/articles/nyse-resolves-glitch-showed-99-percent-drops-barrick-gold-other-stocks
- **Required fix:** Either cite a source that actually states the threshold/window/count (e.g., NYSE's own update or the Reuters/Fortune reporting) or restore Arm 4's "corroborated in search-result reporting only" label in the fixture text.

### F-4 — MEDIUM — 2025-12-24 half-day is labelled "Confirmed" in the table on single-source secondary evidence

- **Draft claim:** §(c) table, 2025-12-24 row: "Confirmed early close."
- **What the evidence actually is:** The live NYSE hours page now shows only 2026–2028 (confirmed on re-read: https://www.nyse.com/trade/hours-calendars). The 2025-12-24 early close rests on a Dec 23, 2025 TheStreet article quoting NYSE wording verbatim ("Each market will close early at 1:00 p.m. … on Wednesday, December 24, 2025") — I re-read the article and the quote is there, attributed to the NYSE calendar page. The draft's §(f) source note **does** disclose this provenance ("wording as quoted in a Dec 23, 2025 article sourced to this page"), which is adequate disclosure at the source-list level. But the §(c) table — the part a fixture builder will actually use — carries the unqualified word "Confirmed," the same label as the 2024 dates that rest on NYSE's own dated calendar PDF. That is a grade the sourcing does not quite earn.
- **URLs re-read:** https://trending.thestreet.com/markets/is-the-stock-market-open-on-christmas-eve-and-christmas-day-2025-nyse-nasdaq-holiday-schedule · https://www.nyse.com/trade/hours-calendars
- **Required fix:** In the §(c) table row, change to "Confirmed via verbatim NYSE wording quoted in a Dec 23, 2025 secondary article; live NYSE page no longer shows 2025" (the archival-PDF lesson already in the row stays). No change needed to the date itself — I have no reason to doubt it.

### F-5 — LOW — NOCP recalculation fixture leans on a 2003 procedure that predates the Closing Cross

- **Draft claim:** §(a) #15 and §(c) fixture 2 present HTA #2003-009's dissemination at 16:01:30 ET and recalculation until 17:15 ET as the NOCP correction lineage mechanism.
- **What the page actually says:** HTA #2003-009 (re-read in full) describes the *original* 2003 NOCP: a normalized last-ACT-trade calculation, not the Closing Cross price (the cross-derived NOCP and the "@9" override come from the 2014 sources the draft also cites, where SEC Release 34-72760 states the Closing Cross price *is* the NOCP). The draft carries the "(2003-vintage — current window to be re-confirmed)" caveat in both places, which is why this is Low, not higher. But neither place notes that the 2003 window governed a *different NOCP construction*, so its transfer to cross-derived closes is an inference, not just a possibly-stale minute.
- **URL re-read:** http://www.nasdaqtrader.com/Content/NewsAlerts/2003/headtraderalerts/hta2003-009.pdf
- **Required fix:** Add one clause to fixture 2: "2003 procedure predates the Closing Cross NOCP; window transfer to cross-derived closes is assumed, to be confirmed against the current NOCP specification during the pilot" (the pilot-confirmation step is already promised — name what it must confirm).

### F-6 — LOW — "@9" fixture omits the dissemination conditions

- **Draft claim:** §(c) fixture 1 describes "@9" as disseminated "when the Closing Cross price overrides the consolidated last sale."
- **What the pages actually say:** DTN #2014-23 (re-read) conditions dissemination on a closing cross of **100 shares or greater** *and* the cross price differing from the consolidated last sale; SEC 34-72760 Rule 4754(a)(4) says "one round lot or more." Arm 4 stated the ≥100-share condition; the draft's §(c) summary dropped it (its §(a) #15 summary also omits it). A fixture built from §(c) alone could assert "@9" presence on a sub-100-share cross date.
- **URLs re-read:** https://nasdaqtrader.com/TraderNews.aspx?id=dtn2014-23 · https://www.sec.gov/files/rules/sro/nasdaq/2014/34-72760.pdf
- **Required fix:** Restore "≥1 round lot / ≥100 shares and price differs" to fixture 1.

### F-7 — LOW — "No exchange license needed for historical access" rests on search-text sourcing in Arm 1

- **Draft claim:** §(a) #17: "Documented: no exchange license is needed merely to access historical (≥24 h) data."
- **What I could verify:** The pricing page's redistribution passage is confirmed verbatim on re-read ("Databento doesn't apply any redistribution restrictions… Most of our datasets can be redistributed internally or externally after 24 hours"). The no-license-for-historical proposition itself comes from Databento's licensing guide, which Arm 1 read only as search-result text (it says so). My search re-surfaced the same guide with the supporting lines ("a license is not required for historical data"; "Anything T+1 (24 hours and earlier) doesn't require a license"), so the claim is corroborated — but the draft presents it at the same "Documented" strength as claims resting on fully opened pages, and §(f) does not list the guide at all.
- **URLs re-read / re-searched:** https://databento.com/pricing · Databento licensing guide via search (https://databento.com/blog/understanding-exchange-fees)
- **Required fix:** Add the licensing guide to §(f) with a "read in search-result text" note, or soften #17's access line to match. Retention/derived-results being unverifiable-at-$0 is stated correctly and needs no change.

### F-8 — LOW — Historical-immutability detection route is weaker than §(a) #16 implies

- **Draft claim:** §(a) #16 names `get_dataset_condition` as "the documented detection route" for restatement, and §(d) item 2 expects per-date last-generated/modified dates from it.
- **What Arm 1 actually documented:** the condition call returns "the date when **any schema** in the dataset on the given day was last generated or modified" — dataset-day granularity, not `statistics`-schema granularity. A regeneration of MBO alone would move the date; conversely the draft's phrasing could be read as schema-specific detection. The 2026-10-31 restatement itself (pre-2023-11-28 instrument IDs extended back, EST after-hours fix, midnight snapshots for MBO/definition/status, retroactive across full history, live unaffected) is confirmed verbatim on the blog page I re-read.
- **URL re-read:** https://databento.com/blog/nasdaq-historical-data-changes-2026-09
- **Required fix:** One-word-class fix: state in #16/§(d) that condition dates are per dataset-day across all schemas, so they are a change *alarm*, not schema-level proof.

---

## Assessment of the draft's three strongest conclusions

1. **"First published closing-cross price qualifies"** — The evidence supports something **weaker**, and the draft mostly knows it: what is documented is a venue Cross Trade execution price, normalized into stat_type 11, carrying a receiver timestamp of documented accuracy — with preservation of that timestamp in historical files implied-not-stated, no per-record bad-timestamp screening possible on this schema, and correction behaviour inside the schema wholly undocumented. That supports "qualify-with-limits as the Databento-received cross value, estimand narrowed to first-published, specimen confirmation pending" — which is exactly §(e) caveat 1. It does not yet support the unqualified "Timestamp verified" grade in §(a). Fix per F-1; the conclusion then stands.
2. **Sub-dollar cost bound** — **Not a bound** (F-2). It is a well-labeled estimate whose arithmetic is exact and whose conclusion holds under every rate actually documented anywhere in the docs — but the operative rate is unpublished and uncapped in public docs. The $250-ceiling conclusion is nonetheless robust under a much stronger stress (100× the highest example rate ≈ $20–$25); the draft should argue that instead of claiming sub-dollar as a bound.
3. **PROCEED recommendation** — **Follows**, once F-1/F-2 wording is fixed. The design's stop rule fires only if *neither* a bounded sample *nor* a credible qualification path exists. A bounded sample exists in the sense the rule intends: fixed symbol, fixed schema, fixed date list (§(c)), and a byte volume so small that cost stays far under the $250 ceiling under any rate stress short of the absurd. A credible qualification path exists and is fully specified in §(d): every unverifiable-at-$0 item names a free, documented, account-gated route (`get_cost`/`get_record_count`/`get_billable_size`/`list_unit_prices`, `get_dataset_range`/`get_dataset_condition`, specimen pull, License Manager terms), and the metadata calls are documented as free once authenticated. Nothing in my re-read contradicts any of those routes. PROCEED with the draft's three binding caveats — plus F-1's grade correction — is the right call. What would change it is correctly stated in the draft's final paragraph.

---

## Claims I independently confirmed (page re-read, 2026-11-28)

**Databento — schema & feed**
- XNAS.ITCH publishes only stat_types **1, 11, 16** (by-dataset table, XNAS.ITCH row) — https://databento.com/docs/schemas/statistics
- Stat_type 11 generic description is "last trade price"; stat_type 16 is for auctions "neither the official opening auction nor the official closing auction"; stat_type 20 (Indicative close) is **not** in the XNAS.ITCH row — same page.
- Statistics records are normalized Cross Trade messages, categorized Opening (Opening Cross) / Closing (Closing Cross) / Uncrossing (EMC Halt/IPO) — https://databento.com/docs/datasets/xnas-itch
- "At the conclusion of the Opening Cross at 9:30 and the Closing Cross at 16:00, a statistics record will be published with the official opening/closing price" — same page.
- Empty cross: `quantity = 0`, `price = UNDEF_PRICE` — same page. (Note: that page prints the sentinel as …808 while common-fields prints INT64_MAX …807; the draft wisely quotes no digit — no finding.)
- `update_action` enumerates only Add (1) / Delete (2), "Deleted is only used with some stat_types"; no modified/corrected value; no correction/supersession language anywhere on the statistics or XNAS.ITCH pages — both pages above.
- Statistics field list contains **no `flags` field**; `ts_ref` and `stat_flags` are unpopulated for stat_types 1/11/16 per the types table; `rtype` always 24 — statistics page.
- `ts_in_delta` for XNAS.ITCH "does not convey any additional information… equivalent to `ts_recv − ts_event`"; XNAS.ITCH messages have at most one (exchange) timestamp — XNAS.ITCH page.
- Statistics is an L0 schema; Databento "doesn't compute these statistics" (venue-provided) — https://databento.com/docs/schemas/whats-a-schema and statistics page.

**Databento — timestamps**
- `ts_recv`: capture-server receipt; hardware timestamping, GPS/PTP sync, slewed/monotonic per symbol, sub-microsecond accuracy; historical requests filtered on `ts_recv` as index timestamp; publisher timestamps passed through unadjusted with non-monotonicity preserved; `instrument_id` "only guaranteed to be unique within a given day" — https://databento.com/docs/conventions/common-fields-enums-types
- Precision 4–10 ns; accuracy under 100 ns to under 1 µs by capture-server location; ns resolution; GPS grandmasters PTP class 6, <25 ns vs UTC, rubidium holdover; **no guarantee** for publisher timestamps (`ts_event`, `ts_in_delta`); per-dataset exception rule — https://databento.com/docs/architecture/timestamping-guide
- `F_BAD_TS_RECV` = 1<<3, "ts_recv value is inaccurate due to clock issues or packet reordering" — common-fields page (flags table).
- MBO snapshot exception is real: snapshot records carry `F_SNAPSHOT` + `F_BAD_TS_RECV` with `ts_recv` set to snapshot generation time — MBO-schema behaviour, correctly not imputed to statistics — https://databento.com/docs/conventions/mbo-snapshot
- Latency page defines matching-engine vs feed latency and publishes **no** XNAS.ITCH latency figure; no page equates Databento receipt with public/SIP dissemination — https://databento.com/docs/examples/algo-trading/latency?lang=http (and absence confirmed across all pages above).
- 2026-10-31 retroactive restatement: new instrument IDs for pre-2023-11-28 data, EST after-hours fix, midnight UTC snapshots (MBO/definition/status), full-history retroactive, live unaffected — https://databento.com/blog/nasdaq-historical-data-changes-2026-09

**Databento — coverage & pricing**
- Dataset-level coverage "Available from, 2018-05-01, UTC" with the warning "Historical data availability could vary between schemas"; 15-schema list including Statistics; usage-based pricing shown only as "Estimated - GB"; plan prices Standard $199 / Plus $1,500 / Unlimited $4,000 — https://databento.com/catalog/us-equities
- "5+ years of historical US equities data, starting from May 1, 2018 and continuously available on a T+1 basis"; live XNAS.ITCH restricted to commercial users with a Nasdaq license agreement — https://databento.com/blog/nasdaq-totalview-live/
- Billing per GB of uncompressed binary (DBN) size; CSV/JSON transcoding free; compression irrelevant to cost; batch billed once, 30-day re-download — https://databento.com/pricing
- Historical $/GB, no monthly subscription fee for usage-based historical; live requires a plan; definitive quote via portal Data request page; **$125 new-user credit**, shared per team, 6-month expiry, auto-applied — https://databento.com/docs/faqs/usage-pricing-and-data-credits (credit also on pricing and stocks pages)
- US Equities historical "from $0.40/GB" floor — https://databento.com/stocks
- `get_cost`/`list_unit_prices` require an API key (HTTP Basic, `db-…`); the worked example is `dataset=OPRA.PILLAR` with historical `statistics: 11`, live `statistics: 13.2`, `ohlcv-1d: 600`, `trades: 280` — example-only, exactly as the draft labels it — https://databento.com/docs/api-historical/metadata/metadata-get-cost
- **No XNAS.ITCH `statistics` $/GB rate appears on any public page I opened** — the draft's NOT FOUND is correct.
- §(b) arithmetic: fully recomputed, exact (see F-2); all inputs labeled as the draft claims.

**Splits & calendar (all weekdays verified with `date -d`, America/New_York)**
- 2021 4:1: record date **June 21, 2021** (Mon); distribution after close **July 19, 2021** (Mon); split-adjusted trading **July 20, 2021** (Tue) — the brief's original June ex-date claim was indeed wrong and the draft's correction is right — https://www.sec.gov/Archives/edgar/data/1045810/000104581021000056/pr-may2021.htm and Form 8937 (action date 07/19/2021; record June 21; distribution July 19) — https://investor.nvidia.com/files/doc_downloads/form_8937/Form-8937-07_19_2021-stock-split.pdf
- 2024 10:1: record close **June 6, 2024**; distribution after close **June 7, 2024** (Fri, last old-unit session); split-adjusted trading **June 10, 2024** (Mon) — issuer FAQ Q5/Q10/Q12/Q18 — https://investor.nvidia.com/files/doc_downloads/2024/06/nvidia-2024-stock-split_faq_investors.pdf
- NYSE 2024 calendar carries the "Early Market Close at 1pm eastern" class and is dated Dec 14, 2023 (the PDF's text layer does not preserve which dates are shaded, so Jul 3 / Nov 29 rest on the calendar's visual marking as the arms read it — consistent with the standing NYSE early-close rules) — https://www.nyse.com/publicdocs/ICE_NYSE_2024_Yearly_Trading_Calendar.pdf
- All ten §(c) weekdays check out (2020-09-16 Wed, 2023-04-19 Wed, 2021-06-21 Mon, 2021-07-19 Mon, 2021-07-20 Tue, 2024-06-07 Fri, 2024-06-10 Mon, 2024-07-03 Wed, 2024-11-29 Fri, 2025-12-24 Wed), and 2025's day-after-Thanksgiving early close is indeed Nov 28 (Fri), not Nov 29.

**Correction mechanisms**
- "@9": Corrected Consolidated Last, zero volume, disseminated **15 minutes after the close**, only when cross ≥100 shares and cross price differs from consolidated last sale — https://nasdaqtrader.com/TraderNews.aspx?id=dtn2014-23
- SEC 34-72760, Rule 4754(a)(4): "The Nasdaq Closing Cross price will be the Nasdaq Official Closing Price"; 15-minute dissemination of the NOCP as Consolidated Last Sale where ≥1 round lot executed and price differs; modifier volume zero, once per day per symbol — https://www.sec.gov/files/rules/sro/nasdaq/2014/34-72760.pdf
- HTA #2003-009: NOCP disseminated 4:01:30 p.m. ET, "recalculated and re-disseminated if the trade underlying the NOCP is cancelled or corrected at any time prior to 5:15 p.m. ET" — verbatim (vintage caveat per F-5) — http://www.nasdaqtrader.com/Content/NewsAlerts/2003/headtraderalerts/hta2003-009.pdf
- TAQ v4.3 Trade Correction Indicator: `01` = original trade, late corrected, "contains the original time – HHMM and the corrected data"; `12` = correction record following `01`, "contains the correction time and the original 'incorrect' data" — the draft's lookahead-trap reading is exactly what the spec says — https://beta.nyse.com/publicdocs/nyse/data/Daily_TAQ_Client_Spec_v4.3.pdf
- No documented NVDA official-close correction for any of the ten §(c) dates was found by the arms, and nothing in my re-reads contradicts that NOT FOUND (it is correctly stated as absence of a public notice, not proof of absence).

**Alpaca (cross-check only)**
- Basic = Free, Algo Trader Plus = **$99/month**; both tiers "Historical data timeframe — Since 2016"; Basic historical limitation "latest 15 minutes" — https://docs.alpaca.markets/us/v1.1/docs/about-market-data-api
- Historical SIP without subscription requires `end` at least 15 minutes old; latest/snapshot SIP endpoints require a subscription; error text "subscription does not permit querying recent SIP data" — https://docs.alpaca.markets/us/v1.1/docs/market-data-faq
- Condition `M` (Market Center Official Close) updates **none** of bar open/close, high/low, or volume (all 🔴 in the FAQ table) — bars are trade-aggregated; a bar close is not the official close; draft's "audit use only" disposition is correct — same page.
- `adjustment` default is `raw` (unadjusted) — https://alpaca.markets/learn/fetch-historical-data (the stockbars reference page's text extraction remains limited to the `asof` description, as Arm 4 flagged; the verdict rests on the Learn guide, as the draft's sourcing reflects).
- No Alpaca page promises first-published/vintage bar values — draft's NOT FOUND-equivalent limit is correct.

---

## Discharge conditions

Ship after: **F-1** (grade downgrade + §(e) wording), **F-2** (bound → expectation rewording + overhead label restored). **F-3** and **F-4** should be fixed in the same pass (citation/label corrections, minutes of work). **F-5 – F-8** may be carried as explicit caveats if not fixed, but all four are one-line edits and there is no reason to carry them. No finding requires new research, an account, or any spend.

*Checker check performed at $0, public pages only, 2026-11-28. This verdict is the checker's own work from the pages listed; it does not rely on any arm file's say-so for any confirmed claim above.*
