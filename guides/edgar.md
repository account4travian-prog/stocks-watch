# SEC EDGAR

**Status in this program: IN USE** — filings and fundamental ground truth.
**Data-rights ruling: PUBLIC-DISPLAY-OK** — the one clean license in the
stack (see `docs/DATA-RIGHTS-REGISTER.md`).

## What it feeds here

- Primary-source verification for load-bearing facts: 8-K / 10-Q / 10-K
  full text, submissions history, and company-concept standardized
  financials (XBRL). The formulation's risk overlay moves only on primary
  documents, and EDGAR is where those documents live.
- In the PIT replay, EDGAR filings serve as a pilot trace only (acceptance
  timestamps for earnings-window classification); filings never enter
  replay scoring.

## Cost and access

- $0, no key, no account, no signup. A stranger needs only an HTTP client.
- EDGAR asks automated users to declare a descriptive User-Agent
  (application name + contact) on every request. Do it — undeclared or
  generic agents get throttled or blocked.

## Rate limits and quirks this project learned

- Fair access: **at most 10 requests/second**, with a descriptive
  User-Agent required. Filings appear within minutes of submission.
  Probed 2026-11-27: HTTP 200 with a descriptive UA, full submissions
  history returned.
- **Presence in EDGAR is not verification.** A filing *about* a company by
  an unknown third party is not the company speaking (the SEC's own
  litigation record includes fake tender offers filed inside EDGAR). This
  program checks filer-vs-subject identity before treating any filing as
  evidence — build the same check.
- Submissions-history and company-concept endpoints return JSON; full-text
  search and filing indexes cover the rest. Cache what you pull; the
  archive does not change retroactively except by amendment filings,
  which are new documents, not edits.

## Licensing / redistribution

US government source with no redistribution restriction. Filing facts,
filing text excerpts, and XBRL-derived financials may be displayed
publicly. Respect the fair-access limits on every fetcher — that courtesy
is the only condition that matters.
