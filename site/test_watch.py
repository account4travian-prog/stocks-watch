import copy
import json
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent


def _add_path(*candidates):
    for cand in candidates:
        if cand.is_dir() and str(cand) not in sys.path:
            sys.path.insert(0, str(cand))


# Module locations across the layouts this suite has lived in. The old
# header inserted only ROOT/"03-Paper-Trading" and ROOT/"04-Research"
# (the Astra export layout, ROOT = the "Stocks and Trade" folder);
# after the flattening, neither directory sits next to either copy of
# this file, so the suite died at import (ModuleNotFoundError:
# check_form in the stocks-page copy, fetch_data in the website copy —
# audit 2026-11-29 T3-F5). Candidates that do not exist are skipped:
# - site modules (fetch_data, publish, forecast_book): beside the
#   stocks-page copy, i.e. HERE there and <workspace>/stocks-page here.
# - check_form / walk_forward: desk-tools/research, sibling of the
#   website copy; reached from stocks-page via the goal tree.
_add_path(
    HERE,
    HERE.parent / "research",
    HERE.parent / "desk" / "research",
    HERE.parent / "03-Paper-Trading",
    HERE.parent / "04-Research",
    *[p / "stocks-page" for p in HERE.parents],
    *[p / "goals" / "nvidia-stock-watch-twice-daily" / "hidden_files"
      / "desk-tools" / "research" for p in HERE.parents],
)

import fetch_data
from forecast_book import open_book, record, report, rps, score, timestamp, validate
from publish import publication

from check_form import check_form
from walk_forward import replay


def edition():
    return dict(id="NVDA-2026-11-25-PM-999", spotAt="2026-11-25T16:00:00-05:00",
                issuedAt="2026-11-25T22:00:00-06:00", spot=100, source="fixture",
                trial="T-001", selfCheck="fixture reviewed", horizons={"1d": dict(
                    targetClose="2026-11-27T13:00:00-05:00", cutsPct=[-10, -2, 4, 10],
                    probabilities=[.2,.4,.2,.2,0], pUp=.4, band80=[95,105],
                    implied=[.2]*5, impliedAt="2026-11-25T16:00:00-05:00", impliedSource="fixture")})


class WatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "book.sqlite"
        self.db = open_book(self.path, create=True)
        self.addCleanup(self.db.close)
        self.item = edition()
        self.leg = self.item["horizons"]["1d"]
        self.start = timestamp(self.item["issuedAt"])
        self.end = timestamp(self.leg["targetClose"])
        self.obs = dict(targetClose=self.leg["targetClose"], close=94, source="fixture")

    def issue(self):
        record(self.db, self.item, "issue", self.start)

    def test_ordered_score_published_example(self):
        self.assertAlmostEqual(rps([.2,.4,.2,.2,0], 1), .06)
        self.assertEqual(rps([1,0,0,0,0], 4), 1)
        self.assertEqual(rps([1,0,0,0,0], 0), 0)

    def test_boundaries_and_outside_tails(self):
        expected = [(1,"Tail-down"),(90,"Bear"),(98,"Base"),(104,"Bull"),(110,"Tail-up"),(999,"Tail-up")]
        for close, name in expected:
            self.assertEqual(score(self.item, self.leg, close)["bucket"], name)
        for close in [94,106]:
            self.assertEqual(score(self.item, self.leg, close)["interval80"], 20)
        for close in [95,105]:
            self.assertTrue(score(self.item, self.leg, close)["covered"])
        self.assertEqual(score(self.item, self.leg, 100)["up"], 0)

    def test_bad_editions(self):
        for field, value in [("probabilities",[.1]*5), ("cutsPct",[-10,0,0,2]),
                             ("band80",[105,95]), ("pUp", True), ("pUp", float("nan")), ("pUp", .9),
                             ("implied",None), ("impliedAt","2026-11-26T20:00Z"),
                             ("targetClose","2026-11-27T13:00:00")]:
            with self.subTest(field=field):
                item=edition()
                item["horizons"]["1d"][field]=value
                with self.assertRaises(ValueError):
                    validate(item)

    def test_immutable_retry_and_reopen(self):
        self.issue()
        record(self.db,self.item,"issue",self.end)
        self.item["spot"]=101
        with self.assertRaisesRegex(ValueError,"conflicting"):
            self.issue()
        for _ in range(2):
            record(self.db,self.obs,"resolve",self.end)
        with self.assertRaisesRegex(ValueError,"conflicting"):
            record(self.db,dict(self.obs,close=102),"resolve",self.end)
        with closing(open_book(self.path)) as other:
            result=report(other)
        self.assertEqual(len(result["rows"]),1)
        stats=result["byHorizon"]["1d"]
        self.assertEqual((stats["n"],stats["pairedN"]),(1,1))
        self.assertAlmostEqual(stats["brier"],.16)
        self.assertEqual(stats["coverage"],0)
        self.assertAlmostEqual(stats["rps"],.06)

    def test_lookahead_and_session_mismatch(self):
        with self.assertRaises(ValueError):
            record(self.db,self.item,"issue",self.end)
        self.issue()
        with self.assertRaises(ValueError):
            record(self.db,self.obs,"resolve",self.start)
        with self.assertRaisesRegex(ValueError,"no registered"):
            record(self.db,dict(self.obs,targetClose="2026-11-26T16:00:00-05:00"),"resolve",self.end)
        self.assertEqual(report(self.db)["byHorizon"]["1d"]["n"],0)

    def test_paired_scores_overlap_and_murphy(self):
        self.issue()
        other=edition()
        other["id"]="NVDA-2026-11-27-AM-999"
        other["issuedAt"]="2026-11-27T07:00:00-06:00"
        other["horizons"]["1d"].update(implied=None,impliedUnavailable="feed unavailable",pUp=.3)
        record(self.db,other,"issue",timestamp(other["issuedAt"]))
        record(self.db,self.obs,"resolve",self.end)
        stats=report(self.db)["byHorizon"]["1d"]
        self.assertEqual((stats["n"],stats["nonOverlapping"],stats["pairedN"]),(2,1,1))
        self.assertAlmostEqual(stats["brier"],stats["reliability"]-stats["resolution"]+stats["uncertainty"])

    def test_publication_checks_and_paper_only_compatibility(self):
        payload=dict(entry=dict(kind="brief",edition="PM",forecastId=self.item["id"]))
        with self.assertRaises(ValueError):
            publication(copy.deepcopy(payload),self.path)
        self.issue()
        self.assertEqual(publication(copy.deepcopy(payload),self.path)["overrides"]["forecastBook"]["rows"][0]["band80"],[95,105])
        for updates in [dict(snapshot=dict(price=1)), dict(fan=[dict(label="1 day",b80=[93,105])])]:
            with self.assertRaises(ValueError):
                publication(dict(payload,overrides=updates),self.path)
        self.assertEqual(publication({"overrides":{"paperB":{}}},None),{"overrides":{"paperB":{}}})
        with self.assertRaises(sqlite3.OperationalError):
            open_book(Path(self.tmp.name) / "missing")

    def test_account_b_fees_cash_limit_and_threshold(self):
        def check(*args):
            return check_form(*map(Decimal,args))
        example=check("100","75",".68",".70")
        self.assertEqual(example["allIn"],Decimal("70.65"))
        self.assertFalse(example["eligible"])
        self.assertTrue(check("99.50","69.65",".68",".69")["eligible"])
        self.assertFalse(check("99.50","69.64",".68",".69")["eligible"])
        with self.assertRaises(ValueError):
            check("100","75",".70",".68")

    def test_benchmarks_only_use_matured_labels(self):
        # For h=2, training labels at the first origin are [1,0].
        # Its target is down; the second origin also forecasts .5 and ends up.
        result=replay([10,20,11,19,12,18,13],2,2)
        self.assertEqual(result["raw"],2)
        self.assertEqual(result["brierBase"],.25)
        self.assertEqual(result["brierPersistence"],0)

    def test_failed_refresh_preserves_existing_files(self):
        folder=Path(self.tmp.name)
        for name in ["hourly.json","history.json"]:
            (folder/name).write_text("[[1,1,1,1,1,1]]")
        chart={"chart":{"result":[{"meta":{"symbol":"NVDA"},"timestamp":[2],
                    "indicators":{"quote":[{"open":[1],"high":[2],"low":[1],"close":[2],"volume":[1]}]}}]}}
        with patch.object(fetch_data,"SRC",folder),patch.object(fetch_data,"fetch",return_value=chart):
            with self.assertRaisesRegex(ValueError,"incomplete"):
                fetch_data.main()
        for name in ["hourly.json","history.json"]:
            self.assertEqual(json.loads((folder/name).read_text()),[[1,1,1,1,1,1]])
        chart["chart"]["result"][0]["indicators"]["quote"][0]["volume"]=[]
        with self.assertRaisesRegex(ValueError,"column"):
            fetch_data.conv(chart)
