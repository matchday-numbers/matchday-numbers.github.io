"""Tests against real past matches and the data plumbing.  Run: python -m pytest -q"""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from model.core import STATS, count_probabilities, goal_probabilities, league_means  # noqa: E402
from model.data import load_file  # noqa: E402
from model.predict import Predictor  # noqa: E402
from model import adjustments as adj  # noqa: E402
from pipeline import merge, players  # noqa: E402
from pipeline.predictions import score  # noqa: E402
from pipeline.sources import parse_summary  # noqa: E402

SEASONS = ["2122", "2223", "2324", "2425", "2526"]


ORIGINAL = ["premier-league", "la-liga", "serie-a", "bundesliga", "ligue-1", "eredivisie", "primeira-liga"]


def seasons(league):
    """History seasons on disk, oldest first."""
    return [load_file(os.path.join(ROOT, "data", "history", f"{league}_{s}.csv"), league, s) for s in SEASONS
            if os.path.exists(os.path.join(ROOT, "data", "history", f"{league}_{s}.csv"))]


def test_goal_probabilities_are_consistent():
    g = goal_probabilities(1.6, 1.1, -0.12)
    assert abs(g["home_win"] + g["draw"] + g["away_win"] - 1) < 1e-9
    assert g["over"]["1.5"] > g["over"]["2.5"] > g["over"]["3.5"]
    assert g["home_win"] > g["away_win"]


def test_count_probabilities_monotone_and_range():
    c = count_probabilities("corners", 5.5, 4.4, 0.01)
    o = c["over"]
    assert o["8.5"] > o["9.5"] > o["10.5"] > o["11.5"]
    assert c["range"][0] < 9.9 < c["range"][1]


def test_no_future_data_used():
    """The live model's estimate must not change when later matches (and their referees) are in the data."""
    from model.predict import load_tuned
    from pipeline import engine
    matches, groups, _ = _recipe_data()
    day = "2026-01-19"
    m = next(x for x in matches if x["ctx"] == "la-liga" and x["date"] >= day)
    refs = {(x["date"], x["home"], x["away"]): f"Referee {i % 9}" for i, x in enumerate(matches)}
    est = []
    for data in ([x for x in matches if x["date"] < day], matches):
        rec = engine.make_model(load_tuned()[0], data, groups, day, refs, {})
        p = rec.predict(m["home"], m["away"], "la-liga", {"referee": "Referee 1", "derby": True})
        est.append((p, rec.trial(m["home"], m["away"], "la-liga")))
    assert est[0] == est[1]


def _logloss_1x2(preds):
    return sum(-math.log(max(p, 1e-12)) for p in preds) / len(preds)


def test_beats_league_average_on_2025_26():
    """Walk-forward over every 2025-26 match: the previous model (still used for estimates frozen before
    6 Nov 2026) must clearly beat a no-information baseline on 1X2 in the seven leagues it covered."""
    for league in ORIGINAL:
        lg = seasons(league)
        pred = Predictor(league, lg[:4])
        season = lg[4]
        model, base = [], []
        for m in season:
            cur = [x for x in season if x["date"] < m["date"]]
            g = pred.predict(cur, m["home"], m["away"], fast=True)["stats"]["goals"]
            mh, ma = league_means(cur, pred.prev, "goals", pred.params)
            b = goal_probabilities(mh, ma, pred.params.dc_rho)
            k = "home_win" if m["hg"] > m["ag"] else "draw" if m["hg"] == m["ag"] else "away_win"
            model.append(g[k])
            base.append(b[k])
        assert _logloss_1x2(model) < _logloss_1x2(base) - 0.02, league


def test_derby_and_caps():
    assert adj.is_derby("Real Madrid", "Ath Madrid") and adj.is_derby("Ath Madrid", "Real Madrid")
    base = {"goals": [1.5, 1.2]}
    big = [adj.Adjustment("absences", "goals", "home", 0.5, "x", "provisional")]
    out, _ = adj.apply(base, big)
    assert abs(out["goals"][0] - 1.5 * 0.75) < 1e-9  # capped at -25%


def test_parse_espn_summary_minutes_and_goals():
    with open(os.path.join(ROOT, "tests", "fixtures", "espn_summary_laliga.json")) as f:
        s = parse_summary(json.load(f))
    for side in ("home", "away"):
        mins = sum(p["minutes"] for p in s["lineups"][side]["players"])
        assert 960 <= mins <= 1000, mins
    assert len(s["goals"]) == 3
    assert s["teams"]["home"]["corners"] == 5 and s["teams"]["away"]["corners"] == 8


