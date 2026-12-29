# Matchday Numbers — handoff for a new session

Football stats + statistical estimates site for regular fans, run fully hands-off by Claude.
Owner: Lucas (CUNEF student, Europe/Madrid). Read README.md too (method details, test results).

## Owner's rules (always)
- Do the work yourself; only ask if TRULY important. Be honest and direct; short answers.
- Never scrape websites beyond the public JSON/CSV feeds already used. Ask before any paid service.
- Banner on estimate pages: "Statistical estimates, not advice. Football is unpredictable — use your own judgement."
- Never "lock", "sure thing", "guaranteed"; no betting links/sites. Estimates freeze at kick-off; publish the track record incl. misses.
- Keep the current design unless asked; the subjective view is KEY for the page.
- Commits: `git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit`, message ends with
  `Co-Authored-By: Claude <noreply@anthropic.com>`; no `--amend`; `git pull --rebase -X theirs origin main` before push.

## Where things are
- Repo: matchday-numbers/matchday-numbers.github.io (formerly lucasfrancofedez08-cmd/football-stats; GitHub redirects).
- Site: https://matchday-numbers.github.io/ (GitHub Pages, source "GitHub Actions"; works on phones).
- The sandbox can't reach football sites: all fetching happens in GitHub Actions. git/gh to this repo works.

