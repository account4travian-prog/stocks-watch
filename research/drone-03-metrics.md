# Wave 3, Drone 3 — Evaluation metrics (completed 2026-11-24 22:21 CT)

Key graded findings (full text in subagent handoff):
- Proper scoring rules only (improper metrics reward lying) — A. Maximize sharpness subject to calibration — A.
- For OUR 5-bucket scenario product, the right headline score is RPS (ranked probability score — distance-sensitive across ordered buckets), not plain Brier — A. CRPS for the fan distribution; Winkler interval score for bands (charges width + misses jointly) — A.
- Murphy decomposition: Brier = Reliability − Resolution + Uncertainty; a base-rate parrot scores zero resolution — A.
- Coverage alone is not a score; 80% band coverage at N=50 has ±11pp noise; 95% band coverage is unreadable at any N we'll reach in year 1 — judge 95% band by interval score — A.
- Christoffersen conditional coverage: clustered misses fail even when the count is right — the regime-blindness detector — A.
- Direction: Pesaran-Timmermann test (can't pass by riding the base rate) — A. Hit-rate power: 55% vs 50% needs ~620-780 calls; 60% needs ~155-195 — B/C.
- Benchmark ladder: climatology → persistence → MARKET-IMPLIED (the honest strong benchmark) → incumbent self — A/B. If we can't beat implied on CRPS, publish implied with commentary.
- Version comparisons: paired DM test with HLN small-sample correction, HAC lag ≥ h−1; nested comparisons need Clark-West/Giacomini-White; Model Confidence Set instead of crowning one winner — A.
- Overlap: 1-week horizon issued 2x/day → effective N ≈ N/10. Score each horizon as a separate forecaster — B.
- Metric suite proposed (12 items, graded, with readable-at N): RPS headline, CRPSS vs climatology AND implied, Brier+Murphy on P(up), PT test, interval scores, coverage+Christoffersen, PIT histogram, log score as tail tripwire, band width (sharpness, never alone), DM/HLN for version changes, AM→PM update-quality check, regime-split scorecard.
- Pre-declare headline metric + benchmark before scoring periods; report raw AND effective N next to every number.

Status: RESEARCH ONLY. Nothing implemented.