def test_cross_check_excludes_conflicting_stat():
    fd = [{"date": "2026-11-01", "league": "la-liga", "season": "2627", "home": "A", "away": "B", "referee": None,
           "hg": 2, "ag": 1, "hs": 10, "as": 8, "hst": 4, "ast": 3, "hc": 5, "ac": 2, "hy": 4, "ay": 2, "hr": 0, "ar": 0}]
    ev = [{"espn_id": "1", "kickoff": "2026-11-01T20:00Z", "completed": True, "hg": 2, "ag": 1,
           "home": {"espn_id": "10"}, "away": {"espn_id": "20"}}]
    summ = {"1": {"teams": {"home": {"corners": 5, "yellow": 2, "red": 0, "shots": 10, "sot": 4},
                            "away": {"corners": 3, "yellow": 2, "red": 0, "shots": 8, "sot": 3}}}}
    out, rep = merge.merge_league("la-liga", "2627", fd, ev, summ, {"10": "A", "20": "B"})
    m = out[0]
    assert m["checks"]["corners"] == "verified"        # 2 vs 3 is within tolerance
    assert m["checks"]["yellow"] == "conflict" and m["hcards"] is None
    assert m["checks"]["goals"] == "verified" and m["hg"] == 2
    assert rep["conflict"] == 1


def test_suspension_from_red_card():
    matches = [{"date": "2026-10-01", "home": "A", "away": "B"}, {"date": "2026-10-08", "home": "C", "away": "A"}]
    sq = {"X": {"name": "X", "pos": "D", "log": [("2026-10-01", 0, 0), ("2026-10-08", 0, 1)]},
          "Y": {"name": "Y", "pos": "F", "log": [("2026-10-01", 1, 0)]}}
    out = players.likely_suspended("la-liga", "A", sq, matches)
    assert [x["name"] for x in out] == ["X"]


def test_card_ban_only_for_next_fixture():
    ev = [{"espn_id": "2", "kickoff": "2026-11-29T20:00Z", "status": "pre", "home": {"espn_id": "10"}, "away": {"espn_id": "30"}},
          {"espn_id": "1", "kickoff": "2026-11-22T20:00Z", "status": "pre", "home": {"espn_id": "20"}, "away": {"espn_id": "10"}},
          {"espn_id": "0", "kickoff": "2026-11-08T20:00Z", "completed": True, "home": {"espn_id": "10"}, "away": {"espn_id": "40"}}]
    nxt = players.next_fixtures(ev, "2026-11-17T10:00")
    assert nxt["10"] == "1" and nxt["20"] == "1" and nxt["30"] == "2" and "40" not in nxt


def test_score_marks_hits():
    lg = seasons("premier-league")
    pred = Predictor("premier-league", lg[:4])
    season = lg[4]
    m = season[300]
    cur = [x for x in season if x["date"] < m["date"]]
    p = {"prediction": pred.predict(cur, m["home"], m["away"]), "baseline": None}
    from pipeline.predictions import baseline
    p["baseline"] = baseline(pred, cur)
    r = score(p, m)
    assert r["goals"]["actual"] == [m["hg"], m["ag"]]
    assert set(r["corners"]["lines"]) == {"8.5", "9.5", "10.5", "11.5"}


def test_team_news_matching_and_doubtful():
    from datetime import date
    from pipeline.run import find_player, team_news
    squad = {"Ferdi Kadıoğlu": {"name": "Ferdi Kadıoğlu", "pos": "D"}, "Kaoru Mitoma": {"name": "Kaoru Mitoma", "pos": "M"},
             "Vinícius Júnior": {"name": "Vinícius Júnior", "pos": "F"}}
    assert find_player("Ferdi Kadioglu", squad)["name"] == "Ferdi Kadıoğlu"
    assert find_player("Vinicius Junior", squad)["name"] == "Vinícius Júnior"
    fm = [{"name": "Kaoru Mitoma", "type": "injury", "expected_return": "Late November 2026"},
          {"name": "Ferdi Kadıoğlu", "type": "injury", "expected_return": "Back in training"},
          {"name": "Someone Else", "type": "suspension", "expected_return": None}]
    out, doubtful, known = team_news(fm, squad, None, date(2026, 11, 5))
    assert known and [x["name"] for x in out] == ["Kaoru Mitoma", "Someone Else"]
    assert [x["name"] for x in doubtful] == ["Ferdi Kadıoğlu"]
    out, _, known = team_news(None, squad, None, date(2026, 11, 5))
    assert not known and out == []


def test_months_to_fetch_first_run_and_window():
    from datetime import date
    from pipeline.run import months_to_fetch
    first = months_to_fetch("bundesliga", {}, "2627", date(2026, 11, 5))
    assert first[0] == "202607" and first[-1] == "202612" and len(first) == len(set(first))
    later = months_to_fetch("bundesliga", {"1": {"kickoff": "2026-10-01T18:30Z", "completed": True}}, "2627", date(2026, 11, 3))
    assert later == ["202610", "202611", "202612"]


def test_every_domestic_league_has_history_and_derbies():
    from pipeline.sources import DOMESTIC
    from model.adjustments import DERBIES
    names = {n for pair in DERBIES for n in pair}
    for lg in DOMESTIC:
        ss = seasons(lg)
        assert len(ss) >= 4 and all(len(s) >= 300 for s in ss), lg
        teams = {m["home"] for s in ss for m in s}
        assert names & teams, f"no derby defined for {lg}"


