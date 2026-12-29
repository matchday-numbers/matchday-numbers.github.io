"""What every stat of a subjective view needs before kick-off, and which of it a view is missing (owner, 6 Dec 2026).

On 6 Dec 2026 Atlético-Betis kicked off without its referee (Cordero Vega, named on 5 Dec) because the research missed
him and nothing checked. The owner asked that this can't happen again, for every stat, not only the referee:

  input      needed from   counts for (stats)                              ok when
  home/away  48 h          goals, shots, shots on target, corners, cards   team_news.<side> is an object (null = unknown)
  referee    48 h          cards                                           team_news.referee has a name
  lineups    48 h, SOFT    goals, shots, shots on target, corners, cards   inputs.lineups: who seems to play (probable XI)

Line-ups are soft (owner, 6 Dec 2026: "don't care too much about line-ups because they are discovered only one hour
before each game, but maybe you can investigate on who seems to play"): research the probable XIs from 48 h, but a
missing one is never a gap (no rejection, no re-run, no alert); `soft_missing` only lists it.

A gap is allowed only with `inputs.<input>.searched` saying what was searched (checked by analyst_merge.py), and it
stays a gap: analyst_briefs.py makes the view due again at every run, the coverage line counts it, and
`python tools/view_inputs.py --alert` lists matches about to kick off with gaps (the run then notifies the owner): those
within ALERT_HOURS, and further when the next run would come too late for them (owner, 29 Dec 2026: the 20:30 kick-offs
were 3.3 h away, so nobody was told that three of them had no referee): from 10:00 to 16:59 Madrid (the 10:07 run) every
kick-off up to 17:45, from 17:00 to 19:59 (the 17:07 run) every match left that day.
`python tools/view_inputs.py --history 7` counts the matches that kicked off with gaps (weekly review).

  python tools/view_inputs.py [--within H]     gaps of posted matches kicking off within H hours (default 72)
  python tools/view_inputs.py --alert [H]      same, exit 1 when any (for the end-of-run alert; without H: alert_hours)
  python tools/view_inputs.py --history DAYS   matches that kicked off in the last DAYS without referee / team news
"""
import argparse
import glob
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATS = ["goals", "corners", "cards", "shots", "shots_on_target"]
NEEDED_FROM = {"home": 48, "away": 48, "referee": 48}  # hard inputs: hours before kick-off (team news 96 -> 48 on 8 Dec 2026: views at 72-48 h are light, no research)
SOFT_FROM = {"lineups": 48}  # researched, never a gap (owner, 6 Dec 2026)
COUNTS_FOR = {"home": STATS, "away": STATS, "referee": ["cards"], "lineups": STATS}
ALERT_HOURS = 3            # the end-of-run alert covers kick-offs this close...
DAY_RUN = (10, 17)         # ...from 10:00 to 16:59 Madrid (the 10:07 run) every kick-off up to DAY_UNTIL, which the
DAY_UNTIL = (17, 45)       # 17:07 run may not fix in time...
EVENING_RUN = (17, 20)     # ...and from 17:00 to 19:59 (the 17:07 run) every kick-off left that day
MADRID = ZoneInfo("Europe/Madrid")
LINEUP_OK = ("confirmed", "expected", "probable")


def ts(s):
    t = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)  # a time written without its zone counts as UTC


def present(view, name):
    """True when the view carries this input."""
    tn = (view or {}).get("team_news") or {}
    if name in ("home", "away"):
        return isinstance(tn.get(name), dict)
    if name == "referee":
        return isinstance(tn.get("referee"), dict) and bool((tn["referee"].get("name") or "").strip())
    lu = ((view or {}).get("inputs") or {}).get("lineups") or {}
    return lu.get("status") in LINEUP_OK and str(lu.get("source") or "").startswith("http")


def gaps(view, hours):
    """Inputs this view should have at `hours` before kick-off but does not."""
    return [n for n, h in NEEDED_FROM.items() if hours <= h and not present(view, n)]


