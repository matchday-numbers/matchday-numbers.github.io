"""Final-whistle watcher (owner, 10 Dec 2026): scores each match minutes after it ends instead of waiting hours
for GitHub's 3-hourly timer (it fired 2-4 of its 8 daily slots, up to 2.5 h late, in Dec 2026).

Runs in GitHub Actions only (.github/workflows/watch.yml). It reads the estimates on file, waits until about
1h50 after each unscored kick-off, then checks ESPN's public scoreboard (the feed the data run already uses) every
5 minutes; when one of our matches is final it starts the data run (update.yml), which scores it and republishes,
and once more 3 h after kick-off so the box score is fetched again when ESPN's numbers have settled.
No Claude usage, no research: scoring only needs the numbers.

  python tools/watch_finals.py --start   from update.yml: start a watcher if matches are due and none is active
  python tools/watch_finals.py --check   dry run: what it would watch, ESPN status of recent matches
  python tools/watch_finals.py --watch   the watcher itself (watch.yml); hands over to a fresh one before GitHub's
                                         6 h job limit if matches are still to come
"""
from __future__ import annotations

import glob
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

REPO = os.environ.get("GITHUB_REPOSITORY", "matchday-numbers/matchday-numbers.github.io")
FIRST_CHECK = timedelta(minutes=110)  # 90 + half-time + stoppage: no match is over before this
GIVE_UP = timedelta(hours=5)          # postponed/abandoned or lost: the regular runs pick it up
AHEAD = timedelta(hours=16)           # start a watcher when an unscored match kicks off within this
POLL = 300                            # seconds between ESPN checks once a match is due
RUN_FOR = timedelta(minutes=330)      # then hand over to a fresh watcher (job limit 6 h)
SETTLE_RUN = timedelta(hours=3, minutes=5)  # second data run after kick-off: box scores fetched again, settled


def parse_ko(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def load_estimates(root=ROOT):
    out = []
    for path in glob.glob(os.path.join(root, "data", "predictions", "*", "*", "*.json")):
        try:
            with open(path) as f:
                p = json.load(f)
            out.append({"id": str(p["id"]), "league": p["league"], "kickoff": p["kickoff"],
                        "scored": bool(p.get("result"))})
        except Exception:  # noqa: BLE001 - a bad file must not stop the watcher
            continue
    return out


def unscored(estimates, now):
    """Estimates still to be scored: kicked off less than GIVE_UP ago or kicking off within AHEAD."""
    return [e for e in estimates if not e["scored"]
            and now - GIVE_UP <= parse_ko(e["kickoff"]) <= now + AHEAD]


def due(estimates, now):
    """Unscored matches that could be over by now."""
    return [e for e in unscored(estimates, now) if parse_ko(e["kickoff"]) + FIRST_CHECK <= now]


def next_due(estimates, now):
    later = [parse_ko(e["kickoff"]) + FIRST_CHECK for e in unscored(estimates, now)
             if parse_ko(e["kickoff"]) + FIRST_CHECK > now]
    return min(later) if later else None


def espn_states(matches):
    """{espn id: (state, completed)} from one scoreboard call per league and kick-off date (and the day before:
    ESPN's dates follow US time)."""
    from pipeline import sources
    want = {m["id"] for m in matches}
    out = {}
    asked = set()
    for m in matches:
        ko = parse_ko(m["kickoff"])
        for day in (ko, ko - timedelta(days=1)):
            key = (m["league"], day.strftime("%Y%m%d"))
            if m["id"] in out or key in asked:
                continue
            asked.add(key)
            for e in sources.espn_scoreboard(*key) or []:
                if e["espn_id"] in want:
                    out[e["espn_id"]] = (e.get("status"), e.get("completed"))
    return out


def gh(*args):
    r = subprocess.run(["gh", *args, "-R", REPO], capture_output=True, text=True, timeout=60)
    if r.returncode:
        print("gh", " ".join(args), "failed:", r.stderr.strip())
    return r


def watcher_active():
    r = gh("run", "list", "-w", "watch.yml", "-L", "10", "--json", "status,databaseId")
    if r.returncode:
        return True  # can't tell: don't start a second one
    me = os.environ.get("GITHUB_RUN_ID")
    return any(x["status"] in ("queued", "in_progress", "waiting", "pending") and str(x["databaseId"]) != me
               for x in json.loads(r.stdout or "[]"))


def start():
    now = datetime.now(timezone.utc)
    todo = unscored(load_estimates(), now)
    if not todo:
        print("watcher: no unscored match within", AHEAD)
        return
    if watcher_active():
        print("watcher: one is already running or queued")
        return
    gh("workflow", "run", "watch.yml", "--ref", "main")
    print(f"watcher: started for {len(todo)} unscored match(es)")


def watch():
    began = datetime.now(timezone.utc)
    estimates = load_estimates()
    sent = set()   # matches we already started a data run for
    dead = set()   # postponed / abandoned
    settle = {}    # match id -> when to run again so its box score is fetched once settled (run.py SUMMARY_SETTLE)
    while True:
        now = datetime.now(timezone.utc)
        left = [e for e in unscored(estimates, now) if e["id"] not in sent | dead]
        if not left and not settle:
            print(now.isoformat(), "watcher: nothing left to watch")
            return
        if now - began >= RUN_FOR:
            print(now.isoformat(), f"watcher: handing over ({len(left)} match(es) to come)")
            if left:
                gh("workflow", "run", "watch.yml", "--ref", "main")
            return
        run_now = False
        ready = [e for e in due(estimates, now) if e["id"] not in sent | dead]
        if ready:
            states = espn_states(ready)
            final = [e for e in ready if (states.get(e["id"]) or (None, False))[1]]
            dead |= {e["id"] for e in ready if (states.get(e["id"]) or ("", False)) == ("post", False)}
            if final:
                print(now.isoformat(), "final:", ", ".join(f"{e['league']} {e['id']}" for e in final))
                sent |= {e["id"] for e in final}
                settle.update({e["id"]: parse_ko(e["kickoff"]) + SETTLE_RUN for e in final})
                run_now = True
        settled = [k for k, t in settle.items() if t <= now]
        if settled:
            print(now.isoformat(), "box scores settled:", ", ".join(settled))
            for k in settled:
                del settle[k]
            run_now = True
        if run_now:
            print(now.isoformat(), "-> starting the data run")
            gh("workflow", "run", "update.yml", "--ref", "main")
        wake = [t for t in [next_due(estimates, now), *settle.values()] if t]
        if ready or not wake:
            wait = POLL
        else:
            wait = max(30, min((min(wake) - now).total_seconds(), (began + RUN_FOR - now).total_seconds()))
            print(now.isoformat(), "watcher: next check", min(wake).isoformat())
        time.sleep(wait)


def check():
    """Dry run (tool.yml): what the watcher sees now, and ESPN's status for matches of the last 30 h."""
    now = datetime.now(timezone.utc)
    est = load_estimates()
    print("unscored within window:", len(unscored(est, now)), "| due now:", len(due(est, now)),
          "| next due:", next_due(est, now))
    recent = [e for e in est if now - timedelta(hours=30) <= parse_ko(e["kickoff"]) <= now][:8]
    states = espn_states(recent)
    for e in recent:
        print(e["league"], e["id"], e["kickoff"], "scored" if e["scored"] else "unscored", "ESPN:", states.get(e["id"]))


if __name__ == "__main__":
    if "--check" in sys.argv:
        check()
    elif "--start" in sys.argv:
        start()
    elif "--watch" in sys.argv:
        watch()
    else:
        print(__doc__)
