"""Tells the owner when something is broken: one open GitHub issue per kind of problem, which GitHub emails to them.

  python tools/alarm.py raise KIND "what happened"    opens the issue (once; at most one reminder a day after that)
  python tools/alarm.py clear KIND [KIND ...]         says it works again and closes it
  python tools/alarm.py health                        looks at the live site (health.yml, several times a day)

Kinds: update (a data run failed), tests (new code failed its tests), health (the live site is old or unreachable).
Needs GH_TOKEN with issues: write (and actions: write for health, which also starts an overdue update by itself).
"""
import json
import os
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone

REPO = os.environ.get("GITHUB_REPOSITORY", "matchday-numbers/matchday-numbers.github.io")
OWNER = "lucasfrancofedez08-cmd"  # the GitHub account the alarm goes to
SITE = "https://matchday-numbers.github.io"
TITLE = {"update": "Alarm: the last data update failed", "tests": "Alarm: new code failed its tests",
         "health": "Alarm: the live site has a problem", "test": "Test alarm, nothing is wrong"}
OVERDUE_HOURS = 8     # start an update ourselves: GitHub's timer skips many of its slots
OLD_HOURS = 16        # the longest gap in a normal month was 13.5 h
LATE_RESULTS = 3      # matches that ended a while ago and still have no result
BIG_REPO_MB = 800     # GitHub asks repos to stay under 1 GB


def gh(*args):
    return subprocess.run(["gh", *args, "-R", REPO], check=True, capture_output=True, text=True).stdout.strip()


def open_issue(kind):
    rows = json.loads(gh("issue", "list", "--state", "open", "--limit", "50", "--json", "number,title,updatedAt"))
    return next((r for r in rows if r["title"] == TITLE[kind]), None)


def run_link():
    return f"\n\nRun: https://github.com/{REPO}/actions/runs/{os.environ['GITHUB_RUN_ID']}" if os.environ.get("GITHUB_RUN_ID") else ""


def raise_alarm(kind, text):
    was = open_issue(kind)
    if not was:
        print(gh("issue", "create", "--title", TITLE[kind],
                 "--body", f"@{OWNER} {text}{run_link()}\n\nThis issue closes by itself once it works again."))
    elif datetime.now(timezone.utc) - datetime.fromisoformat(was["updatedAt"].replace("Z", "+00:00")) > timedelta(hours=24):
        gh("issue", "comment", str(was["number"]), "--body", f"@{OWNER} Still not solved. {text}{run_link()}")
        print(f"reminded on #{was['number']}")
    else:
        print(f"already open: #{was['number']}")


def clear(kinds):
    for kind in kinds:
        was = open_issue(kind)
        if was:
            gh("issue", "close", str(was["number"]), "--comment", "It works again.")
            print(f"closed #{was['number']}")


def live_meta():
    for wait in (0, 20, 60):
        time.sleep(wait)
        try:
            req = urllib.request.Request(f"{SITE}/data/meta.json?t={int(time.time())}", headers={"User-Agent": "matchday-numbers-health"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read())
        except Exception as e:  # noqa: BLE001
            print(f"live site: {type(e).__name__}: {e}")
    return None


def problems(meta, now, repo_mb=None):
    """What is wrong with the live site, in words; empty when all is well."""
    if not meta or not meta.get("updated_at"):
        return ["The site can't be reached or its data can't be read."]
    out = []
    age = (now - datetime.fromisoformat(meta["updated_at"].replace("Z", "+00:00"))).total_seconds() / 3600
    if age > OLD_HOURS:
        out.append(f"The data on the site is {age:.0f} hours old; something is holding up the updates.")
    if meta.get("late_results", 0) >= LATE_RESULTS:
        out.append(f"{meta['late_results']} finished matches still have no result; a data source may be down.")
    if not meta.get("upcoming_count") and now.month not in (6, 7):
        out.append("The site has no upcoming matches.")
    if repo_mb and repo_mb > BIG_REPO_MB:
        out.append(f"The repo is {repo_mb:.0f} MB; GitHub asks repos to stay under 1 GB.")
    return out


def health():
    now, meta = datetime.now(timezone.utc), live_meta()
    try:
        repo_mb = json.loads(subprocess.run(["gh", "api", f"repos/{REPO}"], check=True, capture_output=True, text=True).stdout)["size"] / 1024
    except (subprocess.CalledProcessError, ValueError, KeyError):
        repo_mb = None
    age = (now - datetime.fromisoformat(meta["updated_at"].replace("Z", "+00:00"))).total_seconds() / 3600 if meta and meta.get("updated_at") else None
    print(f"data {'unreadable' if age is None else f'{age:.1f} h old'}, late results {(meta or {}).get('late_results')}, "
          f"upcoming {(meta or {}).get('upcoming_count')}, repo {repo_mb and round(repo_mb)} MB")
    if age is None or age > OVERDUE_HOURS:
        busy = [r for r in json.loads(gh("run", "list", "--workflow", "update.yml", "--limit", "5", "--json", "status")) if r["status"] != "completed"]
        if not busy:
            gh("workflow", "run", "update.yml", "--ref", "main")
            print("update overdue: started one")
    bad = problems(meta, now, repo_mb)
    if bad:
        raise_alarm("health", " ".join(bad))
    else:
        clear(["health"])


def main(argv):
    if argv[:1] == ["raise"] and len(argv) == 3 and argv[1] in TITLE:
        raise_alarm(argv[1], argv[2])
    elif argv[:1] == ["clear"] and argv[1:] and all(k in TITLE for k in argv[1:]):
        clear(argv[1:])
    elif argv == ["health"]:
        health()
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
