"""The safety net around a run: new code is tested first, and problems on the live site are noticed."""
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from tools import alarm, code_check  # noqa: E402

NOW = datetime(2026, 12, 29, 18, tzinfo=timezone.utc)


def test_a_healthy_site_raises_nothing():
    ok = {"updated_at": "2026-12-29T12:00:00+00:00", "late_results": 1, "upcoming_count": 400}
    assert alarm.problems(ok, NOW, 290) == []


def test_each_problem_is_noticed():
    ok = {"updated_at": "2026-12-29T12:00:00+00:00", "late_results": 0, "upcoming_count": 400}
    assert "can't be reached" in alarm.problems(None, NOW)[0]
    assert "36 hours old" in alarm.problems({**ok, "updated_at": "2026-12-28T06:00:00Z"}, NOW)[0]
    assert "5 finished matches" in alarm.problems({**ok, "late_results": 5}, NOW)[0]
    assert "no upcoming" in alarm.problems({**ok, "upcoming_count": 0}, NOW)[0]
    assert alarm.problems({**ok, "upcoming_count": 0, "updated_at": "2027-06-20T10:00:00Z"}, datetime(2027, 6, 20, 12, tzinfo=timezone.utc)) == []
    assert "900 MB" in alarm.problems(ok, NOW, 900)[0]


def test_one_issue_per_problem(monkeypatch):
    calls, now = [], datetime.now(timezone.utc).isoformat()
    open_ = []

    def gh(*a):
        calls.append(a[:2])
        return json.dumps(open_) if a[:2] == ("issue", "list") else ""
    monkeypatch.setattr(alarm, "gh", gh)
    alarm.raise_alarm("update", "x")
    assert ("issue", "create") in calls
    open_.append({"number": 7, "title": alarm.TITLE["update"], "updatedAt": now})
    calls.clear()
    alarm.raise_alarm("update", "x")
    assert calls == [("issue", "list")]                      # already open and fresh: no second mail
    open_[0]["updatedAt"] = "2026-01-01T00:00:00Z"
    alarm.raise_alarm("update", "x")
    assert calls[-1] == ("issue", "comment")
    alarm.clear(["tests", "update"])
    assert calls[-1] == ("issue", "close")


def test_failing_code_is_replaced_by_the_last_good_version(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    run = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True, text=True).stdout.strip()  # noqa: E731
    run("init", "-q")
    for d in ("pipeline", "model", "tests", "site/data", "data/state"):
        (tmp_path / d).mkdir(parents=True)
    for f, t in (("pipeline/run.py", "good"), ("model/a.py", "good"), ("tests/t.py", ""), ("requirements.txt", ""), ("site/app.js", "good"), ("site/data/x.json", "1")):
        (tmp_path / f).write_text(t)
    run("add", "-A"), run("commit", "-qm", "good")
    assert code_check.main(passed=lambda: True) == 0
    good = json.loads((tmp_path / "data/state/code_ok.json").read_text())
    assert good["commit"] == run("rev-parse", "HEAD")
    (tmp_path / "site/data/x.json").write_text("2")
    run("add", "-A"), run("commit", "-qm", "data")
    assert code_check.main(passed=lambda: 1 / 0) == 0        # only data changed: the tests aren't even run
    (tmp_path / "site/app.js").write_text("broken")
    run("add", "-A"), run("commit", "-qm", "broken")
    out = tmp_path / "out"
    monkeypatch.setenv("GITHUB_OUTPUT", str(out))
    assert code_check.main(passed=lambda: False) == 0
    assert (tmp_path / "site/app.js").read_text() == "good" and "fallback=1" in out.read_text()
    assert (tmp_path / "site/data/x.json").read_text() == "2"  # the data stays the latest
    assert run("diff", "--cached", "--name-only") == ""        # nothing staged: saving data can't revert the code
    assert json.loads((tmp_path / "data/state/code_ok.json").read_text()) == good
