"""Every match keeps a page: before, during and after play, and when postponed (critique 3.4, 29 Dec 2026)."""
import json
import os
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pipeline import site_data  # noqa: E402
from pipeline.sources import DOMESTIC, LEAGUES  # noqa: E402

NOW = datetime(2026, 12, 29, 20, 30, tzinfo=timezone.utc)


def test_match_state():
    s = site_data.match_state
    pre = {"kickoff": "2026-12-29T21:00Z", "status": "pre", "completed": False}
    assert s(pre, NOW) == "upcoming"
    assert s({**pre, "kickoff": "2026-12-29T20:00Z"}, NOW) == "live"                      # ESPN not refreshed yet
    assert s({**pre, "kickoff": "2026-12-29T19:00Z", "status": "in"}, NOW) == "live"
    assert s({**pre, "kickoff": "2026-12-29T12:00Z", "status": "in"}, NOW) == "late"      # result should be here by now
    assert s({**pre, "kickoff": "2026-12-06T15:45Z", "status": "post", "status_detail": "Postponed"}, NOW) == "postponed"
    assert s({**pre, "kickoff": "2027-01-06T15:45Z", "status": "post", "status_detail": "Canceled"}, NOW) == "postponed"
    assert s({**pre, "status": "post", "completed": True}, NOW) == "finished"


def test_pages_for_matches_being_played_and_postponed(tmp_path):
    t = {"1": {"espn_id": "1", "name": "Den Haag"}, "2": {"espn_id": "2", "name": "Excelsior"}}
    ev = {
        "10": {"espn_id": "10", "kickoff": "2026-12-29T19:45Z", "status": "in", "completed": False, "home": t["1"], "away": t["2"]},
        "11": {"espn_id": "11", "kickoff": "2026-12-06T15:45Z", "status": "post", "completed": False,
               "status_detail": "Postponed", "home": t["2"], "away": t["1"]},
        "12": {"espn_id": "12", "kickoff": "2027-01-10T15:45Z", "status": "pre", "completed": False, "home": t["1"], "away": t["2"]},
    }
    events = {lg: (ev if lg == "eredivisie" else {}) for lg in LEAGUES}
    empty = {lg: {} for lg in LEAGUES}
    tm = {lg: {} for lg in DOMESTIC}
    tm["eredivisie"] = {"Den Haag": {"espn_id": "1"}, "Excelsior": {"espn_id": "2"}}
    site_data.write(str(tmp_path), "2627", NOW, {lg: [] for lg in LEAGUES}, events, empty, {lg: [] for lg in DOMESTIC},
                    tm, t, empty, str(tmp_path / "preds"), [], {}, empty)
    page = lambda i: json.load(open(tmp_path / "site" / "data" / "match" / f"{i}.json"))  # noqa: E731
    assert page("10")["status"] == "live" and page("11")["status"] == "postponed" and page("12")["status"] == "upcoming"
    L = json.load(open(tmp_path / "site" / "data" / "league-eredivisie.json"))
    assert [u["id"] for u in L["upcoming"]] == ["12"]          # the view tools read this list: not-started matches only
    assert [u["id"] for u in L["playing"]] == ["10"] and [u["id"] for u in L["postponed"]] == ["11"]
    H = json.load(open(tmp_path / "site" / "data" / "home.json"))
    assert [u["id"] for u in H["playing"]] == ["10"]
    assert {x["id"] for x in json.load(open(tmp_path / "site" / "data" / "search.json"))} == {"10", "11", "12"}
