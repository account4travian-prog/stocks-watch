# T5 Findings — Crons & Records (fine-tooth-comb audit, 2026-11-29)

Worker: T5 arm. Scope: all crons owned by goal `nvidia-stock-watch-twice-daily`
(internal goal ID removed) + the goal's records. Method: `cron.list` → `cron.view`
(full live bodies), projection files under `crons/` compared against the live
bodies, every file path referenced by a body checked on disk, frozen sections
hash-checked, ledger↔book spot cross-checks read-only (sqlite `mode=ro`).
Defect class hunted: configuration/record drift — bodies and records that no
longer match the system they describe, degrading silently.

Severity counts: **High 3 · Medium 4 · Low 5 · Verified-clean checks 7.**
Cron changes proposed: **5** (none applied — cron bodies are coordinator-only).
Clerical fixes applied by T5: **2** (see §3).

---

## 1. Cron inventory

All five live jobs are enabled, owned by `goal:nvidia-stock-watch-twice-daily`,
and deliver to the same chat (chat ID removed). Every
file path referenced in every body exists on disk (formulation, playbook,
ledgers, registry, protocols, executor, forecast_book.py, check_form.py,
watch.sqlite, WAVE-2-EXIT.md, 1B-OPERATING-CONTRACT.md,
~/workspace/stocks-page/{publish,fetch_data,deploy,refresh_market} — all OK;
both ~/.config token files exist, values never read).

| Job | Schedule (America/Chicago) | Delivery | Verdict |
|---|---|---|---|
| nvidia-stock-watch-am | daily 07:00 | main chat above | DEFECTS C-1, C-2 |
| nvidia-stock-watch-pm | daily 22:00 | same | DEFECTS C-1, C-2 |
| nvidia-paper-trades-daily | daily 22:15 | same | DEFECTS C-3, C-4 (body otherwise current: executor-backed, no hand-writing, T-015 addendum present and faithful to the frozen protocol incl. Appendix A per-position $500/$750) |
| nvidia-formulation-improve-daily | daily 22:35 | same | DEFECT C-5 (Sunday step only); otherwise current — challenger is Anwar with Hark alternate (Jordan 2026-11-24), DeepSeek correctly absent; PM-001/PM-002 legacy-book note correct |
| nvidia-market-refresh-hourly | interval 1h, window guard Mon–Fri 07:00–22:00 CT in body | same (silent on success) | CLEAN. Guard, script path, token handling, no-re-run-on-unverified rule all match the 1A build |
| rbrk-paper-order-friday-reminder | runonce 2026-11-27 08:25 — **no live job** | — | ORPHAN PROJECTION (C-6, Low) |

Projection check: the five files under `crons/daily/` + `crons/hourly/` match
the live definitions on schedule, delivery, owner, and body text (section-level
comparison of every body, heads/tails/full desk body). No projection↔live
mismatch found for live jobs. The authority question is therefore moot for the
five; for the rbrk file see C-6.

No body anywhere references pm-reference-v1 as the standing variant (T-016 /
v2 adoption is correctly reflected where it belongs — files/RECOMMENDATION-
ROADMAP.md R0), no body instructs hand-writing desk ledger entries after the
2026-11-28 executor cutover (the desk body explicitly forbids it), and no body
uses a pre-cutover publish flow for the desk (executor drain publishes with
`--book`, desk_executor.py:1814).

