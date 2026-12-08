# Upkeep run — 2026-12-08 08:38–08:55 Madrid (Tuesday, weekly review day)

Previous report: 4 Dec 08:38 (4 days old, not stale).
GitHub job logs / workflow dispatch: unavailable (no mcp__github__ tools this run); status from data/state/actions_status.json.

## Checked
- actions_status.json: written 04:28 UTC (fresh); last update runs all success (update + publish); tests latest success (6 Dec); live_site ok (live meta = committed).
- last_run.json (finished 04:29 UTC): only error = expected "fotmob refused us (HTTP 401)"; calls.fotmob 0 (still closed). model 13,523 matches, 546 teams, referees_linked 7,882. usual: all 11 comps, 225–646 games. 321 estimates made/updated, 400 scored, team_news_linked 327.
- Every competition: events 108–264, cross-check single 0, conflicts 3–15 (mostly yellow-card counts, as before), predictions 17–60. meta.json updated 04:28 UTC. usual.json and calls.json in the latest data commit.
- Take lines: all 321 upcoming estimates have a take_line ≥80% on every stat (numbers and take); all have shadow and calls.
- Views: coverage 58 of 64 matches within 96 h; 9 due a match-day refresh; no match within 3 h missing inputs. Villarreal–Sabah take matches the view (goals −2, SoT −2); sizes rest on a likely changed front line, not on anything in the adjustments (no double counting).
- Team news: 31 of 58 estimates with a view have team_news (source "news"); the other 27 (mostly UEL/UECL Thursday + 2 Segunda) have one or both sides "unknown" in the view — the 7 Dec 17:07 analyst run hit its 200-search cap at ~19:15 UTC. Not a code fault (news_from_view needs both sides); gaps make those views due again, so later runs should fill them.
- Card bans: Castellón (Alberto, 5 yellows) v Eibar on 9 Dec is Castellón's next Segunda fixture — rule OK.

## Fixed
Nothing needed fixing.

## Weekly review
Model 2 vs 3: model 3 better (cards, first verdict). Held: subjective view on shots leans lower and is wrong (55/144 right) → one line added to lessons.md "For the subjective view". Cards change stays on trial to 15 Dec. No model setting changed.
