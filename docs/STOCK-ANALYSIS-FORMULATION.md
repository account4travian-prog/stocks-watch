# The Stock Analysis Formulation — v1.2
Built 2026-11-24 from an 8-drone parallel research wave (fundamentals, technicals, macro/policy, sentiment/flows, industry/moat, forecast math, risk red flags, limits of prediction). Applied live in the twice-daily NVIDIA watch (7 AM / 10 PM CT) and published at https://stocks.wardenlog.org. v1.1 (2026-11-24) adds Layer 8, the daily self-improvement and correction loop. v1.2 (2026-11-24) adds the measurement and governance upgrade from research waves 2–3 (18 drones, triple-vetted): RPS headline scoring, effective-N accounting, the market-implied benchmark, and Layer 9 — vetting, challenge, and drift discipline. The full candidate-by-candidate record is in `files/VETTING-DOSSIER.md`; the standing gate is `hidden_files/TRIPLE-VET-PROTOCOL.md`; every trial is counted in `hidden_files/trial-registry.md`.

## The honest headline
Perfect prediction of a stock — direction, size, duration, and cause, with certainty — does not exist and cannot be built. The evidence:
- Public information is priced in almost instantly; typical out-of-sample R² for return prediction is 0.5–2%. 98%+ of short-run variance is noise relative to any public model (Fama 1970; RBA survey).
- ~90%+ of professional US equity funds underperform their benchmark over 15–20 years (SPIVA). Market gurus average 47–48% forecast accuracy (CXO Advisory, 6,585 forecasts).
- Backtests manufacture fake perfection: the best of 100 worthless strategies shows an expected in-sample Sharpe of ~1.26 from pure noise (Bailey & López de Prado). Any formula picked because it fit the past best is the most likely to fail forward.
- Fat tails dominate: one export ban, capex air-pocket, or accounting event swamps years of small model edge.

What CAN be built — and what this is — is a probabilistic, risk-first, self-scoring system. Realistic ceiling for a very good process: 52–56% directional hit rate on defined horizons, well-calibrated probabilities, and risk control that avoids the ruin event. Output is never "it will rise 18%." Output is: probabilities per scenario, per horizon, with ranges, drivers, invalidators, and a running accuracy score.

## The formulation — 7 layers, in order

### Layer 0 — Base rate first (the outside view)
Before any news: what happened in comparable past cases?
- Unconditional: NVDA / large-cap semi distribution of 1-day, 1-week, 1-month returns; % of periods up; P10/P90.
- Conditional classes (need N ≥ ~50): after an earnings beat/miss; after a ±5% day; after an export-control headline; price above/below 200-day average.
- The base rate is the prior. The day's news adjusts it in small steps (usually 2–10 points; >15 needs written justification). Three articles about the same event = one piece of evidence, not three.

### Layer 1 — Fundamentals score (0–100, sector-relative percentiles)
| Component | Weight | What earns 100 |
|---|---|---|
| Earnings revisions (90d breadth + size) | 25 | FY1+FY2 EPS/revenue revised up >5%, >70% of analysts raising |
| Earnings surprise / guidance (SUE) | 15 | Big beat + guidance raised above consensus |
| Profitability (ROIC, gross margin trend) | 20 | Top-quintile ROIC well above cost of capital, margins expanding |
| Growth persistence | 15 | Broad-based growth 3+ quarters, not one-off or concentrated |
| Cash quality (FCF vs earnings, accruals) | 10 | FCF ≥ earnings, low accruals |
| Valuation vs expectations (reverse DCF) | 10 | Implied growth in the price is BELOW delivered history |
| Balance sheet / discipline | 5 | Net cash, dilution <1%/yr |

Key truths: revisions are the strongest near-term fundamental signal (1–6 months). Valuation does not time anything — it sets the long-horizon (3–10 yr) return and the downside. Raw high growth is NOT bullish by itself: high expected long-term growth historically predicts disappointment (Bordalo et al. 2024). PEG <1 as a rule fails its own backtests — cross-check only.

### Layer 2 — Industry & position score (−100 to +100)
Scored −2..+2 per variable, weighted:
- Hyperscaler capex trajectory × NVDA capture rate — 20%
- Training-vs-inference mix shift / ASIC substitution rate — 15%
- CUDA/platform moat durability (by workload, not averaged) — 15%
- Supplier bottleneck position (TSMC, CoWoS, HBM) — 10%
- Merchant rivalry (AMD conversion of announced deals to shipped revenue) — 10%
- Product-cycle execution vs annual cadence — 10%
- Rack/platform expansion — 5% · Buyer power (customers as competitors) — 5%
- Semi cycle indicators (lead times, book-to-bill, inventory days) — 5% · TAM quality/geopolitics — 5%

