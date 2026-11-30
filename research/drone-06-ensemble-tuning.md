# Wave 3, Drone 6 — Ensemble combination & tuning (completed 2026-11-24 22:21 CT)

Key graded findings (full text in subagent handoff):
- Forecast combination puzzle: equal weights routinely BEAT estimated optimal weights OOS (Stock-Watson; Smith-Wallis) — A. Equal weights are exactly optimal under symmetric ignorance; departures must be earned.
- Bates-Granger weight estimation needs N(N+1)/2 covariance params; correlated errors → extreme unstable weights — A.
- Median/trimmed mean ≥ mean and robust; picking the single best past performer FAILS (Aiolfi-Timmermann) — A. Trim valueless sources on pre-registered rules only.
- Diversity math: Var(avg) = ρσ² + (1−ρ)σ²/N — correlated sources add ~nothing. 4 sources at ρ̄=0.8 ≈ 1.2 independent. MEASURE error correlation on the ledger; LLM sources reading the same wires are presumed correlated — A math / C application.
- Linear pools of calibrated forecasts are necessarily UNDERconfident (Ranjan-Gneiting — A); fix = beta-transformed pool (2 params), which beat equal + weighted pools in FluSight — A/B.
- Extremizing preconditions fail for small correlated pools — expect the honest answer to be "no extremizing" for us — A theory. (Converges with LLM drone: shrink, don't extremize.)
- Stacking: meta-learner must train on out-of-fold (walk-forward for ledgers) predictions only; keep it simple — A/B.
- BMA/EBMA repeatedly LOSES to simple average outside data-rich domains (33% worse in election reanalysis) — A.
- Hedge/multiplicative weights: regret guarantee vs best single source; starts at equal weights and departs only as evidence pushes — the right first weighting step — A algorithm / C tuning.
- Tuning consumes data: Varma-Simon (tuned-on-noise CV reported 38-42% error vs 50% truth) — A; winner's curse P = 1−(1/2)^K across K variants — A. Detecting a 0.01 Brier edge needs ~400 paired rounds; 0.02 needs ~100 — C arithmetic. Weight claims on <50 rounds = astrology.
- Procedure proposed (10 steps): freeze scoring → equal weights → measure diversity → median/winsorize [0.02,0.98] → slow value-trimming (≥100 rounds) → Hedge weighting (after ≥50) → beta-recalibrate pool (≥100) → batch weights last (≥200, shrunk toward equal) → every change a registered trial judged prospectively → report paired diffs vs equal-weight pool, base rate, AND implied, with trial counts printed.

Status: RESEARCH ONLY. Nothing implemented.
