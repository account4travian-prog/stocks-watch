# 01 — Current-State Audit: stocks.wardenlog.org

- Audit seat, site-evolution fleet · Written Fri 2026-11-27 (evening CT)
- Scope: inventory and diagnosis only. No redesign proposals; §4 names gaps only.
- Sources read this session: `~/workspace/stocks-page/src/page.html` (492 lines), `src/worker.js` (186), `publish.py`, `fetch_data.py`, `build.py`, `deploy.sh`; goal files `STOCK-ANALYSIS-FORMULATION.md`, `PAPER-TRADING.md`, `ATLAS-ADVISER.md`, `WEBULL-KNOWLEDGE-BASE.md` (skimmed); live `GET https://stocks.wardenlog.org/api/data` fetched during the audit; `hidden_files/` inventory listed and sampled.

---

## 1. What the site does today, section by section

The site is a single page (`src/page.html`, title "NVDA Watch") served by one Cloudflare Worker (`stocks-watch`) with one Durable Object (`FeedStore`). It renders entirely from one JSON document fetched from `/api/data` (page.html line 481, refreshed by the browser every 5 minutes — line 490 — but the underlying data only changes when someone publishes, see §2). Sections, top to bottom:

1. **Ticker tape** (page.html line 69) — NVDA plus AMD, AVGO, INTC, S&P 500, Nasdaq, Dow, SOXX, SMH with price and day %. Rendered from `data.tape`.
2. **Header price block** (lines 74–80) — big NVDA price, day change, and an "as of" label (`snapshot.tsLabel`).
3. **Price chart card** (lines 82–93) — interactive canvas chart of NVDA only: ranges 1D / 1W / 1M / 6M / 1Y / All / custom date range, volume and MA 50/200 toggles, crosshair scrub with tooltip (touch-offset fix and `touch-action:none` shipped 2026-11-25). Data: baked candle arrays (see §2).
4. **Session snapshot card** (lines 95–100) — open/high/low/prev close/volume/avg volume/market cap/consensus target/next earnings, plus day-range and 52-week-range bars. All from the published `snapshot` object.
5. **Scenario fan chart** (lines 103–107) — the current edition's probability fan (median path, 50/80/95% bands) for the horizons the edition published. Live data currently carries only "1 day" and "1 week" fan points.
6. **Scenarios card** (lines 109–112) — the edition's 5-bucket scenario tables (Bull/Base/Bear/Tail-down/Tail-up) with probability, return range, driver and invalidator per bucket; 1-week / 1-month toggle. Clicking a scenario shows its detail text.
7. **Formulation layers card** (line 114) — six layer scores with detail text (live: Fundamentals 74, Industry & position 30, Trend −35, Macro & policy −20, Sentiment & flows 25, Risk overlay 62) plus the risk-cap pill.
8. **Policy-risk gauge** (line 117) — canvas gauge, live value 72/100.
9. **Expected move card** (line 120) — market-implied 1σ moves for 1D / 1W / 1M / earnings horizons.
10. **Drawdown-from-peak chart** (line 124) — computed client-side from the baked daily history.
11. **Chip complex — today** (line 127) — one-day % moves for 10 names/indices (NVDA, AMD, AVGO, INTC, MU, DELL, SOXX, SMH, QQQ, S&P), rendered from `data.peers`, with a tooltip.
12. **News stream** (lines 131–133) — the published briefs/alerts/improvement notes, newest first, with All / Briefs / Alerts / Improvements filters. This is the editions feed: 9 entries live, from the Nov 24 launch note through NVDA-2026-11-27-AM-001.
13. **Forecast ledger & self-improvement card** (lines 135–138) — calibration summary (RPS, Brier, band coverage by horizon, from the forecast book projection), the forecast table (ID, horizon, P(up), 80% band, status), and the daily improvement log (8 entries live).
14. **Atlas research trials card** (lines 141–147, hidden unless research data present) — the T-013/T-014 replay results baked from `src/research.json` at build time.
15. **Paper trades card** (lines 148–164) — the $100,000 desk: equity header and equity-history chart, open trades table (15 open live), per-family scoreboard (Benchmark / Directional / Implied twin / Volatility / Hedge / One-day / Income), recently closed list; then the $100 Account B section (equity, cash, open/closed).
16. **Footer** (line 171) — formulation version and the run schedule ("Watch runs 7:00 AM & 10:00 PM America/Chicago · Improvement loop runs daily after the evening edition").
17. **Glossary** — dotted terms and `?` chips open a plain-language definition sheet (GLOSSARY dict in page.html). This is the page's main explanatory system.

