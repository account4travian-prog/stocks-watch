# Tradier API

**Status in this program: EVALUATED — PENDING.** No Tradier account
exists. Tradier is the candidate $0 route to real-time options chains with
Greeks; opening the account is the owner's decision, and as of the
2026-11-29 qualification attempt it is **pending the owner's own signup**.
Nothing in the running system uses it.
**Data-rights ruling (if an account is ever opened): INTERNAL-ONLY**
(see `docs/DATA-RIGHTS-REGISTER.md`).

## What it would feed here

Real-time quotes and full option chains **with Greeks** — the one gap in
the current $0 stack (the Nasdaq chain has no IV/Greeks and only the
nearest 1–2 expiries). It would serve desk pricing and any future chain
surface's internal data, never public display.

## Cost and access

- $0 with a Tradier Brokerage account (Lite plan $0/month; the API is not
  billed separately). Without an account, only the sandbox is available.
- A stranger's steps: open a Tradier Brokerage account on Tradier's
  website (a real brokerage signup — the initial form requires a full
  legal name plus email/username/password, with brokerage KYC steps
  beyond that) → generate an API access token in the account's API
  settings → call the production API with that token. A sandbox token can
  be obtained for development before funding anything.
- Whose legal name goes on a brokerage account is the account holder's
  decision. This program did not create an account on the owner's behalf;
  the sandbox qualification test (does the sandbox chain return IV/Greeks
  and reach expiries beyond the nearest?) runs once the account exists.

## Rate limits and quirks this project learned

- REST rate limits are not prominently published; access is personal use
  without Partner status.
- **Production vs sandbox latency differ and must never be generalized:**
  production is real-time (some index data 15-minute delayed), even on an
  unfunded account per field reports; sandbox is 15-minute delayed.
- Field report (Jul 2026): load-balanced nodes occasionally served a
  ~30-minute-stale snapshot. Cross-check quote timestamps against a second
  source before pricing anything from a single response.

## Licensing / redistribution

A brokerage-customer data license — for the customer's own use, expressly
**not a redistribution license**. Internal use only; no public display of
Tradier-sourced values on a public site or public JSON endpoint.
