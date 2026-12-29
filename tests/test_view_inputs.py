import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import view_inputs  # noqa: E402

FULL = {"team_news": {"home": {"out": []}, "away": {"out": []}, "referee": {"name": "A Ref", "source": "https://x"}},
        "inputs": {"lineups": {"status": "expected", "source": "https://y"}}}


def test_gaps_by_distance():
    v = {"team_news": {"home": None, "away": {"out": []}, "referee": None}}
    assert view_inputs.gaps(v, 60) == []  # 72-48 h: light views, no hard inputs yet (8 Dec 2026)
    assert view_inputs.gaps(v, 47) == ["home", "referee"]
    assert view_inputs.gaps(v, 40) == ["home", "referee"]
    assert view_inputs.gaps(v, 2) == ["home", "referee"]  # line-ups are soft
    assert view_inputs.soft_missing(v, 2) == ["lineups"]
    assert view_inputs.gaps(FULL, 1) == []


def test_unexplained_needs_searched():
    v = {"team_news": {"home": {"out": []}, "away": {"out": []}, "referee": None}}
    assert view_inputs.unexplained(v, 30) == ["referee"]
    v["inputs"] = {"referee": {"searched": "LaLiga designaciones round 15 not published yet"}}
    assert view_inputs.unexplained(v, 30) == []
    assert view_inputs.gaps(v, 30) == ["referee"]  # explained, but still a gap


def test_stats_hit():
    assert view_inputs.stats_hit(["referee"]) == ["cards"]
    assert len(view_inputs.stats_hit(["home"])) == 5


def test_the_evening_alert_covers_every_kick_off_left_that_day():
    def at(*t):
        return view_inputs.alert_hours(datetime(*t, tzinfo=timezone.utc))
    assert at(2026, 12, 29, 19, 20) == view_inputs.ALERT_HOURS     # the 20:07 run
    ends = datetime(2026, 12, 29, 16, 14, tzinfo=timezone.utc)     # the 17:07 run of 29 Dec 2026: 20:30 and 21:45 in Madrid
    for ko in ((19, 30), (20, 45)):
        left = (datetime(2026, 12, 29, *ko, tzinfo=timezone.utc) - ends).total_seconds() / 3600
        assert view_inputs.ALERT_HOURS < left < view_inputs.alert_hours(ends)
    assert abs(at(2026, 7, 20, 15, 15) - 6.75) < 1e-9              # 17:15 in summer time: up to midnight, not beyond


def test_the_morning_alert_covers_the_whole_afternoon():
    def at(*t):
        return view_inputs.alert_hours(datetime(*t, tzinfo=timezone.utc))
    ends = datetime(2027, 1, 3, 9, 20, tzinfo=timezone.utc)        # a Sunday 10:07 run, in Madrid 10:20
    for ko, listed in (((13, 0), True), ((15, 0), True), ((16, 30), True), ((17, 30), False)):  # 14:00, 16:00, 17:30, 18:30
        left = (datetime(2027, 1, 3, *ko, tzinfo=timezone.utc) - ends).total_seconds() / 3600
        assert (left <= view_inputs.alert_hours(ends)) is listed
    assert abs(at(2026, 8, 22, 8, 15) - 7.5) < 1e-9                # 10:15 in summer time: up to 17:45
    assert at(2027, 1, 3, 15, 30) == view_inputs.ALERT_HOURS       # a run by hand at 16:30: never less than 3 h
    assert at(2027, 1, 3, 8, 30) == view_inputs.ALERT_HOURS        # 9:30: before the first run of the day


def test_the_alert_lists_a_late_kick_off_without_its_referee(monkeypatch):
    now = datetime(2026, 12, 29, 16, 14, tzinfo=timezone.utc)
    monkeypatch.setattr(view_inputs, "posted", lambda: {
        "tonight": ("2026-12-29T19:30Z", "Hull v Leeds", "Premier League"), "tomorrow": ("2026-12-30T19:30Z", "Fulham v Arsenal", "Premier League")})
    listed = [r[1] for r in view_inputs.report(view_inputs.alert_hours(now), now)]
    assert listed == ["tonight"] and view_inputs.report(view_inputs.ALERT_HOURS, now) == []
