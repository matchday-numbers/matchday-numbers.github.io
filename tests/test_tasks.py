"""What the two scheduled tasks rely on: the rules they follow say what the code does, and the status they read is right."""
import os
import re
import sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import actions_status  # noqa: E402
import analyst_briefs as ab  # noqa: E402
import analyst_merge as am  # noqa: E402
import view_inputs as vi  # noqa: E402
from model.judgement import JUDGE_HOURS, MAX_PCT  # noqa: E402

NOW = datetime(2026, 12, 29, 9, tzinfo=timezone.utc)


def read(*path):
    with open(os.path.join(ROOT, *path)) as f:
        return f.read()


def test_the_view_rules_say_what_the_code_does():
    rules = " ".join(read("tools", "analyst_rules.md").split())
    row = {m: re.search(rf"\| `{m}` \|[^|]*\|[^|]*\|([^|]*)\|", rules).group(1) for m in ("light", "full", "final", "lineups", "gaps")}
    for mode, text in row.items():
        assert f"{ab.BUDGET[mode]['searches']} / {ab.BUDGET[mode]['fetches']}" in text, mode
    assert "{searches} / {fetches}".format(**ab.BUDGET_BIG["full"]) in row["full"]
    assert f"next 3 days ({JUDGE_HOURS} hours)" in rules and f"from -{MAX_PCT:.0f} to {MAX_PCT:.0f}" in rules
    assert f"most {ab.MAX_PER_RUN} matches" in rules and f"within {ab.LINEUP_WINDOW} h" in rules
    assert f"every {ab.GAP_RETRY_HOURS} h at most" in rules and f"last {ab.FINAL_FROM} h, once" in rules
    assert ab.DEEP_HOURS == {17} and ab.LINEUP_HOURS == {20}  # "17:xx = deep, 20:xx = lineups first"


def test_the_referee_search_and_the_alert_are_the_ones_the_owner_chose():
    """29 Dec 2026: a deeper search when the quick one finds no referee, and an alert that reaches as far as the next run cannot."""
    rules, agent = " ".join(read("tools", "analyst_rules.md").split()), read(".claude", "agents", "matchday-researcher.md")
    assert 'ONE more search per competition per run with WebSearch `mode: "extended"`' in rules and '`mode: "extended"`' in agent
    assert "view_inputs.py --alert`" in rules and "--alert 3" not in rules
    assert f"kicking off within {vi.ALERT_HOURS} hours" in rules
    assert f"from {vi.EVENING_RUN[0]}:00 to {vi.EVENING_RUN[1] - 1}:59 Madrid" in rules
    assert all(vi.EVENING_RUN[0] <= h < vi.EVENING_RUN[1] for h in ab.DEEP_HOURS)
    assert f"from {vi.DAY_RUN[0]}:00 to {vi.DAY_RUN[1] - 1}:59 Madrid) every kick-off up to {vi.DAY_UNTIL[0]}:{vi.DAY_UNTIL[1]}" in rules


def test_every_tool_and_section_the_tasks_are_sent_to_exists():
    rules, skill = read("tools", "analyst_rules.md"), read(".claude", "skills", "matchday-self-review", "SKILL.md")
    for t in set(re.findall(r"tools/\w+\.(?:py|md)", rules + skill)):
        assert os.path.exists(os.path.join(ROOT, t)), t
    heads = "\n".join(line for line in rules.splitlines() if line.startswith("#"))
    for name in ("Every run, in order", "Confirmed line-ups at 20:07", "Matches about to kick off come first", "Who does what",
                 "End of every run", "Team news and referee", "Inputs every stat needs", "The questions list"):
        assert name in heads, name


def view(hours_ago, **more):
    v = {s: {"adjust_pct": 0} for s in ab.STATS}
    news = {"home": {"out": []}, "away": {"out": []}, "referee": {"name": "Anthony Taylor"}}
    return {**v, "team_news": news, "written_at": (NOW - timedelta(hours=hours_ago)).isoformat(), **more}


def test_coverage_counts_the_views_the_stages_ask_for():
    def ko(hours):
        return (NOW + timedelta(hours=hours)).isoformat()
    assert not am.due(view(8), ko(10), NOW)       # researched yesterday or this morning, kick-off tonight: nothing due yet
    assert am.due(view(8), ko(4), NOW)            # last 6 hours and not checked since
    assert not am.due(view(1), ko(4), NOW)
    assert am.due(view(30), ko(40), NOW)          # written before the full research
    gap = view(13)
    gap["team_news"] = {**gap["team_news"], "referee": None}
    assert am.due(gap, ko(30), NOW) and not am.due({**gap, "written_at": view(5)["written_at"]}, ko(30), NOW)


def test_only_open_alarms_are_listed(monkeypatch):
    row = {"number": 7, "created_at": "2026-12-29T10:00:00Z", "html_url": "https://github.com/x/issues/7"}
    monkeypatch.setattr(actions_status, "get", lambda url: [
        {**row, "title": "Alarm: the last data update failed"}, {**row, "title": "An idea"},
        {**row, "title": "Alarm: a pull request", "pull_request": {}}])
    assert [a["title"] for a in actions_status.alarms()] == ["Alarm: the last data update failed"]
