# Swarm Audit 2026-11-29 — AUDIT REPORT

**Order:** Jordan, 2026-11-29 17:25 CT — "pick through our system with a fine tooth comb, find any other issues like the one just found and fix it."
**Scope:** the whole stocks system — site & Worker (stocks.wardenlog.org), data pipeline, desk & forecast machinery, PIT replay build, crons & records.
**Method:** five subsystem teams in parallel, each swept for the silent-degradation class (below) plus general correctness defects; every fix carries a regression test; every team's work was verified by an independent checker arm with do-not-ship authority, working from raw artifacts with its own probes. The coordinator additionally re-verified the load-bearing claims itself (live /api/data read, frozen-file hashes, desk-suite run).
**Team files (full evidence):** T1-findings.md · T2-findings.md · T3-findings.md (incl. the C-3/C-4 fix addendum §7) · T4-findings.md · T5-findings.md — each with its checker's bylined verdict appended. Fixtures: fixtures/ (14 live payload shapes). Checkpoint log: STATUS.md.

## Class-sweep verdict

**The silent-degradation class was present in every subsystem swept — the Nasdaq parser was not an isolated case.** Fresh instances of the exact pattern (data dropped, misread, or mislabeled with no error) were found and fixed in the site renderer (a Stale badge that could never fire), the data pipeline (three High instances, one a direct sibling of the type specimen: a drifted chain header silently pricing a *later* expiry as the expected move), the desk executor (settlements silently booked at $0 exit cost; the published payload silently losing the entire human ledger history), the PIT build (the outcome resolver bypassing its own evidence gate; receipts "recomputing" the standing variant's bands with the retired v1 construction), and the cron layer (the edition path silently bypassing the book validation that exists to prevent the PM-002 defect). Every in-scope instance found is fixed and regression-tested; every fix is checker-verified SHIP.

## Totals

59 numbered findings across the five registers (plus 7 verified-clean record checks and 1 informational verified-correct):

| Severity | Count | Fixed | Needs-disclosure | Recommendation / note only |
|---|---|---|---|---|
| Critical | 1 (C-3) | 1 | 0 | 0 |
| High | 13 | 9 | 1 (T3-F6) | 3 (T1-F03, C-1, C-2) |
| Medium | 23 | 17 | 2 (T3-F7, T2-F11) | 4 |
| Low | 21 | 6 | 1 (T3-F8) | 14 |
| Informational | 1 (T2-F8) | — | — | verified correct |

Checker verdicts: **T1 SHIP · T2 SHIP · T3 SHIP · T4 SHIP · T5 SHIP · C-3/C-4 fix SHIP (for the Dec 2 run).** No checker refuted any finding of substance; the corrections they did make are recorded in §6.

## Findings register

Disposition key: **FIXED** = code fix + regression test, checker-verified · **ND** = needs-disclosure (listed in §5; history untouched) · **REC** = recommendation only (out of audit scope or owner decision) · Full evidence, root cause, and verification for every line: the team file named.

### T1 — Site & Worker (T1-findings.md) — 16 findings
| ID | Sev | Finding | Disposition |
|---|---|---|---|
| F-01 | High | 1-month scenarios blank the card — live `scenarios.m` absent/null threw in `drawScen`, silently emptying the card | FIXED + deployed (guard + explicit "no 1-month scenarios" note) |
| F-02 | High | "Stale" could never trigger when the whole refresh pipeline stalls (staleness measured only against the last chart bar, which freezes too) | FIXED + deployed (wall-clock term, >5 days ⇒ Stale; bound verified above the longest legit ~96h gap) |
| F-03 | High | POST /api/publish has no content schema — any override shape is stored and rendered (live proof: a ledger row carrying `pUp: 52` vs the book's 0.52) | REC — enumerating legitimate desk payloads sits behind the frozen cron flows; page-side hardening landed instead (F-08/F-09). Needs its own job |
| F-04 | Med | Market snapshot replaced the edition snapshot wholesale, silently dropping after-hours, avg volume, market cap, target, next-earnings | FIXED + deployed (merge only when price+prevClose match — same session) |
| F-05 | Med | Freshness line labeled a close price "as of … 9:30 AM ET" (the bar's open stamp) | FIXED + deployed ("as of session of Fri, Nov 27, 2026") |
| F-06 | Med | Ingest accepted any inner shape for snapshot/tape/peers/expMove (string prices would render as $NaN) | FIXED (boundary validation; real refresh shapes verified still accepted) |
| F-07 | Med | Impossible calendar dates (`2026-02-30`) passed ingest regex, silently rolled over in page Date parsing | FIXED (rejected at the boundary) |
| F-08 | Med | Ledger P(up) rendered percent-shaped values as 5200% (dormant live — bad row shadowed by the book, never displayed) | FIXED (`pupPct` normalizes both shapes; band-order checks) |
| F-09 | Low | `fmt()` printed "NaN"/"Infinity" literally | FIXED |
| F-10 | Low | Tape rendered a null change as "▼ 0.00%" | FIXED |
| F-11 | Low | Drawdown hover date depended on the viewer's timezone | FIXED |
| F-12 | Low | `build.py` assert omitted the `__RESEARCH__` placeholder | FIXED |
| F-13 | Low | Expected-move horizons silently shrink when the market block is live | Note only |
| F-14 | Low | Watchlist partial/block freshness gaps | Note only |
| F-15 | Low | Charts "Unavailable" badge vs baked chart display | Note only |
| F-16 | Low | Process notes (deploy.sh lacks a test gate; refresh `ts_label` omits close time — producer side) | REC |

### T2 — Data pipeline (T2-findings.md) — 11 findings
| ID | Sev | Finding | Disposition |
|---|---|---|---|
| F1 | High | Watchlist block `sourceObs` was a fetch time: Friday closes re-stamped "fresh" on every weekend refresh (verified live: block stamped Sun 23:15 UTC, prices Fri 14:30 UTC) | FIXED (block sourceObs = newest priceAsOf; post-fix refresh verified; first corrected block lands with the Nov 30 session) |
| F2 | High | Earnings sweep read HTTP-200 error bodies / wrong-day payloads as empty calendar days and cached the false no-match for 20h | FIXED (`earnings_rows()` validator; abort with no cache write; legit empty days preserved) |
| F3 | High | Chain parser silently dropped an expiry group whose header date format drifted and priced a LATER expiry as the expected move (drifted Dec 4 header → published 1M 12.0% from Dec 11) — direct sibling of the type specimen | FIXED (fails loud: unavailable; wrong-group merging also fails loud) |
| F4 | Med | Spot outside the strike range priced the edge strike as "ATM" (live limit-400 truncation: MDB 468 records vs 400 rows) | FIXED (strike bracketing required) |
| F5 | Med | `"nan"`/`"inf"` quote strings parsed as numbers, producing a NaN straddle | FIXED (treated as placeholders) |
| F6 | Med | `conv_generic` had no symbol check — a wrong-ticker payload would be mislabeled as the requested symbol | FIXED |
| F7 | Med | `fetch_charts` lacked `fetch_data.main`'s completeness guards — truncated history would silently publish | FIXED |
| F8 | Info | Weekend crossed ATM quotes (NVDA 150C 3.45/3.35, AVGO) correctly badge implied moves unavailable rather than fabricating a number | Verified correct — the guard working |
| F9 | Med | One malformed forecast-book edition (missing `band80`) crashed the whole refresh via uncaught KeyError | FIXED |
| F10 | Low | Group: non-atomic watchlist cache write; session-days-only earnings scan; fan-point labels not mapping to a known horizon silently skipped by publish.py's band check (same root as checker's N-1, §6) | REC |
| F11 | Med | priceAsOf/sourceObs are 09:30 ET *open* stamps attached to *closing* prices (Yahoo `meta.regularMarketTime` is the true close, 3.5–6.5h later) | ND — fix needs T1 coordination on display semantics; flagged, not changed |

### T3 — Desk & forecast machinery (T3-findings.md) — 9 findings + C-3/C-4 fix (§7)
| ID | Sev | Finding | Disposition |
|---|---|---|---|
| F1 | High | Settlement silently booked **$0 exit cost** when a position's final quote was absent from the frozen chain (probe: net overstated by $18.45, no error) | FIXED (recorded `settle-blocked` exception; recorded-exitCost settlements unaffected) |
| F2 | High | `build_payload` dropped the **entire human ledger base** once executor lines were appended — published payload history collapsed to 2026-11-28 only | FIXED (human parse wins) — see ND interaction with F6/F7 in §5 |
| F3 | High | Default `publish.py` path resolved via `parents[4]` to a nonexistent directory; every default outbox drain failed (masked by the identical local forecast_book copy) | FIXED (existence-checked resolver) |
| F4 | Med | `_expiry_for_target` let HEDGE/INC/Account B enter on the session-day expiry that ruling D-4 rejects for proposals | FIXED (session-aware; None ⇒ recorded no-trade) |
| F5 | Med | **test_watch.py import failure (the known baseline defect)** — both copies died at import; root cause: header paths from the legacy Astra export layout (`03-Paper-Trading`, `04-Research`) that no longer exist after flattening | FIXED in both copies (existence-checked candidate paths) — **suite now runs: 10/10 OK in both copies**, no latent failures behind the import error |
| F6 | High | Pending outbox op OP-ce98a2b3ab1f7fb9cc29 **can never deliver**: its hash is frozen over the whole payload at apply time; any ledger append or code fix (F2 changed it: recorded `10875fc1…` vs rebuilt `22050703…`) bricks it permanently. It **cannot double-post** (hash gate fires before publishing). Refusals are never journaled — drain stdout only | ND — recommend superseding with a fresh publication (never edit the outbox) + owner ruling on hash scope/journaling |
| F7 | Med | The **Saturday 2026-11-28 desk run duplicated the Nov 27 slate** (executor has no session-validity gate; the packet `calendar` field is never read): 5 duplicate entries, $36.90 costs; journal/ledger equity $96,343.65 | ND — owner decision on disposition; history untouched. Checker correction: the live site *now* shows $96,343.65 too (see §5) |
| F8 | Low | Executor `stock_cost` gives $5.11 for the BH entry vs the ledger's booked $5.00 (playbook "≈$0.02/sh" + impact) | ND — canonical figure needs an owner ruling; walks reconcile via carried entryCost |
| F9 | Low | Residual silent-fallback cluster in executor exception handling + the desk suite's hardcoded forecast-row-count test now fails on append-only growth (18 ≠ 12 — fixture drift, not a code defect) | REC (make the count test relative; disposition the fallback cluster) |
| C-3 | **Crit** | Desk executor had **no H2H close logic at all** and its generic mark/settle loop was NVDA-only — the frozen T-015 protocol's Dec 2/3 closes (MDB, then CRM/RY, at each name's own chain mid minus exit costs) were impossible; positions would have been marked against NVDA or blocked | **FIXED** (dedicated arm; §7 of T3-findings.md): per-name `_t015_position_ops`, protocol closes with 1×/2×/3× net P&L, 50%-of-max-profit early close, expiry settlement vs the name's own close, missing chain ⇒ loud close-blocked, hold-to-expiry hypotheticals provably inert. Checker hand-verified the MDB fixture close (net1x −$374.30, exact) and poisoned-chain probes. **Residual:** nightly packets must carry the new fields — see §7 actions |
| C-4 | Med | Appendix A G3 portfolio cap ($3,000 planned / $4,500 hard) was checked by nobody (also T5 C-4) | FIXED at the executor layer: planned tier flags `capPlannedExceeded`, hard-ceiling excess recorded excluded-for-cap, never oversized or re-struck. (The cron text proposed by T5 for this was checker-judged defective and was NOT used) |

### T4 — PIT build (T4-findings.md) — 10 findings
| ID | Sev | Finding | Disposition |
|---|---|---|---|
| T4-1 | High (latent) | `book.ingest_outcomes_from_archive` ingested reconstructed-grade and quarantined same-sequence-conflict closes as outcomes, bypassing the archive's qualified-read gate | FIXED (filter in book.py + regression test) |
| T4-2 | Med (latent) | `archive.visible_facts` broke identical-value ties on surrogate `fact_id` — the winner's eligibility flipped with ingest order, contradicting its own contract and leaking into slice hashes | FIXED (content tie-break) |
| T4-3 | Med | Fact grades were caller-asserted: a fact citing `reconstructed` evidence could be admitted as `timestamp_verified`; eligibility could precede its evidence's own bound | FIXED (grade/bound binding enforced at ingest when evidence is cited) |
| T4-4 | Med | `book.restart()` couldn't see leg/outcome tampering (`state_hash` covered only issue/score JSON) | FIXED (backward-compatible consistency cross-checks; recorded hashes incl. T-016's still verify; tamper probes raise) |
| T4-5 | Med | `receipt.py` always recomputed bands with the **v1 construction** — the standing v2 variant's receipts "recomputed" to the wrong band with no mismatch flag; Phase 3/T-016 slices not found at all | FIXED (rule-dispatched, `match:` flag, slices-phase3 lookup; verified match: True on real T-016 and Phase 3 origins) |
| T4-6 | Med (latent) | Statistics adapter assumed `update_action`/price sign: action=99 and a −$5.00 price were both ingested as closes in probes | FIXED (recorded anomalies, never ingested; Deletes still tombstone) |
| T4-7 | Low | Calendar tape-stamp heuristic can't distinguish a same-day-morning publication | REC (correct for every real session; changing it would break the decided dual-eligibility design) |
| T4-8 | Low | Archive seal doesn't digest the evidence table | REC (provenance-only; extending it would invalidate the recorded seal) |
| T4-9 | Low | Adapter Delete tombstones the whole session key ignoring `ts_ref` | REC (0 Deletes in the pull; fail-safe direction) |
| T4-10 | Low | EDGAR pilot `day_verified` bound is the acceptance instant | Already disclosed in the Phase 2 record; filings never enter scoring |
| — | — | **Zero needs-disclosure:** checker independently censused the sealed archive (3,522 facts: 0 reconstructed, 0 quarantined, 0 tombstones, 0 conflicts, 0 multi-version; 3,524 decoded records all update_action=1, 0 Deletes) — none of the fixed defects' triggering shapes exist in the real data, so **no Phase 3 or T-016 number changes** | Verified |
| — | — | v2 standing-variant audit: every live reference names pm-reference-v2; all v1 references are historical/frozen/fixture; stocks-page has none. v1 artifacts byte-untouched (12 hashes re-verified, seal `b5485a20…` verify True). Coordinator applied T4's clerical recommendation: a standing-variant pointer line in pit-replay/build/STATUS.md | Done |

