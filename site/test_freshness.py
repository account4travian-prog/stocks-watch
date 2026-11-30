#!/usr/bin/env python3
"""Offline tests for refresh_market.py's pure logic and the ingest
contract (Release 1A). Stdlib only; no network — every fetch is a stub.

Run: python3 -m unittest test_freshness -v   (from ~/workspace/stocks-page)
"""
import http.client
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import refresh_market as rm


def ts(iso):
    return int(datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp())


CALENDAR = json.loads(rm.CALENDAR_PATH.read_text(encoding="utf-8"))
CLOSES = rm.session_close_epochs(CALENDAR)


def chart_payload(closes_prices, start_ts):
    n = len(closes_prices)
    stamps = [start_ts + i * 86400 for i in range(n)]
    return {"chart": {"result": [{
        "meta": {"symbol": "NVDA"}, "timestamp": stamps,
        "indicators": {"quote": [{
            "open": [c - 1 for c in closes_prices],
            "high": [c + 2 for c in closes_prices],
            "low": [c - 2 for c in closes_prices],
            "close": list(closes_prices),
            "volume": [1000] * n}]}}]}}


ROWS = [[1000, 99, 102, 98, 100, 5000], [2000, 100, 105, 99, 104, 6000]]


def realistic_chart(url):
    """URL-aware chart stub: fetch_charts now rejects truncated
    history / thin hourly payloads, so run-level stubs must serve a
    full 10y history and a 5+ day hourly series for those URLs."""
    if "range=10y" in url:
        return chart_payload([100.0] * 3400, ts("2016-11-25T14:30:00Z"))
    if "interval=60m" in url:
        return chart_payload([100, 101, 102, 103, 104, 105],
                             ts("2026-11-20T14:30:00Z"))
    return chart_payload([100, 101, 102], ts("2026-11-25T14:30:00Z"))


class SessionCalendarTests(unittest.TestCase):
    def test_latest_completed_across_weekend(self):
        # Sat Nov 28, 2026 -> latest completed is Fri Nov 27's early close.
        self.assertEqual(rm.latest_completed_session(ts("2026-11-28T15:00:00Z"), CLOSES),
                         ts("2026-11-27T18:00:00Z"))
        # Mon Nov 30 before the close -> still Fri Nov 27.
        self.assertEqual(rm.latest_completed_session(ts("2026-11-30T15:00:00Z"), CLOSES),
                         ts("2026-11-27T18:00:00Z"))
        # Mon Nov 30 after the close -> Nov 30 itself.
        self.assertEqual(rm.latest_completed_session(ts("2026-11-30T22:00:00Z"), CLOSES),
                         ts("2026-11-30T21:00:00Z"))

    def test_latest_completed_across_thanksgiving_holiday(self):
        # Thu Nov 26, 2026 is Thanksgiving: no session in the calendar.
        self.assertFalse(rm.is_session_day("2026-11-26", CLOSES))
        self.assertTrue(rm.is_session_day("2026-11-25", CLOSES))
        self.assertTrue(rm.is_session_day("2026-11-27", CLOSES))
        # On the holiday, and on Fri before its 13:00 ET early close,
        # the latest completed session is still Wed Nov 25.
        self.assertEqual(rm.latest_completed_session(ts("2026-11-26T15:00:00Z"), CLOSES),
                         ts("2026-11-25T21:00:00Z"))
        self.assertEqual(rm.latest_completed_session(ts("2026-11-27T15:00:00Z"), CLOSES),
                         ts("2026-11-25T21:00:00Z"))
        self.assertEqual(rm.latest_completed_session(ts("2026-11-27T19:00:00Z"), CLOSES),
                         ts("2026-11-27T18:00:00Z"))

    def test_no_change_detection(self):
        # Charts last bar = Fri Nov 27 session (09:30 ET open stamp),
        # evaluated on the weekend: no-change holds.
        bar = ts("2026-11-27T14:30:00Z")
        self.assertTrue(rm.detect_no_change(bar, CLOSES, ts("2026-11-28T15:00:00Z")))
        self.assertTrue(rm.detect_no_change(bar, CLOSES, ts("2026-11-29T15:00:00Z")))
        # On Mon Nov 30 (a session day) the same bar is not no-change.
        self.assertFalse(rm.detect_no_change(bar, CLOSES, ts("2026-11-30T15:00:00Z")))
        # A bar from Wed Nov 25 is behind the latest completed session.
        self.assertFalse(rm.detect_no_change(ts("2026-11-25T14:30:00Z"), CLOSES,
                                             ts("2026-11-28T15:00:00Z")))


