# Upkeep run — 2026-12-01 08:39–09:05 Madrid (Tuesday, weekly review day)

**Checked**
- Workflow runs: could NOT be read this run (no GitHub Actions API tools in the session; `gh api` refused for this
  repo). Inferred from main instead: data commits every ~3 h (latest "Data update 2026-12-01T05:27Z"), so update
  jobs are running. Local `pytest`: 27 passed (before and after the review change).
- last_run.json: no errors; finished 05:27 UTC; 13,534 matches, 546 teams, 7,815 referees linked; 336 estimates
  made or updated, 312 frozen; team news linked 327. All 11 comps have events (108–264) and predictions (18–60).
  Cross-check normal (verified 91–159, single 0–2, conflict 2–13; conflicts are yellow-card counts as usual).
  usual: all 11 comps, 225–635 games. meta.json 05:26 UTC; usual.json last changed in the 02:21 data commit (content
  unchanged since), calls.json + home.json in the latest one. Live site not fetched (no web fetch in this run).
- Take lines and shadow: all 336 upcoming estimates updated in the last 6 h have take_line ≥ 0.80 for every stat
  (numbers and take), a shadow and top-level `calls`. calls.json: 306 matches, latest 30 Nov 20:15 UTC with hits/n.
- Subjective views: 12 of 18 posted matches within 96 h have a sized view; the 6 missing entered the window
  overnight, the analyst task (enabled, last run 30 Nov 17:07 succeeded) runs at 9:07 today. Spot check Real
  Sociedad–Real Madrid (2 Dec): take matches the view (goals −2, rest 0). No double counting: the −2 rests on news
  that Konaté is NOT banned (earlier yellow withdrawn) although the numbers treat him as out — allowed (news differs).
- Card bans: Freiburg–Hoffenheim (5 Dec) lists Rots "sent off last match"; both teams' earlier Bundesliga games
  (29 Nov) are played, so it's their next fixture. Rule holds.

**Fixed**: nothing needed.

**Weekly review**: model 2 vs 3 identical (199 matches); 6 findings held; changed cards momentum/referee strength
(form_k cards 32→64, referee_k 30→60, refit with the owner's 2x on; backtest cards 0.6197→0.6143, 1X2/goals
unchanged everywhere). On trial. Shots-view lesson, PL shots-on-target and Serie A corners biases queued.
