# Phase 0 — Source Qualification Report: NVDA official close via Databento XNAS.ITCH `statistics`

**Status: FINAL — independent checker verdict: SHIP WITH CAVEATS (2026-11-28). All 8 checker findings (2 High, 2 Medium, 4 Low) discharged in this revision; see the Checker disposition note below. Checker verdict file: `phase0/checker-verdict.md`.**
**Date:** 2026-11-28 · **Spend during Phase 0: $0** (no purchases, no account enrollment, no API keys, no sign-ups — public provider documentation and documented public sources only).
**Scope qualified:** Databento `XNAS.ITCH`, schema `statistics`, one symbol (NVDA), 2019-01-01 warm-up through 2025-12-31, per PIT-REPLAY-DESIGN.md §4 item 1 and §7 Phase 0. Alpaca SIP bars qualified only as a cross-check (design §4 item 1, second part).
**Evidence base:** four worker-arm files in `phase0/` (arm1-databento-schema.md, arm2-timestamps.md, arm3-pricing.md, arm4-evidence-dates.md), each citing pages actually opened on 2026-11-28.

**Checker disposition (2026-11-28):** F-1 (grades for the close price and `ts_recv` downgraded to conditional — preservation of historical `ts_recv` is implied, not verbatim-documented) — fixed in §(a) #1/#3 and §(e). F-2 ("sub-dollar" is an expectation, not a bound; DBN-overhead and records/day assumptions restored) — fixed in §(b) and §(e). F-3 (BRK.A bust specifics are corroborated in search-result reporting, not in the cited article) — label restored in §(c). F-4 (2025-12-24 confirmation rests on a secondary article quoting NYSE) — label fixed in §(c). F-5 (2003 NOCP procedure predates the Closing Cross; window transfer is an inference) — clause added. F-6 ("@9" ≥100-share condition restored) — fixed. F-7 (historical-access license claim rests on a guide read in search-result text) — sourcing noted in §(a) #17 and §(f). F-8 (`get_dataset_condition` is per dataset-day across all schemas — a change alarm, not schema-level proof) — fixed in §(a) #16 and §(d).

**Evidence grades** (design §2): **Timestamp verified** = versioned original dissemination or trustworthy receiver record with documented precision/zone/sequence. **Day verified** = value documented as public by end of a known local date. **Reconstructed or ambiguous** = current snapshot, assumed delay, mutable text, or unresolved correction lineage — diagnostics only.

---

## (a) Per-field disposition table

Source for all Databento field facts: statistics schema page and XNAS.ITCH feed-spec page (see Sources). XNAS.ITCH publishes only stat_types **1** (Opening price), **11** (Close price), **16** (Uncrossing price); statistics records are normalized Nasdaq Cross Trade messages; at the conclusion of the Closing Cross at 16:00 "a statistics record will be published with the official opening/closing price."

