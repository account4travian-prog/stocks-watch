// stocks.wardenlog.org — NVDA Watch: page + news stream + publish API
// Worker: stocks-watch · Durable Object: FeedStore (entries, improvements, state overrides)
// Publish: POST /api/publish with Authorization: Bearer <PUBLISH_TOKEN secret>
const PAGE = __PAGE__;
const INGEST_SHA256 = "__INGEST_SHA256__";
const CANDLES = __CANDLES__;
const HOURLY = __HOURLY__;
const HISTORY = __HISTORY__;

const SEED = {
  research: __RESEARCH__,
  version: "v1.2",
  snapshot: { price: 155.38, chg: -9.67, chgPct: -5.86, after: 151.96, afterPct: -2.20,
    open: 159.10, high: 159.92, low: 150.50, prevClose: 165.05, vol: 382970000, avgVol: 183000000,
    mcapT: 3.74, target: 258.93, nextEarnings: "Feb 23, 2027 (est.)",
    tsLabel: "Close · Tue Nov 24, 2026, 4:00 PM ET · after-hours to 8:00 PM ET" },
  tape: [["NVDA",155.38,-5.86],["AMD",413.27,-8.86],["AVGO",301.08,-3.98],["INTC",54.80,-8.15],
    ["S&P 500",7201,-0.50],["Nasdaq",23734,-1.48],["Dow",50019,0.85],["SOXX",null,-8.0],["SMH",null,-7.26]],
  fan: [
    { label: "Now", mid: 155.38, b50: [155.38,155.38], b80: [155.38,155.38], b95: [155.38,155.38] },
    { label: "1 day", mid: 154, b50: [150,159], b80: [145,164], b95: [138,172] },
    { label: "1 week", mid: 154, b50: [143,166], b80: [128,178], b95: [115,195] },
    { label: "1 month", mid: 156, b50: [135,175], b80: [112,205], b95: [95,235] },
    { label: "To earnings", mid: 160, b50: [125,195], b80: [95,240], b95: [75,290] } ],
  scenarios: {
    w: [
      { name: "Bull", p: 0.22, range: "+4% to +10%", mid: 7, driver: "Governance clarity holds, sector bid returns, revisions stay positive after the $115.8B quarter.", invalidator: "Loses $150 on heavy volume or a new filing confirms the reported probe's scope." },
      { name: "Base", p: 0.38, range: "-2% to +4%", mid: 1, driver: "Volatility cools, price digests the +31% / -6% whipsaw, no new catalyst.", invalidator: "A fresh policy rule or filing moves it out of the range." },
      { name: "Bear", p: 0.25, range: "-9% to -2%", mid: -5.5, driver: "Profit-taking continues, tariff headlines build, chip complex stays heavy.", invalidator: "Reclaims $166 (the Nov 23 close) on rising volume." },
      { name: "Tail-down", p: 0.10, range: "-20% to -9%", mid: -14, driver: "Probe escalates to a filed action, a delayed filing, or an export-rule expansion.", invalidator: "10-Q filed with certifications and probe scope disclosed as closed or narrow." },
      { name: "Tail-up", p: 0.05, range: "+10% to +18%", mid: 14, driver: "Short covering plus a blowout hyperscaler capex headline.", invalidator: "Fails at the 200-day average after a spike." } ],
    m: [
      { name: "Bull", p: 0.25, range: "+8% to +22%", mid: 15, driver: "Filings land clean, Q4 guide credibility rebuilds, capex cycle confirms.", invalidator: "Guidance cut or a Tier S risk flag confirmed in a filing." },
      { name: "Base", p: 0.35, range: "-4% to +8%", mid: 2, driver: "Range trade while trust is rebuilt; fundamentals strong, story damaged.", invalidator: "Two consecutive closes outside the range." },
      { name: "Bear", p: 0.25, range: "-18% to -4%", mid: -11, driver: "Multiple stays compressed on governance/regulatory overhang; ASIC share headlines grow.", invalidator: "Clean 10-Q plus raised guidance." },
      { name: "Tail-down", p: 0.10, range: "-35% to -18%", mid: -26, driver: "Enforcement action, restatement risk, or a China/capex shock.", invalidator: "All investigations closed with no action." },
      { name: "Tail-up", p: 0.05, range: "+22% to +40%", mid: 31, driver: "Full trust restoration plus a demand surprise.", invalidator: "Spike fades within a week on no new filings." } ] },
  layers: [
    { name: "Fundamentals", score: 35, min: -100, max: 100, detail: "Q3 revenue $115.8B (+103%), data center +110%, Q4 guide ~$130B. Revisions positive; growth priced for delivery." },
    { name: "Industry & position", score: 15, min: -100, max: 100, detail: "Capex tailwind strong; mix shift to inference, ASIC growth, and AMD second-sourcing are persistent negatives. Net: positive, compressing." },
    { name: "Trend & structure", score: -55, min: -100, max: 100, detail: "36% below the 52-week high, below the 200-day, relative strength weak. Trend thesis invalidated until reclaimed." },
    { name: "Macro & policy", score: -20, min: -100, max: 100, detail: "Policy-shock regime: BIS remote-access rule, China shipments halted, fresh tariff talk. Bessent: no further H200 restrictions." },
    { name: "Sentiment (direction)", score: -10, min: -100, max: 100, detail: "Analyst targets still constructive (consensus ~$259, Bernstein $200 upgrade) against heavy two-way flow and extreme attention." },
    { name: "Valuation", score: 30, min: -100, max: 100, detail: "Trailing P/E ~17-20 after the fall vs a 10-year median near 53. The October valuation-excess flag is OFF — re-dated this run." } ],
  riskCap: "SEVERE CAP 35 — reported governance cluster + regulatory stack (unconfirmed reports; lifts on a certified 10-Q filing)",
  policyRisk: 58,
  expMove: [ { h: "1D", pct: 5.9 }, { h: "1W", pct: 13.2 }, { h: "1M", pct: 27.0 }, { h: "EARN", pct: 34.0 } ],
  peers: [["NVDA",-5.86],["AMD",-8.86],["AVGO",-3.98],["INTC",-8.15],["MU",-9.0],["DELL",-11.0],["SOXX",-8.0],["SMH",-7.26],["QQQ",-1.99],["S&P",-0.50]],
  entries: [
    { kind: "brief", edition: "PM", tsLabel: "Tue Nov 24, 2026 · 9:45 PM CT", alert: false,
      title: "NVDA gives back $240B after Monday's record rally",
      lead: "Closed $155.38, down 5.86%, with the chip complex down hard (SOXX -8%) — a sector reversal, not company news. After hours ~$152.",
      body: "Fundamentals printed Nov 17 were the strongest in semi history (revenue $115.8B, +103%). The fight is over trust: reported governance turmoil, unconfirmed reports of an SEC probe, halted China H200 shipments, and a new BIS rule closing the remote-access loophole. Bernstein upgraded to Outperform, $200 target. Formulation call: 1-week P(up) 45%, EV about flat, severe risk cap in force." },
    { kind: "brief", edition: "AM", tsLabel: "Watch standing order", alert: false,
      title: "The watch is live — briefs at 7 AM and 10 PM CT",
      lead: "Every edition: fresh price check, NVIDIA news, government & economic drivers, layer scores, scenario probabilities, and a ledger entry that gets scored when it resolves.",
      body: "No material change is a valid edition. Drama is not manufactured twice a day." } ],
  improvements: [
    { version: "v1.1", date: "2026-11-24", text: "Self-improvement loop installed: daily scoring of resolved forecasts, error-class review, at most one bounded change per day, every change logged with a rollback condition. First scored reviews begin as the Nov 24 calls resolve." },
    { version: "v1.0", date: "2026-11-24", text: "Formulation v1.0 built from the 8-drone research wave: 7 layers, scenario-distribution output, Brier-scored forecast ledger." } ],
  ledger: [ { id: "NVDA-2026-11-24-PM-001", pUp: 0.45, band: "$128-$178", status: "Open" } ],
  calib: { n: 0, brier: null, coverage: null },
  paper: { start: 100000, equity: 100000, asOf: "—", history: [], open: [], closed: [], families: [], note: "" },
  paperB: { start: 100, equity: 100, cash: 100, asOf: "—", history: [], open: [], closed: [], note: "" }
};

