// Release 1A ingest contract tests. Mirrors test_worker.mjs's harness: the
// built worker is loaded with a Map-backed Durable Object stub. The baked
// INGEST_SHA256 line is replaced with the digest of a known test token, so
// these tests never depend on (or expose) the real ~/.config token.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFile } from "node:fs/promises";
import test from "node:test";

const built = await readFile(new URL("./dist/worker.js", import.meta.url), "utf8");
const TEST_TOKEN = "test-ingest-token";
const TEST_DIGEST = createHash("sha256").update(TEST_TOKEN).digest("hex");
const load = code => import("data:text/javascript;base64," + Buffer.from(code).toString("base64"));

function codeWithDigest(digest) {
  const code = built.replace(/^const INGEST_SHA256 = .*;$/m, `const INGEST_SHA256 = "${digest}";`);
  if (code === built) {
    // No-op replace: the built worker already carries exactly this digest.
    // (The public tree ships an empty digest, so the no-digest case lands
    // here; in the operator's tree the baked digest differs and the
    // replace above does the work.)
    assert.ok(built.includes(`const INGEST_SHA256 = "${digest}";`),
      "INGEST_SHA256 line not found in built worker");
  }
  return code;
}

async function fixture(digest = TEST_DIGEST) {
  const mod = await load(codeWithDigest(digest));
  let saved = new Map();
  const storage = {
    get: key => Array.isArray(key) ? new Map(key.map(k => [k, saved.get(k)])) : saved.get(key),
    async transaction(fn) {
      const staged = structuredClone(saved);
      const result = await fn({ get: k => staged.get(k), put: (k, v) => staged.set(k, v) });
      saved = staged;
      return result;
    }
  };
  const store = new mod.FeedStore({ storage }, {});
  const env = { PUBLISH_TOKEN: "local-fixture", FEED: { idFromName: n => n, get: () =>
    ({ fetch: (url, init) => store.fetch(new Request(url, init)) }) } };
  const request = (path, init) => mod.default.fetch(new Request("http://localhost" + path, init), env);
  const ingest = (body, token = TEST_TOKEN) => request("/api/ingest", { method: "POST",
    headers: { authorization: "Bearer " + token, "content-type": "application/json" },
    body: typeof body === "string" ? body : JSON.stringify(body) });
  const data = async () => (await request("/api/data")).json();
  return { request, ingest, data };
}

const nowSec = () => Math.floor(Date.now() / 1000);
const fresh = sourceObs => ({ sourceObs, delayClass: "delayed-15m", quality: "ok" });
const snapBlock = (sourceObs, price = 200) =>
  ({ snapshot: { data: { price, chgPct: 1.5 }, fresh: fresh(sourceObs) } });

test("ingest disabled when no digest is baked in", async () => {
  const f = await fixture("");
  const r = await f.ingest(snapBlock(nowSec()));
  assert.equal(r.status, 503);
  assert.deepEqual(await r.json(), { ok: false, error: "ingest disabled" });
});

test("(i) ingest with the correct token is accepted and stamped", async () => {
  const f = await fixture();
  const before = await f.data();
  assert.equal(before.market, null);
  assert.deepEqual(before.forecastMeta, {});
  const r = await f.ingest(snapBlock(nowSec() - 60));
  assert.equal(r.status, 200);
  const body = await r.json();
  assert.equal(body.ok, true);
  assert.deepEqual(body.accepted, ["snapshot"]);
  assert.deepEqual(body.kept, []);
  const stored = (await f.data()).market.snapshot;
  assert.equal(stored.data.price, 200);
  assert.equal(typeof stored.publishedAt, "number");
  assert.ok(Math.abs(stored.publishedAt - nowSec()) <= 5);
});

test("(ii) wrong token gets 401", async () => {
  const f = await fixture();
  const r = await f.ingest(snapBlock(nowSec()), "not-the-token");
  assert.equal(r.status, 401);
  assert.equal((await f.data()).market, null);
});

