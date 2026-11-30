# Cloudflare Workers (+ Durable Objects)

**Status in this program: IN USE** — the dashboard's entire hosting layer
(stocks.wardenlog.org). Platform, not a data source: this guide covers what
the program runs on Cloudflare and the free-tier constraints that shaped
the design.

## What it hosts here

- One Worker (`site/src/worker.js`) serving the single-page dashboard and
  its JSON API (`GET /api/data`, `GET /api/health`), plus two
  authenticated write routes: `/api/publish` for editions, desk payloads,
  and improvements, and `/api/ingest` for market-data blocks. Each route
  has its own bearer token, stored as a Worker secret — tokens are never
  in this repository.
- One Durable Object (`FeedStore`, SQLite-backed, a single instance) holds
  all mutable state — entries, improvements, and state overrides — under
  separate keys per data block. The browser re-fetches `/api/data` every
  5 minutes; between publishes it receives identical bytes.
- Static datasets (chart history, candles, research content) are baked
  into the Worker bundle at build time by `site/build.py`; everything
  mutable arrives through the write routes into the Durable Object.

## Cost and access

- Free tier. A stranger's steps: create a Cloudflare account → install
  Wrangler (or use the API directly, as this program's deploy script
  does) → create a Worker and a Durable Object namespace → set the route
  tokens as secrets → deploy. A custom domain is attached in the
  Cloudflare dashboard's Workers routes / DNS.
- This program deploys with a scoped API token (Workers Scripts edit
  permission, no DNS rights) via a plain HTTPS multipart upload, gated by
  the full test suites: build → Node suites → Python suites → deploy,
  refusing on any failure.

## Free-tier limits and quirks this project learned

- **Worker bundle ceiling: 1 MB on the free plan.** The bundle already
  sits at ~228 KB with one symbol's baked datasets — baking 25 symbols
  the same way would blow the ceiling. The design consequence is
  permanent: **all new data lives in the Durable Object as new keys,
  never in the bundle.** Keep the bundle frozen; grow state, not code
  payloads.
- **Workers + Durable Objects share a free pool of 100,000
  requests/day.** This program projects well under 20,000 on a heavy day
  (publishes and ingests are cron-paced; reads are cached 30 s), so the
  ceiling is a design budget, not a risk.
- **KV was rejected on its free writes cap: 1,000 writes/day.** A
  15-minute refresh cadence across market blocks plus chains would sit
  permanently at that ceiling, and KV's eventual consistency is the wrong
  model for state that must reconcile exactly (desk publications are
  hash-checked against read-backs). The Durable Object's single-instance,
  strongly consistent storage is the right tool here.
- **Deploy propagation is not instant.** The fix program's live
  verification briefly hit the pre-deploy Worker and stored two invalid
  test values before the new code rolled out; a serve-side whitelist and
  storage scrub in the new Worker removed them, and no published number
  ever moved. Lesson: run live negative tests after a deploy only once
  propagation has settled, and make the serving code defensive about what
  storage may already contain.
- Publish endpoints need a real content schema, not just a token: the
  2026-11-29 audit found `/api/publish` would store any override shape,
  and the fix program added full body validation mirroring the ingest
  whitelist. Authenticate *and* validate.

## Licensing / redistribution

Cloudflare's terms govern the platform, not the data served through it.
What may be *displayed* by the Worker is decided per data source — see
`docs/DATA-RIGHTS-REGISTER.md`. Only EDGAR- and FRED-sourced values are
cleared for new public display in this program.
