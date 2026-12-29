# Upkeep run — 2026-12-29 08:38–09:00 Madrid (Tuesday, weekly review day)

Previous report: 25 Dec 08:50 (4 days old, not stale).
GitHub job logs / workflow dispatch: unavailable (no mcp__github__ tools this run); status from data/state/actions_status.json.

## Checked
- actions_status.json written 07:23 UTC (1.3 h before this run), no error: last update runs all success (update + publish),
  none failed; tests latest success (10 Dec, no failures since); live_site ok (live meta = committed meta 04:37 UTC).
- last_run.json (finished 07:23 UTC): only error the expected FotMob refusal (HTTP 403; calls.fotmob 0, still closed).
  Model 13,481 matches, 544 teams, referees_linked 8,043. 379 estimates made/updated, 635 frozen. team_news_linked 327.
- Leagues: all 8 have events (162–264), 0 single (La Liga 2), normal conflicts (3–17, mostly yellow-card counts),
  predictions 27–50 each. CL/EL 144 events, 36 predictions each; UECL 108 events, 0 predictions (no games within 31 days).
- usual.json: all 11 comps, 261–671 games each (last changed in the 28 Dec 22:41 data commit; unchanged content since).
  calls.json in the latest data commit, has the 27–28 Dec matches scored (e.g. Palace–Arsenal 5/5, Porto–Nacional 3/5).
  meta.json 07:23 UTC.
- Take lines / shadow / calls: all 379 upcoming estimates have take_line ≥0.80 on every stat (numbers and take),
  a shadow and calls.
- Coverage: 13 of 13 matches within 72 h have a sized view. Spot check Tottenham–Brighton: take adjust_pct matches the
  view (goals −4, rest 0); the −4 rests on injuries that are not in the estimate's adjustments, so no double counting.
- Missing inputs (view_inputs): 13 matches. Tonight: referee for Spurs–Brighton, Hull–Leeds, Everton–Man City; team news
  for Casa Pia–Famalicão and Benfica–Sporting (referee known). 30–31 Dec: 8 matches still lack team news and referee
  (36 h away, not yet in the 48 h hard-input window). Only 3 of 13 estimates within 96 h carry team news from the views
  (researchers found none for the rest; news_from_view works). Analyst task enabled, last run 28 Dec 20:07 succeeded;
  next run 10:07 today. Usage mode normal (projected 14%).
- Card bans: Crystal Palace–Bournemouth (30 Dec): Truffert's yellow-card ban is on Bournemouth's next PL match (no
  earlier unplayed PL fixture). Rule OK.

## Fixed
Nothing needed fixing.

## Weekly review
Model 3 better (cards, 4th week). Held: same list as last week (Europe shots on target, league shot/corner biases,
goals takes 81% vs 85%). Changed: nothing (no testable setting). Inputs last 7 days: 0 without referee, 2 without team news.