def test_europe_ratings_beat_european_average():
    """Cross-league ratings (the 60% base for European games), walk-forward over 2025-26."""
    import json as _json
    from model.europe import EUROPE_CTX, Ratings, assemble
    H = os.path.join(ROOT, "data", "history")
    fd = {lg: [m for s in ("2324", "2425", "2526") for m in load_file(os.path.join(H, f"{lg}_{s}.csv"), lg, s)]
          for lg in ("premier-league", "la-liga", "serie-a", "bundesliga", "ligue-1", "eredivisie", "primeira-liga")}
    rows, clubs = [], {}
    for s in ("2425", "2526"):
        rows += _json.load(open(os.path.join(H, f"europe_{s}.json")))
        for t, g in _json.load(open(os.path.join(H, f"europe_clubs_{s}.json"))).items():
            clubs.setdefault(t, []).extend(g)
    matches, groups, _ = assemble(fd, rows, clubs)
    test = [m for m in matches if m["ctx"] == EUROPE_CTX and m.get("comp") and "2025-09-01" <= m["date"] < "2026-07-01"]
    model, base = [], []
    for d in sorted({m["date"] for m in test}):
        r = Ratings(half_life=400, tau=0.15).fit(matches, groups, "goals", d)
        prev = [m for m in matches if m["ctx"] == EUROPE_CTX and m.get("comp") and m["date"] < d][-500:]
        bh = sum(m["hg"] for m in prev) / len(prev)
        ba = sum(m["ag"] for m in prev) / len(prev)
        for m in (x for x in test if x["date"] == d):
            lh, la = r.expect(m["home"], m["away"])
            g, b = goal_probabilities(lh, la, -0.12), goal_probabilities(bh, ba, -0.12)
            k = "home_win" if m["hg"] > m["ag"] else "draw" if m["hg"] == m["ag"] else "away_win"
            model.append(g[k])
            base.append(b[k])
    assert len(model) > 400
    assert _logloss_1x2(model) < _logloss_1x2(base) - 0.03


def _recipe_data():
    import json as _json
    from model.europe import assemble
    H = os.path.join(ROOT, "data", "history")
    fd = {lg: [m for s in ("2324", "2425", "2526") for m in load_file(os.path.join(H, f"{lg}_{s}.csv"), lg, s)]
          for lg in ("premier-league", "la-liga")}
    rows, clubs = [], {}
    for s in ("2425", "2526"):
        rows += _json.load(open(os.path.join(H, f"europe_{s}.json")))
        for t, g in _json.load(open(os.path.join(H, f"europe_clubs_{s}.json"))).items():
            clubs.setdefault(t, []).extend(g)
    return assemble(fd, rows, clubs)


def test_recipe_base_beats_league_average():
    """Venue-aware, opponent-adjusted ratings (the 60% base), refitted weekly over 2025-26."""
    from datetime import date as _date, timedelta as _td
    from model.ratings import Ratings, league_groups
    matches, _, _ = _recipe_data()
    for lg in ("premier-league", "la-liga"):
        lm = [m for m in matches if m["ctx"] == lg]
        test = [m for m in lm if "2025-08-01" <= m["date"] < "2026-06-30"]
        weeks = sorted({(_date.fromisoformat(m["date"]) - _td(days=_date.fromisoformat(m["date"]).weekday())).isoformat() for m in test})
        model, base = [], []
        for wk in weeks:
            prev = [m for m in lm if m["date"] < wk]
            r = Ratings(half_life=300, tau=0.3, venue_tau=0.1).fit(prev, league_groups(prev, prev[0]["date"]), "goals", wk)
            bh, ba = r.venue(lg)
            end = (_date.fromisoformat(wk) + _td(days=7)).isoformat()
            for m in (x for x in test if wk <= x["date"] < end):
                lh, la = r.expect(m["home"], m["away"], lg)
                g, b = goal_probabilities(lh, la, -0.12), goal_probabilities(bh, ba, -0.12)
                k = "home_win" if m["hg"] > m["ag"] else "draw" if m["hg"] == m["ag"] else "away_win"
                model.append(g[k])
                base.append(b[k])
        assert len(model) > 350
        assert _logloss_1x2(model) < _logloss_1x2(base) - 0.02, lg


