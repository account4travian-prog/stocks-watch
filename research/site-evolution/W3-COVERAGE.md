# W3 Coverage Map — Release 2, Steps 21–27

**Date:** 2026-11-28 (Wave 3). **Worker:** Wave 3 Worker B.
**Scope:** Steps 21–27 only. Step 28 was completed in Wave 0 as a recorded
gate and is not re-covered here.

**Sources read for this map (no other source is relied on):**

- Frozen protocol: `hidden_files/head-to-head-earnings-test.md` (T-015) —
  never edited by this work. sha256 observed at the end of this work is
  recorded in the worker report; the protocol header rule is: "Changes
  after this timestamp require a dated amendment appended below, never an
  edit to the frozen text."
- Study record: `hidden_files/T-015-STUDY-RECORD.md` (§1–§7, formalized
  2026-11-28, before any slate print; the study has not run — entries stage
  in the Dec 1–2 desk runs).
- Sol review: `hidden_files/site-evolution/SOL-REVIEW.md`, §5 and §8
  (Release 2 row).
- Plan doc: `files/SITE-EVOLUTION-PATH.md`, Release 2 section (including
  the 2026-11-28 Wave 3 account-roles amendment, step 23, added by this
  work — see §23 below).
- Step list: `hidden_files/site-evolution/build/STATUS.md`, rows 21–27.

**Status vocabulary for this map (exactly as assigned):**
SATISFIED / SATISFIED-BY-RECORD-KEEPING-ADDITION /
NOT SATISFIABLE WITHOUT CHANGING FROZEN TERMS.
A "record-keeping addition" means: the frozen protocol is silent on the
record-keeping point, the study record adds the field and marks it
"record-keeping addition per Sol §5 — no protocol term changed", and no
protocol term is altered. A NOT-SATISFIABLE item is not papered over: its
unblocking condition is stated in the Gaps section.

**No numbers or outcomes are invented in this map.** The study record's
value fields are empty until their protocol-defined moments (Dec 1–2
entries; post-print closes). This map covers record structure and
governing terms only.

---

## Summary table — one row per step

