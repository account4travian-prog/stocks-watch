# Drone 1 — Quant firms: how they actually predict (completed 2026-11-24 22:19 CT) — WAVE 2 COMPLETE (10/10)

Key graded findings (full text in subagent handoff + saved report file):
- Central correction: firm "prediction" = relative fair-value estimates from hundreds/thousands of weak signals, traded only if expected return > cost + risk charge, sized by optimizer. Breadth × tiny edge. Medallion hit rate 50.75% (A).
- RenTech: cleaned price data was the founding edge; 5-min bars revealed patterns; signals admitted at p<0.01, allocation capped until live results accumulate; all signals in ONE monolithic model judged by marginal contribution; signals erode over 5-10 years (Simons); "slavishly use the models."
- D.E. Shaw: hypothesis FIRST, then test on different data + LIVE execution tests (a backtest alone never sufficed) — A, Shaw's own words.
- Citadel: GQS horizons intraday to 20+ days (A); NO published validation protocol — any claimed Citadel t-stat gate is C. The "5%/7.5% pod stop" rule is Millennium's, not Citadel's (attribution error to avoid).
- Two Sigma: mid-frequency, days-weeks; SEC 2025 order ($90M penalties) — ungoverned model-parameter changes caused ~$165M underperformance: model GOVERNANCE (versioning, change control) is as load-bearing as statistics — A.
- Jane Street: fair value now, EDGE framework; ML lead's two regimes (low-data: discipline in model space, count hypotheses; big-data: discipline in data hygiene, duplicated hypotheses across teams = hidden multiple testing) — A.
- Microstructure: order-flow imbalance explains 65-87% of mid-price variance at 10s-1min horizons, decays in seconds-minutes (Cont-Kukanov-Stoikov — A). Strongest documented "prediction" exists only at horizons we don't operate at.
- IC reality: good signals have IC 0.02-0.10; IR ≈ IC × √breadth — a single-stock watch has breadth ~1, which caps achievable IR no matter the signal quality. Fundamental constraint for our design.

Status: RESEARCH ONLY. Nothing implemented.
