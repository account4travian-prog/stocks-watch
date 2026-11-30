# Paper-Trade Desk — Playbook (v1.0, adopted 2026-11-24 on Jordan's instruction)

Purpose: every day the desk places a **variety of theoretical trades** — stock, options, spreads, volatility structures — derived from the formulation's current edition, so the formulation is tested in trade space, not just forecast space. Results feed the improvement loop as a second lens: a strategy family that keeps losing is evidence about the formulation layer behind it (e.g., strangle losses while bands verify = tails overpriced in our table, a magnitude-class signal). **Theoretical only. No broker, no real orders, ever.** This is a measurement instrument for the formulation, not investment advice.

## Account
- Paper account: **$100,000** starting equity (2026-11-24). No leverage beyond defined-risk structures; no naked short options; no margin interest modeled (defined-risk only).
- Equity = $100,000 + realized P&L + unrealized marks − all modeled costs. Marked once daily at the close by the desk run.

## Data & fills (honesty rules)
- Options chain: Nasdaq delayed quotes API (api.nasdaq.com option-chain), snapshot at the desk run. Delayed data, labeled as such. If the feed fails, the desk prices nothing that day and reports the failure — no invented chain.
- Fills at the **mid** of the quoted bid/ask at snapshot time. Stock fills at the edition's close price.
- **Cost model (charged on every trade, entry and exit):** per option leg per contract: half the quoted spread + $0.65 fee. Stock: half the quoted spread (≈$0.02/sh) + 0.02% impact. The improvement loop's weekly summary also reports results at 2× and 3× modeled costs — a family that only wins at 1× costs is not a win.
- Marks: options at mid of the fresh chain; at expiry, intrinsic value vs the close. Stock at the close.

## The daily slate (one standing benchmark and six decision slots)
Slots are filled from the **latest edition's** state (scenario table, EV, bands, risk cap). A slot that cannot be filled under its rule is recorded as a **no-trade with the reason** — a respected no-trade is data, not a gap.

