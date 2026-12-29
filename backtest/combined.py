"""Fits and tests the combined model (model/combined.py) on past seasons.

Walk-forward by week: at each Monday the ratings are refitted on games played before it, and every signal for that
week's matches is worked out from earlier games only, with the same code the site runs. The weights come from a
Poisson regression on all three seasons (one row per team and match, ridge 1000, no weight set by hand).

  python -m backtest.combined          -> test on 2025-26 (weights from 2023-24 and 2024-25): backtest/results_combined.json
                                          then weights from all three seasons: model/tuned_combined.json
  COMBINED_TEST_ONLY=1 ...             -> the test only

A stat belongs in "stats" (live) only while it beats model/recipe.py here on the season it never saw; the others
stay on the recipe. "trial" = made and stored with every estimate, scored, never shown.
"""
from __future__ import annotations

import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import gammaln

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backtest import recipe as R  # noqa: E402
from backtest.run import score_stat  # noqa: E402
from model import adjustments as adj  # noqa: E402
from model.combined import Combined, signal_names  # noqa: E402
from model.core import STATS, Params, count_probabilities, goal_probabilities, has_stat  # noqa: E402
from model.predict import load_tuned  # noqa: E402
from model.recipe import Recipe  # noqa: E402
from pipeline.engine import fit as engine_fit  # noqa: E402
from pipeline.sources import DOMESTIC  # noqa: E402

R.FD_SEASONS = ["2122", "2223", "2324", "2425", "2526"]
ROOT = R.ROOT
TUNED = os.path.join(ROOT, "model", "tuned_combined.json")
RESULTS = os.path.join(ROOT, "backtest", "results_combined.json")
SEASONS = ["2324", "2425", "2526"]
LIVE = ["goals", "corners", "cards", "shots_on_target"]
TRIAL = ["shots"]
RIDGE = 1000.0
RHO = -0.10
SPREAD = 0.18   # how far a team may sit from its league's level (goals inside a league: 0.30)
RATING = {"half_life": 300.0, "venue_tau": 0.04,
          "tau_by_stat": {s: 0.3 if s == "goals" else SPREAD for s in STATS},
          "joint_tau_by_stat": {s: SPREAD for s in STATS}}


def old_settings():
    t = json.load(open(os.path.join(ROOT, "model", "tuned_recipe.json")))
    return t["rating"], {**t["tuning"], **{k: v for k, v in t["owner"].items() if not k.startswith("_")}}


def week(args):
    """Every match of one week: result, both models' ingredients."""
    a, b = args
    D = R.data()
    todo = [m for m in D["matches"] if a <= m["date"] < b and (m["ctx"] in DOMESTIC or m.get("comp"))]
    if not todo:
        return []
    old_cfg, old_t = old_settings()
    params, _ = load_tuned()
    lf0, jf0 = engine_fit(D["matches"], D["groups"], a, old_cfg)
    lf, jf = engine_fit(D["matches"], D["groups"], a, RATING, (old_cfg, lf0, jf0))
    old = Recipe(params, old_t).attach(D["matches"], a, lf0, jf0, D["referees"])
    new = Combined(params, {}, old).attach(D["matches"], a, lf, jf, D["referees"])
    out = []
    for m in todo:
        h, w, ctx = m["home"], m["away"], m["ctx"]
        info = {"referee": D["referees"].get((m["date"], h, w)),
                "derby": adj.is_derby(D["names"].get(h, ""), D["names"].get(w, ""))}
        p = old.predict(h, w, ctx, info, fast=True)["stats"]
        r = {"date": m["date"], "week": a, "comp": R.comp_of(m), "home": h, "away": w, "m": m}
        for s, (hk, ak) in STATS.items():
            x = new.signals(h, w, ctx, s, info, level=s in TRIAL)
            r[s] = {"y": (m[hk], m[ak]) if has_stat(m, s) else None, "b": new.fit_for(ctx, s).expect(h, w, ctx),
                    "old": (p[s]["home"], p[s]["away"]), "x": [x[n] for n in signal_names(s, s in TRIAL)]}
        out.append(r)
    return out


def rows(season):
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", "0")) or None) as ex:
        return [r for x in ex.map(week, list(R.weeks(season))) for r in x]