def soft_missing(view, hours):
    """Soft inputs (probable line-ups) not in the view yet: shown, never enforced."""
    return [n for n, h in SOFT_FROM.items() if hours <= h and not present(view, n)]


def unexplained(view, hours):
    """Gaps without `inputs.<name>.searched` (what was searched and why nothing was found): a view with these is
    rejected by analyst_merge.py --check."""
    inp = (view or {}).get("inputs") or {}
    return [n for n in gaps(view, hours)
            if not (isinstance(inp.get(n), dict) and len(str(inp[n].get("searched") or "").strip()) >= 20)]


def alert_hours(now):
    """How many hours ahead the end-of-run alert looks at this moment."""
    m = now.astimezone(MADRID)
    if DAY_RUN[0] <= m.hour < DAY_RUN[1]:
        until = m.replace(hour=DAY_UNTIL[0], minute=DAY_UNTIL[1], second=0, microsecond=0)
        return max(ALERT_HOURS, (until - m).total_seconds() / 3600)
    if EVENING_RUN[0] <= m.hour < EVENING_RUN[1]:
        midnight = (m + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        return (midnight - m).total_seconds() / 3600
    return ALERT_HOURS


def stats_hit(names):
    return sorted({s for n in names for s in COUNTS_FOR[n]}, key=STATS.index)


def posted():
    meta = json.load(open(os.path.join(ROOT, "site", "data", "meta.json")))
    out = {}
    for lg in meta["leagues"]:
        try:
            L = json.load(open(os.path.join(ROOT, "site", "data", f"league-{lg['key']}.json")))
        except (OSError, ValueError):
            continue
        for u in L.get("upcoming", []):
            if u.get("prediction"):
                out[u["id"]] = (u["kickoff"], f"{u['home']['name']} v {u['away']['name']}", lg["name"])
    return out


def report(within, now=None):
    now = now or datetime.now(timezone.utc)
    views = json.load(open(os.path.join(ROOT, "data", "overrides", "analyst.json"))).get("matches", {})
    rows = []
    for mid, (ko, name, comp) in posted().items():
        h = (ts(ko) - now).total_seconds() / 3600
        if 0 < h <= within:
            g = gaps(views.get(mid), h) if mid in views else ["view"]
            if g:
                rows.append((h, mid, name, comp, g))
    return sorted(rows)


def history(days):
    now = datetime.now(timezone.utc)
    n = no_ref = no_news = 0
    rows = []
    for f in glob.glob(os.path.join(ROOT, "data", "predictions", "*", "*", "*.json")):
        try:
            p = json.load(open(f))
            ko = ts(p["kickoff"])
        except (OSError, ValueError, KeyError):
            continue
        if not (now - timedelta(days=days) <= ko <= now):
            continue
        n += 1
        miss = []
        if not p.get("referee"):
            no_ref += 1
            miss.append("referee")
        if not p.get("team_news"):
            no_news += 1
            miss.append("team news")
        if miss:
            rows.append(f"{p['kickoff'][:16]} {p.get('league')} {p['id']}: no {', no '.join(miss)}")
    return n, no_ref, no_news, sorted(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--within", type=float, default=72)
    ap.add_argument("--alert", type=float, nargs="?", const=-1)  # no number: alert_hours
    ap.add_argument("--history", type=int)
    a = ap.parse_args()
    if a.history:
        n, r, t, rows = history(a.history)
        print(f"last {a.history} days: {n} matches kicked off; {r} without a referee, {t} without team news")
        for x in rows:
            print("  " + x)
        return
    now = datetime.now(timezone.utc)
    within = a.within if a.alert is None else alert_hours(now) if a.alert < 0 else a.alert
    rows = report(within, now)
    for h, mid, name, comp, g in rows:
        hit = stats_hit([x for x in g if x != "view"]) if g != ["view"] else STATS
        print(f"{h:5.1f} h  {comp}: {name} ({mid}) missing {', '.join(g)} -> affects {', '.join(hit)}")
    print(f"{len(rows)} matches kicking off within {within:.3g} h with missing inputs")
    if a.alert is not None and rows:
        sys.exit(1)


if __name__ == "__main__":
    main()
