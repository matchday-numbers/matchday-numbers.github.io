# Upkeep run — 2026-12-11 08:38–08:50 Madrid (Friday)

Previous report: 8 Dec 08:39 (3 days old, not stale).
GitHub job logs / workflow dispatch: unavailable (no mcp__github__ tools this run); status from data/state/actions_status.json.

## Checked
- actions_status.json (written 10 Dec 23:05 UTC, 8.5 h old at check time): last 8 update runs success (update + publish), tests latest success, no failures; live_site ok (live meta.json = committed 22:10 UTC). No data run since 23:06 UTC: no 02:17/05:17 cron run fired — GitHub's scheduled timer skipping overnight slots, same pattern as before (9 Dec: 23:33 → 05:56). Not a code fault; the watcher/backup cron and dispatches cover match times.
- last_run.json (finished 10 Dec 23:06 UTC): only error is the expected "fotmob refused us (HTTP 401)"; calls.fotmob 0 (FotMob still closed). Model 13,507 matches, 546 teams, referees_linked 7,939. 316 estimates made/updated, 459 frozen. team_news_linked 327.
- Every competition: events 108–264, single 0 (La Liga 2), conflicts 3–15 (same range as Tuesday). Predictions 18–60 per league, Conference 18; Champions/Europa 0 (next matchdays are past the 31-day window — expected).
- usual.json: all 11 competitions, 243–649 games each. calls.json: fresh, includes 10 Dec 20:00 UTC matches with hits/n (scored by the final-whistle watcher the same evening).
- Take lines / shadow / calls: all 316 upcoming estimates have shadow and calls; every stat in prediction.stats and prediction.take has a take_line with a side ≥0.80.
- Subjective view: coverage 6 of 70 matches within 72 h. Expected: usage pace is "lean" (weekly 67%, projected 107%, set 10 Dec 17:04) so only kick-offs within 24 h get views. The 6 views are tonight's matches (Auxerre-Toulouse, HSV-Schalke, Udinese-Frosinone, Elche-Sevilla, Almería-Albacete, Viseu-Arouca), light-stage views from 9 Dec with no research yet, so team news + referee are missing for all 6; today's 10:07 and 17:07 analyst runs should fill them (view_inputs --alert 3 will push if not). takes exist for them (no sizes yet, so no double-counting check possible).
- Card bans: Sigur (Toulouse, Ligue 1, 11 Dec), Marvel (Leganés, Segunda, 12 Dec), Deiola (Cagliari, Serie A, 12 Dec) — each is the team's next fixture in that competition. Rule OK.

## Fixed
Nothing needed.

## Weekly review
Not due (last review 8 Dec).
