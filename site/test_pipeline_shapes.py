#!/usr/bin/env python3
"""Shape-drift regression tests for the T2 data-pipeline audit
(2026-11-29): every test here fails on the pre-audit code and passes
after the fix, or pins a live-verified payload shape so a future
format drift fails loudly instead of silently degrading.

Run: python3 -m unittest test_pipeline_shapes -v
"""
import json
import tempfile
import unittest
import urllib.parse
from datetime import datetime
from pathlib import Path

import fetch_data
import publish
import refresh_market as rm
from forecast_book import open_book, record, timestamp

TODAY = datetime.fromisoformat("2026-11-29").date()
FIXTURES = (Path.home() / "workspace" / "goals" /
            "nvidia-stock-watch-twice-daily" / "hidden_files" /
            "audit-2026-11-29" / "fixtures")
CALENDAR = json.loads(rm.CALENDAR_PATH.read_text(encoding="utf-8"))
CLOSES = rm.session_close_epochs(CALENDAR)
NOW = int(datetime.fromisoformat("2026-11-28T15:00:00+00:00").timestamp())


def header(group):
    return {"expirygroup": group, "expiryDate": None, "strike": None,
            "c_Bid": None, "c_Ask": None, "p_Bid": None, "p_Ask": None}


def srow(strike, exp_short, c_bid, c_ask, p_bid, p_ask):
    return {"expirygroup": "", "expiryDate": exp_short, "strike": strike,
            "c_Bid": c_bid, "c_Ask": c_ask, "p_Bid": p_bid, "p_Ask": p_ask}


class ChainShapeTests(unittest.TestCase):
    def test_unparseable_group_date_fails_loud_not_later_expiry(self):
        # Header date in a drifted format ("12/04/2026") for the
        # NEAREST group, valid later group: pre-fix code silently
        # dropped the first group and priced the Dec 11 expiry.
        payload = {"data": {"table": {"rows": [
            header("12/04/2026"),
            srow("100.00", "Dec 4", "3.0", "3.4", "2.6", "3.0"),
            header("December 11, 2026"),
            srow("100.00", "Dec 11", "6.0", "6.4", "5.6", "6.0")]}}}
        self.assertIsNone(rm.parse_exp_move(payload, 100, TODAY))

    def test_rows_merged_into_wrong_group_fail_loud(self):
        payload = {"data": {"table": {"rows": [
            header("December 4, 2026"),
            srow("100.00", "Dec 11", "3.0", "3.4", "2.6", "3.0")]}}}
        self.assertIsNone(rm.parse_exp_move(payload, 100, TODAY))

    def test_spot_outside_strike_range_is_unusable(self):
        # Truncated group (limit=400) that never reaches the ATM
        # strikes: pre-fix code priced the edge strike as "ATM".
        payload = {"data": {"table": {"rows": [
            header("December 4, 2026"),
            srow("90.00", "Dec 4", "9.0", "9.4", "0.02", "0.12"),
            srow("95.00", "Dec 4", "5.0", "5.4", "0.40", "0.60")]}}}
        self.assertIsNone(rm.parse_exp_move(payload, 320, TODAY))

    def test_error_body_status_is_unusable(self):
        payload = {"data": None, "message": None,
                   "status": {"rCode": 400, "bCodeMessage": [],
                              "developerMessage": None}}
        self.assertIsNone(rm.parse_exp_move(payload, 100, TODAY))

    def test_nan_quote_is_placeholder_not_a_price(self):
        payload = {"data": {"table": {"rows": [
            header("December 4, 2026"),
            srow("100.00", "Dec 4", "nan", "3.4", "2.6", "3.0")]}}}
        self.assertIsNone(rm.parse_exp_move(payload, 100, TODAY))
        self.assertIsNone(rm._num("nan"))
        self.assertIsNone(rm._num("inf"))