test("(iii) publish and ingest tokens are not interchangeable", async () => {
  const f = await fixture();
  // The publish token must not work on /api/ingest.
  assert.equal((await f.ingest(snapBlock(nowSec()), "local-fixture")).status, 401);
  // The ingest token must not work on /api/publish.
  const r = await f.request("/api/publish", { method: "POST",
    headers: { authorization: "Bearer " + TEST_TOKEN }, body: "{}" });
  assert.equal(r.status, 401);
});

test("(iv)+(v) replayed and older sourceObs are kept, never resetting publishedAt", async () => {
  const f = await fixture();
  const t0 = nowSec() - 120;
  assert.deepEqual((await (await f.ingest(snapBlock(t0, 200))).json()).accepted, ["snapshot"]);
  const p1 = (await f.data()).market.snapshot.publishedAt;
  const realNow = Date.now;
  try {
    Date.now = () => realNow() + 120_000; // a later wall clock must not matter
    const replay = await (await f.ingest(snapBlock(t0, 999))).json();
    assert.deepEqual(replay.accepted, []);
    assert.deepEqual(replay.kept, ["snapshot"]);
    const older = await (await f.ingest(snapBlock(t0 - 3600, 555))).json();
    assert.deepEqual(older.kept, ["snapshot"]);
  } finally { Date.now = realNow; }
  const stored = (await f.data()).market.snapshot;
  assert.equal(stored.publishedAt, p1);
  assert.equal(stored.data.price, 200);
  assert.equal(stored.fresh.sourceObs, t0);
  // A strictly newer sourceObs does replace.
  const newer = await (await f.ingest(snapBlock(t0 + 60, 201))).json();
  assert.deepEqual(newer.accepted, ["snapshot"]);
  assert.equal((await f.data()).market.snapshot.data.price, 201);
});

test("(vi) malformed blocks are rejected with 400", async () => {
  const f = await fixture();
  const t0 = nowSec() - 60;
  const bad = [
    "{",                                                              // invalid JSON
    "[]",                                                             // body not an object
    "{}",                                                             // no blocks
    JSON.stringify({ bogus: { data: {}, fresh: fresh(t0) } }),        // unknown block
    JSON.stringify({ snapshot: { data: {} } }),                       // missing fresh
    JSON.stringify({ snapshot: { data: {}, fresh: { ...fresh(t0), sourceObs: -1 } } }),
    JSON.stringify({ snapshot: { data: {}, fresh: { ...fresh(t0), sourceObs: nowSec() + 7200 } } }),
    JSON.stringify({ snapshot: { data: {}, fresh: { ...fresh(t0), quality: "bogus" } } }),
    JSON.stringify({ snapshot: { data: {}, fresh: { ...fresh(t0), delayClass: "" } } }),
    JSON.stringify({ snapshot: { data: 42, fresh: fresh(t0) } }),      // payload not object/array
    JSON.stringify({ charts: { fresh: fresh(t0), data: {              // non-increasing timestamps
      hourly: [[t0, 1, 2, 1, 2, 10]], history: [[t0, 1, 2, 1, 2, 10], [t0, 1, 2, 1, 2, 10]] } } }),
    JSON.stringify({ forecastMeta: [{ id: "BAD-ID", issuedAt: "2026-11-28T12:00:00Z", spot: 200 }] }),
    JSON.stringify({ forecastMeta: [{ id: "NVDA-2026-11-28-AM-1", issuedAt: "2026-11-28T12:00:00Z", spot: "200" }] }),
  ];
  for (const body of bad) {
    const r = await f.ingest(body);
    assert.equal(r.status, 400, body);
    assert.equal((await r.json()).ok, false);
  }
  assert.equal((await f.data()).market, null);
});