def test_recipe_is_45_base_55_adjusted():
    from model.core import Params
    from model.ratings import Ratings, league_groups
    from model.recipe import ADJ_W, BASE_W, Recipe
    assert (BASE_W, ADJ_W) == (0.45, 0.55)
    matches, groups, _ = _recipe_data()
    wk = "2025-11-03"
    lm = [m for m in matches if m["ctx"] == "premier-league" and m["date"] < wk]
    lf = {"premier-league": {s: Ratings().fit(lm, league_groups(lm, lm[0]["date"]), s, wk) for s in STATS}}
    jf = {s: Ratings().fit([m for m in matches if m["date"] < wk], groups, s, wk) for s in STATS}
    m = next(x for x in matches if x["ctx"] == "premier-league" and x["date"] >= wk)
    info = {"derby": True, "home_missing": [{"name": "X", "share": 0.3}]}
    out = {}
    for S in (1.0, 2.0):
        rec = Recipe(Params(), {"form_k": 6.0, "h2h_k": 4.0, "derby_cards": 0.1, "adj_strength": S}).attach(matches, wk, lf, jf, {})
        p = rec.predict(m["home"], m["away"], "premier-league", info)
        for s, v in p["stats"].items():
            assert abs(v["home"] - (0.45 * v["base_home"] + 0.55 * v["adj_home"])) < 1e-9
            assert abs(v["away"] - (0.45 * v["base_away"] + 0.55 * v["adj_away"])) < 1e-9
        kinds = {a["kind"] for a in p["adjustments"]}
        assert {"missing", "derby", "referee"} <= kinds
        out[S] = p
    # measured size: a 30%-share player at the measured 40% weight = -12%; twice as strong (log scale) = 1 - 0.88^2
    miss1 = next(a for a in out[1.0]["adjustments"] if a["kind"] == "missing")
    miss2 = next(a for a in out[2.0]["adjustments"] if a["kind"] == "missing")
    assert abs(miss1["effect_pct"] - (-12.0)) < 1e-6 and abs(miss2["measured_pct"] - (-12.0)) < 1e-6
    assert abs(miss2["effect_pct"] - (-22.6)) < 0.05
    # doubling the strength doubles how far the adjustments move the number (log scale)
    for s in STATS:
        a1 = math.log(out[1.0]["stats"][s]["home"] / out[1.0]["stats"][s]["base_home"])
        a2 = math.log(out[2.0]["stats"][s]["home"] / out[2.0]["stats"][s]["base_home"])
        assert abs(a2 - 2 * a1) < 1e-9


# ---------------------------------------------------------------- our take (numbers moved by the subjective view)
def _stats():
    from pipeline.predictions import rnd  # noqa: F401
    out = {}
    for st in STATS:
        h_, a_ = {"goals": (1.5, 1.1), "corners": (5.5, 4.5), "cards": (2.2, 2.6), "shots": (14.0, 11.0),
                  "shots_on_target": (4.8, 3.6)}[st]
        probs = goal_probabilities(h_, a_, -0.1) if st == "goals" else count_probabilities(st, h_, a_, 0.02)
        out[st] = {"home": h_, "away": a_, "total": h_ + a_, "reasoning": ["x"], **probs}
    return out


def test_take_moves_numbers_and_probabilities_with_the_lean():
    from model import judgement
    st = _stats()
    view = {"written_at": "2026-11-15T10:00:00Z",
            "corners": {"lean": "lower", "adjust_pct": -10}, "cards": {"lean": "higher", "adjust_pct": 40},
            "goals": {"lean": "same", "adjust_pct": 0}, "shots": {"lean": "higher"}}
    t = judgement.apply(st, view, -0.1, lambda s: 0.02)
    assert t["applied"]
    assert abs(t["corners"]["total"] - 0.9 * st["corners"]["total"]) < 1e-9
    assert t["corners"]["over"]["9.5"] < st["corners"]["over"]["9.5"]
    assert t["cards"]["adjust_pct"] == judgement.MAX_PCT  # capped
    assert t["goals"]["total"] == st["goals"]["total"]
    assert t["shots"]["adjust_pct"] == judgement.DEFAULT_PCT and not t["shots"]["sized"]  # older view: lean only
    m = judgement.merged(st, t)
    assert m["corners"]["reasoning"] == ["x"] and m["corners"]["total"] == t["corners"]["total"]
    assert judgement.apply(st, None, -0.1, lambda s: 0.02) is None


def test_take_is_scored_separately():
    from model import judgement
    from pipeline.predictions import score_take, take_record
    st = _stats()
    base = {k: {"total": v["total"], "over": v["over"], **({k2: v[k2] for k2 in ("home_win", "draw", "away_win", "btts")} if k == "goals" else {})}
            for k, v in st.items()}
    view = {s: {"lean": "lower", "adjust_pct": -20} for s in STATS}
    pred = {"prediction": {"stats": st, "take": judgement.apply(st, view, -0.1, lambda s: 0.02)}, "baseline": base}
    match = {"hg": 0, "ag": 1, "hc": 3, "ac": 4, "hcards": 1, "acards": 2, "hs": 9, "as": 8, "hst": 2, "ast": 3}
    numbers, take = score(pred, match), score_take(pred, match)
    assert take["corners"]["error"] < numbers["corners"]["error"]  # the take expected fewer, closer to a low game
    rec = take_record([{**pred, "result": numbers, "result_take": take}])
    assert rec["matches"] == 1 and rec["by_stat"]["corners"]["mae_take"] < rec["by_stat"]["corners"]["mae_numbers"]
    assert score_take({"prediction": {"stats": st}, "baseline": base}, match) is None


