import assert from "node:assert/strict";
import { execFile } from "node:child_process";
import { mkdtemp, readFile, rm } from "node:fs/promises";
import { createServer } from "node:http";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import test from "node:test";
import { promisify } from "node:util";

const built = await readFile(new URL("./dist/worker.js", import.meta.url), "utf8");
const snapshot = JSON.parse(await readFile(new URL("./live-data-snapshot-2026-11-24.json", import.meta.url)));
const load = code => import("data:text/javascript;base64," + Buffer.from(code).toString("base64"));
const module = await load(built);

function fixture(mod = module, extraOverrides = null) {
  let saved = new Map([["overrides", {version: snapshot.version, ledger: snapshot.ledger,
    scenarios: snapshot.scenarios, snapshot: snapshot.snapshot, paperB: snapshot.paperB,
    ...(extraOverrides || {})}]]);
  const storage = {
    get: key => Array.isArray(key) ? new Map(key.map(k => [k, saved.get(k)])) : saved.get(key),
    async transaction(fn) {
      const staged = structuredClone(saved);
      const result = await fn({ get: k => staged.get(k), put: (k, v) => staged.set(k, v) });
      saved = staged;
      return result;
    }
  };
  const store = new mod.FeedStore({storage}, {});
  const env = {PUBLISH_TOKEN: "local-fixture", FEED: {idFromName: n => n, get: () =>
    ({fetch: (url, init) => store.fetch(new Request(url, init))})}};
  const request = (path, init) => mod.default.fetch(new Request("http://localhost"+path, init), env);
  const publish = body => request("/api/publish", {method: "POST",
    headers: {authorization: "Bearer local-fixture"}, body});
  const data = async () => (await request("/api/data")).json();
  return {request, publish, data};
}

test("legacy export reconciles horizons, active version and absent fan", async () => {
  const f = fixture();
  const state = await f.data();
  assert.deepEqual(state.ledger.map(r => [r.horizon, r.pUp, r.band]),
    [["1w",.45,"$128-$178"],["1d",.44,"$143-$168"],["1w",.43,"$126-$178"]]);
  assert.equal(state.fan, null);
  assert.equal((await (await f.request("/api/health")).json()).version,"v1.2");
});

test("publish errors survive the proxy and valid partial updates preserve the other desks", async () => {
  const f = fixture();
  assert.equal((await f.request("/api/publish",{method:"POST",body:"{}"})).status,401);
  for (const bad of ["{", "{}", '{"overrides":[]}']) {
    assert.equal((await f.publish(bad)).status,400);
  }
  await f.publish(JSON.stringify({overrides:{fan:snapshot.fan}}));
  assert.equal((await f.data()).fan,null);
  const revised = structuredClone(snapshot.fan);
  revised[1].b80 = [143,168];
  revised[2].b80 = [126,178];
  await f.publish(JSON.stringify({overrides:{fan:revised}}));
  const a = await f.data();
  assert.equal(a.fan.length,5);
  await f.publish(JSON.stringify({improvement:{text:"reviewed"}}));
  assert.deepEqual((await f.data()).fan,a.fan);
  await f.publish(JSON.stringify({entry:{kind:"brief",title:"new"}}));
  const b=await f.data();
  assert.equal(b.fan,null);
  assert.equal(b.entries[0].title,"new");
  assert.deepEqual(b.paperB,a.paperB);
});

test("refreshed history reaches the recent candles and preserves their window length", async () => {
  const last = snapshot.history.at(-1);
  const newer = [last[0]+86400,101,103,99,102,12345];
  const updated = built.replace(/^const HISTORY = .*;$/m,
    "const HISTORY = "+JSON.stringify([...snapshot.history,newer])+";");
  const state = await fixture(await load(updated)).data();
  assert.equal(state.candles.length,snapshot.candles.length);
  assert.deepEqual(state.candles.at(-1),newer);
});

