# Head-to-Head Earnings Structure Test — Protocol (T-015)

**Pre-registered and frozen 2026-11-25 ~17:15 CST, before any slate print.** Approved by Jordan 2026-11-25 (options widget, this chat). Changes after this timestamp require a dated amendment appended below, never an edit to the frozen text.

## Question
Around large-cap earnings, does the market's implied move **overprice** the realized move (premium selling wins) or **underprice** it (long volatility wins), net of the desk cost model? Jordan's stated preference leans premium selling (win often, win small); this test exists so the preference is settled by scoreboard, not by feel — and so the machine earns or loses the right to be followed on evidence.

## Design — opposite sides of the same forecast
Both families anchor to the **same strikes**: the implied-move edges from the entry session's closing chain (spot × (1 ± implied move), nearest listed strikes). Direction luck cancels — neither family takes a directional view.

- **H2H-LONG (long volatility):** long strangle — buy 1× the call at the upper edge strike and 1× the put at the lower edge strike, nearest expiry after the print.
- **H2H-SHORT (premium selling):** iron condor — sell 1× the same two edge strikes, buy 1× wings further out on each side. Defined-risk only; no naked legs, ever.

## Slate (fixed at registration; from the verified Dec 1 week scan, 2026-11-25)
| Name | Print | Implied move (scan) | Expiry used | Character |
|------|-------|--------------------|-------------|-----------|
| MDB (MongoDB) | Tue Dec 1, after close | ±17.2% | Dec 4 weekly | week's largest liquid tech move |
| CRM (Salesforce) | Wed Dec 2, after close | ±11.6% | Dec 4 weekly | largest-cap liquid headliner |
| RY (Royal Bank of Canada) | Thu Dec 3, before open | ±5.3% (upper-bound read) | Dec 18 monthly (no weeklies) | calm control |

Substitutions are not permitted. If a name's chain is unusable on its entry session, that name is a recorded no-trade for both families — the slate shrinks, it does not swap.

## Sizing (per name, per family)
- Target max risk ≤ **$500** per position; hard ceiling **$750**.
- H2H-LONG: if the strangle debit exceeds $500, move both strikes one listed strike further out (cheaper, wider breakevens) and record the change. If the debit still exceeds $750, no-trade with the reason.
- H2H-SHORT: choose the listed wing spacing that keeps max risk (width − credit) ≤ $500 where one exists; otherwise the narrowest available spacing under the $750 ceiling; otherwise no-trade with the reason.
- One contract per leg. No scaling, no averaging, no mid-test additions.

## Entry
Staged by the nightly paper-desk run from the **entry session's closing chain** (option quotes freeze at the close, so an after-close print's entry chain is still pre-print): MDB pair in the Dec 1 run, CRM pair in the Dec 2 run, RY pair in the Dec 2 run (for its Dec 3 before-open print). Entries carry full quote provenance (bid/ask per leg, source, market and decision timestamps) and are labeled mark-based simulations, per the playbook's honesty rules. Fills at mid minus the desk cost model.

## Exit (mechanical)
- Both families on a name close at the **first desk run after the print**, at that session's chain mid minus exit costs. The test measures the overnight earnings move, not the drift to expiry.
- Also recorded, for comparison only: each closed position's hypothetical hold-to-expiry value, computed at its expiry run. This never changes the actual close.
- The playbook's 50%-of-max-profit early close for short premium applies if reached before the post-print run.

## Scoring (pre-registered read)
- Per name and per family: net P&L at 1×, 2×, and 3× modeled costs; realized move % (entry close → post-print close) vs the implied move % priced at entry.
- Family totals across the slate at each cost level. H2H-SHORT net > H2H-LONG net at 1× costs = **one pilot observation** for the premium-selling side; the reverse = one observation against. A split or cost-level-dependent result is recorded as exactly that.
- **Pilot discipline: N = 3 prints. No skill language, no formulation change, no sizing conclusion, no real-money implication.** Replication across future earnings weeks is required before this test can inform any decision. Results are reported in the nightly desk reports and the Sunday summary, and filed here by amendment when complete.

## Bookkeeping
- Trial registry: **T-015**. Ledger: `paper-trade-ledger.md`, under the T-015 section, entry ids **H2H-2026-12-01-MDB-L / -S**, **H2H-2026-12-02-CRM-L / -S**, **H2H-2026-12-02-RY-L / -S** (date = entry session).
- Runs inside the main $100,000 paper desk as two tracked families (H2H-LONG, H2H-SHORT), segregated from the six NVDA slots. Theoretical only, like everything on the desk.

## Amendments
(none yet)

### Amendment 1 — 2026-11-28 (Jordan-authorized): Appendix A — scoring definitions (step 25: G1, G2, G3)
Adopted by Jordan 2026-11-28 16:11 CT, as a dated appendix under this protocol's amendment rule (appended, never an edit; the "(none yet)" placeholder above is superseded by this entry). These definitions govern the scoring of this test and bind the desk runs that stage and close it.

**G1 — Effective N (counting rule).** The evidence unit is the earnings event. The study is **N = 3 events** (MDB, CRM, RY). The two families on a name are paired reads on one event, never two independent observations; no statement about this test may cite N = 6. Family conclusions aggregate the 3 per-event paired differences. Because all three events sit in one earnings week, the events are not fully independent either: effective N is reported as "3 events, one week — treat as ≤ 3."

**G2 — Benchmark comparison contract.** Primary score, per event: each family's net P&L at **1× modeled costs**, reported per family against zero (no-trade) and as the paired difference (LONG net − SHORT net). The 2× and 3× cost reads are sensitivity only. The pre-registered read in the Scoring section stands, with "one pilot observation" defined as one event-level paired observation; the aggregate read reports BOTH the summed 1× net difference across the slate AND the event majority (k of 3). If the two disagree, the result is recorded as split. Permitted conclusion language is limited to the form: "in these 3 prints, [family] finished ahead by $[sum] net at 1× costs ([k] of 3 events)." No other verdict language; the pilot discipline above (no skill language, no formulation change, no sizing conclusion, no real-money implication) is unchanged.

**G3 — Portfolio cap.** Study-wide: the planned sum of per-position max risks is **≤ $3,000** (6 × $500 target); the hard ceiling is **$4,500** (6 × $750). The staging desk run checks this sum — positions already open plus positions to be staged — before entries are recorded. If staging would exceed the hard ceiling, the excess family is recorded in the study record (`T-015-STUDY-RECORD.md`) as **excluded-for-cap**; positions are never oversized or re-struck to force a fit (the per-position sizing rules above remain the only strike-adjustment rules). Standing rule for future studies: a study's protocol states its portfolio cap before staging.
