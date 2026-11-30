# Fix Program 2026-11-29 — Completion Report

**Order:** Jordan, 2026-11-29 18:02 CT — the audit package approved verbatim, plus "Fix all issues fully."
**Scope:** every open item in AUDIT-REPORT.md (the §7 actions and every REC / note-only / needs-disclosure disposition in the register).
**Method:** five worker arms (cron / desk / pipeline / site / records+PIT) + three independent checker arms with do-not-ship authority (CK-A cron+desk, CK-B pipeline+site, CK-C cluster-6 register sweep). Every checker re-derived its claims from live systems, raw records, fixtures, and its own test runs — no worker report was taken as evidence. The coordinator additionally re-verified the frozen T-015 hash and the final live state firsthand.
**Checker verdicts: CK-A SHIP ×3 areas · CK-B SHIP ×4 areas · CK-C SHIP overall. Nothing was refuted; no redo was required anywhere.**

## Cluster 1 — The package

**(a) Desk cron packet contract (C-3 cron side).** `nvidia-paper-trades-daily` gained one paragraph at the end of step 6 (nothing existing removed): packets must carry `t015Chains.MDB` on Dec 2, `t015Chains.CRM`/`RY` on Dec 3; H2H `openPositions` complete (legs, debit, entryCost, symbol, entrySpot, impliedMovePct, maxRisk); `t015ClosedPositions` + expiry-session chains on Dec 4 (MDB+CRM) and Dec 18 (RY); a Dec 2 preflight on the MDB fields; and a session-validity instruction (packet only for a real session; non-session day → no slate). Applied via cron.view → cron.update (full body) → cron.view read-back; CK-A re-read the live body and confirmed every element, and confirmed **no** C-4/G3 cap text was added (grep: 0 matches).

