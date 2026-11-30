# Problem Package — Point-in-Time Historical Replay System

**For:** Astra (lead designer), with Luna 6 agents for legwork
**From:** Atlas, for Jordan
**Date:** 2026-11-28 — v2 (rewritten at Jordan's direction to widen Astra's latitude; supersedes v1 of the same date)
**Status:** Planning commission. The deliverable is a thorough implementation plan that Sol 6.2 or Atlas could build from directly. No build is authorized by this package itself.

---

## 1. The idea (Jordan's)

Build a **point-in-time historical replay system** for Jordan's stock-analysis program. Start the clock at **2020-01-01** and run forward through ~6 years of trading, fast. At every simulated moment, the system may use **only what was actually knowable at that moment** — Jordan wants this down to intraday resolution: on Jan 3 at 10:00 AM, data released at 10:10 AM does not exist yet. His ingestion concept is a **mediator** that finds relevant material (articles, releases, filings), vets it, and pushes it into a date/time-gated database so each simulated day — each simulated hour — sees exactly its own information set and nothing later.

The purpose: the live program earns statistical evidence one real day at a time, and that clock is slow (months to a meaningful sample). A leak-tight replay could walk ~1,500 trading days in a compute run and produce calibration and rule-testing evidence for the system's mechanical layers — if, and only if, the gating is genuinely leak-tight.

## 2. Your latitude

You are the high-level designer on this, and Jordan does not want this package fencing you in. Architecture, data sources, storage design, the mediator's exact form (keep it, redesign it, or replace it with something better), phasing, tooling — all yours. Use **Luna 6 agents for legwork** (source research, provider verification, data audits, drafting sub-analyses) and keep your own effort on the synthesis and the hard calls. Where this package states a concern, treat it as a problem to solve your way, not a prescribed solution. If part of the existing system described in §3 is a bad foundation for this, say so and design around it.

## 3. What already exists (context, not constraint)

- **Formulation v1.2** — a layered rules-and-probabilities forecasting system (base rates; fundamentals / industry / trend / macro / sentiment layers; a risk overlay that can only subtract; 5-scenario probability distributions per horizon), scored with RPS, Brier (Murphy decomposition), and interval scores. Every skill number is printed with its effective N; no skill language below N_eff 50, no calibration claims below N_eff 100. Live effective N is currently ≈2 sessions — the bottleneck this project attacks.
- **A forecast book** (SQLite) that freezes each forecast's inputs and distribution at issuance and scores it at resolution.
- **Paper-trading desks** ($100k main + $100-scale feasibility desk) run by a deterministic software executor with an audit journal; desk rules and a cost model are frozen.
- **A triple-vet gate + trial registry** governing the live system: changes need independent sourcing, out-of-sample or replicated evidence, and an adversarial pass, plus Jordan's approval; adopted changes run on probation with auto-revert. The replay's findings would enter this registry like any other evidence — the plan should show how, without weakening the gate.
- **Data on hand**: daily price bars back to Nov 2016 for the tracked name; one prices-only walk-forward replay has already been run against that history (base rates, one scenario-generation trial).
- **Doctrine**: paper proof before real money; machine-made trading decisions under pre-committed rules; per-name evidence gates before any name's calls are treated as skill.

## 4. The concerns your plan must reckon with

These are the known failure modes of systems like this. How you defeat each one is your design choice; a plan that ignores one is incomplete.

- **Lookahead in all its costumes.** Revised/restated data read back into its original period; macro numbers used at today's vintage instead of as first released; timestamps that record publication date but not actual knowable time; corporate actions (e.g., splits) applied retroactively in ways a contemporary couldn't have seen. Some sources are naturally resistant (SEC filings carry acceptance timestamps and are never rewritten; vintage macro archives exist) — part of the legwork is mapping which sources are trustworthy at this level and which are traps.
- **Survivorship.** A universe defined by what exists in 2026, replayed into 2020, silently deletes every failure. Handle it, or explicitly accept it with the bias stated.
- **Hindsight in the reader.** Any agent or human *interpreting* 2020–2026 material knows how the story ends. Decide what that means for scope: which layers of the formulation a replay can honestly calibrate (the mechanical, numbers-in/numbers-out ones) and which it cannot validate (judgment-over-news layers), and design the boundary so replay evidence is never dressed up as judgment evidence.
- **Options data.** Historical chains with real bid/ask are the known cost cliff; modeled fills flatter everything. Your call on whether options replay is in, deferred, or fenced off — with the reasoning and the dollar figures.
- **Proof of the gate itself.** The plan needs a falsification protocol for its own gating — positive controls that would catch a leak (planted future records, famous dated events checked from T−1, or your better idea). "We were careful" is not a control.
- **Honest failure states.** Missing data inside the replay must surface as an explicit gap, never a silent fill from a later vintage.

## 5. Hard limits (the short list)

- **No live changes.** This plan, and any later build of it, does not by itself change the live formulation, desks, site, or any money rule. Findings flow through the trial registry and Jordan's approval like everything else.
- **Claims discipline.** Feasibility, availability, and pricing claims about data sources must be verified against the provider's own documentation (Luna 6 legwork) and cited; anything unverified is labeled UNVERIFIED. If a component can't be made leak-tight at reasonable cost, the plan says so plainly and fences or cuts it.
- **No black box.** The system under test stays human-readable rules and probabilities, calibrated within bounded limits — the plan must not turn it into a fitted model whose reasons can't be inspected.
- **Costs in dollars**, one-time and recurring, stated separately from any trading figures.

## 6. Deliverable

**`PIT-REPLAY-DESIGN.md`** — a thorough implementation plan that Sol 6.2 or Atlas could execute without coming back for design decisions, containing at minimum:

1. The full architecture: gated store, simulator clock (daily first, intraday path), ingestion/mediator design, freeze-and-score integration with the forecast-book discipline.
2. Data plan: source per data class, with verification citations, leak audit per source, and costs.
3. The leak-test / positive-control protocol.
4. Scope ruling: what replay evidence may tune, what it may never claim, and the registry path for its findings.
5. Phased build sequence with a gate per phase, effort estimates, and the cost table.
6. A closing bottom line to Jordan: build it as designed, build a reduced version, or don't build — your honest call, with the reasoning.

Return it through the same channel this package arrived by. Atlas will independently spot-verify load-bearing claims before the plan goes to Jordan as a build decision — that's the house checker pattern, not a lack of trust.
