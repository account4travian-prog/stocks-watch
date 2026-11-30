# Vetting Dossier — Candidate Techniques for the NVDA Watch Formulation

**Status: RESEARCH ONLY. Nothing in this document has been implemented.**
Built 2026-11-24 from research waves 2 and 3 (18 drones, graded A = peer-reviewed/primary, B = credible secondary, C = synthesis/unproven). Full per-drone reports: `hidden_files/research-wave-2/` and `hidden_files/research-wave-3/`.

**Jordan's rule (2026-11-24): nothing gets implemented unless it is triple vetted.**
- **Gate 1 — Sources:** two genuinely independent sources, at least one with nothing to sell.
- **Gate 2 — Evidence:** real out-of-sample or replicated evidence, not the promoter's backtest.
- **Gate 3 — Adversarial pass:** someone whose job is to kill the claim tries, and the claim survives.
Plus Jordan's own go before anything touches the formulation.

---

## Part 1 — The vetting protocol itself (candidate #0, needs Jordan's adoption)

From wave 2, drone 10. Every candidate gets an **entry ticket**: exact spec, single primary metric, minimum effect worth adopting, evaluation window, kill criteria, and a permanent trial count (any re-spec restarts evaluation with the count +1). Gates as above; Gate 2 quantitative bars where applicable: t ≥ 3.0 for new predictors, Deflated Sharpe ≥ 0.95, PBO < 0.20, effect must survive costs **and** a 50% decay haircut. Adoption path: shadow (scored, uninfluential) ≥ 100 resolved forecasts → live weight capped ≤ 25% → paired comparison vs incumbent and vs base rate → pre-registered automatic rollback → cooling-off before any re-trial → sunset review. Sample reality: proving 55% vs 50% direction needs ~600 independent forecasts (~10 months at 2/day); overlapping horizons divide effective N by roughly the horizon in days; a trial window must span high-vol + low-vol regimes + one earnings cycle (min 8–12 weeks).

**Verdict: PASSES Gates 1–2 on its components (each piece is A-grade literature); Gate 3 is this dossier's own adversarial notes. Adoption is Jordan's call.**

---

## Part 2 — Candidates that pass all three gates on existing evidence

These need only Jordan's go, then shadow probation per the protocol. Most strengthen things v1.1 already does; the evidence now says *why*.