**(b) Reversal of the Nov 28 duplicates (T3-F7).** Append-only, via a new executor `reversal` op kind that cites the reversed op: OP-005be9fe2935bb585c35 (DIR ← OP-6274ab8f…), OP-790ef4791bbcbb9f0454 (TWIN ← OP-0708879e…), OP-4f6d2dd01d638fe3903e (VOL ← OP-b13e2fba…), OP-5aadbdcb87878607e561 (D1 ← OP-86f9543a…), OP-f1ee0aec049c15df20df (HEDGE ← OP-fafca3de…), plus OP-4c86591ad69cef22c45d (EQUITY restatement). Reversed entry costs sum to exactly $36.90 (CK-A's arithmetic). No journal or ledger line was edited or deleted: journal 32 → 42 lines (exactly the 10 new records), ledger `(op OP-)` lines 32 → 39. Account B untouched. History honestly retains Nov 28 at $96,343.65 (as booked) and Nov 29 at $96,380.55 (restatement).

**(c) OP-ce98 supersession + fresh publication (T3-F6).** A `superseded` record for OP-ce98a2b3ab1f7fb9cc29 was **appended** to desk-outbox.jsonl (the original pending line is byte-unedited — CK-A confirmed, frozen hash `10875fc1…` intact). Fresh publication op **OP-90fcf0addee0ea670453** was minted from post-reversal state, applied, and drained → delivered, read-back reconciled.

**Final desk state (coordinator's own live read at close):** main equity **$96,380.55**, **18 open** (Nov 24–27 slate only, zero Nov 28 positions), **3 closed** (PT-2026-11-24-06 −$314.45, PT-2026-11-25-05 −$205.80, PT-2026-11-26-05 −$205.80 — history restored), paperB **$47.56** (cash $4.35, 2 open), forecastBook 18 rows intact, spot $150.49, Policy-Risk 72.

## Cluster 2 — Cron texts C-1, C-2, C-5

- **AM + PM bodies (C-1 + C-2 + N-1, landed together as the audit checker required):** register-before-publish ordering; `forecastId` (`NVDA-<date>-AM-001` / `-PM-001`) in the payload spec; publish via `publish.py --book …/forecast-book/watch.sqlite`; validation error → fix the payload, never the book, re-run once. Scenarios now carry **only** `"w"` = the registered 1-week scenarios; no `"m"` set may be published. Fan labels constrained to "1 day" / "1 week" (N-1). CK-A confirmed all six sub-claims in both live bodies and that the formulation steps and Adviser Addendum are substantively unchanged; schedules, delivery, owner unchanged on all four jobs.
- **Improvement body (C-5):** the Sunday step no longer runs fetch_data.py/deploy.sh (they appear only in a "Do NOT run" sentence); it verifies freshness from /api/data against the Mon–Fri 07:00–22:00 CT hourly window and reports stale blocks as findings. CK-A confirmed by grep.
- **C-4 text: NOT applied** (audit-checker-rejected; the G3 cap lives in the executor, verified in the audit).

## Cluster 3 — T2-F11 close-time stamps

`last_bar_obs()` (fetch_data.py) threads Yahoo `meta.regularMarketTime` through both converters (`fetch_data.conv`, `refresh_market.conv_generic`) as the last bar's observation time, with fallback to the bar stamp when absent/implausible. Live result (CK-B re-derived from the fixture + live reads): NVDA snapshot/charts/expMove sourceObs **1795789800 → 1795802400** (Fri Nov 27 13:00 ET early close); tape/peers carry max-constituent close times; **every price, change, and move is byte-identical** — only timestamps changed. The watchlist block was correctly *refused* by the keep rule: the stored block still carries the legacy T2-F1 fetch-time stamp (1795994129), which is newer than the corrected stamp, so the corrected block lands with the **Nov 30 session** through the normal hourly cron. CK-B and CK-C both confirmed this is the documented F1 transition, not a regression; no price was ever wrong — only the freshness label was overstated on weekend refreshes.

## Cluster 4 — T3-F8 BH entry cost

Correction note appended to `paper-trade-ledger.md` (2026-11-29, citing Jordan's fix-all order): booked **$5.00** vs executor cost-model arithmetic **$5.11** (half-spread ≈$0.02/sh + 0.02% impact, 100 sh @ $155.38); difference $0.11; the executor formula is canonical going forward; booked equity unchanged (walks reconcile via carried entryCost). The original entry was not edited; parser tolerance was proven (build_payload byte-identical with/without the note — CK-A re-ran build_payload independently).

## Cluster 5 — F-03 /api/publish content schema

`validatePublishBody` (src/worker.js) now validates every publish request before storage, mirroring the ingest whitelist discipline. Producer shapes enumerated from all four flows and whitelisted: edition briefs (entry keys incl. forecastId; overrides ⊆ {snapshot, scenarios, layers, policyRisk, riskCap, fan, ledger}), improvement ({version, date, text}; overrides ⊆ {calib, ledger}), desk payloads (overrides ⊆ {forecastBook, paper, paperB}), SEED-shaped fields ({version, tape, peers, expMove, research}); inner blocks reuse the hardened ingest validators. A serve-side override-key whitelist + publish-time storage scrub were added with it.
**Deployed 18:11 CT — ahead of the 22:00 hazard** (final deployment `877dd80607a040c8a5487d8541d66bae`; first deploy `7463487178b44cea8d6a3e9857e4d470` at 18:09:35). Live verification (site arm + CK-B independently): extra key in entry → **400**; extra key in overrides → **400**; malformed inner block → **400**; wrong token → **401**; desk-shaped positive resend → **200** with /api/data deep-equal afterward; an entry-verbatim resend → **409** (edition-receipt digest working as designed, nothing stored). Tonight's 22:00 PM edition publish is the schema's first live edition exercise.

## Cluster 6 — The rest of the register

**Fixed (17 register items, each with regression tests):**

| Item | Fix |
|---|---|
| T3-F6 (forward) | Every drain outcome is journaled (`event:"drain"`); a payload-hash mismatch now refuses the stale entry, journals it, supersedes it, and mints + drains a fresh publication op in the same call. The hash check itself is unchanged. Tonight's real drain produced 3 journal records (2 refused-other transports, 1 delivered). |
| T3-F7 (executor gate) | `plan_operations` returns a single `exception/no-session` op when `packet.calendar.isSession` is false — the Nov 28 packet declared itself a non-session and was applied anyway; replaying it now yields exactly that one op (CK-A + CK-C probes). |
| T3-F9 (8 sub-items) | check_form machinery failures no longer masquerade as invalid-input no-trades; T-015 straddle fallback flags `impliedMoveEstimated`; `edition_ev` raises on ≠5 probabilities; overlay classification is exact-match ("NOT SEVERE" → CLEAR, probed); `chain_index` raises on duplicate legs; the [:40] truncation now surfaces via stderr + `rowsTotal`/`rowsTruncated`; drain uses a unique temp file; mark-blocked positions contribute their carried prior value to the cash-basis walk. Plus the hardcoded forecast-row-count test now derives from the book fixture. |
| T1-F13 | Expected-move card shows "nearest options expiry only" when a live market expMove block is present. |
| T1-F14 | Watchlist partial-with-missing-move renders "unavailable" (distinct from "—"); block-level freshness surfaced. |
| T1-F15 | Charts fallback labeled: the price card states when it shows the baked historical dataset rather than live chart data. |
| T1-F16 | deploy.sh is test-gated: build → node suites → python suites → deploy, refusing on any failure. (Tonight's F-03 deploy ran through the new gate.) |
| T2-F10(a) | Watchlist cache write is atomic (tmp + rename). |
| T2-F10(b) | publish.py raises on an unmapped fan label in the brief/book path (probed: "3 months" raises; registered labels pass; improvement kind unchecked, as specified). |
| T2-F10(c) | Chain limit=400 truncation is surfaced on stderr at both consumption sites (seen live: MDB totalRecord 468, MRVL 413). |
| T4-9 | Statistics-adapter Deletes now tombstone only the referenced version(s) (ts_ref → carried price → latest prior), re-assert survivors, and record unmatched Deletes as anomalies. 6-case regression test fails on the pre-fix code. Seal `b5485a20…483259` **identical** before/after; census byte-identical; sealed archive untouched. |
| R-1 / R-2 | One dated erratum appended to trial-registry.md: T-013/T-014 table omission (true count T-000…T-016 = 17) + the dead `../04-Research/ATLAS-DESK.md` link → live path. Append-only confirmed by CK-C — originals unedited. |
| R-4 | Roadmap status header settled to one line: "APPROVED in substance by Jordan 2026-11-28; formalized 2026-11-29 — phases still start only on Jordan's go." |
| R-5 | Dated supersession note at the head of SITE-EVOLUTION-PATH's Diagnosis; bullets unaltered. |
| R-6 | Playbook amendment note: check_form.py lives at hidden_files/desk-tools/research/check_form.py; rules unaltered. |
| C-6 | Orphan rbrk runonce projection removed (recoverable trash); job verified consumed (0 occurrences in cron.list incl. disabled). |

**Stayed open (5 items — each reason independently confirmed valid by CK-C):**

| Item | Reason |
|---|---|
| T2-F10(d) tape/peers partial badging | The Worker market-block quality contract is `ok/stale/unavailable` — no `partial` exists for market blocks. Badging needs a contract change; the failure is already recorded in `failures`/stderr, and no number is silently wrong. |
| T2-F10(e) earnings session-days scan | As designed: the sweep iterates session dates only; the calendar is verified through 2027 and earnings dates are session days in practice. Documented limit, no observed miss. |
| T4-7 calendar tape-stamp heuristic | Correct for every real session in the sealed archive (all session facts are tape-derived); distinguishing stamp origins needs a schema provenance marker, and changing the rule would break the owner-decided dual-eligibility design (2026-11-28). |
| T4-8 seal doesn't digest the evidence table | Provenance-only gap (no read path consults the table); extending the digest would invalidate the recorded seal. Correctly not done. |
| T4-10 EDGAR day_verified bound | Already disclosed in the Phase 2 record; EDGAR filings are pilot-trace only and never enter scoring. No number affected. |

**Transition item (not a defect):** the T2-F1 watchlist stamp — the corrected block lands with the Nov 30 session via the normal keep rule (see Cluster 3).

## Final suite state (checker-run)

| Suite | Result |
|---|---|
| stocks-page node | 44 pass / 0 fail / 1 skip (pre-existing Chromium skip) |
| stocks-page python (freshness + build-freshness + watch + pipeline shapes) | 77 OK |
| Desk executor | **54/54 OK** (was 40 tests / 1 failure at audit close) |
| test_watch.py | 10/10 in both copies |
| shadow_compare | 26/26 MATCH, 0 rule gaps |
| PIT build | 116 OK; adapter scripts (incl. new test_delete_scope) PASS |

## Timing vs tonight's hazards

All landings beat their hazards: F-03 deployed + live-verified **18:11 CT** (deadline was 21:30, PM publish 22:00); the package (cron amendment + reversal + fresh publication) completed **~18:55 CT**, so the 22:15 desk run reads the amended body and the post-reversal state, and will be the first live exercise of the session gate and the journaling drain. The 22:35 improvement run will be the first under C-5. No deploy raced a publish.

## New issues discovered during the program

1. **Drain read-back transport (desk).** The executor's default urllib read-back fetcher hit a Cloudflare 403, then an IncompleteRead through the egress proxy, during tonight's fresh publication; the delivery was completed via `drain_outbox`'s own fetcher parameter with a curl fetcher, and both failures are journaled (`drain/refused-other`). CK-B saw the same class of blip once (RemoteDisconnected, succeeded on retry). The durable fix — making a browser-UA/curl transport the executor's default — was **not** landed tonight: it is a transport change to the live drain path hours before the 22:15 run, and the failure mode is loud and journaled, never silent. Recorded here for a follow-up decision.
2. **Deploy propagation race (site).** The site arm's first F-03 verification raced Cloudflare rollout: the pre-deploy worker briefly accepted two invalid payloads, storing a stray `bogus: 1` key and a malformed ledger value. The second deploy's serve-side whitelist + storage scrub removed both; CK-B confirmed no `bogus` key exists anywhere in live /api/data and every number matches its pre-program value. No number ever moved. Lesson recorded: live negative tests immediately after a deploy can hit the old worker.
3. **PIT census cross-check vs the new Delete representation.** `stage_ingest_full`'s census-vs-history cross-check counts raw Delete records against archive tombstones; on a hypothetical future Delete-bearing pull it would report mismatches loudly rather than validate the T4-9 representation. Exact on the real pull (0 Deletes) and loud, never silent — flagged for whoever runs the first Delete-bearing pull.

## Hard-limit compliance

Frozen T-015 protocol sha256 `4907d051cc23a50c5e1b49a2d8fef74c05e83d467e3497f5b7f42069f28ecb30` — verified by the coordinator at program open, by CK-A, by CK-C, and again at close. PIT evaluation protocols and worker files hash-identical to their recorded values; sealed archive byte-unchanged (seal `b5485a20…483259`). Append-only histories were never rewritten — every correction is a new entry citing what it corrects. No formulation weights, no desk economics (cost model, caps, playbook rules), no Databento interaction, no new accounts or commitments. All cron changes went through the cron tools with full-body updates and read-backs.

*Checker bylines: CK-A (crons / reversal+publication / code fixes) — SHIP ×3. CK-B (F11 / F10 / F-03 / page+gate) — SHIP ×4. CK-C (cluster-6 register sweep) — SHIP, no register item unaccounted for.*
