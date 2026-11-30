# Databento

**Status in this program: IN USE — for one purpose only:** the historical
specimen behind the PIT replay's sealed archive. It is not a live feed
for the dashboard or the desk, and no Databento interaction happens in
the replay itself (the archive is rebuilt and verified from local files).
**Licensing: specimen data is licensed — it is NOT redistributable, and
raw specimen files are not part of this repository's public record.**

## What it feeds here

- Dataset `XNAS.ITCH`, schema `statistics`: the venue's official
  open/close records (stat_type 1 = opening price, 11 = closing-cross
  price, 16 = uncrossing price — the only three stat types published for
  this dataset). The stat_type-11 closing-cross price is the replay's
  official close: the venue's Closing Cross execution price, not a
  Databento computation.
- One bounded historical pull (NVDA, 2019–2025) was decoded into the
  replay's sealed archive: 3,522 facts over 1,760 sessions, sealed under a
  manifest hash that every replay run verifies before scoring. The
  archive's derived facts and hashes are the evidence; the raw download
  stays licensed and private.

Qualification notes this project established before pulling (Phase 0,
`pit/` reports): the estimand is the *first published* closing-cross price
— Databento's public docs describe no correction/supersession path inside
this schema; eligibility is bounded by `ts_recv` (Databento's NY4 capture
timestamp, hardware-timestamped), which is an observer bound, not a
public-dissemination proof; `instrument_id` is unique only within a day,
so cross-day joins go through the definition schema, never the raw ID.

## Cost and access

- Usage-based, no subscription required for historical data, no documented
  minimum charge. Historical data is billed **per GB of uncompressed DBN
  size** at a rate that varies by dataset × schema; the exact rate for a
  scope is only quoted through authenticated metadata calls.
- A stranger's steps: create a free account on Databento's website →
  take the API key (`db-…`) from the portal → quote the exact scope with
  the free metadata calls (`get_cost`, `get_record_count`,
  `get_billable_size`, `list_unit_prices`) before buying anything →
  submit a batch request and download the DBN files.
- **Authentication quirk:** the API key is used as the **HTTP Basic auth
  username, with a blank password**.
- A **$125 new-user signup credit** is documented (shared per team,
  6-month expiry, auto-applied). This program's scoped statistics pull was
  estimated in Phase 0 at sub-dollar under every documented rate examined
  — a few records per session is a tiny schema — and the batch was in fact
  covered without a paid plan. Quote your own scope first anyway; the
  published rate table does not state the XNAS.ITCH `statistics` rate.

## Rate limits and quirks this project learned

- Historical files are **not immutable**: Databento has retroactively
  restated XNAS.ITCH history (a documented 2026 restatement touching
  instrument IDs and after-hours fixes). Record your pull's vintage in a
  manifest and seal it by hash, exactly as the replay archive does —
  `get_dataset_condition` (per dataset-day, across all schemas) is a
  change alarm, not schema-level proof of what changed.
- An empty Closing Cross is a real case: `quantity = 0` with an undefined
  price. Treat that pair as "cross ran, no official price" — never as a
  price of zero.
- There is no indicative-close record (stat_type 20) for this dataset;
  do not wait for one. Stat_type 16 (halt/IPO uncrossing) must never be
  read as a close.
- Statistics records carry no `flags` field, so the documented
  bad-timestamp flag cannot be screened per-record on this schema — an
  accepted gap, recorded in the qualification report.

## Licensing / redistribution

Per the Phase 0 qualification: no exchange license is needed merely to
*access* historical (≥ 24 h) data, and live XNAS.ITCH is a different,
commercial-only regime that this program does not use. Retention and
derived-results rights after an account ends were **not** established from
public pages (they live in the portal's License Manager) — so this
program's rule is conservative: **do not redistribute specimen data**;
publish derived results and hashes, keep the raw files private, and read
the dataset's License Manager terms before relying on indefinite
retention.