class KeepRuleTests(unittest.TestCase):
    def test_repeated_payload_is_kept(self):
        blocks = {"charts": rm.make_block({"hourly": [], "history": []},
                                          ts("2026-11-27T14:30:00Z"), "daily-close"),
                  "snapshot": rm.make_block({"price": 150.49},
                                            ts("2026-11-27T14:30:00Z"), "delayed-daily")}
        existing = json.loads(json.dumps(blocks))  # stored copy, same sourceObs
        self.assertEqual(rm.blocks_to_publish(blocks, existing), [])
        self.assertFalse(rm.block_is_newer(blocks["snapshot"], existing["snapshot"]))
        self.assertTrue(rm.should_skip_publish(blocks, existing, CLOSES,
                                               ts("2026-11-28T15:00:00Z")))
        newer = {"snapshot": rm.make_block({"price": 151.0},
                                           ts("2026-11-30T14:30:00Z"), "delayed-daily")}
        self.assertTrue(rm.block_is_newer(newer["snapshot"], existing["snapshot"]))


class MathTests(unittest.TestCase):
    def test_chg_pct_from_two_closes(self):
        self.assertEqual(rm.chg_pct(100, 105), 5.0)
        self.assertEqual(rm.chg_pct(200, 190), -5.0)
        self.assertEqual(rm.chg_pct(165.05, 155.38), -5.86)
        self.assertEqual(rm.chg_fields(ROWS), (104, 4, 4.0))

    def test_exp_move_bucket_mapping(self):
        self.assertEqual(rm.exp_move_bucket(1), "1D")
        self.assertEqual(rm.exp_move_bucket(2), "1D")
        self.assertEqual(rm.exp_move_bucket(8), "1W")
        self.assertEqual(rm.exp_move_bucket(9), "1W")
        self.assertEqual(rm.exp_move_bucket(30), "1M")
        self.assertEqual(rm.exp_move_bucket(35), "1M")
        self.assertIsNone(rm.exp_move_bucket(40))
        self.assertIsNone(rm.exp_move_bucket(36))


class ForecastMetaTests(unittest.TestCase):
    def test_book_schema_mapping(self):
        editions = [{"id": "NVDA-2026-11-25-AM-001",
                     "issuedAt": "2026-11-25T07:08:00-06:00", "spot": 155.38,
                     "horizons": {"1d": {"targetClose": "2026-11-25T16:00:00-05:00",
                                         "band80": [141, 166]},
                                  "1w": {"targetClose": "2026-12-02T16:00:00-05:00",
                                         "band80": [127, 176]}}}]
        meta = rm.build_forecast_meta(editions, {"2026-11-25T21:00:00+00:00"}, CLOSES)
        self.assertEqual(meta, [{"id": "NVDA-2026-11-25-AM-001",
                                 "issuedAt": "2026-11-25T07:08:00-06:00",
                                 "spot": 155.38,
                                 "horizons": {
                                     "1d": {"target": "2026-11-25",
                                            "band": [141, 166], "status": "Resolved"},
                                     "1w": {"target": "2026-12-02",
                                            "band": [127, 176], "status": "Open"}}}])

    def test_target_derivation_fallback(self):
        self.assertEqual(rm.target_session_date("2026-11-25", "1d", CLOSES), "2026-11-27")
        self.assertEqual(rm.target_session_date("2026-11-25", "1w", CLOSES), "2026-12-03")


