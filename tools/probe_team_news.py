"""Runs in GitHub Actions (tool workflow): what can ESPN's public JSON (already a source) give in place of FotMob,
which since 1-2 Dec 2026 rejects requests without a signed browser token?  Looks for referees (gameInfo.officials)
and injuries / unavailable players (summary keys, team roster, team injuries endpoints) for upcoming and just-finished
matches in every competition.  Read-only; writes probe/team_news.json.  Usage: python tools/probe_team_news.py
"""
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pipeline.sources import ESPN, LEAGUES, UA  # noqa: E402

OUT = "probe"
os.makedirs(OUT, exist_ok=True)
CORE = "https://sports.core.api.espn.com/v2/sports/soccer/leagues"


def get(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, None
    except Exception as e:  # noqa: BLE001
        return type(e).__name__, None


def find_keys(obj, words, path="", out=None, depth=0):
    """Paths of keys containing any of the words (injur, officia, referee, suspen, status, unavail)."""
    out = [] if out is None else out
    if depth > 7 or len(out) > 40:
        return out
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{path}.{k}"
            if any(w in k.lower() for w in words):
                out.append((p, json.dumps(v)[:400]))
            find_keys(v, words, p, out, depth + 1)
    elif isinstance(obj, list):
        for i, v in enumerate(obj[:3]):
            find_keys(v, words, f"{path}[{i}]", out, depth + 1)
    return out


now = datetime.now(timezone.utc)
report = {}
for lg, cfg in LEAGUES.items():
    slug = cfg["espn"]
    try:
        ev = json.load(open(f"data/state/2627/espn_events_{lg}.json"))
    except (OSError, ValueError):
        continue
    up = sorted([e for e in ev.values() if not e.get("completed") and e["kickoff"] > now.isoformat()[:16]],
                key=lambda e: e["kickoff"])[:2]
    done = sorted([e for e in ev.values() if e.get("completed")], key=lambda e: e["kickoff"])[-1:]
    rows = []
    for e, kind in [(x, "upcoming") for x in up] + [(x, "finished") for x in done]:
        code, s = get(f"{ESPN}/{slug}/summary?event={e['espn_id']}")
        row = {"kind": kind, "event": e["espn_id"], "kickoff": e["kickoff"], "match": f"{e['home']['name']} v {e['away']['name']}",
               "status": code}
        if s:
            row["top_keys"] = sorted(s)
            row["officials"] = (s.get("gameInfo") or {}).get("officials")
            row["hits"] = find_keys(s, ("injur", "officia", "referee", "suspen", "unavail", "absen"))
        rows.append(row)
    team = (up or done)[0]["home"]["espn_id"] if (up or done) else None
    tm = {}
    if team:
        for name, url in (("site_injuries", f"{ESPN}/{slug}/teams/{team}/injuries"),
                          ("core_injuries", f"{CORE}/{slug}/teams/{team}/injuries"),
                          ("site_roster", f"{ESPN}/{slug}/teams/{team}/roster"),
                          ("site_team", f"{ESPN}/{slug}/teams/{team}")):
            code, d = get(url)
            tm[name] = {"status": code, "keys": sorted(d)[:30] if isinstance(d, dict) else None,
                        "hits": find_keys(d, ("injur", "suspen", "status", "unavail"))[:12] if d else None}
    report[lg] = {"matches": rows, "team": team, "team_endpoints": tm}
    print(lg, [(r["kind"], r["status"], bool(r.get("officials")), len(r.get("hits") or [])) for r in rows],
          {k: v["status"] for k, v in tm.items()}, flush=True)

# Whole squads: does ESPN mark any player injured / suspended?  (Big clubs, which always have someone out.)
squads = {}
for lg, tid in (("premier-league", "363"), ("premier-league", "382"), ("la-liga", "83"), ("la-liga", "86"),
                ("serie-a", "110"), ("bundesliga", "132"), ("ligue-1", "160"), ("champions-league", "86")):
    code, d = get(f"{ESPN}/{LEAGUES[lg]['espn']}/teams/{tid}/roster")
    ath = (d or {}).get("athletes") or []
    flagged = [{"name": a.get("displayName"), "status": (a.get("status") or {}).get("name"), "injuries": a.get("injuries")}
               for a in ath if a.get("injuries") or (a.get("status") or {}).get("type") not in (None, "active")]
    code2, inj = get(f"{CORE}/{LEAGUES[lg]['espn']}/teams/{tid}/injuries")
    squads[f"{lg}/{tid}"] = {"status": code, "players": len(ath), "flagged": flagged[:10],
                             "core_injuries_count": (inj or {}).get("count")}
    print("squad", lg, tid, len(ath), len(flagged), (inj or {}).get("count"), flush=True)
report["_squads"] = squads
json.dump(report, open(f"{OUT}/team_news.json", "w"), indent=1)
print("done")