### T5 — Crons & records (T5-findings.md) — 12 findings + 1 checker finding
| ID | Sev | Finding | Disposition |
|---|---|---|---|
| C-1 | High | AM/PM cron bodies run publish.py with no `--book` and no `forecastId` in the payload spec — the entire 1B book-validation layer (the PM-002 pairing fix) is silently bypassed on the edition path; the desk path does it correctly | REC — exact replacement publish paragraph proposed in T5-findings.md (checker-judged sound), **with the N-1 amendment below**; cron bodies are user jobs, changed only on the owner's go |
| C-2 | High | AM/PM scenario payload spec is pre-v1.2: it publishes `w`/`m` (1-week/1-month per page.html) while editions, ledger, and book carry only 1-day/1-week — the 1-day scenarios never publish as scenarios; any `m` set is unregistered (this is the data-side root of T1 F-01) | REC — interim cron text proposed; the structural choice (publish a real 1-month set vs retire the `m` view) is a product decision. T1's page guard already prevents the crash |
| C-3 | High→Crit | Desk cron + frozen protocol require H2H closes the executor didn't perform | FIXED via T3 (see C-3 above) |
| C-4 | Med | G3 cap checked by nobody | FIXED at the executor layer (see C-4 above); proposed cron text rejected by checker — do not apply |
| C-5 | Low | Improvement cron's Sunday step still runs the pre-1A refresh/deploy route (a redeploy vector) | REC — proposed text checker-judged sound |
| C-6 | Low | Orphan projection file (rbrk runonce; no live job) | REC — delete the projection or reinstate deliberately |
| R-1 | Med | Trial registry summary table omits T-013/T-014 rows (full entries exist as sections) | REC — append-only erratum text proposed in T5-findings.md |
| R-2 | Med | Registry contains a dead cross-reference (`../04-Research/ATLAS-DESK.md`) | REC — erratum text proposed |
| R-3 | Med | Build STATUS step-25 row contradicted its own Appendix A addendum | FIXED (clerical, by T5 worker; checker-verified) |
| R-4 | Low | RECOMMENDATION-ROADMAP status header contradicts itself | REC |
| R-5 | Low | SITE-EVOLUTION-PATH Diagnosis still speaks in the pre-build present tense | REC |
| R-6 | Low | Playbook's stated check_form.py location is stale | REC |
| N-1 | Low (checker) | publish.py's fan check maps label "1 month" → horizon `1m`, which the book lacks — once C-1's `--book` lands, any 1-month fan point hard-fails validation. The C-1 cron edit must also constrain fan labels to "1 day"/"1 week" | REC — folded into the C-1 action in §7 |
| — | — | Verified clean (7 checks): all 5 live cron jobs enabled/correctly owned/delivered with every referenced path existing and projections matching live bodies; forecast ledger ↔ watch.sqlite 18/18 legs (checker re-derived, incl. distributions and bands); paper-ledger equity chain reconciles at every line; T-016 disposition + owner adoption of v2 recorded correctly; formulation cited as v1.2 consistently; watchlist build claims check out; market-refresh cron clean. GOAL.md gained a dated current-scope section (clerical, checker-verified) | Verified |

