# 05 — Adversarial Review: Against Expanding the Tracker into a Decision Tool

Seat: adversarial. Job: kill the weak versions of this expansion and fence the strong one.
Verdict up front: **the expansion as imagined — multi-name, fresher, decision-oriented — should not be built now.** Not because the idea is stupid, but because every load-bearing fact underneath it is currently at its weakest: the model has proven nothing, the options data is not decision-grade, the user's own doctrine forbids acting on unproven output, and the capacity it would consume belongs to CardPeg. What follows is the case, the fences if it happens anyway, and the smallest version that answers Jordan's actual complaint without the dangerous parts.

All numbers below are read from the project's own records (forecast ledger, paper-trade ledger, formulation v1.2) on 2026-11-27.

---

## 1. Evidence risk — the tool would manufacture confidence the record doesn't support

The formulation's entire resolved record, by its own ledger:

- **1-day horizon: raw N = 2, effective N ≈ 1.** Both resolved calls forecast the *same* session (Nov 25 close). Two editions agreeing on one draw is one observation, not two.
- **1-week horizon: N = 0. 1-month horizon: N = 0.** The horizons that matter for "choosing investments" have literally never been tested.
- **Murphy resolution = 0.0.** On the only data that exists, the model has demonstrated zero ability to distinguish up days from down days beyond the base rate. Its mean Brier (0.1616) looks better than climatology's (0.2788) on a single shared draw — the ledger itself refuses to call that skill.
- The formulation's own rules say: **no skill language before N_eff ≥ 50 per horizon.** At the current pace (roughly one effective 1-day draw per day, far fewer at longer horizons), the 1-week horizon is many months from its gate. The model is, by its own constitution, an unproven hypothesis with good bookkeeping.

The paper desk is thinner still: **exactly one closed trade, net −$314.45** — and the instructive part is *why* it lost. The direction call was right (down day, in-band). The trade still lost, because a −3.9% in-band day didn't cover the debit plus $68.45 in modeled costs. The one piece of trade-space evidence the system owns says: **being right about direction is not the same as making money on the structure.** A decision tool built on this record would be amplifying exactly the gap that trade exposed.

Where exactly does a multi-name version mislead?

- **It launders one name's tuning into apparent generality.** The layers, weights, caps, and policy-risk machinery were built around NVDA's specific situation (a governance cluster, an export-control regime, a −38.7% drawdown). Applied to MongoDB or Salesforce, the same machinery produces numbers with the same visual authority and none of the (already thin) grounding. The UI cannot tell the difference between a calibrated score and a template with numbers in it — and neither can the reader.
- **More names means more apparent N without more evidence.** Twenty tickers × daily editions generates a big ledger fast, and big ledgers *feel* like proof. But correlated names on correlated days are still few effective draws — the ledger already has to correct for this on one name (raw 2 → effective 1). A multi-name board multiplies the raw count while the effective count crawls, and every summary stat on the page would flatter the system.
- **Selection effects guarantee a highlight reel.** With many names, some will always be on a hot streak by chance. A site that surfaces "top calls" or ranks names by recent model agreement is a machine for finding the luckiest coin-flip and presenting it as the model's best idea — at the exact moment regression to the mean makes it the worst bet.
- **The current single-name state is a warning, not a launchpad.** On the one name it knows best, the system right now sits under a **SEVERE CAP (35)** with **Policy-Risk 72** — its own output is "do not trust this name." Expanding coverage while the flagship is capped doesn't diversify the risk; it exports an unresolved situation to names with even less scrutiny.

**Bottom line:** a decision tool's core promise is "this helps you choose correctly." The evidence for that promise is currently: one effective observation at the shortest horizon, zero at every other horizon, and one closed paper trade that lost money while being right. Building the tool now doesn't test the model — it *spends* credibility the model hasn't earned.

## 2. Data risk — delayed, crossed, stale quotes cannot carry decisions

The desk's options data comes from the Nasdaq delayed API. The project's own ledger documents what that feed actually delivers:

- **Crossed quotes in production records:** the Nov 30 140P printed **bid 1.79 / ask 1.78** — a crossed market — and the desk used its mid anyway (twice, in two slates). A mid computed from a crossed quote is a number about a market that does not exist.
- The desk has already had to floor half-spreads at $0 and "document it rather than invent a price" — an honest workaround that is also an admission: the feed periodically cannot price the legs the system wants to trade.
- Delayed quotes on an earnings-week name are worse than stale — they are *systematically* wrong in the direction that matters. IV crush, gap opens, and spread widening all happen in the minutes a delayed feed hasn't seen. A decision UI fed by this chain will, at the worst moments, show a straddle priced off yesterday's volatility and strikes that were the implied-move edges before the news moved them.
- **Fills that never existed.** The paper desk fills at mid minus modeled costs. Real fills at mid on wide, thin, delayed-quote chains are frequently unavailable — the RBRK rehearsal already taught the adjacent lesson on the real platform (paper ticket blocked, prices moved between build and submit). Every paper "result" the site displays inherits this optimism. In a tracker that's a caveat; in a decision tool it's the product lying about executability.

