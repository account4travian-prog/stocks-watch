import assert from "node:assert/strict";
import { execFile } from "node:child_process";
import { mkdtemp, readFile, rm } from "node:fs/promises";
import { createServer } from "node:http";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import test from "node:test";
import { promisify } from "node:util";

const built = await readFile(new URL("../../site/dist/worker.js", import.meta.url), "utf8");
const snapshot = JSON.parse(await readFile(new URL("../../site/live-data-snapshot-2026-11-24.json", import.meta.url)));
const load = code => import("data:text/javascript;base64," + Buffer.from(code).toString("base64"));
const module = await load(built);

function fixture(mod = module) {
  let saved = new Map([["overrides", {version: snapshot.version, ledger: snapshot.ledger,
    scenarios: snapshot.scenarios, snapshot: snapshot.snapshot, paperB: snapshot.paperB}]]);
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
