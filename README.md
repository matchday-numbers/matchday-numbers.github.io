# Matchday Numbers

Past match statistics and statistical estimates for upcoming matches in eight leagues (Premier League, La Liga, Serie A, Bundesliga, Ligue 1, Eredivisie, Primeira Liga, Segunda División), and the Champions, Europa and Conference League. (Süper Lig and MLS were removed on 15 Nov 2026 at the owner's request.) An information tool, not betting advice: every estimate shows its inputs, its uncertainty and its track record.

**Website:** https://matchday-numbers.github.io/

## How it runs

A GitHub Actions workflow (`.github/workflows/update.yml`) runs every 3 hours:

1. Downloads results and match stats from **football-data.co.uk** (a league marked `"stats": "fotmob"` in `pipeline/sources.py` would use **FotMob** instead, `pipeline/fotmob_stats.py`; none is now), fixtures, team stats, lineups, goals and European matches from **ESPN's public feed**, and, until 1 Dec 2026, team news and referees from **FotMob** (its feed has refused automated requests since then; it is still tried once per run).
2. Cross-checks the two sources stat by stat (football-data.co.uk against ESPN). A stat the sources disagree on is shown with both values and left out of the model for that match.
3. Makes predictions for every match in the next 31 days, all eleven competitions. A prediction is rewritten on each run until kick-off, then **frozen** (never touched again) and scored after the match. The git history of `data/predictions/` is the proof that each one existed before kick-off.
4. Writes the site data (`site/data/`) and publishes `site/` to GitHub Pages.

Team news (injured and suspended players) and the referee for matches in the next 2 days come from the news reports read for each match's subjective view (`team_news` in `data/overrides/analyst.json`: a player counts as out only when the club, the competition or two outlets say so, each with its page; `tools/analyst_rules.md`), and from **FotMob's public feed** whenever it answers again. When FotMob has nothing, suspensions are worked out from cards and counted only for the team's next match in that competition. `data/overrides/injuries.json` is a manual override that is merged on top.

## Model

One recipe for every match, league or European (`model/recipe.py`, run by `pipeline/engine.py`):

**final = 45% base + 55% adjusted** (the owner's choice; the first version was 60/40)

- **Base (45%)** — `model/ratings.py`: a penalised, time-weighted Poisson rating fit per stat (half-life 300 days, last three seasons). The home team's home attack against the away team's away defence (and the reverse), opponent-adjusted and measured against the competition's average; small team-specific home/away deviations. League games use a fit on that league only; European games use one joint fit over every league, every club's domestic and qualifying games (ESPN team schedules) and the European matches, so clubs share a scale. How far a team may sit from its league's level (`tau_by_stat`) was tuned per stat: wide for goals, narrow for corners and shots, where raw team averages overstate real differences.
- **Adjustments (55%)**, each listed on the match page with its effect on the final number: momentum (last 6 games in any competition vs what the ratings expected, with head-to-head as 20% of it), missing players (factor 1 − the player's share of team goals + ½ assists; a missing regular keeper or defender adds 3% to the opponent), referee for cards (his record blended with 30 average games), fixture congestion, derby and high stakes. Sizes are measured at 40% weight; then, at the owner's request (`owner.adj_strength` in `model/tuned_recipe.json`, 2.05), their combined effect is amplified about 2x on a log scale. That cut the base's share of what moves an estimate from about 76% to 61% on matches near kick-off. The 45/55 display is defined so the two parts add up exactly to the final number.
- **Probabilities**: Dixon-Coles for goals, negative binomial for corners, cards and shots.
- **Reasoning**: each stat gets plain-language reasoning (where the base sits against the average and why, what the adjustments did, the bottom line), shown in its "Why" box.
- **Subjective view**: written judgement per match and stat (`data/overrides/analyst.json`: lean higher/lower/same, a size `adjust_pct` of at most ±25%, a judgement call and the reasons), written by a scheduled task from recent news, **only for matches kicking off within 3 days (72 hours since 8 Dec 2026; 96 hours from 18 Nov, 48 hours before)** (`model/judgement.py` JUDGE_HOURS).
- **Our take** (owner's choice, 15 Nov 2026): `model/judgement.py` moves both teams' numbers for a stat by the view's size and recomputes every probability with the same distributions; stored as `prediction.take` next to the unchanged `prediction.stats`. The site's expected numbers, lines, fixture cards and win/draw/loss strip show the take; each stat's "Why" keeps the reasoning, base, adjustments, subjective view and the numbers alone. Without a view the take is the numbers, and the verdict line is labelled "The numbers" instead of "Our take". The view sizes only what the numbers have not already counted (each brief lists those adjustments as `already_counted`), so nothing is counted twice. Each stat shows five over/under lines centred on its expected total (`model/core.py` show_lines: steps of 1, 3 for shots; stored as `over_show`); each line also shows how often games in that competition go over it (last season and this one, `site/data/usual.json`, `model/usual.py`), and the highlighted call (the take) is an over or under line with at least an 80% chance (`model/core.py` take_line: on each side the tightest line that reaches 80%, from the shown lines or, when none does, from beyond them as an extra row; of the two sides, the one where the match beats a usual game by more, `model/usual.py` pick_take); the track record scores the fixed lines in `LINES` (`over`) so it stays comparable. The track record scores the numbers; the take is scored separately (`result_take`, `accuracy.json` "take"). **Our calls** (owner, 23 Nov 2026): the take lines of all five stats of a match are stored with the estimate (`calls`, frozen at kick-off) and scored together after the match (`result_calls`: how many of them came true). The Track record page opens with them (hit rate against the chance given, matches with every call right, the last 7 days, by stat, competition and subjective view), `#/calls` lists every match with filters, and each finished match and results list shows its score (e.g. 4/5). Estimates made before 23 Nov 2026 get their calls worked out once from the frozen estimate with the same rule, marked as such.

**Player shooting** (`pipeline/shooting.py`, since 2 Dec 2026): each player's shots and shots on target from ESPN (the only source, so every match shows whether the players add up to ESPN's team total). League pages list the most shots, team pages show each player's league totals, per 90 and accuracy plus how often he reached 1+/2+ shots and 1+ on target in his last 10 starts, and upcoming match pages show the same recent form for each team's regular starters (players listed out are left off). Past numbers only: no estimate or take for players.

`backtest/recipe.py` tunes on 2024-25 and tests once on 2025-26 (3,357 matches, all eleven competitions, walk-forward by week; re-tested without Süper Lig and MLS on 15 Nov 2026, tuning unchanged), against plain averages and against the previous method. Results in `backtest/results_recipe.json`, settings in `model/tuned_recipe.json`. On the test season:

- Win/draw/loss and goals beat the plain average in every competition (Brier 0.592 vs 0.648 overall) and are level with the previous method where it existed (within about 1%). The edge is large in the top European leagues (win/draw/loss 6% to 17% better than the average) and small in the Segunda División (1.6%).
- Cards beat the average in 8 of 11 competitions, shots in 7, shots on target in 8 (by small margins); corners are level with the average (−2% to +2%).
- With adjustments at about 2x their measured size (the owner's choice), the test error changed by: goals and win/draw/loss ±0.0%, corners −0.1%, shots on target −0.3%, shots −0.8%, cards −1.1% (slightly less accurate). Goals and win/draw/loss still beat the average in every competition.
- Momentum measured as weak: recent form adds little once the base weights recent games, so its tuned size is small. Derbies: +18% cards. Stakes and congestion: no measurable effect (shown for information, size 0).

Referees for every competition come from FotMob (`tools/collect_referees.py` for history, live for upcoming matches). Turkish clubs in European games now count their league games as results only (like other uncovered leagues). Finished matches without a frozen estimate get a "model check" (`data/retro/`), clearly labelled and outside the track record. Older modules (`model/predict.py`, `model/views.py`, `model/europe.py` predictor) are kept for earlier frozen estimates and the previous backtests.

## Layout

```
model/       prediction model (no network)
pipeline/    sources, merge & cross-check, players, predictions, site data
backtest/    tuning and test on past seasons
data/        history CSVs, state, frozen predictions, overrides
site/        static website (index.html, app.js, styles.css, data/)
tests/       python -m pytest -q
```