Worker routes (worker.js lines 156–185): `GET /` (the baked page), `GET /api/data`, `GET /api/health`, `POST /api/publish` (Bearer-token gated). There are no other routes — no per-symbol endpoint, no query parameters the server acts on, no user-facing write path of any kind.

## 2. Why it is static and stale — precisely

### 2.1 One symbol, hard-coded at every layer

- `fetch_data.py` line 18 asserts the Yahoo response symbol **is** NVDA (`raise ValueError('expected NVDA chart data')`); both fetch URLs (lines 38–39) name NVDA.
- The publish endpoint rejects any forecast ID not matching `^NVDA-\d{4}-…-(AM|PM)-…$` (worker.js lines 104–108).
- `publish.py` (lines 12–45) validates a brief payload against the NVDA forecast book — AM/PM label, spot price, scenario probabilities, fan bands must all match the registered NVDA edition.
- The SEED state in worker.js (lines 9–75) is an NVDA snapshot, NVDA scenarios, NVDA layers, an NVDA tape.
- Every cron, ledger, desk rule and formulation layer is NVDA-specific in content even where the method is general.

There is no symbol parameter anywhere in the system. A second stock is not a configuration change; nothing in the stack accepts one.

### 2.2 Everything on the page arrives by publish, and publishes happen on a fixed human-scale cadence

The page has exactly two data channels:

- **Durable Object state** (`entries`, `improvements`, `overrides`), written only by `POST /api/publish` from `publish.py`, run by the scheduled agent jobs: AM edition 07:00 CT, PM edition 22:00 CT, paper-desk run 22:15 CT, improvement run 22:35 CT (cron files under `crons/daily/`). Nothing else can write. The browser's 5-minute re-fetch (page.html line 490) only re-reads this state; between publishes it returns identical bytes (`/api/data` cache is 30 s, worker.js line 178).
- **Baked datasets** (`candles.json`, `hourly.json`, `history.json`, `research.json`, and the page HTML itself), inlined into `dist/worker.js` by `build.py` and shipped by `deploy.sh`. These change only when someone manually runs `fetch_data.py` → `build.py` → `deploy.sh`. There is no cron for the fetch; the improvement job's instructions include a Sunday chart refresh, and the files' current state shows how that works in practice (below).

### 2.3 Measured staleness at audit time (live `/api/data`, Fri Nov 27 ~19:35 CT)