## Class-sweep coverage list

Every parser / fetcher / transform / validator in the system, named, with its verdict. (Full tables: §1 of each team file.)

**T1 — Worker & page (26 components).** Clean: ingest auth + token separation; fresh-envelope validation; null-data⇔unavailable rule; `validOhlcvRows`; FeedStore sourceObs idempotency; /api/data reconcile (`horizonRows`, fan-null, chart selection); SEED fallback; `drawPrice`/`mergedDaily`/MA alignment; `drawFan`; `drawLayers`/`drawGauge`; `renderPaper`/`renderPaperB`/`renderT015`/`renderFeed`. Defects (all fixed except F-03): watchlist date validation (F-07), forecastMeta validation (F-07/F-08-adjacent), snapshot/tape/peers/expMove inner payloads (F-06), /publish content schema (F-03, REC), `fmt`/`money` (F-09), snapshot selection (F-04), `freshHTML` badges (F-02/F-05), `renderWatchlist` (F-02), `drawScen` (F-01), `renderLedger` P(up) (F-08), tape renderer (F-10), `drawDD` hover (F-11). Noted only: `drawExpMove` horizon shrink (F-13), `drawPeers` all-zero divide-by-zero (no live path).

**T2 — Pipeline (16 components).** Defects fixed: Nasdaq chain parser `_exp_move_core` (F3/F4/F5), earnings-calendar parser (F2), watchlist block assembly (F1), `conv_generic` (F6), `fetch_charts` (F7), forecast-meta builder (F9). PASS: watchlist cache (with F2 fix), Yahoo `fetch_data.conv`, implied-move computation, snapshot/tape/peers assembly (note in F10), session/date handling vs `us-equity-sessions.json` (verified against Thanksgiving + early close), HTTP publish/verify seam (fails loud), string→number re-parse audit (only Nasdaq string quotes, now non-finite-safe). PASS with Low: publish.py checks (F10 fan labels). Mixed: staleness semantics (F1 fixed; F11 open). **Finnhub: NOT PRESENT in pipeline code (grep-verified)** — editions' Finnhub figures come from agent search tools, as recorded in the path doc.

