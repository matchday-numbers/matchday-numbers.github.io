# Upkeep run — 2027-01-01 08:38–08:39 Madrid (Friday; 07:38–07:39 UTC)

Previous report: 29 Dec 08:38 (3 days old, not stale). Weekly review: not due (review_last.json made 29 Dec, 3 days).
GitHub job logs / workflow dispatch: unavailable (no mcp__github__ tools this run); status from data/state/actions_status.json.

## Checked
1. actions_status.json written 07:13 UTC today: last 8 update runs success (update + publish), tests latest success (29 Dec), health latest success (31 Dec 21:31), no open alarms, live_site ok (live meta = committed meta). code_check: current code = last passing version (True).
2. last_run.json finished 07:14 UTC: only error is the expected "fotmob refused us" (calls.fotmob 0 — FotMob still closed). Model 13,474 matches, 544 teams, referees_linked 8,056. 439 estimates made/updated, 647 frozen. usual: all 11 comps, 261–671 games each. All 8 leagues have events, single 0, conflicts 3–18 (card-count disagreements, normal). CL/EL 36 estimates each; Conference League 0 (no fixtures in the next 31 days — knockout round is in February, expected). team_news_linked 327. meta late_results 0. usual.json + calls.json in the 07:14 data commit.
3. All 442 upcoming estimates: model "combined", take_line ≥0.80 on every stat (numbers and take), shadow "model 3" with stats, trial with shots, calls with 5 stats each ≥0.80. calls.json: 641 matches incl. 30 Dec games with hits/n.
4. Coverage: 45 of 50 posted matches within 72 h have a sized view (missing inputs: home 11, away 12, referee 21 — analyst task's job). Within 2 days: 15 of 27 matches with a view carry team_news from "news". Spot check Arsenal–Ipswich (2 Jan): take goals −4%, others 0, matches the view; no double counting (view's goals cut rests on Saka's doubtful start, not on anything in the adjustments list).
5. Card bans: 49 ban/sent-off entries in upcoming estimates; every one is on the team's next fixture in that competition.

## Found / fixed
Nothing broken; no changes made.