test("(vii) /api/data exposes market and forecastMeta after ingest", async () => {
  const f = await fixture();
  const t0 = nowSec() - 60;
  const r = await f.ingest({
    ...snapBlock(t0),
    tape: { data: [["NVDA", 200, 1.5]], fresh: fresh(t0) },
    forecastMeta: [{ id: "NVDA-2026-11-28-AM-1", issuedAt: "2026-11-28T12:00:00Z", spot: 200,
      horizons: { "1d": { target: "2026-11-30", band: [190, 210], status: "pending" } } }],
  });
  assert.equal(r.status, 200);
  const body = await r.json();
  assert.deepEqual(body.accepted, ["snapshot", "tape", "forecastMeta"]);
  const state = await f.data();
  assert.equal(state.market.snapshot.data.price, 200);
  assert.deepEqual(state.market.tape.data, [["NVDA", 200, 1.5]]);
  assert.equal(state.market.tape.fresh.sourceObs, t0);
  assert.equal(state.forecastMeta["NVDA-2026-11-28-AM-1"].spot, 200);
  assert.deepEqual(state.forecastMeta["NVDA-2026-11-28-AM-1"].horizons["1d"].band, [190, 210]);
  // Seed fallback fields are untouched.
  assert.equal(state.snapshot.price, 155.38);
});

// --- Checker regressions (Wave 1, Release 1A) ---
// refresh_market.py's degraded shapes, copied from collect_market_blocks /
// make_block: tape and peers degrade as
//   make_block(None, snap_obs, "delayed-daily", quality="unavailable")
// and expMove as
//   make_block(None, snap_obs, "delayed", quality="unavailable")
// i.e. { data: null, fresh: { sourceObs, delayClass, quality: "unavailable" } }.
const unavail = (sourceObs, delayClass) =>
  ({ data: null, fresh: { sourceObs, delayClass, quality: "unavailable" } });

test("(viii) refresh's actual degraded tape/peers/expMove payload is accepted and stored", async () => {
  const f = await fixture();
  const t0 = nowSec() - 60;
  const r = await f.ingest({
    tape: unavail(t0, "delayed-daily"),
    peers: unavail(t0, "delayed-daily"),
    expMove: unavail(t0, "delayed"),
  });
  assert.equal(r.status, 200);
  const body = await r.json();
  assert.equal(body.ok, true);
  assert.deepEqual(body.accepted, ["tape", "peers", "expMove"]);
  const market = (await f.data()).market;
  for (const name of ["tape", "peers", "expMove"]) {
    assert.equal(market[name].data, null, name);
    assert.equal(market[name].fresh.quality, "unavailable", name);
    assert.equal(market[name].fresh.sourceObs, t0, name);
  }
  assert.equal(market.expMove.fresh.delayClass, "delayed");
});

test("(ix) mixed payload: valid snapshot + unavailable expMove is accepted, healthy block stored", async () => {
  const f = await fixture();
  const t0 = nowSec() - 60;
  const r = await f.ingest({ ...snapBlock(t0), expMove: unavail(t0, "delayed") });
  assert.equal(r.status, 200);
  assert.deepEqual((await r.json()).accepted, ["snapshot", "expMove"]);
  const market = (await f.data()).market;
  assert.equal(market.snapshot.data.price, 200);
  assert.equal(market.expMove.data, null);
  assert.equal(market.expMove.fresh.quality, "unavailable");
});

test("(x) degraded charts (data null + quality unavailable) is accepted on the same rule", async () => {
  const f = await fixture();
  const t0 = nowSec() - 60;
  const r = await f.ingest({ charts: unavail(t0, "daily-close") });
  assert.equal(r.status, 200);
  const stored = (await f.data()).market.charts;
  assert.equal(stored.data, null);
  assert.equal(stored.fresh.quality, "unavailable");
});

test("(xi) data null with quality ok or stale is still rejected with 400", async () => {
  const f = await fixture();
  const t0 = nowSec() - 60;
  for (const quality of ["ok", "stale"]) {
    const r = await f.ingest({ expMove: { data: null,
      fresh: { sourceObs: t0, delayClass: "delayed", quality } } });
    assert.equal(r.status, 400, quality);
    assert.equal((await r.json()).ok, false);
  }
  const r = await f.ingest({ charts: { data: null,
    fresh: { sourceObs: t0, delayClass: "daily-close", quality: "ok" } } });
  assert.equal(r.status, 400);
  assert.equal((await f.data()).market, null);
});

