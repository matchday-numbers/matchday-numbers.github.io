# Upkeep run — 2026-12-22 08:38–08:55 Madrid (Tuesday, weekly review day)

Previous report: 18 Dec 08:39 (4 days old, not stale).
GitHub job logs / workflow dispatch: unavailable (no mcp__github__ tools this run); status from data/state/actions_status.json.

## Checked
- actions_status.json written 03:52 UTC (3.8 h before this run, a little over the usual 3.5 h; the 06:17 slot had not
  fired yet, GitHub's timer is often late overnight): last 6 update runs all success (update + publish); tests latest
  success; live_site ok (live meta = committed meta 02:44 UTC).
- last_run.json (finished 03:52 UTC): only error the expected FotMob refusal (HTTP 403; calls.fotmob 0, still closed).
  Model 13,502 matches, 544 teams, referees_linked 8,027. 282 estimates made/updated, 619 frozen. team_news_linked 327.
- Leagues: all 8 have events (162–264), 0 single (La Liga 2), normal conflicts (3–17), predictions 18–50 each.
  CL/EL 144 events, 18 predictions each (league phase 19–21 Jan); UECL 0 predictions (no games within 31 days, expected).
- usual.json: all 11 comps, 261–671 games each. calls.json in the latest data commit, 21 Dec matches scored
  (e.g. Chelsea–Villa 4/4, Athletic–Betis 5/5, Famalicão–Porto 2/5). meta.json updated 03:52 UTC.
- Take lines / shadow / calls: all 282 upcoming estimates have take_line ≥0.80 on every stat (numbers and take),
  a shadow and calls.
- Coverage: 2 of 2 matches within 72 h have a view (Braga–Académico Viseu, Sporting–Estoril tonight; holiday lull,
  next games 26 Dec); both still miss team news per side (due a match-day refresh at 10:07/17:07). Analyst task
  enabled, last run (21 Dec 20:07) succeeded; usage mode normal (6%).
- Spot-check Braga–Académico Viseu: take adjust_pct all 0 = view; no double counting possible at size 0.
- Card bans: Luís Silva (Académico Viseu, today) and Maxi Araújo (Sporting, today), plus PL Boxing Day bans
  (Ampadu, Garner, Colwill…): each the team's next match in that competition; rule OK.

## Fixed
Nothing needed fixing.

## Weekly review
Model 3 still better than model 2 on cards (third week); the 8 Dec shots-view line is kept; no new change (nothing
testable held). Inputs: 30 of 84 matches this week kicked off without a referee (17 Conference League on 17 Dec,
13 Segunda/La Liga on 19–21 Dec) — flagged for the analyst task. See data/learning/review_report.md.
