// Page-logic regression tests (T1 audit 2026-11-29). The page's pure
// helpers are extracted from src/page.html by name and evaluated with
// minimal stubs, so a silent-degradation fix in the page is covered
// without a browser. DOM-bound renderers are covered by source checks
// only where noted.
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";

const html = await readFile(new URL("./src/page.html", import.meta.url), "utf8");

function extractFn(name) {
  const start = html.indexOf("function " + name + "(");
  assert.notEqual(start, -1, "function " + name + " not found in page.html");
  let depth = 0, i = html.indexOf("{", start);
  const bodyStart = i;
  for (; i < html.length; i++) {
    if (html[i] === "{") depth++;
    else if (html[i] === "}") { depth--; if (!depth) break; }
  }
  return html.slice(start, i + 1);
}

const names = ["fmt", "pupPct", "esc", "tapeHTML", "snapForDisplay",
  "etDateStr", "lastChartDate", "marketBlock", "fmtObs", "fmtPub",
  "isStaleByAge", "freshHTML", "fmtYmd", "impliedMoveCell",
  "watchlistFreshHTML", "expMoveSourceNote", "chartsFallbackNote"];
const staleVar = html.match(/var STALE_AGE_SEC=[^;]+;/);
assert.ok(staleVar, "STALE_AGE_SEC not found");
const factory = new Function("DATA", "Date",
  staleVar[0] + "\n" + names.map(extractFn).join("\n") +
  "\nreturn {fmt,pupPct,esc,tapeHTML,snapForDisplay,etDateStr,lastChartDate,marketBlock,fmtObs,fmtPub,isStaleByAge,freshHTML,fmtYmd,impliedMoveCell,watchlistFreshHTML,expMoveSourceNote,chartsFallbackNote,STALE_AGE_SEC};");

function makePage(data, nowMs) {
  const RealDate = Date;
  class FakeDate extends RealDate {
    static now() { return nowMs; }
  }
  return factory(data, FakeDate);
}

const nowSec = () => Math.floor(Date.now() / 1000);

test("fmt renders non-finite numbers as a dash, never NaN/Infinity", () => {
  const P = makePage({}, Date.now());
  assert.equal(P.fmt(NaN), "—");
  assert.equal(P.fmt(Infinity), "—");
  assert.equal(P.fmt("abc"), "—");
  assert.equal(P.fmt(null), "—");
  assert.equal(P.fmt(1234.5, 2), "1,234.50");
  assert.equal(P.fmt(-5.86, 2), "-5.86");
});

test("pupPct accepts both fraction (0.52) and percent (52) ledger shapes", () => {
  const P = makePage({}, Date.now());
  assert.equal(P.pupPct(0.52), "52%");
  assert.equal(P.pupPct(52), "52%");
  assert.equal(P.pupPct(0.45), "45%");
  assert.equal(P.pupPct(null), "—");
});

test("tapeHTML renders a null change as a dash, not a down 0.00% arrow", () => {
  const P = makePage({}, Date.now());
  const out = P.tapeHTML([["SOXX", null, -8.0], ["XYZ", 100, null]]);
  assert.match(out, /▼ 8\.00%/);
  assert.ok(!out.includes("0.00%"), out);
  assert.match(out, /XYZ/);
});

test("snapForDisplay merges same-session edition fields the market block omits", () => {
  const P = makePage({}, Date.now());
  const market = { price: 150.49, prevClose: 149.3, vol: 185759600,
    tsLabel: "Close · Fri Nov 27, 2026 ET" };
  const edition = { price: 150.49, prevClose: 149.3, vol: 185290234,
    after: 149.8, afterPct: -0.46, avgVol: 337302958, mcapT: 3.6,
    target: 258.89, nextEarnings: "2027-02-23", tsLabel: "Sun Nov 29, 7:00 AM CT — Fri close" };
  const merged = P.snapForDisplay(market, edition);
  assert.equal(merged.after, 149.8);
  assert.equal(merged.avgVol, 337302958);
  assert.equal(merged.mcapT, 3.6);
  assert.equal(merged.target, 258.89);
  assert.equal(merged.nextEarnings, "2027-02-23");
  assert.equal(merged.vol, 185759600); // market value wins where present
  assert.equal(merged.tsLabel, edition.tsLabel); // edition context label wins
  // A different session (price moved) must NOT inherit stale edition fields.
  const other = P.snapForDisplay({ price: 160, prevClose: 150.49 }, edition);
  assert.equal(other.after, undefined);
  assert.equal(other.price, 160);
  // Unavailable market block stays unavailable.
  assert.equal(P.snapForDisplay(null, edition), edition);
});

