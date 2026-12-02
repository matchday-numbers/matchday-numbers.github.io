# Upkeep run — 2026-12-02 15:35–15:50 Madrid (Wednesday)

Previous report: 1 Dec 08:39 (1 day old, not stale). Weekly review: not due (review_last.json made 1 Dec).

**Checked**
- actions_status.json (written 14:31 UTC): last 8+ update runs success (update + publish), tests latest success
  (1 Dec; the 23 Nov failure was fixed later), live_site ok (live meta.json = committed 11:35 UTC).
  Job logs / workflow dispatch unavailable this run (no GitHub Actions API tools; `gh api` refused for this repo).
- last_run.json (finished 14:34 UTC): 13,503 matches, 546 teams, 7,816 referees linked, 340 estimates made/updated,
  313 frozen. All 11 comps have events (108–264) and predictions (18–61); cross-check normal (single 0–1,
  conflict 2–13). usual: all 11 comps, 225–635 games. usual.json and calls.json in the latest data commit.
- Take lines / shadow / calls: all 342 upcoming estimates have take_line ≥0.80 for every stat (numbers and take),
  a shadow and top-level calls.
- Subjective views: 53 of 64 posted matches within 96 h have a sized view (10 due a match-day refresh; next
  analyst run 17:07). Spot check Chelsea–Liverpool (5 Dec): take = view (goals −3, rest 0); the −3 rests on
  injuries the numbers do NOT know (see below), so no double counting.
- Card bans: 60 card-based bans/sendings-off on upcoming estimates, none with an earlier unplayed fixture of the
  same team in that competition. Rule holds. `pytest`: 27 passed.

**Found — NOT fixed (needs the owner)**
- **FotMob's API returns HTTP 401 Unauthorized on every call since 1 Dec ~11:36 UTC** (all 10 runs since;
  0 successful FotMob calls). Effect: no team news (injuries) and no new referees for upcoming matches. All 64
  estimates within 4 days now have team_news false: only card-based suspensions count as missing players, and
  matches not already linked to a referee get no referee adjustment. Site keeps working (graceful fallback).
  `team_news_linked` (327) only counts cached FotMob ids, so it hides the outage.
  Not fixed: FotMob now requires an authorization the public feed no longer gives; getting around it would break
  the "no scraping beyond the public feeds" rule. If it lasts, a replacement team-news/referee source is an owner
  decision. Analyst views still research injuries from news pages and now size them (not in already_counted).

**Fixed**: nothing.
