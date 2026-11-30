# Site Evolution Path — from NVDA tracker to decision support

Fleet synthesis, 2026-11-27. Five seats (audit, data, design, architecture, adversarial);
full reports in `hidden_files/site-evolution/01–05`. This document is the decision
record; building starts only on Jordan's go, phase by phase.

Amendment note 2026-11-28: this document was amended under Jordan's
2026-11-28 order to execute Sol 6.2's review (`hidden_files/site-evolution/SOL-REVIEW.md`)
in Sol's sequence. Dated amendment notes mark every place a prior claim was
changed; prior wording is kept as dated history where the instruction required
it, not silently deleted.

Amendment note 2026-11-29: on Jordan's order, the approved short list
(MDB, CRM, MRVL, SNOW, AVGO) was added to stocks.wardenlog.org as a
watchlist view with backend refresh through the existing ingest pipeline.
Terms: journal-only probation — the page shows price, day change, next
earnings date, and delayed implied move with freshness badges; NO scores,
P(up), bands, or calls for these names; alphabetical order only. This pulls
the roadmap's R2 name-expansion forward as *site presence only* — probation
terms and evidence gates are unchanged, and no name earns calls until it
clears the same gates as NVDA.

## Diagnosis (measured, not impressionistic)

Diagnosis as of the 2026-11-27 audit. Superseded in part by the 1A/1B build (2026-11-28) and the watchlist build (2026-11-29): data now refreshes hourly via ingest in the market window, and five probation names are served. Kept as the historical record of why the build was ordered.

- **Single symbol is hard-coded at every layer**: the chart fetcher refuses non-NVDA
  symbols, the publish endpoint regex-rejects non-NVDA forecast IDs, the seed state is
  an NVDA snapshot. There are no routes, parameters, or inputs for anything else.
- **Staleness is worse than it looks**: at audit time (Fri Nov 27, 19:35 CT) every chart
  series ends **Tue Nov 24** — two sessions behind at the Fri Nov 27 audit.
  Amendment 2026-11-28 — factual correction per Sol §2: the original text said
  "three sessions behind"; Nov 26 was a market holiday, so the two sessions
  after Nov 24 are Nov 25 and Nov 27. The tape, the "Chip complex" card,
  and the expected-move card are **byte-identical to the Nov 24 launch-day seed** and have
  never been republished. The snapshot carries a tsLabel; the other blocks carry none,
  so fresh and old numbers otherwise look the same.
  Amendment 2026-11-28 — factual correction per Sol §2: the original text said
  "Nothing on the page carries an as-of label"; that absolute claim was wrong.
  The staleness finding itself stands.
- **Data moves only when an agent publishes** (07:00 / 22:00 / 22:15 / 22:35 CT). The
  browser re-fetches every 5 minutes and gets identical bytes. The Worker calls no
  market API at request time.
- **The choosing machinery exists but is invisible**: catalyst scans already find
  candidates (19 names for Dec 1 week) — as markdown files, producing no plans and
  never scored. The site answers "what might NVDA do?" and nowhere answers "what
  should I do, in what, at what size, and what would change that?"

## Governing principle: software-first (Jordan, adopted 2026-11-27)

Modeled on the CardPeg/CardAssistant approach: deterministic software owns
everything mechanical; the agent fills in only where software falls short.
Amendment 2026-11-28 — boundary correction per Sol §1: gates contain mechanical errors, not unsupported judgment.
The original wording — "agent mistakes are contained by mechanical gates — never
by the agent's care" — was too broad. A probability vector can sum correctly,
match its registered book entry, and still be an unsupported judgment.
Registration proves a forecast was frozen; it does not prove its evidence
justified its probabilities.

### Boundary (amended 2026-11-28 per Sol §1): software owns identity, time, arithmetic, state transitions, evidence references, and enforcement

