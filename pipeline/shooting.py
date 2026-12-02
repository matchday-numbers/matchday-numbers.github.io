"""Player shooting: season totals and recent form from ESPN's per-player shots (owner, 2 Dec 2026, option A).

Past numbers only, no estimate and no "our take": how many shots and shots on target a player had, and in how many
of his recent starts he reached 1+, 2+ or 3+ shots and 1+ or 2+ on target. ESPN is the only source for player
shots (football-data.co.uk has team totals only), so every match also gets a check that its players' shots add up
to ESPN's team total.

Players are keyed by ESPN athlete id (names change spelling between competitions). Recent form uses every game
we cover for the team (its league and the European competitions), and only games the player STARTED: a five-minute
cameo with no shot says nothing about his shooting.
"""
from __future__ import annotations

import unicodedata
from collections import defaultdict

RECENT = 10           # starts behind the recent-form rates
REGULAR_WINDOW = 8    # team games looked at to decide who is a regular starter
REGULAR_STARTS = 3    # starts in that window to count as a regular
MIN_SAMPLE = 3        # starts needed before a player's rates are shown
SHOWN = 6             # players per team on a match page
SEASON_MIN = 270      # minutes before a player enters a league's shooters list
THRESHOLDS = (("shots", 1), ("shots", 2), ("shots", 3), ("sot", 1), ("sot", 2))


def _norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return " ".join(s.replace("-", " ").replace(".", " ").split())


def _pos(abbr):
    a = (abbr or "").upper()
    if not a or a == "SUB":
        return None
    if a == "G" or a.startswith("GK"):
        return "G"
    if a.startswith(("CD", "CB", "LB", "RB", "SW", "D", "LWB", "RWB")):
        return "D"
    if a.startswith(("F", "CF", "ST", "LW", "RW")):
        return "F"
    return "M" if "M" in a else None


def team_games(events, summaries):
    """{team espn id: [game, ...] oldest first} over every covered competition.
    game = {"event", "kickoff", "comp", "opp", "venue", "players": [lineup rows with shots/sot]}.
    Only matches whose summary carries player shots (summaries parsed since 2 Dec 2026)."""
    out = defaultdict(list)
    for lg, evs in events.items():
        summ = summaries.get(lg) or {}
        for eid, e in evs.items():
            s = summ.get(eid)
            if not s or not e.get("completed"):
                continue
            for side, opp in (("home", "away"), ("away", "home")):
                tid = (e.get(side) or {}).get("espn_id")
                ps = ((s.get("lineups") or {}).get(side) or {}).get("players") or []
                if not tid or not ps or "shots" not in ps[0]:
                    continue
                out[tid].append({"event": eid, "kickoff": e["kickoff"], "comp": lg, "opp": (e.get(opp) or {}).get("espn_id"),
                                 "venue": "H" if side == "home" else "A", "players": ps,
                                 "team_shots": ((s.get("teams") or {}).get(side) or {}).get("shots"),
                                 "team_sot": ((s.get("teams") or {}).get(side) or {}).get("sot")})
    for g in out.values():
        g.sort(key=lambda x: x["kickoff"])
    return out


def _key(p):
    return p.get("id") or _norm(p.get("name"))


def recent_form(games, key, n=RECENT):
    """A player's last `n` starts for this team (newest first): totals, per-90 and how often he reached each level."""
    rows = []
    for g in reversed(games):
        p = next((x for x in g["players"] if _key(x) == key), None)
        if p and p.get("starter") and p.get("shots") is not None:
            rows.append({"kickoff": g["kickoff"], "comp": g["comp"], "opp": g["opp"], "venue": g["venue"],
                         "min": p.get("minutes") or 0, "shots": p["shots"], "sot": p.get("sot") or 0})
            if len(rows) == n:
                break
    if not rows:
        return None
    mins = sum(r["min"] for r in rows)
    shots, sot = sum(r["shots"] for r in rows), sum(r["sot"] for r in rows)
    return {"starts": len(rows), "minutes": mins, "shots": shots, "sot": sot,
            "shots_per90": round(90 * shots / mins, 2) if mins else None,
            "sot_per90": round(90 * sot / mins, 2) if mins else None,
            "freq": {f"{st}_{k}": sum(r[st] >= k for r in rows) for st, k in THRESHOLDS},
            "games": rows}


