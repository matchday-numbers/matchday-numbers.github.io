"""Runs inside the update workflow: records the health of recent workflow runs and of the live site in
data/state/actions_status.json, so the upkeep task can check them from the repo alone (its scheduled runs often
have no GitHub API tools and cannot web-fetch the site).

Run it before `python -m pipeline.run`: site/data/meta.json is then still the last committed (= last deployed) one,
so the live site's updated_at should match it if the previous publish worked.
Also the live-site check (health.yml) and the alarms still open (tools/alarm.py), since 29 Dec 2026.
Needs GITHUB_TOKEN (actions: read, issues: read) and GITHUB_REPOSITORY. Never fails the workflow.
"""
import json
import os
import urllib.request
from datetime import datetime, timezone

API = "https://api.github.com"
REPO = os.environ.get("GITHUB_REPOSITORY", "matchday-numbers/matchday-numbers.github.io")
SITE = "https://matchday-numbers.github.io"
OUT = "data/state/actions_status.json"


def get(url, auth=True):
    h = {"User-Agent": "matchday-numbers-upkeep", "Accept": "application/vnd.github+json"}
    if auth and os.environ.get("GITHUB_TOKEN"):
        h["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
        return json.loads(r.read())


def runs(workflow, n):
    out = []
    for r in get(f"{API}/repos/{REPO}/actions/workflows/{workflow}/runs?per_page={n}")["workflow_runs"]:
        row = {"id": r["id"], "event": r["event"], "status": r["status"], "conclusion": r["conclusion"],
               "created_at": r["created_at"], "title": (r.get("display_title") or "")[:80], "url": r["html_url"]}
        if r["status"] == "completed":
            try:
                jobs = get(f"{API}/repos/{REPO}/actions/runs/{r['id']}/jobs")["jobs"]
                row["jobs"] = {j["name"]: j["conclusion"] for j in jobs}
            except Exception as e:  # noqa: BLE001
                row["jobs_error"] = str(e)[:200]
        out.append(row)
    return out


def alarms():
    """Problems the owner has been emailed about and that are not solved yet: they close by themselves once fixed."""
    return [{"number": i["number"], "title": i["title"], "opened_at": i["created_at"], "url": i["html_url"]}
            for i in get(f"{API}/repos/{REPO}/issues?state=open&per_page=50")
            if i["title"].startswith("Alarm:") and "pull_request" not in i]


def main():
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    st = {"written_at": now, "note": "Written by the update workflow (tools/actions_status.py) before each run; "
                                     "the current run is not in the list."}
    for name, wf, n in (("update", "update.yml", 8), ("tests", "tests.yml", 4), ("health", "health.yml", 4)):
        try:
            rs = [r for r in runs(wf, n + 1) if r["status"] == "completed"][:n]
            st[name] = {"latest": rs[0]["conclusion"] if rs else None, "latest_at": rs[0]["created_at"] if rs else None,
                        "failed": [r["id"] for r in rs if r["conclusion"] not in ("success", "skipped")], "runs": rs}
        except Exception as e:  # noqa: BLE001
            st[name] = {"error": f"{type(e).__name__}: {e}"[:300]}
    try:
        st["alarms"] = {"open": alarms()}
    except Exception as e:  # noqa: BLE001
        st["alarms"] = {"error": f"{type(e).__name__}: {e}"[:300]}
    try:
        repo_meta = json.load(open("site/data/meta.json")).get("updated_at")
    except (OSError, ValueError):
        repo_meta = None
    live = {"repo_meta_updated_at": repo_meta}
    try:
        live["live_meta_updated_at"] = get(f"{SITE}/data/meta.json?t={now}", auth=False).get("updated_at")
        live["ok"] = live["live_meta_updated_at"] == repo_meta
        live["ok_rule"] = "live meta.json updated_at equals the last committed one (previous publish deployed)"
    except Exception as e:  # noqa: BLE001
        live["error"] = f"{type(e).__name__}: {e}"[:300]
        live["ok"] = False
    st["live_site"] = live
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(st, open(OUT, "w"), indent=1)
    print(json.dumps({k: (v if k not in ("update", "tests", "health") else
                          {"failed": len(v.get("failed", [])), "error": v.get("error")}) for k, v in st.items()}))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        print("actions_status failed:", e)
