"""Which model is more accurate on real matches? Live model vs the hidden ones stored with every estimate.

  python tools/compare_models.py [--season 2627] [--out data/learning]

  model 4  the live model since 29 Dec 2026: model/combined.py (goals, win/draw/loss, corners, cards, shots on target)
           and the old recipe for shots
  model 3  the live model until 29 Dec 2026, frozen (data/learning/champion/model3.json), hidden: key "shadow"
  shots on trial   the new model's shots, hidden: key "trial" (decision with the owner at the end of February 2027)
  model 2  frozen 17 Nov 2026; its comparison with model 3 is closed (estimates made before 29 Dec, "shadow" without
           a model name)

All are frozen at kick-off and use the same team news, so they are scored on the same matches. Per stat (numbers
alone; the subjective view moves them alike):
  miss      |actual - expected total|            (lower is better)
  1x2       Brier score on win/draw/loss (goals)  (lower is better)
  lines     Brier on the fixed lines (LINES)       (lower is better)
  take80    how often the 80% take came true vs the chance given
Paired over the matches where the two differ; z = mean difference / its standard error.
Verdict: "<name> better" when 50+ differing matches and |z| >= 2 (on 1x2 for goals, else miss); otherwise "too early".
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from model.core import TAKE_P  # noqa: E402

STATS = ["goals", "corners", "cards", "shots", "shots_on_target"]
MIN_N, MIN_Z = 50, 2.0


def paired(xs):
    n = len(xs)
    if n < 2:
        return (xs[0] if xs else 0.0), 0.0, n
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    if sd == 0:  # every match differs by exactly the same amount: as clear as it gets
        return m, (math.copysign(99.0, m) if m else 0.0), n
    return m, m / (sd / math.sqrt(n)), n


def brier_1x2(s, hg, ag):
    o = (1.0 if hg > ag else 0.0, 1.0 if hg == ag else 0.0, 1.0 if hg < ag else 0.0)
    p = (s.get("home_win", 0), s.get("draw", 0), s.get("away_win", 0))
    return sum((a - b) ** 2 for a, b in zip(p, o))


def lines_brier(s, actual):
    xs = [(p - (1.0 if actual > float(l) else 0.0)) ** 2 for l, p in (s.get("over") or {}).items()]
    return sum(xs) / len(xs) if xs else None


def take_hit(s, actual):
    """(hit, p) of the tightest 80% side, or None (side choice without usual rates; this is about calibration)."""
    c = [{"side": k, **v} for k, v in (s.get("take_line") or {}).items() if v and v.get("p", 0) >= TAKE_P - 1e-9]
    if not c:
        return None
    t = min(c, key=lambda x: (round(x["p"], 9), x["side"] != "over"))
    return (actual > float(t["line"]) if t["side"] == "over" else actual < float(t["line"])), t["p"]


def shadow_of(name):
    """Stats of the hidden model called `name` (None = the unnamed shadow of estimates made before 29 Dec 2026)."""
    def get(d):
        sh = d.get("shadow")
        return sh["stats"] if isinstance(sh, dict) and sh.get("model") == name else None
    return get


def live_of(d):
    return d["prediction"]["stats"]


def trial_of(d):
    return d.get("trial")


def compare(preds, old_of, new_of, old_name, new_name, stats=STATS):
    """Scores two sets of estimates on the same finished matches."""
    out = {"old": old_name, "new": new_name, "matches": 0, "stats": {}}
    acc = {st: {"miss": [], "1x2": [], "lines": [], "take_old": [0, 0], "take_new": [0, 0]} for st in stats}
    for d in preds:
        old, new, res = old_of(d), new_of(d), d.get("result")
        if not old or not new or not res:
            continue
        out["matches"] += 1
        for st in stats:
            r, b, a_ = res.get(st), new.get(st), old.get(st)
            if not r or not b or not a_ or r.get("excluded") or r.get("actual_total") is None:
                continue
            if all(a_.get(k) == b.get(k) for k in ("home", "away", "over")):
                continue  # the two make the same estimate: says nothing about which is better
            a, A = r["actual_total"], acc[st]
            A["miss"].append(abs(a - a_["total"]) - abs(a - b["total"]))      # > 0: the new one missed by less
            if st == "goals" and r.get("actual"):
                hg, ag = r["actual"]
                A["1x2"].append(brier_1x2(a_, hg, ag) - brier_1x2(b, hg, ag))
            x, y = lines_brier(a_, a), lines_brier(b, a)
            if x is not None and y is not None:
                A["lines"].append(x - y)
            for key, s in (("take_old", a_), ("take_new", b)):
                th = take_hit(s, a)
                if th:
                    A[key][0] += th[0]
                    A[key][1] += 1
    for st, A in acc.items():
        row = {}
        for k in ("miss", "1x2", "lines"):
            if A[k]:
                m, z, n = paired(A[k])
                row[k] = {"gain": round(m, 4), "z": round(z, 2), "n": n}
        for k in ("take_old", "take_new"):
            if A[k][1]:
                row[k] = round(A[k][0] / A[k][1], 3)
        key = row.get("1x2" if st == "goals" else "miss")
        if not key:
            row["verdict"] = "same estimates" if out["matches"] else "no matches yet"
        elif key["n"] < MIN_N or abs(key["z"]) < MIN_Z:
            row["verdict"] = "too early"
        else:
            row["verdict"] = f"{new_name if key['z'] > 0 else old_name} better"
        out["stats"][st] = row
    v = {st: r["verdict"] for st, r in out["stats"].items()}
    o, n = (list(v.values()).count(f"{x} better") for x in (old_name, new_name))
    if not out["matches"]:
        out["overall"] = "no matches yet"
    elif v.get("goals") == f"{old_name} better" or o > n:   # win/draw/loss and goals come first
        out["overall"] = f"{old_name} better"
    elif n > o:
        out["overall"] = f"{new_name} better"
    else:
        out["overall"] = "too early"
    return out


def table(R):
    def cell(x, digits):
        return f"{x['gain']:+.{digits}f} (z {x['z']}, n {x['n']})" if x else "-"
    L = [f"{R['matches']} scored matches. **Overall: {R['overall']}.**", "",
         f"| Stat | Verdict | Miss: {R['new']} gain (z, n) | Win/draw/loss gain (z, n) | Lines gain (z, n) | 80% take came true: {R['old']} / {R['new']} |",
         "|---|---|---|---|---|---|"]
    for st, r in R["stats"].items():
        L.append(f"| {st} | {r['verdict']} | {cell(r.get('miss'), 3)} | {cell(r.get('1x2'), 4)} | {cell(r.get('lines'), 4)} | "
                 f"{r.get('take_old', '-')} / {r.get('take_new', '-')} |")
    return "\n".join(L)


def markdown(R):
    return "\n".join([
        f"# Model comparison on real matches, {R['made_at']}", "",
        f"A verdict needs {MIN_N}+ matches where the two differ and |z| >= {MIN_Z:g}; goals are judged on win/draw/loss, the rest on the miss.", "",
        "## Model 4 (live since 29 Dec 2026) vs model 3 (hidden)", "", table(R["live"]), "",
        "## Shots: the new model on trial (hidden) vs the live recipe", "", table(R["trial"]), "",
        "## Closed: model 3 vs model 2 (17 Nov to 29 Dec 2026)", "", table(R["closed"]), ""])


def load(season):
    out = []
    for f in glob.glob(os.path.join(ROOT, "data", "predictions", season, "*", "*.json")):
        try:
            d = json.load(open(f))
        except (OSError, ValueError):
            continue
        if d.get("result") and isinstance(d.get("prediction"), dict) and "stats" in d["prediction"]:
            out.append(d)
    return out


def report(preds):
    return {"live": compare(preds, shadow_of("model 3"), live_of, "model 3", "model 4"),
            "trial": compare(preds, live_of, trial_of, "live recipe", "new shots", ["shots"]),
            "closed": compare(preds, shadow_of(None), live_of, "model 2", "model 3")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--season", default=None)
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "learning"))
    a = ap.parse_args()
    season = a.season or sorted(os.listdir(os.path.join(ROOT, "data", "predictions")))[-1]
    R = {**report(load(season)), "made_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}
    os.makedirs(a.out, exist_ok=True)
    json.dump(R, open(os.path.join(a.out, "model_compare.json"), "w"), indent=1)
    md = markdown(R)
    open(os.path.join(a.out, "model_compare.md"), "w").write(md)
    print(md)


if __name__ == "__main__":
    main()
