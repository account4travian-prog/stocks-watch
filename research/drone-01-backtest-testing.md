# Wave 3, Drone 1 — Honest testing / backtest methodology (completed 2026-11-24 22:22 CT)

Key graded findings (full text in subagent handoff):
- The OOS period is a CONSUMABLE: inspect it, modify the model, and it's in-sample (López de Prado — A). A single walk-forward path is one draw, not a property.
- Purged + embargoed CV; CPCV gives a DISTRIBUTION of paths (median, worst, share losing) — judge the distribution, never the best path — A/B. Effective N with overlapping labels can be ~5% of row count.
- Point-in-time discipline: two timestamps (valid time, knowledge time); fundamentals keyed on FILING date; restatements/macro as vintages (ALFRED); universe as a function of the date — A/B.
- Costs: square-root impact law (A); report at 1x/2x/3x cost; same-close fills are look-ahead in execution clothing (A); Frazzini-Israel-Moskowitz: real institutional costs lower than academic estimates, kill selectively (high turnover dies, reversal dies at size) — A.
- Failure catalogue: 10 named look-ahead hiding places; strategy-level survivorship (researcher's own graveyard — Evans incubation +3.5% — A); eyeball trials count as trials.
- MinBTL: 5 years of data supports at most ~45 independent configs at Sharpe 1; N=1000 → expected best noise Sharpe needs 10.6 years — A. Sharpe SE: 5 years → ±0.45.
- Deflation toolkit: DSR ≥0.95 (A method/B bar), PBO (A/C), White/Hansen SPA (A), HLZ t≥3 (A), 50% decay haircut (A finding/C rule), Model Confidence Set (A).
- Shop pipeline: registration → assembly line with separated roles → independent validation (SR 11-7 template — A) → statistical gate → execution-realism gate → shadow incubation → capped pilot → monitoring; re-tuning restarts the trial count.
- Full testing checklist for our forecaster included in report (registration, data integrity incl. placebo/shuffle audit, CPCV, scoring with effective N, deflation gates, plateau test ±20-50%, promotion/rollback rules).

Status: RESEARCH ONLY. Nothing implemented.