| Step | (a) Requirement (STATUS row + Sol §5/§8) | (b) Where satisfied — exact pointer + operative line / field | (c) Status |
|---|---|---|---|
| 21 | "Release 2: T-015 study record formalized (cohort, issuance, exclusions)" (STATUS). Sol §5: "Start with a fixed existing slate and one pre-registered structure question, using T-015's actual protocol as the boundary"; "retain every issued plan and exclusion reason". Sol §8 Release 2: "frozen issuance/selection records, and complete outcome scoring". | Protocol §Question (the one declared question), §Slate (fixed slate table), §Design, §Sizing, §Entry, §Exit, §Scoring. Study record §1 (cohort rule + six-position table), §2 (16 issuance fields frozen at entry + fill-in skeleton), §3 (exclusion log + reason classes), §4 (outcome scoring fields + skeleton). Operative line, study record §1: "the cohort is **every slate name × both families**". Operative line, protocol §Slate: "Substitutions are not permitted." | SATISFIED |
| 22 | "Release 2: selection records frozen; full cohort retained separately" (STATUS). Sol §5, "Track/Pass is a second policy": "Retain the complete rule-generated cohort separately from Jordan's selected-paper subset. Freeze the choice before the entry cutoff; define no response, late response, Retire, and unfilled outcomes. Retiring a card must not erase its counterfactual. Keep rule versions and candidate-universe changes in the record." | Study record §1, "Selection record, kept separate from the cohort": "no owner tap gates issuance, and no selection step can add or remove a cohort member"; intent states defined there as "*no response*", "*late response*", and "*Retire*". Study record §2 field 16: "Owner-intent (selection) state, if recorded on a Release 2 surface: Track / Pass / Retire / no response / late response, with timestamp". Study record §1, "Rule-version record": governing version is "the protocol as frozen 2026-11-25 ~17:15 CST". Protocol itself defines no owner-selection step for T-015. | SATISFIED-BY-RECORD-KEEPING-ADDITION |
| 23 | "Release 2: one authoritative paper account (main desk); Account B feasibility-only" (STATUS). Sol §5, "Sizing must include the portfolio": "Initially, make one actual paper account authoritative; other scales can wait." | Protocol §Bookkeeping: "Runs inside the main $100,000 paper desk as two tracked families (H2H-LONG, H2H-SHORT), segregated from the six NVDA slots." Study record §6: "**One authoritative paper account: the main desk.**" and "**Account B is feasibility-only and holds no T-015 positions**". Plan doc, Release 2 section, Amendment 2026-11-28 (Wave 3, step 23) — full operative text quoted in §23 below. **Related gap on the same Sol §5 sizing bullet: no portfolio-level cap exists — see Gap G3, which is NOT SATISFIABLE on current terms.** | SATISFIED (core account-role requirement, by the plan amendment + §6 cross-reference; the portfolio-cap item on the same bullet is separately NOT SATISFIABLE — Gap G3) |
| 24 | "Release 2: costs on valid inputs only; no-fill handling; mark-based labeled" (STATUS). Sol §5, "Costs need valid inputs first": "Multiplying a modeled cost by two or three does not rescue a crossed quote"; "Specify no-fill handling and conservative fill assumptions. Keep mark-based simulations distinct from execution evidence"; "Invalid legs should not enter the official priceable cohort merely because the floor avoids negative costs." | Protocol §Entry: entries "are labeled mark-based simulations" and "Fills at mid minus the desk cost model"; §Entry provenance fields are study record §2 fields 2–4, 11. Study record §3 class `leg-unpriceable` (a leg with no usable price, "including a crossed or invalid quote"). Study record §4, "Unfilled / no-fill handling": a position that cannot be priced at close "is scored as a **no-fill** with the reason and the closing-chain evidence recorded in the close-basis field. It is not dropped from the cohort". Study record §5: "Cost multiples do not rescue invalid inputs: multiplying a modeled cost by two or three does not make a crossed or unusable quote priceable". The protocol is silent on the cannot-price-at-close case and on leg-level exclusion recording. | SATISFIED-BY-RECORD-KEEPING-ADDITION |
| 25 | "Release 2: benchmark contract, effective N, count gates as minimums" (STATUS). Sol §5: "Specify how effective N is computed across the new domains rather than copying the single-name number"; "require the predeclared benchmark comparison, uncertainty, cost sensitivity, and evidence of stability under the actual selection policy before changing a verdict"; "Benchmarks need a common comparison contract. Use the same decision times, available capital, holding window, and stated exposure assumptions." Count-gates-as-minimums part: Sol §5, "Count gates are minimums, not proof." | Count-gates part is satisfied: protocol §Scoring, "Pilot discipline: N = 3 prints. No skill language, no formulation change, no sizing conclusion, no real-money implication."; plan doc guardrails: "no skill language per name or horizon until that name clears the formulation's own gates (N_eff ≥ 50; no calibration claims before N_eff ≥ 100 … ~30 closed trades per structure family before anything leaves paper)". Effective-N and benchmark parts: **no pointer exists** — study record §4, "Known gap, recorded plainly": "The frozen protocol defines neither" and "These two Sol §5 items are **not satisfied** by this record". See Gaps G1 and G2. | NOT SATISFIABLE WITHOUT CHANGING FROZEN TERMS (effective-N formula and benchmark contract; the count-gates-as-minimums sub-requirement alone is SATISFIED, as shown at left) |
| 26 | "Release 2: owner-action path decided + recorded" (STATUS). Sol §5: "Decide whether the first pilot records owner intent through a small authenticated interface or an existing local workflow. If it is the site, include identity, idempotent actions, deadlines, and an append-only action history in the estimate." | Decision recorded for T-015 — the existing local workflow, not a new site write route: study record §1, "under the protocol, T-015 positions are staged by the nightly paper-desk run (protocol §Entry); no owner tap gates issuance". Plan doc, Release 2, Trade-Plan Cards: "Jordan's only actions: Track in paper / Pass / Retire. **Passes are shadow-scored**" and "The entry rule executes at the rule — Jordan's tap expresses intent only". Intent, if recorded on a Release 2 surface, is stored in the separate field set at study record §2 field 16, with timestamp (see step 22). The protocol defines no owner-action step, so the decision exists only as this record. | SATISFIED-BY-RECORD-KEEPING-ADDITION |
| 27 | "Release 2 pass gate recorded (research process, not funding permission)" (STATUS). Sol §8, Release 2 evidence gate: plans reconstructable, all outcomes and exclusions visible, costs and unfilled cases handled, interpretable evidence within capacity budget. | Gate recorded verbatim in plan doc, Release 2 section, "**Evidence gate before the next release (Sol §8):** Show that plans can be reconstructed, all outcomes and exclusions remain visible, costs and unfilled cases are handled, and the study produces interpretable evidence within its capacity budget. This establishes a research process, not automatic permission to fund it." The reconstructability / visibility / cost / unfilled machinery the gate will be judged against is study record §2 (fields 14–15: "Executor operation id", "Desk cost-model version / rule version"), §3 (exclusions remain visible), §4–§5 (costs, no-fill). **This row records the gate; it does not claim the gate is passed — the study has not run.** | SATISFIED (as a recorded gate; not a passed gate) |

---

## Gaps — NOT SATISFIABLE items, carried honestly

Each gap below is an item Sol §5 requires that the frozen protocol does
not contain. Inventing the missing term in the study record, the plan
doc, or this map would change a frozen protocol term, which none of
these documents may do. For every gap the unblocking condition is the
same, per the protocol's own amendment rule (protocol header and
§Amendments):

