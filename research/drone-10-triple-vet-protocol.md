# Drone 10 — Triple-vetting protocol draft (completed 2026-11-24 22:17 CT)

Structure (full text in subagent handoff, side chat 5cc95ea0):
- ENTRY TICKET: pre-registration — exact technique spec, single primary metric, min effect, evaluation window, kill criteria, permanent trial count. Any re-spec restarts Gate 2 with trial count +1.
- GATE 1 (source independence): two genuinely independent sources (check citation graph to root; shared data/code/authors = one source); ≥1 source with nothing to sell; conflict check; a falsifiable mechanism required.
- GATE 2 (evidence): true out-of-sample (point-in-time data, purged/embargoed walk-forward) or independent replication; multiple-testing correction vs honest trial count (t≥3.0 per Harvey-Liu-Zhu; Deflated Sharpe ≥0.95; PBO <0.20); effect must survive costs AND a 50% decay haircut (McLean-Pontiff: 58% post-publication decay; OSC: replication effects ~half).
- GATE 3 (adversarial kill memo, by a reviewer with no stake): look-ahead audit, survivorship audit, confound hunt (beta/vol/liquidity repackaging), placebo tests (label shuffle, sign flip, parameter plateau ±20-50%, leave-one-regime-out), steelmanned counter-case, integration pre-mortem. Any confirmed look-ahead/survivorship defect = automatic kill.
- PROBATION: shadow ≥100 resolved forecasts (250 preferred) before live weight; live weight capped ≤25%; paired Brier vs incumbent AND vs base rate; pre-registered automatic rollback triggers; cooling-off before re-trial; sunset review (adoption is a lease).
- SAMPLE REALITY (Grade C derivations): 55% vs 50% hit rate needs ~600 forecasts (~10 months at 2/day); 60% needs ~155. Effective N divided by horizon days for overlapping forecasts. Trial window must span high-vol + low-vol regimes + one earnings cycle (min 8-12 weeks).

Grades: core statistics A (DSR, HLZ t≥3, McLean-Pontiff, OSC, White/Hansen); thresholds like PBO<0.20, 25% cap, sample numbers = C (synthesis).

Status: RESEARCH ONLY — protocol itself is a candidate for Jordan's approval, not adopted.