| # | Field / item | Evidence grade | Verdict | Basis and limits |
|---|---|---|---|---|
| 1 | `price` on stat_type 11 (closing-cross price) | Timestamp verified — **conditional** (receiver-bounded by `ts_recv`; historical `ts_recv` preservation strongly implied but not stated verbatim in public docs; first-published status pending specimen confirmation) | **Qualify-with-limits** | It is the venue's Closing Cross execution price, not a Databento computation. Limit: no documented supersession path exists if the underlying cross trade is later corrected (see #15). The qualified estimand at this stage is the **first published closing-cross price**; the design (§4.1) already sanctions a separate first-published-cross test if official-close corrections prove unavailable. |
| 2 | `quantity` on stat_type 11 | Timestamp verified | **Qualify** | Shares matched in the cross. Empty cross is documented: `quantity = 0` and `price = UNDEF_PRICE` — the replay must treat that pair as "cross ran, no official price" (typed gap), never as a price of 0 or null-as-zero. |
| 3 | `ts_recv` | Timestamp verified — **conditional** (receiver record; preservation in historical files implied, not verbatim-documented; no per-record bad-timestamp screening possible on this schema) | **Qualify-with-limits** | Databento's NY4 capture-server receipt time, hardware (FPGA) timestamping, GPS/PTP sync; ns resolution, documented accuracy under 100 ns to under 1 µs vs UTC; guaranteed monotonic per symbol; historical requests are filtered on it as the index timestamp. Limits: (i) no public page states verbatim that historical `ts_recv` is the preserved original live-capture value — strongly implied, not guaranteed in words; (ii) statistics records carry **no `flags` field**, so the documented `F_BAD_TS_RECV` bad-timestamp flag has no carrier on these records and cannot be screened per-record; (iii) "public by `ts_recv`" is defensible only under the design's observer definition — disseminated on the TotalView-ITCH feed and received at Databento's NY4 capture point. The docs do not equate Databento receipt with public/SIP dissemination and publish no exchange→Databento latency figure. |
| 4 | `ts_event` | Timestamp verified (exchange-stamped, quality unguaranteed) | **Qualify-with-limits** | Nasdaq matching-engine timestamp, passed through unadjusted; non-monotonicity preserved; Databento expressly does not guarantee publisher-timestamp accuracy/precision. Usable for diagnostics and ordering cross-checks; the eligibility bound is `ts_recv`, not `ts_event`. |
| 5 | `sequence` | Timestamp verified | **Qualify** | Venue message sequence number; supports the design's feed-sequence tie rule. |
| 6 | `stat_type` | — (discriminator) | **Qualify** | Only 1/11/16 exist for XNAS.ITCH. Stat_type 20 (Indicative close price) is **not** published for this dataset — no indicative-close statistics record exists to leak or to use. Stat_type 16 (halt/IPO/EMC uncrossing) must never be read as a close. |
| 7 | `instrument_id` | — (identifier) | **Qualify-with-limits** | Documented as "only guaranteed to be unique within a given day." Cross-day joins must go through the definition schema / symbology per day; never key history on `instrument_id` alone. Note also the documented 2026-10-31 restatement: new `instrument_id` assignments were extended back over pre-2023-11-28 data — pull vintage must be recorded (see #16). |
| 8 | `publisher_id`, `channel_id`, `rtype` | — (provenance) | **Qualify** | Publisher/venue identification, channel, record-type sentinel (always 24). No qualification risk identified. |
| 9 | `ts_ref` | — | **Reject (no role)** | Documented as not populated for stat_types 1/11/16. |
| 10 | `ts_in_delta` | — | **Reject (redundant)** | For XNAS.ITCH documented as conveying no additional information; identically `ts_recv − ts_event`. XNAS.ITCH has only one exchange timestamp, so matching-engine vs feed latency cannot be separated — recorded as a known limitation, not a defect. |
| 11 | `update_action` (as a correction channel) | — | **Unverifiable-at-$0** | Enumeration is Add (1) / Delete (2); Delete is documented as "only used with some stat_types," and no public page states it is ever emitted for stat_types 1/11/16. There is **no documented "modified/corrected" value**. Whether deletions occur for close records can only be settled with a data sample (account-gated). |
| 12 | `stat_flags` | — | **Reject (no role)** | No XNAS.ITCH vocabulary documented; not populated for stat_types 1/11/16 per the by-dataset types table. |
| 13 | Dataset coverage start (2018-05-01) | Day verified (documented availability) | **Qualify** | Catalog: "Available from, 2018-05-01, UTC"; blog: available from May 1, 2018 on a T+1 basis. Covers the 2019 warm-up and the full 2020–2025 window at dataset level. |
| 14 | `statistics`-schema-specific availability start; per-date condition / missing months | — | **Unverifiable-at-$0** | The catalog warns availability "could vary between schemas" and publishes no schema-level start. The documented checks (`metadata.get_dataset_range`, `metadata.get_dataset_condition` — the latter also exposes per-date "last generated or modified" dates) are API-key-gated. |
| 15 | Corrected official close (original → corrected lineage) | Reconstructed or ambiguous | **Reject as a documented capability of this source** | Databento's public docs document **no** correction/supersession path for a statistics close record: no corrected-close message, no revision flag, no documented effect of a Nasdaq Broken Trade on a published statistics record. On the exchange side the lineage mechanisms exist but live outside this schema: the NOCP is recalculated and re-disseminated if the underlying trade is cancelled/corrected before 17:15 ET (Nasdaq HTA #2003-009 — 2003-vintage, predating the Closing Cross NOCP; transferring its window to cross-derived closes is an inference, to be re-confirmed against the current NOCP specification), and the UTP "@9" Corrected Consolidated Last is disseminated 15 minutes after the close when the cross is ≥1 round lot / ≥100 shares and its price overrides the consolidated last sale. Whether either event ever surfaces inside XNAS.ITCH `statistics` (e.g., as a second stat_type-11 record or a Delete) is undocumented — see open items (d). |
| 16 | Historical-file immutability | — | **Qualify-with-limits** | Not guaranteed. Databento's own blog documents a 2026-10-31 retroactive restatement across XNAS.ITCH history (pre-2023-11-28 instrument IDs, an EST after-hours fix, midnight snapshots). A pull's vintage/restated state must be recorded in the archive manifest, exactly as the design's sealed-manifest rule requires; `get_dataset_condition` (account-gated) is a documented change *alarm* — its dates are per dataset-day across **all** schemas, not statistics-specific, so it flags that something on that day was regenerated, not what. |
| 17 | Rights: access, retention, derived results | — | **Access: qualify. Retention / derived-results rights: unverifiable-at-$0** | Documented (redistribution passage verbatim on the pricing page; the no-license-for-historical proposition rests on Databento's licensing guide, read in search-result text — see §(f)): no exchange license is needed merely to access historical (≥24 h) data; Databento imposes no redistribution restriction of its own beyond publisher pass-through ("most datasets can be redistributed internally or externally after 24 hours"); live XNAS.ITCH is a different, commercial-only regime and is out of scope. Not stated on any readable public page: a retention period for downloaded files, or rights to retain derived results after an account ends. The User Agreement page's body was not readable in text fetch; per-dataset terms live in the portal License Manager (account-gated). |
| 18 | Alpaca SIP daily bar close (cross-check only) | Reconstructed or ambiguous | **Qualify-with-limits (audit use only)** | All five design claims verified against Alpaca's own docs (see §(c) note and arm4): SIP historical bars on the $0 Basic plan (historical only — end at least 15 minutes old), history since 2016, `adjustment=raw` available and default, Algo Trader Plus $99/month (not needed). Limits, documented by Alpaca itself: bars are trade-aggregated and condition `M` (Market Center Official Close) does **not** update bar OHLCV — so a bar close is not the official close; and no Alpaca doc promises first-published/vintage values. Use: discrepancy-flagging of dates. Never qualification by equality. |

---

## (b) Scoped cost result

**Exact quote: NOT OBTAINABLE at $0 without an account — precise blocker.** Databento bills historical data **per GB of uncompressed binary (DBN) size**, at a unit price that varies by dataset × schema × feed mode. The XNAS.ITCH `statistics` $/GB rate is **not published on any public static page** (the catalog shows only "Estimated - GB"), and the documented exact-quote routes are credential-gated: `metadata.get_cost`, `metadata.get_record_count`, `metadata.get_billable_size`, and `metadata.list_unit_prices` all require an API key (HTTP Basic, `db-…` key from the portal). Those metadata calls are themselves free once authenticated. An account also unlocks the portal Data request page (definitive quote) and a documented **$125 new-user credit** (signup, shared per team, 6-month expiry, auto-applied). No subscription is required for usage-based historical data, and no minimum charge is documented.

**Bounded estimate (supporting, every input labeled)** — scope: XNAS.ITCH / `statistics` / NVDA / 2019-01-01 → 2025-12-31:

- Trading days: 1,764 — ASSUMED (252/yr × 7).
- Records/day: 2–3 — ASSUMED, basis DOCUMENTED: only stat_types {1, 11, 16} are published for XNAS.ITCH; open and close are once-per-session events. (Per-day count itself: NOT FOUND in docs.)
- Records total: 3,528–5,292. Record size 64 B (80 B sensitivity) — ASSUMED from public DBN crate documentation.
- Billable size: 0.000226–0.000339 GB (64 B) — negligible under any rate. (Excludes any DBN file/metadata overhead — ASSUMED negligible, per Arm 3; and the 2–3 records/day figure is an ASSUMED planning case with no documented per-day maximum, since stat_type 16 uncrossing records are event-driven.)
- At the US Equities documented floor $0.40/GB: ≈ $0.0001. At $11.00/GB (documented only as the OPRA.PILLAR `statistics` worked example — **not** the XNAS rate, used illustratively): ≈ $0.0025–$0.0037. At $600/GB (the highest schema rate in the docs' own example table — deliberate over-bound): ≈ $0.14–$0.20 (≤ ~$0.26 at 80 B).

**Headline: the scoped request is sub-dollar under every documented rate examined — plausibly under $0.01. That is an expectation, not a bound: the true XNAS.ITCH `statistics` rate is unpublished and has no documented ceiling (a rate above ≈ $2,364/GB would break $1 at the maximum estimated size). What makes cost a non-issue against the design's proposed $250 one-time ceiling is the stronger stress: even at 100× the highest rate in the docs' example table ($60,000/GB), the scoped pull costs ≈ $20–$25. The exact figure remains behind the account gate — a formality, not a budget risk.**

---

## (c) Pilot test-date list — and what each must prove

**Correction to the Phase 0 brief (and to any fixture built from it): the 2021 split dates originally briefed were wrong.** June 21, 2021 was the **record date**. Per NVIDIA's SEC-filed May 21, 2021 release and Form 8937: distribution was after the close on **July 19, 2021**; split-adjusted trading began **July 20, 2021**. A fixture keyed to June would apply the 4:1 factor ~a month early. The 2024 dates as briefed are confirmed.

| Date | Class | What the pilot must prove |
|---|---|---|
| 2020-09-16 (Wed) | Ordinary session (2020 control) | The boring case, hand-reproducible: official close, complete feature receipt, score — no exception path taken. Also tests early-window warm-up maturity. |
| 2023-04-19 (Wed) | Ordinary session (2023 rehearsal-year control) | Same boring-case proof in the rehearsal year; close reconciled against the Alpaca SIP cross-check with any discrepancy explained, not averaged. |
| 2021-06-21 (Mon) | Split **record date** (control) | Information only: the split is announced/approved and knowable, but units and prices are still old-unit; no factor is applied on this date. |
| 2021-07-19 (Mon) | **Last old-unit session**, 4:1 | As-published close is in pre-split units (~4× the retro-adjusted value a modern database shows); the source must be able to present the as-published unit basis, and settlement across the boundary multiplies the post-split close by 4. |
| 2021-07-20 (Tue) | **First new-unit session**, 4:1 | First natively new-unit session; the ~4× level drop is a unit change, not a −75% return; pre-announcement history slices are byte-identical with and without the future split (prefix invariance). |
| 2024-06-07 (Fri) | **Last old-unit session**, 10:1 | Same unit proof at 10× (as-published close ~$1,208.88 vs 120.89 split-adjusted in the local chart). Record date was June 6 — must not be confused with the trading boundary. |
| 2024-06-10 (Mon) | **First new-unit session**, 10:1 | First natively new-unit session; ~10× drop is a unit change. Announcement lineage: announced May 22, 2024 — a May 21 slice contains no split information; a May 23 slice may contain the pending event with units unchanged. |
| 2024-07-03 (Wed) | Half-day (13:00 ET close) | Closing-cross time, eligibility bounds, and any hourly sequence key off 13:00 ET, not 16:00. Confirmed early close (NYSE 2024 calendar). |
| 2024-11-29 (Fri) | Half-day (13:00 ET close) | Same half-day proofs in a second part of the year; thin-liquidity gaps must surface as gaps, not fills. Confirmed early close. |
| 2025-12-24 (Wed) | Half-day (13:00 ET close) | Same proofs at the experiment window's end; tests that the calendar source extends through 2025 (historical calendars must be archived as dated PDFs — the live NYSE page now shows only 2026–2028). Confirmed via verbatim NYSE wording quoted in a Dec 23, 2025 secondary article; the live NYSE page no longer shows 2025. (2025's day-after-Thanksgiving early close is Nov 28, not Nov 29.) |

**Original-vs-corrected close evidence:** a documented correction to NVDA's official close was **NOT FOUND for any of the ten dates** — no Nasdaq Trader notice, exchange notice, or news report. That is absence of a public notice, not proof no tape-level recalculation ever occurred. The pilot therefore tests the correction *procedure* against specification-grade fixtures, all publicly documented:

1. **"@9" Corrected Consolidated Last** (Nasdaq Data Technical News #2014-23; SEC Release 34-72760): disseminated 15 min after the close, zero volume, only when the Closing Cross is ≥1 round lot / ≥100 shares and its price differs from the consolidated last sale. Fixture asserts invisibility at close+14 min, visibility at close+15 min, original value retained.
2. **NOCP recalculation window** (Nasdaq HTA #2003-009): NOCP first disseminated 16:01:30 ET, recalculated/re-disseminated on cancel/correction of the underlying trade until 17:15 ET. Fixture: original → cancel → corrected inside the window yields an original label plus a supplementary corrected label, never a silent overwrite. (2003-vintage source: the 2003 procedure predates the Closing Cross NOCP — it governed a normalized last-trade calculation — so transferring its window to cross-derived closes is an inference; the pilot must confirm the window against the current NOCP specification.)
3. **NYSE Daily TAQ 01/12 pair** (spec v4.3): the retrospective `01` row sits at the original time but already carries corrected data; the original value survives only in the paired `12`. Negative control: a leaky adapter that exposes the corrected value at the original time must fail.
4. **Real bust — BRK.A, 2024-06-03**: erroneous $185.10 print during the CTA/LULD glitch; NYSE busted all BRK.A trades 09:50–09:51 ET at/below $603,718.30 (~40 symbols affected). Adapter test: the print is genuinely public before the ruling and must not be retro-erased from that morning's information set; after the ruling's eligibility time it cannot stand as a valid trade. (Same week as the 2024 split pair — also a calendar-adjacency stress.) Sourcing note: the specific figures ($185.10, $603,718.30, 09:50–09:51, ~40 symbols) are corroborated in search-result reporting of NYSE's update (e.g., The Trade News); the nasdaq.com article cited in §(f) confirms the glitch, the near-100% BRK.A drop, and the bust decision generally, but does not carry those figures in its fetched text.

---

## (d) Open items that require an account or a paid sample — stated precisely

Account = a free Databento signup yielding a `db-…` API key. No subscription or payment is documented as required for any item below; the metadata calls are free once authenticated, and the documented $125 signup credit would cover the specimen pull many times over. **Creating the account was outside Phase 0's hard limits and has not been done.**

1. **Exact scoped quote.** `metadata.get_cost` + `get_record_count` + `get_billable_size` + `list_unit_prices` for `dataset=XNAS.ITCH, symbols=NVDA, schema=statistics, start=2019-01-01, end=2026-01-01`. Settles the exact $/GB rate and the exact dollar figure (bounded in §(b) as sub-dollar).
2. **Schema-level availability and missing months.** `metadata.get_dataset_range` and `metadata.get_dataset_condition` for XNAS.ITCH/`statistics`: the schema's actual first date, any missing months in 2019–2025, and per-date last-generated/modified dates (per dataset-day across all schemas — a restatement change alarm, not schema-level proof; the baseline for item 16 in §(a)).
3. **Correction behavior inside the schema (the pilot's central empirical question).** A specimen pull of `statistics` for NVDA across the §(c) dates, plus — if a date with a documented NOCP recalculation or cross-trade correction can be identified — that date, to determine empirically: does a corrected close ever appear as a second stat_type-11 record, an `update_action = 2` Delete, or not at all? Public docs are silent; only data can answer this.
4. **Specimen rows generally.** The design's Phase 0 exit evidence asks for specimen rows; no data pull of any kind is possible at $0 without an account, so no specimen rows exist yet. The §(c) dates are the specimen list when the account exists.
5. **Retention and derived-results rights.** The dataset's License Manager terms and the User Agreement body (not readable via public text fetch) — via portal access or written confirmation from Databento. Needed before the project relies on keeping raw files or publishing derived closes indefinitely.

---

## (e) Recommendation: PROCEED — do not stop

The design's stop rule fires only "if neither a bounded sample nor a credible qualification path exists." Neither condition holds:

- **A bounded sample exists and is tiny.** The scoped request is sub-dollar under every documented rate examined and ≈$20–$25 even at 100× the highest example rate (§(b)) — against a proposed $250 ceiling, cost is a non-issue. The sample's dates are fixed (§(c)).
- **A credible qualification path exists and is fully specified.** Every unverifiable-at-$0 item (§(d)) has a named, free, documented route to resolution once a free account exists. Nothing requires a subscription, a paid tier, or a sales conversation.
- **The core field qualifies.** The closing-cross price, its quantity/empty-cross semantics, and a receiver timestamp with documented sub-microsecond accuracy give the replay a Databento-received Closing Cross value, bound by a documented-accuracy receiver timestamp, whose status as the *first published* value the pilot specimen must confirm — under the design's own observer contract (§2: knowability is defined relative to the named feeds — here, TotalView-ITCH as captured at NY4).

**Proceed, with three binding caveats carried into the pilot:**

1. **The estimand is the first published closing-cross price unless the pilot proves otherwise.** Correction lineage inside this schema is undocumented (§(a) #15). The pilot's first empirical job is §(d) item 3. If corrections prove invisible in this source, the trial must be explicitly redefined on the first published cross (a fallback the design already sanctions) or the close definition moved to a source that carries lineage — it must not silently inherit final-NOCP semantics.
2. **`ts_recv` is an observer bound, not a public-dissemination proof.** All eligibility language in downstream documents must use the narrowed definition (disseminated on TotalView-ITCH, received at Databento's NY4 capture), and the missing `flags` carrier on statistics records (§(a) #3) must be recorded as an accepted screening gap.
3. **Account creation is a Jordan decision, not a Phase 0 action.** Phase 0's $0/no-enrollment limit was respected; items in §(d) wait for explicit authorization to create the free account. Nothing in this report authorizes spend — and the eventual data spend is expected to be under $1 (an expectation from documented rates, not a bound — ≈$20–$25 under a 100× rate stress), against the $125 signup credit and the $250 cap.

**What would change this recommendation:** if `get_dataset_condition` (once accessible) shows the `statistics` schema missing material parts of 2019–2025, or if the specimen pull shows stat_type-11 records absent or unreliable on the §(c) ordinary dates — either would downgrade the source to qualify-for-a-shorter-span or reject, per the design's Phase 2 failure actions.

---

## (f) Sources (all accessed 2026-11-28)

Databento:
- https://databento.com/catalog/us-equities — dataset coverage from 2018-05-01, schema list, plan prices, "Estimated - GB"
- https://databento.com/docs/datasets/xnas-itch — Cross Trade → statistics normalization; official open/close statement; empty-cross case; `ts_in_delta` equivalence
- https://databento.com/docs/schemas/statistics — field list, StatType table, by-dataset stat types {1, 11, 16}, `update_action`
- https://databento.com/docs/conventions/common-fields-enums-types — `ts_recv`/`ts_event` definitions, monotonicity, `F_BAD_TS_RECV`, `instrument_id` daily uniqueness, price format
- https://databento.com/docs/architecture/timestamping-guide — precision 4–10 ns, accuracy <100 ns–<1 µs, GPS/PTP, per-dataset exception rule
- https://databento.com/docs/conventions/mbo-snapshot — snapshot `ts_recv` exception (MBO)
- https://databento.com/docs/examples/algo-trading/latency?lang=http — latency definitions
- https://databento.com/blog/nasdaq-historical-data-changes-2026-09 — 2026-10-31 retroactive restatement
- https://databento.com/blog/nasdaq-totalview-live/ — May 1, 2018 / T+1; live-license restriction
- https://databento.com/pricing — per-GB model, $125 credit pointer, redistribution FAQ
- https://databento.com/stocks — US Equities "from $0.40/GB"
- https://databento.com/docs/faqs/usage-pricing-and-data-credits — $/GB billing, no monthly fee, $125 credit terms, definitive-quote route
- https://databento.com/docs/api-historical/metadata/metadata-get-cost — authentication, metered pricing, `get_cost`/`get_record_count`/`list_unit_prices` (OPRA.PILLAR example rates)
- https://databento.com/docs/api-historical/metadata/metadata-get-dataset-range — availability/condition API (key-gated)
- https://databento.com/docs/schemas/whats-a-schema — Statistics = L0 schema
- https://databento.com/legal/databento-user-agreement — opened; body not readable in text fetch (recorded as such, not as absent)
- Databento licensing guide (via https://databento.com/blog/understanding-exchange-fees and app0.databento.com mirror) — read in **search-result text only**, not as a fully opened page; basis for the no-license-for-historical-access proposition in §(a) #17

Nasdaq / NYSE / SEC / NVIDIA:
- https://www.sec.gov/Archives/edgar/data/1045810/000104581021000056/pr-may2021.htm — 2021 split: record June 21, distribution July 19, adjusted trading July 20
- https://investor.nvidia.com/files/doc_downloads/form_8937/Form-8937-07_19_2021-stock-split.pdf — Form 8937, 2021 split dates
- https://investor.nvidia.com/files/doc_downloads/2024/06/nvidia-2024-stock-split_faq_investors.pdf — 2024 split FAQ (record June 6, distribution after close June 7, adjusted trading June 10)
- https://investor.nvidia.com/news/press-release-details/2024/NVIDIA-Announces-Financial-Results-for-First-Quarter-Fiscal-2025/ — May 22, 2024 release
- https://www.nyse.com/publicdocs/ICE_NYSE_2024_Yearly_Trading_Calendar.pdf — 2024 early closes (Jul 3, Nov 29)
- https://www.nyse.com/trade/hours-calendars — early-close rules; 2025-12-24 early close (wording as quoted in a Dec 23, 2025 article sourced to this page; live page now shows 2026–2028 only)
- https://nasdaqtrader.com/TraderNews.aspx?id=dtn2014-23 — "@9" Corrected Consolidated Last
- https://www.sec.gov/files/rules/sro/nasdaq/2014/34-72760.pdf — Closing Cross price is the NOCP; 15-minute "@9" dissemination
- http://www.nasdaqtrader.com/Content/NewsAlerts/2003/headtraderalerts/hta2003-009.pdf — NOCP dissemination 16:01:30 ET; recalculation until 17:15 ET
- https://beta.nyse.com/publicdocs/nyse/data/Daily_TAQ_Client_Spec_v4.3.pdf — TAQ 01/12 correction-pair semantics
- https://www.nasdaq.com/articles/nyse-resolves-glitch-showed-99-percent-drops-barrick-gold-other-stocks — BRK.A June 3, 2024 bust (confirms the glitch, the near-100% drop, and the bust decision; the specific threshold/window figures in §(c) rest on search-result reporting of NYSE's update, per the §(c) sourcing note)

Alpaca:
- https://docs.alpaca.markets/us/v1.1/docs/about-market-data-api — Basic free; history since 2016; Algo Trader Plus $99/month
- https://docs.alpaca.markets/us/v1.1/docs/market-data-faq — SIP historical 15-minute rule; condition `M` does not update bar OHLCV; `asof` mapping
- https://docs.alpaca.markets/us/reference/stockbars — bars reference (extraction limited in Arm 4's run; see arm4 note)
- https://alpaca.markets/learn/fetch-historical-data — `adjustment` default `raw`
- https://docs.alpaca.markets/us/changelog/2026-11-02-adjustment-8f7882f — `adjustment` enum incl. `spin-off`
