# Yahoo Chart API

**Status in this program: IN USE** — price bars and history only.
**Data-rights ruling: INTERNAL-ONLY** (see `docs/DATA-RIGHTS-REGISTER.md`).

## What it feeds here

- NVDA hourly bars and 10-year daily history, fetched by the site's data
  pipeline (`fetch_data.py`) and baked into the dashboard's charts.
- Probed working multi-symbol (2026-11-27), so the same route serves the
  watchlist names' bars.

It does **not** feed options decisions, and must not be extended to Yahoo's
options chains (see Quirks).

## Cost and access

- $0, no API key, no account. It is an undocumented endpoint
  (`query2.finance.yahoo.com/v8/finance/chart/<SYMBOL>`) behind Yahoo
  Finance's website.
- A stranger needs nothing but an HTTP client. That is also the risk:
  nothing is granted, documented, or supported.

## Rate limits and quirks this project learned

- Throttling is unpublished and at Yahoo's sole discretion; 429s are common
  under loops (one reported cutoff ≈ 950 requests/day). Keep volume low —
  this program fetches a couple of calls per symbol per refresh and caches
  on its own side, never per page view.
- Endpoint changes have broken consumers before (Jan 2023, Jul 2023,
  May 2025 incidents). Treat breakage as a when, not an if; never make it
  the only source for anything load-bearing.
- The daily bar carries a 09:30 ET *open* timestamp; the true close time is
  in the response metadata (`regularMarketTime`). This program learned —
  via audit — to thread the metadata close time through as the observation
  time instead of stamping closing prices with the open time.
- **Yahoo options chains are silently unreliable**: open interest ≈ 0
  across the ATM band on large ETFs and unreliable IV on illiquid strikes
  have been documented by independent reports. A feature built on those
  zeros would look fine and be wrong. Do not use them.

## Licensing / redistribution

Yahoo's terms grant personal use only; automated access is not granted
(the `yfinance` README says the same). Public-display permission is not
established: values may inform internal work, but do not build new public
surfaces on this source without re-verifying Yahoo's current terms.
