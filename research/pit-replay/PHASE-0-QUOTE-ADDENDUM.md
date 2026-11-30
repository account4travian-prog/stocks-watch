# Phase 0 Addendum — Scoped Exact Quote (2026-11-28)
Closes the one Phase 0 deliverable that was unobtainable at $0 without an account (PHASE-0-QUALIFICATION.md §(c)/(d)). Method: Databento portal Batch tool (request-builder), signed in to the portal, configured and priced, NOT submitted. Verified by Atlas's browser read of the portal's own price display, 2026-11-28 17:31-17:34 CT.

- Dataset: Nasdaq TotalView-ITCH (the portal's display name for XNAS.ITCH; full 20-item dropdown checked, no literal XNAS.ITCH entry).
- Schema: Statistics — rate shown in portal: **$16.00/GB** (resolves Phase 0's "rate published nowhere public" finding: the rate is portal-only; now VERIFIED in-portal).
- Configuration: NVDA only; 2019-01-01 → 2025-12-31 UTC (2,557 days; dataset availability from 2018-05-01, so the 2019 warm-up is in range).
- **Quoted cost: < $0.01** (portal's display precision; ~$0.004 at the stated rate/size). Estimated billing size 225.5 KB uncompressed DBN; 1,763 files split by day.
- Defaults in effect: DBN encoding, zstd compression, direct download, split by duration = day.
- Nothing submitted; no charge; batch files would remain available 30 days after any future submission.
- Account facts verified the same session: the standard $125.00 new-user signup credit present; no paid plan; usage-based access enabled.
- Consequence: the $250 proposed cap is moot for the statistics pull (full scoped history < $0.01 against $125 credit). Phase 0 is now COMPLETE with no open items. Next gates per the design: Phase 1 (clock/archive/adversarial fixtures, synthetic) then Phase 2 (real pilot; the specimen batch submission belongs there).