class EarningsShapeTests(unittest.TestCase):
    def test_error_body_aborts_sweep_and_writes_no_cache(self):
        def stub(url):
            return {"data": None, "message": None,
                    "status": {"rCode": 400}}
        cache = {}
        result = rm.get_next_earnings("CRM", stub, CLOSES, NOW, cache)
        self.assertEqual(result, (None, None, None))
        self.assertEqual(cache, {})

    def test_wrong_day_payload_aborts_sweep(self):
        def stub(url):
            return {"data": {"asOf": "Fri, Nov 27, 2026", "rows": []},
                    "status": {"rCode": 200}}
        with self.assertRaises(ValueError):
            rm.sweep_next_earnings("CRM", stub, CLOSES, NOW)

    def test_legit_empty_day_rows_null_is_empty(self):
        # Probed live for 2026-12-25 (Christmas): rCode 200, rows null.
        payload = {"data": {"asOf": "Fri, Dec 25, 2026", "rows": None},
                   "status": {"rCode": 200}}
        self.assertEqual(rm.earnings_rows(payload, "2026-12-25"), [])

    def test_rows_of_wrong_type_raises(self):
        payload = {"data": {"rows": {"symbol": "CRM"}},
                   "status": {"rCode": 200}}
        with self.assertRaises(ValueError):
            rm.earnings_rows(payload, "2026-11-30")


class YahooShapeTests(unittest.TestCase):
    def _payload(self, symbol):
        return {"chart": {"result": [{
            "meta": {"symbol": symbol}, "timestamp": [1000, 2000],
            "indicators": {"quote": [{
                "open": [99.0, 100.0], "high": [102.0, 105.0],
                "low": [98.0, 99.0], "close": [100.0, 104.0],
                "volume": [5000, 6000]}]}}], "error": None}}

    def test_symbol_mismatch_rejected(self):
        with self.assertRaises(ValueError):
            rm.conv_generic(self._payload("AAPL"), symbol="NVDA")
        rows = rm.conv_generic(self._payload("NVDA"), symbol="NVDA")
        self.assertEqual(rows[-1][4], 104.0)

    def test_error_payload_rejected_loudly(self):
        bad = {"chart": {"result": None,
                         "error": {"code": "Not Found",
                                   "description": "No data found"}}}
        with self.assertRaises(ValueError):
            rm.conv_generic(bad, symbol="NVDA")
        with self.assertRaises(ValueError):
            fetch_data.conv(bad)

    def test_fetch_charts_rejects_truncated_history(self):
        short = {"chart": {"result": [{
            "meta": {"symbol": "NVDA"}, "timestamp": [1000, 2000],
            "indicators": {"quote": [{
                "open": [99.0, 100.0], "high": [102.0, 105.0],
                "low": [98.0, 99.0], "close": [100.0, 104.0],
                "volume": [5000, 6000]}]}}], "error": None}}
        with self.assertRaises(ValueError):
            rm.fetch_charts(lambda url: short)


class ForecastMetaShapeTests(unittest.TestCase):
    def test_leg_without_band80_is_omitted_not_a_crash(self):
        editions = [{"id": "NVDA-2026-11-25-AM-001",
                     "issuedAt": "2026-11-25T07:08:00-06:00", "spot": 100,
                     "horizons": {
                         "1d": {"targetClose": "2026-11-25T16:00:00-05:00"},
                         "1w": {"targetClose": "2026-12-02T16:00:00-05:00",
                                "band80": [90, 110]}}}]
        meta = rm.build_forecast_meta(editions, set(), CLOSES)
        self.assertEqual(list(meta[0]["horizons"]), ["1w"])