**T3 — Desk & forecast (17 components).** PASS: apply idempotency, commit ordering + crash recovery, proposal validation (D-2/D-3/D-4) with shadow_compare 26/26, cost arithmetic by hand re-derivation (one $0.11 note = F8), `check_form.py` gate (identity + caps exact), forecast_book scoring (RPS/Brier/Winkler/coverage/Murphy hand-verified), book immutability/lookahead guards, both forecast_book.py copies byte-identical (no divergence defect), shadow_compare harness. Defects: outbox drain design (F6, ND), settlement exit costs (F1, fixed), payload derivation (F2, fixed), expiry selection (F4, fixed), test_watch copies (F5, fixed), default publisher path (F3, fixed), Nov 28 packet state (F7, ND).

**T4 — PIT build (14 components).** Clean: `paths.py`, `clock.py`, `scoring.py`, `worker.py` v1 (frozen as-built; its band is the recorded D1 defect, superseded), `worker_v2.py` (frozen; diff re-verified = exactly the 3 recorded hunks), `dbn_stat_reader.py` (as written; live re-verification blocked, §8), fixtures/consumers. Defects fixed: `archive.py` (T4-2/T4-3), `book.py` (T4-1/T4-4), `receipt.py` (T4-5), `statistics_adapter.py` (T4-6). Limits noted: `calendar.py` heuristic (T4-7), seal scope (T4-8), adapter Delete semantics (T4-9), EDGAR bound (T4-10).