// --- /api/ingest contract (Release 1A freshness data contract) ---
// Market blocks arrive as { data, fresh: { sourceObs, delayClass, quality } };
// forecastMeta is an array of forecast-book edition summaries. Validation lives
// at this boundary; the Durable Object stamps publishedAt and applies the
// sourceObs idempotency rule (a replayed or older payload never resets age).
const MARKET_BLOCKS = ["snapshot", "tape", "peers", "expMove", "charts"];
const QUALITY_VALUES = ["ok", "stale", "unavailable"];
const FORECAST_ID_RE = /^NVDA-\d{4}-\d{2}-\d{2}-(AM|PM)-\d{1,20}$/;
const WATCHLIST_SYMBOLS = ["AVGO", "CRM", "MDB", "MRVL", "SNOW"];
const WATCHLIST_ENTRY_KEYS = ["symbol", "price", "chgPct", "priceAsOf",
  "nextEarnings", "nextEarningsTime", "earningsAsOf", "impliedMove",
  "impliedAsOf", "quality"];
const WATCHLIST_ENTRY_QUALITY = ["ok", "partial", "unavailable"];
const IMPLIED_MOVE_KEYS = ["pct", "expiry", "bucket"];
const DATE_RE = /^\d{4}-\d{2}-\d{2}$/;

function isEpochInt(v) { return typeof v === "number" && Number.isInteger(v) && v > 0; }
function isFiniteNum(v) { return typeof v === "number" && Number.isFinite(v); }
function isNullOr(v, ok) { return v === null || ok(v); }

// DATE_RE alone accepts impossible dates ("2026-02-30", "2026-13-01");
// the page's Date parsing silently rolls those over to a different day,
// so the ingest boundary rejects anything that is not a real calendar date.
function isRealDate(v) {
  if (typeof v !== "string" || !DATE_RE.test(v)) return false;
  const [y, m, d] = v.split("-").map(Number);
  if (m < 1 || m > 12 || d < 1) return false;
  const leap = (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;
  const days = [31, leap ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  return d <= days[m - 1];
}

function validateWatchlistBlock(block, nowSec) {
  if (!isPlainObject(block)) return "watchlist must be an object with data and fresh";
  if (!isPlainObject(block.fresh)) return "watchlist.fresh must be an object";
  const { sourceObs, delayClass, quality } = block.fresh;
  if (typeof sourceObs !== "number" || !Number.isFinite(sourceObs) || sourceObs <= 0)
    return "watchlist.fresh.sourceObs must be a finite number > 0";
  if (sourceObs > nowSec + 3600) return "watchlist.fresh.sourceObs is more than 1 hour in the future";
  if (typeof delayClass !== "string" || !delayClass.length || delayClass.length > 40)
    return "watchlist.fresh.delayClass must be a non-empty string of at most 40 characters";
  if (!QUALITY_VALUES.includes(quality))
    return "watchlist.fresh.quality must be one of ok, stale, unavailable";
  const data = block.data;
  if (!Array.isArray(data) || !data.length || data.length > 5)
    return "watchlist.data must be a non-empty array of at most 5 entries";
  const seen = new Set();
  for (const entry of data) {
    if (!isPlainObject(entry)) return "watchlist entries must be objects";
    for (const key of Object.keys(entry)) {
      if (!WATCHLIST_ENTRY_KEYS.includes(key))
        return "watchlist entry has an unknown key: " + key;
    }
    for (const key of WATCHLIST_ENTRY_KEYS) {
      if (!Object.hasOwn(entry, key)) return "watchlist entry is missing key: " + key;
    }
    if (!WATCHLIST_SYMBOLS.includes(entry.symbol))
      return "watchlist entry has an unknown symbol: " + entry.symbol;
    if (seen.has(entry.symbol)) return "watchlist has a duplicate symbol: " + entry.symbol;
    seen.add(entry.symbol);
    if (!isNullOr(entry.price, v => isFiniteNum(v) && v > 0))
      return "watchlist entry " + entry.symbol + " price must be a number > 0 or null";
    if (!isNullOr(entry.chgPct, isFiniteNum))
      return "watchlist entry " + entry.symbol + " chgPct must be a number or null";
    if (!isNullOr(entry.priceAsOf, isEpochInt))
      return "watchlist entry " + entry.symbol + " priceAsOf must be an epoch int > 0 or null";
    if (!isNullOr(entry.nextEarnings, isRealDate))
      return "watchlist entry " + entry.symbol + " nextEarnings must be a real YYYY-MM-DD date or null";
    if (!(entry.nextEarningsTime === null || entry.nextEarningsTime === "pre" || entry.nextEarningsTime === "post"))
      return "watchlist entry " + entry.symbol + " nextEarningsTime must be pre, post or null";
    if (!isNullOr(entry.earningsAsOf, isEpochInt))
      return "watchlist entry " + entry.symbol + " earningsAsOf must be an epoch int > 0 or null";
    if (entry.impliedMove !== null) {
      if (!isPlainObject(entry.impliedMove))
        return "watchlist entry " + entry.symbol + " impliedMove must be an object or null";
      for (const key of Object.keys(entry.impliedMove)) {
        if (!IMPLIED_MOVE_KEYS.includes(key))
          return "watchlist entry " + entry.symbol + " impliedMove has an unknown key: " + key;
      }
      for (const key of IMPLIED_MOVE_KEYS) {
        if (!Object.hasOwn(entry.impliedMove, key))
          return "watchlist entry " + entry.symbol + " impliedMove is missing key: " + key;
      }
      const im = entry.impliedMove;
      if (!isFiniteNum(im.pct) || im.pct <= 0)
        return "watchlist entry " + entry.symbol + " impliedMove.pct must be a number > 0";
      if (!isRealDate(im.expiry))
        return "watchlist entry " + entry.symbol + " impliedMove.expiry must be a real YYYY-MM-DD date";
      if (!["1D", "1W", "1M"].includes(im.bucket))
        return "watchlist entry " + entry.symbol + " impliedMove.bucket must be 1D, 1W or 1M";
    }
    if (!isNullOr(entry.impliedAsOf, isEpochInt))
      return "watchlist entry " + entry.symbol + " impliedAsOf must be an epoch int > 0 or null";
    if (!WATCHLIST_ENTRY_QUALITY.includes(entry.quality))
      return "watchlist entry " + entry.symbol + " quality must be one of ok, partial, unavailable";
    // Cross-field rules from the frozen contract.
    if (entry.price === null) {
      if (entry.quality !== "unavailable")
        return "watchlist entry " + entry.symbol + " with null price must have quality unavailable";
      if (entry.chgPct !== null || entry.priceAsOf !== null)
        return "watchlist entry " + entry.symbol + " with null price must have null chgPct and priceAsOf";
    } else if (entry.quality === "unavailable") {
      return "watchlist entry " + entry.symbol + " with quality unavailable must have null price";
    }
    if (entry.quality === "ok" &&
        (entry.price === null || entry.nextEarnings === null || entry.impliedMove === null))
      return "watchlist entry " + entry.symbol + " with quality ok requires price, nextEarnings and impliedMove";
    if (entry.quality === "partial" &&
        (entry.price === null || (entry.nextEarnings !== null && entry.impliedMove !== null)))
      return "watchlist entry " + entry.symbol + " with quality partial requires a price and a missing earnings or impliedMove";
  }
  return null;
}

async function sha256Hex(text) {
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  return Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2, "0")).join("");
}