- **Software owns identity, time, arithmetic, state transitions, evidence references, and enforcement.**
  Where a Bayesian update or scoring transformation has a specified formula,
  software executes it. Security-to-filer identity uses a maintained mapping
  and explicit mismatch handling; the agent investigates ambiguous cases
  rather than routinely deciding identity by inspection.
- **The agent proposes interpretations and uncertain inputs.** It supplies
  cited evidence, the proposed adjustment, its rationale, and what remains
  unknown. Deterministic code applies declared transformations and records
  formulation version + input packet.
- **An exception is a HOLD, not permission to improvise a price.** An agent
  may explain or classify a crossed quote; it cannot make that quote valid.
  Resolution = replacement evidence, a rule-prescribed fallback, or an
  explicitly unpriceable result.

**Software owns:**
- *Retrieval services* — quotes, chains, earnings calendar, fundamentals, filings
  lists: scheduled Python services writing to the data store with freshness
  budgets and health checks. Data moves whether or not an agent is awake.
- *Computation* — marks, equity, cost model, implied moves, base rates, sizing and
  feasibility checks, and all forecast scoring (much already exists in desk-tools;
  it becomes the thing that actually runs).
- *The paper desk* — the playbook is already mechanical (slots, cost model, exit
  rules); a script runs it end to end.
- *Validation and publishing* — editions are assembled from a software-built
  packet and publish only after a validator passes: probabilities sum to 100,
  bands ordered, every ledger row's probability paired with its own horizon,
  book registration confirmed. (Both site defects this week — the PM-002 row
  pairing and the read-back fix — were hand-assembled-payload errors. This gate
  kills that class mechanically.)

**The agent owns:**
- *News judgment* — collapsing syndicated copy chains to one source, verifying a
  filer is really NVIDIA on EDGAR, half-weight calls on unverified reports.
  Software gathers and dedupes a digest; what it means stays the agent's.
- *Formulation scoring* — Bayesian updates, regime calls, Policy-Risk moves on
  primary documents, scenario construction — from a complete packet, so the
  agent's whole turn is judgment, not fetching. Under the amended boundary
  above, the agent proposes these as cited inputs; deterministic code applies
  the declared transformation and records the version and packet.
- *The exception queue* — crossed quotes, source conflicts, missing chains,
  weird days: software flags and holds; the agent dispositions within the
  HOLD rule above (the CardAssistant supervisor split).
- *Change proposals* — improvement-loop classifications still pass the
  triple-vet and challenger gates, on software-supplied scored evidence.

## The binding constraint: options data

Quotes, earnings calendar, and fundamentals across ~25 names: the scriptable
stack today is Yahoo bars + Nasdaq APIs. Amendment 2026-11-28 — Finnhub correction per Sol §2: Finnhub is a proposed integration, not an established dependency.
The original $0-stack sentence claimed Finnhub free was part of a stack
"all probed live" as a scriptable dependency; that claim is withdrawn. There
is no Finnhub key on the VM (see the note below, which stands), so Finnhub
was not probed live as a scriptable dependency. Options are the gap:

