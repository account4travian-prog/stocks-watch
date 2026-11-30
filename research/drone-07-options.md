# Drone 7 — Options-implied methods (completed 2026-11-24 22:19 CT)

Key graded findings (full text in subagent handoff + saved report file):
- IV is the best single forecast of realized vol (A) but biased UP ~10-15% (variance risk premium, A). IV level predicts VOL, never direction (A refutation of direction claims).
- Earnings implied move: market-wide, options overprice it (25.2% of reports close beyond implied; EarningsWatcher 28,898 reports — B). BUT the AI complex is priced almost exactly (±8.77 implied vs ±8.64 realized; 42.8% beyond) — do NOT apply the usual haircut to NVDA earnings (B).
- Skew: steeper put skew predicts LOWER returns (Xing-Zhang-Zhao — A); call-put IV spread predicts positively (A); skew steepening after non-fundamental run-ups predicts reversal (A).
- Public put/call ratio is a trap: Pan-Poteshman's predictability lives in the NON-public component (buyer-initiated opening volume) — A refutation. Public P/C = sentiment at best.
- OI changes (call OI up → strength) predict modestly over weeks (Fodor et al. — A, modest).
- GEX: mechanism A (dealer gamma conditions vol/path — Baltussen et al. JFE 2021; real-position data shows ~0.2pp average vol effect), retail product C (sign assumptions, stale OI, vendor series correlate at −0.01 with each other). No directional validity.
- Max pain: arithmetic A, strike pinning at expiry A (Ni-Pearson-Poteshman), max-pain-as-magnet C. Don't let pinning launder max pain.
- VRP predicts MARKET returns at quarterly horizon (Bollerslev et al. — A); single-name daily VRP reads = B/C extrapolation.
- UOA prints: intent unobservable; hedges/spreads/closings mimic whale bets — C as marketed.

Candidates for vetting: IV-vs-realized band calibration with NVDA-specific earnings exception; skew-change as a sentiment-layer input (direction via shape, not level); OI-change tilt (modest); expiration-day pinning awareness (calendar note only); GEX/max-pain/public-PC excluded unless evidence changes.

Status: RESEARCH ONLY. Nothing implemented.