test("(xii) forecastMeta entry with an earnings horizon leg is accepted", async () => {
  const f = await fixture();
  const r = await f.ingest({ forecastMeta: [{
    id: "NVDA-2026-11-28-AM-1", issuedAt: "2026-11-28T12:00:00Z", spot: 200,
    horizons: { earnings: { target: "2027-02-23", band: [120, 195], status: "Open" } } }] });
  assert.equal(r.status, 200);
  assert.deepEqual((await r.json()).accepted, ["forecastMeta"]);
  const meta = (await f.data()).forecastMeta["NVDA-2026-11-28-AM-1"];
  assert.deepEqual(meta.horizons.earnings, { target: "2027-02-23", band: [120, 195], status: "Open" });
});

test("(xiii) forecastMeta entry with a fifth, unknown horizon is still rejected with 400", async () => {
  const f = await fixture();
  const leg = target => ({ target, band: [190, 210], status: "Open" });
  const r = await f.ingest({ forecastMeta: [{
    id: "NVDA-2026-11-28-AM-1", issuedAt: "2026-11-28T12:00:00Z", spot: 200,
    horizons: { "1d": leg("2026-11-30"), "1w": leg("2026-12-04"),
      "1m": leg("2026-12-29"), earnings: leg("2027-02-23"), "2w": leg("2026-12-11") } }] });
  assert.equal(r.status, 400);
  assert.match((await r.json()).error, /unknown horizon: 2w/);
  assert.deepEqual((await f.data()).forecastMeta, {});
});

// --- Watchlist block (frozen contract) ---
const wlEntry = (over = {}) => ({ symbol: "CRM", price: 250.5, chgPct: 1.25,
  priceAsOf: nowSec() - 120, nextEarnings: "2026-12-02", nextEarningsTime: "post",
  earningsAsOf: nowSec() - 120,
  impliedMove: { pct: 6.5, expiry: "2026-12-04", bucket: "1W" },
  impliedAsOf: nowSec() - 120, quality: "ok", ...over });
const wlBlock = (sourceObs, entries = [wlEntry()]) =>
  ({ watchlist: { data: entries, fresh: { sourceObs, delayClass: "delayed", quality: "ok" } } });
const wlUnavailable = (symbol) => wlEntry({ symbol, price: null, chgPct: null,
  priceAsOf: null, nextEarnings: null, nextEarningsTime: null, earningsAsOf: null,
  impliedMove: null, impliedAsOf: null, quality: "unavailable" });

test("watchlist: valid block is accepted, stored, and served on /api/data", async () => {
  const f = await fixture();
  const t0 = nowSec() - 60;
  assert.equal((await f.data()).watchlist, null);
  const r = await f.ingest(wlBlock(t0, [wlEntry(),
    wlEntry({ symbol: "MDB", quality: "partial", impliedMove: null, impliedAsOf: null }),
    wlUnavailable("SNOW")]));
  assert.equal(r.status, 200);
  assert.deepEqual((await r.json()).accepted, ["watchlist"]);
  const stored = (await f.data()).watchlist;
  assert.equal(stored.data.length, 3);
  assert.equal(stored.data[0].symbol, "CRM");
  assert.equal(stored.data[0].impliedMove.bucket, "1W");
  assert.equal(stored.fresh.sourceObs, t0);
  assert.equal(typeof stored.publishedAt, "number");
});