Rules: score TAM growth and market share separately, never netted. Any −2 on capex, mix shift, or supply caps the whole layer at +19. Track the CHANGE quarter to quarter — inflections lead price more than levels. Best horizon: 3–12 months.

### Layer 3 — Technical / trend score (−100 to +100)
Only the evidence-backed pieces:
- Cross-sectional momentum (12–2 month return vs peers) — up to +30
- Own trend (12-mo sign, price vs 200-day, 200-day slope) — up to +25
- Nearness to 52-week high (price/high ≥0.95 = +20; <0.70 = −15/−20) — up to +20
- Industry regime (SMH vs its 200-day, RS vs QQQ) — up to +10
- Volume confirmation — ±5
- Short-term reversal penalty: extreme 1-month spike = −5/−10 for the next 1–4 weeks only

RSI/MACD crossovers, candlesticks, Fibonacci, Elliott Wave, head-and-shoulders: NOT scored. After data-snooping correction they carry no robust independent signal, and RSI/MACD mostly re-count the same momentum twice.
Magnitude comes from volatility, not direction: expected 1-SD move ≈ Price × IV × √(days/252), cross-checked with ATR. High vol = wider band + smaller size, never a direction call.
Invalidation: close below 200-day AND 52-week-high nearness <0.85 AND relative-strength percentile <40 = trend thesis dead.

### Layer 4 — Macro & policy score, with regime weights
Policy is an earnings variable for NVDA, not background. Ranked channels:
1. Export controls / China licensing (binary, revenue-deleting) 2. Rates/real yields (discount rate; long-duration stocks reprice hard) 3. Taiwan/TSMC tail 4. Hyperscaler capex via credit conditions 5. Tariffs/levies on actually-routed, non-exempt product 6. Inflation/jobs surprises (act through the expected Fed path) 7. USD/liquidity/risk premium 8. Industrial policy (slow positive offset) 9. Antitrust (inquiry ≠ finding) 10. Elections (only through channels 1, 5, 8, 9).

Weighting is regime-dependent, never fixed:
- Normal: company 65% / macro-policy 35%
- Policy shock (new BIS rule, licence notice, tariff order): macro 70% for 2–6 weeks
- Rate shock (real 10-yr moves >50bp in a month): macro 55–60%
- Earnings week, no other shock: company 80%

Policy-Risk Score 0–100 = Σ weight × severity(0–5) × probability × imminence, minus confirmed exemptions/subsidy offsets. Bands: 0–25 low, 26–50 moderate (widen ranges), 51–75 high (scenarios only, no point view), 76–100 severe (decision tree, not a forecast). Score changes only on primary documents (BIS rule, 8-K, FOMC/CPI print, court filing) — never on commentary repeating them. Translate through exactly 3 channels (revenue, margin, discount rate) to avoid triple-counting one shock.

