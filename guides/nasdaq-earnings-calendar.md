# Nasdaq Earnings Calendar API

**Status in this program: IN USE** — the earnings/catalyst calendar.
**Data-rights ruling: NOT-ESTABLISHED** — treat as internal-only
(see `docs/DATA-RIGHTS-REGISTER.md`).

## What it feeds here

- The earnings calendar behind the twice-daily watch and the catalyst
  scans: which names print, on which day, before open or after close.
- The T-015 study's slate verification (print dates for its three names)
  and the dashboard watchlist's next-earnings dates (internal derivation;
  see the licensing note before displaying anything sourced from here).

Per-day rows include symbol, company, market cap, fiscal quarter,
**consensus EPS forecast and number of estimates**, last-year EPS and date,
and the print time (pre/post market) — probed live on 2026-11-27.

## Cost and access

- $0, no key, no account: `api.nasdaq.com/api/calendar/earnings?date=<YYYY-MM-DD>`,
  one call per day of coverage (a week of calendar = 5 calls).
- Like the Nasdaq chain endpoint, this is an undocumented website API:
  no signup exists and no contract is offered.

## Rate limits and quirks this project learned

- No published rate limit; one call per day makes volume a non-issue.
- **An HTTP 200 response is not proof of a real calendar day.** The
  2026-11-29 audit found the sweep reading HTTP-200 error bodies and
  wrong-day payloads as empty calendar days — and caching the false
  "no earnings" answer for 20 hours. The fixed sweep validates that the
  payload's rows belong to the requested date and aborts with no cache
  write on anything else; a genuinely empty day still validates as empty.
  Validate the payload's date, not just the status code.
- Calendar dates are load-bearing for trade timing, so this program
  cross-checks them: the Finnhub earnings calendar as a second source and
  the company's own IR page as the tiebreaker for any date a decision
  depends on.

## Licensing / redistribution

Same position as the Nasdaq chain: no license is granted by the endpoint,
and Nasdaq's data terms do not permit redistribution. Calendar rows may
inform internal work and agent judgment; do not newly publish them to a
public surface without re-verifying Nasdaq's own data terms first.
