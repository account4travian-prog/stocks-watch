# Wave 3, Drone 5 — Model monitoring & drift (completed 2026-11-24 22:21 CT)

Key graded findings (full text in subagent handoff):
- Drift taxonomy: sudden/gradual/incremental/recurring (Gama 2014 — A); the axis that decides response is WHICH distribution moved: P(X) vs P(Y|X) vs P(Y). Input drift ≠ performance loss, and vice versa — B.
- PSI thresholds (0.1/0.25) are credit-scoring convention, not law — B; PSI at small n is near-powerless (~32% detection at n=200) — A/B. NEVER a sole trigger at our scale.
- Error-stream detectors: DDM (3σ rule), EDDM, ADWIN (rigorous FP bound), Page-Hinkley/CUSUM for continuous loss streams — A. Defaults are trigger-happy; calibrate thresholds on own null history — A/B.
- Murphy decomposition decides the intervention: reliability rising = recalibrate; resolution → 0 = signal dying, recalibration can't save it — A.
- Highest-power cheap detector for us: CUSUM on PAIRED score differences (system minus base rate, system minus implied) — C synthesis of A parts.
- Champion-challenger + shadow mode is the standard promotion path — B. Scheduled floor PLUS evidence triggers, with hysteresis/cooldowns — B. No peer-reviewed proof triggers beat schedules — honest gap (A as literature statement).
- Alert fatigue: design around a PRECISION budget, not sensitivity (clinical alarms 72-99% false — A); Google SRE multiwindow multi-burn-rate alerting (breach in both long + short window) — A/B.
- Trading decay: McLean-Pontiff 58% post-publication — A; decommission decisions on equity curve alone run 6-18 months late — B/C; diagnose WHICH component is dying (win rate vs avg win vs avg loss signatures) — B; drawdown ladders are circuit breakers, not alpha (Kaminski-Lo: stops under random walk have negative premium — A); allocation SHRINKAGE beats binary kill for noisy edges — B/C.
- Proposed 3-tier design for our watch: Tier 1 REVIEW (CUSUM warning / coverage exits binomial band / reliability doubles) → note + classify, no change. Tier 2 ROLLBACK CANDIDATE (two-window confirmation: paired skill negative over trailing 30 AND 90; or resolution ≈ 0 over 100; or probation change ends worse) → revert change or halve deviation from base rate. Tier 3 HALT (mechanical integrity failure; Tier 2 persists through 2 weekly reviews post-rollback; decisive variable not in dataset) → fall back to base-rate + implied distributions, labeled as such.
- Alert budget: ≤1 Tier-1/week, ≤1 Tier-2/quarter in healthy regime; monitor the monitor's own precision (if <1 in 3 reviews finds a real defect, loosen thresholds).

Status: RESEARCH ONLY. Nothing implemented.
