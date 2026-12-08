"""Old research vs new research: did the 8 Dec 2026 usage cut (tools/analyst_rules.md "Views follow the news, in
stages") cost accuracy?

  python tools/compare_view_periods.py [--cutoff 2026-12-08T15:30:00Z] [--since 2026-12-02T00:00:00Z] [--json OUT]

Every scored estimate kicking off since --since is put in a group by the subjective view frozen with it at kick-off:
  old   view written before --cutoff (research every refresh: tiers 6:3,24:6,48:12,96:24, inputs retried every run)
  new   view written at or after --cutoff (stages light / full / final / gaps, research budgets)
  none  no view at kick-off
--since defaults to 2 Dec 2026, when team news and referees moved into the views, so both groups work the same way.

Per group it reports (higher is better unless it says otherwise):
  calls       "Our calls": highlighted take lines that came true, vs the chance they were given
  take_gain   per stat: |actual - numbers| - |actual - our take|, over views with a size (> 0: the view helped)
  brier_gain  per stat: numbers' line Brier - take's line Brier, over all lines of sized views (> 0: the view helped)
  lean_right  share of leans (higher / lower) that went the right way vs the numbers
  inputs      share of matches that kicked off with team news for both sides and a named referee
  depth       sources per view, share of stats left at "same, 0"
Each gain carries its z (mean / standard error); with a few days of matches most differences will be noise.
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
from collections import defaultdict
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATS = ["goals", "corners", "cards", "shots", "shots_on_target"]


def ts(s):
    return datetime.fromisoformat(str(s).replace("Z", "+00:00"))


def mz(xs):
    n = len(xs)
    if n < 2:
        return (xs[0] if xs else 0.0), 0.0, n
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    return m, (m / (sd / math.sqrt(n)) if sd else 0.0), n


def load(season, since):
    out = []
    for f in glob.glob(os.path.join(ROOT, "data", "predictions", season, "*", "*.json")):
        try:
            d = json.load(open(f))
        except (OSError, ValueError):
            continue
        if d.get("result") and isinstance(d.get("prediction"), dict) and d.get("kickoff") and ts(d["kickoff"]) >= since:
            out.append(d)
    return out


def group_of(d, cutoff):
    v = d["prediction"].get("analyst_view")
    if not isinstance(v, dict) or not v.get("written_at"):
        return "none"
    return "new" if ts(v["written_at"]) >= cutoff else "old"


def summarise(ds):
    S = {"matches": len(ds)}
    hits = n = 0
    given = 0.0
    for d in ds:
        rc = d.get("result_calls") or {}
        for c in (rc.get("stats") or {}).values():
            if isinstance(c, dict) and isinstance(c.get("hit"), bool):
                hits += c["hit"]
                n += 1
                given += c.get("p") or 0
    S["calls"] = {"hits": hits, "n": n, "hit_rate": round(hits / n, 3) if n else None,
                  "given": round(given / n, 3) if n else None}
    tg, bg, lean = defaultdict(list), defaultdict(list), defaultdict(lambda: [0, 0])
    same0 = stats_n = src = full_inputs = with_view = 0
    for d in ds:
        P, res, rt = d["prediction"], d["result"], d.get("result_take") or {}
        v = P.get("analyst_view") if isinstance(P.get("analyst_view"), dict) else None
        if v:
            with_view += 1
            src += len(v.get("sources") or [])
        if d.get("team_news") and d.get("referee"):  # the estimate frozen at kick-off counted team news and a referee
            full_inputs += 1
        for st in STATS:
            r, s = res.get(st), P["stats"].get(st)
            if not r or not s or r.get("excluded") or r.get("actual_total") is None:
                continue
            a, e = r["actual_total"], s["total"]
            vs = (v or {}).get(st) if v else None
            if isinstance(vs, dict):
                stats_n += 1
                if vs.get("lean") == "same" or not vs.get("adjust_pct"):
                    same0 += 1
                if vs.get("lean") in ("higher", "lower") and a != e:
                    lean[st][0] += (a > e) == (vs["lean"] == "higher")
                    lean[st][1] += 1
            tk = (P.get("take") or {}).get(st) or {}
            if tk.get("total") is not None and tk.get("adjust_pct"):
                tg[st].append(abs(a - e) - abs(a - tk["total"]))
                for line, x in (r.get("lines") or {}).items():
                    y = ((rt.get(st) or {}).get("lines") or {}).get(line)
                    if isinstance(x, dict) and isinstance(y, dict) and x.get("brier") is not None and y.get("brier") is not None:
                        bg[st].append(x["brier"] - y["brier"])
    S["with_view"] = with_view
    S["take_gain"] = {st: dict(zip(("mean", "z", "n"), (round(m, 3), round(z, 2), k))) for st, (m, z, k) in
                      ((st, mz(xs)) for st, xs in tg.items())}
    allg = [x for xs in tg.values() for x in xs]
    m, z, k = mz(allg)
    S["take_gain"]["all"] = {"mean": round(m, 3), "z": round(z, 2), "n": k}
    S["brier_gain"] = {st: dict(zip(("mean", "z", "n"), (round(m, 4), round(z, 2), k))) for st, (m, z, k) in
                       ((st, mz(xs)) for st, xs in bg.items())}
    allb = [x for xs in bg.values() for x in xs]
    m, z, k = mz(allb)
    S["brier_gain"]["all"] = {"mean": round(m, 4), "z": round(z, 2), "n": k}
    S["lean_right"] = {st: {"right": h, "n": k, "rate": round(h / k, 3) if k else None} for st, (h, k) in lean.items()}
    h = sum(x[0] for x in lean.values())
    k = sum(x[1] for x in lean.values())
    S["lean_right"]["all"] = {"right": h, "n": k, "rate": round(h / k, 3) if k else None}
    S["inputs_complete"] = round(full_inputs / len(ds), 3) if ds else None
    S["sources_per_view"] = round(src / with_view, 2) if with_view else None
    S["same0_share"] = round(same0 / stats_n, 3) if stats_n else None
    return S


def diff_z(a, b):
    """z of the difference of two independent means given (mean, z, n) dicts."""
    if not a or not b or not a.get("n") or not b.get("n") or not a.get("z") or not b.get("z"):
        return None
    se_a, se_b = abs(a["mean"] / a["z"]), abs(b["mean"] / b["z"])
    se = math.sqrt(se_a ** 2 + se_b ** 2)
    return round((b["mean"] - a["mean"]) / se, 2) if se else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cutoff", default="2026-12-08T15:30:00Z")
    ap.add_argument("--since", default="2026-12-02T00:00:00Z")
    ap.add_argument("--season", default=None)
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    season = a.season or json.load(open(os.path.join(ROOT, "site", "data", "meta.json"))).get("season")
    cutoff, since = ts(a.cutoff), ts(a.since)
    groups = defaultdict(list)
    for d in load(season, since):
        groups[group_of(d, cutoff)].append(d)
    R = {"cutoff": a.cutoff, "since": a.since, "groups": {g: summarise(ds) for g, ds in groups.items()}}
    old, new = R["groups"].get("old"), R["groups"].get("new")
    if old and new:
        R["difference_z"] = {"take_gain": diff_z(old["take_gain"]["all"], new["take_gain"]["all"]),
                             "brier_gain": diff_z(old["brier_gain"]["all"], new["brier_gain"]["all"])}
    if a.json:
        with open(a.json, "w") as f:
            json.dump(R, f, indent=1)
    for g in ("old", "new", "none"):
        S = R["groups"].get(g)
        if not S:
            print(f"{g}: no scored matches")
            continue
        c = S["calls"]
        print(f"{g}: {S['matches']} matches ({S['with_view']} with a view)")
        if c["n"]:
            print(f"  calls: {c['hits']} of {c['n']} came true ({c['hit_rate']:.0%}; chance given {c['given']:.0%})")
        tgall, bgall, lr = S["take_gain"]["all"], S["brier_gain"]["all"], S["lean_right"]["all"]
        print(f"  take vs numbers: {tgall['mean']:+.3f} per sized stat (z {tgall['z']}, n {tgall['n']}); "
              f"line Brier {bgall['mean']:+.4f} (z {bgall['z']}, n {bgall['n']}); leans right {lr['right']} of {lr['n']}")
        print(f"  inputs complete at kick-off: {S['inputs_complete']}; sources per view: {S['sources_per_view']}; "
              f"stats at same/0: {S['same0_share']}")
    if "difference_z" in R:
        print(f"new minus old, z: take {R['difference_z']['take_gain']}, Brier {R['difference_z']['brier_gain']} "
              "(|z| < 2: no clear difference)")


if __name__ == "__main__":
    main()