## Pipeline (`.github/workflows/update.yml`, every 3 h at :17, also on pushes to pipeline/model/site/overrides)
Job `update` runs `python -m pipeline.run`, commits data, packages `site/`; job `publish` deploys (deploy-pages).
**Final-whistle watcher** (owner, 10 Dec 2026: results "minutes after the match or at 23:00 at least"): GitHub's
3-hourly timer fired only 2-4 of 8 slots a day, up to 2.5 h late (median wait after the whistle was 3.4 h). Each data run
ends with `tools/watch_finals.py --start`: if an unscored estimate kicks off within 16 h and no watcher is active it
starts `watch.yml`, which waits until KO+1h50, checks ESPN's scoreboard every 5 min and dispatches update.yml when
a match is final, again at KO+3h05; hands over to a fresh watcher after 5.5 h. `--check` = dry run (via tool.yml).
run.py now fetches the ESPN box score at the final whistle (marked `early`, fetched again once 3 h past kick-off;
was: not before 3 h). Backup cron 23:10 UTC. No Claude usage. Workflow files were added through the GitHub website
(Chrome, account lucasfrancofedez08-cmd); the Mac's gh token still lacks `workflow` scope.
**Safety net** (owner, on since 29 Dec 2026; test alarm: `gh workflow run health.yml -f test=true`). `tools/code_check.py` runs the tests before the data run whenever code changed; if
they fail, the run uses the last version that passed (`data/state/code_ok.json`) and the owner gets an alarm. After the
data run `tests/test_site.py` opens every kind of page in Chrome; if one fails nothing is published. Alarms are GitHub
issues that mention the owner and close by themselves (`tools/alarm.py`). `health.yml` (4 times a day) checks the live
site: starts an update when the data is 8+ h old, alarm at 16 h, 3+ late results, no upcoming matches or repo > 800 MB.
The site shows its own warning in the same cases. `site/data/match/` is NOT in the repo since 29 Dec (rebuilt by every
run; it was 73% of the repo's growth): to see match pages locally, take them from the live site.
Matches being played, waiting for their result or postponed keep their page and estimate (`site_data.match_state`).
In July the new season starts without emptying the site (last season's tables and pages stay until new ones exist).
11 competitions (`pipeline/sources.py`: LEAGUES, DOMESTIC, EUROPE, PREDICTED, FOTMOB_STATS, JOINT_SKIP):
Premier League, La Liga, Serie A, Bundesliga, Ligue 1, Eredivisie, Primeira Liga, Segunda División,
Champions/Europa/Conference League. **Süper Lig and MLS were removed on 15 Nov 2026 at the owner's request** (code, data,
site; don't re-add). Turkish clubs in Europe now count their league games as results only (`model/europe.py` COVERED_SLUGS).
Sources:
- football-data.co.uk CSVs: results + shots/SOT/corners/cards (all leagues).
- ESPN public JSON: fixtures, box-score stats, lineups, scorers, European games, club schedules.
- FotMob public JSON: team news (4 days out), referees. (`pipeline/fotmob_stats.py` = generic FotMob stats source for a
  league marked "stats": "fotmob"; unused now.)
  **FotMob refuses automated requests since 1-2 Dec 2026** (HTTP 401: its feed now needs a token only its own web page
  makes; never get around that, the owner agreed to replace it). It is still tried once per run (`sources.BLOCKED`)
  and used again if it reopens. Since 2 Dec team news + referees come from the analyst views' `team_news`
  (`tools/analyst_rules.md` "Team news and referee": out only if club/competition or 2 outlets confirm, each with a URL;
  `run.py` news_from_view, max 3 days old; `match_referee` maps names to our history's spelling; estimates store
  `team_news_source` "news"/"FotMob"). Checked and rejected (2 Dec 2026): ESPN (no football injuries, no referees),
  API-Football / football-data.org (need an owner sign-up; free tiers unverified: pages behind bot checks).
Each league match is cross-checked stat by stat (fd vs ESPN); disagreeing stats are shown with both values and
excluded from the model. State per season in `data/state/<YYZZ>/` (season Jul–Jun, current "2627"); history CSVs in
`data/history/` (5 seasons; referees `referees_*.json`). Placeholder knockout teams ("TBD Home/Away") are skipped.

## Model — `model/combined.py` + `model/recipe.py` via `pipeline/engine.py`
- **New model since 29 Dec 2026** (owner: "switch it on"), "model 4": goals, win/draw/loss, corners, cards and shots on
  target. Base = the ratings below, pulled towards the average; signals = the teams' other stats, form over 6 and 12
  games, missing players at measured size (goals), and for cards how even the match is, the referee and derbies.
  Weights from a Poisson regression on 2023-24 to 2025-26 (`python -m backtest.combined`, ~1 min;
  `COMBINED_TEST_ONLY=1` = only the test on 2025-26 with weights from earlier seasons) → `model/tuned_combined.json`,
  `backtest/results_combined.json`. Its `"stats"` list says which stats are live; take one out and it goes back to the recipe.
- **Total shots stay on the recipe** (the new shots failed the test in the Conference League). They run hidden as
  `prediction.trial`; decide with the owner at the end of February 2027.
- **Hidden comparison**: the model live until 29 Dec ("model 3", frozen in `data/learning/champion/model3.json`) is
  computed for every estimate as `shadow`; `tools/compare_models.py` scores live, shadow and trial on real matches.
- Ratings (both models): `model/ratings.py` penalised time-weighted Poisson ratings per stat (half-life 300 d, 3-year
  window), home team's home vs away team's away, opponent-adjusted vs league average; per-league fits; one joint fit
  (excl. Segunda) for European games. Per-stat team spread `tau_by_stat`.
- The recipe (now only total shots, and every estimate frozen before 29 Dec): **45% base + 55% adjusted**, adjustments
  momentum (last 6 games) + head-to-head (20% of it), missing players, referee, congestion, derby, stakes;
  `model/tuned_recipe.json` "owner": {"adj_strength": 2.05} amplifies them ~2x — keep it.
- Probabilities: Dixon-Coles goals, negative binomial for counts.
- **Our take** (owner, 15 Nov 2026) — `model/judgement.py`, applied in `engine.make`: each stat's numbers × (1 + view's
  `adjust_pct`/100) (max ±25%; old views with a lean but no size get ±5%), probabilities recomputed; stored as
  `prediction.take` beside the unchanged `prediction.stats`. The site shows the take everywhere (Expected numbers, lines,
  strip, fixture cards via `site_data.pred_summary`); each stat shows 5 bars centred on its expected total (`core.show_lines`, `over_show`; scoring keeps the fixed
  `LINES` in `over`) and EXACTLY ONE highlighted line per stat, the take (owner, 17 Nov 2026; "I still want an our take
  for each and every stat", 29 Dec 2026: never leave a stat without one): an over or under line with ≥80% chance
  (`model/core.py` TAKE_P, `take_line`: per side the tightest line ≥80% from the full distribution, shown lines first,
  else beyond the bars → extra highlighted row in line order; `model/usual.py` `pick_take`, mirrored by app.js `takeLine`:
  first the lines ≥1 point likelier than in a usual game (MIN_EDGE): shown ones, then the bigger gap, ties → over; when
  none is, the one closest to usual, and the text says "about as likely here as in any other"). Each line also shows a tick +
  "usual NN%" from `site/data/usual.json` (run.py writes it every run, last season + this one, all 11 comps) and the
  take's text says how often games in the comp do the same. Older estimates without `take_line`: same rule on shown lines.
  Briefs carry the same call as `site_call`. Then
  plus "Numbers alone X, judgement ±Y%". "Why" = reasoning, base, adjustments, subjective view (+ size, numbers alone).
  Track record scores the numbers; the take is scored separately (`result_take`, `accuracy.json` "take").
- **Our calls, match by match** (owner, 23 Nov 2026): every match's highlighted take lines (one per stat) as ONE group.
  run.py stores them in each estimate as `calls` (`predictions.match_calls`, `usual.calls`; frozen at kick-off) and
  scores them together as `result_calls` (`score_calls`: hits/n, a stat the sources disagree on is void). Estimates
  made before 23 Nov have no `calls`: worked out once at scoring (`reconstructed`, kept from then on). Site: first
  section of Track record (`accuracy.json` "calls" = `calls_record`: hit rate vs chance given, all-right matches,
  last 7 days, by stat/comp/view), page `#/calls` (`site/data/calls.json`, filters), "Our calls: X of N" box on
  finished match pages, X/N badge in results lists.
- Backtest of the live model on 2025-26 (3,357 matches, `backtest/results_combined.json`): win/draw/loss better than the
  old model and than plain averages in all 11 comps (7-17%; Segunda ~3%); corners ~1% better than average, cards ~3%.
  The recipe's own test: `python -m backtest.recipe` (`RECIPE_TEST_ONLY=1`), `backtest/results_recipe.json`. Rule: a comp stays in PREDICTED only if it beats the average on 1X2 and goals.
- **View texts are kept in step** (29 Dec 2026): the numbers are worked out again every run, so `judgement.refreshed`
  updates the totals and win chances a view quotes ("The numbers say X", "stay at X") in the estimate, and the page says
  how they moved. The stored view in analyst.json is never touched. Pages say an AI (Claude) writes the views, unchecked.
- Old model (`model/predict.py`, `views.py`, `europe.py` predictor) kept only for estimates frozen before 6 Nov 2026.

## Player shooting (owner, 2 Dec 2026: "option A", no take for now) — `pipeline/shooting.py`
Past numbers only, never an estimate, take or call (owner: "For now, don't show the our take. Maybe in a future";
option B = per-player estimates, maybe later). ESPN per-player `shots`/`sot` (`sources.parse_summary`; single source,
so each finished match carries `shots_check` = players' sums vs ESPN's team total when they differ). Players keyed by
ESPN id; games per team over every covered comp. Shown: league "Most shots" (270+ min), team "Shooting" (league
totals, per 90, accuracy + last 10 starts: % with 1+/2+ shots, 1+ on target), upcoming match "Shooting form" (regular
starters = 3+ starts in the team's last 8 games or started the last one; keepers and players listed out left off;
doubtful marked; last 10 starts), finished match line-ups Sh / On tgt. Recent form counts STARTS only. site_data
guards it so it can never stop the data run (errors "player shooting ..." in last_run.json). Cached summaries from
before 2 Dec were refetched (`run.py` SHOTS_BACKFILL 400/run; `player_shots_backfill_left` per league).

## Subjective view (KEY) — `data/overrides/analyst.json`
ONLY for posted matches kicking off within 3 days / 72 h (owner, 8 Dec 2026; was 96 h from 18 Nov, 48 h before) (`model/judgement.py` JUDGE_HOURS; run.py attaches a view only then;
`analyst_merge.py` prunes views of matches further out or kicked off 3+ days ago or with no estimate on file).
Per stat: {lean higher/lower/same, adjust_pct (−25..25, sign must match lean), call, text} + overall, sources, written_at.
No double counting (17 Nov 2026): briefs carry `already_counted` (every adjustment the numbers made: missing players,
referee, momentum, h2h, derby, stakes); the view sizes only what is NOT on it (rules in `tools/analyst_rules.md`). Matches kicking off within 3 h are refreshed first by the main session and pushed before any subagent work; never skip one because kick-off is near (owner, 6 Dec 2026). Inputs every stat needs (owner, 6 Dec 2026, after Atlético-Betis kicked off without its referee; 22 of 89 matches that week had none): team news per side and referee from 48 h (`tools/view_inputs.py`; team news was 96 h until 8 Dec 2026); probable line-ups from 48 h are SOFT, researched but never a gap (owner, 6 Dec 2026: confirmed XIs only come 1 h before). Views carry `inputs` (what was searched); merge rejects an unexplained gap; a referee the quick search misses gets ONE deeper search per competition per run (WebSearch `mode: "extended"`, owner, 29 Dec 2026; the name still needs a fetched page); briefs retry a view with gaps in `gaps` mode at most every 12 h (`input_gaps`; was every run until 8 Dec 2026); coverage line counts gaps; end of run `view_inputs.py --alert` (owner, 29 Dec 2026: 3 h, but the 10:07 run looks at every kick-off up to 17:45 and the 17:07 run at every match left that day) → push to owner if a match within 3 h still misses one; weekly review reports `--history 7`. Subagents pinned to 5.5 (owner, 6 Dec 2026): `.claude/agents/matchday-researcher.md` (claude-sonnet-5-5), `matchday-writer.md` (claude-opus-5-5); each reports its model id, anything else → redo + push.
Context and research depth (owner, 9 Dec 2026): briefs carry `context` (European qualification status through/out/alive with the usual cut-offs, each team's next game, real season averages vs the numbers + `season_flags`; `analyst_briefs.py` euro_status/next_game/season_check); researchers answer the questions list in analyst_rules.md (motivation, rotation, tactics, season flags) and fetch only URLs they were given; full budget 5/6 for CL + top-5 leagues (BIG_COMPS), 3/4 elsewhere.
Without a view a stat's verdict line is labelled "The numbers:", with one "Our take:".
It moves the numbers ("our take", above). Stages (owner, 8 Dec 2026, to stop the weekly usage limit running out:
one run measured at +5 pts of the weekly limit; replaces the 20 Nov tiers 6:3,24:6,48:12,96:24): `light` once at 72–48 h (no
research), `full` research once at 48–6 h (budget 3 searches + 4 fetches per match), `final` once in the last 6 h (changes
only), `gaps` (missing hard input only) at most every 12 h; the 17:07 run is `deep`: only today's matches (Madrid date), each researched again at full depth whatever its stage (owner, 9 Dec 2026; `analyst_briefs.py` DEEP_HOURS; replaced 17:07 = kick-offs within 6 h); the 20:07 run starts with
`lineups` (owner, 10 Dec 2026): every match kicking off within 1.6 h without a confirmed XI gets the official XIs
(Sonnet researchers, groups of 6, 1 search + 2 fetches per match), compared with what the view assumed; the main session
resizes only the surprises (no `team_news.out` changes in that mode) and pushes 15+ min before kick-off; to balance it,
17:07 deep gives those matches (kick-off 20:15-21:45 Madrid, `lineup_check_at_2007`) one search + one fetch less and no
probable-XI hunt (`analyst_briefs.py` LINEUP_HOURS/LINEUP_WINDOW/LINEUP_KO; analyst_rules.md "Confirmed line-ups at 20:07"); writers
(Opus) never search, only Sonnet researchers do; referee = one fetch of the official appointments page per competition.
Usage pace: local task "matchday-usage-pace" on the owner's Mac (09:50 + 16:50) writes `data/state/usage_mode.json`
via gh api: normal / lean (only kick-offs within 24 h) / hold (no views until the weekly reset); older than 36 h = normal. Unsized old views are redone first. Tools: `tools/analyst_rules.md` (rules),
`tools/analyst_briefs.py OUTDIR --max 80 --batch 20` (who needs a view; since 26 Nov Sonnet subagents research, one Opus
  subagent per batch writes the views — section "Who does what" in analyst_rules.md, not in the routine prompt), `tools/analyst_merge.py FILES` (validate, merge,
prune; `--coverage` report; `--prune` prune only).
Quality rules (owner, 18 Nov 2026, after views went short and ~80% "same, 0"): every stat's text and the 3–5 sentence
`overall` must EXPLAIN the circumstances even at size 0 (who's out, referee, form, stakes, and what the numbers already
count) — never just "already counted, no change"; research ≥3 pages from ≥2 outlets per match incl. one preview/team-news
page for that match. Sizes stay small by design (no double counting; owner declined loosening it, "option C").
Sources show as links on match pages ("Read before writing"), so never sites whose main purpose is betting; news pages that end with a predicted score are fine, pick ignored (owner, 25 Nov 2026) (buli-tipphilfe.de was
removed from 5 views on 18 Nov). To force a full rewrite now: fire the analyst task with the extra text
"options: --redo-hours 0 --batch 10". A manual run always does its normal work first and reads the extra text after it,
as a second message (seen 29 Dec 2026), so nothing sent with it can make a run "check only"; its prompt lets that text do
one thing, set options for a second pass of analyst_briefs.py.

## Self-improvement loop (owner, 17 Nov 2026) — skill `.claude/skills/matchday-self-review/SKILL.md`
- Weekly: `tools/review_mistakes.py` scores the misses (bias, error vs averages, 80% take hit rate, adjustments and
  each adjustment kind, view leans, take vs numbers) into `data/learning/review_last.{md,json}` (+ `history/`), with
  SIGNAL/WATCH/NOISE and `held` (SIGNAL now and WATCH/SIGNAL at a review 5+ days older). Only held findings are
  lessons; at most ONE change per review, through the backtest gate; owner decisions are only proposed.
- `data/learning/lessons.md` (the analyst view task applies its "For the subjective view" section),
  `changelog.md` (changes on trial / kept / reverted), `review_report.md` (weekly report for the owner).
- Live model vs model 3 (hidden), and the hidden shots trial (owner, 29 Dec 2026; see Model): `tools/compare_models.py`
  → `data/learning/model_compare.md`. A stat where model 3 wins goes back to the recipe. Model 2 vs 3 is closed.
- **`data/learning/owner_profile.md`: read it at the start of every session. In interactive sessions, add the
  owner's new preferences and decisions (date + their words); scheduled runs only read it.**

## Scheduled tasks (claude.ai, Europe/Madrid)
- "Matchday Numbers analyst view" (trig_0186ymbqezmJYibpT97Rr3P6): cron `7 10,17,20 * * *` (owner, 2 Dec 2026: every day
  10:07, 17:07, 20:07 Madrid; at most 35 matches a run, `analyst_briefs.py` MAX_PER_RUN, because a run's web
  searches are capped at 200 for all agents and 64 at once on 2 Dec left research thin; more runs because team news now comes from the views; before: `7 9,14,17`, weekdays
  9:07 + 17:07 only, 25 Nov-2 Dec; 9,11,13,14,17,19,21 on 20-25 Nov).
  **Its prompt is short since 29 Dec 2026** (owner: "review both the scheduled tasks"): setup and hard limits only; the
  whole run is in `tools/analyst_rules.md` "Every run, in order", so change that file, not the prompt.
  `tests/test_tasks.py` fails when the rules and the code (window, budgets, hours, limits) stop agreeing. A run started
  by hand works at any hour (the old weekday 11:00/14:00 stop is gone). Its stored 80 KB system text, a dated copy of a
  general one, was dropped with that update; the upkeep task has run without one since 23 Nov.
  It was paused once from the app (12 Nov) — check it's enabled if coverage drops.
- "Matchday Numbers upkeep" (trig_011wZXp3AA8i8evwSxf7ccge): Tue & Fri 8:38; health check, writes
  `data/state/upkeep_last.md`. Early runs quit in <1 min; it works since 12 Nov. Its runs often lack the mcp__github__
  tools and web fetch is blocked (no one answers the permission), so since 2 Dec 2026 every update run writes
  `data/state/actions_status.json` first (`tools/actions_status.py`, called from `pipeline/run.py`: last update/tests
  runs with job results, live meta.json vs the last committed one; since 29 Dec also health.yml's runs and the open
  alarms) and the upkeep prompt reads it. Workflow files
  can't be pushed from the Mac (gh token has no `workflow` scope). Runs are skipped when the weekly usage limit is hit
  (27-29 Nov 2026: Friday upkeep and all weekend analyst runs).
- The WEEKLY REVIEW runs as step 10 of "Matchday Numbers upkeep": the Tuesday 8:38 run (or any run once
  review_last.json is 6+ days old). It always sends the owner a push notification starting "📊 Matchday Numbers ·
  Weekly review (scheduled)" (owner's choice, 17 Nov 2026). Separate weekly tasks created from a session (Monday,
  17 Nov) got no repo when run (fresh session, "no-git-repo") and were deleted: a task that needs the repo must be
  created in the claude.ai routines UI with the repo attached, or live inside the upkeep task.
- Upkeep step 3 also checks "Our calls" (estimate files have `calls`, site/data/calls.json is fresh) since 23 Nov 2026;
  the analyst task needed no change. Both prompts were brought up to date with the new model and the safety net on
  29 Dec 2026. Editing a routine's prompt with RemoteTrigger `update` replaces all of
  `job_config.ccr`: always resend the full `session_context` (sources = the repo, model, tools), then `get` to check.
- Scheduled runs see the repo under its old name and use mcp__github__ tools (owner lucasfrancofedez08-cmd, repo football-stats).

## Other workflows / tools
watch.yml (final-whistle watcher, above), health.yml (live-site check, above), tests.yml (pytest + headless-browser smoke test of every page), tool.yml (run any `tools/*.py` on GitHub's servers:
inputs script, args), collect-europe.yml, pages-tool.yml (Pages status/cancel/build).

## Known open items
- (Fixed 17 Nov 2026) Suspensions worked out from cards now count only for the team's next match in that competition
  (`players.next_fixtures`, used in run.py). Leagues other than PL/La Liga/UEFA (UEFA: 4, 6, 8 yellows since 29 Dec
  2026) still use La Liga's "every 5th yellow" rule as an approximation.
- Retro "model checks" exist for finished matches without frozen estimates (`data/retro/`).