The failure mode is specific: a user reads a strike, a debit, and a breakeven off the site, opens Webull, and discovers the real chain is $0.40 wider and the "edge" was the spread. Repeat that twice and either he stops trusting the site (best case) or starts widening his limits to chase the site's numbers (worst case — paying real slippage to match a simulation).

## 3. Behavior risk — the tool fights the user's own doctrine

The owner's stated doctrines exist because he knows his own failure modes: machine-made decisions only, every panic-corruptible choice pre-committed, paper proof before real funding, real money starts at $100 and must turn $100 into $105 before more is committed. The expansion pushes against every one of them:

- **Freshness manufactures urgency.** His complaint is literally that the site is "too static and stale." But staleness is load-bearing in the current design: twice-daily editions force a decision cadence of twice a day, and the answer is usually "no change." A fresher site — live prices, moving IV, intraday scenario updates — creates the feeling that there is always a decision available *right now*. For a user whose own doctrine holds that self-execution ends in panic decisions, a tool that generates urgency is not a neutral upgrade; it is a solvent applied to his own guardrails.
- **More names = more lottery tickets.** A scanner surface ("19 earnings names this week, here are the structures") reframes speculation as homework. The T-015 head-to-head exists precisely to test one narrow question with N=3 discipline and no conclusions. A general tool invites the opposite posture: every earnings week becomes a menu, and menus get ordered from.
- **Alerts invert the relationship.** Today the system reports and Jordan decides at his pace. Push-style freshness ("band broken," "IV spiking," "new candidate") makes the tool the initiator. He has a standing rule against being handed "quick, decide now" framings — an alerting decision site is that framing, automated.
- **The beginner-execution gap is real and documented.** Jordan is a self-described complete beginner at executing options; his first live spread attempt hit two platform gates in one evening. A tool that outputs structures faster than his execution skill grows produces a specific harm: correct analysis, fumbled execution, real loss, and the loss gets attributed to the model (or to himself) rather than to the gap. His doctrine — the machine earns his following only through measured evidence — is the protection. The tool must not outrun it.

## 4. Scope and capacity risk — what dies when this gets big

- **CardPeg is the income project.** Jordan's ruling (2026-11-08): CardPeg is the serious project, "literally everything else is for fun," and if running the eBay store takes the capacity, he will gladly turn off the toys. Every hour of fleet time, cron maintenance, data-pipeline debugging, and UI polish spent making the stocks site a decision platform is an hour not spent on the store that already makes money. The stocks system already runs four nightly jobs, two ledgers, a forecast book, a website, and two paper accounts. It is not a small toy anymore; it is a second job with no revenue.
- **Multi-name multiplies every existing cost linearly and some costs worse.** Each name needs: catalyst verification, chain hygiene, edition writing, book registration, resolution, scoring, ledger upkeep. The NVDA pipeline already produces occasional defects that get caught in read-back (a mis-paired horizon row, a missing frozen distribution). At 10–20 names, those defects stop being caught — nobody reads back 40 rows a night — and the ledger quietly fills with the kind of errors the whole scoring edifice exists to prevent.
- **Maintenance is forever.** Feeds change shape, the Nasdaq API's crossed-quote quirks differ per name, exchange calendars differ (RY trades in Toronto and New York), earnings dates slip. A tracker tolerates a broken week; a decision tool with a broken feed is a hazard, and the fix-it burden lands on the same capacity pool as CardPeg.
- **The site sits on the owner's production Cloudflare account** — the same account that carries wardenlog.org services. A bigger, more public, more dynamic site is a bigger blast radius for a quota, billing, or security mistake, in service of the fun project, at risk to the serious one.

## 5. Presentation risk — it will be read as advice, by people it wasn't written for