**T5 — Crons & records (5 live jobs + 1 orphan projection + 10 record checks).** Clean: market-refresh hourly (fully), all jobs' ownership/delivery/paths/projection-match, ledger↔book 18/18, paper equity chain, T-016 adoption records, v1.2 citations, watchlist records. Defects: AM/PM bodies (C-1, C-2), desk body (C-3 — fixed executor-side), improvement body Sunday step (C-5), orphan projection (C-6), registry table/link (R-1/R-2), STATUS/GOAL/roadmap/path/playbook staleness (R-3 fixed; R-4/R-5/R-6 REC).

## Test-suite state, before → after

| Suite | Before | After |
|---|---|---|
| stocks-page node (worker/ingest/page/build) | 25 pass / 1 skip | **36 pass / 1 skip** (same pre-existing Chromium skip) |
| stocks-page python (freshness etc.) | 36 pass | **37 pass** (coordinator re-ran: OK) |
| test_pipeline_shapes.py (new, T2) | — | **17 pass** |
| Live-payload fixtures | 0 | **14 filed** (audit-2026-11-29/fixtures/) |
| Desk executor suite | 31 tests, 2 failures | **40 tests, 1 failure** — the remaining failure is the hardcoded forecast-row-count fixture drift (T3-F9, REC), not a code defect (coordinator re-ran: 40 tests, FAILED failures=1, the known item) |
| test_watch.py (both copies) | **0 tests — import error ×2** | **10/10 OK in both copies** |
| shadow_compare | 26/26 MATCH | 26/26 MATCH, 0 rule gaps |
| PIT build/tests | 109 OK | **116 OK** (7 new T4 regression tests; checker re-ran discovery: 116 OK) |
| PIT adapter scripts | — | census-fixes + ingest-validation PASS |