class RunFailureTests(unittest.TestCase):
    def _run(self, **kw):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = rm.run(**kw)
        return rc, out.getvalue(), err.getvalue()

    def test_upstream_failure_publishes_nothing(self):
        posts = []

        def bad_fetch(url):
            raise RuntimeError("curl failed: boom")

        rc, out, _ = self._run(fetch_json_fn=bad_fetch,
                               post_fn=lambda p: posts.append(p) or (200, {}),
                               get_fn=lambda: (200, {"market": None}),
                               now_ts=ts("2026-11-28T15:00:00Z"))
        self.assertNotEqual(rc, 0)
        self.assertEqual(posts, [])
        self.assertFalse(json.loads(out.strip().splitlines()[-1])["ok"])

    def test_snapshot_failure_publishes_nothing(self):
        posts = []

        def stub_fetch(url):
            return realistic_chart(url)

        with patch.object(rm, "fetch_symbol_rows",
                          side_effect=RuntimeError("yahoo down")):
            rc, _, _ = self._run(fetch_json_fn=stub_fetch,
                                 post_fn=lambda p: posts.append(p) or (200, {}),
                                 get_fn=lambda: (200, {"market": None}),
                                 now_ts=ts("2026-11-28T15:00:00Z"))
        self.assertNotEqual(rc, 0)
        self.assertEqual(posts, [])

    def test_ingest_route_missing_is_clean_nonzero(self):
        def stub_fetch(url):
            if "nasdaq" in url:
                raise RuntimeError("no chain")
            return realistic_chart(url)

        with patch.object(rm, "fetch_symbol_rows", return_value=ROWS):
            rc, out, err = self._run(fetch_json_fn=stub_fetch,
                                     post_fn=lambda p: (404, None),
                                     get_fn=lambda: (200, {"market": None}),
                                     now_ts=ts("2026-11-28T15:00:00Z"))
        self.assertNotEqual(rc, 0)
        self.assertIn("404", err)
        self.assertNotIn("Traceback", err)