- **A reader trading at a larger account scale on another platform.** The owner has already said the advice and paper results "may be useful" to such a reader. The moment the site presents ranked choices, scenario tables with probabilities, or structure sketches with debits and breakevens, a reader with real money reads it as *recommendations from the system the owner built* — without the owner's context, without the doctrine, without the N_eff caveats they'll never scroll to. If a named trade loses them real money, "it said paper only" will not repair it. The current NVDA page is defensible as a research journal. A "what to buy this week" page is not.
- **The site is publicly reachable.** stocks.wardenlog.org is a live public URL on his production domain. Anything on it can be screenshotted, shared, and read by strangers as published financial advice — with probabilities attached, which reads as *more* authoritative, not less. Disclaimers do not undo the headline a screenshot carries. The more the site looks like a polished decision product, the more it inherits the obligations and exposure of one, with none of the licensing, compliance, or track record that real advice products are required to have.
- **Precision theater.** "P(up) 57%, EV +1.4%, breakeven $152.40" looks like knowledge. At N_eff ≈ 1 it is arithmetic performed on judgment calls. On one name, in a journal the owner reads with full context, that's tolerable. As a multi-name product, the formatting itself becomes the misleading claim.

---

## Guardrails — if it happens anyway

These are not suggestions. Each one exists because of a named failure above. A version of the expansion that won't accept them shouldn't be built.

### What the site must never claim or do

1. **Never use skill language the formulation itself forbids.** No "accuracy," "track record," "proven," "edge," or win-rate framing for any name or horizon until that name/horizon clears the same gates the formulation already set (no skill language before N_eff ≥ 50; no calibration claims before N_eff ≥ 100). The site's wording is bound by the formulation's constitution, per name, per horizon — not globally.
2. **Never present a ranked "best choice" across names.** No leaderboard, no "top pick," no cross-name EV ranking until cross-name evidence exists — which, per gate 1, it cannot for a long time. Ranking is the single most advice-shaped and least evidence-supported feature possible.
3. **Never show a trade structure without its evidence state attached** — resolved N for that name, the quote timestamp, and the cost model — in the same visual block, not a footnote.
4. **Never alert, push, or badge in real time.** The edition cadence (twice daily) is the maximum frequency. No "act now" language anywhere, ever.
5. **Never connect to, pre-fill, or deep-link into a real brokerage action.** The site's last step is always Jordan opening his own app and making his own decision. No order tickets, no "execute" affordances, no Webull hand-off.
6. **Never let paper results render in a visual language that resembles account performance** (no equity-curve-as-hero, no green P&L totals without the closed-trade count and net-of-cost figure in the same block). One closed trade at −$314.45 is the current honest summary and must stay that easy to find.
7. **Never silently refresh.** If a number on the page is older than its stated cadence, it must look older (see staleness rules). A page that always looks fresh is lying by design.

### Evidence gates before any feature touches real-money decisions

- **Gate A — per-name probation.** A new name enters as *watch-only* (prices, calendar, news) and earns a forecast ledger only after its data pipeline (chain hygiene, calendar, corporate actions) has run clean for a full earnings cycle. It earns *paper structures* only after its own forecast book exists with frozen distributions from day one — no PM-002-style missing distributions, ever, on new names.
- **Gate B — structure sketches stay paper until the family proves out.** Any options structure shown for a name is paper-desk-only until that structure family reaches the playbook's own bar (~30 closed trades per family) at 1× costs without the cost model being the difference between profit and loss. T-015 is the template: pre-registered, segregated, N-labeled, no conclusions.
- **Gate C — the real-money line does not move.** Nothing on the site may speak to Jordan's real accounts until his existing funding doctrine is satisfied by the existing process: paper proof → $100 real phase → $100→$105 evidence. The site expansion does not create a shortcut around the doctrine, and no feature may be justified by "the real account could do this" while he is cash Level 2, single-leg only, with spreads platform-blocked below margin + $2,000.
- **Gate D — triple-vet applies to features, not just parameters.** Any feature that changes what a reader might *do* (new signal, new ranking, new structure type, new alert) goes through the standing triple-vet gate and the challenger seat before it ships, same as a formulation change. UI changes are model changes when they change decisions.
- **Gate E — capacity budget, stated in advance.** The expansion gets a fixed slice of fleet capacity, named before build, and CardPeg work preempts it automatically. If the budget is exceeded two weeks running, the expansion freezes where it is — no "just one more fix" creep.

### Staleness labeling rules

1. Every price, chain, IV figure, and scenario on the page carries a visible **"as of" timestamp in CT** and its source. No timestamp, no number.
2. Options data is labeled **DELAYED** wherever it appears, with the delay stated. Any leg whose quote is crossed, locked, zero-bid, or older than the session's last trade is flagged on the leg itself, and any structure containing a flagged leg is marked **not priceable — simulation only**.
3. Scenario tables carry the **edition time and the target close**; after the target close passes without a resolution being appended, the table is visually retired (struck or badged RESOLVED/PENDING), never left standing as if live.
4. If a feed fails or a run is missed, the page must say so in the slot where the data would be ("chain unavailable since 22:15 CT — showing last good data from Nov 25 close"), in the same size as the data it replaces. Silence is the worst failure a control can have; a stale page that looks live is that failure at scale.
5. Paper marks older than one session are badged **STALE MARK** wherever the equity figure appears.