test("an edition retry cannot duplicate the entry or overwrite a subsequent update", async () => {
  const f = fixture();
  const payload = {entry:{kind:"brief",forecastId:"NVDA-2026-11-25-AM-123",title:"fixture"},
    overrides:{policyRisk:20}};
  assert.equal((await f.publish(JSON.stringify(payload))).status,200);
  await f.publish(JSON.stringify({overrides:{policyRisk:30}}));
  assert.equal((await f.publish(JSON.stringify(payload))).status,200);
  payload.entry.title="revised";
  assert.equal((await f.publish(JSON.stringify(payload))).status,409);
  const state=await f.data();
  assert.equal(state.entries.filter(e=>e.forecastId===payload.entry.forecastId).length,1);
  assert.equal(state.policyRisk,30);
});

// --- F-03 (2026-11-29 fix program): /api/publish content schema ---
// One fixture per legitimate producer shape, built from the producers'
// own payload specs: (i) AM/PM edition brief, (ii) improvement cron,
// (iii) desk executor build_payload / publish.py publication().
const briefPayload = () => ({
  entry: { kind: "brief", edition: "AM", forecastId: "NVDA-2026-11-29-AM-777",
    tsLabel: "Sun Nov 29, 7:00 AM CT", alert: false, title: "Fixture brief",
    lead: "Lead line", body: "Body text" },
  overrides: {
    snapshot: snapshot.snapshot,
    scenarios: snapshot.scenarios,
    layers: snapshot.layers,
    policyRisk: 62,
    riskCap: snapshot.riskCap,
    fan: snapshot.fan,
    ledger: [{ id: "NVDA-2026-11-29-AM-777", pUp: 0.52, band: "$138-$165", status: "Open" }],
  },
});
const improvementPayload = () => ({
  improvement: { version: "v1.2", date: "2026-11-29", text: "Fixture improvement run." },
  overrides: {
    calib: { n: 6, brier: 0.2048, coverage: 100 },
    ledger: [{ id: "NVDA-2026-11-29-AM-777", pUp: 52, band: "$138-$165", status: "Open" }],
  },
});
const deskPayload = () => ({
  overrides: {
    forecastBook: {
      rows: [{ id: "NVDA-2026-11-29-AM-777", horizon: "1d", pUp: 0.52, band80: [138, 165], status: "Open" }],
      byHorizon: { "1d": { n: 5, nonOverlapping: 2, rps: 0.0738, brier: 0.2071, coverage: 100,
        interval80: 25.8, impliedRps: null, pairedN: 0, pairedRps: null,
        reliability: 0.2071, resolution: 0.16, uncertainty: 0.16 } },
    },
    paper: snapshot.paper,
    paperB: snapshot.paperB,
  },
});

test("publish schema accepts every legitimate producer shape and stores it (F-03 positives)", async () => {
  const f = fixture();
  assert.equal((await f.publish(JSON.stringify(briefPayload()))).status, 200);
  let state = await f.data();
  assert.equal(state.entries[0].title, "Fixture brief");
  assert.equal(state.entries[0].forecastId, "NVDA-2026-11-29-AM-777");
  assert.equal(state.policyRisk, 62);
  assert.equal(state.snapshot.price, snapshot.snapshot.price);
  assert.equal(state.fan.length, 5);
  assert.equal((await f.publish(JSON.stringify(improvementPayload()))).status, 200);
  state = await f.data();
  assert.equal(state.improvements[0].text, "Fixture improvement run.");
  assert.equal(state.calib.n, 6);
  assert.equal((await f.publish(JSON.stringify(deskPayload()))).status, 200);
  state = await f.data();
  assert.equal(state.forecastBook.rows[0].pUp, 0.52);
  assert.deepEqual(state.forecastBook.rows[0].band80, [138, 165]);
  assert.equal(state.paper.equity, snapshot.paper.equity);
  assert.equal(state.paperB.equity, snapshot.paperB.equity);
});