test("freshHTML goes Stale on wall-clock age even when every block froze together", () => {
  const now = nowSec();
  const bar = now - 10 * 86400; // 10 days ago
  const data = { candles: [[bar, 1, 2, 1, 2, 10]], history: [],
    market: { snapshot: { data: { price: 150 }, publishedAt: bar,
      fresh: { sourceObs: bar, delayClass: "delayed-daily", quality: "ok" } } } };
  const P = makePage(data, now * 1000);
  const out = P.freshHTML("snapshot");
  assert.match(out, /badge stale/);
  assert.match(out, /session of/);
  assert.ok(!out.includes("9:30"), out); // bar open stamp is not an observation time
});

test("freshHTML stays clean for a recent daily-close block and labels the session date", () => {
  const now = nowSec();
  const data = { candles: [[now - 3600, 1, 2, 1, 2, 10]], history: [],
    market: { snapshot: { data: { price: 150 }, publishedAt: now - 600,
      fresh: { sourceObs: now - 3600, delayClass: "delayed-daily", quality: "ok" } } } };
  const P = makePage(data, now * 1000);
  const out = P.freshHTML("snapshot");
  assert.ok(!out.includes("badge stale"), out);
  assert.ok(!out.includes("badge unavail"), out);
  assert.match(out, /session of/);
});

test("drawScen guards a missing horizon instead of blanking the card (source check)", () => {
  const i = html.indexOf("function drawScen(");
  const seg = html.slice(i, i + 600);
  assert.match(seg, /published no/);
  assert.match(seg, /!list\|\|!list\.length/);
});

test("F-13: expMoveSourceNote flags a live market expMove block as nearest-expiry only", () => {
  const withLive = makePage({ market: { expMove: { data: [{ h: "1W", pct: 6 }],
    fresh: { sourceObs: 1, delayClass: "delayed", quality: "ok" } } } }, Date.now());
  assert.equal(withLive.expMoveSourceNote(), "nearest options expiry only");
  const unavailable = makePage({ market: { expMove: { data: null,
    fresh: { sourceObs: 1, delayClass: "delayed", quality: "unavailable" } } } }, Date.now());
  assert.equal(unavailable.expMoveSourceNote(), "");
  assert.equal(makePage({}, Date.now()).expMoveSourceNote(), "");
  assert.match(html, /id="expMoveNote"/);
});

test("F-15: chartsFallbackNote labels the baked chart when the charts block is unavailable", () => {
  const unavail = makePage({ market: { charts: { data: null,
    fresh: { sourceObs: 1, delayClass: "daily-close", quality: "unavailable" } } } }, Date.now());
  assert.match(unavail.chartsFallbackNote(), /baked historical dataset/);
  const live = makePage({ market: { charts: { data: { hourly: [], history: [] },
    fresh: { sourceObs: 1, delayClass: "daily-close", quality: "ok" } } } }, Date.now());
  assert.equal(live.chartsFallbackNote(), "");
  assert.equal(makePage({}, Date.now()).chartsFallbackNote(), "");
  assert.match(html, /id="chartsFallbackNote"/);
});

test("F-14: a partial watchlist entry with no implied move reads unavailable, not a bare dash", () => {
  const P = makePage({}, Date.now());
  assert.equal(P.impliedMoveCell({ impliedMove: null, quality: "partial" }), "unavailable");
  assert.equal(P.impliedMoveCell({ impliedMove: null, quality: "unavailable" }), "—");
  assert.match(P.impliedMoveCell({ impliedMove: { pct: 10.58, expiry: "2026-12-04" }, quality: "ok" }),
    /±10\.6% · expiry Dec 4, 2026/);
});

test("F-14: watchlistFreshHTML surfaces the block's own freshness at block level", () => {
  const now = nowSec();
  const data = { candles: [[now - 3600, 1, 2, 1, 2, 10]], history: [] };
  const P = makePage(data, now * 1000);
  const W = { data: [{ symbol: "CRM" }], publishedAt: now - 600,
    fresh: { sourceObs: now - 3600, delayClass: "delayed", quality: "ok" } };
  const out = P.watchlistFreshHTML(W);
  assert.match(out, /Watchlist as of/);
  assert.match(out, /delayed/);
  assert.match(out, /published/);
  const stale = { ...W, fresh: { ...W.fresh, sourceObs: now - 10 * 86400 } };
  assert.match(P.watchlistFreshHTML(stale), /badge stale/);
});

test("drawDD hover date is pinned to UTC like the other daily labels (source check)", () => {
  const i = html.indexOf("function drawDD(");
  const seg = html.slice(i, i + 900);
  assert.match(seg, /timeZone:'UTC'/);
});