class NetworkFailureTests(unittest.TestCase):
    def _run(self, **kw):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = rm.run(**kw)
        return rc, out.getvalue(), err.getvalue()

    def _stub_fetch(self, url):
        if "nasdaq" in url:
            raise RuntimeError("no chain")
        return realistic_chart(url)

    def test_post_incomplete_read_is_clean_failure(self):
        # Direct helper: curl transport stubbed to simulate
        # transport failure -> (None, None).
        with patch.object(rm, "_curl_transport",
                          return_value=(None, None)):
            self.assertEqual(rm.http_post_ingest({"x": 1}, "token"),
                             (None, None))
        # Run level: POST helper raising IncompleteRead -> clean failure.
        def bad_post(payload):
            raise http.client.IncompleteRead(b"partial", 5)

        with patch.object(rm, "fetch_symbol_rows", return_value=ROWS):
            rc, out, err = self._run(
                fetch_json_fn=self._stub_fetch, post_fn=bad_post,
                get_fn=lambda: (200, {"market": None}),
                now_ts=ts("2026-11-28T15:00:00Z"))
        self.assertNotEqual(rc, 0)
        self.assertNotIn("Traceback", err)
        summary = json.loads(out.strip().splitlines()[-1])
        self.assertFalse(summary["ok"])
        self.assertFalse(summary["verified"])
        self.assertEqual(summary["accepted"], [])

    def test_get_connection_reset_is_clean_failure(self):
        # Direct helper: curl transport stubbed to simulate
        # transport failure -> (None, None).
        with patch.object(rm, "_curl_transport",
                          return_value=(None, None)):
            self.assertEqual(rm.http_get_data(), (None, None))
        # Run level: GET-data helper raising ConnectionResetError
        # (a ConnectionError subclass) -> clean failure, nothing posted.
        posts = []

        def bad_get():
            raise ConnectionResetError("reset by peer")

        with patch.object(rm, "fetch_symbol_rows", return_value=ROWS):
            rc, out, err = self._run(
                fetch_json_fn=self._stub_fetch,
                post_fn=lambda p: posts.append(p) or (200, {}),
                get_fn=bad_get, now_ts=ts("2026-11-28T15:00:00Z"))
        self.assertNotEqual(rc, 0)
        self.assertEqual(posts, [])
        self.assertNotIn("Traceback", err)
        summary = json.loads(out.strip().splitlines()[-1])
        self.assertFalse(summary["ok"])
        self.assertFalse(summary["verified"])

    def test_verify_remote_disconnected_is_could_not_verify(self):
        # Verification GET raises RemoteDisconnected after a
        # successful POST -> failure that says "could not verify".
        calls = {"get": 0, "posted": []}

        def flaky_get():
            calls["get"] += 1
            if calls["get"] == 1:
                return 200, {"market": None}
            raise http.client.RemoteDisconnected("remote closed connection")

        def ok_post(payload):
            calls["posted"].append(payload)
            return 200, {"ok": True}

        with patch.object(rm, "fetch_symbol_rows", return_value=ROWS):
            rc, out, err = self._run(
                fetch_json_fn=self._stub_fetch, post_fn=ok_post,
                get_fn=flaky_get, now_ts=ts("2026-11-28T15:00:00Z"))
        self.assertNotEqual(rc, 0)
        self.assertEqual(len(calls["posted"]), 1)
        self.assertIn("could not verify", err)
        self.assertIn("published but could not verify", err)
        self.assertNotIn("Traceback", err)
        summary = json.loads(out.strip().splitlines()[-1])
        self.assertFalse(summary["ok"])
        self.assertFalse(summary["verified"])


class RunSuccessTests(unittest.TestCase):
    def test_publish_and_verify_round_trip(self):
        state = {"market": None, "posted": []}

        def stub_fetch(url):
            if "nasdaq" in url:
                return {"data": {"table": {"rows": [
                    {"expiryDate": "Nov 30, 2026"},
                    {"strike": "104", "c_Bid": "3.0", "c_Ask": "3.4",
                     "p_Bid": "2.6", "p_Ask": "3.0"}]}}}
            return realistic_chart(url)

        def fake_post(payload):
            state["posted"].append(payload)
            state["market"] = {k: v for k, v in payload.items()
                                if k != "forecastMeta"}
            state["meta"] = {e["id"]: e for e in payload.get("forecastMeta", [])}
            return 200, {"ok": True}

        def fake_get():
            return 200, {"market": state["market"],
                         "forecastMeta": state.get("meta", {})}

        with patch.object(rm, "fetch_symbol_rows", return_value=ROWS):
            out = io.StringIO()
            with redirect_stdout(out), redirect_stderr(io.StringIO()):
                rc = rm.run(fetch_json_fn=stub_fetch, post_fn=fake_post,
                            get_fn=fake_get, now_ts=ts("2026-11-28T15:00:00Z"))
        self.assertEqual(rc, 0)
        summary = json.loads(out.getvalue().strip().splitlines()[-1])
        self.assertTrue(summary["ok"] and summary["verified"])
        payload = state["posted"][0]
        self.assertEqual(payload["snapshot"]["data"]["price"], 104)
        self.assertEqual(payload["snapshot"]["data"]["chgPct"], 4.0)
        self.assertNotIn("mcapT", payload["snapshot"]["data"])
        self.assertEqual(payload["expMove"]["data"], [{"h": "1D", "pct": 5.77}])
        self.assertIn("forecastMeta", payload)


def chain_payload():
    return {"data": {"table": {"rows": [
        {"expiryDate": "Nov 30, 2026"},
        {"strike": "104", "c_Bid": "3.0", "c_Ask": "3.4",
         "p_Bid": "2.6", "p_Ask": "3.0"}]}}}


