import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import watch_finals as w  # noqa: E402

NOW = datetime(2026, 12, 9, 22, 0, tzinfo=timezone.utc)
EST = [
    {"id": "1", "league": "champions-league", "kickoff": "2026-12-09T20:00Z", "scored": False},  # over by now
    {"id": "2", "league": "champions-league", "kickoff": "2026-12-09T20:00Z", "scored": True},   # already scored
    {"id": "3", "league": "la-liga", "kickoff": "2026-12-09T21:00Z", "scored": False},           # still playing
    {"id": "4", "league": "la-liga", "kickoff": "2026-12-09T14:00Z", "scored": False},           # given up (8 h ago)
    {"id": "5", "league": "serie-a", "kickoff": "2026-12-10T11:30Z", "scored": False},           # tomorrow, within 16 h
    {"id": "6", "league": "serie-a", "kickoff": "2026-12-12T19:45Z", "scored": False},           # too far ahead
]


def test_unscored_window():
    assert [e["id"] for e in w.unscored(EST, NOW)] == ["1", "3", "5"]


def test_due_after_first_check():
    assert [e["id"] for e in w.due(EST, NOW)] == ["1"]


def test_next_due():
    assert w.next_due(EST, NOW) == datetime(2026, 12, 9, 22, 50, tzinfo=timezone.utc)


def test_load_estimates_reads_repo():
    est = w.load_estimates()
    assert est and all({"id", "league", "kickoff", "scored"} <= set(e) for e in est)
