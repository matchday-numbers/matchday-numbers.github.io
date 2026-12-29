"""The totals a subjective view quotes follow the numbers, which are worked out again every few hours."""
import copy
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from model.core import STATS  # noqa: E402
from model.judgement import refreshed  # noqa: E402

LABELS = {"home": "Benfica", "away": "Sporting CP"}


def stats(**now):
    return {s: {"home": now.get(s, (5.0, 5.0))[0], "away": now.get(s, (5.0, 5.0))[1], "total": sum(now.get(s, (5.0, 5.0)))} for s in STATS}


def test_totals_in_the_text_follow_the_numbers():
    view = {"cards": {"lean": "same", "adjust_pct": 0, "call": "Around 7.3 cards",
                      "text": "The numbers say 7.3 cards, 3.4 for Benfica and 3.9 for Sporting, above their season (1.5 and 7.3 last year). So I stay at 7.3."},
            "goals": {"lean": "lower", "adjust_pct": -5, "call": "Around 2.7 goals", "text": "The numbers say 2.8 goals (Sporting 1.6, Benfica 1.2). With 2.8 a game, I lean lower and go to 2.7."},
            "corners": {"lean": "higher", "adjust_pct": 5, "call": "Over 9.5 corners", "text": "Both sides attack down the wings and win plenty of corners."}}
    before = copy.deepcopy(view)
    st = stats(cards=(3.0, 3.2), goals=(1.3, 1.7))
    out = refreshed(view, st, {"goals": {"total": 2.86}, "cards": {"total": 6.2}}, LABELS)
    assert view == before                                        # the stored view is never touched
    assert out["cards"]["text"] == ("The numbers say 6.2 cards, 3.0 for Benfica and 3.2 for Sporting, above their season "
                                    "(1.5 and 7.3 last year). So I stay at 6.2.")
    assert out["cards"]["call"] == "Around 6.2 cards"
    assert out["goals"]["text"] == "The numbers say 3.0 goals (Sporting 1.7, Benfica 1.3). With 2.8 a game, I lean lower and go to 2.9."
    assert out["goals"]["call"] == "Around 2.9 goals"
    assert out["corners"] == view["corners"]                     # no total of ours quoted: nothing to change
    assert out["moved"] == {"cards": [7.3, 6.2], "goals": [2.8, 3.0]}


def test_nothing_changes_while_the_numbers_stand_still():
    view = {"goals": {"lean": "same", "adjust_pct": 0, "call": "Around 2.4 goals", "text": "The numbers say 2.4 goals, so I stay at 2.4."}}
    assert refreshed(view, stats(goals=(1.0, 1.4)), None, LABELS) == view
    assert refreshed(None, stats(), None, LABELS) is None
    old = {"goals": "a plain text from the first weeks"}
    assert refreshed(old, stats(), None, LABELS) == old


def test_win_chances_in_the_summary_follow_the_numbers():
    goals = {"home": 1.5, "away": 1.6, "total": 3.1, "home_win": 0.35, "draw": 0.26, "away_win": 0.39}
    st, lab = {**stats(), "goals": goals}, {"home": "Aston Villa", "away": "Liverpool"}
    out = refreshed({"overall": "Villa won 2-0. The numbers make Villa slight favourites (42%, draw 26%, Liverpool 32%) and expect about 3.2 goals. Both play again."}, st, None, lab)
    assert out["overall"] == ("Villa won 2-0. The numbers give Aston Villa 35%, the draw 26% and Liverpool 39%, and expect about 3.1 goals. Both play again.")
    assert out["chances_moved"] == {"then": {"home_win": 42, "draw": 26, "away_win": 32}, "now": {"home_win": 35, "draw": 26, "away_win": 39}}
    out = refreshed({"overall": "The numbers see an even game (36% home win, 28% draw, 36% away win) with 2.9 goals."}, st, None, lab)
    assert out["overall"] == "The numbers see an even game (35% home win, 26% draw, 39% away win) with 3.1 goals."
    for same in ("The numbers give Liverpool 39%, the draw 26% and Aston Villa 35%, expect 3.1 goals.", "Villa have won 60% of home games, 20% of away ones and 20% of derbies."):
        assert refreshed({"overall": same}, st, None, lab) == {"overall": same}
