# NVDA Stocks Program

A formulation-driven research system for one stock (NVDA): probabilistic
forecasts issued on a fixed schedule, a paper-trading desk that tests those
forecasts in trade space, a point-in-time (PIT) replay harness that measures a
mechanical reference rule against six years of history without lookahead, and
a public dashboard that publishes the record — including the parts that did
not work.

**This is a research system. All trading is paper trading. Nothing here is
investment advice, and no forecast in this repository has demonstrated skill
under the program's own gates — see [PROOF.md](PROOF.md) for exactly what is
and is not proven, with the negative results at the same prominence as the
positive ones.**

## What the program is

- **A written formulation** (`docs/STOCK-ANALYSIS-FORMULATION.md`, v1.2): a
  layered scoring procedure — base rates first, then fundamentals, industry,
  trend, macro/policy, sentiment, and a risk overlay that can only subtract —
  whose output is a five-scenario probability distribution per horizon
  (1 day / 1 week), never a point prediction. Every issued forecast is frozen
  in an append-only ledger and scored with proper scoring rules (ranked
  probability score as the headline, Brier score with Murphy decomposition,
  interval scores for the bands), against a benchmark ladder
  (climatology → persistence → market-implied → incumbent) with effective-N
  accounting printed next to every number.
- **A paper-trading desk** (`desk/`): a $100,000 paper account plus a $100
  small-account feasibility probe, run by a deterministic executor under a
  written playbook (`docs/PAPER-TRADING.md`) — fixed slots (benchmark,
  directional, implied twin, volatility, hedge, one-day, income), fills at
  chain mid, an explicit cost model charged on every trade, and mechanical
  exit rules. A segregated head-to-head earnings study (T-015) runs inside
  the desk under its own frozen protocol.
- **A PIT replay harness** (`pit/`): a sealed, hash-verified archive of
  point-in-time data (official closes from a licensed statistics feed,
  corporate actions, calendar) and a replay engine that replays a mechanical
  reference rule over 1,508 daily origins (2020–2025) with commit-before-
  outcome bookkeeping, leak controls, blind hand-audits, and independent
  checker verification. The replay measures the *machinery and a naive
  reference rule* — it does not backtest the judgment layers of the
  formulation, which cannot be replayed honestly.
- **A public dashboard** (`site/`): stocks.wardenlog.org — a single
  Cloudflare Worker with one Durable Object serving the forecasts, the desk
  record, the scores, and a small probation watchlist, with as-of timestamps
  and staleness badges on every block.

## Architecture — how the pieces fit

```
 scheduled fetchers (VM cron, Python)                scheduled editions (agent, judgment)
   Yahoo bars · Nasdaq chain/calendar ·                AM/PM forecast editions,
   Finnhub figures via agent tooling                   improvement loop, desk packets
            │                                                    │
            ▼                                                    ▼
   refresh / ingest ──► POST /api/ingest ──►  Cloudflare Worker + Durable Object
   (authenticated,      POST /api/publish     (FeedStore, SQLite-backed)
    validated)               │                            │
                             │                            ▼
                             │                     GET /api/data ──► page (browser
                             │                                        re-fetches 5 min)
                             ▼
   desk executor (desk_executor.py) — the single writer of paper-desk state:
   validates proposals, applies the playbook's cost model / slot rules /
   exits, appends to the journal + ledger, publishes through a durable
   outbox with hash-checked drain and read-back reconciliation.

   PIT replay (offline, no live-system contact):
   licensed specimen ──► sealed archive (manifest-hash verified)
        ──► replay book (SQLite, commit-before-outcome)
        ──► scoring / reporting / blind audit / drift rebuild
```

Key boundaries:

- **Software owns identity, time, arithmetic, state transitions, and
  enforcement; the agent proposes interpretations and uncertain inputs.**
  An exception (crossed quote, missing chain, source conflict) is a HOLD,
  never permission to improvise a price.
- **One writer at a time.** The desk executor is the only writer of desk
  state; the Worker stores what validated publishers send it; historical
  ledgers and the forecast book are append-only and are never edited —
  corrections are new entries that cite what they correct.
- **Freshness is explicit.** Every published value carries its source
  observation time, retrieval time, and publication time as separate fields,
  plus a delay class. Stale data is badged, never silently refreshed.
- **Data rights govern display.** Only sources whose terms permit public
  display (SEC EDGAR, FRED) may feed new public surfaces; options chains and
  most quote sources are internal-only. The governing record is
  `docs/DATA-RIGHTS-REGISTER.md`; per-source notes for a stranger setting
  this up are in [`guides/`](guides/).

## Repository layout

| Path | What it is |
|---|---|
| `README.md`, `PROOF.md`, `LICENSE` | This file; the capability-proof tracker; MIT license |
| `site/` | The dashboard: Worker + page source, fetch/refresh/publish pipeline, build and deploy scripts, test suites |
| `desk/` | The paper desk: executor, forecast book, shadow-compare harness, desk tools (sizing/feasibility checks, decision-support math). The ledgers the desk writes to live in `docs/`; per-run packets and journals are operator state and are not shipped |
| `pit/` | The PIT replay: archive/book/worker/scoring code, frozen evaluation protocols, phase and trial reports, test suites |
| `docs/` | The governing documents: formulation, paper-trading playbook, vetting dossier, data-rights register, site-evolution path, trial registry, ledgers, audit reports |
| `research/` | The research waves and desk research behind the formulation and its candidate trials |
| `guides/` | One file per external data/platform source: what it feeds, cost, how to get access, the quirks this project actually hit, and licensing cautions |

## Running the tests

Each subsystem carries its own suite; all are plain scripts, no framework
beyond the standard library / Node's built-in test runner.

**Site** (from `site/`):

```bash
python3 -m unittest test_freshness test_build_freshness test_watch test_pipeline_shapes
node --test test_worker.mjs test_ingest.mjs test_page.mjs
```

(The deploy script runs both suites as a gate and refuses to deploy on any
failure. One page test skips when no Chromium is available.)

**Desk** (from `desk/website/`):

```bash
python3 -m unittest test_desk_executor test_watch
python3 shadow_compare.py   # proposal-vs-executor comparison harness
```

Three executor tests skip when the operator's live forecast-book database
is absent — it is runtime state and is not shipped; they run in the
operator's own tree.

Desk research tools have their own suite under `desk/research/`
(`test_atlas_desk.py`); it imports the site's `fetch_data.py`, so run it
with the site tree on the path:

```bash
cd desk/research && PYTHONPATH=../../site python3 test_atlas_desk.py
```

**PIT replay** (from `pit/build/`):

```bash
python3 -m unittest discover -s tests
```

Frozen artifacts (evaluation protocols, the v1 worker, sealed books and
archives) are evidence, not code under development: tests verify them by
hash and recomputation, and they are not edited to make a test pass.

## Governance in one paragraph

No technique, signal, or weight change enters the formulation without the
triple-vet gate (two independent sources, real out-of-sample evidence, an
adversarial kill attempt) plus the owner's go; every candidate is a numbered
entry in a permanent trial registry that is never deleted from, failures
included. Changes proposed by the daily improvement loop wait in shadow for
a blind-first challenger from a different model family. Skill language is
mechanically gated: none before effective N ≥ 50 per horizon, no calibration
claims before effective N ≥ 100. [PROOF.md](PROOF.md) tracks where every
load-bearing claim currently stands against those gates.