def design(rs, stat):
    """Stacked home rows then away rows: signals, log rating, result."""
    q = [r[stat] for r in rs if r[stat]["y"]]
    X = np.array([r["x"] for r in q], float)                      # match, signal, side
    b, y = np.array([r["b"] for r in q], float), np.array([r["y"] for r in q], float)
    return np.concatenate([X[:, :, 0], X[:, :, 1]]), np.log(np.r_[b[:, 0], b[:, 1]]), np.r_[y[:, 0], y[:, 1]]


def poisson_ridge(X, off, y, ridge):
    """log E[y] = off + X w, ridge on every weight (signals scaled to the same spread first)."""
    sd = np.maximum(X.std(0), 1e-6)
    Z, w = X / sd, np.zeros(X.shape[1])
    for _ in range(50):
        e = np.exp(off + Z @ w)
        step = np.linalg.solve((Z * e[:, None]).T @ Z + ridge * np.eye(len(w)), Z.T @ (y - e) - ridge * w)
        w = w + step
        if np.abs(step).max() < 1e-9:
            break
    return w / sd


def nb_loss(mu, y, a):
    r = 1 / a
    return -(gammaln(y + r) - gammaln(r) - gammaln(y + 1) + r * np.log(r / (r + mu)) + y * np.log(mu / (r + mu)))


def fit_stat(rs, stat):
    """{"weights": {signal: weight}, "nb_alpha": spread of match totals} from these matches."""
    X, off, y = design(rs, stat)
    w = poisson_ridge(X, off, y, RIDGE)
    n = len(y) // 2
    mu = np.exp(off + X @ w).reshape(2, n).sum(0)
    tot = y.reshape(2, n).sum(0)
    a = 0.0 if stat == "goals" else float(minimize_scalar(lambda v: nb_loss(mu, tot, v).sum(), bounds=(1e-5, 0.3), method="bounded").x)
    return {"weights": {k: round(float(v), 6) for k, v in zip(signal_names(stat, stat in TRIAL), w)}, "nb_alpha": round(a, 5), "matches": n}


def expected(rs, stat, f):
    """Expected (home, away) of every row with these weights."""
    w = np.array(list(f["weights"].values()))
    X = np.array([r[stat]["x"] for r in rs], float)
    return np.array([r[stat]["b"] for r in rs], float) * np.exp(np.einsum("ijk,j->ik", X, w))


def fit_all(rs):
    return {s: fit_stat(rs, s) for s in LIVE + TRIAL}


