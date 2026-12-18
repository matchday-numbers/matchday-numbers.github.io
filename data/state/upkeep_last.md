# Upkeep run — 2026-12-18 08:38–08:50 Madrid (Friday, not a review day)

Previous report: 15 Dec 08:39 (3 days old, not stale). Weekly review skipped (review_last.json made 15 Dec, 3 days old).
GitHub job logs / workflow dispatch: unavailable (no mcp__github__ tools this run); status from data/state/actions_status.json.

## Checked
- actions_status.json (written 05:37 UTC, fresh): last 8 update runs all success (update + publish); tests latest success (10 Dec, no code pushes since); live_site ok (live meta = committed meta 02:11 UTC).
- last_run.json (finished 05:38 UTC): only error the expected FotMob refusal (now HTTP 403 instead of 401; still closed, calls.fotmob 0). Model 13,479 matches, 544 teams, referees_linked 7,976. 308 estimates made/updated, 553 frozen. team_news_linked 327.
- Leagues: all 8 have events, 0 single / normal conflicts (3–15), predictions 18–59 each. CL/EL/UECL: 144/144/108 events, 0 predictions — expected, no European games within 31 days (league phase resumes ~19–20 Jan).
- usual.json: all 11 comps, 261–660 games each, in the latest data commits. meta.json updated 05:37 UTC.
- Take lines / shadow / calls: all 308 upcoming estimates have take_line ≥0.80 on every stat (numbers and take), a shadow and calls. calls.json fresh, 17 Dec matches scored (e.g. 5/5, 5/5, 3/5).
- Coverage: 48 of 61 matches within 72 h have a sized view; 13 missing; missing inputs home 27 / away 27 / referee 29. Analyst task enabled, last run (17 Dec 20:07) succeeded; usage mode normal.
- Team news: only 4 of 48 upcoming estimates with a view have team_news "news". Cause: the weekend (19–20 Dec) matches only have `light` views (no research, team_news without sides); news_from_view works (Bayern–Werder: 6 Bayern absentees from the view now in its missing list). The full-research stage for Saturday's matches should come at today's 10:07 run — worth watching; if Saturday kicks off without team news, the light→full timing is too late for weekend games.
- Spot-check Bayern–Werder (19:30 UTC today): take adjust_pct = view (goals +3, shots −3, SOT −5, others 0). No double counting: the view leaves the absentees to the numbers (missing adjustments −14.1% etc.) and sizes only Werder's attack.
- Card bans: Murillo (Forest v Everton 20 Dec) and McBurnie (Man City v Hull 19 Dec) — each the team's next PL match; rule OK.

## Fixed
Nothing needed fixing.