@unittest.skipUnless(FIXTURES.exists(), "audit fixtures not present")
class LiveFixtureTests(unittest.TestCase):
    def _load(self, name):
        return json.loads((FIXTURES / name).read_text(encoding="utf-8"))

    def test_live_chains_parse_or_fail_for_known_reason(self):
        # Captured Sun 2026-11-29 (weekend; Fri Nov 27 closes latest).
        # CRM/MDB/MRVL/SNOW parse; NVDA and AVGO are None because their
        # live ATM quotes are CROSSED (NVDA strike 150 call 3.45/3.35)
        # — the crossed-quote guard working as designed, verified
        # against the raw fixture values below.
        spots = {"NVDA": 150.49, "AVGO": 312.34, "CRM": 198.43,
                 "MDB": 320.12, "MRVL": 140.54, "SNOW": 276.65}
        for sym, spot in spots.items():
            payload = self._load(f"nasdaq-chain-{sym}.json")
            moves, expiry = rm.parse_exp_move_detail(payload, spot, TODAY)
            if sym in ("NVDA", "AVGO"):
                self.assertIsNone(moves, sym)
            else:
                self.assertEqual(expiry, "2026-12-04", sym)
                self.assertEqual(moves[0]["h"], "1W", sym)
        nvda = self._load("nasdaq-chain-NVDA.json")
        atm = [r for r in nvda["data"]["table"]["rows"]
               if r.get("strike") == "150.00"][0]
        self.assertGreater(float(atm["c_Bid"]), float(atm["c_Ask"]))

    def test_live_chains_are_limit400_truncated_for_mdb_mrvl(self):
        for sym in ("MDB", "MRVL"):
            payload = self._load(f"nasdaq-chain-{sym}.json")
            self.assertGreater(payload["data"]["totalRecord"],
                               len(payload["data"]["table"]["rows"]))

    def test_live_earnings_fixtures_validate(self):
        for day in ("2026-11-27", "2026-11-30", "2026-12-01",
                    "2026-12-02", "2026-12-25"):
            rows = rm.earnings_rows(
                self._load(f"nasdaq-earnings-{day}.json"), day)
            self.assertIsInstance(rows, list)

    def test_live_yahoo_fixture_symbol_and_bars(self):
        payload = self._load("yahoo-chart-NVDA-5d-1d.json")
        rows = rm.conv_generic(payload, symbol="NVDA")
        self.assertEqual(rows[-1][4], 150.49)  # Fri Nov 27 close

    def test_live_nvda_fixture_close_time_stamp(self):
        # T2-F11: the Fri Nov 27 bar is stamped 1795789800 (09:30 ET
        # open) but its price is the close; meta.regularMarketTime is
        # 1795802400 (13:00 ET early close) and must become the last
        # bar's stamp in BOTH converters. Price unchanged.
        payload = self._load("yahoo-chart-NVDA-5d-1d.json")
        self.assertEqual(payload["chart"]["result"][0]["timestamp"][-1],
                         1795789800)
        for rows in (rm.conv_generic(payload, symbol="NVDA"),
                     fetch_data.conv(payload)):
            self.assertEqual(rows[-1][0], 1795802400)
            self.assertEqual(rows[-1][4], 150.49)

    def test_live_mdb_chain_truncation_is_noted(self):
        note = rm.note_chain_truncation(
            self._load("nasdaq-chain-MDB.json"), "MDB")
        self.assertIsNotNone(note)
        self.assertIn("468", note)


def _chart_payload(symbol, stamps, closes_prices, rmt=None):
    meta = {"symbol": symbol}
    if rmt is not None:
        meta["regularMarketTime"] = rmt
    return {"chart": {"result": [{
        "meta": meta, "timestamp": list(stamps),
        "indicators": {"quote": [{
            "open": [c - 1 for c in closes_prices],
            "high": [c + 2 for c in closes_prices],
            "low": [c - 2 for c in closes_prices],
            "close": list(closes_prices),
            "volume": [1000] * len(closes_prices)}]}}]}}


# Fri Nov 27, 2026: bar open stamp 14:30Z, early close 18:00Z.
OPEN_STAMP, CLOSE_STAMP = 1795789800, 1795802400
PREV_STAMP = 1795617000  # Wed Nov 25, 2026 14:30Z (Thu is Thanksgiving)