### Kill criteria for the whole expansion

Any one of these ends it — revert to the NVDA journal, keep the ledgers, no salvage project:

1. **Doctrine breach:** Jordan makes a real-money trade whose primary source was a site feature that hadn't cleared its evidence gate — once is enough; the tool proved it can route around his guardrails.
2. **Evidence stall:** after two full earnings cycles of multi-name operation, no name beyond NVDA has reached even N = 20 resolved on any horizon with frozen distributions — the expansion is generating content, not evidence.
3. **Data incident:** a crossed/stale quote from the site is acted on (by Jordan or anyone he shared it with) as if live, and loses money or nearly does.
4. **Capacity breach:** the expansion's maintenance visibly displaces CardPeg work — a store task slips because the stocks pipeline broke — twice.
5. **Advice escape:** the site is shared or screenshotted outside Jordan's control *as advice* (e.g., a friend acts on it), regardless of outcome. The presentation risk has then already happened; the response is to shrink the surface, not to add disclaimers.
6. **Ledger integrity failure:** a read-back or audit finds mis-paired rows, edited entries, or missing frozen distributions in the multi-name books — the scoring record is the only thing that makes any of this more than astrology, and if it can't be kept clean at scale, scale stops.

---

## The smallest version that answers the complaint

Jordan's actual words: the site is "too static and stale" and "doesn't help us choose." Strip the dangerous readings and two legitimate needs remain: (a) when he looks at the page, he should be able to trust that what he sees is current *as of a stated time*, and see at a glance what changed since he last looked; (b) the "choosing" he actually has in front of him right now is narrow and already defined — a fixed earnings calendar (the Dec 1 week slate), one live head-to-head test (T-015), and his own $100-scale doctrine. He does not need a general-purpose chooser. He needs the existing work to stop looking frozen.

**Minimum viable version — "the living journal":**

1. **Freshness made visible, not faster.** Keep the twice-daily edition cadence (it matches the decision doctrine). Add to the existing page: per-block "as of" timestamps, a "what changed since the last edition" strip (price delta, Policy-Risk delta, scenario delta, new filings/news counted once), and the staleness badges from the rules above. The page stops *feeling* stale because it now honestly shows its own pulse — without manufacturing intraday urgency.
2. **A watchlist page, not a scanner.** A fixed, small list — the names already in the workflow (the T-015 slate: MDB, CRM, RY; the Dec 1 catalyst scan names Jordan has already seen) — each with: price + as-of, next earnings date, implied move from the delayed chain *labeled delayed*, and a link to its paper status. No scores, no ranks, no scenario tables for names without a forecast book. This is a calendar with prices — it helps him *prepare*, it does not pretend to *choose*.
3. **T-015 gets a proper home.** The head-to-head test is the one genuinely decision-shaped thing already authorized: pre-registered, paper, N=3, no conclusions. Give it a clean section that fills in as the Dec 1–4 runs land (entries, closes, 1×/2×/3× cost table, realized vs implied). That is the honest form of "helping choose between long vol and premium selling": one fenced experiment, visibly fenced.
4. **A decisions page that is a mirror, not a menu.** One page that restates, per account he actually has: what the doctrine currently permits (Webull cash Level 2 single-leg; the $100 path = Account B's rules), what the paper desks have actually proven (closed trades: 1, net −$314.45; families below proof bar), and what observable event would change the stance (cap lifts, N gates reached, $100→$105 shown). "Help choosing" at his current evidence level *is* mostly the disciplined answer "not yet, and here's the meter" — presented well, that page is the product.
5. **Nothing else.** No new names beyond the existing slate without Gate A. No rankings, no alerts, no live data, no structure generator. Total build: presentation work on data the system already produces, plus one watchlist block fed by the existing scans.

This version answers "static and stale" with honest freshness, answers "doesn't help choose" with the fenced experiment and the doctrine mirror, costs a fraction of the expansion's capacity, keeps CardPeg first, and — critically — it can *grow* into the bigger tool later if and only if the evidence gates are met, because every guardrail above is already built into its shape. The dangerous version and the safe version differ mainly in timing: the safe one lets the record earn the features. The record, today, has earned a better journal. It has not earned a chooser.

— Adversarial seat, 2026-11-27