def earnings_payload(rows):
    return {"data": {"rows": rows}}


class ExpMoveDetailTests(unittest.TestCase):
    def test_detail_returns_expiry_and_same_moves(self):
        today = datetime.fromisoformat("2026-11-28").date()
        moves, expiry = rm.parse_exp_move_detail(chain_payload(), 104, today)
        self.assertEqual(moves, [{"h": "1D", "pct": 5.77}])
        self.assertEqual(moves, rm.parse_exp_move(chain_payload(), 104, today))
        self.assertEqual(expiry, "2026-11-30")

    def test_detail_unusable_chain(self):
        today = datetime.fromisoformat("2026-11-28").date()
        self.assertEqual(rm.parse_exp_move_detail({}, 104, today), (None, None))
        self.assertIsNone(rm.parse_exp_move({}, 104, today))

    def test_chain_url_generalized_and_nvda_unchanged(self):
        self.assertEqual(rm.nasdaq_chain_url("NVDA"), rm.NASDAQ_CHAIN_URL)
        self.assertIn("/quote/AVGO/option-chain", rm.nasdaq_chain_url("AVGO"))


def real_chain_payload(atm_p_bid="2.6"):
    """Real Nasdaq shape (probed live 2026-11-29): group HEADER rows
    carry the full date in expirygroup with strike/quotes null, and
    option rows carry expirygroup "" and a short expiryDate with no
    year ("Dec 4"), plus "--" placeholders away from ATM."""
    header = {"expirygroup": "December 4, 2026", "expiryDate": None,
              "c_Bid": None, "c_Ask": None, "strike": None,
              "p_Bid": None, "p_Ask": None}

    def row(strike, c_bid, c_ask, p_bid, p_ask):
        return {"expirygroup": "", "expiryDate": "Dec 4",
                "strike": strike, "c_Bid": c_bid, "c_Ask": c_ask,
                "p_Bid": p_bid, "p_Ask": p_ask}

    later_header = dict(header, expirygroup="December 11, 2026")
    later_row = {"expirygroup": "", "expiryDate": "Dec 11",
                 "strike": "100.00", "c_Bid": "6.0", "c_Ask": "6.4",
                 "p_Bid": "5.6", "p_Ask": "6.0"}
    return {"data": {"table": {"rows": [
        header,
        row("90.00", "9.0", "9.4", "--", "0.12"),
        row("100.00", "3.0", "3.4", atm_p_bid, "3.0"),
        row("110.00", "0.10", "0.20", "--", "--"),
        later_header,
        later_row]}}}


class RealNasdaqShapeTests(unittest.TestCase):
    TODAY = datetime.fromisoformat("2026-11-29").date()

    def test_real_shape_expected_move(self):
        # ATM (spot 100, strike 100): call mid 3.2 + put mid 2.8 = 6.0
        # on spot 100 -> 6.0%; Dec 4 is 5 days out -> 1W bucket. The
        # nearest (Dec 4) group wins over the Dec 11 group.
        self.assertEqual(rm.parse_exp_move(real_chain_payload(), 100,
                                           self.TODAY),
                         [{"h": "1W", "pct": 6.0}])

    def test_real_shape_detail_returns_iso_expiry(self):
        moves, expiry = rm.parse_exp_move_detail(
            real_chain_payload(), 100, self.TODAY)
        self.assertEqual(moves, [{"h": "1W", "pct": 6.0}])
        self.assertEqual(moves, rm.parse_exp_move(real_chain_payload(),
                                                  100, self.TODAY))
        self.assertEqual(expiry, "2026-12-04")

    def test_real_shape_atm_put_bid_placeholder_is_unusable(self):
        payload = real_chain_payload(atm_p_bid="--")
        self.assertIsNone(rm.parse_exp_move(payload, 100, self.TODAY))
        self.assertEqual(rm.parse_exp_move_detail(payload, 100,
                                                  self.TODAY),
                         (None, None))