function isPlainObject(v) { return !!v && typeof v === "object" && !Array.isArray(v); }

function validOhlcvRows(rows) {
  if (!Array.isArray(rows) || !rows.length) return false;
  let prev = 0;
  for (const row of rows) {
    if (!Array.isArray(row) || row.length !== 6) return false;
    if (!row.every(n => typeof n === "number" && Number.isFinite(n))) return false;
    if (row[0] <= prev) return false;
    if (!(row[1] > 0 && row[2] > 0 && row[3] > 0 && row[4] > 0) || row[5] < 0) return false;
    prev = row[0];
  }
  return true;
}

function validateIngestBody(body, nowSec) {
  if (!isPlainObject(body)) return "body must be a JSON object";
  const keys = Object.keys(body);
  if (!keys.length) return "no blocks provided";
  for (const key of keys) {
    if (!MARKET_BLOCKS.includes(key) && key !== "forecastMeta" && key !== "watchlist") return "unknown block: " + key;
  }
  for (const name of MARKET_BLOCKS) {
    const block = body[name];
    if (block === undefined) continue;
    if (!isPlainObject(block)) return name + " must be an object with data and fresh";
    if (!isPlainObject(block.fresh)) return name + ".fresh must be an object";
    const { sourceObs, delayClass, quality } = block.fresh;
    if (typeof sourceObs !== "number" || !Number.isFinite(sourceObs) || sourceObs <= 0)
      return name + ".fresh.sourceObs must be a finite number > 0";
    if (sourceObs > nowSec + 3600) return name + ".fresh.sourceObs is more than 1 hour in the future";
    if (typeof delayClass !== "string" || !delayClass.length || delayClass.length > 40)
      return name + ".fresh.delayClass must be a non-empty string of at most 40 characters";
    if (!QUALITY_VALUES.includes(quality))
      return name + ".fresh.quality must be one of ok, stale, unavailable";
    // Degraded blocks: refresh emits data:null exactly when a source is
    // unavailable (tape/peers/expMove, and charts on the same rule). Null
    // data is valid if and only if quality is "unavailable"; null with
    // "ok" or "stale" is still a contract violation.
    if (block.data === null) {
      if (quality !== "unavailable")
        return name + ".data may be null only when quality is unavailable";
    } else if (name === "charts") {
      if (!isPlainObject(block.data)) return "charts.data must be an object with hourly and history arrays";
      if (!validOhlcvRows(block.data.hourly)) return "charts.data.hourly must be OHLCV rows with strictly increasing timestamps";
      if (!validOhlcvRows(block.data.history)) return "charts.data.history must be OHLCV rows with strictly increasing timestamps";
    } else if (name === "snapshot") {
      // Inner shape: refresh_market.build_snapshot's field set. Present
      // fields are type-checked so a drifted payload (string prices,
      // array data) is rejected here instead of rendering as $NaN.
      if (!isPlainObject(block.data)) return "snapshot.data must be an object";
      for (const k of ["price", "chg", "chgPct", "open", "high", "low", "prevClose", "vol", "avgVol", "mcapT", "target", "after", "afterPct"]) {
        if (block.data[k] !== undefined && block.data[k] !== null && !isFiniteNum(block.data[k]))
          return "snapshot.data." + k + " must be a finite number or null";
      }
      if (block.data.price !== undefined && block.data.price !== null && !(block.data.price > 0))
        return "snapshot.data.price must be > 0";
      if (block.data.tsLabel !== undefined && typeof block.data.tsLabel !== "string")
        return "snapshot.data.tsLabel must be a string";
      if (block.data.nextEarnings !== undefined && block.data.nextEarnings !== null &&
          typeof block.data.nextEarnings !== "string")
        return "snapshot.data.nextEarnings must be a string or null";
    } else if (name === "tape" || name === "peers") {
      if (!Array.isArray(block.data)) return name + ".data must be an array of rows";
      const width = name === "tape" ? 3 : 2;
      for (const row of block.data) {
        if (!Array.isArray(row) || row.length !== width || typeof row[0] !== "string" || !row[0].length)
          return name + ".data rows must be [label, ...] arrays of width " + width;
        for (let i = 1; i < width; i++) {
          if (row[i] !== null && !isFiniteNum(row[i]))
            return name + ".data row values must be finite numbers or null";
        }
      }
    } else if (name === "expMove") {
      if (!Array.isArray(block.data)) return "expMove.data must be an array";
      for (const e of block.data) {
        if (!isPlainObject(e) || !["1D", "1W", "1M", "EARN"].includes(e.h) ||
            !isFiniteNum(e.pct) || e.pct <= 0)
          return "expMove.data entries must be {h: 1D|1W|1M|EARN, pct: number > 0}";
      }
    }
  }
  if (body.watchlist !== undefined) {
    const wlError = validateWatchlistBlock(body.watchlist, nowSec);
    if (wlError) return wlError;
  }
  if (body.forecastMeta !== undefined) {
    if (!Array.isArray(body.forecastMeta)) return "forecastMeta must be an array";
    for (const entry of body.forecastMeta) {
      if (!isPlainObject(entry)) return "forecastMeta entries must be objects";
      if (typeof entry.id !== "string" || !FORECAST_ID_RE.test(entry.id))
        return "forecastMeta entry has an invalid id";
      if (typeof entry.issuedAt !== "string" || !entry.issuedAt.length || Number.isNaN(Date.parse(entry.issuedAt)))
        return "forecastMeta entry " + entry.id + " has an invalid issuedAt";
      if (typeof entry.spot !== "number" || !Number.isFinite(entry.spot) || entry.spot <= 0)
        return "forecastMeta entry " + entry.id + " must have a numeric spot > 0";
      if (entry.horizons !== undefined) {
        if (!isPlainObject(entry.horizons)) return "forecastMeta entry " + entry.id + " horizons must be an object";
        for (const [h, v] of Object.entries(entry.horizons)) {
          if (!["1d", "1w", "1m", "earnings"].includes(h)) return "forecastMeta entry " + entry.id + " has an unknown horizon: " + h;
          if (!isPlainObject(v) || !isRealDate(v.target) ||
              !Array.isArray(v.band) || v.band.length !== 2 ||
              !v.band.every(n => typeof n === "number" && Number.isFinite(n)) ||
              v.band[0] > v.band[1] ||
              typeof v.status !== "string" || !v.status.length)
            return "forecastMeta entry " + entry.id + " has an invalid " + h + " horizon";
        }
      }
    }
  }
  return null;
}

