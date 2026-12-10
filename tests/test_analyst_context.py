import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import analyst_briefs as ab  # noqa: E402


def table(pts_list, p=5):
    return [{"pts": x, "p": p} for x in pts_list]


def test_euro_status_out_and_through():
    # 36 teams, 8 rounds, 5 played: a team on 0 can reach 9; 24 teams already on 10+ -> out
    t = table([10] * 24 + [0] * 12)
    assert ab.euro_status(t[-1], t, 8).count("OUT") == 1
    # one team on 15 when nobody else can reach 15 except 7 -> top 8 sure
    t = table([15] + [7] * 7 + [3] * 28)
    assert "top 8 sure" in ab.euro_status(t[0], t, 8)


def test_euro_status_long_shot_and_last_game():
    t = table([3] + [8] * 35)
    s = ab.euro_status(t[0], t, 8)
    assert "alive" in s and "long shot" in s and "about 8 from 9" in s
    t = table([3] + [8] * 35, p=7)
    assert "LAST league-phase game" in ab.euro_status(t[0], t, 8)


def test_budget_big_comps():
    assert ab.budget("full", "champions-league") == {"searches": 5, "fetches": 6}
    assert ab.budget("full", "eredivisie") == {"searches": 3, "fetches": 4}
    assert ab.budget("final", "la-liga") == ab.BUDGET["final"]


def test_deep_budget_matches_full():
    assert ab.budget("deep", "la-liga") == ab.budget("full", "la-liga")
    assert ab.budget("deep", "segunda-division") == ab.budget("full", "segunda-division")
    assert 17 in ab.DEEP_HOURS


def test_lineup_check_due_and_deep_trim():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    v = {"inputs": {"lineups": {"status": "probable"}}}
    assert ab.lineup_due(v, 0.9)
    assert not ab.lineup_due(v, 3.0)  # XIs not out yet
    assert not ab.lineup_due({"inputs": {"lineups": {"status": "confirmed"}}}, 0.9)  # done once
    assert 20 in ab.LINEUP_HOURS
    m = ZoneInfo("Europe/Madrid")
    assert ab.lineup_checked_later(datetime(2026, 12, 10, 21, 0, tzinfo=m))
    assert ab.lineup_checked_later(datetime(2026, 12, 10, 20, 45, tzinfo=m))
    assert not ab.lineup_checked_later(datetime(2026, 12, 10, 18, 45, tzinfo=m))
    full = ab.budget("deep", "la-liga")
    trimmed = ab.budget("deep", "la-liga", lineup_later=True)
    assert trimmed == {"searches": full["searches"] - 1, "fetches": full["fetches"] - 1}
    assert ab.budget("full", "la-liga", lineup_later=True) == ab.budget("full", "la-liga")