| # | Candidate | Evidence | Gate 3 (adversarial) result |
|---|-----------|----------|------------------------------|
| 1 | **Base rate first; news adjusts 2–10 points; simple average when combining sources** | A (combination puzzle, Stock–Watson; Smith–Wallis; superforecasting base-rate work) | Survives: estimated "optimal" weights lose to equal weights out of sample — the simple thing is the strong thing |
| 2 | **Shrink probabilities toward the base rate; never extremize our own output** | A theory (Satopää: extremizing is for aggregating *independent* forecasters) + B (one shrink parameter improved all 15 LLM benchmark entries OOS) + A (LLM overconfidence, KalshiBench) | Survives: shrink cannot create skill, only honesty — that is the point; extremizing a single correlated source manufactures overconfidence |
| 3 | **Copy-chain collapsing: syndicated duplicates count as ONE source** | B (2026 preprint: 3 reprints raised LLM judges' accepted lies 0.06→0.71; collapsing chains cut accepted lies ~0.5–0.6) + B (circular-reporting doctrine) | Survives: the failure it prevents is measured, not hypothetical |
| 4 | **Filer-vs-subject identity check on EDGAR claims** (a filing *about* NVDA by an unknown third party is not verification) | A (SEC litigation record: Avon 2015 fake tender offer filed inside EDGAR; Emulex 2000 fake release over a real wire) | Survives: presence in the primary database ≠ verification is proven by the SEC's own cases |
| 5 | **Score with proper rules; headline = RPS on the 5 scenario buckets; Murphy decomposition (reliability / resolution / uncertainty) reported** | A (Gneiting & Raftery; Murphy 1973) | Survives: hit rate is an improper metric that rewards dishonest rounding — killed as headline (see Part 4) |
| 6 | **Effective-N accounting: score each horizon separately; AM/PM editions of one day ≈ 1 draw; 1-week calls discounted ~÷5–10 for overlap; raw AND effective N printed next to every skill number** | A/B (uniqueness/effective-sample literature; metrics drone) | Survives: without this, every other score in the system is fiction |
| 7 | **Drift monitoring on paired score differences (system − base rate, system − market-implied) with CUSUM/Page-Hinkley; Murphy decomposition decides the response** (reliability rising → recalibrate; resolution → 0 → signal dying) | A components, C thresholds (structure A/B) | Survives with a caveat: thresholds are conventions, so triggers start as REVIEW-only, never auto-action |
| 8 | **Per-edition failure-mode self-checks** (positioning sign-flip test, mechanism-in-training-data test, staleness timestamps, discontinuity scenario with real probability mass, plumbing check) | B (failure-museum synthesis: LTCM, quant quake, XIV, GME, COVID, NVDA 2018/2023 — five-break taxonomy) | Survives as a checklist; it is cheap insurance against the documented ways forecasts actually die |
| 9 | **Blind-first independent challenger from a DIFFERENT model family** (challenger forecasts before seeing the house call, then writes a kill memo; objections logged with explicit dispositions) | A findings applied (Nemeth: authentic dissent beats role-play; Huang: same-model self-correction fails; cross-family verification 90.4% vs 59.1% same-model, B) | Survives — and it indicts our current setup: the improvement loop's checker is same-model, which this evidence calls a weak control. DeepSeek (already connected) is the natural second family |
| 10 | **Permanent trial registry + pre-registration of every change** (each daily improvement-loop change is a trial; deleting failed trials is the one unforgivable sin) | A principle (Bailey/López de Prado; Varma–Simon tuning bias) | Survives: without the count, deflation math is impossible and the loop grades its own homework |
| 11 | **Benchmark ladder on every scorecard: climatology → persistence → market-implied → incumbent self.** If we can't beat implied, publish implied with commentary | A/B | Survives: implied is the honest strong benchmark; anything weaker is rigged in our favour |

## Part 3 — Pass Gates 1–2, but need OUR OWN probation data before any live weight

Evidence is real but from other domains/scales; the protocol requires shadow trials on our ledger first.

| # | Candidate | Evidence | Earliest honest start |
|---|-----------|----------|------------------------|
| 12 | **ACI (adaptive conformal) band-width adjustment** — online correction of band coverage | A (long-run guarantee, assumption-free) | Day one as shadow; judge at ≥100 resolutions |
| 13 | **Intercept-only recalibration** toward trailing observed up-rate | A | ~100 resolved calls (≥50 events) |
| 14 | **Single-λ shrink map, fitted walk-forward then FROZEN** | A/B | ~150–300 resolved calls |
| 15 | **2-parameter logistic recalibration** (subsumes 13+14) | A | ~200–500 calls, ≥100 events ≈ 1 year at main horizon |
| 16 | **Conformal band sizing on σ-standardized residuals** (pool horizons), weighted for recency | A guarantee / B floors | ≥100 residuals (80% band); ≥300–500 before trusting a 95% band |
| 17 | **Hedge (multiplicative-weights) source weighting**, starting from equal weights, capped [0.1, 0.6] | A algorithm / C tuning | After ≥50 rounds; meaningful only ≥100–200 |
| 18 | **Analyst revision-momentum ledger + walk-down awareness + asymmetric downgrade weighting** | A (Womack drift; revision streaks; walk-down) | Buildable now as data collection; weight only after our own shadow scoring |
| 19 | **Attention gauges (Google Trends, Wikipedia views) as a CROWDING CAP only, never direction** | A (attention pop-then-fade; SVI → ~2wk pressure then reversal) | Shadow as cap input only |
| 20 | **Monthly fundamental nowcast inputs: TSMC monthly revenue, Taiwan exports, hyperscaler capex, CoWoS/HBM reporting** | B+ | Data collection now; any weight after a full earnings cycle of shadow scores |
| 21 | **Earnings implied-move read WITHOUT the usual haircut for NVDA** (AI complex is priced almost exactly: ±8.77 implied vs ±8.64 realized) | B (EarningsWatcher, 28,898 reports) | Usable as context now; formal use after our own earnings-cycle observations |
| 22 | **Pre-mortem per major call + per-edition 5-line version** (independent, written, converted to named tripwires) | A for the effect as measured (~30% more failure reasons; reduced overconfidence) | Process change — Jordan's go only |

## Part 4 — KILLED by the evidence (do not implement)

| Claim | Why it died |
|-------|-------------|
| Public put/call ratio as a directional signal | A-grade refutation (Pan–Poteshman predictability lives in the non-public component) |
| Max pain as a price magnet | Arithmetic is real, the magnet claim is C-grade folklore |
| Retail GEX/gamma products for direction | Vendor series correlate −0.01 with each other; mechanism is real for vol/path, not direction |
| Extremizing our own probabilities | A theory: preconditions (many independent forecasters with private information) are exactly what we don't have |
| Isotonic recalibration at our scale | A: loses to Platt below ~1,000 points; we produce ~500/yr pooled, ~52/yr effective at 1-week |
| Bayesian model averaging for source weights | A: repeatedly loses to the simple average outside data-rich domains (+33% error in election reanalysis) |
| Picking the best past performer / best recent layer | A: fails (Aiolfi–Timmermann); performance rotates |
| Same-model self-correction as a quality control | A: does not work and can degrade (Huang, ICLR 2024); sycophancy is structural (Sharma, ICLR 2024) |
| Hit rate as the headline metric | A: improper scoring rule; rewards dishonest rounding |
| PSI as a sole drift trigger | A/B: convention thresholds, near-powerless at our sample sizes |
| Assigned devil's-advocate role-play | A: can entrench the original position (cognitive bolstering); authentic blind dissent is the working ingredient |
| ACH as bias protection | A: controlled tests with real analysts show no debiasing (still useful as an evidence ledger) |
| Satellite / card-spend alt data for NVDA | B2B revenue — relevance ~zero; institutional alt data is priced $17K–$1.5M/yr |
| Follow-the-whale public options flow | B: 12 of 13 pre-registered rules found nothing; follow-the-whale = 49.4% OOS |
| Short-term reversal as a signal | A: a liquidity-provision rent that doesn't survive at size; caution overlay at most |
| PEAD/SUE as an NVDA edge | A history, decayed ~50–70%, ≈0 for large liquid names since mid-2000s |

## Part 5 — The honest limits (what no technique fixes)

- **Breadth ≈ 1.** One stock, two editions a day. IR ≈ IC × √breadth caps what any method can deliver; realistic directional skill is 51–54%, and *proving* even 55% takes ~600 independent forecasts.
- **Readability timeline:** trustworthy distribution reads ~2–3 months; band reads ~4–6 months; directional-skill proof ~1 year. Any process promising certainty faster is measuring its own search.
- **Volatility is forecastable; direction mostly isn't.** The product is the distribution — scenarios, bands, calibrated probabilities — not the sign.
- **The estimator of a correction is noisier than the error it corrects** at our sample sizes. Fine-tuning helps only when kept deliberately too simple to overfit: few parameters, frozen between reviews, shadowed before use.

## Part 6 — Relationship to formulation v1.1

Already aligned: base-rate-first (1), duplicates count once (3), risk overlay vetoes, scenario distributions with invalidators, one-bounded-change-per-day improvement loop with probation and auto-revert (a plain-language cousin of 10 + the protocol).
Would change if adopted: headline metric becomes RPS (5); effective-N printed on the page (6); challenger becomes blind-first and different-family (9); trial registry becomes permanent and counted (10); benchmark ladder gains market-implied as the bar to beat (11); drift response keyed to Murphy components (7).
Nothing here touches the live formulation until Jordan says go, item by item or as a package.