class EarningsSweepTests(unittest.TestCase):
    NOW = ts("2026-11-28T15:00:00Z")  # Sat Nov 28, 2026 (ET date Nov 28)

    def _fetch(self, by_date, calls=None):
        def stub(url):
            day = url.rsplit("date=", 1)[-1]
            if calls is not None:
                calls.append(day)
            return earnings_payload(by_date.get(day, []))
        return stub

    def test_first_match_wins_and_time_maps(self):
        by_date = {
            "2026-11-30": [{"symbol": "OTHER", "time": "time-pre-market"}],
            "2026-12-01": [{"symbol": "CRM", "time": "time-pre-market"}],
            "2026-12-02": [{"symbol": "CRM", "time": "time-after-hours"}],
        }
        calls = []
        found = rm.sweep_next_earnings("CRM", self._fetch(by_date, calls),
                                       CLOSES, self.NOW)
        self.assertEqual(found, ("2026-12-01", "pre"))
        self.assertNotIn("2026-12-02", calls)  # stopped at the first match

    def test_time_mapping(self):
        self.assertEqual(rm.map_earnings_time("time-pre-market"), "pre")
        self.assertEqual(rm.map_earnings_time("time-after-hours"), "post")
        self.assertEqual(rm.map_earnings_time("post-market"), "post")
        self.assertIsNone(rm.map_earnings_time("time-not-supplied"))
        self.assertIsNone(rm.map_earnings_time(None))

    def test_no_match_in_window(self):
        found = rm.sweep_next_earnings("MDB", self._fetch({}), CLOSES, self.NOW)
        self.assertEqual(found, (None, None))

    def test_cache_reuse_skips_fetch(self):
        cache = {"CRM": {"date": "2026-12-02", "time": "post",
                         "scannedAt": self.NOW - 3600}}

        def boom(url):
            raise AssertionError("fetch must not run on a cache hit")

        result = rm.get_next_earnings("CRM", boom, CLOSES, self.NOW, cache)
        self.assertEqual(result, ("2026-12-02", "post", self.NOW - 3600))

    def test_cache_rescan_when_stale_or_date_passed(self):
        by_date = {"2026-11-30": [{"symbol": "CRM",
                                   "time": "time-after-hours"}]}
        fetch = self._fetch(by_date)
        stale = {"CRM": {"date": "2026-12-02", "time": "post",
                         "scannedAt": self.NOW - 21 * 3600}}
        result = rm.get_next_earnings("CRM", fetch, CLOSES, self.NOW, stale)
        self.assertEqual(result, ("2026-11-30", "post", self.NOW))
        self.assertEqual(stale["CRM"]["scannedAt"], self.NOW)
        passed = {"CRM": {"date": "2026-11-27", "time": "post",
                          "scannedAt": self.NOW - 60}}
        result = rm.get_next_earnings("CRM", fetch, CLOSES, self.NOW, passed)
        self.assertEqual(result, ("2026-11-30", "post", self.NOW))

    def test_aborted_sweep_writes_no_cache(self):
        cache = {}

        def boom(url):
            raise RuntimeError("nasdaq down")

        result = rm.get_next_earnings("CRM", boom, CLOSES, self.NOW, cache)
        self.assertEqual(result, (None, None, None))
        self.assertEqual(cache, {})

    def test_completed_no_match_scan_is_cached(self):
        cache = {}
        result = rm.get_next_earnings("MDB", self._fetch({}), CLOSES,
                                      self.NOW, cache)
        self.assertEqual(result, (None, None, self.NOW))
        self.assertEqual(cache["MDB"], {"date": None, "time": None,
                                        "scannedAt": self.NOW})