// --- /api/publish content schema (F-03, 2026-11-29 fix program) ---
// Mirrors the /api/ingest whitelist discipline: strict key whitelists and
// type checks at the boundary, 400 on any extra key or malformed inner
// block. Legitimate producer shapes enumerated from:
//  (i) AM/PM edition briefs (cron specs): entry {kind:"brief", edition,
//      forecastId, tsLabel, alert, title, lead, body}; overrides subset of
//      {snapshot, scenarios, layers, policyRisk, riskCap, fan, ledger}.
//  (ii) Improvement cron: improvement {version, date, text}; overrides
//      subset of {calib, ledger}.
//  (iii) Desk executor build_payload + publish.py publication():
//      overrides subset of {forecastBook, paper, paperB} (publish.py also
//      injects forecastBook into brief payloads when a book is supplied).
//  (iv) publish.py / SEED-shaped top-level fields a publisher may set:
//      {version, tape, peers, expMove, research}.
// Partial objects are accepted (producers publish only refreshed fields;
// the existing worker tests publish {improvement:{text}} and
// {entry:{kind,title}}), but every present key must be whitelisted and
// every present value must match its shape.
const PUBLISH_TOP_KEYS = ["entry", "improvement", "overrides"];
const ENTRY_KEYS = ["kind", "edition", "forecastId", "tsLabel", "alert", "title", "lead", "body"];
const IMPROVEMENT_KEYS = ["version", "date", "text"];
const OVERRIDE_KEYS = ["version", "snapshot", "tape", "peers", "expMove",
  "scenarios", "layers", "policyRisk", "riskCap", "fan", "ledger", "calib",
  "paper", "paperB", "forecastBook", "research"];
const SNAPSHOT_KEYS = ["price", "chg", "chgPct", "after", "afterPct", "open",
  "high", "low", "prevClose", "vol", "avgVol", "mcapT", "target",
  "nextEarnings", "tsLabel"];
const SNAPSHOT_NUM_KEYS = ["price", "chg", "chgPct", "after", "afterPct",
  "open", "high", "low", "prevClose", "vol", "avgVol", "mcapT", "target"];
const SCENARIO_KEYS = ["name", "p", "range", "mid", "driver", "invalidator"];
const LAYER_KEYS = ["name", "score", "min", "max", "detail"];
const FAN_KEYS = ["label", "mid", "b50", "b80", "b95"];
const LEDGER_ROW_KEYS = ["id", "pUp", "band", "band80", "status", "horizon"];
const CALIB_KEYS = ["n", "brier", "coverage"];
const PAPER_KEYS = ["start", "equity", "asOf", "history", "open", "closed", "families", "note"];
const PAPER_B_KEYS = ["start", "equity", "cash", "asOf", "history", "open", "closed", "note"];
const TRADE_ROW_KEYS = ["id", "family", "desc", "entry", "risk", "mark", "upl", "closedOn", "pnl", "note"];
const FAMILY_KEYS = ["name", "closed", "wins", "pnl"];
const HISTORY_PT_KEYS = ["d", "v"];
const FORECAST_BOOK_KEYS = ["rows", "byHorizon"];
const FORECAST_ROW_KEYS = ["id", "horizon", "pUp", "band80", "status"];
const FORECAST_SUMMARY_KEYS = ["n", "nonOverlapping", "rps", "brier",
  "coverage", "interval80", "impliedRps", "pairedN", "pairedRps",
  "reliability", "resolution", "uncertainty"];
const RESEARCH_KEYS = ["trials", "first", "through", "snapshotSha256",
  "scores", "portfolios", "primaryRpsImprovementPct",
  "forecastResearchFloorMet", "retailPolicyCriterionMet", "status"];
