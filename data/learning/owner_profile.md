# Owner profile (Lucas)

What the owner wants, learned from their own words and decisions. Every session and scheduled task that changes the
site reads this first. Add to it whenever the owner states a preference, decides something or reacts to a change
(date + what they said or chose + where). Never infer a preference from silence. Newest decisions win; when one
replaces an older line, mark the old line "(replaced <date>)" instead of deleting it.

## How to work with them
- Do the work yourself; ask only when it is truly important. Be honest and direct; short, plain answers.
  When they ask a question, answer it plainly first (said repeatedly, CLAUDE.md).
- They like explanations "with details and easy to get": what's wrong, a real example from the site, the fix,
  the cost (17 Nov 2026, critique session).
- They want to see things before they ship when the look changes: asked for a picture of fix 5(b) before approving
  it (17 Nov 2026).
- When asked "any questions, I'm here": ask only the one question that changes the result; they answered quickly
  (17 Nov 2026, 80% take).
- They want scheduled tasks kept in step with every change ("remember to adapt each schedule task", 17 Nov 2026).

## What the site must be
- For regular fans; information, not advice. Keep the disclaimer banner; never "lock", "sure thing", "guaranteed",
  "recommend"; no betting links or sites (CLAUDE.md).
- Keep the current design unless they ask (CLAUDE.md).
- Publish the track record including misses (CLAUDE.md).

## Decisions on the model (do not undo without asking)
- 45% base + 55% adjustments; adjustments amplified about 2x (owner adj_strength 2.05) (15 Nov 2026). (replaced
  29 Dec 2026 for goals, win/draw/loss, corners, cards and shots on target, see below; still true for total shots)
- Subjective view is KEY; written only within 48 h (window replaced 18 Nov 2026, see below); it moves the numbers into "our take", max ±25% (15 Nov 2026).
- Süper Lig and MLS removed; never re-add (15 Nov 2026).
- The highlighted take is an over or under line with an 80%+ chance; when none of the 5 bars reaches 80%, go
  further out and add an extra row (they chose "go further out", 17 Nov 2026). Every stat always has
  one (29 Dec 2026, see "Our take for every stat" below).
- They accepted the critique's honesty fixes without pushback: card bans only for the next match, no double
  counting in views, "The numbers" label without a view (17 Nov 2026).

- Asked for an ongoing self-improvement loop: find mistakes, learn from them, improve the prediction procedures,
  and get to know them better over time (17 Nov 2026). Built as the matchday-self-review skill, run weekly.

- Wants the weekly review's one-line summary on their phone every week, also when nothing changed, clearly marked
  as the scheduled task ("send me the summary every week. how can i identify that it is an scheduled task",
  17 Nov 2026).
