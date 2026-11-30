# Nasdaq Delayed Options Chain API

**Status in this program: IN USE** — the paper desk's options chain.
**Data-rights ruling: NOT-ESTABLISHED** — treat as internal-only
(see `docs/DATA-RIGHTS-REGISTER.md`).

## What it feeds here

- The paper desk's daily chain snapshot: fills and marks are priced at the
  mid of these delayed quotes under the desk cost model, and every such
  number is labeled a mark-based simulation.
- Near-dated spread sketches in catalyst scans and in the T-015 earnings
  study's entry staging (nearest expiries only — see Quirks).
- Quote info used by the watch.

## Cost and access

- $0, no key, no account. The endpoint (`api.nasdaq.com/api/quote/<SYMBOL>/
  option-chain`) is the undocumented internal API behind nasdaq.com's
  website — there is no signup, no developer portal, and no published
  contract. A stranger can call it with an HTTP client and browser-like
  headers; nothing guarantees it will exist tomorrow.

## Rate limits and quirks this project learned

- **One call returns only the nearest 1–2 expiry groups.** A name whose
  relevant expiry is further out is simply not reachable in one call (a
  Dec 4 expiry was unreachable for a monthly-only name probed on Nov 27).
  Design features against that window, not against the chain you wish you
  had.
- **No implied volatility and no Greeks** at any price on this feed. Fields
  per side are last, change, bid, ask, volume, open interest. Anything
  IV-shaped must come from elsewhere or be computed and labeled as computed.
- Illiquid rows carry `'--'` placeholders instead of numbers; near-expiry
  rows are occasionally crossed or stale. The desk's rules: a crossed
  quote floors the modeled half-spread at $0 rather than inventing a price,
  and an unpriceable leg makes the position a recorded no-trade — never a
  substituted quote.
- Delayed data (website display feed, ~15-minute class). Open interest is
  an end-of-day number — true of every source, but worth restating.
- No published rate limit. The desk takes one snapshot per run; do not
  poll it like a streaming feed.
- Parser warning from this project's 2026-11-29 audit: an expiry-group
  header whose date format drifted was silently dropped by an early
  parser, which then priced a *later* expiry as the expected move. The
  fixed parser fails loud (marks the value unavailable) on any group it
  cannot identify. If you parse this feed, do the same.

## Licensing / redistribution

No license is granted at all — it is a website's internal API, and Nasdaq's
data terms do not permit scraping/redistribution. Chain values may drive
internal work (desk pricing, research, judgment); they may not be newly
displayed on a public site or public JSON endpoint. Any proposal to display
them requires re-verification against Nasdaq's own data terms first.