- **All three chart series end Tue Nov 24**: candles 261 bars, last bar 2026-11-24 close $155.38; hourly 155 bars, last 2026-11-24 21:00 UTC; history 2,513 bars, last 2026-11-24. The `src/*.json` files were last written Nov 25 ~13:02 CT. So the price chart, drawdown chart, moving averages and every range view (1D through All) are three sessions behind: they contain neither the Nov 25 session (−3.91%) nor today. A visitor scrubbing the "1D" chart is looking at Nov 24's intraday bars.
- **The tape is the launch-day seed.** Live `tape` is byte-identical to worker.js SEED (lines 16–18): NVDA $155.38 −5.86%, AMD $413.27 −8.86%, S&P 7201 — Nov 24 closes. No edition since launch has published a tape override, so the tape has never changed.
- **"Chip complex — today" is also Nov 24.** Live `peers` equals the SEED array (worker.js line 56) exactly. The card title says "today"; the values are three sessions old, and nothing on the card dates them.
- **Expected-move card is the seed too.** Live `expMove` (1D 5.9%, 1W 13.2%, 1M 27%, EARN 34%) equals worker.js line 55 — the Nov 24 values, never overridden.
- **The snapshot is a 7:00 AM premarket label, still served at 19:35 CT** — after the early close: "Fri Nov 27, 7:00 AM CT — premarket (Finnhub 07:57 ET)", price $149.30 (Wednesday's close), after-hours $153.90 +3.08%. It will stay exactly this until the 22:00 PM edition publishes. Intraday, the site has no state between 07:00 and 22:00 at all.
- **Paper desk state is dated Thu Nov 26** ("holiday — Nov 25 close" marks), because the desk marks once daily at 22:15 CT. That is by design (playbook: marked once daily), but it means the page's freshest trading state is routinely a day behind the last session.
- **What is current:** the news stream, ledger/calibration and scenario/layer/policy blocks — i.e., exactly the blocks the twice-daily editions rewrite. The forecast book projection in `/api/data` shows 1 resolved 1-day call (RPS 0.1069, Brier 0.1296, coverage 100%); legacy calib shows n=2, Brier 0.1616.

### 2.4 What a returning visitor actually sees change, and when

- **07:00 CT** — new AM brief at the top of the stream; snapshot, scenarios, layers, policy gauge, fan and ledger rows replaced by the morning edition's values.
- **22:00 CT** — same, PM edition.
- **~22:15 CT** — paper-desk equity, marks, open/closed tables update.
- **~22:35 CT** — an improvement-log entry appears; calibration numbers move only when a forecast horizon has resolved.
- **At most weekly (Sundays, when the refresh step runs)** — chart history advances. In the current deployment it has not advanced since Nov 25's bake of Nov 24 data.
- **Never** — the tape, the peers card, the expected-move card (no publisher writes them), and anything intraday. There is no live quote, no streaming, no per-visit fetch from any market source: the Worker itself calls no external API at request time.

Net: between 07:00 and 22:00 the site is a frozen document; across a weekend it is a frozen document with a Friday timestamp; and three of its most "live-looking" elements (tape, peers, expected move) are launch-day constants wearing today's labels.

## 3. Machinery that already exists and is reusable

All of this exists and has run in production for the watch; none of it is on the site in usable form beyond NVDA display.

1. **Forecast book + scoring engine** — `forecast_book.py` (copies at `~/workspace/stocks-page/forecast_book.py` and `hidden_files/desk-tools/website/forecast_book.py`); store at `hidden_files/forecast-book/watch.sqlite`. Registers an edition with full 5-bucket distributions per horizon and exact target-close timestamps, resolves legs against verified closes, and reports RPS (headline), Brier with Murphy decomposition, interval (Winkler) score and coverage, benchmark ladder (climatology → persistence → market-implied → incumbent), raw and effective N. `publish.py` already refuses to publish a brief whose numbers disagree with the book — the consistency gate is built.
2. **Exchange-session calendar** — `hidden_files/desk-tools/research/us-equity-sessions.json` (502 regular closes, 2026–2027, incl. early closes) plus calendar logic in the desk suite; target closes are derived from it, off-calendar targets rejected.
3. **Formulation v1.2** — `files/STOCK-ANALYSIS-FORMULATION.md`: Layer 0 base rates → Fundamentals / Industry / Trend / Macro-policy with regime weights / Sentiment direction vs crowding / risk overlay (vetoes + caps) → 5-scenario distribution, EV and fan per horizon; Layer 8 daily improvement loop with bounded changes and probation; Layer 9 triple-vet gate, blind challenger, drift tiers. Written for NVDA but the layer structure is symbol-agnostic in form. Trial registry: `hidden_files/trial-registry.md` (T-000…T-015).
4. **Desk cost model** — `files/PAPER-TRADING.md`: fills at chain mid; per option leg per contract, half the quoted spread + $0.65; stock half-spread + 0.02% impact; results also reported at 2×/3× costs. Implemented in the desk suite and `check_form.py`.
5. **Paper desks** — the $100k desk's six slots (Benchmark, Directional, Implied twin, Volatility, Hedge, One-day, Income) with mechanical entry/exit rules, and Account B ($100, fractional shares to 4 dp, single-contract ≤70%-of-equity rule). Ledgers: `hidden_files/forecast-ledger.md`, `hidden_files/paper-trade-ledger.md` (append-only, resolutions appended, never edited).
6. **Nasdaq delayed options-chain fetch** — the desk's chain source (`api.nasdaq.com/api/quote/NVDA/option-chain`, browser UA; rows carry expiryDate, strike, c_Bid/c_Ask/p_Bid/p_Ask). Note: it exists only as a curl instruction inside the paper-trades cron body (step 2), executed by the agent at run time — there is no chain-fetch script or module in the repo to import.
7. **Catalyst-scan method** — `hidden_files/catalyst-scan-2026-11-25.md` and `catalyst-scan-2026-12-01-week.md`: earnings-calendar scan (US-listed, >$20B cap), implied move from the ATM straddle on the relevant expiry, and a defined-risk sketch per name (call-spread and put-spread debit / max gain / breakeven from delayed chain mids). 19 names scanned for Dec 1 week. Method exists as two worked documents, not as code.
8. **T-015 head-to-head protocol** — `hidden_files/head-to-head-earnings-test.md`: pre-registered long-strangle vs iron-condor comparison at identical implied-move-edge strikes on MDB/CRM/RY, scored at 1×/2×/3× costs.
9. **Research desk suite** — `hidden_files/desk-tools/research/`: `atlas_forecast.py` (T-013 joint SPY/SOXX/NVDA vol-scaled scenario paths), `atlas_plan.py` (forecast → cash/share payoff scenarios, goal prices, risk-budgeted exposure), `atlas_strategy.py` (T-014 retail paper portfolios/counterfactuals), `atlas_valuation.py` (forward/reverse FCFF valuation), `atlas_market.py` (dated aligned daily prices), `walk_forward.py` (base-rate/persistence benchmark replay), `atlas_memo.py` (renders decision/market briefs), `check_form.py` (Account B contract-eligibility gate). Caveat: `atlas_market.py`'s bundled dataset (`market-through-2026-11-24.json`) is itself frozen at Nov 24, and the suite has one known failing float-equality test on Linux.
10. **Webull knowledge base** — `files/WEBULL-KNOWLEDGE-BASE.md` (~38,800 words, claims cited to official Webull pages, access date 2026-11-25): account types, margin mechanics, options approval levels, the binding constraints (all spreads margin-only, Level 3 + $2,000 start-of-day margin equity; credit-spread buying power = gross width; paper-only 9:30–4:00 ET options hours; PDT rule eliminated 2026-06-04), paper-trading rules, fees, exercise/assignment. The constraint set any real-account decision support must respect is already researched and checker-verified.
11. **Adviser standard** — `files/ATLAS-ADVISER.md`: decision-first brief format (decision, for whom, horizon; feasibility in dollars on a named platform/balance; what-would-change-it; next review), and the advice-evaluation method (advice-following vs hold vs benchmark accounts, net of costs, drawdown and time exposed). The chat briefs follow it; the website does not implement it (see §4).
12. **Publish pipeline itself** — transactional, idempotent publishes with edition receipts (identical re-publish → 200, conflicting → 409, worker.js lines 111–135), payload validation, stale-fan clearing on new editions, and the read-back verification habit. The plumbing for pushing structured state to the page is sound; it is the *content model* (one symbol, edition-shaped) that is narrow.
13. **Charting** — `lineChart` canvas renderer in page.html with crosshair scrub, touch-correct tooltips, fan/band drawing, drawdown computation, range/custom-date views. It is fed baked arrays, but the renderer itself is data-agnostic.

## 4. Gaps — what a person trying to CHOOSE an investment or an options trade cannot do here today

Naming gaps only; no remedies proposed.

**Choosing a stock**
1. **Cannot look at any other company.** No symbol search, no symbol page, no watchlist. AMD/AVGO/etc. appear only as one-line tape/peers percentages (and those are frozen at Nov 24, §2.3). The catalyst scans that did cover 19 other names live as markdown files in `hidden_files/`; nothing from them is on the site.
2. **Cannot compare candidates.** No side-by-side of two names on any dimension — no valuation, trend, scenario or score comparison. The formulation's layer scores exist for exactly one company.
3. **Cannot see a ranked or screened list.** No screener, no "what looks mispriced today" view. The one systematic candidate-generation exercise the project has run (the catalyst scans) is not published, not refreshed on the site, and not connected to the forecast machinery.
4. **Cannot act on a horizon other than the edition's.** Forecasts exist at 1-day and 1-week (fan also shows 1-month in seed form). There is no long-horizon valuation view on the site — the FCFF valuation tool (`atlas_valuation.py`) and the long-term analysis given in chat on Nov 25 are not on the page. A multi-month/multi-year allocator gets nothing.
5. **Cannot size a position.** No input for capital, account balance, or risk tolerance; no dollar exposure/downside output. The adviser standard requires feasibility in dollars (ATLAS-ADVISER.md); the site shows percentages and probabilities only. Account B demonstrates $100-scale expression, but as a fixed exhibit, not as a calculator a visitor can run with their own number.
6. **Cannot see the advice record as advice.** The ledger scores *forecasts* (RPS/Brier/coverage). The three-account advice evaluation (advice-following vs hold vs cash/benchmark, per ATLAS-ADVISER.md) is a Sunday improvement-loop duty and appears, if at all, as prose in the improvement log — there is no standing on-site view of "following these briefs would have made/lost $X vs holding."

**Choosing an options trade**
7. **Cannot see an options chain at all.** No expiries, strikes, bids/asks, IV, Greeks, or open interest anywhere on the site. The only options numbers shown are the implied expected-move percentages (frozen seed values, §2.3) and the paper desk's already-chosen trades.
8. **Cannot evaluate a structure before "taking" it.** No way to pick strikes/expiry and see debit, max loss/gain, breakeven, probability-weighted EV under the site's own scenario distribution, or cost drag — even though the desk computes exactly these quantities nightly for its own trades (and `atlas_plan.py` computes payoff scenarios). A visitor cannot ask "what does the 145/135 put spread pay under our distribution vs the market's?"
9. **Cannot compare our distribution against the market's for a trade.** The Directional-vs-Implied-twin duel — the system's core claim to an edge — exists only as two rows in the paper scoreboard after the fact. There is no forward view of where our bands and the implied move disagree on any name or expiry.
10. **Cannot check whether a trade is even available to them.** The KB's hard constraints (spreads = margin + Level 3 + $2,000 floor; cash-account Level 2 = single-leg only; paper hours ≠ live hours) are in a markdown file, not in any site flow. Nothing on the site connects a contemplated structure to the account type/level/balance it requires.
11. **Cannot see earnings-catalyst trades for other names.** The Dec 1 week's 19 candidates with implied moves and spread sketches — the closest thing the project has to an options shopping list — are not on the site in any form, and the T-015 head-to-head test that will measure long-vol vs premium-selling on three of them has no site presence.
12. **Cannot get a decision, only a forecast.** The site answers "what might NVDA do?" It nowhere answers the adviser's questions — what to do, for whom, at what size, on which platform, and what observable condition would change the answer — for any holding or candidate. Even for NVDA, the decision-first content lives in the chat briefs; the site stores the forecast layer underneath it.
13. **Cannot trust the timestamps at a glance.** Staleness is uneven and mostly unlabeled: the snapshot carries an as-of label, but the tape, peers and expected-move cards carry none and are the stalest data on the page (§2.3); the charts carry no "data through" date in the UI. A visitor cannot tell which numbers are from this morning and which are from launch day without already knowing the system's internals.
14. **Cannot revisit or subscribe.** No per-edition permalinks, no archive view beyond the scrollable stream, no alert signup; the `alert` flag exists in the entry schema but the site offers no way to be notified. (The stream is also capped server-side at 200 stored entries, worker.js line 121.)

---

*End of audit. Companion facts: live `/api/data` snapshot captured during this audit is reproducible via `curl https://stocks.wardenlog.org/api/data`; the launch-day comparison values are the SEED object in `src/worker.js` lines 9–75.*