class CloseTimeTests(unittest.TestCase):
    """T2-F11 (fix program): regularMarketTime threads through both
    converters as the last bar's observation time."""

    def test_converters_use_regular_market_time_for_last_bar(self):
        payload = _chart_payload("NVDA", [PREV_STAMP, OPEN_STAMP],
                                 [149.3, 150.49], rmt=CLOSE_STAMP)
        for rows in (rm.conv_generic(payload, symbol="NVDA"),
                     fetch_data.conv(payload)):
            self.assertEqual(rows[-1][0], CLOSE_STAMP)
            self.assertEqual(rows[-1][4], 150.49)  # price unchanged
            self.assertEqual(rows[0][0], PREV_STAMP)  # earlier bars kept

    def test_fallback_to_bar_stamp_when_absent_or_implausible(self):
        payload = _chart_payload("NVDA", [1000, 2000], [100.0, 104.0])
        self.assertEqual(rm.conv_generic(payload, symbol="NVDA")[-1][0],
                         2000)
        for bad_rmt in (2000 - 3600, 2000 + 90000, "1795802400", None):
            payload = _chart_payload("NVDA", [1000, 2000], [100.0, 104.0],
                                     rmt=bad_rmt)
            self.assertEqual(
                rm.conv_generic(payload, symbol="NVDA")[-1][0], 2000,
                f"regularMarketTime={bad_rmt!r} must fall back")

    def test_watchlist_price_as_of_is_close_time(self):
        def stub(url):
            if "calendar/earnings" in url:
                return {"data": {"rows": []}}
            if "option-chain" in url:
                return {}
            symbol = urllib.parse.unquote(
                url.split("/chart/")[1].split("?")[0])
            return _chart_payload(symbol, [PREV_STAMP, OPEN_STAMP],
                                  [100.0, 101.0], rmt=CLOSE_STAMP)

        with tempfile.TemporaryDirectory() as tmp:
            block = rm.collect_watchlist_block(
                stub, CLOSES, NOW, state_path=Path(tmp) / "state.json")
        self.assertIsNotNone(block)
        for entry in block["data"]:
            self.assertEqual(entry["priceAsOf"], CLOSE_STAMP,
                             entry["symbol"])
            self.assertEqual(entry["price"], 101.0, entry["symbol"])
        # Block sourceObs is the max priceAsOf (post T2-F1 semantics).
        self.assertEqual(block["fresh"]["sourceObs"], CLOSE_STAMP)

    def test_snapshot_tape_peers_source_obs_is_close_time(self):
        def stub(url):
            if "range=10y" in url:
                start = int(datetime.fromisoformat(
                    "2016-11-25T14:30:00+00:00").timestamp())
                return _chart_payload(
                    "NVDA", [start + i * 86400 for i in range(3400)],
                    [100.0] * 3400)
            if "interval=60m" in url:
                start = int(datetime.fromisoformat(
                    "2026-11-20T14:30:00+00:00").timestamp())
                return _chart_payload(
                    "NVDA", [start + i * 86400 for i in range(6)],
                    [100.0] * 6)
            if "nasdaq" in url:
                raise RuntimeError("no chain")
            symbol = urllib.parse.unquote(
                url.split("/chart/")[1].split("?")[0])
            return _chart_payload(symbol, [PREV_STAMP, OPEN_STAMP],
                                  [100.0, 101.0], rmt=CLOSE_STAMP)

        blocks, _failures = rm.collect_market_blocks(stub, CLOSES, NOW)
        self.assertEqual(blocks["snapshot"]["fresh"]["sourceObs"],
                         CLOSE_STAMP)
        self.assertEqual(blocks["snapshot"]["data"]["price"], 101.0)
        self.assertEqual(blocks["tape"]["fresh"]["sourceObs"], CLOSE_STAMP)
        self.assertEqual(blocks["peers"]["fresh"]["sourceObs"], CLOSE_STAMP)