### Layer 5 — Sentiment & flows: direction score and crowding score, kept separate
Direction (−100..+100): analyst revision breadth 25% · signed, buyer-initiated opening options flow 20% · short interest × borrow cost × utilisation 15% (zero-weighted when borrow is cheap and short interest <2% of float — NVDA's normal state) · clustered insider PURCHASES 15% (sales score 0 unless clustered, discretionary, pre-event) · options skew change 10% · novel (de-duplicated) news sentiment 5% · daily institutional flow 5% · recommendation CHANGES 5%.
Crowding/volatility (0–100, unsigned): IV vs realised vol, gamma regime, retail attention percentile, short/borrow squeeze fuel, ownership concentration, ETF/index flow imbalance.
Hard rules: unsigned "unusual options activity" is not a signal. Gamma/GEX predicts move SIZE, never direction. Extreme retail attention (>95th percentile) caps the direction score and moves points to crowding — attention spikes predict a pop for ~2 weeks, then reversal within a year. Require ≥2 top-tier signals agreeing before the direction score is treated as real.

### Layer 6 — Risk overlay: vetoes and caps (can only subtract)
Risk Load R (0–100), points only on primary-source or two-source corroboration; single-source press reports count half and decay (halve at 30 days unconfirmed, expire at 90).
- Tier S (25–40 pts each): confirmed restatement/auditor exit/enforcement action; persistent cash-earnings divorce (OCF/NI <0.6 for 2+ quarters, rising accruals); circular/vendor financing at scale (guarantees + customer-linked commitments vs revenue); off-balance-sheet commitment spikes.
- Tier A (12–20): governance turmoil CLUSTER (CEO exit + interim CFO-CEO + board investigation + delayed filing together); regulatory STACK (SEC + state AG + export inquiries + class action); DSO/receivables stretch; non-cash private-mark gains >10% of pre-tax income; customer concentration.
- Tier B (6–11): customer-chain leverage/credit tightening; filtered insider dumping; dilution creep (share count +>3%/yr, SBC >3% of revenue); a short thesis with a specific falsifiable claim + dated catalyst; disclosure degradation.
- Tier C (3–8): valuation excess (re-date every run — after a −35% drawdown this flag can be OFF); drawdown mechanics (leverage, vol-target selling, index weight); narrative/crowding excess.

Caps on the bullish composite B → final F:
- HARD VETO (F=0): restatement, auditor resignation, going-concern, filed enforcement action, unexplained late filing >5 business days, confirmed round-tripping, covenant breach. Allegations and short reports NEVER trigger a veto.
- SEVERE CAP (F ≤35): any Tier S flag confirmed in a filing, OR governance cluster + regulatory stack together.
- MODERATE CAP (F ≤55): R 25–49 or any two Tier A flags.
- MILD CAP (F ≤75, size ×0.75): R 12–24 or one Tier A flag.
Position-size multiplier = F/B. Never lever a capped name.

### Layer 7 — The output: scenario distribution, per horizon
For each horizon (1 day / 1 week / 1 month / to next earnings), a scenario table that sums to exactly 100%:
Bull / Base / Bear / Tail-down / Tail-up — each with probability, return range + midpoint, named driver, and invalidator.
Then:
- EV = Σ p × midpoint; also downside EV and P(loss >5%). EV is reported WITH its dispersion, and vs what options already imply (matching the implied move = no edge).
- Fan intervals: P10/P25/P50/P75/P90 and 50/80/95% bands, widening with √time, width checked against implied volatility. P50 (median) is the "typical path," not the mean.
- Duration answer = regime expected duration (Markov persistence: 1/(1−p)) vs the next regime-breaking catalyst on the calendar, whichever is shorter, stated as a range.
- Sizing logic (decision support, not an instruction): fractional Kelly only (¼–½), and 0 when EV ≤0 or the 80% band straddles zero widely. "No position / watch only" is a valid output.

### From a distribution to an investment decision · November 25 implementation

Atlas can now apply an issued distribution to a specific holding, entry price and dollar objective. For an existing holder, evaluate holding, reducing to cash and the largest exposure that fits the supplied budget. Use the platform's executable session and explicit costs. Work backward from the goal to the required exit price. Bound the probability of reaching that price using P(up), the registered bucket masses when available, and the central price band. Where the distribution leaves the answer uncertain, report the interval of possible probabilities.

For a catalyst with multiple possible outcomes, attach observable conditions, the evidence available at decision time, conditional probabilities and review times. Trace payoffs down each branch. Keep analyst assumptions visible apart from the issued distribution. For a long-horizon thesis, solve for the cash-flow growth implied by today's price and test explicit growth and discount-rate alternatives. The resulting valuation gap describes the assumptions the investor must believe.

Use the [Atlas desk](../04-Research/ATLAS-DESK.md) for these calculations. The separate joint-market forecast and allocation trials T-013 and T-014 are exploratory. Their first registered replay missed both promotion thresholds. The published incumbent keeps its existing signal weights.

## Scoring the system itself — the forecast ledger
Every watch edition logs immutable, pre-registered calls: the 5-scenario distribution per horizon, P(up), the interval table, forecast ID, timestamp. Scored weekly/monthly (v1.2 measurement discipline — research waves 2–3, A-grade unless noted):
- **Headline metric: RPS (ranked probability score) on the 5 scenario buckets** — distance-sensitive across the ordered buckets. Plain hit rate is an improper metric (it rewards dishonest rounding) and is never the headline.
- Brier score on P(up) per horizon (0 = perfect; 0.25 = always saying 50%), reported with its **Murphy decomposition** (reliability − resolution + uncertainty), so calibration fixes and discrimination fixes are never confused. A base-rate parrot scores zero resolution.
- Bands scored by the **interval (Winkler) score** (width and misses charged jointly), plus coverage with a Christoffersen clustering check — clustered misses fail even when the count is right. 95%-band coverage is not readable at any N this system reaches in year 1; judge the 95% band by interval score.
- **Benchmark ladder on every scorecard:** climatology (base rate) → persistence (prior edition) → market-implied → incumbent self. Skill is claimed only against the strongest benchmark beaten. If the system cannot beat implied, the edition publishes implied with commentary and says so.
- **Effective N printed next to every skill number.** AM and PM editions of one day ≈ 1 independent draw at the 1-day horizon; 1-week calls overlap ~80% with the next day's, so effective N ≈ raw N ÷ 5–10. No skill language before N_eff ≥ 50 per horizon; no calibration claims before N_eff ≥ 100. AM vs PM editions also scored separately as an update-quality check.
- Direction tested with Pesaran–Timmermann (cannot be passed by riding the base rate). Version comparisons are paired on identical editions (Diebold–Mariano with small-sample correction); nested comparisons use Clark–West / Giacomini–White logic.
- "No material change; probabilities unchanged" must be a common, respected output. A watch that finds drama twice a day, every day, is miscalibrated by construction.

## Layer 8 — The daily self-improvement and correction loop (added v1.1)
Runs every day after the evening edition (22:35 CT, job `nvidia-formulation-improve-daily`). Improvement is mandatory daily; a *weight change* is not — changing weights on noise is how systems overfit and die. The loop's daily product is a scored review and a log entry; a change must be earned.

1. **Score what resolved.** Every ledger call whose horizon closed today gets its outcome: Brier score per question, band hit/miss, direction hit/miss. Outcomes are appended, never edited.
2. **Classify every miss into exactly one error class:** (a) direction — probabilities leaned the wrong way; (b) magnitude — right direction, outcome outside the 80% band (bands too narrow/wide); (c) duration — right move, wrong clock (regime read too persistent or too fragile); (d) driver — right outcome, wrong stated reason (counts as luck, NOT skill; the driver weight that "worked" earns nothing); (e) tail — a tail scenario materialized that was priced under 5% (forces a tail-weight review); (f) data — a stale or wrong input fed the edition (fix the input route, not the weights).
3. **Name the day's biggest error class** by total Brier damage, not by the most dramatic story.
4. **Decide: one bounded change, or a logged lesson.** A weight/probability change is allowed only when ALL hold: the error class has repeated (≥3 resolved calls with the same class, or N≥20 scored calls on that horizon), the fix is a single named parameter, and the move is small (layer weight ≤ ±3 points; a scenario-probability habit ≤ ±5 points; band-width multiplier ≤ ±10%). Otherwise the day's improvement is the lesson itself, written in one or two sentences: what was wrong, what evidence would earn a change, what to watch. "No change earned" is a successful loop run, not a skipped one.
5. **Log it publicly.** Every run appends: (i) an entry to the improvement log in this file's changelog, (ii) an improvement item on stocks.wardenlog.org, (iii) the updated running scores (Brier, skill vs base rate, band coverage) to the ledger file. Each change entry states: the parameter, old → new value, the evidence (call IDs), and its rollback condition.
6. **Rollback discipline.** A change is on probation for the next 10 scored calls on its horizon. If Brier on those calls is worse than the 10 before the change, the change is reverted automatically and the revert is logged. Two reverts of the same parameter freeze it for 30 days.
7. **Weekly guardrail audit (Sundays, inside the daily run).** Count total changes ever made (the trial count — the more changes tried, the higher the bar for the next, per the overfitting arithmetic in the headline section); check no parameter has drifted more than ±10 points from v1.0 without N≥50 evidence; verify the ledger has no edited or missing entries; verify at least one edition in the week said "no material change" or explain why not.
8. **What the loop may never do:** rewrite history in the ledger; widen bands retroactively; change a rule because of one dramatic day; chase a signal that appeared in headlines after the move; raise confidence to match conviction. Confidence follows the calibration curve, only.

## Layer 9 — Vetting, challenge, and drift discipline (added v1.2)
Adopted 2026-11-24 on Jordan's go, from research waves 2–3 (dossier: `files/VETTING-DOSSIER.md`; protocol: `hidden_files/TRIPLE-VET-PROTOCOL.md`).

1. **Triple vet is the standing gate.** No technique, signal, or weight change enters the formulation without: (1) two genuinely independent sources, at least one not selling anything; (2) real out-of-sample or replicated evidence; (3) an adversarial kill attempt it survives — plus Jordan's go. Every candidate carries an entry ticket and a permanent trial number in `hidden_files/trial-registry.md`. The registry count is the N in all deflation math; failed trials are never deleted.
2. **Blind-first, different-family challenge.** Before the improvement loop adopts any change, a challenger from outside the forecasting model assesses the raw artifacts BEFORE seeing the loop's proposal, then writes a kill memo. Objections are logged with explicit dispositions (confirmed → change revised; refuted → evidence cited; unresolved → change stays in shadow). Same-model self-checking is not a control (Huang 2024; Sharma 2024). **Challenger seat (Jordan, 2026-11-24): Anwar is the primary challenger, reached by email — a proposed change waits in shadow until his reply is dispositioned; Hark is the alternate; a GPT Terra is also approved for the seat. DeepSeek stood down from this role "at least for now" (Jordan's words).**
3. **Shrink, never stretch.** Probabilities are shrunk toward the base rate by construction (Layer 0 adjustments stay small). Extremizing our own output is prohibited: its preconditions — many independent forecasters holding private information — are exactly what a single-stock watch does not have.
4. **Per-edition failure-mode self-check** (from the failure museum: LTCM, quant quake, XIV, GME, COVID, NVDA 2018/2023): (a) positioning sign-flip — could crowded positioning make this signal mean the opposite? (b) mechanism test — is the decisive mechanism inside the data we actually have? (c) staleness — every load-bearing input carries its as-of timestamp; (d) discontinuity — tail scenarios carry real probability mass, not decoration; (e) plumbing — could market mechanics (halts, borrow, settlement) kill the path before the endpoint? A failed check caps confidence and is noted in the edition.
5. **Drift response, keyed to the Murphy components.** Monitor paired score differences (system − base rate, system − market-implied), accumulated CUSUM-style. Tier 1 REVIEW: warning → note and classify, no change. Tier 2 ROLLBACK CANDIDATE: paired skill negative over trailing 30 AND 90 resolved calls, or resolution ≈ 0 over 100 → revert the responsible change or halve the deviation from base rate. Tier 3 HALT-STRUCTURAL: mechanical integrity failure, or Tier 2 persisting through two weekly reviews → publish base-rate + market-implied distributions, labeled as fallback, until re-validated. Thresholds are conventions (C-grade): triggers raise reviews, never silent auto-action — except the Layer 8 rollback rule already in force.
6. **Probation queue.** Registered candidates T-003…T-012 (ACI band adjustment, the recalibration ladder, conformal band sizing, Hedge weighting, revision-momentum ledger, attention crowding cap, monthly nowcast inputs, earnings implied-move read) sit in the trial registry with their earliest honest start conditions. They collect shadow data only; none touches a published number until its gate clears.

