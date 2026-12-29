"""Our calls: one for every stat, lines likelier than usual first, and the usual rate kept next to each one."""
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


def test_a_line_likelier_than_usual_comes_first():
    c = {"over": {"line": "1.5", "p": 0.81, "shown": True}, "under": {"line": "4.5", "p": 0.90, "shown": True}}
    assert usual.pick_take(c, USUAL)["side"] == "over"      # +21 points; the under is 10 points below usual
    c = {"over": {"line": "0.5", "p": 0.80, "shown": True}, "under": {"line": "4.5", "p": 0.95, "shown": True}}
    assert usual.pick_take(c, USUAL)["line"] == "0.5"       # neither beats usual: the one that comes closest to it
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


def test_every_stat_always_has_a_call():
    """Owner, 29 Dec 2026: "an our take for each and every stat". Whatever the expected numbers and the usual rates."""
    from model.core import STATS, count_probabilities, goal_probabilities
    alpha = {"corners": 0.03, "cards": 0.05, "shots": 0.01, "shots_on_target": 0.02}
    means = {"goals": (0.3, 7), "corners": (4, 18), "cards": (1, 11), "shots": (12, 42), "shots_on_target": (3, 18)}
    for stat in STATS:
        lo, hi = means[stat]
        usuals = [None] + [hist([max(0, round(lo + (hi - lo) * f) + d) for d in (-2, -1, 0, 1, 2)] * 30) for f in (0.0, 0.3, 0.6, 1.0)]
        for i in range(25):
            t = lo + (hi - lo) * i / 24
            q = goal_probabilities(t * 0.55, t * 0.45, -0.1) if stat == "goals" else count_probabilities(stat, t * 0.55, t * 0.45, alpha[stat])
            for h in usuals:
                got = usual.calls({stat: q}, {stat: h} if h else None)
                assert stat in got and got[stat]["p"] >= 0.8 - 1e-9, (stat, t)


def test_site_and_model_pick_the_same_call():
    """app.js takeLine must be the same rule as pick_take: run the real JavaScript on random candidates."""
    import json
    import random
    import re
    import shutil
    import subprocess
    import pytest
    node = shutil.which("node")
    if not node:
        pytest.skip("node is not installed")
    js = open(os.path.join(ROOT, "site", "app.js"), encoding="utf-8").read()
    code = re.search(r"function shownLines.*?(?=function lineRow)", js, re.S).group(0)
    rng, cases = random.Random(7), []
    for _ in range(400):
        c = {"over": {"line": f"{rng.randint(0, 2)}.5", "p": round(rng.uniform(0.8, 0.99), 3), "shown": rng.random() < 0.6},
             "under": {"line": f"{rng.randint(2, 4)}.5", "p": round(rng.uniform(0.8, 0.99), 3), "shown": rng.random() < 0.6}}
        cases.append([c, hist([rng.randint(0, 5) for _ in range(120)]) if rng.random() < 0.9 else None])
    run = code + """
const cases = JSON.parse(require("fs").readFileSync(0, "utf8"));
console.log(JSON.stringify(cases.map(([c, h]) => { USUAL = h ? { x: { goals: h } } : null;
  const t = takeLine({ take_line: c, over: {} }, { comp: "x" }, "goals"); return t && [t.side, t.line]; })));"""
    out = json.loads(subprocess.run([node, "-e", run], input=json.dumps(cases), capture_output=True, text=True, check=True).stdout)
    want = [[t["side"], t["line"]] for t in (usual.pick_take(c, h) for c, h in cases)]
    assert out == want
