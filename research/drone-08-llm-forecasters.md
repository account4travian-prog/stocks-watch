# Wave 3, Drone 8 — LLMs as forecasters (completed 2026-11-24 22:21 CT)

Key graded findings (full text in subagent handoff):
- ForecastBench (ICLR 2025): best LLM ≈ general-public median (Brier 0.122 vs 0.121); superforecasters 0.096 — A. Gap closing ~0.016/yr; by 2026 near parity on adjusted scores — B.
- Retrieval is the largest documented scaffold gain (Halawi NeurIPS 2024: 0.179 with retrieval+FT vs 0.21-0.25 without) — A. System+crowd weighted average (0.146) beat either alone — A.
- Ensembling across DECORRELATED models/framings is the most robust cheap intervention — A. Diversity beats count.
- Fine-tuning on resolved questions: real gains, caps at prior-frontier parity; best use = ensemble diversity member, not generator replacement — A/B.
- LLM failure mode #1: overconfidence (KalshiBench: all 5 frontier models overconfident, most WORSE than base-rate prediction) — A/B. More reasoning can WORSEN calibration — B. Murphy decomposition: ranking skill exists, reliability destroys it.
- FIX with evidence: one-parameter shrinkage toward base rate, fitted on disjoint resolved calls, improved ALL 15 model entries OOS — B. Cap extreme probabilities — B. Do NOT extremize LLM outputs (opposite of human crowds) — A/B.
- Self-review: same-model self-correction does NOT work, can degrade (Huang ICLR 2024 — A). Sycophancy is structural (Sharma ICLR 2024 — A).
- Adversarial review that works: bug-finding framing (not "verify") cut overconfidence ~15pts — B; DIFFERENT model family as reviewer (cross-family verification 90.4% vs 59.1% same-model — B; error correlation within family ~60% — A); structured rubric beats free-form critique — A/B; blind reviewer to authorship; log objections with explicit dispositions.
- Leakage: backtested LLM forecasting results carry irreducible inflation; only live forward scoring is clean (Paleka ICLR 2026 — A). ~350 resolved calls needed to detect a small edge.

Direct architecture implication for our watch: frontier model + real retrieval + decorrelated ensemble + mechanical shrinkage + live-only scoring + different-family bug-finding reviewer on a rubric. NOTE for the dossier: our improvement-loop checker is same-model — this evidence says that's a weak control; a different-family checker (e.g. DeepSeek, which Jordan already has connected) is the evidence-backed design.

Status: RESEARCH ONLY. Nothing implemented.