test("watchlist: replayed or older sourceObs is kept", async () => {
  const f = await fixture();
  const t0 = nowSec() - 120;
  assert.deepEqual((await (await f.ingest(wlBlock(t0))).json()).accepted, ["watchlist"]);
  const replay = await (await f.ingest(wlBlock(t0, [wlEntry({ price: 999 })]))).json();
  assert.deepEqual(replay.accepted, []);
  assert.deepEqual(replay.kept, ["watchlist"]);
  const older = await (await f.ingest(wlBlock(t0 - 3600, [wlEntry({ price: 555 })]))).json();
  assert.deepEqual(older.kept, ["watchlist"]);
  const stored = (await f.data()).watchlist;
  assert.equal(stored.data[0].price, 250.5);
  assert.equal(stored.fresh.sourceObs, t0);
  const newer = await (await f.ingest(wlBlock(t0 + 60, [wlEntry({ price: 260 })]))).json();
  assert.deepEqual(newer.accepted, ["watchlist"]);
  assert.equal((await f.data()).watchlist.data[0].price, 260);
});

test("watchlist: entry with an extra key such as score is rejected with 400", async () => {
  const f = await fixture();
  const r = await f.ingest(wlBlock(nowSec() - 60, [wlEntry({ score: 42 })]));
  assert.equal(r.status, 400);
  assert.equal((await r.json()).ok, false);
  assert.equal((await f.data()).watchlist, null);
});

test("watchlist: impliedMove with an extra key is rejected with 400", async () => {
  const f = await fixture();
  const entry = wlEntry({ impliedMove: { pct: 6.5, expiry: "2026-12-04",
    bucket: "1W", probability: 0.5 } });
  const r = await f.ingest(wlBlock(nowSec() - 60, [entry]));
  assert.equal(r.status, 400);
  assert.equal((await f.data()).watchlist, null);
});

test("watchlist: unknown symbol is rejected with 400", async () => {
  const f = await fixture();
  const r = await f.ingest(wlBlock(nowSec() - 60, [wlEntry({ symbol: "TSLA" })]));
  assert.equal(r.status, 400);
  assert.equal((await f.data()).watchlist, null);
});

test("watchlist: duplicate symbols are rejected with 400", async () => {
  const f = await fixture();
  const r = await f.ingest(wlBlock(nowSec() - 60, [wlEntry(), wlEntry()]));
  assert.equal(r.status, 400);
  assert.equal((await f.data()).watchlist, null);
});

test("watchlist: price null but quality ok is rejected with 400", async () => {
  const f = await fixture();
  const r = await f.ingest(wlBlock(nowSec() - 60,
    [wlEntry({ price: null, quality: "ok" })]));
  assert.equal(r.status, 400);
  assert.equal((await f.data()).watchlist, null);
  // And the mirror: quality unavailable with a price present.
  const r2 = await f.ingest(wlBlock(nowSec() - 60,
    [wlEntry({ quality: "unavailable" })]));
  assert.equal(r2.status, 400);
});

// --- T1 audit 2026-11-29: inner-payload and calendar-date validation ---
test("ingest rejects drifted inner payload shapes instead of storing them", async () => {
  const f = await fixture();
  const t0 = nowSec() - 60;
  const bad = [
    { snapshot: { data: { price: "200" }, fresh: fresh(t0) } },        // string price
    { snapshot: { data: [200], fresh: fresh(t0) } },                   // array snapshot
    { snapshot: { data: { price: -3 }, fresh: fresh(t0) } },           // negative price
    { snapshot: { data: { price: 200, vol: "lots" }, fresh: fresh(t0) } },
    { tape: { data: [["NVDA", 200]], fresh: fresh(t0) } },             // row too narrow
    { tape: { data: [["NVDA", "200", 1.5]], fresh: fresh(t0) } },      // string price
    { peers: { data: [["NVDA", "up"]], fresh: fresh(t0) } },           // string pct
    { expMove: { data: [{ h: "2D", pct: 5 }], fresh: fresh(t0) } },    // unknown horizon
    { expMove: { data: [{ h: "1D", pct: 0 }], fresh: fresh(t0) } },    // zero move
    { expMove: { data: [{ h: "1D", pct: "5.9" }], fresh: fresh(t0) } },
  ];
  for (const body of bad) {
    const r = await f.ingest(body);
    assert.equal(r.status, 400, JSON.stringify(body));
  }
  assert.equal((await f.data()).market, null);
  // The shapes refresh actually emits (incl. null tape price) still pass.
  const ok = await f.ingest({
    snapshot: { data: { price: 200, chg: 1, chgPct: 0.5, open: 199, high: 201,
      low: 198, prevClose: 199, vol: 12345, tsLabel: "Close · Fri Nov 27, 2026 ET" },
      fresh: fresh(t0) },
    tape: { data: [["NVDA", 200, 0.5], ["SOXX", null, -8.0]], fresh: fresh(t0) },
    peers: { data: [["NVDA", 0.5]], fresh: fresh(t0) },
    expMove: { data: [{ h: "1W", pct: 6.0 }], fresh: fresh(t0) },
  });
  assert.equal(ok.status, 200);
});