### C-1 — HIGH — AM/PM publish path silently bypasses the book validation it exists to enforce
Evidence: both watch bodies instruct `python3 ~/workspace/stocks-page/publish.py <file>`
with **no `--book` argument**, and the payload spec's `entry` object has **no
`forecastId` field**. In publish.py, `publication(payload, book)` runs every
book check (registered-edition lookup by `entry.forecastId`, AM/PM label match,
snapshot-spot match, scenario-probability match, fan-band match) **only when a
book is passed**; `main()` defaults `--book` to None. As instructed, an edition
run therefore publishes with the entire 1B validation layer silently off — the
exact failure mode (hand-assembled payload, PM-002 horizon pairing) the layer
was built to kill, and the run's own read-back step is the only remaining
guard. The desk path does this correctly (executor passes `--book`).
Root cause: publish.py gained the `--book` contract in the 1B build
(2026-11-28); the AM/PM bodies were not updated to match.
**Proposed fix (apply to BOTH nvidia-stock-watch-am and nvidia-stock-watch-pm;
replace the publish paragraph's payload/run instruction):**
> Publish the edition to stocks.wardenlog.org: FIRST register the edition in
> the structured book (Adviser Addendum below), THEN write a payload JSON to a
> temp file with {"entry": {"kind": "brief", "edition": "AM", "forecastId":
> "NVDA-<YYYY-MM-DD>-AM-001", "tsLabel": "<date/time CT>", "alert": <true only
> for a genuinely urgent development>, "title": "<headline>", "lead": "<lead
> line>", "body": "<2-4 sentence summary incl. the scenario call>"},
> "overrides": { …unchanged… }} — include in overrides only fields you actually
> refreshed this run — then run: python3 ~/workspace/stocks-page/publish.py
> --book ~/workspace/goals/nvidia-stock-watch-twice-daily/hidden_files/forecast-book/watch.sqlite <file>.
> Verify it printed {"ok": true}; a validation error from publish.py means the
> payload disagrees with the registered edition — fix the payload (never the
> book) and re-run once; if publishing still fails, say so in the brief rather
> than dropping it silently.
(PM body: same text with "PM" / "-PM-001". Also reorder: the current bodies
publish BEFORE the addendum's book-registration step; the fix makes the order
explicit — register, then publish.)

### C-2 — HIGH — AM/PM scenario payload spec is pre-v1.2: publishes 1-week/1-month, editions are 1-day/1-week
Evidence: both bodies specify `"scenarios": {"w": […], "m": […]}`. On the page
(src/page.html:116) `w` = "1 week", `m` = "1 month". The formulation v1.2
editions, the markdown ledger, and the structured book all carry **1-day and
1-week** horizons only (book horizons verified: `1d`, `1w` for all 9 editions).
publish.py's own mapping confirms the drift: it validates `w` against book
horizon `1w` and `m` against `1m` — a horizon the book has never contained.
Consequences: the 1-day scenario distribution (the headline horizon) is never
published as scenarios, and whatever is placed in `m` has no registered
counterpart — it is an unregistered, unscoreable scenario set on the public
page, or the run improvises a mapping the body never defines. (Interacts with
C-1: with `--book` supplied, a non-empty `m` would hard-fail validation.)
Root cause: payload spec dates from the PM-001 era (1-week/1-month worked
example) and survived the v1.2 switch to 1-day/1-week horizons.
**Proposed fix (coordinator decision — page change belongs to T1; the cron-side
interim text below is safe under either outcome):** in both bodies, replace
`"scenarios": {"w": [...5 scenarios with name,p,range,mid,driver,invalidator...], "m": [...]}`
with:
> "scenarios": {"w": [...the registered 1-WEEK 5 scenarios, probabilities
> identical to the book edition's 1w leg...]} — publish NO "m" set: the book
> registers 1-day and 1-week horizons only, and an unregistered 1-month
> scenario set must not appear on the page. The 1-day call reaches the page
> through the fan and ledger rows, which are horizon-checked.
If T1 instead adds a registered 1-month horizon or re-labels the page toggle
to 1-day/1-week, the body should be updated to that mapping in the same change.

### C-3 — HIGH (blocker for Dec 2) — Desk cron promises T-015 closes the executor does not perform
Evidence: desk body step 6 instructs closes "at the first run after each print
(MDB in the Dec 2 run; CRM and RY in the Dec 3 run) at that session's chain mid
minus exit costs", plus hold-to-expiry comparison values in the Dec 4 / Dec 18
runs. The frozen protocol (§Exit) says the same. But desk_executor.py contains
**no H2H close logic**: `_t015` (line 883) only stages entries on the two entry
sessions (T015_SLATE, line 141 — entry sessions/expiries match the protocol),
and open positions settle generically only when `pos["expiry"] <= session`
(line 393, expiry settlement at intrinsic) or via the playbook exit rules.
MDB/CRM positions (expiry Dec 4) would therefore ride to Dec 4 expiry
settlement instead of closing in the Dec 2/3 runs at post-print mids — a
different measurement than the frozen protocol's, taken silently. The cron
body also tells the run to "record" hold-to-expiry values, which no executor
op produces for already-closed positions.
Root cause: executor implemented T-015 entries + per-position caps; the
protocol's exit rule was never implemented, and the cron body (rewritten at
cutover from the protocol text) asserts it anyway.
Recommendation (no cron-only fix exists): coordinator + T3 reconcile BEFORE
the Dec 2 run — either (a) executor gains the first-run-after-print H2H close
(+ hold-to-expiry shadow valuation), or (b) if that cannot land in time, the
deviation must be surfaced to Jordan before staging, since silently changing
the exit rule amends a frozen protocol. T5 proposes no body text here because
the correct text depends on which side moves.

### C-4 — MEDIUM — Appendix A portfolio cap (G3) is checked by nobody
Evidence: T-015 protocol Amendment 1 / Appendix A G3 (verified intact, §2 R-7):
"the planned sum of per-position max risks is ≤ $3,000 … the hard ceiling is
$4,500 … **The staging desk run checks this sum** — positions already open plus
positions to be staged — before entries are recorded", with over-ceiling
families recorded in T-015-STUDY-RECORD.md as `excluded-for-cap`. Neither the
desk cron body (step 6 states only the per-position $500/$750) nor the executor
(grep: no 3000/4500/portfolio-sum logic; `_t015` enforces per-position caps
only) performs or reports this check. Mitigation: per-position ceilings bound
the worst case at 6 × $750 = $4,500, so the hard ceiling cannot actually be
exceeded; what is missing is the planned-cap ($3,000) monitoring and the
prescribed study-record reporting — the check is silently absent, not silently
breached.
**Proposed fix (desk body, append to step 6):**
> Portfolio cap (protocol Appendix A, G3): before the executor run, sum the
> max risks of any T-015 positions already open plus the six slate positions
> at their $500 targets (planned sum) and at their $750 ceilings. Report both
> sums in the nightly report. If staging would push the sum over the $4,500
> hard ceiling, do not stage the excess family; record it in
> hidden_files/T-015-STUDY-RECORD.md as excluded-for-cap with the sums shown.
> A planned sum over $3,000 is reported plainly as over the planned cap — it
> is not, by itself, a reason to re-strike or shrink a position.

### C-5 — LOW — Improvement cron's Sunday step still runs the pre-1A refresh/deploy route
Evidence: formulation-improve body step 6 (Sundays): "run python3
~/workspace/stocks-page/fetch_data.py then bash ~/workspace/stocks-page/deploy.sh,
and verify /api/data…". Both scripts still exist and run, so this is not a dead
instruction — but since 2026-11-28 freshness is owned by the hourly
refresh_market.py → /api/ingest path, and deploy.sh rebuilds and **redeploys
the Worker from src/**. A Sunday redeploy can silently overwrite a newer
deployed Worker (e.g. the 2026-11-29 watchlist build, deployed as
stocks-watch a713eebdd1424c7592fd592bfd2b5149) if src/ ever lags the deployed
build — a weekly, silent, whole-site regression vector owned by a cron whose
job is scoring.
**Proposed fix (step 6, replace the refresh clause):**
> — AND verify market-data freshness: read /api/data and report the market
> blocks' sourceObs ages against the hourly refresh service's window
> (Mon–Fri 07:00–22:00 CT). Do NOT run fetch_data.py or deploy.sh from this
> run: freshness is owned by nvidia-market-refresh-hourly, and redeploying
> the Worker is a build action, not a scoring action. Report a stale block
> as a finding for the coordinator.

### C-6 — LOW — Orphan projection: rbrk-paper-order-friday-reminder
Evidence: `crons/runonce/rbrk-paper-order-friday-reminder__runonce@2026-11-27T08:25:00.md`
still shows `enabled: true` for a one-shot dated 2026-11-27, but `cron.list`
(include_disabled=true) contains no such job — it fired/was consumed and the
projection was never cleaned. Anyone auditing from the projections alone
believes a stale one-shot is still armed (its body also references a phone
alarm id and a device dismissal step). Recommendation: coordinator confirms
from run history that it delivered on 2026-11-27, then treats the file as
history; no live-system action needed. (Projections of the five live jobs are
accurate — see inventory note.)

---

## 2. Records consistency findings register

### R-1 — MEDIUM — Trial registry table omits T-013 and T-014
Evidence: hidden_files/trial-registry.md registry table lists T-000…T-012, then
T-015, T-016. T-013/T-014 exist only as § sections after the table (lines 27,
31). The registry's own header states "The count N in this file is the N used
by the deflation math" — a reader counting the table undercounts variants ever
scored by 2. No trial numbers are orphaned or duplicated (T-000…T-016 all
accounted for exactly once across table+sections).
Root cause: T-013/T-014 were appended as research sections (2026-11-25)
without table rows; T-015/T-016 later got both.
Disposition: registry is append-only — NOT edited by T5. Recommendation:
append a dated registry note: "Erratum 2026-11-29: T-013 and T-014 (registered
2026-11-25, sections below) were omitted from the registry table; the table
undercounts by 2. Full count of variants ever scored: T-000…T-016 = 17
entries." Coordinator to append verbatim or better.

### R-2 — MEDIUM — Trial registry contains a dead cross-reference
Evidence: trial-registry.md:48 — `[Full scorecard and assumptions](../04-Research/ATLAS-DESK.md)`.
From hidden_files/, `../04-Research/` does not exist (verified). The live file
is hidden_files/desk-tools/research/ATLAS-DESK.md (the link was written for the
Astra package layout, where 04-Research/ATLAS-DESK.md exists).
Disposition: append-only — NOT edited. Recommendation: same appended erratum
as R-1, adding: "The ATLAS-DESK.md link at the November 25 disposition reads
../04-Research/ATLAS-DESK.md (package layout); the live file is
hidden_files/desk-tools/research/ATLAS-DESK.md."

### R-3 — MEDIUM — Build STATUS step-25 row contradicted its own addendum — FIXED (clerical)
Evidence: hidden_files/site-evolution/build/STATUS.md:40 table row said step
25 "RECORDED — GAP CARRIED / NOT SATISFIABLE", while the same file's
Post-program addendum (lines 255–256) records Jordan's 2026-11-28 adoption of
Appendix A and "step 25 is fully satisfied". T5 verified the addendum against
the protocol itself (sha256 below). Fix applied: table row aligned to the
addendum (see §3).

### R-4 — LOW — RECOMMENDATION-ROADMAP status header contradicts itself
Evidence: files/RECOMMENDATION-ROADMAP.md:3 — "**Status: DRAFT for Jordan's
approval** (formalized 2026-11-29 on Jordan's order, from the roadmap
delivered in conversation 2026-11-28, which Jordan approved in substance)",
and :5 note says the short list "was approved by Jordan". A reader cannot tell
whether the plan is awaiting approval or approved-in-substance-and-formalized.
Everything else in the file checked current: R0 correctly states
pm-reference-v2 standing; the T-015/Appendix A reference (:30) is accurate;
gate 1's "first live week begins Nov 30, 2026" — Nov 30, 2026 is a Monday
(verified), consistent.
Disposition: NOT self-edited — the correct status word is the owner's call.
Recommendation: Jordan/coordinator settle on one status line (e.g. "APPROVED
in substance 2026-11-28; formalized 2026-11-29 — phases still start only on
Jordan's go") and replace the DRAFT header.

### R-5 — LOW — SITE-EVOLUTION-PATH Diagnosis still speaks in the pre-build present tense
Evidence: files/SITE-EVOLUTION-PATH.md Diagnosis bullets: "Single symbol is
hard-coded at every layer…", "Data moves only when an agent publishes
(07:00 / 22:00 / 22:15 / 22:35 CT)…". Both were true of the 2026-11-27 audit;
neither is true after 1A/1B (hourly ingest refresh) and the 2026-11-29
watchlist. Only the staleness bullet carries explicit audit-time scoping. The
2026-11-28/29 amendment notes cover other corrections but never mark the
Diagnosis as superseded, so the decision record's opening section now
misdescribes the live system it governs.
Recommendation: add a dated note at the head of Diagnosis: "Diagnosis as of
the 2026-11-27 audit. Superseded in part by the 1A/1B build (2026-11-28) and
the watchlist build (2026-11-29): data now refreshes hourly via ingest in the
market window, and five probation names are served. Kept as the historical
record of why the build was ordered." (Not applied by T5: the file is a
decision record whose amendment convention is Jordan-ordered notes.)

### R-6 — LOW — Playbook's check_form.py location is stale
Evidence: files/PAPER-TRADING.md:45 instructs running `python check_form.py`
"from this directory" (files/). No check_form.py exists in files/; the live
file is hidden_files/desk-tools/research/check_form.py, which is exactly the
path the desk cron body uses (so operations are unaffected — this is a
record-only drift, and the executor imports the same rule, desk_executor.py:857).
Recommendation: dated playbook amendment correcting the path (playbook is a
rule document; T5 does not amend rule documents).

### Verified-clean checks (no finding)
- **R-7 Frozen sections intact.** T-015 protocol: full-file sha256
  `4907d051cc23a50c5e1b49a2d8fef74c05e83d467e3497f5b7f42069f28ecb30` matches
  T-015-STUDY-RECORD.md's recorded value; first-4,871-byte frozen prefix hashes
  to `dddea5185be40b04e172b20a00ac6fb34fd5e00cb221706bac59ca3b48e94f86` as
  recorded in W3-COVERAGE.md. Appendix A present with G1/G2/G3 and the caps
  exactly as tasked (planned ≤ $3,000 = 6×$500; hard $4,500 = 6×$750).
  Desk-cron T-015 addendum (slate, ids H2H-2026-12-01-MDB-L/-S etc., entry
  sessions, Dec 4/Dec 18 hold-to-expiry dates) matches the protocol — its only
  defect is C-3 (executor behavior), not the text's fidelity.
- **R-8 Forecast ledger ↔ book.** All 9 book editions × 2 horizons (18 legs):
  P(up) and 80% band match the markdown ledger exactly. The two markdown-only
  editions (NVDA-2026-11-24-PM-001/-002) are the documented pre-book legacy
  (improvement-cron addendum states this; PM-002's missing 1-day RPS is
  recorded as unavailable, never backfilled) — not drift. Book closes table
  (2026-11-25: 149.3; 2026-11-27: 150.49) matches the ledger's resolutions.
- **R-9 Paper ledger internal consistency.** Running equity chain reconciles
  at every dated line: main $99,830 (11-24) → $99,798.65 (11-25) → $99,713.25
  (11-26) → $96,380.55 (11-27) → executor 11-28 equity $96,343.65 =
  equityBeforeSlate $96,380.55 − $36.90, and $36.90 is exactly the sum of the
  five 11-28 entry costs (0.65+15.20+0.65+15.60+4.80). Account B chain
  $98.35 → $120.37 → $120.37 → $47.56 → $47.56 likewise continuous, including
  the flagged PB-2026-11-24-02 $70.65-vs-$70.00 exception, which is recorded
  as an exception in the ledger itself (the desk cron's check_form gate is
  the fix, and it is in the body).
- **R-10 T-016 disposition.** Registry table row + T-016 section + owner-
  adoption note are internally consistent and match the standing record:
  trial INCONCLUSIVE under EVALUATION-PROTOCOL-V2 (h21 0.7307 < 0.75 floor,
  inside binomial bound), adopted as standing reference variant by Jordan
  2026-11-28 on construction evidence, h21 calibration explicitly UNPROVEN,
  live formulation untouched. No cron or files/ doc contradicts this.
- **R-11 Formulation version references.** STOCK-ANALYSIS-FORMULATION.md is
  v1.2; every operational citation (both watch bodies, improvement body,
  desk body via playbook) says v1.2. v1.0/v1.1 mentions are historical
  (version history, dossier, playbook's own v1.0 versioning) — no stale
  operational reference found.
- **R-12 WATCHLIST-BUILD-STATUS.md.** Claims verified against the goal's own
  records: SITE-EVOLUTION-PATH 2026-11-29 amendment note present and matching
  (journal-only probation, no scores/P(up)/bands, alphabetical), ROADMAP note
  present, watchlist-intake-2026-11-29.md exists, watchlist_state.json exists,
  hourly cron body indeed unchanged (it runs refresh_market.py). The Nasdaq
  parser FIX entry in this file is the type-specimen fix; its regression-test
  counts are T2's to re-verify, but nothing in the file contradicts T5's
  records. AVGO implied-null is disclosed in the file itself — honest
  degradation, labeled.
- **R-13 GOAL.md** was stale (description predated the desk/site/watchlist
  system) — FIXED clerically, see §3.

---

## 3. Clerical fixes applied by T5 (living documents only)

1. **hidden_files/site-evolution/build/STATUS.md, step-25 table row.**
   Before: "RECORDED — GAP CARRIED … G1 + G2 NOT SATISFIABLE without changing
   frozen protocol terms". After: "DONE — discharged 2026-11-28 (see
   Post-program addendum below; table row aligned 2026-11-29, T5 audit)" with
   the Appendix A adoption and protocol sha256 as evidence. The addendum text
   (lines 255–256) was already correct and is untouched; no history rewritten —
   the row now carries the original disposition inside its evidence cell.
2. **GOAL.md.** Added a dated "Current scope (updated 2026-11-29, T5 audit)"
   section listing the now-live components (executor desk, improvement loop,
   hourly refresh, T-015 pilot, PIT/v2 standing, watchlist) and the five live
   crons. Original Description preserved verbatim above it.

Nothing else was edited. No cron body, no append-only record (forecast ledger,
paper ledger, trial registry, T-015 protocol, study record), and no rule
document (playbook, formulation) was touched.

## 4. Blockers / handoffs
- **C-3 is time-critical**: T-015 staging starts with the Dec 1 desk run
  (~22:15 CT tomorrow); the close-rule mismatch must be reconciled or
  disclosed to Jordan before the Dec 2 run.
- C-1 + C-2 should be fixed together (one AM/PM body update each); applying
  C-1's `--book` without C-2's scenario fix will make any run that still sends
  an "m" set fail validation loudly — which is preferable to today's silent
  bypass, but the coordinator should land both at once.
- All five proposed cron texts are in §1 for the coordinator to apply via
  cron.view → cron.update (never by editing the projection files).

## Checker verdict (T5)

Checker arm, independent re-derivation from raw artifacts (live `cron.list`
+ `cron.view` bodies, publish.py / page.html / desk_executor.py source,
protocol file hashed directly, watch.sqlite queried read-only, desk journal
read directly). Checked 2026-11-29 ~17:45 CT.

**Overall verdict: SHIP** — every High finding and every verified-clean claim
I re-derived holds. Blocking items for downstream action (not for this
report): (1) **C-3 must be reconciled or disclosed to Jordan before the
Dec 2 desk run** — it is real and time-critical; (2) **the C-4 proposed cron
text must NOT be applied verbatim** (wording/mechanism defect, below).

### Per-finding verdicts

- **Cron inventory — CONFIRMED.** My own `cron.list` (include_disabled=true)
  returns exactly the five named jobs, all enabled, owner
  `goal:nvidia-stock-watch-twice-daily`; `rbrk-paper-order-friday-reminder`
  appears 0 times in the full list.
- **C-1 — CONFIRMED.** Both live AM/PM bodies (read via `cron.view`) instruct
  `python3 ~/workspace/stocks-page/publish.py <file>` with no `--book`, and
  the payload spec's `entry` has no `forecastId`. publish.py: `main()`
  declares `--book` with no default (line 58); `publication(payload, book)`
  runs every book check only `if book is not None` (line 16), including the
  registered-edition lookup by `entry.forecastId` (lines 23–25). The desk
  path does pass it (desk_executor.py:1814). Silent bypass exactly as stated.
- **C-2 — CONFIRMED.** Both bodies specify `"scenarios": {"w": […], "m": […]}`.
  src/page.html:116 renders `w` = "1 week", `m` = "1 month". publish.py:34
  validates `w` against book horizon `1w` and `m` against `1m`. My own sqlite
  read: all 9 book editions carry horizons `1d`/`1w` only — no `1m` leg has
  ever existed in the book. Drift and consequences as stated.
- **C-3 — CONFIRMED (core claim certain; one mechanism sentence simplified).**
  My own grep/read of desk_executor.py (1,895 lines): `_t015` (line 883) is
  invoked once, under the comment "T-015 staging (protocol dates only)", and
  only emits entry/no-trade ops for sessions in `T015_SLATE` (line 141:
  2026-12-01 → MDB/Dec 4; 2026-12-02 → CRM/Dec 4, RY/Dec 18 — matching the
  protocol). There is **no** H2H close op, no first-run-after-print logic,
  and zero occurrences of hold-to-expiry/hypothetical valuation in the
  executor. The frozen protocol §Exit (read directly) requires: "Both
  families on a name close at the **first desk run after the print**, at that
  session's chain mid minus exit costs" plus the hold-to-expiry comparison
  record. Desk cron step 6 says the same. Refinement the worker understated:
  the generic open-position loop is NVDA-only (`chain_index(packet chain,
  "NVDA")`, settlement/mark math against the NVDA close), so H2H positions
  would not cleanly "ride to expiry settlement" — on Dec 2/3 they would hit
  the leg-absent defect path (mark-blocked), and any Dec 4 / Dec 18
  settlement would be computed at intrinsic vs the **NVDA** close, not the
  name's own price. RY (expiry Dec 18) is affected the same way, which the
  worker's "ride to Dec 4" sentence does not cover. This makes C-3 stronger,
  not weaker: no correct close of any H2H position is possible in the
  current executor. **Time-critical, confirmed.**
- **C-4 — CONFIRMED.** I hashed the protocol myself: full-file sha256
  `4907d051cc23a50c5e1b49a2d8fef74c05e83d467e3497f5b7f42069f28ecb30`,
  first-4,871-byte prefix `dddea5185be40b04e172b20a00ac6fb34fd5e00cb221706bac59ca3b48e94f86`
  — both exactly as recorded. Appendix A G3 text read directly: planned sum
  ≤ $3,000, hard ceiling $4,500, "The staging desk run checks this sum —
  positions already open plus positions to be staged", `excluded-for-cap`
  in T-015-STUDY-RECORD.md. Grep of desk_executor.py for
  3000/4500/portfolio-sum: zero hits; `_t015` enforces per-position
  $500/$750 only. Desk body step 6 states only the per-position caps.
  Mitigation arithmetic (6 × $750 = $4,500) correct.
- **C-5 — CONFIRMED.** Improvement body step 6 (my `cron.view`) verbatim
  instructs Sunday `fetch_data.py` then `deploy.sh`; deploy.sh rebuilds via
  build.py and PUT-redeploys the stocks-watch Worker from src/. The cited
  deployed build `a713eebdd1424c7592fd592bfd2b5149` is recorded in
  WATCHLIST-BUILD-STATUS.md:39,46. The hourly job (my `cron.view`) owns
  freshness via refresh_market.py → /api/ingest and explicitly forbids
  deploy.sh from its run — the Sunday step is the odd one out, as stated.
- **C-6 — CONFIRMED.** Projection file shows `enabled: true` for the
  2026-11-27 runonce; no such job exists in the live list (above).
- **R-1 — CONFIRMED.** Registry table (my read) runs T-000…T-012, T-015,
  T-016; T-013/T-014 exist only as sections at lines 27/31. No duplicates;
  T-000…T-016 all accounted for exactly once across table + sections.
- **R-2 — CONFIRMED.** trial-registry.md:48 link `../04-Research/ATLAS-DESK.md`;
  no `04-Research/` exists relative to hidden_files/; the live file is
  hidden_files/desk-tools/research/ATLAS-DESK.md (exists, verified).
- **R-3 — CONFIRMED, fix verified** (see clerical fixes below).
- **R-4 — CONFIRMED.** RECOMMENDATION-ROADMAP.md:3 "DRAFT for Jordan's
  approval" vs :5 "was approved by Jordan" — contradiction present as
  stated. Nov 30, 2026 is a Monday (verified by date computation).
- **R-5 — CONFIRMED.** SITE-EVOLUTION-PATH.md:25 and :39 carry the two
  quoted pre-build present-tense bullets, unscoped.
- **R-6 — CONFIRMED.** PAPER-TRADING.md:45 says run `python check_form.py`
  "from this directory" (files/); no check_form.py exists in files/; the
  live file is hidden_files/desk-tools/research/check_form.py, and the
  executor imports the same rule (desk_executor.py:892–896).
- **R-7 (frozen sections) — CONFIRMED** by my own hashes under C-4.
- **R-8 (ledger ↔ book) — CONFIRMED, stronger than claimed.** I re-parsed
  the markdown ledger independently (distribution / P(up) / band per leg)
  against watch.sqlite: **18/18 legs match on all three fields** — full
  5-bucket distributions included, not only P(up) and band. The two
  markdown-only editions are PM-001/PM-002 (2026-11-24), as stated. Book
  closes table: 2026-11-25 → 149.3, 2026-11-27 → 150.49, matching the
  ledger resolutions.
- **R-9 (paper ledger) — CONFIRMED.** Ledger chain lines verified
  ($99,830 → $99,798.65 → $99,713.25 → $96,380.55). The Nov 28 step I
  verified from the desk **journal**, not the ledger prose: equity op
  OP-8053b0a3de5ddf3d15f5 records equityBeforeSlate 96380.55,
  newEntryCosts 36.9, equity 96343.65; the five Nov 28 main entry ops'
  costs sum independently to 0.65 + 15.20 + 0.65 + 15.60 + 4.80 = $36.90.
  $96,380.55 − $36.90 = $96,343.65. ✓
- **R-10 (T-016) — CONFIRMED.** Registry table row (line 23), T-016 section,
  disposition and owner-adoption note all read directly: INCONCLUSIVE under
  EVALUATION-PROTOCOL-V2 (h21 0.730743 < 0.75 floor, inside binomial bound),
  adopted as standing reference variant by Jordan 2026-11-28 on construction
  evidence, h21 calibration explicitly UNPROVEN, live formulation untouched.
- **R-11 — PARTIALLY CONFIRMED.** Spot-derived only: every live body I read
  (AM, PM, improvement) cites formulation v1.2. I did not exhaustively
  re-grep every historical mention; nothing I read contradicts the claim.
- **R-12 — PARTIALLY CONFIRMED.** Spot-derived: WATCHLIST-BUILD-STATUS
  deployment/watchlist claims match the ROADMAP note and the live hourly
  body (runs refresh_market.py, unchanged); regression-test counts not
  re-run (worker's own scoping to T2 is honest).

### Clerical fixes (§3) — both CONFIRMED clean

1. **STATUS.md step-25 row:** now reads "DONE — discharged 2026-11-28 (see
   Post-program addendum below; table row aligned 2026-11-29, T5 audit)" and
   **preserves the original disposition inside its evidence cell**
   ("Originally RECORDED — GAP CARRIED …"). The addendum (lines 255–256) is
   intact and matches the protocol I hashed. Clerical, accurate, no history
   rewritten.
2. **GOAL.md:** original Description preserved; the added "Current scope
   (updated 2026-11-29, T5 audit)" section is accurate against my own reads
   (five live crons named correctly; watchlist MDB/CRM/MRVL/SNOW/AVGO;
   pm-reference-v2 standing, h21 unproven).
3. **No other edits:** mtimes corroborate the worker's claim — GOAL.md and
   STATUS.md both modified 2026-11-29 23:30 UTC (the audit run); the
   append-only/frozen records (forecast-ledger, paper-trade-ledger,
   trial-registry, T-015 protocol) and the cron projection files all carry
   earlier mtimes from their own runs, none from the audit window. No cron
   body was changed (all five live bodies still contain the defects
   reported, which is itself proof they were not silently fixed).

### Proposed cron-body changes — judgment

- **C-1 text — SOUND, apply as written (both bodies).** The forecastId
  pattern `NVDA-<YYYY-MM-DD>-AM-001` matches the book's actual edition IDs;
  the `--book` path is the real watch.sqlite; register-then-publish ordering
  fixes the current publish-before-register order; no frozen section touched.
- **C-2 text — SOUND as the interim fix.** With `m` absent, publish.py skips
  that horizon's check (lines 36–38) and page.html:313 renders an explicit
  "published no 1-month scenarios" message instead of stale data. One
  overstatement in the proposal's rationale: publish.py validates snapshot,
  scenarios and fan only — the payload's legacy `ledger` override rows are
  NOT horizon-checked (the book-derived `forecastBook` rows injected in
  book mode are the checked surface). The fix itself is unaffected.
- **C-4 text — PARTIALLY DEFECTIVE, do not apply verbatim.** The reporting
  half (sum + report both caps) correctly implements G3's missing check.
  Two defects: (a) "positions already open plus the six slate positions"
  double-counts after Dec 1 — the slate total is six (2 open + 4 to stage
  on Dec 2), not open-plus-six; G3's own wording is "already open plus
  positions to be staged". (b) "do not stage the excess family" names no
  mechanism: the executor stages from T015_SLATE whenever a chain is in the
  packet, so the only lever the run actually has (withholding a chain)
  produces a "no frozen chain" no-trade, not an `excluded-for-cap` record.
  Coordinator: repair the wording and name the mechanism before applying.
  (In practice the check can never trip the hard ceiling — 6 × $750 =
  $4,500 exactly, never over — so this is a reporting-fidelity fix, not a
  safety gate.)
- **C-5 text — SOUND.** Removes the redeploy vector, references only live
  things (refresh_market window, /api/data), preserves the rest of the
  Sunday audit. Minor note: on Sundays the freshest data is Friday's close
  by design of the Mon–Fri window; the text's "against the window" phrasing
  covers this.
- **C-3 — no text proposed: correct call.** A body-only edit cannot fix an
  executor gap, and amending the body to match the executor would silently
  amend a frozen protocol.

### New issues found by the checker (missed by the worker)

- **N-1 (Low, latent — matters when C-1 lands):** publish.py's fan check
  (lines 41–45) maps the fan label "1 month" to horizon `1m`; the book has
  no `1m` leg, so `band80` compares against `None` and **any** 1-month fan
  point in a payload will hard-fail validation once `--book` is supplied.
  The AM/PM bodies' fan spec does not enumerate labels, so a run could emit
  one. When the coordinator applies C-1, the same edit should constrain fan
  labels to "1 day" / "1 week" (the registered horizons).
- **Checked and cleared (not a finding):** the improvement cron's step-5
  publish also omits `--book`, but its payload kind is `improvement`, not
  `brief` — publish.py's book checks apply only to briefs, so this is not
  the C-1 defect. The worker's scoping of C-1 to AM/PM only is correct.
