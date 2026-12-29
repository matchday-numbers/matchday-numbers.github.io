"""Our calls: only lines this match makes more likely than usual, and the usual rate kept next to each one."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from model import usual  # noqa: E402
from pipeline.predictions import calls_record, match_calls, score_calls  # noqa: E402


def hist(totals):
    ms = [{"date": "2026-01-01", "ctx": "x", "hg": t, "ag": 0} for t in totals]
    return usual.histograms(ms, "2025-07-01", lambda m: m["ctx"])["x"]["goals"]


USUAL = hist([0, 1, 2, 3, 4] * 40)          # over 0.5 80%, over 1.5 60%, under 3.5 80%, under 4.5 100%


def test_never_a_line_less_likely_than_usual():
    c = {"over": {"line": "1.5", "p": 0.81, "shown": True}, "under": {"line": "4.5", "p": 0.90, "shown": True}}
    assert usual.pick_take(c, USUAL)["side"] == "over"      # +21 points; the under is 10 points below usual
    c = {"over": {"line": "0.5", "p": 0.80, "shown": True}, "under": {"line": "4.5", "p": 0.95, "shown": True}}
    assert usual.pick_take(c, USUAL) is None                # same as usual / below usual: nothing to highlight
    c = {"over": {"line": "0.5", "p": 0.78, "shown": True}, "under": {"line": "3.5", "p": 0.86, "shown": False}}
    assert usual.pick_take(c, USUAL)["line"] == "3.5"       # a line beyond the bars that says something wins


def test_calls_keep_the_usual_rate_and_the_record_compares_with_it():
    st = {"goals": {"take_line": {"over": {"line": "1.5", "p": 0.82, "shown": True}, "under": None}}}
    pred = {"id": "1", "league": "la-liga", "kickoff": "2026-12-28T20:00Z", "prediction": {"stats": st}}
    mc = match_calls(pred, {"goals": USUAL})
    assert mc["stats"]["goals"]["usual"] == 0.6
    m = {"hg": 2, "ag": 1}
    rc = score_calls({**pred, "calls": mc}, m, {"goals": hist([5] * 100)})
    assert rc["stats"]["goals"]["usual"] == 0.6 and rc["stats"]["goals"]["hit"]     # frozen with the call
    old = {"view": False, "stats": {"goals": {"side": "over", "line": "1.5", "p": 0.82}}}   # made before it was kept
    first = score_calls({**pred, "calls": old}, m, {"goals": USUAL})
    assert first["stats"]["goals"]["usual"] == 0.6
    later = score_calls({**pred, "calls": old}, m, {"goals": hist([5] * 100)}, previous=first)
    assert later == first                                    # worked out once, then left alone
    rec = calls_record([{**pred, "result_calls": first}])
    assert rec["usual"] == 0.6 and rec["by_stat"]["goals"]["usual"] == 0.6
