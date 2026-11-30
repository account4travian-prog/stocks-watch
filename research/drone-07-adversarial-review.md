# Wave 3, Drone 7 — Adversarial review methods (completed 2026-11-24 22:22 CT) — WAVE 3 COMPLETE (8/8; 18/18 total)

Key graded findings (full text in subagent handoff):
- Adversarial review works when the attacker has INDEPENDENCE, COMPETENCE, and AUTHORITY — SR 11-7 "effective challenge" (incentives + competence + influence, with a track record of models actually being changed) — A. (Note: SR 11-7 superseded by SR 26-2, Apr 2026, same core principles.)
- Pre-mortems: ~30% more failure reasons generated (prospective hindsight — measured REASONS, not correctness; Klein's HBR version launders it) and reduced plan confidence in controlled test — A. An overconfidence counterweight, not an accuracy intervention.
- Devil's advocacy: MIXED, can backfire — role-played advocacy stimulates cognitive bolstering of the original position; AUTHENTIC dissent (a genuinely independent view formed blind) is the active ingredient (Nemeth — A). Assigned devil's advocate is the weakest form.
- ACH: NOT proven to debias in controlled tests with real analysts (Dhami — A). Use as an auditable hypothesis/evidence ledger (diagnosticity: evidence consistent with all hypotheses carries no weight), not as bias protection.
- IV&V independence has 3 axes: technical, managerial, financial (IEEE 1012/NASA) — A. Independence in name ≠ in fact; the charter must specify access, method choice, reporting route.
- Red teaming invoked as panacea "verges on security theater" (Feffer et al. AIES 2024 — A). A passed red team means "failed under this threat model," never "safe."
- SR 11-7 machinery that transfers directly: validation by parties with no stake; explicit authority to challenge + elevate; 3 elements (conceptual soundness, ongoing monitoring incl. OVERRIDE analysis, outcomes analysis); significant deficiencies → no use or tight constraints; adjusted models must beat originals in PARALLEL outcomes analysis before replacing them — A.
- Benchmark contamination applies to forecasters: a test set tuned against repeatedly is functionally contaminated; trial counts are evaluation data — A/B.
- Design delivered (graded per element): 4 seats (forecaster / BLIND challenger who forecasts first, then writes the kill memo / fact-checker on raw artifacts / human risk authority whose overrides are logged and scored); full read access, no write access; private holdout; cadence (per-edition light pass, weekly miss classification, monthly full validation, event-driven immediate review, quarterly fresh-context reproduction audit); RED/AMBER/GREEN authority (RED blocks publication; unresolved dissent is appended, never deleted); automatic rollback triggers; score the review system itself (attack yield, false-alarm rate, % editions with unresolved REDs = target zero; a review that never blocks anything is decoration).

Convergence with LLM drone: blind-first independent challenger + different-family reviewer + rubric — three independent lines point at the same architecture Jordan's checker rubric already approximates.

Status: RESEARCH ONLY. Nothing implemented.
