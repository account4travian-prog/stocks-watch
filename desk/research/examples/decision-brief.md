# Atlas decision brief

NVDA-2026-11-24-PM-002 · 1d · target 2026-11-25T16:00:00-05:00

At the hypothetical reference of $155.38, the $100.00 example account holds 0.150 NVDA shares. The investor's gain objective is $2.00 and the scenario loss budget is $5.00.
The assumed “Order canceled” outcome would cost the existing holder $6.07, above the $5.00 budget.


The largest position that meets the supplied limits is **0.123 shares**. Holding the current position breaches those limits.

Holding would require an exit of $168.88 to meet the goal. The issued distribution bounds the probability of reaching that terminal price between 0.0% and 10.0%. The issue-time up probability was 44.0%, with a central 80% band of $143.00 to $168.00.

| Choice | Shares | Cash after trade | P&L at stress | P&L at zero | Fits limits |
|---|---:|---:|---:|---:|---|
| Hold current shares | 0.150 | $76.69 | -$4.68 | -$23.31 | No |
| Cash | 0.000 | $99.98 | -$0.02 | -$0.02 | Yes |
| Largest position within budget | 0.123 | $80.88 | -$3.84 | -$19.12 | Yes |

Stress price $124.30. Entry and exit use 10 basis points per side.

## Catalyst decisions

These branch probabilities are analyst assumptions.

| Observable path | Joint probability | Terminal price | Hold P&L | Response |
|---|---:|---:|---:|---|
| Guidance confirmed | 60.0% | $162.00 | $0.97 | Check the disclosed revenue range against the base case. |
| Guidance reduced → Shipment delay with a firm new delivery date | 10.0% | $150.00 | -$0.83 | Recheck timing and cash collection against the customer's filing. |
| Guidance reduced → Order canceled | 30.0% | $115.00 | -$6.07 | Recalculate the loss budget and revise expected cash flows. |

First review at 2026-11-25T11:00:00-05:00 for Illustrative guidance update. Basis: Synthetic analyst exercise. No announcement assumed to be scheduled.

Issue source: 02-Ledgers/forecast-ledger.md, PM-002. The recorded one-day target is the November 25 regular close.
Reference source: What-if opening price equal to the archived issue close. This is an assumption, not a fill.

One hypothetical rebalance at the reference and sale at the target.
The dollar goal is measured from reference equity. Both sides incur the stated cost.
Probability bounds use the distribution known at issue. A later quote can change the odds.
The stress budget covers specified scenarios. The zero-price column shows a larger possible loss.