def _matches_name(name, names):
    k = _norm(name)
    for o in names:
        n = _norm(o)
        if n and (n == k or (len(n.split()) == 1 and n in k.split()) or (len(k.split()) == 1 and k in n.split())
                  or (n.split()[-1:] == k.split()[-1:] and n.split()[:1] == k.split()[:1])):
            return True
    return False


def match_form(games, out_names=(), doubtful_names=(), limit=SHOWN):
    """Shooting form of a team's regular starters before a match (newest form first, most shots per start first).
    Players listed out for the match are left off; doubtful ones are marked."""
    window = games[-REGULAR_WINDOW:]
    starts = defaultdict(int)
    info = {}
    for g in window:
        for p in g["players"]:
            if p.get("starter"):
                k = _key(p)
                starts[k] += 1
                info[k] = {"id": p.get("id"), "name": p["name"], "pos": _pos(p.get("pos")) or (info.get(k) or {}).get("pos")}
    last = window[-1]["players"] if window else []
    regular = {k for k, n in starts.items() if n >= REGULAR_STARTS} | {_key(p) for p in last if p.get("starter")}
    out = []
    for k in regular:
        meta = info.get(k)
        if not meta or meta["pos"] == "G" or _matches_name(meta["name"], out_names):
            continue
        f = recent_form(games, k)
        if not f or f["starts"] < MIN_SAMPLE:
            continue
        out.append({**meta, "doubtful": _matches_name(meta["name"], doubtful_names),
                    "starts_window": [starts[k], len(window)], **{x: f[x] for x in f if x != "games"},
                    "last": [[r["shots"], r["sot"]] for r in f["games"]]})
    out.sort(key=lambda p: (-(p["shots"] / p["starts"]), -p["sot"], p["name"]))
    return out[:limit]


def season_totals(games, comp=None):
    """{player key: totals} for one team's games (one competition, or all when comp is None)."""
    tot = {}
    for g in games:
        if comp and g["comp"] != comp:
            continue
        for p in g["players"]:
            if p.get("shots") is None:
                continue
            t = tot.setdefault(_key(p), {"id": p.get("id"), "name": p["name"], "pos": None, "apps": 0, "starts": 0,
                                         "minutes": 0, "shots": 0, "sot": 0, "goals": 0})
            if (p.get("minutes") or 0) > 0:
                t["apps"] += 1
            t["starts"] += int(bool(p.get("starter")))
            t["minutes"] += p.get("minutes") or 0
            t["shots"] += p["shots"]
            t["sot"] += p.get("sot") or 0
            t["goals"] += p.get("goals") or 0
            t["pos"] = _pos(p.get("pos")) or t["pos"]
    for t in tot.values():
        m = t["minutes"]
        t["shots_per90"] = round(90 * t["shots"] / m, 2) if m else None
        t["sot_per90"] = round(90 * t["sot"] / m, 2) if m else None
        t["accuracy"] = round(t["sot"] / t["shots"], 3) if t["shots"] else None
    return tot


def adds_up(lineups, teams):
    """{side: [players' shots, ESPN team shots, players' on target, ESPN team on target]} when they differ, else {}.
    Player shots have a single source; this is the check that is possible."""
    out = {}
    for side in ("home", "away"):
        ps = ((lineups or {}).get(side) or {}).get("players") or []
        if not ps or "shots" not in ps[0]:
            continue
        sh = sum(p.get("shots") or 0 for p in ps)
        so = sum(p.get("sot") or 0 for p in ps)
        t = (teams or {}).get(side) or {}
        ts, tso = t.get("shots"), t.get("sot")
        if (ts is not None and int(ts) != sh) or (tso is not None and int(tso) != so):
            out[side] = [sh, None if ts is None else int(ts), so, None if tso is None else int(tso)]
    return out
