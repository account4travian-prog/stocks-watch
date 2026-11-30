# Finnhub (free tier)

**Status in this program: IN USE — with a precise caveat.** Finnhub figures
reach the forecast editions through agent search tooling. There is **no
Finnhub API key in this program's scripted pipeline**, and the pipeline code
contains no Finnhub calls (grep-verified in the 2026-11-29 audit): the
scriptable stack is Yahoo bars + Nasdaq APIs. Treat Finnhub as an
edition-input source, not a pipeline dependency, until a key exists.
**Data-rights ruling: INTERNAL-ONLY** (see `docs/DATA-RIGHTS-REGISTER.md`).

## What it feeds here

Real-time US quotes, company news, earnings calendar, EPS surprises,
recommendation trends, price targets, company profile, key metrics,
reported financials, and peers — the source of most edition-time figures
(premarket prints, closes, analyst consensus) in the forecast ledger.

## Cost and access

- Free tier: $0. Paid packs exist but buy history/limits, not options —
  there is **no Finnhub options product at any tier** in current pricing
  tables. Do not plan options features on Finnhub.
- A stranger obtains a key by signing up on Finnhub's website and copying
  the API key from the account dashboard; the key is passed as a request
  header/query parameter per Finnhub's docs. (No key is reproduced here,
  and this program holds none in its pipeline.)

## Rate limits and quirks this project learned

- Free tier: **60 calls/minute, 30/second burst cap, no daily cap**;
  WebSocket for 50 symbols; earnings calendar covers a ~1-month window;
  news about 1 year.
- **Free quotes are IEX-only.** IEX is a small single-digit share of US
  volume, so the "real-time" last trade on an illiquid name can be minutes
  old while its timestamp says now. Fine for NVDA-class names; for thin
  names, show the trade time, not just the price.
- The `/stock/candle` endpoint is marked Premium in current docs — this
  program's candles come from Yahoo, and yours should not depend on the
  free candle endpoint either.
- Evidence caveat from the data-rights register: the tier contents and
  limits above were compiled from third-party reads of Finnhub's pricing
  (Sep–Nov 2026), not from an authenticated probe. Re-confirm against
  Finnhub's own pages before building on them.

## Licensing / redistribution

A personal-use license applies on all self-serve plans as documented.
That does not establish permission for new public display: values may
inform editions, scans, and judgment, but a new public surface fed by
Finnhub requires re-verification against Finnhub's own terms first.
