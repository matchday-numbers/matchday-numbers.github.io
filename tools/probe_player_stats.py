"""Runs in GitHub Actions (tool workflow): do our two public feeds give per-player shots and shots on target?

For every competition: a few recent ESPN summaries (this season) and one from 2024-25 (history for a backtest).
Checks which player stat names ESPN's rosters carry, how many players have shots fields, and whether the players'
shots / shots on target add up to the team box score. Also looks at FotMob's matchDetails player stats for a few
matches. Read-only; writes probe/player_stats.json. Usage: python tools/probe_player_stats.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pipeline.sources import ESPN, FOTMOB, LEAGUES, fetch, fotmob_day  # noqa: E402

OUT = "probe"
os.makedirs(OUT, exist_ok=True)
SHOT_KEYS = ("totalShots", "shotsOnTarget")


def team_box(s):
    out = {}
    side_of = {c["team"]["id"]: c["homeAway"] for c in s["header"]["competitions"][0]["competitors"]}
    for t in s.get("boxscore", {}).get("teams", []):
        vals = {x["name"]: x.get("displayValue") for x in t.get("statistics", [])}
        out[side_of.get(t["team"]["id"])] = {"shots": vals.get("totalShots"), "sot": vals.get("shotsOnTarget")}
    return out


def check_espn(slug, event_id):
    raw = fetch(f"{ESPN}/{slug}/summary?event={event_id}", "espn")
    if not raw:
        return {"event": event_id, "error": "no data"}
    s = json.loads(raw)
    res = {"event": event_id, "stat_names": set(), "players": 0, "with_shots": 0, "sides": {}}
    box = team_box(s)
    sample = None
    for r in s.get("rosters", []):
        side = r.get("homeAway")
        tot = {k: 0.0 for k in SHOT_KEYS}
        played = 0
        for p in r.get("roster", []):
            st = {x["name"]: x.get("value") for x in p.get("stats", [])}
            res["stat_names"].update(st)
            res["players"] += 1
            if any(k in st for k in SHOT_KEYS):
                res["with_shots"] += 1
            if p.get("starter") or p.get("subbedIn"):
                played += 1
            for k in SHOT_KEYS:
                try:
                    tot[k] += float(st.get(k) or 0)
                except (TypeError, ValueError):
                    pass
            if sample is None and float(st.get("totalShots") or 0) > 0:
                sample = {"name": p["athlete"]["displayName"], "stats": st}
        res["sides"][side] = {"players_played": played, "sum_player_shots": tot["totalShots"],
                              "sum_player_sot": tot["shotsOnTarget"], "team_box": box.get(side)}
    res["stat_names"] = sorted(res["stat_names"])
    res["sample_player"] = sample
    return res


def history_event(slug, day):
    raw = fetch(f"{ESPN}/{slug}/scoreboard?dates={day}", "espn")
    if not raw:
        return None
    ev = [e for e in json.loads(raw).get("events", []) if e.get("status", {}).get("type", {}).get("completed")]
    return ev[0]["id"] if ev else None


report = {"espn": {}, "fotmob": []}
for lg, cfg in LEAGUES.items():
    slug = cfg["espn"]
    rows = []
    try:
        summ = json.load(open(f"data/state/2627/espn_summaries_{lg}.json"))
        for eid in sorted(summ)[-3:]:
            rows.append(check_espn(slug, eid))
    except (OSError, ValueError) as e:
        rows.append({"error": f"state: {e}"})
    for day in ("20250301", "20250405", "20250226", "20250312"):  # league weekends / European midweeks, 2024-25
        eid = history_event(slug, day)
        if eid:
            r = check_espn(slug, eid)
            r["history"] = day
            rows.append(r)
            break
    report["espn"][lg] = rows
    print(lg, [(r.get("event"), r.get("with_shots"), r.get("players"),
                {k: (v["sum_player_shots"], (v["team_box"] or {}).get("shots")) for k, v in r.get("sides", {}).items()})
               for r in rows], flush=True)

# FotMob: player stats on the match page (same matchDetails feed we use for team news)
seen = set()
for day in ("20261129", "20261128", "20261125"):
    for m in fotmob_day(day) or []:
        if m["league"] in seen or len(report["fotmob"]) >= 5:
            continue
        seen.add(m["league"])
        raw = fetch(f"{FOTMOB}/matchDetails?matchId={m['fotmob_id']}", "fotmob")
        if not raw:
            report["fotmob"].append({"match": m, "error": "no data"})
            continue
        d = json.loads(raw)
        content = d.get("content") or {}
        ps = content.get("playerStats") or {}
        first = next(iter(ps.values()), None) if isinstance(ps, dict) else None
        report["fotmob"].append({"match": m, "content_keys": sorted(content), "player_stats_count": len(ps or {}),
                                 "sample": json.dumps(first)[:3000] if first else None})

json.dump(report, open(f"{OUT}/player_stats.json", "w"), indent=1, default=list)
print("done")