class WatchlistBlockTests(unittest.TestCase):
    NOW = ts("2026-11-28T15:00:00Z")

    def _fetch(self, url):
        if "option-chain" in url:
            symbol = url.split("/quote/")[1].split("/")[0]
            if symbol in ("CRM", "MDB"):
                return chain_payload()
            raise RuntimeError("no chain for " + symbol)
        if "calendar/earnings" in url:
            day = url.rsplit("date=", 1)[-1]
            if day == "2026-11-30":
                return earnings_payload(
                    [{"symbol": "CRM", "time": "time-after-hours"}])
            return earnings_payload([])
        raise AssertionError("unexpected URL " + url)

    def _rows(self, symbol, _fetch_json_fn=None):
        if symbol == "AVGO":
            raise RuntimeError("yahoo down for AVGO")
        return ROWS

    def test_block_assembly_ok_partial_unavailable_mix(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(rm, "fetch_symbol_rows",
                              side_effect=self._rows):
                block = rm.collect_watchlist_block(
                    self._fetch, CLOSES, self.NOW,
                    state_path=Path(tmp) / "state.json")
        self.assertIsNotNone(block)
        self.assertEqual(block["fresh"]["delayClass"], "delayed")
        self.assertEqual(block["fresh"]["quality"], "ok")
        # Block sourceObs is the newest price observation (ROWS last
        # bar ts 2000), NOT the fetch time: earnings/implied asOfs are
        # scan/fetch times and must not re-stamp stale prices fresh.
        self.assertEqual(block["fresh"]["sourceObs"], 2000)
        entries = block["data"]
        self.assertEqual([e["symbol"] for e in entries],
                         ["AVGO", "CRM", "MDB", "MRVL", "SNOW"])
        by_symbol = {e["symbol"]: e for e in entries}
        avgo = by_symbol["AVGO"]
        self.assertEqual(avgo["quality"], "unavailable")
        for key in ("price", "chgPct", "priceAsOf", "nextEarnings",
                    "nextEarningsTime", "earningsAsOf", "impliedMove",
                    "impliedAsOf"):
            self.assertIsNone(avgo[key], key)
        crm = by_symbol["CRM"]
        self.assertEqual(crm["quality"], "ok")
        self.assertEqual(crm["price"], 104)
        self.assertEqual(crm["chgPct"], 4.0)
        self.assertEqual(crm["priceAsOf"], 2000)
        self.assertEqual(crm["nextEarnings"], "2026-11-30")
        self.assertEqual(crm["nextEarningsTime"], "post")
        self.assertEqual(crm["earningsAsOf"], self.NOW)
        self.assertEqual(crm["impliedMove"],
                         {"pct": 5.77, "expiry": "2026-11-30",
                          "bucket": "1D"})
        self.assertEqual(crm["impliedAsOf"], self.NOW)
        mdb = by_symbol["MDB"]  # implied present, earnings missing
        self.assertEqual(mdb["quality"], "partial")
        self.assertIsNone(mdb["nextEarnings"])
        self.assertIsNotNone(mdb["impliedMove"])
        mrvl = by_symbol["MRVL"]  # both earnings and implied missing
        self.assertEqual(mrvl["quality"], "partial")
        self.assertIsNone(mrvl["impliedMove"])

    def test_block_omitted_when_no_entry_has_any_asof(self):
        def boom_fetch(url):
            raise RuntimeError("unknown URL")

        with tempfile.TemporaryDirectory() as tmp:
            block = rm.collect_watchlist_block(
                boom_fetch, CLOSES, self.NOW,
                state_path=Path(tmp) / "state.json")
        self.assertIsNone(block)

    def test_block_omitted_when_all_prices_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(rm, "fetch_symbol_rows",
                              side_effect=RuntimeError("yahoo down")):
                block = rm.collect_watchlist_block(
                    self._fetch, CLOSES, self.NOW,
                    state_path=Path(tmp) / "state.json")
        self.assertIsNone(block)


class WatchlistRunTests(unittest.TestCase):
    NOW = ts("2026-11-28T15:00:00Z")

    def _stub_fetch(self, url):
        if "option-chain" in url:
            return chain_payload()
        if "calendar/earnings" in url:
            return earnings_payload([])
        return realistic_chart(url)

    def _harness(self, existing_market=None, existing_watchlist=None):
        state = {"market": existing_market, "watchlist": existing_watchlist,
                 "meta": {}, "posted": []}

        def fake_post(payload):
            state["posted"].append(payload)
            for key, value in payload.items():
                if key == "forecastMeta":
                    state["meta"] = {e["id"]: e for e in value}
                elif key == "watchlist":
                    state["watchlist"] = value
                else:
                    state["market"] = {**(state["market"] or {}),
                                       key: value}
            return 200, {"ok": True}

        def fake_get():
            return 200, {"market": state["market"],
                         "forecastMeta": state["meta"],
                         "watchlist": state["watchlist"]}

        return state, fake_post, fake_get

    def _run(self, fake_post, fake_get, tmp):
        out = io.StringIO()
        with patch.object(rm, "fetch_symbol_rows", return_value=ROWS):
            with redirect_stdout(out), redirect_stderr(io.StringIO()):
                rc = rm.run(fetch_json_fn=self._stub_fetch,
                            post_fn=fake_post, get_fn=fake_get,
                            now_ts=self.NOW,
                            watchlist_state_path=Path(tmp) / "state.json")
        summary = json.loads(out.getvalue().strip().splitlines()[-1])
        return rc, summary

    def test_run_publishes_watchlist_when_newer(self):
        state, fake_post, fake_get = self._harness()
        with tempfile.TemporaryDirectory() as tmp:
            rc, summary = self._run(fake_post, fake_get, tmp)
        self.assertEqual(rc, 0)
        self.assertTrue(summary["verified"])
        self.assertIn("watchlist", summary["accepted"])
        payload = state["posted"][0]
        self.assertIn("watchlist", payload)
        entries = payload["watchlist"]["data"]
        self.assertEqual([e["symbol"] for e in entries],
                         ["AVGO", "CRM", "MDB", "MRVL", "SNOW"])
        self.assertEqual(payload["watchlist"]["fresh"]["sourceObs"],
                         2000)  # newest priceAsOf, not the fetch time

    def test_run_does_not_skip_when_only_watchlist_is_new(self):
        with patch.object(rm, "fetch_symbol_rows", return_value=ROWS):
            blocks, _failures = rm.collect_market_blocks(
                self._stub_fetch, CLOSES, self.NOW)
        existing = json.loads(json.dumps(blocks))  # same sourceObs: kept
        older_wl = {"data": [], "fresh": {"sourceObs": 1,
                                          "delayClass": "delayed",
                                          "quality": "stale"}}
        state, fake_post, fake_get = self._harness(
            existing_market=existing, existing_watchlist=older_wl)
        with tempfile.TemporaryDirectory() as tmp:
            rc, summary = self._run(fake_post, fake_get, tmp)
        self.assertEqual(rc, 0)
        self.assertEqual(len(state["posted"]), 1,
                         "no-change skip must not fire when the "
                         "watchlist block is newer")
        payload = state["posted"][0]
        self.assertIn("watchlist", payload)
        self.assertNotIn("snapshot", payload)
        self.assertIn("watchlist", summary["accepted"])

    def test_run_keeps_watchlist_that_is_not_newer(self):
        current_wl = {"data": [], "fresh": {"sourceObs": self.NOW,
                                            "delayClass": "delayed",
                                            "quality": "ok"}}
        state, fake_post, fake_get = self._harness(
            existing_watchlist=current_wl)
        with tempfile.TemporaryDirectory() as tmp:
            rc, summary = self._run(fake_post, fake_get, tmp)
        self.assertEqual(rc, 0)
        self.assertNotIn("watchlist", state["posted"][0])
        self.assertIn("watchlist", summary["kept"])


if __name__ == "__main__":
    unittest.main()
