# Atlas investment desk

Atlas can answer three different questions about the same investment. What range of outcomes does the forecast support? Which actions fit this investor's account if a catalyst breaks either way? What growth does the market price already assume? The desk gives Atlas calculations it can reproduce and the website a dated record of its research performance.

Run these commands from the project root with Python 3.10+ and NumPy 1.24+ (`python -m pip install numpy` in the intended environment). The bundled ten-year snapshot supports offline use. None of the commands places an order.

## Plan from the incumbent forecast

```powershell
python 04-Research/atlas_desk.py plan-edition 04-Research/examples/pm-002-planning.json 1d 04-Research/examples/retail-case.json --tree 04-Research/examples/event-tree.json
python 04-Research/atlas_desk.py valuation 04-Research/examples/valuation-case.json
```

Add `--format markdown` to `plan-edition` or `brief` for a readable adviser memo. The default JSON output retains the underlying calculations. [Worked decision brief](examples/decision-brief.md) · [Market research brief](examples/market-brief.md)

The first example uses the actual PM-002 one-day 44% up call and $143–$168 central band. Its $100 balance, 0.150 shares, $155.38 opening reference, trading costs and event tree are hypothetical. Under the supplied $5 loss budget and $2 gain objective:

| Decision | What the calculation says |
|---|---|
| Hold 0.150 shares | A $168.88 exit is needed to gain $2 net, above the issue-time 90th percentile. The issued distribution puts the chance of crossing that price at no more than 10%. A later market quote warrants a fresh view. |
| Consider a 20% stock decline | The holding loses $4.68 including modeled exit cost. That fits the stated scenario budget. A decline to zero would lose $23.31. |
| Add the synthetic cancellation branch with a $115 terminal price | Holding loses $6.07 on that branch. The largest position still fitting the $5 budget is 0.123 shares, implying a reduction of 0.027 shares. Its loss on that branch is $4.99. The budget covers the declared scenarios only. |

In the example, the “guidance reduced” branch has probability 40%, and cancellation conditional on reduced guidance is 75%. Their joint weight is 30%. Every branch records a condition, source or explicit hypothetical assumption, review time and response. Sources supplied by an analyst still need verification. The event tree's subjective weights do not revise the incumbent forecast.

Use a complete registered edition for a new decision. The special historical form supports old entries missing their bucket probabilities. The planner bounds the chance of reaching the goal using the supplied probabilities and quantiles at that threshold. The account file sets permission to add exposure and the maximum stock percentage after Atlas reviews the existing risk overlay. The fraction model uses $1 minimum orders and 0.001-share lots. Cash is assumed to earn zero over the decision window.