def test(season, fits, rs):
    """Scores the season: new model (LIVE stats; the rest from the recipe), the recipe alone, and plain averages."""
    params, _ = load_tuned()
    _, t = old_settings()
    lam = {s: expected(rs, s, fits[s]) for s in LIVE + TRIAL}
    pairs = [(r["m"], {s: tuple(lam[s][i]) if s in LIVE else r[s]["old"] for s in STATS}) for i, r in enumerate(rs)]
    old = [(r["m"], {s: r[s]["old"] for s in STATS}) for r in rs]
    trial = [(r["m"], {s: tuple(lam[s][i]) for s in TRIAL}) for i, r in enumerate(rs)]
    base = R.baseline_season(season)
    p_old = Params(**{**params.__dict__, "nb_alpha": {**params.nb_alpha, **t["nb_alpha"]}})
    p_new = Params(**{**p_old.__dict__, "dc_rho": RHO, "nb_alpha": {**p_old.nb_alpha, **{s: fits[s]["nb_alpha"] for s in LIVE if s != "goals"}}})
    p_try = Params(**{**p_old.__dict__, "nb_alpha": {**p_old.nb_alpha, **{s: fits[s]["nb_alpha"] for s in TRIAL}}})
    sc = lambda ps, p, stats=STATS: {s: score_stat(s, ps, p) for s in stats}  # noqa: E731
    g = [R.group(x, R.comp_of) for x in (pairs, old, base, trial)]
    by_comp = {}
    for c in DOMESTIC + R.COMPS:
        n, o, b, y = sc(g[0][c], p_new), sc(g[1][c], p_old), sc(g[2][c], p_old), sc(g[3][c], p_try, TRIAL)
        by_comp[c] = {"matches": len(g[0][c]), "brier_1x2": n["goals"]["brier"], "baseline_brier_1x2": b["goals"]["brier"],
                      "prev_brier_1x2": o["goals"]["brier"], "ll_1x2": n["goals"]["ll"], "baseline_ll_1x2": b["goals"]["ll"],
                      "stats": {s: {"objective": n[s]["objective"], "baseline_objective": b[s]["objective"], "prev_objective": o[s]["objective"],
                                    "mae": n[s]["mae"], "baseline_mae": b[s]["mae"]} for s in STATS},
                      "trial": {s: y[s]["objective"] for s in TRIAL}}
        print(f"  {c:18s} n={len(g[0][c]):3d} 1X2 brier {n['goals']['brier']:.4f} avg {b['goals']['brier']:.4f} before {o['goals']['brier']:.4f} | "
              + " ".join(f"{s[:7]} {(1 - v['objective'] / v['baseline_objective']) * 100:+.1f}%/{(1 - v['objective'] / v['prev_objective']) * 100:+.1f}%"
                         for s, v in by_comp[c]["stats"].items())
              + "".join(f" | trial {s} {(1 - y[s]['objective'] / o[s]['objective']) * 100:+.1f}%" for s in TRIAL), flush=True)
    bins = [{"lo": i / 10, "hi": (i + 1) / 10, "n": 0, "p": 0.0, "hits": 0} for i in range(10)]
    for m, l in pairs:
        for s, (hk, ak) in STATS.items():
            if not has_stat(m, s):
                continue
            tot = m[hk] + m[ak]
            if s == "goals":
                q = goal_probabilities(*l[s], RHO)
                ev = [(q["home_win"], m[hk] > m[ak]), (q["draw"], m[hk] == m[ak]), (q["away_win"], m[hk] < m[ak])]
            else:
                q, ev = count_probabilities(s, *l[s], p_new.nb_alpha[s]), []
            for p_, hit in ev + [(v, tot > float(k)) for k, v in q["over"].items()]:
                b = bins[min(int(p_ * 10), 9)]
                b["n"] += 1
                b["p"] += p_
                b["hits"] += int(hit)
    for b in bins:
        p_, h = b.pop("p"), b.pop("hits")
        b["avg_predicted"], b["actual"] = (p_ / b["n"], h / b["n"]) if b["n"] else (None, None)
    allm, allo, allb = sc(pairs, p_new), sc(old, p_old), sc(base, p_old)
    for s in STATS:
        print(f"  ALL {s:16s} new {allm[s]['objective']:.4f} before {allo[s]['objective']:.4f} averages {allb[s]['objective']:.4f}", flush=True)
    return {"season": season, "trained_on": [s for s in SEASONS if s < season], "stats": LIVE, "matches": len(rs), "test": allm, "previous": allo,
            "baseline": allb, "trial": sc(trial, p_try, TRIAL), "by_comp": by_comp, "calibration": bins}


def main():
    data = {s: rows(s) for s in SEASONS}
    if os.environ.get("COMBINED_DUMP"):
        import pickle
        pickle.dump(data, open(os.environ["COMBINED_DUMP"], "wb"))
    past = [r for s in SEASONS[:-1] for r in data[s]]
    res = test(SEASONS[-1], fit_all(past), data[SEASONS[-1]])
    json.dump(res, open(RESULTS, "w"), indent=1, default=float)
    if os.environ.get("COMBINED_TEST_ONLY"):
        return
    fits = fit_all([r for s in SEASONS for r in data[s]])
    out = {"_note": "Written by backtest/combined.py; never typed in. A stat not in \"stats\" is made by model/recipe.py.",
           "stats": LIVE, "rating": RATING, "dc_rho": RHO, "trained_on": SEASONS,
           "matches": {s: fits[s]["matches"] for s in LIVE}, "nb_alpha": {s: fits[s]["nb_alpha"] for s in LIVE if s != "goals"},
           "weights": {s: fits[s]["weights"] for s in LIVE},
           "trial": {s: {"weights": fits[s]["weights"], "nb_alpha": fits[s]["nb_alpha"]} for s in TRIAL}}
    json.dump(out, open(TUNED, "w"), indent=1)
    print("saved", TUNED, flush=True)


if __name__ == "__main__":
    main()