const HORIZON_KEYS = ["1d", "1w", "1m", "earnings"];

function extraKey(obj, keys) {
  for (const k of Object.keys(obj)) if (!keys.includes(k)) return k;
  return null;
}
function isBandPair(v) {
  return Array.isArray(v) && v.length === 2 && v.every(isFiniteNum) && v[0] <= v[1];
}
function validatePublishSnapshot(data, label) {
  if (!isPlainObject(data)) return label + " must be an object";
  const bad = extraKey(data, SNAPSHOT_KEYS);
  if (bad) return label + " has an unknown key: " + bad;
  for (const k of SNAPSHOT_NUM_KEYS) {
    if (data[k] !== undefined && data[k] !== null && !isFiniteNum(data[k]))
      return label + "." + k + " must be a finite number or null";
  }
  if (data.price !== undefined && data.price !== null && !(data.price > 0))
    return label + ".price must be > 0";
  if (data.tsLabel !== undefined && typeof data.tsLabel !== "string")
    return label + ".tsLabel must be a string";
  if (data.nextEarnings !== undefined && data.nextEarnings !== null &&
      typeof data.nextEarnings !== "string")
    return label + ".nextEarnings must be a string or null";
  return null;
}
function validateLabelRows(data, width, label) {
  if (!Array.isArray(data)) return label + " must be an array of rows";
  for (const row of data) {
    if (!Array.isArray(row) || row.length !== width || typeof row[0] !== "string" || !row[0].length)
      return label + " rows must be [label, ...] arrays of width " + width;
    for (let i = 1; i < width; i++) {
      if (row[i] !== null && !isFiniteNum(row[i]))
        return label + " row values must be finite numbers or null";
    }
  }
  return null;
}
function validateTradeRows(rows, label) {
  if (!Array.isArray(rows)) return label + " must be an array";
  for (const row of rows) {
    if (!isPlainObject(row)) return label + " rows must be objects";
    const bad = extraKey(row, TRADE_ROW_KEYS);
    if (bad) return label + " row has an unknown key: " + bad;
    for (const k of ["id", "family", "desc", "entry", "risk", "mark", "closedOn", "note"]) {
      if (row[k] !== undefined && typeof row[k] !== "string")
        return label + " row " + k + " must be a string";
    }
    for (const k of ["upl", "pnl"]) {
      if (row[k] !== undefined && !isFiniteNum(row[k]))
        return label + " row " + k + " must be a finite number";
    }
  }
  return null;
}
function validatePaperBlock(block, isB, label) {
  if (!isPlainObject(block)) return label + " must be an object";
  const bad = extraKey(block, isB ? PAPER_B_KEYS : PAPER_KEYS);
  if (bad) return label + " has an unknown key: " + bad;
  for (const k of isB ? ["start", "equity", "cash"] : ["start", "equity"]) {
    if (block[k] !== undefined && !isFiniteNum(block[k]))
      return label + "." + k + " must be a finite number";
  }
  for (const k of ["asOf", "note"]) {
    if (block[k] !== undefined && typeof block[k] !== "string")
      return label + "." + k + " must be a string";
  }
  if (block.history !== undefined) {
    if (!Array.isArray(block.history)) return label + ".history must be an array";
    for (const pt of block.history) {
      if (!isPlainObject(pt) || extraKey(pt, HISTORY_PT_KEYS) ||
          typeof pt.d !== "string" || !isFiniteNum(pt.v))
        return label + ".history points must be {d: string, v: number}";
    }
  }
  for (const k of ["open", "closed"]) {
    if (block[k] !== undefined) {
      const err = validateTradeRows(block[k], label + "." + k);
      if (err) return err;
    }
  }
  if (!isB && block.families !== undefined) {
    if (!Array.isArray(block.families)) return label + ".families must be an array";
    for (const fam of block.families) {
      if (!isPlainObject(fam) || extraKey(fam, FAMILY_KEYS) ||
          typeof fam.name !== "string" || !isFiniteNum(fam.pnl) ||
          !Number.isInteger(fam.closed) || fam.closed < 0 ||
          !Number.isInteger(fam.wins) || fam.wins < 0)
        return label + ".families rows must be {name, closed, wins, pnl}";
    }
  }
  return null;
}
function validatePublishBody(body) {
  if (!isPlainObject(body)) return "body must be a JSON object";
  const badTop = extraKey(body, PUBLISH_TOP_KEYS);
  if (badTop) return "unknown top-level key: " + badTop;
  if (body.entry !== undefined) {
    const e = body.entry;
    if (!isPlainObject(e)) return "entry must be an object";
    const bad = extraKey(e, ENTRY_KEYS);
    if (bad) return "entry has an unknown key: " + bad;
    if (e.kind !== undefined && e.kind !== "brief" && e.kind !== "alert")
      return "entry.kind must be brief or alert";
    if (e.edition !== undefined && e.edition !== "AM" && e.edition !== "PM")
      return "entry.edition must be AM or PM";
    if (e.forecastId !== undefined && (typeof e.forecastId !== "string" || !FORECAST_ID_RE.test(e.forecastId)))
      return "entry.forecastId is invalid";
    for (const k of ["tsLabel", "title", "lead", "body"]) {
      if (e[k] !== undefined && typeof e[k] !== "string")
        return "entry." + k + " must be a string";
    }
    if (e.alert !== undefined && typeof e.alert !== "boolean")
      return "entry.alert must be a boolean";
  }
  if (body.improvement !== undefined) {
    const im = body.improvement;
    if (!isPlainObject(im)) return "improvement must be an object";
    const bad = extraKey(im, IMPROVEMENT_KEYS);
    if (bad) return "improvement has an unknown key: " + bad;
    if (im.version !== undefined && typeof im.version !== "string")
      return "improvement.version must be a string";
    if (im.date !== undefined && !isRealDate(im.date))
      return "improvement.date must be a real YYYY-MM-DD date";
    if (im.text !== undefined && typeof im.text !== "string")
      return "improvement.text must be a string";
  }
  if (body.overrides !== undefined) {
    const o = body.overrides;
    if (!isPlainObject(o)) return "overrides must be an object";
    const bad = extraKey(o, OVERRIDE_KEYS);
    if (bad) return "overrides has an unknown key: " + bad;
    if (o.version !== undefined && (typeof o.version !== "string" || !o.version.length))
      return "overrides.version must be a non-empty string";
    if (o.snapshot !== undefined) {
      const err = validatePublishSnapshot(o.snapshot, "overrides.snapshot");
      if (err) return err;
    }
    if (o.tape !== undefined) {
      const err = validateLabelRows(o.tape, 3, "overrides.tape");
      if (err) return err;
    }
    if (o.peers !== undefined) {
      const err = validateLabelRows(o.peers, 2, "overrides.peers");
      if (err) return err;
    }
    if (o.expMove !== undefined) {
      if (!Array.isArray(o.expMove)) return "overrides.expMove must be an array";
      for (const en of o.expMove) {
        if (!isPlainObject(en) || extraKey(en, ["h", "pct"]) ||
            !["1D", "1W", "1M", "EARN"].includes(en.h) || !isFiniteNum(en.pct) || en.pct <= 0)
          return "overrides.expMove entries must be {h: 1D|1W|1M|EARN, pct: number > 0}";
      }
    }
    if (o.scenarios !== undefined) {
      if (!isPlainObject(o.scenarios)) return "overrides.scenarios must be an object";
      const badH = extraKey(o.scenarios, ["w", "m"]);
      if (badH) return "overrides.scenarios has an unknown horizon: " + badH;
      for (const h of ["w", "m"]) {
        const list = o.scenarios[h];
        if (list === undefined || list === null) continue;
        if (!Array.isArray(list)) return "overrides.scenarios." + h + " must be an array";
        for (const s of list) {
          if (!isPlainObject(s) || extraKey(s, SCENARIO_KEYS) ||
              typeof s.name !== "string" || !isFiniteNum(s.p) || s.p < 0 || s.p > 1 ||
              typeof s.range !== "string" || !isFiniteNum(s.mid) ||
              typeof s.driver !== "string" || typeof s.invalidator !== "string")
            return "overrides.scenarios." + h + " rows must be {name, p in [0,1], range, mid, driver, invalidator}";
        }
      }
    }
    if (o.layers !== undefined) {
      if (!Array.isArray(o.layers)) return "overrides.layers must be an array";
      for (const l of o.layers) {
        if (!isPlainObject(l) || extraKey(l, LAYER_KEYS) ||
            typeof l.name !== "string" || !isFiniteNum(l.score) ||
            !isFiniteNum(l.min) || !isFiniteNum(l.max) || !(l.min < l.max) ||
            l.score < l.min || l.score > l.max || typeof l.detail !== "string")
          return "overrides.layers rows must be {name, score within [min,max], min < max, detail}";
      }
    }
    if (o.policyRisk !== undefined &&
        (!isFiniteNum(o.policyRisk) || o.policyRisk < 0 || o.policyRisk > 100))
      return "overrides.policyRisk must be a number in [0, 100]";
    if (o.riskCap !== undefined && typeof o.riskCap !== "string")
      return "overrides.riskCap must be a string";
    if (o.fan !== undefined && o.fan !== null) {
      if (!Array.isArray(o.fan)) return "overrides.fan must be an array or null";
      for (const pt of o.fan) {
        if (!isPlainObject(pt) || extraKey(pt, FAN_KEYS) ||
            typeof pt.label !== "string" || !isFiniteNum(pt.mid) ||
            !isBandPair(pt.b50) || !isBandPair(pt.b80) || !isBandPair(pt.b95))
          return "overrides.fan points must be {label, mid, b50, b80, b95} with ordered bands";
      }
    }
    if (o.ledger !== undefined) {
      if (!Array.isArray(o.ledger)) return "overrides.ledger must be an array";
      for (const row of o.ledger) {
        if (!isPlainObject(row) || extraKey(row, LEDGER_ROW_KEYS))
          return "overrides.ledger rows must be objects with keys in {id, pUp, band, band80, status, horizon}";
        if (row.id !== undefined && typeof row.id !== "string")
          return "overrides.ledger row id must be a string";
        if (row.pUp !== undefined && !isFiniteNum(row.pUp))
          return "overrides.ledger row pUp must be a finite number";
        if (row.band !== undefined && typeof row.band !== "string")
          return "overrides.ledger row band must be a string";
        if (row.band80 !== undefined && !isBandPair(row.band80))
          return "overrides.ledger row band80 must be an ordered [lo, hi] pair";
        if (row.status !== undefined && typeof row.status !== "string")
          return "overrides.ledger row status must be a string";
        if (row.horizon !== undefined && typeof row.horizon !== "string")
          return "overrides.ledger row horizon must be a string";
      }
    }
    if (o.calib !== undefined) {
      if (!isPlainObject(o.calib) || extraKey(o.calib, CALIB_KEYS))
        return "overrides.calib must be an object with keys in {n, brier, coverage}";
      if (o.calib.n !== undefined && (!Number.isInteger(o.calib.n) || o.calib.n < 0))
        return "overrides.calib.n must be an integer >= 0";
      for (const k of ["brier", "coverage"]) {
        if (o.calib[k] !== undefined && o.calib[k] !== null && !isFiniteNum(o.calib[k]))
          return "overrides.calib." + k + " must be a finite number or null";
      }
    }
    if (o.paper !== undefined) {
      const err = validatePaperBlock(o.paper, false, "overrides.paper");
      if (err) return err;
    }
    if (o.paperB !== undefined) {
      const err = validatePaperBlock(o.paperB, true, "overrides.paperB");
      if (err) return err;
    }
    if (o.forecastBook !== undefined) {
      const fb = o.forecastBook;
      if (!isPlainObject(fb) || extraKey(fb, FORECAST_BOOK_KEYS))
        return "overrides.forecastBook must be an object with keys in {rows, byHorizon}";
      if (fb.rows !== undefined) {
        if (!Array.isArray(fb.rows)) return "overrides.forecastBook.rows must be an array";
        for (const row of fb.rows) {
          if (!isPlainObject(row) || extraKey(row, FORECAST_ROW_KEYS) ||
              typeof row.id !== "string" || !FORECAST_ID_RE.test(row.id) ||
              !HORIZON_KEYS.includes(row.horizon) ||
              !isFiniteNum(row.pUp) || row.pUp < 0 || row.pUp > 1 ||
              !isBandPair(row.band80) || typeof row.status !== "string")
            return "overrides.forecastBook rows must be {id, horizon, pUp in [0,1], band80 ordered pair, status}";
        }
      }
      if (fb.byHorizon !== undefined) {
        if (!isPlainObject(fb.byHorizon) || extraKey(fb.byHorizon, HORIZON_KEYS))
          return "overrides.forecastBook.byHorizon must be an object keyed by horizon";
        for (const sum of Object.values(fb.byHorizon)) {
          if (!isPlainObject(sum) || extraKey(sum, FORECAST_SUMMARY_KEYS))
            return "overrides.forecastBook.byHorizon summaries have unknown keys";
          for (const [k, v] of Object.entries(sum)) {
            if (v !== null && !isFiniteNum(v))
              return "overrides.forecastBook.byHorizon summary " + k + " must be a finite number or null";
          }
        }
      }
    }
    if (o.research !== undefined) {
      // No current producer publishes research through this route (it is
      // baked at build time); validate the top-level shape only, matching
      // src/research.json, so a future publisher cannot store drift.
      const r = o.research;
      if (!isPlainObject(r) || extraKey(r, RESEARCH_KEYS))
        return "overrides.research must be an object with the research.json top-level keys";
      for (const k of ["first", "through", "snapshotSha256", "status"]) {
        if (r[k] !== undefined && typeof r[k] !== "string")
          return "overrides.research." + k + " must be a string";
      }
      for (const k of ["forecastResearchFloorMet", "retailPolicyCriterionMet"]) {
        if (r[k] !== undefined && typeof r[k] !== "boolean")
          return "overrides.research." + k + " must be a boolean";
      }
      if (r.trials !== undefined &&
          (!Array.isArray(r.trials) || r.trials.some(t => typeof t !== "string")))
        return "overrides.research.trials must be an array of strings";
      if (r.primaryRpsImprovementPct !== undefined && r.primaryRpsImprovementPct !== null &&
          !isFiniteNum(r.primaryRpsImprovementPct))
        return "overrides.research.primaryRpsImprovementPct must be a finite number or null";
      for (const k of ["scores", "portfolios"]) {
        if (r[k] !== undefined && !isPlainObject(r[k]))
          return "overrides.research." + k + " must be an object";
      }
    }
  }
  return null;
}

