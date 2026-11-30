# Wave 3, Drone 2 — Calibration & fine-tuning (completed 2026-11-24 22:21 CT)

Disciplining number: 500 calls/yr → per-bin SE ~7pp at 10 bins; a year of data cannot resolve miscalibration smaller than ~10pp; >3 free parameters = fitting noise — A.

Methods ranked by data hunger (all A-grade unless noted):
- Measure first: calibration-in-the-large, Cox intercept/slope (slope<1 = overconfident), CORP curve with consistency bands, Murphy-decomposed Brier skill. ECE alone is a biased, binning-dependent decoration — never a gate.
- Intercept-only recalibration (1 param): ~100 resolved calls. Temperature scaling shrinks toward 0.5 — WRONG anchor for a 53.5% base-rate stock; use logit form toward observed base rate.
- Single-λ shrink map toward base rate: highest value-per-parameter fine-tune; fit walk-forward, FREEZE between reviews; fixed λ=0.25 often beats re-estimated λ (combination puzzle) — A/B.
- 2-param logistic recalibration (Platt on logit): ~200-500 calls, ≥100 events ≈ 1 year of ledger. Platt beats isotonic below ~1,000 points (Niculescu-Mizil & Caruana) — A.
- Beta calibration (3 params): ~300-500, only for asymmetric miscalibration. Isotonic: DEFERRED until ≥1,000 pooled calls (year 2+) — A.
- Conformal bands: split conformal guarantee is marginal, not per-regime — A. Naive conformal undercovers exactly in regime changes. Repairs: weighted conformal (recency), EnbPI, ACI (online α adjustment, long-run guarantee, assumption-free) — A. Floors: ≥100 residuals for 80% band, ≥300-500 for 95% band.
- Effective-n warning: 1-week horizon effective n ≈ 52/yr, not 500. Pool horizons via σ-standardized residuals for conformal.
- Candidate procedures F1-F9 with minimum n and an adoption discipline: shadow ≥50-100 resolutions → paired win on Brier AND log score with gain in reliability not lost resolution → apply at partial strength first → freeze/version → sunset after 2 windows without advantage.

Status: RESEARCH ONLY. Nothing implemented.
