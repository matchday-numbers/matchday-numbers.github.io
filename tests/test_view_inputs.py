import os
import sys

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
