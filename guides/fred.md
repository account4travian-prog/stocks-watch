# FRED (Federal Reserve Economic Data) / TreasuryDirect

**Status in this program: IN USE** — macro series and the risk-free rate.
**Data-rights ruling: PUBLIC-DISPLAY-OK, with attribution**
(see `docs/DATA-RIGHTS-REGISTER.md`).

## What it feeds here

- Macro inputs to the forecast editions: policy rates, CPI, payrolls, and
  related series behind the formulation's macro/policy layer.
- Daily Treasury par yields (via TreasuryDirect) — including the risk-free
  rate used in desk and research math.

## Cost and access

- $0. Two routes, both probed live on 2026-11-27:
  - **fredgraph CSV** (`fred.stlouisfed.org/graph/fredgraph.csv?id=<SERIES>`)
    — keyless, HTTP 200, current values returned. Enough for simple series
    pulls.
  - **FRED API** — a stranger signs up for a free account on the FRED
    website and requests an API key from the account pages; the key raises
    the JSON API's limits and unlocks the full query surface.
- TreasuryDirect publishes daily par yield curves without a key.

## Rate limits and quirks this project learned

- Limits are generous; an API key raises the JSON limits further. Cadence
  is daily (some series monthly) — poll on a daily schedule, not intraday.
- Series are revised. A value you pulled last month may not be the value
  the series shows today; if a number is load-bearing, record the series
  ID and the as-of date alongside it, as this program's register requires.
- A few third-party series redistributed through FRED carry their own
  terms (see below) — check the series' source line before republishing
  its table rather than assuming the FRED rule covers it.

## Licensing / redistribution

Free with attribution: FRED/Treasury values may be displayed publicly with
source attribution and the series' as-of date. The exception travels with
the rule — a third-party series that carries its own terms is
internal-only until those terms are checked; when in doubt, display the
series ID and value date, not a republished third-party table.