export class FeedStore {
  constructor(ctx, env) { this.ctx = ctx; this.env = env; }
  async fetch(request) {
    const url = new URL(request.url);
    if (url.pathname === "/version") {
      const overrides = await this.ctx.storage.get("overrides");
      return Response.json({ version: overrides?.version || SEED.version });
    }
    if (url.pathname === "/get") {
      const state = await this.ctx.storage.get(["entries", "improvements", "overrides", "market", "forecastMeta", "watchlist"]);
      return Response.json({ entries: state.get("entries") || [],
        improvements: state.get("improvements") || [], overrides: state.get("overrides") || {},
        market: state.get("market") || null, forecastMeta: state.get("forecastMeta") || {},
        watchlist: state.get("watchlist") || null });
    }
    if (url.pathname === "/ingest" && request.method === "POST") {
      let body;
      try { body = await request.json(); }
      catch { return Response.json({ ok: false, error: "invalid JSON" }, { status: 400 }); }
      const publishedAt = Math.floor(Date.now() / 1000);
      const invalid = validateIngestBody(body, publishedAt);
      if (invalid) return Response.json({ ok: false, error: invalid }, { status: 400 });
      const result = await this.ctx.storage.transaction(async storage => {
        const market = (await storage.get("market")) || {};
        const accepted = [], kept = [];
        for (const name of MARKET_BLOCKS) {
          const block = body[name];
          if (block === undefined) continue;
          const stored = market[name];
          // Idempotency: only a strictly newer sourceObs replaces a block.
          // Replaying the same (or an older) payload keeps the stored block
          // entirely, so a successful fetch of an unchanged old payload does
          // not reset source age or publishedAt.
          if (stored && !(block.fresh.sourceObs > stored.fresh.sourceObs)) { kept.push(name); continue; }
          market[name] = { data: block.data, fresh: block.fresh, publishedAt };
          accepted.push(name);
        }
        if (accepted.length) await storage.put("market", market);
        if (body.watchlist !== undefined) {
          const storedWl = await storage.get("watchlist");
          if (storedWl && !(body.watchlist.fresh.sourceObs > storedWl.fresh.sourceObs)) {
            kept.push("watchlist");
          } else {
            await storage.put("watchlist", { data: body.watchlist.data,
              fresh: body.watchlist.fresh, publishedAt });
            accepted.push("watchlist");
          }
        }
        if (body.forecastMeta !== undefined) {
          const meta = (await storage.get("forecastMeta")) || {};
          for (const entry of body.forecastMeta) meta[entry.id] = entry;
          await storage.put("forecastMeta", meta);
          accepted.push("forecastMeta");
        }
        return { accepted, kept };
      });
      return Response.json({ ok: true, accepted: result.accepted, kept: result.kept });
    }
    if (url.pathname === "/publish" && request.method === "POST") {
      let body;
      try { body = await request.json(); }
      catch { return Response.json({ ok: false, error: "invalid JSON" }, { status: 400 }); }
      const parts = [body?.entry, body?.improvement, body?.overrides].filter(v => v !== undefined);
      if (!parts.length || parts.some(v => !v || typeof v !== "object" || Array.isArray(v))) {
        return Response.json({ ok: false, error: "expected entry, improvement or overrides objects" }, { status: 400 });
      }
      const forecastId = body.entry?.forecastId;
      if (forecastId !== undefined && (typeof forecastId !== "string" ||
          !/^NVDA-\d{4}-\d{2}-\d{2}-(AM|PM)-\d{1,20}$/.test(forecastId))) {
        return Response.json({ ok: false, error: "invalid forecastId" }, { status: 400 });
      }
      const publishInvalid = validatePublishBody(body);
      if (publishInvalid) {
        return Response.json({ ok: false, error: publishInvalid }, { status: 400 });
      }
      const receipt = forecastId && "edition:" + forecastId;
      const digest = receipt && Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",
        new TextEncoder().encode(JSON.stringify(body))))).join(",");
      const status = await this.ctx.storage.transaction(async storage => {
        if (receipt) {
          const previous = await storage.get(receipt);
          if (previous) return previous === digest ? 200 : 409;
        }
        for (const [key, item] of [["entries", body.entry], ["improvements", body.improvement]]) {
          if (!item) continue;
          const items = (await storage.get(key)) || [];
          items.unshift(item);
          await storage.put(key, items.slice(0, 200));
        }
        const patch = body.overrides || {};
        const newEdition = body.entry?.kind === "brief" || patch.scenarios || patch.snapshot;
        if (body.overrides || newEdition) {
          const overrides = (await storage.get("overrides")) || {};
          // F-03 scrub: drop any non-whitelisted key a pre-schema publish
          // may have stored, so stored overrides converge to the schema.
          for (const k of Object.keys(overrides)) {
            if (!OVERRIDE_KEYS.includes(k)) delete overrides[k];
          }
          const next = { ...overrides, ...patch };
          if (newEdition && !Object.hasOwn(patch, "fan")) next.fan = null;
          await storage.put("overrides", next);
        }
        if (receipt) await storage.put(receipt, digest);
        return 200;
      });
      return status === 409
        ? Response.json({ ok: false, error: "edition already published with different content" }, { status })
        : Response.json({ ok: true });
    }
    return new Response("not found", { status: 404 });
  }
}