Changelog:
- v1.2 addendum (2026-11-25): Decision layer added ("From a distribution to an investment decision") from Astra's audit and desk work, incorporated by Atlas on Jordan's instruction. Adviser duties in `files/ATLAS-ADVISER.md`; desk tooling in `hidden_files/desk-tools/`; audit record in `files/AUDIT-2026-11-25.md`. T-013/T-014 registered and replayed — both missed their promotion criteria and remain exploratory. No forecast weights changed.
- v1.2 (2026-11-24): Measurement & governance upgrade (triple-vetted; waves 2–3). Headline metric RPS with Murphy decomposition and effective-N accounting; benchmark ladder gains market-implied; Layer 9 added; trial registry opened (T-000 incumbent; T-001/T-002 adopted as measurement/process; T-003…T-012 registered for shadow). No forecast weights changed.
- v1.1 (2026-11-24): Layer 8 loop installed. Loop state at install: 1 open call (NVDA-2026-11-24-PM-001), 0 resolved, no changes earned yet.
- v1.0 (2026-11-24): Initial formulation from the 8-drone wave.

## NVDA worked example — 2026-11-24 close (illustrative, first ledger entry)
Facts: close $155.38 (−5.86%), after-hours ~$152; 52-wk $124.50–$243.37 (−36% from high, nearness 0.64); volume ~2× average; Q3 rev $115.8B +103%, Q4 guide ~$130B; reported governance cluster + reported SEC probe (unconfirmed) + China shipments halted; Bernstein upgrade to $200 target.
- Fundamentals: strong on results/revisions/guidance; valuation after the fall is no longer extreme (trailing P/E ~17–20 vs 10-yr median ~53).
- Industry: capex/TA
...[truncated 2112 chars]
