"""One test per fact the site got wrong (critique of 29 Dec 2026). Run: python -m pytest -q"""
import json
import os
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pipeline import merge, players, run, site_data  # noqa: E402


def team(i, name):
    return {"espn_id": str(i), "name": name, "short": name}


def event(eid, ko, h, a, hg=None, ag=None, **kw):
    e = {"espn_id": eid, "kickoff": ko, "home": h, "away": a, "venue": None,
         "status": "pre" if hg is None else "post", "completed": hg is not None, "season_slug": None}
    if hg is not None:
        e.update(hg=hg, ag=ag)
    return {**e, **kw}


def fd_row(date, h, a, hg, ag, **kw):
    return {"date": date, "league": "la-liga", "season": "2627", "home": h, "away": a, "hg": hg, "ag": ag,
            "hc": 5, "ac": 4, "hy": 1, "ay": 2, "hr": 0, "ar": 0, "hs": 10, "as": 9, "hst": 4, "ast": 3, **kw}


BOX = {"teams": {"home": {"corners": 5.0, "yellow": 1.0, "red": 0.0, "shots": 10.0, "sot": 4.0},
                 "away": {"corners": 4.0, "yellow": 2.0, "red": 0.0, "shots": 9.0, "sot": 3.0}}}
FE = {"1": "Rayo", "2": "Athletic", "3": "Getafe"}


# --- 3.1 a postponed match listed on its first date by one source counted twice
def test_postponed_match_counts_once():
    fd = [fd_row("2026-10-10", "Rayo", "Athletic", 0, 5), fd_row("2026-10-24", "Rayo", "Getafe", 1, 0)]
    ev = [event("9", "2026-12-09T19:00Z", team(1, "Rayo"), team(2, "Athletic"), 0, 5),
          event("8", "2026-10-24T13:00Z", team(1, "Rayo"), team(3, "Getafe"), 1, 0)]
    ms, rep = merge.merge_league("la-liga", "2627", fd, ev, {"9": BOX, "8": BOX}, FE)
    assert len(ms) == 2
    m = next(x for x in ms if x["away"] == "Athletic")
    assert m["date"] == "2026-12-09" and m["espn_id"] == "9" and m["checks"]["goals"] == "verified"


def test_playoff_rematch_is_a_different_match():
    fd = [fd_row("2026-10-10", "Rayo", "Athletic", 0, 5)]
    ev = [event("7", "2027-06-09T19:00Z", team(1, "Rayo"), team(2, "Athletic"), 2, 1, season_slug="promotion-playoffs")]
    ms, _ = merge.merge_league("la-liga", "2627", fd, ev, {"7": BOX}, FE)
    assert len(ms) == 2


# --- 4.1 one missing number must not stop the run
def test_half_missing_stat_does_not_crash():
    fd = [fd_row("2026-10-10", "Rayo", "Athletic", 1, 0, ac=None)]
    ev = [event("9", "2026-10-10T19:00Z", team(1, "Rayo"), team(2, "Athletic"), 1, 0)]
    ms, _ = merge.merge_league("la-liga", "2627", fd, ev, {"9": BOX}, FE)
    assert [ms[0]["hc"], ms[0]["ac"]] == [5, 4] and ms[0]["checks"]["corners"] == "single"
    half = {"teams": {"home": BOX["teams"]["home"], "away": {"yellow": 2.0}}}
    ms, _ = merge.merge_league("la-liga", "2627", [fd_row("2026-10-10", "Rayo", "Athletic", 1, 0)], ev, {"9": half}, FE)
    assert [ms[0]["hc"], ms[0]["ac"]] == [5, 4] and ms[0]["checks"]["corners"] == "single"


def test_team_news_date_without_time_zone_does_not_crash():
    now = datetime(2026, 12, 29, 12, tzinfo=timezone.utc)
    v = {"team_news": {"checked": "2026-12-28T10:00:00", "referee": "X", "home": {"out": []}}}
    assert run.news_from_view(v, now)["referee"] == "X"
    assert run.news_from_view({"team_news": {"checked": 5}}, now) is None


# --- 3.2 UEFA: since 2026-27 a ban after the 4th yellow, then the 6th, 8th...
def banned(league, yellows, games=None):
    n = games or yellows
    ms = [{"date": f"2026-09-{i + 1:02d}", "home": "A", "away": f"T{i}"} for i in range(n)]
    log = [(m["date"], 1 if i >= n - yellows else 0, 0) for i, m in enumerate(ms)]
    return bool(players.likely_suspended(league, "A", {"p": {"name": "p", "pos": "M", "log": log}}, ms))


def test_uefa_yellow_card_bans():
    got = [n for n in range(1, 11) if banned("champions-league", n)]
    assert got == [4, 6, 8, 10]
    assert [n for n in range(1, 11) if banned("la-liga", n)] == [5, 10]


# --- 3.3 the league-phase table keeps the last matchday (27-28 Jan 2027) and leaves knockout games out
def test_league_phase_is_read_from_the_round_name():
    f = site_data.in_league_phase
    assert f({"date": "2027-01-27", "phase": "league-phase", "round": None}, "2627")
    assert f({"date": "2026-10-20", "phase": None, "round": None}, "2627")      # ESPN sent no round then
    assert not f({"date": "2027-02-16", "phase": "knockout-round-playoffs", "round": "1st Leg"}, "2627")
    assert not f({"date": "2027-02-16", "phase": None, "round": "1st Leg"}, "2627")
    assert not f({"date": "2027-06-05", "phase": "final", "round": None}, "2627")
    assert not f({"date": "2027-06-05", "phase": None, "round": None}, "2627")


def test_europe_records_carry_the_phase():
    e = event("5", "2027-01-27T20:00Z", team(1, "A"), team(2, "B"), 1, 0, season_slug="league-phase")
    assert merge.europe_records("champions-league", [e], {}, "2627")[0]["phase"] == "league-phase"


# --- 4.1 a broken answer from the feed is skipped and logged
def test_broken_feed_answers_do_not_crash(monkeypatch):
    from pipeline import sources
    good = {"id": "1", "date": "2027-01-01T15:00Z", "status": {"type": {"state": "pre"}},
            "competitions": [{"competitors": [{"homeAway": "home", "team": {"id": "1"}}, {"homeAway": "away", "team": {"id": "2"}}]}]}
    bad = {**good, "id": "2", "competitions": [{"competitors": [{"homeAway": "home", "team": {"id": "1"}}]}]}
    answers = {"html": b"<html>maintenance</html>", "list": b"[]", "mixed": json.dumps({"events": [good, bad]}).encode()}
    for kind, want in (("html", None), ("list", None), ("mixed", ["1"])):
        monkeypatch.setattr(sources, "fetch", lambda url, k, _a=answers[kind], **kw: _a)
        got = sources.espn_scoreboard("la-liga", "202701")
        assert (got if got is None else [e["espn_id"] for e in got]) == want
        assert sources.espn_summary("la-liga", "9") is None and not sources.espn_team_last_match("1", "2027")


# --- 3.10 near the end of a month the next month was skipped (29 Jan + 31 days = 1 March)
def test_next_month_is_never_skipped():
    from datetime import date
    have = {"1": {"kickoff": "2026-08-20T18:30Z", "completed": True}}
    assert "202702" in run.months_to_fetch("la-liga", have, "2627", date(2027, 1, 30))
