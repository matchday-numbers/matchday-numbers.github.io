# Upkeep run — 2026-11-29 18:45–19:00 Madrid (Sunday, extra run)

**Checked**
- update workflow: last 6 runs green (latest 16:22 UTC, update + publish). tests workflow: last run (32, 23 Nov)
  passed. Local `pytest`: 27 passed.
- last_run.json: no errors; finished 16:23 UTC; 13,528 matches, 546 teams, 7,791 referees linked; 349 estimates
  made or updated, 294 frozen; team news linked 320. All 11 comps have events (108–209) and predictions (18–54).
  Cross-check: normal (verified 82–150, single 5–9, conflict 2–12 per league). usual: all 11 comps, 225–631 games.
  meta.json updated 16:22 UTC; usual.json in the 16:06 data commit, calls.json in the latest one.
- Live site: web fetch blocked again in this run (permission not answered), so home.json/usual.json weren't
  fetched live. The publish jobs of today's runs succeeded.
- Take lines and shadow: all 344 upcoming estimates updated in the last 6 h have a take_line ≥ 0.80 for every
  stat (numbers and take), shadow "same" and a top-level `calls`. calls.json: 282 matches, latest finished
  29 Nov 14:05 UTC with hits/n. Today's games show n=1 (only goals scored) because football-data's corners/cards/
  shots aren't in yet; calls are re-scored every run, so they fill in once the CSVs arrive (older matches have n=5).
- Subjective views: 25 of 25 posted matches within 96 h have a sized view, none due a refresh. Spot check
  Dortmund–Leverkusen (29 Nov): take adjust_pct matches the view (goals −4, SoT −3, rest 0). No double counting:
  missing players and referee Schlager are said to be counted; the sizes rest on Leverkusen's short rest after a
  Thursday Europa League trip (congestion is info-only, 0% in the numbers) and Dortmund's defence.
- Card bans: Bayern–Paderborn (4 Dec) lists Kimmich "sent off last match"; no earlier unplayed Bayern Bundesliga
  fixture, so the next-fixture rule holds.

**Fixed**: nothing needed.

**Weekly review**: not due (last review 24 Nov 07:44 UTC, 5 days ago; next on Tuesday's run).