- The Nasdaq chain the desk uses returns only the **nearest 1–2 expiry groups**
  (RBRK's Dec 4 expiry is not even reachable in one call), bid/ask/volume/OI but
  **no IV and no Greeks**, with crossed/stale rows on illiquid strikes.
- CBOE's free delayed chain (full IV + Greeks, all expiries) is **403-blocked from
  the VM**; it reportedly works from residential IPs. One fetch test from Jordan's
  PC decides whether it's usable at all.
- Real fixes, if wanted: **Tradier Lite ($0)** — real-time chains with Greeks via a
  free brokerage-account API (sandbox is 15-min delayed, so we can build and test
  before any account decision); **MarketData.app Starter ($12/mo billed annually)**
  — 15-min-delayed full chains with IV + Greeks; Massive/Polygon Options Starter
  ($29/mo) as the robust-vendor alternative. Amendment 2026-11-28 — latency correction per Sol §2: latency is a property of the selected feed and entitlement, and every feed is labeled with its own delay class.
  The original sentence "Every in-budget options source is delayed" is
  replaced: Tradier claims real-time on its live API per the data report; the
  others in budget are delayed. OI is an end-of-day number everywhere.

Note: there is **no Finnhub API key on the VM** — edition "Finnhub" numbers arrive
via agent search tooling and can't be scripted. The scriptable stack today is Yahoo
bars + Nasdaq APIs; a free Finnhub key is a small optional upgrade later.

## The path (restructured 2026-11-28 to Sol's sequence, §8)

Amendment 2026-11-28 — path restructure per Sol §8: Release 1A -> Release 1B -> Release 2 -> Release 3 (gated).
The original Phase 1 / Phase 2 / Phase 3 structure is replaced by the sequence
below. Still-valid substance from the old phases is carried into the release
it belongs to. Each release is independently shippable and reversible, needs
its own estimate after its contract is written, and carries the evidence
gate stated under it (from Sol §8).

### Release 1A — honest current journal

Build: correct timestamps, data-through labels, pending-resolution states, and
stale/unavailable behavior; automate the existing chart/tape/peers refresh;
show the existing desk record and T-015 without expanding its protocol.
Keep NVDA home.

Carried over from the old Phase 1:
- **Freshness on the page**: as-of timestamp and stale badge on every number;
  chart datasets refreshed nightly by service, not at deploy time (kills the
  Nov 24 freeze); the tape, peers, and snapshot stop being launch-day seed.
  Each forecast shows its frozen reference price, issue time, target close,
  and pending/resolved state beside the latest market observation, so current
  quotes do not visually update an old thesis.
- A **watchlist strip**: only names already in the workflow (T-015 slate, Dec 1
  scan names) — price, earnings date, delayed-labeled implied move. No scores,
  no ranks.
- A **decisions mirror**: what the doctrine currently permits, what the paper
  desks have actually proven (1 closed trade, −$314.45), and what observable
  event would change the stance — computed from the records, never typed by hand.
- T-015 gets a proper results section as it resolves Dec 1–4.

**Evidence gate before the next release (Sol §8):** Seed values cannot
masquerade as current. A missed run, closed market, repeated old payload, and
upstream failure render correctly. Existing publishing and historical records
remain intact.

### Release 1B — bounded operating migration (separate decision + acceptance contract)

Build: one canonical packet and projection path, enforced validation, retained
snapshots, and software execution of the current desk rules. Add retrieval
categories only when required by this slice. This release is a separate
decision with an explicit acceptance contract — it is not approved by a
Release 1A go.

Carried over from the old Phase 1:
- **Edition packet builder**: each AM/PM run starts from a software-assembled
  packet (prices, chains, calendar, filings, base rates, open forecasts) — the
  agent scores and writes judgment only.
- **Mechanical validator + publish gate**: no edition or desk payload publishes
  unless it passes (probability sums, band ordering, row/horizon pairing, book
  registration, as-of stamps present). Failures hold the publish and file an
  exception for the agent.
- **Software-run paper desk**: the nightly desk (marks, cost model, slot rules,
  exits, ledger append, publish) executes as code; crossed/stale quotes and rule
  edge cases route to the agent's exception queue as HOLDs instead of being
  improvised.
- **Data services**: scheduled Python services for the retrieval categories
  this slice requires, writing through a separate authenticated ingest route
  into the Durable Object, each with a freshness budget and a health check
  based on whether the source is sufficiently current for that datum's
  expected release or trading schedule — not on whether "the world changed."
- The four nightly agent runs shrink to judgment + exceptions; their cron
  bodies are rewritten (via the cron tools) only at the tested cutover below.

**Evidence gate before the next release (Sol §8):** Replay the packet's known
row/horizon and crossed-quote incidents. Demonstrate restart after partial
failure, retry/conflict handling, no duplicate ledger events, and reproducible
outcomes from frozen inputs. Run a non-writing shadow comparison over the
transitions the rules actually exercise, then cut over one writer.

### Release 2 — one prospective paper study

Options-data qualification moves ahead of Release 2 (amended 2026-11-28 per Sol §2/§8): data is qualified before any experiment that needs it; only the viewer/Greeks defer.
Resolve required expiry/data access and audience rights first. Use a fixed
slate, one declared structure question, frozen issuance/selection records, and
complete outcome scoring. Add the calendar and card UI needed to inspect this
study. Everything in this release is paper-only by construction. T-015's
actual protocol is the boundary; other desk families are added only when
there is a reason the first experiment cannot answer.

Amendment 2026-11-28 — account roles (Wave 3 recording, step 23): the main
$100,000 paper desk is the ONE authoritative paper account — its ledger
(`paper-trade-ledger.md`) is the canonical desk record, and the executor
writes it. Account B's role is feasibility-only: it is a $100-account
feasibility probe (fractional shares, single long option, check_form gate);
it is not a second authoritative account, its results are never merged into
the main desk's record or equity, and it holds no T-015 positions. This
amendment records the existing arrangement only; it changes no number, rule,
or term.

Carried over from the old Phase 2, narrowed to the one study:
- **Catalyst Calendar page**: the scans productized — per print, implied move vs
  the name's own median realized move over its last 8 prints, expiry-basis and
  liquidity caveats carried over, the two-source date rule made standing.
  Definitions, dates, N, and limitations are shown; the implied/median ratio
  is descriptive context, not a trade selector.
- **Trade-Plan Cards** as the decision unit: frozen, read-only cards with thesis,
  observable invalidator, structure chosen by rule, the desk's entry rule verbatim,
  pre-committed exit, and a score block appended at close. Jordan's only actions:
  Track in paper / Pass / Retire. **Passes are shadow-scored** so the record can't
  be cherry-picked. The entry rule executes at the rule — Jordan's tap expresses
  intent only; that is the panic-proofing, in the UI. The complete
  rule-generated cohort is retained separately from Jordan's selected-paper
  subset, with every issued plan and exclusion reason kept.
- **Sizing ladder on every card**: $100 / $500 / $5,000 columns with dollars at
  risk and platform badges from the Webull KB ("paper only — margin + $2,000 at
  Webull" on spreads at $500; an honest "cash — nothing fits" at $100 when true;
  far-OTM structures labeled "tail ticket — worst-EV class").
- **Scoreboard extended to plans**: per-family P&L at 1×/2×/3× costs vs hold-stock /
  SPY / cash, effective N beside every number, skill language mechanically gated.

**Evidence gate before the next release (Sol §8):** Show that plans can be
reconstructed, all outcomes and exclusions remain visible, costs and unfilled
cases are handled, and the study produces interpretable evidence within its
capacity budget. This establishes a research process, not automatic permission
to fund it.

### Release 3 — optional depth — GATE NOT TRIGGERED

Release 3 is GATE NOT TRIGGERED (amended 2026-11-28): no demonstrated need exists; it is not a build item.
Broader chains, explicitly specified distribution/EV modeling, and additional
names or families only to answer a demonstrated research need.

Carried over from the old Phase 3, as gated possibilities only:
- Chain viewer per symbol: full expiries, IV + Greeks, our distribution vs the
  market-implied distribution side by side — rendering the *absence* when no house
  distribution was issued, never inventing one.
- Light editions (formulation Layers 0–3 + 5) for scan finalists, entering the same
  RPS-scored ledger as NVDA editions. Full multi-name editions only if light
  editions earn it on the scoreboard. Amendment 2026-11-28 — light editions keep baseline risk checks (Sol §6): any future light edition for another name keeps baseline risk checks; essential event/risk checks are never cut, missing checks mean no actionable interpretation (not a "light" badge), and NVDA-specific policy weights are not transplanted.

**Evidence gate (Sol §8):** Predeclare what extra data or coverage will resolve
that the simpler system cannot, how it will be evaluated, and the maintenance
budget. Retain essential risk checks for every name.

### Frozen in all phases (amended 2026-11-28 per Sol §2)

Frozen are (a) economic rules and (b) historical records — the executor is not frozen.
- **(a) Economic rules are frozen**: formulation weights, desk cost model, slot
  rules, sizing, and the funding doctrine terms (paper proof first, real money
  starts at $100). Amendment 2026-11-28 — funding milestone wording per Sol §6: the $100 -> $105 step is a bounded operational milestone, not evidence of skill, and reaching it (or any count threshold) never automatically unlocks more capital; funding displays must distinguish research evidence, execution/reconciliation success, and the owner's separate funding decision. The doctrine's terms themselves do not change — wording only.
- **(b) Historical records are frozen**: ledgers, the forecast book, and
  published editions. A website overwrite must not become a historical edit.
- **The executor of those rules is not frozen.** Changing who/what executes
  them (agent -> software) is separately authorized — Jordan's 2026-11-28
  order is that authorization for this program — and any executor migration
  requires one active writer at a time and a tested handoff (shadow
  comparison before cutover).
- Amendment 2026-11-28 — versioned extensions, not permanent immutability: /api/publish and the forecast-book interface are not permanently immutable.
  The original promise that `/api/publish` and the forecast-book interface are
  permanently immutable is replaced: compatibility is preserved, extensions
  are versioned, and there is never a silent break. New ingest is a separate
  authenticated route. All new data lives in the existing Durable Object as
  new keys — the Worker bundle is already 228 KB of the free plan's 1 MB
  ceiling and cannot grow baked datasets.

## Guardrails — one authoritative set (amended 2026-11-28)

This section is the one authoritative guardrail set (amended 2026-11-28, steps 3 and 29): it merges the kept synthesis items, the dropped adversarial items, and Sol §6.
The original heading "Guardrails (from the adversarial seat — adopted whole)"
is replaced. The synthesis had claimed adoption whole while dropping items
from `hidden_files/site-evolution/05-adversarial-guardrails.md` (~lines
79–104); those items are restored here, with Sol's amendments applied.

**Kept (Sol §6 KEEP list):**
- Prospective freezing of forecasts and plans; visible evidence state attached
  to every claim; dollar risk shown on every card.
- Explicit absence of a house view: where no house forecast/distribution was
  issued, the surface renders the absence, never an invented one.
- No broker execution: never connect to, pre-fill, or deep-link into a real
  brokerage action; no order tickets, no "execute" affordances. The site's
  last step is always Jordan opening his own app and making his own decision.
- No unsupported skill claims: **no skill language per name or horizon until
  that name clears the formulation's own gates** (N_eff ≥ 50; **no calibration
  claims before N_eff ≥ 100** — named explicitly 2026-11-28 on the W0
  checker's finding; ~30 closed trades
  per structure family before anything leaves paper). No "accuracy," "track
  record," "proven," "edge," or win-rate framing before those gates. Today the
  flagship itself stands at N_eff ≈ 1 under a SEVERE CAP — the tool must say
  so, not launder NVDA tuning into apparent generality. Never show a trade
  structure without its evidence state (resolved N for that name, quote
  timestamp, cost model) in the same visual block. Never let paper results
  render as account performance without the closed-trade count and
  net-of-cost figure in the same block.