> **Unblocking condition:** for **G3**, a dated protocol appendix
> amendment to `hidden_files/head-to-head-earnings-test.md`, appended
> below the frozen text (never an edit to it), authorized by Jordan,
> defining the missing term; mirrored by a dated appendix in the study
> record §7 Amendment log. No other route unblocks G3. For **G1 and
> G2**, the same appendix amendment unblocks the item — OR a
> Jordan-authorized Release 2 scoring contract outside T-015 (study
> record §4), likewise mirrored in study record §7. (Aligned with the
> study record §7 erratum of 2026-11-28, W3 Checker finding F1.)

### G1 — Effective N across correlated names — NOT SATISFIABLE WITHOUT CHANGING FROZEN TERMS

- Sol §5: "Name and family counts are not interchangeable. Correlated
  events, overlapping positions, and repeated plans can inflate apparent
  evidence. Specify how effective N is computed across the new domains
  rather than copying the single-name number."
- Frozen protocol: no effective-N formula exists. Its only count term is
  §Scoring pilot discipline, "N = 3 prints", and both families on a name
  share the same print by design (protocol §Design, §Scoring).
- Study record §4, "Known gap, recorded plainly": the record "records the
  raw inputs a later method would need (per-position realized/implied
  moves, entry and post-print spots in §2/§4, net P&L at three cost
  levels) but specifies no effective-N formula … inventing either would
  change the protocol's scoring terms".
- Note: the plan doc's Release 2 "Scoreboard extended to plans" line
  ("effective N beside every number") and the guardrails' N_eff ≥ 50 /
  ≥ 100 gates are general program terms; neither supplies a T-015
  effective-N formula, and neither is treated in this map as satisfying
  G1 for T-015.

### G2 — Benchmark comparison contract — NOT SATISFIABLE WITHOUT CHANGING FROZEN TERMS

- Sol §5: "Benchmarks need a common comparison contract. Use the same
  decision times, available capital, holding window, and stated exposure
  assumptions. Separate per-plan payoff comparisons from feasible
  portfolio results."
- Frozen protocol: T-015 scoring is family-vs-family only — §Scoring:
  "Family totals across the slate at each cost level. H2H-SHORT net >
  H2H-LONG net at 1× costs = **one pilot observation** for the
  premium-selling side". No hold-stock / SPY / cash benchmark, and no
  common comparison contract (decision times, capital, holding window,
  exposure assumptions), is part of T-015's frozen scoring.
- Study record §4, "Known gap": "for benchmarks under a common comparison
  contract. The frozen protocol defines neither". No benchmark column
  exists in study record §4's outcome skeleton.
- Note: the plan doc's Release 2 scoreboard line ("per-family P&L at
  1×/2×/3× costs vs hold-stock / SPY / cash") describes the broader
  Release 2 surface; it is not a term of T-015's frozen scoring and is
  not treated in this map as satisfying G2 for T-015.

### G3 — Portfolio-level sizing cap — NOT SATISFIABLE WITHOUT CHANGING FROZEN TERMS

- Sol §5, "Sizing must include the portfolio": "A per-card ladder can
  approve several individually compliant positions that collectively
  exceed an account's cash or risk budget. Specify concurrent exposure,
  cash reservation, expiry obligations, and what happens when several
  cards qualify together."
- Frozen protocol: sizing is per position only — §Sizing: "Target max
  risk ≤ **$500** per position; hard ceiling **$750**", "One contract per
  leg. No scaling, no averaging, no mid-test additions." No
  portfolio-level cap, cash-reservation rule, or concurrent-exposure
  limit exists in the protocol.
- Study record §2, "Cohort exposure line": when all six entries are
  staged the record carries "the sum of the six positions' recorded max
  risks (field 13)", and: "The protocol sets no portfolio-level cap for
  T-015, and this record invents none; the sum is a recorded total only."
  That recorded total is the full extent of current coverage — a total,
  not a cap.

---

## Detail notes per step

### §21 — Study record formalized (cohort, issuance, exclusions)

- Cohort: study record §1 six-position table, ids per protocol
  §Bookkeeping — `H2H-2026-12-01-MDB-L / -S`,
  `H2H-2026-12-02-CRM-L / -S`, `H2H-2026-12-02-RY-L / -S`.
- Issuance: study record §2 fields 1–16, frozen at entry from "the entry
  session's closing chain" (protocol §Entry staging: MDB pair in the
  Dec 1 run, CRM and RY pairs in the Dec 2 run).
- Exclusions: study record §3 reason classes `chain-unusable`
  (protocol §Slate), `long-debit-over-ceiling` and
  `condor-no-spacing-under-ceiling` (protocol §Sizing), and
  `leg-unpriceable` (record-keeping addition at leg level — see §24).
