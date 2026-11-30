# Drone 5 — Practitioner forums lore (completed 2026-11-24 22:18 CT)

Key graded findings (full text in subagent handoff + saved report file):
- "Volatility is predictable; direction isn't" — most robust claim in the sweep (vol clustering; sign persistence 46.6-49%) — A/B. Confirms drones 3 & 6.
- Medallion hit rate 50.75% (Mercer, via Zuckerman) — A. Even the best ever is ~51%: benchmark for honest expectations.
- Backtest decay folklore quantified: live Sharpe ~half of backtest, drawdowns 1.5-2x, >30-50% walk-forward decay = kill threshold — B.
- Discretionary override usually makes systems worse — B. Simons: "we don't override the models."
- Brazilian day-trader study: 97% of persistent day traders lost money, no learning effect — A.
- Regime as FILTER not switch; two-regime decomposition (structural vs volatility); only vol regime reliably detectable — B.
- Fractional Kelly, never full — A math / B convention. 1% risk rule — B folklore.
- Blowups (Niederhoffer, Amaranth, LTCM): uncapped tails, concentration, doubling down; leverage forced liquidation before being right could matter — A events / B lessons.

Candidates: forecast the range first, direction second (A/B); hit-rate honesty vs 51% benchmark (A); regime as filter (B); no unlogged overrides (B); invalidation pre-committed per edition (B — already in v1.1); tail check before calm calls (B); concentration/exit-liquidity flag (B).

Status: RESEARCH ONLY. Nothing implemented.