1. **Benchmark (BH):** long 100 shares, opened once, held as the perpetual control. Every options family is judged against what simply holding the stock did over the same window.
2. **Directional (DIR):** the highest-EV defined-risk structure under **our** scenario distribution for the 1-week horizon — a vertical spread (or single long option when the spread's reward/risk is worse), direction from the sign of EV, strikes from our band/scenario table. Max risk ≤ 1% of paper equity.
3. **Implied twin (TWIN):** the same structure family as DIR, but strikes chosen from the **market-implied** distribution (ATM-centered). DIR vs TWIN over the same window is the benchmark duel expressed as trades: it isolates whether *our distribution* adds anything over the market's.
4. **Volatility (VOL):** compares our 80% band width with the implied move. Our band wider (tails cheap per our view) → long strangle/straddle; our band narrower → iron condor (defined-risk only). Debit or max risk ≤ 0.75% of equity.
5. **Hedge (HEDGE):** when the risk overlay is MODERATE or SEVERE, buy protective puts against the benchmark holding (1 contract per 100 shares, expiry matched to the 1-week horizon); premium and payoff tracked as their own family so the cost of the overlay's caution is measured, not assumed. When the overlay is clear, this slot rests.
6. **One-day (D1):** a small directional option on the 1-day call (nearest expiry), max risk ≤ 0.5% of equity. Fast feedback for the 1-day horizon.
7. **Income (INC):** cash-secured put or covered call at a level the formulation favors — **only when the risk overlay is below MODERATE**. Under a SEVERE cap this slot is a recorded no-trade: the desk does not sell premium into the exact tail the overlay is warning about.

## Exit rules (mechanical, pre-registered)
- Options structures: hold to expiry, **except** short-premium structures (condor, cash-secured put) close at 50% of max profit, and any defined-risk structure closes early if it reaches 80% of max gain with ≤1 day left (lock it, don't gamble the last day).
- No stop-losses on defined-risk long structures — max loss is the debit, known at entry; stopping out would corrupt the measurement.
- BH has no exit rule (control). HEDGE expires with its horizon.
- Every close records: exit price, realized P&L gross, costs, net, and which scenario bucket the outcome landed in.

## Scoring & the loop
- Per family: trades closed, win rate, net P&L (1× costs), expectancy per trade, max drawdown contribution. Reported with the same honesty rules as forecasts: no skill language before ~30 closed trades per family; overlapping windows noted (effective N < raw N).
- The improvement loop reads the desk's results nightly as **secondary evidence**: trade outcomes can support or challenge an error-class diagnosis, but a trade result alone never earns a formulation weight change — forecast scores (RPS/Brier/bands) remain primary. A family losing in a way that contradicts its forecast scores is a flagged puzzle, not an automatic tweak.
- Desk changes (new structures, size rules) follow the same triple-vet gate as formulation changes and get trial numbers.

## Account B — the $100 account (added 2026-11-24, Jordan's instruction)
A second, separate paper account starting at **$100**, run the way small-money retail brokerage apps actually work: **fractional shares** (to 4 decimal places, $1 minimum), no options spreads (a single contract only, and only when it fits), no margin, no fractional shorting (retail apps don't offer it). Same formulation, same editions — the question this account answers is different: *what can the model's view even become at $100, and what does the small-account version cost in expression quality?*

Rules:
- **Bench:** a fractional long position, bought once and held as the control — what a typical small-account user does with a dip. No churn.
- **Form:** the formulation's expression, if one fits: a **single** long option contract whose full cost (premium + modeled costs) is ≤ 70% of current equity. Spreads, short premium, and multi-leg structures are out — they don't fit at this scale, and recording that fact is part of the measurement. If nothing fits, the slot is a recorded no-trade and the money stays in cash.
- **Cash is a position.** With a negative-EV edition and a SEVERE cap, unspent cash is the model being honest at small scale, not a failure to trade.
- Costs: fractional stock ≈ $0 (no commission; spread cost on fractions of a share rounds to a cent or less — recorded as $0.00 with this note). Options use the same cost model as the main desk.
- **Amendment 2026-11-29 (check_form.py location):** the live check_form.py is `hidden_files/desk-tools/research/check_form.py` — run it from that directory (the desk cron body already uses that path). The original "run from this directory" wording below is superseded; no rule in this playbook changes.
- Before recording a new Form contract, run `python check_form.py --equity E --cash C --bid B --ask A` from this directory with the pre-entry account balances and observed per-share quotes. Record the quote timestamp and source, the all-in debit, the equity limit, and the eligibility result. For a standard 100-share contract, paying the mid plus half the spread and the fee costs exactly `100 × ask + $0.65`. Exit code 0 means the purchase fits both limits, 1 means no trade, and 2 means invalid inputs. This check covers the size of one otherwise eligible standard contract.
- Marked daily with the main desk; reported on the same page card, in its own section, and read by the improvement loop as the small-account lens: feasibility of expression, and how far the crude single-contract version lands from the main desk's cleaner structures.

## Ledger
`hidden_files/paper-trade-ledger.md` — immutable entries, same discipline as the forecast ledger: entries are appended, resolutions appended under them, never edited. Account B entries carry PB- ids in their own section of the same file.

## Head-to-head earnings structure test (T-015, added 2026-11-25, Jordan-approved)
A bounded experiment run inside the main desk, outside the six NVDA slots: on three Dec 1 week earnings names (MDB, CRM, RY), two families take opposite sides of the **same** implied distribution at the same anchor strikes — **H2H-LONG** (long strangle at the implied-move edges) vs **H2H-SHORT** (iron condor selling those edges, defined-risk only). Direction luck cancels by design; the test measures whether realized earnings moves beat or fall short of what the market priced, net of the desk cost model at 1×/2×/3×. Entries stage from the print-eve closing chain; both families close at the first desk run after the print. Full frozen protocol: `hidden_files/head-to-head-earnings-test.md`. **Pilot discipline: N = 3 prints — no skill language, no formulation change, no real-money implication; replication across future earnings weeks is required before this test informs anything.** This test does not relax the Income slot's rule: the desk still sells no premium on NVDA while the overlay is MODERATE or SEVERE; H2H-SHORT is a segregated measurement family, not a strategy adoption.
