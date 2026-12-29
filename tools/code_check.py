"""New code has to pass the tests before it touches the data or the live site (owner, 29 Dec 2026).

update.yml runs this before the data run. The code (pipeline/, model/, the site's own files, tests/) is compared with
the last version that passed, kept in data/state/code_ok.json:
  same code                 nothing to do, so a scheduled run is never stopped by its tests
  new code, tests pass      it becomes the version to trust
  new code, tests fail      this run uses the last version that passed (working copy only, nothing is reverted in the
                            repo), GITHUB_OUTPUT gets fallback=1 and update.yml raises the alarm (tools/alarm.py)
tests/test_site.py runs later in update.yml, on the pages the data run has just built.
"""
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

CODE = ["pipeline", "model", "tests", "requirements.txt", ":(glob)site/*"]
RUN = ["pipeline", "model", "requirements.txt", ":(glob)site/*"]  # what a run uses, brought back when the tests fail
STATE = "data/state/code_ok.json"


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout.strip()


def code_id():
    """One id for the code as committed: changes when any of its files does, not when data does."""
    return hashlib.sha256(git("ls-files", "-s", "--", *CODE).encode()).hexdigest()[:16]


def last_good():
    try:
        with open(STATE) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def tests_pass():
    return subprocess.run([sys.executable, "-m", "pytest", "-q", "--ignore=tests/test_site.py"]).returncode == 0


def use_version(commit):
    """The run's files as they were at `commit`, in the working copy only."""
    try:
        git("cat-file", "-e", f"{commit}^{{commit}}")
    except subprocess.CalledProcessError:
        git("fetch", "-q", "--depth", "1", "origin", commit)  # the workflow's copy only has the latest commit
    git("checkout", "-q", commit, "--", *RUN)
    git("reset", "-q")  # not staged, so saving the data doesn't also commit the old code


def main(passed=tests_pass):
    now, good = code_id(), last_good()
    if good.get("code") == now:
        print(f"Same code as the version that passed on {good.get('tested_at')}: nothing to test.")
        return 0
    if passed():
        os.makedirs(os.path.dirname(STATE), exist_ok=True)
        with open(STATE, "w") as f:
            json.dump({"code": now, "commit": git("rev-parse", "HEAD"),
                       "tested_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                       "note": "Last code that passed the tests (tools/code_check.py)."}, f, indent=1)
        print("New code, all tests passed.")
        return 0
    if not good.get("commit"):
        print("The tests failed and there is no earlier version to fall back on.")
        return 1
    use_version(good["commit"])
    print(f"The tests failed: this run uses the last version that passed ({good['commit'][:10]}).")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write("fallback=1\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