## What shipped

- **Live site:** T1 fixes deployed via deploy.sh — deployment identifier `fcb14867a993470d893d118bb726f530` (REPORTED id; the checker verified the live `/` page is byte-identical to the audited source and /api/health answers v1.2). Post-deploy /api/data verified field-by-field: **no published number changed** (spot 150.49; forecast rows 0.52/[138,165] and 0.47/[124,173]; Policy-Risk 72 — coordinator re-verified).
- **Pipeline (VM code, no deploy):** refresh_market.py / fetch_data.py fixes live in the hourly refresh path; post-fix refresh ran clean and republished with no number changes.
- **Desk executor (VM code):** F1–F5 fixes + the C-3/C-4 T-015 machinery. No live desk apply was run by the audit; the next scheduled desk run (Nov 29, 22:15 CT) is the first to execute the new code.
- **PIT build (VM code):** T4-1..T4-6 fixes; frozen files and real books/archives untouched (hash-verified).
- **Records:** build/STATUS.md step-25 row + GOAL.md scope section (T5 clerical), pit-replay/build/STATUS.md standing-variant pointer (coordinator, per T4 REC), coordinator erratum in T2-findings.md (one wrong timestamp in F1's note; conclusion unchanged).

## §5 — Needs-disclosure register (nothing here was silently fixed)

1. **T3-F6 (High) — the pending outbox op can never deliver.** OP-ce98a2b3ab1f7fb9cc29 (the Nov 28 desk publication) is permanently undeliverable: its payload hash was frozen at apply time and the F2 fix changed what the payload builder produces. It cannot double-post. **This corrects what Jordan was told Saturday night** ("the next run drains the pending outbox") — it will not drain, ever. Recommended: supersede it with a fresh publication from current code (which also repairs item 2's history shape) and get an owner ruling on the outbox hash scope + journaling of drain refusals.
2. **T3-F7 (Medium) — the Nov 28 desk run duplicated the Nov 27 slate.** Five duplicate entries ($36.90 costs) sit in the desk because the executor had no session-validity gate (a Saturday packet staged a full slate for the Nov 30 expiry). The journal/ledger equity is $96,343.65 *including* the duplicates. The T3 checker's live read (~17:40 CT today) shows the site now also displays $96,343.65 (asOf "Sat, Nov 28", 23 open rows) — **but with the pre-F2-fix collapsed history (0 closed rows vs the 3 the corrected builder produces)**, and it did not arrive via OP-ce98 (still pending); which publish route landed it during the audit window is UNKNOWN. Owner decision needed: keep or reverse the duplicate positions (the ledger itself is append-only and untouched), and approve the fresh publication from item 1 to restore the full history.
3. **T3-F8 (Low) — BH entry cost $5.11 (executor) vs $5.00 (booked).** A playbook-wording vs arithmetic difference ("≈$0.02/sh" + impact). Canonical figure needs an owner ruling; nothing was changed.
4. **T2-F11 (Medium) — price stamps are open stamps on closing prices.** priceAsOf (and watchlist sourceObs semantics) use the daily bar's 09:30 ET open timestamp for a closing price, understating data age by 3.5–6.5h wherever ages are computed. Display/freshness semantics only; the fix needs a coordinated T1+T2 change and is proposed, not applied.
5. **T2-F1 transition (minor) — watchlist freshness was fetch-stamped all weekend.** Until the Nov 30 session bar lands, the stored watchlist block still carries the old fetch-time stamp; no price or implied-move number was ever wrong — only the freshness label overstated recency on Sat/Sun refreshes.

## §6 — Checker corrections and caveats (recorded, not smoothed over)

- T1 checker: F-01's evidence wording — live `scenarios.m` is **absent**, not null; the deployed guard handles both. Also noted: snapshot validation still accepts an empty `{}` snapshot / unknown extra keys (degrades to dashes; belongs with the F-03 schema job), and a theoretical F-04 edge (two consecutive sessions with identical price *and* prevClose could merge an edition tsLabel — no wrong price can result).
- T2 checker: one wrong number in the worker's own F1 note (a transition timestamp) — corrected by coordinator erratum in T2-findings.md; conclusion unchanged. The T2 checker explicitly did **not** independently probe F6/F7/F8/F9/F10 (their suites re-ran green and nothing read contradicts them) — that is a stated coverage caveat on those five items.
- T3 checker: F7's site-side premise corrected (see §5.2). Also observed mid-check: the C-3 arm's tests landed concurrently (suite 35→40) with a transient failure inside the new test that the C-3 checker later verified passing in the final state.
- T5 checker: C-4's proposed cron text was judged **defective** (double-counts the slate after Dec 1; names no mechanism the executor had) — it was not applied anywhere; the executor-layer fix supersedes it. C-1/C-2/C-5 proposed texts judged sound as written (C-1 with the N-1 amendment).
- Coordinator process note: one duplicate C-3 arm was spawned in parallel by a routing overlap and was closed by the coordinator once the fix had landed, to prevent conflicting edits to desk_executor.py. No conflicting edit occurred (checker verified append-only records and file states).

## §7 — Actions that remain (owner decisions, in priority order)

1. **Before the Dec 2 desk run (time-critical): amend the desk cron's packet instructions** so nightly packets carry the executor's new T-015 fields: `t015Chains` (MDB on Dec 2; CRM/RY on Dec 3), H2H `openPositions` with legs/debit/entryCost, and `t015ClosedPositions` + expiry-session chains on Dec 4 / Dec 18. Failure mode without it is safe but off-protocol: closes record loud `close-blocked` exceptions and slip a day, and the schedule is session-keyed, so recovery needs a protocol amendment. Recommended addition: a Dec 2 preflight check on the staged packet for `t015Chains.MDB` + both MDB positions complete. (Cron bodies change only via cron tools on the owner's go; the executor side is done and checker-SHIPped.)
2. **F6/F7 disposition (owner):** approve a fresh desk publication superseding OP-ce98 (restores full site history), rule on the duplicate Nov 28 slate (keep or reverse), and rule on the outbox hash-scope/journaling design.
3. **Cron text updates (owner go, texts ready):** C-1 (AM/PM publish paragraph with `--book` + `forecastId`, **plus** the N-1 fan-label constraint), C-2 interim scenario text (+ the product decision on the 1-month view), C-5 (improvement cron Sunday step). C-4's text is withdrawn (superseded by the executor fix).
4. **F-03 as its own job:** a content schema for /api/publish (enumerate legitimate desk payloads first; the four cron flows stay frozen until that job designs around them).
5. **Registry errata (append-only):** R-1 (T-013/T-014 table rows) and R-2 (dead link) — erratum texts are drafted in T5-findings.md, ready to append.
6. **Small items:** T3-F9 (relative count test + fallback-cluster disposition), T3-F8 ruling (with item 2), R-4/R-5/R-6 doc staleness, C-6 orphan projection, T2-F10 group, T4-7..T4-10 (accepted as documented limits unless the owner directs otherwise).

## §8 — Limitations of this audit

- The PIT dual-decoder live agreement re-check could not be re-run: the Databento venv in /tmp no longer exists and `zstandard` is not importable, so `test_synthetic_dbn.py` cannot execute. Standing evidence is the frozen decode summary (official+fallback agree, 3,524 rows) plus the checker's exact census reproduction from frozen rows. No Databento interaction was attempted (hard limit).
- The T2 checker's probe gap on F6–F10 is stated in §6.
- Market was closed throughout (Sunday): live-payload verification used Friday Nov 27 closes and weekend payload shapes — which are themselves part of what was tested (staleness, crossed quotes), but intraday live-shape behavior will first be exercised by Monday's sessions and refresh runs.
- Cron bodies were audited and fixes proposed, not applied (owner-job rule). The desk cron's T-015 packet contract (action 1) is the one place where a body change is on the critical path for Dec 2.

*Coordinator verification stamps: frozen T-015 protocol sha256 `4907d051…` re-computed by the coordinator and matched; PIT protocol v1 full-file `e49bf0ce…` matched its recorded value; live /api/data re-read by the coordinator post-deploy (values in §"What shipped"); desk suite re-run by the coordinator (40 tests, 1 known failure).*
