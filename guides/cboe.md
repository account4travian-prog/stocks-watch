# CBOE Delayed Quotes CDN

**Status in this program: EVALUATED — TESTED AND CLOSED (2026-11-29).**
Do not re-probe without a new reason.
**Data-rights ruling: NOT-ESTABLISHED, and opportunistic-only even for
internal use** (see `docs/DATA-RIGHTS-REGISTER.md`).

## What it would have fed here

On paper, the richest free options source that exists: one call per symbol
returns the **full chain — every expiry**, bid/ask with sizes,
exchange-computed IV, delta/gamma/theta/vega/rho, open interest, and
volume (~15-minute delayed; open interest is end-of-day, as everywhere).
It was the candidate enrichment for IV/Greeks in desk pricing.

## What the tests actually showed

- From this program's server (datacenter IP): **HTTP 403** — a bot wall —
  probed 2026-11-27 and matching the desk's earlier 403.
- From a residential PC, scripted fetch with browser headers (2026-11-29):
  **also 403 / an HTML challenge page**.
- Field coverage above rests on third-party reports (public codebases that
  use the endpoint), not on Cboe's own documentation — this program never
  obtained a successful response to verify it against.

Conclusion: not viable as a pipeline data source from either environment
this program can run in.

## Cost and access

- $0, no key, no account, no signup — an undocumented CDN endpoint
  (`cdn.cboe.com` delayed-quotes). There is nothing to obtain; there is
  also nothing granted.

## Standing rules if it ever becomes reachable

- A successful fetch proves access **once** — never continuity, rights,
  or timestamp quality. CBOE data must never become a load-bearing
  dependency (no desk rule, plan, score, or page may require it) without
  a separate rights + continuity check recorded first.
- If it is unreachable, every consumer must degrade to its non-CBOE path
  without error and without invented values.

## Licensing / redistribution

Cboe's data policy requires a license for redistribution, and the endpoint
is undocumented and can change or vanish at any time. No public display.
