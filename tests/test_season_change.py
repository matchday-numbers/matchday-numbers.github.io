"""The change of season (July) must not empty the site (critique 4.5, 29 Dec 2026)."""
import json
import os
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pipeline import run, site_data, teams  # noqa: E402
from pipeline.sources import DOMESTIC, LEAGUES  # noqa: E402

A, B, C = ({"espn_id": i, "name": n, "short": n} for i, n in (("1", "Alpha"), ("2", "Beta"), ("3", "Gamma")))


def ev(i, ko, h, a, **kw):
    return {"espn_id": i, "kickoff": ko, "home": h, "away": a, "status": "pre", "completed": False, **kw}


def test_clubs_are_known_before_their_first_result():
    m = teams.add_known("la-liga", {"Alpha FC": A}, [ev("10", "2027-08-15T18:00Z", A, B), ev("11", "2027-08-16T18:00Z", C, A)],
                        {"2": "Beta CF"})
    assert m["Beta CF"]["espn_id"] == "2" and len(m) == 2     # Gamma: never seen, stays unknown until its first result


def test_last_seasons_table_and_pages_stay(tmp_path):
    ms = [{"date": "2027-05-20", "home": "Alpha FC", "away": "Beta CF", "hg": 2, "ag": 0, "espn_id": "5", "kickoff": "2027-05-20T18:00Z", "checks": {}}]
    done = ev("5", "2027-05-20T18:00Z", A, B, status="post", completed=True, hg=2, ag=0)
    none = {lg: {} for lg in LEAGUES}
    tm = {lg: {} for lg in DOMESTIC}
    last = {"season": "2627", "team_map": {**tm, "la-liga": {"Alpha FC": A, "Beta CF": B}}, "retro": {}, "pdir": str(tmp_path / "old"),
            "matches": {lg: (ms if lg == "la-liga" else []) for lg in LEAGUES},
            "events": {lg: ({"5": done} if lg == "la-liga" else {}) for lg in LEAGUES}, "summaries": none, "squad": none}
    new = {lg: ({"20": ev("20", "2027-08-15T18:00Z", A, C)} if lg == "la-liga" else {}) for lg in LEAGUES}
    now_map = {**tm, "la-liga": {"Alpha FC": A, "Gamma": C}}

    def write(matches):
        site_data.write(str(tmp_path), "2728", datetime(2027, 7, 20, tzinfo=timezone.utc), matches, new, none, {lg: [] for lg in DOMESTIC},
                        now_map, {"1": A, "3": C}, none, str(tmp_path / "p"), [], {}, none, None, last)
        d = tmp_path / "site" / "data"
        return json.load(open(d / "league-la-liga.json")), json.load(open(d / "match" / "5.json"))
    L, page = write({lg: [] for lg in LEAGUES})
    assert L["last_season"] == "2026-27" and [r["team"]["name"] for r in L["table"]] == ["Alpha", "Beta"]
    assert [u["id"] for u in L["upcoming"]] == ["20"] and page["away"]["name"] == "Beta"
    first = [{**ms[0], "date": "2027-08-14", "away": "Gamma", "espn_id": "19"}]
    L, page = write({lg: (first if lg == "la-liga" else []) for lg in LEAGUES})
    assert "last_season" not in L and [r["p"] for r in L["table"]] == [1, 1]
    assert page["score"] == [2, 0] and page["away"]["name"] == "Beta"        # its page is still there, with its name


def test_referees_of_the_finished_season_are_kept(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "DATA", str(tmp_path))
    monkeypatch.setattr(run, "HISTORY", str(tmp_path / "history"))
    sd = tmp_path / "state" / "2627"
    sd.mkdir(parents=True)
    json.dump({"5": {"referee": "R One", "league": "la-liga"}}, open(sd / "referees_live.json", "w"))
    json.dump({"5": ev("5", "2027-05-20T18:00Z", A, B, status="post", completed=True, hg=2, ag=0)}, open(sd / "espn_events_la-liga.json", "w"))
    run.roll_referees("2728")
    from pipeline.referees import load_rows
    assert load_rows(str(tmp_path / "history"))[0]["referee"] == "R One"