def test_match_calls_are_frozen_and_scored_together():
    """Our calls (owner, 23 Nov 2026): one highlighted line per stat, stored with the estimate, scored as a group."""
    from pipeline.predictions import calls_record, match_calls, score_calls
    st = _stats()
    pred = {"id": "1", "league": "la-liga", "kickoff": "2026-11-22T20:00Z", "prediction": {"stats": st}}
    mc = match_calls(pred)
    assert mc["view"] is False and mc["stats"]
    for c in mc["stats"].values():
        assert c["side"] in ("over", "under") and c["p"] >= 0.8 - 1e-9
    match = {"hg": 0, "ag": 1, "hc": 3, "ac": 4, "hcards": 1, "acards": 2, "hs": 9, "as": 8}  # shots on target missing
    frozen = score_calls({**pred, "calls": mc}, match)
    assert "reconstructed" not in frozen
    if "shots_on_target" in mc["stats"]:
        assert frozen["stats"]["shots_on_target"].get("void")
    assert frozen["n"] == sum(1 for v in frozen["stats"].values() if not v.get("void"))
    assert frozen["hits"] == sum(1 for v in frozen["stats"].values() if v.get("hit"))
    for k, v in frozen["stats"].items():
        if not v.get("void"):
            line = float(v["line"])
            assert v["hit"] == (v["actual"] > line if v["side"] == "over" else v["actual"] < line)
    # an estimate made before calls were stored: worked out once, then kept even if the rule's inputs change
    recon = score_calls(pred, match)
    assert recon["reconstructed"] and recon["stats"].keys() == frozen["stats"].keys()
    moved = {**pred, "prediction": {"stats": {k: {**v, "take_line": None, "over_show": {"0.5": 0.5}}
                                              for k, v in st.items()}}}
    assert score_calls(moved, match, previous=recon)["stats"] == recon["stats"]
    rec = calls_record([{**pred, "result_calls": frozen}, {**pred, "league": "serie-a", "result_calls": recon}],
                       "2026-11-23T12:00Z")
    assert rec["matches"] == 2 and rec["calls"] == 2 * frozen["n"] and rec["recent"]["matches"] == 2
    assert rec["hit_rate"] == round(frozen["hits"] / frozen["n"], 3) and set(rec["by_comp"]) == {"la-liga", "serie-a"}
    assert sum(rec["distribution"].values()) == 2


def test_analyst_view_validation_requires_sizes_that_agree_with_the_lean():
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import analyst_merge as am
    good = {"overall": "x" * 80, "sources": ["https://example.com/a"]}
    for s in STATS:
        good[s] = {"lean": "higher", "adjust_pct": 6, "call": "Around 10", "text": "y" * 50}
    assert am.problems(good) == []
    bad = json.loads(json.dumps(good))
    bad["corners"]["adjust_pct"] = -6
    bad["cards"].pop("adjust_pct")
    bad["shots"]["adjust_pct"] = 30
    pr = " ".join(am.problems(bad))
    assert "corners.adjust_pct must agree" in pr and "cards.adjust_pct" in pr and "shots.adjust_pct" in pr


def test_five_shown_lines_centred_on_the_expected_total():
    from model.core import show_lines
    assert show_lines("goals", 2.4) == [0.5, 1.5, 2.5, 3.5, 4.5]
    assert show_lines("goals", 3.1) == [1.5, 2.5, 3.5, 4.5, 5.5]
    assert show_lines("goals", 0.9) == [0.5, 1.5, 2.5, 3.5, 4.5]  # never below 0.5
    assert show_lines("shots", 28.2) == [22.5, 25.5, 28.5, 31.5, 34.5]
    c = count_probabilities("corners", 5.0, 3.9, 0.02)
    assert list(c["over_show"]) == ["6.5", "7.5", "8.5", "9.5", "10.5"]
    o = list(c["over_show"].values())
    assert all(a > b for a, b in zip(o, o[1:])) and o[0] > 0.5 > o[-1]
    g = goal_probabilities(1.5, 1.1, -0.1)
    assert len(g["over_show"]) == 5 and list(g["over"]) == ["1.5", "2.5", "3.5"]  # scoring lines unchanged


def test_usual_rates():
    from model import usual
    # 100 games: totals 0..4 goals, 20 each -> over 2.5 usual 40%
    ms = [{"date": "2026-01-01", "ctx": "x", "hg": t, "ag": 0} for t in range(5) for _ in range(20)]
    h = usual.histograms(ms, "2025-07-01", lambda m: m["ctx"])["x"]["goals"]
    assert h["n"] == 100 and h["mean"] == 2.0 and abs(usual.rate(h, 2.5) - 0.4) < 1e-9
    assert "goals" not in usual.histograms(ms[:50], "2025-07-01", lambda m: m["ctx"])["x"]  # too few games


def test_take_line_80():
    from model.core import take_line
    from model.usual import histograms, pick_take
    pmf = [0.05, 0.10, 0.20, 0.30, 0.20, 0.10, 0.05]          # totals 0..6
    t = take_line(pmf, ["1.5", "2.5", "3.5", "4.5", "5.5"])
    # over 1.5 = 85% and under 4.5 = 85% are the tightest 80%+ lines on each side, both shown
    assert t["over"]["line"] == "1.5" and abs(t["over"]["p"] - 0.85) < 1e-9 and t["over"]["shown"]
    assert t["under"]["line"] == "4.5" and abs(t["under"]["p"] - 0.85) < 1e-9
    # without usual rates: tightest, tie -> over
    assert pick_take(t)["side"] == "over"
    # usual games: totals mostly 0..2 -> under 4.5 happens almost always (match 85% is BELOW usual),
    # over 1.5 is rare (match 85% far above usual) -> the over wins
    low = [{"date": "2026-01-01", "ctx": "x", "hg": g, "ag": 0} for g in [0, 1, 2] * 40]
    h = histograms(low, "2025-07-01", lambda m: m["ctx"])["x"]["goals"]
    assert pick_take(t, h)["line"] == "1.5"
    # and the reverse: usual games high-scoring -> the under is the real signal
    high = [{"date": "2026-01-01", "ctx": "x", "hg": g, "ag": 0} for g in [4, 5, 6] * 40]
    h = histograms(high, "2025-07-01", lambda m: m["ctx"])["x"]["goals"]
    assert pick_take(t, h)["side"] == "under"
    # no shown line at 80%+ -> lines beyond them, flagged as not shown
    t = take_line(pmf, ["2.5", "3.5"])
    assert t["over"] == {"line": "1.5", "p": 0.85, "shown": False} and not t["under"]["shown"]
    # no candidates (e.g. an estimate made before take lines existed) -> no take
    assert pick_take({}) is None and pick_take(None) is None