test("ingest rejects impossible calendar dates in watchlist and forecastMeta", async () => {
  const f = await fixture();
  const t0 = nowSec() - 60;
  for (const badDate of ["2026-02-30", "2026-13-01", "2026-04-31", "2027-02-29"]) {
    const r = await f.ingest(wlBlock(t0, [wlEntry({ nextEarnings: badDate })]));
    assert.equal(r.status, 400, badDate);
    const r2 = await f.ingest(wlBlock(t0, [wlEntry({
      impliedMove: { pct: 5, expiry: badDate, bucket: "1W" } })]));
    assert.equal(r2.status, 400, "expiry " + badDate);
    const r3 = await f.ingest({ forecastMeta: [{
      id: "NVDA-2026-11-28-AM-1", issuedAt: "2026-11-28T12:00:00Z", spot: 200,
      horizons: { "1d": { target: badDate, band: [190, 210], status: "Open" } } }] });
    assert.equal(r3.status, 400, "target " + badDate);
  }
  // A real leap day is accepted.
  const ok = await f.ingest(wlBlock(t0, [wlEntry({ nextEarnings: "2028-02-29" })]));
  assert.equal(ok.status, 200);
});

test("forecastMeta rejects non-positive spot and reversed bands", async () => {
  const f = await fixture();
  const base = { id: "NVDA-2026-11-28-AM-1", issuedAt: "2026-11-28T12:00:00Z" };
  for (const entry of [
    { ...base, spot: 0 }, { ...base, spot: -5 },
    { ...base, spot: 200, horizons: { "1d": { target: "2026-11-30", band: [210, 190], status: "Open" } } },
  ]) {
    const r = await f.ingest({ forecastMeta: [entry] });
    assert.equal(r.status, 400, JSON.stringify(entry));
  }
  assert.deepEqual((await f.data()).forecastMeta, {});
});

test("newer ingested charts replace history/hourly/candles in /api/data", async () => {
  const f = await fixture();
  const base = await f.data();
  const lastBaked = base.history.at(-1)[0];
  const row = [lastBaked + 86400, 160, 162, 159, 161, 123456];
  const olderRow = [lastBaked, 155, 156, 154, 155.38, 999];
  const r = await f.ingest({ charts: { fresh: fresh(row[0]), data: {
    hourly: [row], history: [olderRow, row] } } });
  assert.equal(r.status, 200);
  const state = await f.data();
  assert.deepEqual(state.history.at(-1), row);
  assert.deepEqual(state.hourly, [row]);
  // Candles are the stored history's last CANDLES.length rows (here: both rows).
  assert.deepEqual(state.candles, [olderRow, row]);
  // An ingested chart set that is NOT newer than the baked history changes nothing.
  const f2 = await fixture();
  const staleRow = [lastBaked - 86400, 1, 2, 1, 2, 10];
  await f2.ingest({ charts: { fresh: fresh(staleRow[0]), data: { hourly: [staleRow], history: [staleRow] } } });
  const state2 = await f2.data();
  assert.deepEqual(state2.history.at(-1)[0], lastBaked);
});