function stub(env) { const id = env.FEED.idFromName("main"); return env.FEED.get(id); }

// Reconcile only the two open projections identifiable in the 2026-11-24
// export. The append-only forecast ledger is the source for these horizon pairs.
function horizonRows(row) {
  if (row.horizon || row.status !== "Open") return [row];
  if (row.id === "NVDA-2026-11-24-PM-001" && row.pUp === .45 && row.band === "$128-$178")
    return [{ ...row, horizon: "1w" }];
  if (row.id === "NVDA-2026-11-24-PM-002" && row.pUp === .44 && row.band === "$126-$178")
    return [{ ...row, horizon: "1d", band: "$143-$168" }, { ...row, horizon: "1w", pUp: .43 }];
  return [row];
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/" || url.pathname === "/index.html") {
      return new Response(PAGE, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "public, max-age=300" } });
    }
    if (url.pathname === "/api/health") {
      const r = await stub(env).fetch("https://do/version");
      if (!r.ok) return Response.json({ ok: false, service: "stocks-watch" }, { status: 503 });
      return Response.json({ ok: true, service: "stocks-watch", ...await r.json() });
    }
    if (url.pathname === "/api/data") {
      const r = await stub(env).fetch("https://do/get");
      if (!r.ok) return Response.json({ error: "feed unavailable" }, { status: 503 });
      const stored = await r.json();
      const data = JSON.parse(JSON.stringify(SEED));
      // F-03 serve-side whitelist: only schema keys from stored overrides
      // may reach the feed, so a stray stored key can never surface.
      Object.assign(data, Object.fromEntries(Object.entries(stored.overrides || {})
        .filter(([k]) => OVERRIDE_KEYS.includes(k))));
      if ((stored.overrides?.scenarios || stored.overrides?.snapshot) && !stored.overrides?.fan) data.fan = null;
      data.ledger = Array.isArray(data.ledger) ? data.ledger.flatMap(horizonRows) : [];
      // An import of the complete launch export also contains the older seed fan.
      if (data.snapshot.tsLabel?.includes("Nov 24, 2026") && data.fan &&
          data.ledger.some(r => r.id === "NVDA-2026-11-24-PM-002" && r.status === "Open")) {
        const archivedBands = { "1 day": [143,168], "1 week": [126,178] };
        if (data.fan.some(p => archivedBands[p.label] &&
            archivedBands[p.label].some((price, i) => price !== p.b80?.[i]))) data.fan = null;
      }
      data.entries = (stored.entries || []).concat(SEED.entries);
      data.improvements = (stored.improvements || []).concat(SEED.improvements);
      // A refresh replaces the ten-year feed. Use its recent sessions as soon
      // as it advances beyond the frozen, UTC-midnight candle export.
      const day = ts => Math.floor(ts / 86400);
      data.candles = day(HISTORY.at(-1)[0]) > day(CANDLES.at(-1)[0])
        ? HISTORY.slice(-CANDLES.length) : CANDLES;
      data.hourly = HOURLY;
      data.history = HISTORY;
      // Release 1A freshness contract (additive): expose the ingested market
      // blocks and forecast metadata. The SEED snapshot/tape/peers/expMove
      // fields above stay as the fallback; the page decides what to render
      // from data.market freshness. Chart selection: an ingested chart set
      // whose last history bar is newer than the baked HISTORY wins, and
      // candles are derived from its last CANDLES.length rows, mirroring the
      // baked-history reconcile above.
      data.market = stored.market || null;
      data.forecastMeta = stored.forecastMeta || {};
      data.watchlist = stored.watchlist || null;
      const mCharts = stored.market?.charts?.data;
      if (mCharts && Array.isArray(mCharts.history) && mCharts.history.length &&
          Array.isArray(mCharts.hourly) &&
          typeof mCharts.history.at(-1)[0] === "number" &&
          mCharts.history.at(-1)[0] > HISTORY.at(-1)[0]) {
        data.history = mCharts.history;
        data.hourly = mCharts.hourly;
        data.candles = mCharts.history.slice(-CANDLES.length);
      }
      return Response.json(data, { headers: { "cache-control": "public, max-age=30" } });
    }
    if (url.pathname === "/api/ingest" && request.method === "POST") {
      // Separate secret from /api/publish: the caller presents the ingest
      // token; only its SHA-256 hex digest is baked into the worker, and the
      // comparison is digest-to-digest. The publish token's digest differs,
      // so it is rejected here (and the ingest token fails /api/publish's
      // plaintext comparison against PUBLISH_TOKEN).
      if (!INGEST_SHA256) {
        return Response.json({ ok: false, error: "ingest disabled" }, { status: 503 });
      }
      const auth = request.headers.get("authorization") || "";
      const presented = auth.startsWith("Bearer ") ? auth.slice("Bearer ".length) : "";
      const digest = presented ? await sha256Hex(presented) : "";
      if (!digest || digest !== INGEST_SHA256) {
        return Response.json({ ok: false, error: "unauthorized" }, { status: 401 });
      }
      const body = await request.text();
      const r = await stub(env).fetch("https://do/ingest", { method: "POST", headers: { "content-type": "application/json" }, body });
      return new Response(await r.text(), { status: r.status, headers: { "content-type": "application/json" } });
    }
    if (url.pathname === "/api/publish" && request.method === "POST") {
      const auth = request.headers.get("authorization") || "";
      if (!env.PUBLISH_TOKEN || auth !== "Bearer " + env.PUBLISH_TOKEN) {
        return Response.json({ ok: false, error: "unauthorized" }, { status: 401 });
      }
      const body = await request.text();
      const r = await stub(env).fetch("https://do/publish", { method: "POST", headers: { "content-type": "application/json" }, body });
      return new Response(await r.text(), { status: r.status, headers: { "content-type": "application/json" } });
    }
    return new Response("not found", { status: 404 });
  }
};