class ChainTruncationTests(unittest.TestCase):
    def test_truncation_is_noted_with_counts(self):
        payload = {"data": {"totalRecord": 468,
                            "table": {"rows": [{}] * 400}}}
        note = rm.note_chain_truncation(payload, "MDB")
        self.assertIn("468", note)
        self.assertIn("400", note)
        self.assertIn("MDB", note)

    def test_complete_or_unknown_chain_is_not_noted(self):
        full = {"data": {"totalRecord": 400, "table": {"rows": [{}] * 400}}}
        self.assertIsNone(rm.note_chain_truncation(full, "MDB"))
        self.assertIsNone(rm.note_chain_truncation(
            {"data": {"table": {"rows": []}}}, "NVDA"))
        self.assertIsNone(rm.note_chain_truncation({}, "NVDA"))
        self.assertIsNone(rm.note_chain_truncation(None, "NVDA"))


class WatchlistCacheAtomicityTests(unittest.TestCase):
    def test_save_round_trips_and_leaves_no_tmp_file(self):
        # T2-F10: the cache write is tmp-file + rename.
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "state.json"
            cache = {"CRM": {"date": "2026-12-01", "time": "pre",
                             "scannedAt": 123}}
            rm.save_watchlist_cache(path, cache)
            self.assertEqual(rm.load_watchlist_cache(path), cache)
            self.assertFalse((Path(tmp) / "state.json.tmp").exists())
            rm.save_watchlist_cache(path, {})
            self.assertEqual(rm.load_watchlist_cache(path), {})
            self.assertFalse((Path(tmp) / "state.json.tmp").exists())


def _fan_book(tmp):
    """A forecast book with one PM edition carrying 1d/1w legs."""
    path = Path(tmp) / "book.sqlite"
    db = open_book(path, create=True)
    leg1d = dict(targetClose="2026-11-27T13:00:00-05:00",
                 cutsPct=[-10, -2, 4, 10],
                 probabilities=[.2, .4, .2, .2, 0], pUp=.4,
                 band80=[95, 105], implied=[.2] * 5,
                 impliedAt="2026-11-25T16:00:00-05:00",
                 impliedSource="fixture")
    leg1w = dict(leg1d, targetClose="2026-12-04T16:00:00-05:00",
                 band80=[90, 110])
    item = dict(id="NVDA-2026-11-25-PM-999",
                spotAt="2026-11-25T16:00:00-05:00",
                issuedAt="2026-11-25T22:00:00-06:00", spot=100,
                source="fixture", trial="T-001",
                selfCheck="fixture reviewed",
                horizons={"1d": leg1d, "1w": leg1w})
    record(db, item, "issue", timestamp(item["issuedAt"]))
    db.close()
    return path


class PublishFanLabelTests(unittest.TestCase):
    """T2-F10: an unmapped fan label in a BRIEF payload fails loud;
    mapped labels and non-brief payloads are unchanged."""

    def _brief(self, fan):
        return {"entry": {"kind": "brief", "edition": "PM",
                          "forecastId": "NVDA-2026-11-25-PM-999"},
                "overrides": {"fan": fan}}

    def test_unmapped_fan_label_fails_loud(self):
        with tempfile.TemporaryDirectory() as tmp:
            book = _fan_book(tmp)
            with self.assertRaises(ValueError):
                publish.publication(
                    self._brief([{"label": "3 months", "b80": [90, 110]}]),
                    book)

    def test_mapped_fan_labels_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            book = _fan_book(tmp)
            out = publish.publication(
                self._brief([{"label": "1 day", "b80": [95, 105]},
                             {"label": "1 week", "b80": [90, 110]}]),
                book)
            self.assertIn("forecastBook", out["overrides"])

    def test_mapped_label_with_wrong_band_still_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            book = _fan_book(tmp)
            with self.assertRaises(ValueError):
                publish.publication(
                    self._brief([{"label": "1 day", "b80": [1, 2]}]),
                    book)

    def test_non_brief_payload_is_not_fan_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            book = _fan_book(tmp)
            payload = {"entry": {"kind": "improvement"},
                       "overrides": {"fan": [{"label": "3 months",
                                              "b80": [1, 2]}]}}
            out = publish.publication(payload, book)  # must not raise
            self.assertIn("forecastBook", out["overrides"])


if __name__ == "__main__":
    unittest.main()