The valuation command takes annual free cash flow **to the firm** in USD millions, net non-operating assets after senior claims, diluted shares in millions, price, growth assumptions and cost of capital. It solves for the constant growth rate that reconciles the price and shows valuation sensitivity to a one-point discount-rate change. In the synthetic flat-cash-flow example, $100 million annual FCFF at a 10% cost of capital, $50 million net debt and ten million shares imply $95 per share. For company use, source the inputs from dated filings and reconcile reinvestment, dilution and excess cash. Positive starting FCFF and stable growth below the discount rate are required. [Damodaran's firm valuation framework](https://pages.stern.nyu.edu/adamodar/pdfiles/eqnotes/dcfval.pdf)

## Forecast the market, sector and stock together

```powershell
python 04-Research/atlas_desk.py brief --equity 100 --positions 0 0 25 --target-gain 2 --risk-pct 5
python 04-Research/atlas_desk.py replay
```

Positions are **dollars** in SPY, SOXX and NVDA respectively. The rest is cash. The brief returns probabilities, five ordered buckets and an 80% price band for each asset at 1, 5 and 21 sessions. It estimates how NVDA behaved in joint scenarios where the broad market fell or semiconductors lagged. The six paper alternatives report expected net dollars, worst-decile average, the probability of a requested gain, and losses under named shocks. Change the illustrative stress with `--stress-file` containing a JSON object such as `{"chip demand shock":[-0.04,-0.12,-0.20]}`. Shock values are simple fractional returns in the same asset order. The research ranking is calculated on continuous target weights. The replay separately models executable lot sizes, minimums, fees and available cash.

T-013 keeps the historical market, sector and stock moves together. It adjusts their scale for volatility and gives more probability to historical starts with matching SPY and NVDA trend signs. Historical paths enter the sample only after their outcomes are known. The external research supports testing volatility updating and trend conditioning. It does not validate this configuration for NVDA. [Hull and White on volatility updating](https://smartquant.com/references/VaR/var32.pdf) · [Moskowitz, Ooi and Pedersen on time-series momentum](https://fairmodel.econ.yale.edu/ec439/mosk.pdf)

## First registered historical replay

The frozen vendor extract contains 2,513 common sessions through November 24, 2026. The retrospective test window covers November 20, 2024 through November 24, 2026. NVDA was selected in advance by the project. Today's vendor histories can include subsequent corrections and corporate-action adjustments. This creates a different evidence standard from forecasts recorded contemporaneously.

| NVDA horizon | Matured windows | Non-overlapping | Baseline RPS | Challenger RPS | Baseline Brier | Challenger Brier |
|---|---:|---:|---:|---:|---:|---:|
| 1 session | 503 | 503 | 0.09041 | 0.08934 | 0.25100 | 0.25155 |
| 5 sessions, primary | 499 | 100 | 0.18186 | 0.18031 | 0.25097 | 0.25263 |
| 21 sessions | 483 | 23 | 0.23780 | 0.23395 | 0.26857 | 0.26766 |

Lower scores are better. The five-session relative RPS gain was **0.85%** against a 2% research floor. A circular 21-session block bootstrap gave an approximate 95% interval of −0.00168 to +0.00514 for the absolute paired gain. Directional probability scoring worsened on the primary horizon. The historical baseline uses the same 504 matured paths without rescaling or conditional weighting. No archived point-in-time incumbent or market-implied distribution series exists for this comparison.

| $100 paper account | End at 0.10% per side | Max drawdown | End at 0.30% per side |
|---|---:|---:|---:|
| Atlas experimental rule | $106.08 | 10.36% | $107.59 |
| Hold SPY | $122.85 | 19.91% | $122.65 |
| Fixed 50% SPY / cash, rebalanced every five sessions | $111.36 | 10.36% | $111.26 |
| Hold NVDA | $96.26 | 42.79% | $96.07 |
| Cash | $100.00 | 0.00% | $100.00 |

The 100 five-session holding periods ran from the November 21, 2024 open to the November 20, 2026 open. The final partial period was excluded. Differences in timing can materially change results. At 0.10% per side the rule picked half SPY 95 times and cash five times. Its lower drawdown than full SPY reflects substantially lower exposure. The fixed half-SPY diagnostic, added after reviewing the allocation mix, earned more at the same measured drawdown. A strict 5% stress budget also rules out entering a 25% NVDA position from cash when the named NVDA shock alone is 20% and trading has a cost. Higher assumed costs changed which trades the rule selected, accounting for the non-monotone Atlas result. Both original research criteria were missed.

Equity is marked at opens and closes, including the final open. Intraday drawdown can be greater. Execution uses modeled regular-open prices with a $1 minimum, 0.001-share lots, a proportional spread/cost allowance, and synthetic dividend reinvestment from the vendor adjustment ratio. Historical split-adjusted prices approximate the lots a retail account could hold at the time. Cash interest, tax, subscriptions and broker-specific fill differences are excluded. The [full results](../05-Website-stocks.wardenlog.org/src/research.json) include snapshot identity, modeled costs, exposure, performance at both cost levels and all three assets' forecast scores.

## Operate and compare

1. Refresh after a completed exchange session with `python 04-Research/atlas_desk.py refresh --through YYYY-MM-DD --out dated-market.json`. All three feeds must end on the requested date and have matching sessions over the common history. Use a new dated filename. Run subsequent commands with `--snapshot dated-market.json` **before** the subcommand.
2. For an exploratory prospective comparison, capture the snapshot after the issue spot and before the incumbent edition is issued. Register the matching shadow forecast using `python 04-Research/atlas_desk.py --snapshot dated-market.json pair edition.json --shadow-db research.sqlite`. The desk derives each session count from its checked-in 2026–2027 regular equity close calendar, checks the most recent completed close and rejects off-calendar targets. From the November 24 close to the December 1 close there are four trading sessions. November 27 ends at 1 p.m. Eastern. Supply a reviewed replacement with `--calendar` before the subcommand for schedule changes or later years. [Nasdaq trading schedule](https://www.nasdaq.com/market-activity/stock-market-holiday-schedule) · [Exchange holidays and hours](https://www.nyse.com/trade/hours-calendars)
3. Resolve the official book normally. Run `python 04-Research/atlas_desk.py compare watch.sqlite research.sqlite` for paired scores on the same outcomes, missed pairs and pending closes. The publisher rejects a shadow book used as its official source. These two trials remain exploratory pending the existing review process.
4. The website build includes the dated historical research card from `src/research.json`. The file is the JSON output of `replay`; regenerate with the intended snapshot and evaluation end, save as UTF-8, then run `python 05-Website-stocks.wardenlog.org/build.py`. The research card is separate from the incumbent forecast. Atlas and Cloudflare require installation/deployment to use the local changes.
5. Run `python -B -m unittest discover -s 04-Research -v`, the website's Python tests and its Node/Chromium tests. A future-data mutation test changes every bar after a forecast origin and verifies identical forecasts and decisions.