test("publish schema rejects extra keys and malformed inner blocks with 400 (F-03 negatives)", async () => {
  const f = fixture();
  const before = await f.data();
  const badEntry = briefPayload(); badEntry.entry.bogus = 1;
  const badOverrides = briefPayload(); badOverrides.overrides.bogus = 1;
  const badTop = { ...briefPayload(), bogus: {} };
  const badLedger = improvementPayload(); badLedger.overrides.ledger = { id: "x" };
  const badSnapshot = briefPayload(); badSnapshot.overrides.snapshot = { price: "150.49" };
  const badScenario = briefPayload(); badScenario.overrides.scenarios.w[0].bogus = 1;
  const badPaper = deskPayload(); badPaper.overrides.paper = { equity: "96343.65" };
  const badBook = deskPayload(); badBook.overrides.forecastBook.rows[0].pUp = 52;
  const badImprovement = improvementPayload(); badImprovement.improvement.bogus = 1;
  for (const bad of [badEntry, badOverrides, badTop, badLedger, badSnapshot,
                     badScenario, badPaper, badBook, badImprovement]) {
    const r = await f.publish(JSON.stringify(bad));
    assert.equal(r.status, 400, JSON.stringify(bad).slice(0, 120));
    assert.equal((await r.json()).ok, false);
  }
  const after = await f.data();
  assert.equal(after.entries.length, before.entries.length);
  assert.equal(after.improvements.length, before.improvements.length);
  assert.equal(after.policyRisk, before.policyRisk);
});

test("publish with a wrong token gets 401 and stores nothing (F-03)", async () => {
  const f = fixture();
  const r = await f.request("/api/publish", { method: "POST",
    headers: { authorization: "Bearer not-the-publish-token" },
    body: JSON.stringify(briefPayload()) });
  assert.equal(r.status, 401);
  assert.equal((await f.data()).entries[0].forecastId, undefined);
});

test("a stray pre-schema key in stored overrides never surfaces on /api/data (F-03 serve filter)", async () => {
  const f = fixture(module, { bogus: 1 });
  const state = await f.data();
  assert.equal(Object.hasOwn(state, "bogus"), false);
  assert.equal(state.snapshot.price, snapshot.snapshot.price);
  // And a valid publish still lands with the stray key present in storage.
  assert.equal((await f.publish(JSON.stringify({ overrides: { policyRisk: 33 } }))).status, 200);
  const after = await f.data();
  assert.equal(after.policyRisk, 33);
  assert.equal(Object.hasOwn(after, "bogus"), false);
});

test("built dashboard renders the audited archive in Chromium", {skip: !process.env.WATCH_TEST_BROWSER}, async () => {
  const f = fixture();
  const server=createServer(async (req,res) => {
    const response=await f.request(req.url);
    res.writeHead(response.status,Object.fromEntries(response.headers));
    res.end(await response.text());
  });
  const profile = await mkdtemp(join(tmpdir(),"nvda-browser-"));
  try {
    await new Promise(resolve => server.listen(0,"127.0.0.1",resolve));
    const {stdout}=await promisify(execFile)(process.env.WATCH_TEST_BROWSER,
      ["--headless","--disable-gpu","--no-first-run","--disable-extensions","--disable-background-networking",
        "--user-data-dir="+profile,"--dump-dom","--virtual-time-budget=4000",
        "http://127.0.0.1:"+server.address().port],{timeout:30000,maxBuffer:4*1024*1024});
    const dom=stdout.split("<script>")[0];
    assert.match(dom,/<td>1d<\/td><td>44%<\/td><td>\$143-\$168<\/td>/);
    assert.match(dom,/<td>1w<\/td><td>43%<\/td><td>\$126-\$178<\/td>/);
    assert.match(dom,/id="paperBNote"[^>]*>Opening audit:/);
    assert.match(dom,/id="fanMissing" class="note">This edition/);
    assert.match(dom,/id="bigPx"[^>]*>\$155\.38</);
    assert.match(dom,/499 forecasts, 100 non-overlapping/);
    assert.match(dom,/<td>Atlas paper rule<\/td><td>\$106\.08<\/td>/);
  } finally {
    server.closeAllConnections();
    await new Promise(resolve => server.close(resolve));
    assert.equal(dirname(resolve(profile)), resolve(tmpdir()));
    await rm(profile,{recursive:true,force:true,maxRetries:4,retryDelay:150});
  }
});