def test_review_mistakes_verdicts():
    import importlib.util
    spec = importlib.util.spec_from_file_location("rm", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", "review_mistakes.py"))
    rm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rm)
    assert rm.verdict(31, -3.0) == "SIGNAL" and rm.verdict(12, 1.7) == "WATCH" and rm.verdict(8, 5.0) == "NOISE"
    # a scored match where the 80% take (over 1.5 goals) missed: actual 1 goal
    stats = {st: {"home": 1.0, "away": 1.0, "total": 2.0} for st in rm.STATS}
    stats["goals"]["take_line"] = {"over": {"line": "1.5", "p": 0.82, "shown": True}, "under": None}
    d = {"league": "x", "kickoff": "2026-11-01T20:00Z",
         "prediction": {"stats": stats, "adjustments": [], "recipe": {"by_stat": {}}},
         "result": {st: {"actual_total": 1, "baseline_error": 1.0} for st in rm.STATS}}
    R = rm.review([d])
    t = [f for f in R["findings"] if f["kind"] == "take80" and f["key"] == "goals"][0]
    assert t["n"] == 1 and t["hit_rate"] == 0.0 and t["verdict"] == "NOISE"


def _tool(name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "tools", f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_review_judges_the_live_model_only():
    """Mistakes of the model that was replaced must not count against the one that replaced it."""
    rm = _tool("review_mistakes")
    def est(method, total):
        st = {s: {"home": total / 2, "away": total / 2, "total": total, "base_home": 1.0, "base_away": 1.0} for s in rm.STATS}
        return {"league": "x", "kickoff": "2027-01-01T20:00Z", "result": {s: {"actual_total": 3} for s in rm.STATS},
                "prediction": {"stats": st, "adjustments": [], "recipe": {"by_stat": {s: {"factor": [1, 1], "method": method} for s in rm.STATS}}}}
    R = rm.review([est("recipe", 9.0), est("combined", 3.0)], {"goals": "combined"})
    bias = {f["key"]: f for f in R["findings"] if f["kind"] == "bias"}
    assert bias["x/goals"]["n"] == 1 and bias["x/goals"]["mean"] == 0
    assert bias["x/shots"]["mean"] == -6.0                                      # shots: still the recipe's
    gain = {f["key"]: f["gain"] for f in R["findings"] if f["kind"] == "adjust"}
    assert gain["goals"] == 1.0                                                  # base 2, estimate 3, actual 3
    assert set(rm.live_methods().values()) == {"combined", "recipe"}


def test_compare_models_paired_verdict():
    cm = _tool("compare_models")
    preds = []
    for i in range(60):  # the live model expects 2.6 goals, the hidden one 1.6; actual 2 or 3 -> the live one misses by less
        a = 2 + i % 2
        new = {"total": 2.6, "home_win": 0.5, "draw": 0.3, "away_win": 0.2, "over": {"2.5": 0.5}}
        old = {"total": 1.6, "home_win": 0.4, "draw": 0.3, "away_win": 0.3, "over": {"2.5": 0.3}}
        same = {"total": 20.0, "over": {"20.5": 0.5}}
        preds.append({"prediction": {"stats": {"goals": new, "shots": same}}, "shadow": {"model": "model 3", "stats": {"goals": old, "shots": same}},
                      "trial": {"shots": {"total": 22.0, "over": {"20.5": 0.6}}},
                      "result": {"goals": {"actual_total": a, "actual": [a, 0]}, "shots": {"actual_total": 22 + i % 2}}})
    preds.append({"prediction": {"stats": {}}, "shadow": "same", "result": {}})
    R = cm.report(preds)
    g = R["live"]["stats"]["goals"]
    assert g["miss"]["gain"] > 0 and g["1x2"]["z"] > 2 and g["verdict"] == "model 4 better"
    assert R["live"]["overall"] == "model 4 better" and R["live"]["stats"]["shots"]["verdict"] == "same estimates"
    assert R["trial"]["stats"]["shots"]["verdict"] == "new shots better"
    assert R["closed"]["overall"] == "no matches yet"                            # model 2 only in estimates made before 29 Dec
    assert "model 4" in cm.markdown({**R, "made_at": "x"})


def _live_model(day="2026-01-19"):
    from model.predict import load_tuned
    from pipeline import engine
    matches, groups, _ = _recipe_data()
    m = next(x for x in matches if x["ctx"] == "premier-league" and x["date"] >= day)
    refs = {(x["date"], x["home"], x["away"]): f"Referee {i % 9}" for i, x in enumerate(matches)}
    return engine.make_model(load_tuned()[0], [x for x in matches if x["date"] < day], groups, day, refs, {}), m


def test_new_model_adjustments_add_up_and_shots_stay_on_the_recipe():
    """Base x every adjustment shown = the published number, and each stat comes from the model that should make it."""
    from model.combined import signal_names
    rec, m = _live_model()
    assert set(rec.live) == {"goals", "corners", "cards", "shots_on_target"}
    for st in rec.live:
        assert set(rec.w[st]) == set(signal_names(st))
    info = {"derby": True, "referee": "Referee 3", "home_missing": [{"name": "A", "share": 0.3}, {"name": "B", "share": 0.1, "regular_defender": True}],
            "away_missing": [{"name": "C", "share": 0.0, "regular_defender": True}]}
    p = rec.predict(m["home"], m["away"], "premier-league", info)
    for st in rec.live:
        s = p["stats"][st]
        for side in ("home", "away"):
            f = 1.0
            for a in p["adjustments"]:
                if a["stat"] == st and a["side"] in (side, "both"):
                    f *= a["factor"]
            assert abs(s[f"base_{side}"] * f / s[side] - 1) < 0.003, (st, side)
        assert abs(s["total"] - s["home"] - s["away"]) < 1e-9 and s["reasoning"] and s["why"]
    old = rec.old.predict(m["home"], m["away"], "premier-league", info)
    assert p["stats"]["shots"] == old["stats"]["shots"]
    assert {a["kind"] for a in p["adjustments"] if a["stat"] == "cards"} >= {"referee", "derby"}
    # a player with 30% and one with 10% of the goals: 0.7 x 0.9 = 63% left, 40% of the gap is lost = -14.8%
    miss = [a["factor"] for a in p["adjustments"] if a["kind"] == "missing" and a["side"] == "home" and "goal involvement" in a["detail"]]
    assert abs(math.prod(miss) - (1 - 0.4 * (1 - 0.63))) < 0.001
    none = rec.predict(m["home"], m["away"], "premier-league", {})
    assert abs(p["stats"]["goals"]["away"] / none["stats"]["goals"]["away"] - 1.03) < 1e-6   # one home defender out
    assert rec.predict(m["home"], m["away"], "premier-league", info, fast=True)["stats"]["goals"]["home"] == p["stats"]["goals"]["home"]


def test_new_model_beats_the_old_one_where_it_is_live():
    """The stored test (2025-26, weights from the seasons before it): win/draw/loss better in every competition, every
    live stat better overall and better than plain averages. Settings are the ones that run wrote."""
    r = json.load(open(os.path.join(ROOT, "backtest", "results_combined.json")))
    cfg = json.load(open(os.path.join(ROOT, "model", "tuned_combined.json")))
    assert r["season"] not in r["trained_on"] and r["stats"] == cfg["stats"]
    for c, v in r["by_comp"].items():
        assert v["brier_1x2"] < v["prev_brier_1x2"] and v["brier_1x2"] < v["baseline_brier_1x2"], c
    for st in cfg["stats"]:
        assert r["test"][st]["objective"] < min(r["previous"][st]["objective"], r["baseline"][st]["objective"]), st


def test_engine_stores_the_hidden_models():
    from pipeline import engine
    rec, m = _live_model()
    fx = {"espn_id": "1", "kickoff": "2026-01-24T15:00Z", "home": {"espn_id": m["home"]}, "away": {"espn_id": m["away"]}}
    out = engine.make(rec, "premier-league", fx, "A", "B", {"analyst_view": {"goals": {"lean": "higher", "adjust_pct": 10}}}, {}, "now", "v")
    P, sh = out["prediction"]["stats"], out["shadow"]
    assert out["model"] == "combined" and sh["model"] == "model 3" and set(sh["stats"]) == set(STATS)
    assert sh["stats"]["shots"]["total"] == P["shots"]["total"] and sh["stats"]["goals"]["total"] != P["goals"]["total"]
    assert set(out["trial"]) == {"shots"} and out["trial"]["shots"]["take_line"] and "reasoning" not in sh["stats"]["goals"]
    assert abs(out["prediction"]["take"]["goals"]["total"] - 1.1 * P["goals"]["total"]) < 0.002
    g = goal_probabilities(1.1 * P["goals"]["home"], 1.1 * P["goals"]["away"], rec.cfg["dc_rho"])
    assert abs(out["prediction"]["take"]["goals"]["home_win"] - g["home_win"]) < 0.002


def test_team_news_from_view_replaces_fotmob():
    """FotMob closed on 1-2 Dec 2026: the analyst view's team_news feeds the missing players and the referee."""
    from datetime import date, datetime, timedelta, timezone
    from pipeline import run
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import analyst_merge
    now = datetime(2026, 12, 3, 9, tzinfo=timezone.utc)
    tn = {"checked": "2026-12-03T08:00:00Z",
          "home": {"out": [{"name": "Bukayo Saka", "reason": "hamstring injury", "source": "https://example.org/a"},
                           {"name": "Declan Rice", "reason": "suspended, 5th yellow", "source": "https://example.org/b"}],
                   "doubtful": [{"name": "Martin Odegaard", "reason": "late fitness test", "source": "https://example.org/a"}]},
          "away": None,
          "referee": {"name": "Jose Maria Sanchez", "source": "https://example.org/r"}}
    news = run.news_from_view({"team_news": tn}, now)
    assert news["away"] is None and len(news["home"]) == 3
    squad = {"Bukayo Saka": {"name": "Bukayo Saka", "pos": "F"}, "Declan Rice": {"name": "Declan Rice", "pos": "M"},
             "Martin Ødegaard": {"name": "Martin Ødegaard", "pos": "M"}}
    out, doubtful, known = run.team_news(news["home"], squad, None, date(2026, 12, 3))
    assert known and [x["name"] for x in out] == ["Bukayo Saka", "Declan Rice"]
    assert out[0]["reason"] == "hamstring injury" and out[1]["reason"].startswith("suspended") and out[0]["source"] == "news"
    assert [x["name"] for x in doubtful] == ["Martin Ødegaard"]
    out, _, known = run.team_news(news["away"], squad, None, date(2026, 12, 3))
    assert not known and out == []  # unknown side: card-based bans only
    assert run.news_from_view({"team_news": tn}, now + timedelta(days=4)) is None  # stale team news is ignored
    assert run.news_from_view({}, now) is None
    # referee spelling from the news -> the spelling in our history
    known_refs = ["José María Sánchez Martínez", "Anthony Taylor", "Michael Oliver"]
    assert run.match_referee("Jose Maria Sanchez", known_refs) == "José María Sánchez Martínez"
    assert run.match_referee("anthony taylor", known_refs) == "Anthony Taylor"
    assert run.match_referee("Taylor", known_refs) == "Taylor"  # one word: too loose, keep as written
    # merge validation
    assert analyst_merge.team_news_problems(tn, []) == []
    bad = json.loads(json.dumps(tn))
    bad["home"]["out"][0].pop("source")
    bad["referee"] = {"name": "X Y"}
    pr = analyst_merge.team_news_problems(bad, [])
    assert any("needs a source" in p for p in pr) and any("referee" in p for p in pr)


def test_player_shots_parsed_and_add_up():
    """ESPN's per-player shots (option A, 2 Dec 2026): parsed per player and checked against ESPN's team total."""
    from pipeline import shooting
    with open(os.path.join(ROOT, "tests", "fixtures", "espn_summary_laliga.json")) as f:
        s = parse_summary(json.load(f))
    for side in ("home", "away"):
        ps = s["lineups"][side]["players"]
        assert all("shots" in p and "sot" in p for p in ps)
        assert sum(p["shots"] or 0 for p in ps) == int(s["teams"][side]["shots"])
        assert sum(p["sot"] or 0 for p in ps) == int(s["teams"][side]["sot"])
    assert shooting.adds_up(s["lineups"], s["teams"]) == {}
    bad = json.loads(json.dumps(s["teams"]))
    bad["home"]["shots"] = 99
    assert shooting.adds_up(s["lineups"], bad)["home"][1] == 99


def test_shooting_recent_form_and_match_form():
    from pipeline import shooting

    def game(i, rows, comp="la-liga"):
        ps = [{"id": pid, "name": name, "pos": pos, "starter": st, "minutes": mins, "goals": 0, "assists": 0,
               "yellow": 0, "red": 0, "shots": sh, "sot": so} for pid, name, pos, st, mins, sh, so in rows]
        return {"event": str(i), "kickoff": f"2026-10-{i + 1:02d}T20:00Z", "comp": comp, "opp": "9", "venue": "H",
                "players": ps}
    games = []
    for i in range(12):
        games.append(game(i, [
            ("1", "Robert Lewandowski", "F", True, 90, 3 if i % 2 else 1, 1 if i % 3 else 0),
            ("2", "Pedri", "M", i % 4 != 0, 75, 1, 0),
            ("3", "Joan Garcia", "G", True, 90, 0, 0),
            ("4", "Fermin Lopez", "SUB", False, 10, 2, 1),   # cameos never count
        ], comp="champions-league" if i == 11 else "la-liga"))
    f = shooting.recent_form(games, "1")
    assert f["starts"] == 10 and f["shots"] == 20 and f["freq"]["shots_1"] == 10 and f["freq"]["shots_2"] == 5
    assert f["games"][0]["comp"] == "champions-league"  # newest first, every covered competition
    assert shooting.recent_form(games, "4") is None
    mf = shooting.match_form(games, out_names=["Pedri González"], doubtful_names=["Lewandowski"])
    assert [p["name"] for p in mf] == ["Robert Lewandowski"]  # keeper never listed, Pedri listed out
    assert mf[0]["doubtful"] and len(mf[0]["last"]) == 10
    tot = shooting.season_totals(games, "la-liga")
    assert tot["1"]["starts"] == 11 and tot["4"]["shots"] == 22 and tot["4"]["starts"] == 0
