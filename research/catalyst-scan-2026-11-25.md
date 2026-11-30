# Earnings-Catalyst Scan — Wed Nov 25, 2026 (run ~3:35 PM CT, after the close)

**Windows scanned:** (a) after the close Wed Nov 25 · (b) Fri Nov 27 (Thanksgiving week, early close 1 PM ET) · (c) Mon Nov 30.
**Filter:** US-listed, market cap > ~$20B (S&P 500 / Nasdaq-100 caliber). **No recommendations — candidates and numbers only. Everything below is speculation-grade.**

## Result: one qualifying candidate

| Company | Ticker | Reports | Last close | Implied move | Defined-risk sketch (Dec 4 expiry) |
|---|---|---|---|---|---|
| Rubrik, Inc. | RBRK | **Mon Nov 30, after close** (confirmed) | $108.00 (Wed Nov 25 close) | **±14.4%** (ATM straddle method, see note) | ATM straddle ≈ $1,555/contract at mid — over a $500 budget. **108/118 call spread ≈ $375 debit, max gain $625, max loss $375.** **108/98 put spread ≈ $415 debit, max gain $585, max loss $415.** |

**Catalyst context (one line):** Rubrik (data-protection / cyber-resilience software, ~$22.9B market cap) will be judged on subscription ARR growth and forward guidance against a rich multiple — consensus EPS −$0.38 (Nasdaq, 9 estimates); the stock's 52-week range is $42.25–$139.92, so it has a history of large swings.

## Method note

Earnings dates from the Nasdaq earnings-calendar API, cross-checked against at least one second source per name (below). Implied move = nearest-expiry-after-the-print ATM straddle mid ÷ price, from the Nasdaq delayed options API (browser UA), pulled Wed Nov 25 after the close. For RBRK the first expiry after the Nov 30 print is **Dec 4, 2026**: the 108 call mid was $7.80 (7.40/8.20) and the 108 put mid $7.75 (7.40/8.10), straddle $15.55 on a $108.00 close → ±14.4%, breakevens ≈ $92.45 / $123.55. Because Dec 4 is four sessions after the print, this straddle also carries a few days of ordinary time value — treat ±14.4% as an upper-bound read on the pure earnings move, not an exact one. Spread debits are mid-based estimates from the same delayed chain; live fills will differ, and these quotes are delayed, not real-time.

## What the calendar actually held (why the list is short)

- **Wed Nov 25, after close:** no >$20B reporters. The largest after-hours name on Nasdaq's calendar was FinVolution (FINV, ~$0.6B). The day's one true large cap, Deere (DE, ~$165B+), reported **before the open** — already out (EPS $3.89 vs ~$4.17 est., per EDGR/Finnhub), so it is not an upcoming catalyst.
- **Fri Nov 27:** no >$20B reporters. Largest on Nasdaq's calendar: KT Corporation (KT, ~$7.9B, time not supplied), then Nordic American Tankers (~$1.4B).
- **Mon Nov 30:** RBRK is the only >$20B name (Nasdaq calendar: $22.93B, after hours). The rest of the day is small caps (CHA ~$2.1B is next).

## Checked and excluded

- **MongoDB (MDB) / Credo (CRDO):** one aggregator (XOOMAR) listed both as "estimated" Nov 30, but Nasdaq's calendar has neither on Nov 30, and two other calendars (Liquid, RapidTradeView) place MDB after the close **Tue Dec 1** — outside the requested windows. Excluded on the weight of sources.
- **Marvell (MRVL), NetApp (NTAP), Okta (OKTA):** appear in one garbled calendar snippet near Nov 25 but are consistently dated **Dec 1** elsewhere (and absent from Nasdaq's Nov 25/27/30 calendars). Excluded.

## Could not verify / caveats

- RBRK's report timing ("after close" Nov 30) is confirmed by three sources — Nasdaq earnings calendar, Nasdaq's own RBRK quote page ("Earnings Date: Nov 30, 2026"), and Portevo/RingMaster calendars — but not against Rubrik's investor-relations press release directly.
- Options quotes are Nasdaq **delayed** data with wide spreads on some strikes; straddle/spread dollar figures are mid-based estimates, not executable quotes.
- Market caps are as shown on Nasdaq's calendar as of Nov 25, 2026.
- No clean chain was needed for any other name because no other name passed the size + window filter; implied moves for sub-$20B names (e.g., KT) were not pulled, per the brief's scope.

*Sources: Nasdaq earnings-calendar API (dates/market caps/EPS consensus), Nasdaq delayed options API (chains), Nasdaq RBRK quote page, EDGR/Finnhub calendar, TipRanks implied-move roundup, Portevo and RingMaster calendars, Liquid and RapidTradeView weekly calendars.*