- Wants model 2 vs model 3 compared on real matches before believing the self-review helps ("as it is potential
  = uncertain yet, make sure you compare model 2 and 3", 17 Nov 2026).

- Said no to both open questions ("Don't add any of the open questions", 18 Nov 2026):
  - No "how often our 80% takes came true" on the track record page. (replaced 23 Nov 2026, see "Our calls" below)
  - Keep the 2x amplification for cards and shots too (owner adj_strength 2.05 for every stat). Don't propose
    dropping it again unless a weekly review has new, held evidence against it. (replaced 29 Dec 2026 for every
    stat except total shots: the new model uses measured sizes)
- Subjective view window: 4 days (96 h) before kick-off instead of 48 h ("instead of developing a subjective view
  48 hours before a match, I want you to make it 4 days before any match starts. Change the scheduled task and
  everything related to it", 18 Nov 2026). Views refresh when 48 h old and are redone on match day. (refresh rule replaced 20 Nov 2026, see below)
- Subjective views must explain the circumstances, not just say "already counted, no change", and must rest on
  real research (at least 3 pages from 2+ outlets per match). Said after views got short and mostly "same"
  ("why does the subjective view has such less of an impact now? why it does not explain any circustances as it
  used to?" then "do A and B", 18 Nov 2026). Double-counting rule unchanged; loosening sizes (option C) not chosen.

- Views refreshed more often to catch news (20 Nov 2026: "updated the views of the matches more oftenly to find news
  or anything that may determine a stat"; chose option A + extra runs, "go with option 1, apply it on weekends only and
  the other time for weekdays"): refresh every 24 h at 48–96 h before kick-off, every 12 h at 24–48 h, every 6 h in
  the last 24 h. Analyst runs: daily 9:07, 13:07, 17:07, 19:07, 21:07; weekends also 11:07 and 14:07 (Madrid).
  (They first chose 19:37 and 14:37; moved to :07 because a second task couldn't push — "go with option 2", 20 Nov 2026.)

- 23 Nov 2026, after the first usage check (~$130 API-equivalent Fri-Sun, ~$300/week): "do the weekend fix and keep
  opus" -> views are also refreshed every 3 h in the last 6 h before kick-off; research subagents stay on Opus. They
  are on an Enterprise plan (CUNEF) and confirmed the organisation is fine with this usage (23 Nov 2026).

- Our calls, match by match (23 Nov 2026): "create another section in where you record you take as a group for that
  exact match. This way i can measure more easily and faster how eficent are you takes for every match. don't make one
  for each stat, make one reuniting all stats for each match ... you decide what's best". Built as the first section of
  the Track record page + an "Our calls" page (#/calls) + a "X of N" box on finished match pages and badges in results.
  This replaces the 18 Nov "no take hit rate on the track record" line: they now want the takes measured.
- Session cleanup is theirs to delegate ("do whatever is best or consider with the files", 23 Nov 2026).

- Sources with a pick (25 Nov 2026): asked whether dropped starting11 pages held useful info; on the proposal to judge
  sites as a whole (drop only sites whose main purpose is betting; keep news previews that end with a predicted score,
  ignoring the pick) they said "write it like that better". Now in tools/analyst_rules.md.

- Fewer analyst runs to cut usage (25 Nov 2026: "shorten up the schedules each day because my limit usage is increasing
  highly especially because of the analyst agents ... like twice every day and 2-3 on weekends"): weekdays 9:07 and
  17:07, Saturday-Sunday 9:07, 14:07 and 17:07 (Madrid). Replaces the 20 Nov 7-slot schedule; refresh tiers unchanged.

- Research on Sonnet, views on Opus (26 Nov 2026: "change the subagents investigating and going through all
  information and put them as sonnet instead of opus but leaving the final view to an opus agent"). Replaces the
  23 Nov "keep opus" for research. In tools/analyst_rules.md ("Who does what").

- Upkeep must really work (2 Dec 2026: "make sure the unkeep task works, if not fix it"): it now reads
  data/state/actions_status.json written by every data run, since its own GitHub/web tools fail in scheduled runs.
- FotMob closed (2 Dec 2026): "Do all in your hand to recover FOTMOB and if there is no way of againing access again,
  then, yes find another source to replace it (reliable)". Recovery would mean faking FotMob's anti-bot token, so not
  done; replaced by team news + referees researched in the analyst views (confirmed by club/competition or 2 outlets,
  with links). FotMob is retried every run.
- Player stats (2 Dec 2026): asked for a study with goods, bads and a verdict on adding player shots / shots on target.
  Verdict given: yes to past player stats (scope A), no to per-player estimates for now (scope B). No decision yet.

- More analyst runs now that team news comes from the views (2 Dec 2026: "change the scheduled task to run it more
  times. Run it daily at 10:07am, 17,07pm, 20:07pm"). Replaces the 25 Nov schedule (weekdays 9:07 + 17:07,
  weekends + 14:07). Refresh tiers unchanged.

- Player stats (2 Dec 2026): "implement A but ... showing the times he shoot on total and on target ... and percetage
  of times he did that specific stat in the last games"; asked whether that should be a scored take: "For now, don't
  show the "out take". Maybe in a future. This way there will not be further complications." Also "in a near future I
  might go for B" (per-player estimates). Built as past numbers only (CLAUDE.md "Player shooting").

- Match-day refreshes (6 Dec 2026): after a run let five games kick off unrefreshed, "For now and for after me fresh the
  games that are even played before the 70 minute mark." = never skip a match because kick-off is near; matches within
  3 h are refreshed first, by the main session, and pushed before the rest (tools/analyst_rules.md).

- Models (6 Dec 2026): "from now on use the 5.5 of each for every run" = researchers Sonnet 5.5, writers and
  main sessions Opus 5.5 (.claude/agents/ pins them).
- Missing inputs (6 Dec 2026), after Atlético-Betis kicked off without its referee: "Apply the model and the plan but
  for every statistic, not only for referees. This is a serious mistake that you make sure won't happen in a future."
  Also: asked to see the plan first ("Don't apply it yet. im serious") — for fixes after a mistake, propose before
  applying.
- Line-ups (6 Dec 2026): "don't care too much about line-ups because their are discovered only one hour before each
  game but maybe you can investigate on who seems to play" = probable XIs researched, never a gap or alert.

- Usage (8 Dec 2026), after one analyst run measured at +5 pts of the weekly limit (3 runs a day ran out before the
  reset): asked for a plan that maximises output and minimises usage. Answers: priority "accurate numbers", window
  "72 h", "same depth for all" competitions (replaced 9 Dec 2026 for CL + top-5 leagues), "I only care about not running out before it resets". Applied: stages
  light/full/final/gaps with research budgets, writers don't search, 17:07 run only within 6 h, usage pace check.

- Research depth (9 Dec 2026), after asking whether the agents weigh European standings ("many of the team are almost
  eleminated ... maybe don't play at 100 percet") and whether the research is enough (Lens 8.4 corners v Bodo/Glimt):
  "apply all these changes" = briefs get `context` (European qualification status, next game, real season vs the
  numbers with flags), researchers answer a questions list (motivation/priorities, rotation, tactics/coach, season
  flags) and fetch only URLs from search results, full-research budget 5 searches / 6 fetches for the Champions
  League and top-5 leagues (replaces "same depth for all" of 8 Dec 2026 for those comps). Also asked: does the model
  weigh this season's real form enough when a team has clearly declined (Lens corners: 6.4 at home this season v
  8.4 expected) -> for the weekly review to check with evidence.

- 17:07 run (9 Dec 2026): "I want you to do the same research for this hour than for the others. change the plan" =
  the 17:07 analyst run no longer limits itself to kick-offs within 6 h (`analyst_briefs.py` SLOT_ONLY_WITHIN empty);
  it briefs and researches like 10:07 and 20:07 (same stages and budgets; usage pace lean/hold still applies).
  Replaced minutes later the same day: "i want you to use this hour to develop further research just on the games that
  will be played today. I want this for all tasks at this hour." = the 17:07 run is `deep`: only matches kicking off
  later that day, each researched again at full depth (full budget, whole questions list) whatever its stage.

- Results sooner (10 Dec 2026): "I want the 'our take' statistics for every game earlier than usual ... appear minutes
  after the match or at 23:00 at least". Proposed a 23:07/00:07 analyst run; told it would not help (scoring needs no
  research, the delay was GitHub's timer + a 3 h wait for box scores). Chose "Build the watcher" (free, no Claude usage):
  watch.yml starts the data run minutes after each final whistle. "use chrome to access to github by yourself. Only ask
  me if truly RELEVANT."

- Confirmed line-ups at 20:07 (10 Dec 2026): asked why the 20:07 run refreshed only 1 of Thursday's 21:00 matches (the
  17:07 deep run had counted as their final check). "i want the 20:07 runs to check for line-ups, which are fully
  available, and make changes depending on what you expected before or etc. find a way to make a balance between the
  17:07 and thos hours". Built: `lineups` mode first at 20:07 (kick-offs within 1.6 h); 17:07 deep trims those
  matches' budget by 1 search + 1 fetch and skips the probable-XI hunt. Also: "don't run again" mid-run on 10 Dec
  (stopped), "run normally tomorrow at 10:07".

- New model and five corrections (29 Dec 2026). They asked for an honest critique, then "evaluate the model to predict
  stats and look for changes in it that make it a better model in predicting, run backtests as well for comprobation.
  Moreover, still keep reminding me the same five points that matter most to fix. No mistakes." On the results they said
  "switch it on and this other five corrections you just mention if they enhance a more efficent and effective web/app."
  Done the same day: the new model is live for goals, win/draw/loss, corners, cards and shots on target; total shots stay
  on the old model and the new shots run hidden until the end of February 2027; the old model runs hidden for comparison.
  The five corrections: wrong facts, pages during and after a match, calls compared with ordinary matches, the AI views
  labelled and kept in step with the numbers, and safe unattended running (tests first, alarms, smaller repo, new season).
- The 29 Dec 2026 critique also asked whether the subjective view is worth its cost (no accuracy gain so far). They made
  no decision on that, so it stays as it is: KEY for the page.

- Scheduled tasks (29 Dec 2026): "review both the scheduled tasks to check if they are adapted to the current model or
  updates you recently made and check for any improvements as well. no miskates, use whatever you need." Done: both
  prompts match the new model and the safety net; the analyst's instructions now live in one file, checked by a test.

- Our take for every stat (29 Dec 2026): "I still want an our take for each an every stat. This should be the best take
  for that stat so we can keep a record of every game according to the takes as we used to in the past. SO change it. No
  mistakes, and use whatever you need to accomploish it." Undoes part of correction 3 of the same day, which left about
  1 stat in 6 without a take. Now every stat has one: a line likelier than in a usual game when there is one, else the
  one that comes closest. Never leave a stat without a take again.
- Missing referees (29 Dec 2026), after the 17:07 run missed the referee of all three Premier League matches that night:
  "Add both" = (1) when the quick search finds no referee, one deeper search per competition per run; (2) the 17:07
  run's alert covers every match left that evening, not only the next 3 hours. Then "Yes, add it" = the 10:07 run's
  alert covers the whole afternoon too (kick-offs up to 17:45).

## Open questions they have not answered yet
- (29 Dec 2026, for the end of February 2027) Move total shots to the new model too? Depends on the hidden comparison.
- (answered 2 Dec 2026: build A, no take) Build scope A of player stats?
- (answered 23 Nov 2026: keep Opus) Whether to run the analyst task's research subagents on Sonnet 5.5 instead of Opus to save usage: they chose to
  wait 2-3 days of real usage under the new schedule first ("wait 2-3 to find out how much it does consume and then
  decide", 20 Nov 2026). A usage report is scheduled for Mon 23 Nov 10:00 Madrid.
- (answered 18 Nov 2026) Whether to add "how often our 80% takes came true" to the track record page (offered 17 Nov 2026).
- (answered 18 Nov 2026) Whether to drop the 2x amplification for cards and shots (raised 17 Nov 2026).
