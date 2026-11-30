# Drone 3 — Superforecasting / prediction markets (completed 2026-11-24 22:17 CT)

Key graded findings (full text in subagent handoff, side chat 5cc95ea0):
- GJP: ~1hr probability training improved accuracy ~10% (RCT) — A. Teaming helps — A. Top-2% superforecaster accuracy persists (r≈0.65) — A (partly selection).
- Frequent SMALL updates mark skill (Atanasov et al. 2020, 400k predictions) — A. Matches our formulation's small-update rule.
- Extremizing justified ONLY for aggregating multiple independent estimates (Satopää et al. JASA 2016) — A. Never extremize a single-source call.
- Forecast combination puzzle: simple average often beats performance-weighted — A/B. Best-N subsetting of a crowd is WORSE than full crowd (Metaculus) — B.
- Reference-class forecasting corrects systematic optimism (Flyvbjerg) — A.
- Transfer limits: direction ~unpredictable short-horizon (guru accuracy 47%, CXO) — B; VOLATILITY is forecastable (vol clustering, GARCH/HAR) — A. Product should be the distribution, not the sign.
- Base rate: ~53.5% of S&P sessions positive — B.
- Favorite-longshot bias: shrink thin-information extremes toward base rate — B.

Candidates: P1 base-rate anchor logged per edition (A); P2 cap update size (A); P3 ledger+Brier skill vs base rate (A); P4 aggregate 2-3 independent estimates, simple average (A); P5 extremize only aggregates if ledger shows under-confidence (A/B); P7 decompose into sub-forecasts scored separately (B); P8 regime-conditioned reference classes (A/B); P9 distribution as headline product (A); P10 benchmark vs market-implied view (B); P13 periodic recalibration shrink-map from own calibration curve (B); P14 pre-commit scoring/change rules (B).
Note: P1, P2, P3, P12, P14 already largely in Formulation v1.1 — vetting would formalize, not newly adopt.

Status: RESEARCH ONLY. Nothing implemented.