- Outcome scoring (Sol §8's "complete outcome scoring"): study record
  §4 fields 1–8 and §5 cost multiples (see §24/§25 notes).

### §22 — Selection records frozen; cohort retained separately

The addition is the intent field set itself: the protocol stages T-015
with no owner-selection step, so the Track / Pass / Retire / no response /
late response states, their timestamps, and the rule that "retiring a
card does not erase its counterfactual outcome" (study record §1) exist
only as record-keeping per Sol §5. Cohort membership, issuance, and
scoring are unaffected by any intent state.

### §23 — One authoritative account; Account B feasibility-only

Plan doc, Release 2 section, amendment added by this work (2026-11-28,
Wave 3, step 23) — operative lines, quoted in full:

> "Amendment 2026-11-28 — account roles (Wave 3 recording, step 23): the
> main $100,000 paper desk is the ONE authoritative paper account — its
> ledger (`paper-trade-ledger.md`) is the canonical desk record, and the
> executor writes it. Account B's role is feasibility-only: it is a
> $100-account feasibility probe (fractional shares, single long option,
> check_form gate); it is not a second authoritative account, its results
> are never merged into the main desk's record or equity, and it holds no
> T-015 positions. This amendment records the existing arrangement only;
> it changes no number, rule, or term."

This makes true the citation in study record §6: "Governing record:
`files/SITE-EVOLUTION-PATH.md`, Release 2 section, amended 2026-11-28
(account-roles amendment)."

### §24 — Costs on valid inputs only; no-fill; mark-based

Cost arithmetic (study record §5, record-keeping addition writing out
the arithmetic protocol §Scoring denotes): with *C* = recorded entry
costs (§2 field 12) + recorded exit costs (§4 field 6) at 1×,
"Net P&L at 1× = gross P&L − 1 × C; at 2× = gross P&L − 2 × C; at
3× = gross P&L − 3 × C." A no-fill position "contributes no P&L at any
multiple and is counted as a no-fill in the record" (§5). Mark-based
labeling is a protocol term (§Entry), not an addition; the additions are
the leg-level exclusion class and the cannot-price-at-close no-fill rule.

### §25 — Benchmark contract, effective N, count gates

Only the count-gates-as-minimums sub-requirement is satisfied (protocol
§Scoring pilot discipline + plan guardrails gates, quoted in the table).
Effective N (G1) and the benchmark contract (G2) are NOT SATISFIABLE on
frozen terms. Cost sensitivity — the one Sol §5 §25-adjacent item that
is in the frozen protocol — is protocol §Scoring's 1×/2×/3× reporting,
operationalized in study record §5.

### §26 — Owner-action path decided + recorded

For the T-015 pilot the path is the existing local workflow: issuance by
the nightly paper-desk run; owner intent (Track / Pass / Retire) recorded
separately, never gating issuance; no new authenticated site write route
is required or claimed for T-015. If a later Release 2 surface adds site
taps, Sol §5's site conditions (identity, idempotent actions, deadlines,
append-only action history) remain unbuilt and would need their own
contract — nothing in this map claims them.

### §27 — Pass gate recorded

The gate is recorded in the plan doc (quoted in the table). Recording is
not passing: entries stage Dec 1–2, closes occur at the first desk runs
after the Dec 1–3 prints, and hold-to-expiry comparisons at the Dec 4 /
Dec 18 expiry runs (study record §4 field 7). Until then there are no
outcomes to judge the gate against, and this map claims none.

---

## Integrity notes

- Frozen protocol: not edited by this work (sha256 in the worker report).
- Study record: not edited by this work. No error in it was found that
  affects steps 21–27; §6's citation of the plan amendment was made true
  by the step 23 amendment above, as assigned.
- Plan doc: only the Release 2 section was amended by this work (the
  step 23 account-roles amendment). No other section, number, rule, or
  term was changed.

---

## Resolution — 2026-11-28 (post-program)
Gaps G1, G2, and G3 are RESOLVED. Jordan chose the dated-appendix route (2026-11-28 16:11 CT): protocol Amendment 1 (Appendix A) was appended to hidden_files/head-to-head-earnings-test.md defining the effective-N counting rule (G1), the benchmark comparison contract (G2), and the portfolio cap $3,000 planned / $4,500 hard (G3). The protocol's original frozen content is preserved byte-for-byte as the new file's prefix (first 4,871 bytes hash to dddea5185be40b04e172b20a00ac6fb34fd5e00cb221706bac59ca3b48e94f86); new protocol sha256: 4907d051cc23a50c5e1b49a2d8fef74c05e83d467e3497f5b7f42069f28ecb30. Mirrored in the study record's §7 amendment log the same day. Step 25 is now fully satisfied; step 27's gate remains open by design until the study runs Dec 1-3.
