# Upkeep run — 2026-12-15 08:38–09:00 Madrid (Tuesday, review day)

Previous report: 11 Dec 08:39 (4 days old, not stale).
GitHub job logs / workflow dispatch: unavailable (no mcp__github__ tools this run); status from data/state/actions_status.json.

## Checked
- actions_status.json (written 14 Dec 23:20 UTC, 8.3 h old at check time): last 8 update runs success (update + publish), tests latest success (10 Dec), no failures; live_site ok (live meta.json = committed 23:05 UTC). No data run since 23:21 UTC: the overnight 3-hourly cron slots did not fire again (same pattern as 9 and 11 Dec; GitHub's scheduler, not a code fault). Next match-day runs come from the cron/watcher.
- last_run.json (finished 14 Dec 23:21 UTC): only error the expected "fotmob refused us (HTTP 401)"; calls.fotmob 0 (FotMob still closed). Model 13,546 matches, 544 teams, referees_linked 7,973. 253 estimates made/updated, 535 frozen, 534 scored. team_news_linked 327.
- Every competition: events 108–264, single 0 (La Liga 2), conflicts 3–15 (unchanged range). Champions/Europa 0 predictions (next matchdays beyond 31 days, expected), Conference 18.
- usual.json: all 11 competitions, 243–660 games. calls.json in the latest data commit.
- Take lines / shadow / calls: all 253 upcoming estimates have shadow and calls; every stat in prediction.stats and prediction.take has a take_line with a side ≥0.80.
- Subjective view: coverage 0 of 18 matches within 72 h. Usage mode normal; analyst task enabled, last run (14 Dec 20:07) succeeded. The 18 are midweek matches whose first ("light") view is due from 72 h out; today's 10:07 run should write them. No view in the window, so no take / double-counting spot check possible.
- Card bans: Pavlovic, Maresic, Meijers (Conference League, 17 Dec) — each team's next fixture in that competition. Rule OK.

## Fixed
Nothing needed.

## Weekly review
Model 3 better (cards); 1 Dec cards settings kept; 8 Dec shots-view line on trial (improving); no new change. Inputs: 43 of 134 matches last week kicked off without a referee, 44 without team news, mostly 12–13 Dec when the weekly usage limit ran out (runs of 12 Dec 20:07 and 13 Dec 10:07 left no views).