- **CardPeg capacity priority**: this project is the fun lane; CardPeg
  preempts. Site work proceeds in bounded waves with a stated budget, and a
  wave stops when the budget is spent.
- **Staleness is shown, never hidden**: visible as-of **in CT, with its
  source,** on every block — **no timestamp, no number** (restored verbatim
  2026-11-28 on the W0 checker's finding). DELAYED
  labels on options data with the delay stated (per-feed delay class, per the
  latency correction above), crossed/stale legs flagged on the leg itself;
  any structure containing a flagged leg is marked not priceable — simulation
  only. Never silently refresh: if a feed fails or a run is missed, the page
  says so in the slot where the data would be. Scenario tables carry edition
  time and target close and are retired (RESOLVED/PENDING) after the target
  close. Paper marks older than one session are badged STALE MARK.

**Restored adversarial items (from 05-adversarial-guardrails.md):**
- **Per-name probation (Gate A)**: a new name enters as watch-only (prices,
  calendar, news) and earns a forecast ledger only after its data pipeline
  (chain hygiene, calendar, corporate actions) has run clean for a full
  earnings cycle. It earns paper structures only after its own forecast book
  exists with frozen distributions from day one. Amendment 2026-11-28 — Gate A carve-out per Sol §2: a separately labeled structure experiment without a house forecast is permitted; T-015 is the precedent. Gate A therefore reads: a name needs a forecast book before house forecasts — the carve-out does not permit house forecasts without a book.
- **Gate B — structure sketches stay paper until the family proves out**: any
  options structure shown for a name is paper-desk-only until that structure
  family reaches the playbook's own bar (~30 closed trades per family) at 1×
  costs without the cost model being the difference between profit and loss.
  T-015 is the template: pre-registered, segregated, N-labeled, no
  conclusions (restored 2026-11-28 on the W0 checker's finding).
- **Gate C — the real-money line does not move**: nothing on the site speaks
  to Jordan's real accounts until the funding doctrine is satisfied by the
  existing process (paper proof → $100 real phase → the $100→$105 bounded
  operational milestone, per the amended wording in "Frozen" above). The
  expansion creates no shortcut around the doctrine, and no feature may be
  justified by "the real account could do this" while he is cash Level 2,
  single-leg only, with spreads platform-blocked below margin + $2,000
  (restored 2026-11-28 on the W0 checker's finding).
- **Feature review (Gate D)**: any feature that changes what a reader might
  do (new signal, new ranking, new structure type, new alert) goes through
  the standing triple-vet gate and the challenger seat before it ships, same
  as a formulation change. UI changes are model changes when they change
  decisions.
- **Gate E — capacity budget, stated in advance**: the expansion gets a fixed
  slice of fleet capacity, named before build, and CardPeg work preempts it
  automatically. If the budget is exceeded two weeks running, the expansion
  freezes where it is.
- **Light editions keep baseline risk checks**: any future light edition for
  another name keeps baseline risk checks (essential event/risk checks are
  never cut; missing checks mean no actionable interpretation, not a "light"
  badge); NVDA-specific policy weights are not transplanted.

**Sol §6 changes (amended 2026-11-28, steps 30–32):**
- Amendment 2026-11-28 — operational sorting is permitted; "best investment" rankings remain prohibited (Sol §6).
  The original absolute ban — "No cross-name rankings, no 'top calls'" — is
  narrowed: operational sorting (event date, data completeness, liquidity
  eligibility, declared research workload priority) is permitted; "best
  investment" rankings / "top calls" remain prohibited. No alerts, no buy
  buttons, no broker links stay.
- Amendment 2026-11-28 — staleness is not protective; data age is to be repaired (Sol §6).
  Any framing of staleness as protective is deleted. Data age is to be
  repaired; decision cadence stays fixed and presentation stays calm — those,
  not stale data, are the anti-urgency measures. No alert, push, or real-time
  badge; the edition cadence is the maximum decision frequency; no "act now"
  language anywhere.
- Amendment 2026-11-28 — audience + response policy replaces the advice-escape kill criterion (Sol §6).
  The audience is set deliberately (public research record; owner-operating
  surfaces are separate). The original kill criterion — "one advice-escape
  incident ends the expansion" — is replaced: if sharing causes foreseeable
  misuse, the response is to stop sharing or disable the affected surface.
  A reader's interpretation is not a mechanically gateable invariant.
- Amendment 2026-11-28 — proportionate ledger incident response replaces "one failure ends everything" (Sol §6).
  The original kill criterion — "one ledger-integrity failure ends
  everything" — is replaced: suspected ledger corruption -> immediately stop
  new issuance and publication of affected scores, preserve evidence,
  reconcile; retire a capability only if its record demonstrably cannot be
  reconstructed; restart requires independent verification.

**Stop conditions that remain valid (from the adversarial kill criteria, as amended above):**
1. **Doctrine breach**: Jordan makes a real-money trade whose primary source
   was a site feature that had not cleared its evidence gate.
2. **Evidence stall**: after two full earnings cycles of multi-name
   operation, no name beyond NVDA has reached even N = 20 resolved on any
   horizon with frozen distributions — the expansion is generating content,
   not evidence.
3. **Data incident**: a crossed/stale quote from the site is acted on (by
   Jordan or anyone he shared it with) as if live, and loses money or
   nearly does.
4. **Capacity breach**: the expansion's maintenance visibly displaces CardPeg
   work — a store task slips because the stocks pipeline broke — twice.
   (Advice-escape and ledger-integrity are no longer kill criteria; they are
   governed by the audience + response policy and the proportionate incident
   response above.)

## Decisions for Jordan

0. **Software-first principle: ADOPTED 2026-11-27** (Jordan). Phase 1 rescoped
   around it the same day (above). Outside-model assist (Jordan asked 2026-11-27):
   Atlas's recommendation — not needed for the rescope or the Phase 1 build
   (well-specified, test-gated, reversible, in Atlas's own stack after a 5-seat
   fleet design); the one place an Opus final check earns its cost is before any
   Phase 2/3 feature that shapes real-money decisions relies on the guardrail
   implementation — the CardAssistant pattern. Sol stays unspent here.
   **Sol 6.2 review RECEIVED 2026-11-27** (Jordan ran the request manually
   after Atlas's CLI route failed; review captured and hash-verified at
   `hidden_files/site-evolution/SOL-REVIEW.md`). Sol's verdict: keep
   software-first; do NOT approve Phase 1 as scoped, and do not commit to
   Phase 2. He found a real internal contradiction (Phase 1 rewrites the
   crons/desks this document also declares frozen), two factual errors in
   the synthesis (chart staleness is two sessions, not three — Nov 26 was
   a holiday; the page does carry one snapshot as-of label), and ruled the
   options-data decision bites at Phase 2, not Phase 3. His
   counter-sequence: 1A honest journal -> 1B bounded desk migration under
   an explicit acceptance contract -> 2 one prospective paper study ->
   3 optional depth. The open decision in item 1 is therefore reframed:
   a 1A go (small) vs Phase 1 as scoped; the desk migration becomes its
   own later decision with its own contract.
1. Decision record (amended 2026-11-28, step 1): Jordan's 2026-11-28 order supersedes the pending scope decision — Phase 1 as scoped is NOT approved and Phase 2 is NOT committed; the program proceeds in Sol's sequence 1A -> 1B -> 2 -> 3 (gated).
   Earlier framing (2026-11-27, superseded, kept as history): "**Scope**:
   Phase 1 (rescoped) build go is the open decision; Phase 2 as the
   committed next step, or re-decide after Phase 1; Phase 3 stays gated
   either way." That framing is no longer the pending decision.
2. **Options data** (Sol correction 2026-11-27: bites at Phase 2 — any paper
   plan needing post-event expiries needs qualified data first; only the
   viewer/Greeks defer to Phase 3): PC fetch test for CBOE
   (free, one test) → Tradier Lite $0 → MarketData.app $12/mo.
3. **Front page**: NVDA stays the home with new views alongside (architecture
   recommendation), or a "Today board" becomes the front page with NVDA demoted
   to flagship panel (design proposal) — Phase 2 question, can defer.
