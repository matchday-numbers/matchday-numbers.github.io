# Matchday Numbers

Past match statistics and statistical estimates for upcoming matches in eight leagues (Premier League, La Liga, Serie A, Bundesliga, Ligue 1, Eredivisie, Primeira Liga, Segunda División), and the Champions, Europa and Conference League. (Süper Lig and MLS were removed on 15 Nov 2026 at the owner's request.) An information tool, not betting advice: every estimate shows its inputs, its uncertainty and its track record.

**Website:** https://matchday-numbers.github.io/

## How it runs

A GitHub Actions workflow (`.github/workflows/update.yml`) runs every 3 hours and minutes after each match ends:

1. Downloads results and match stats from **football-data.co.uk** (a league marked `"stats": "fotmob"` in `pipeline/sources.py` would use **FotMob** instead, `pipeline/fotmob_stats.py`; none is now), fixtures, team stats, lineups, goals and European matches from **ESPN's public feed**, and, until 1 Dec 2026, team news and referees from **FotMob** (its feed has refused automated requests since then; it is still tried once per run).
2. Cross-checks the two sources stat by stat (football-data.co.uk against ESPN). A stat the sources disagree on is shown with both values and left out of the model for that match.
3. Makes predictions for every match in the next 31 days, all eleven competitions. A prediction is rewritten on each run until kick-off, then **frozen** (never touched again) and scored after the match. The git history of `data/predictions/` is the proof that each one existed before kick-off.
4. Writes the site data (`site/data/`), opens every kind of page in a browser, and publishes `site/` to GitHub Pages. (Match pages, `site/data/match/`, are rebuilt by every run and aren't kept in the repo.)

New code has to pass the tests before a run uses it, otherwise the run goes on with the last version that passed (`tools/code_check.py`); when something breaks, `tools/alarm.py` opens an issue, and `health.yml` checks the live site four times a day.

Team news (injured and suspended players) and the referee for matches in the next 2 days come from the news reports read for each match's subjective view (`team_news` in `data/overrides/analyst.json`: a player counts as out only when the club, the competition or two outlets say so, each with its page; `tools/analyst_rules.md`), and from **FotMob's public feed** whenever it answers again. When FotMob has nothing, suspensions are worked out from cards and counted only for the team's next match in that competition. `data/overrides/injuries.json` is a manual override that is merged on top.

## Model

Since 29 Dec 2026 two parts, run by `pipeline/engine.py`:

**Goals, win/draw/loss, corners, cards and shots on target: `model/combined.py`**

- **Base**: `model/ratings.py`, a penalised, time-weighted Poisson rating fit per stat (half-life 300 days, last three seasons). The home team's home attack against the away team's away defence (and the reverse), opponent-adjusted and measured against the competition's average. League games use a fit on that league only; European games use one joint fit over every league, every club's domestic and qualifying games and the European matches, so clubs share a scale. The ratings are then pulled towards the average, because they repeat less than they look (about half for goals and cards, more for corners and shots on target).
- **Adjustments**, each listed on the match page with its effect: what the teams' other stats say (shots tell a lot about corners and goals to come), form over the last 6 and 12 games against what was expected, missing players for goals (their share of the team's goals and assists, at measured size; a missing regular keeper or defender adds 3% to the opponent), and for cards how even the match looks, the referee, and derbies. Congestion and stakes are shown for information (no measurable effect).
- **Weights**: one per signal and stat, from a Poisson regression on 2023-24 to 2025-26 (`python -m backtest.combined`, settings in `model/tuned_combined.json`). Nothing is amplified.

**Total shots: the earlier recipe, `model/recipe.py`** (45% base + 55% adjusted, adjustments amplified about 2x at the owner's request, `model/tuned_recipe.json`). The new model's shots were better overall in testing but not in every competition, so they run hidden (`prediction.trial`) until the end of February 2027. The whole earlier model also runs hidden (`prediction.shadow`), and `tools/compare_models.py` scores them all on real matches.

**Both**

- **Probabilities**: Dixon-Coles for goals, negative binomial for corners, cards and shots.
- **Reasoning**: each stat gets plain-language reasoning (where the base sits against the average and why, what the adjustments did, the bottom line), shown in its "Why" box.
- **Subjective view**: written judgement per match and stat (`data/overrides/analyst.json`: lean higher/lower/same, a size `adjust_pct` of at most ±25%, a judgement call and the reasons), written by a scheduled task from recent news, **only for matches kicking off within 3 days (72 hours since 8 Dec 2026; 96 hours from 18 Nov, 48 hours before)** (`model/judgement.py` JUDGE_HOURS).
- **Our take** (owner's choice, 15 Nov 2026): `model/judgement.py` moves both teams' numbers for a stat by the view's size and recomputes every probability with the same distributions; stored as `prediction.take` next to the unchanged `prediction.stats`. The site's expected numbers, lines, fixture cards and win/draw/loss strip show the take; each stat's "Why" keeps the reasoning, base, adjustments, subjective view and the numbers alone. Without a view the take is the numbers, and the verdict line is labelled "The numbers" instead of "Our take". The view sizes only what the numbers have not already counted (each brief lists those adjustments as `already_counted`), so nothing is counted twice. Each stat shows five over/under lines centred on its expected total (`model/core.py` show_lines: steps of 1, 3 for shots; stored as `over_show`); each line also shows how often games in that competition go over it (last season and this one, `site/data/usual.json`, `model/usual.py`), and the highlighted call (the take) is an over or under line with at least an 80% chance, one for every stat (`model/core.py` take_line: on each side the tightest line that reaches 80%, from the shown lines or, when none does, from beyond them as an extra row; of the two sides, first a line likelier than in a usual game, shown lines before extra rows, then the one that beats usual by more; when neither does, the one that comes closest, `model/usual.py` pick_take); the track record scores the fixed lines in `LINES` (`over`) so it stays comparable. The track record scores the numbers; the take is scored separately (`result_take`, `accuracy.json` "take"). **Our calls** (owner, 23 Nov 2026): the take lines of all five stats of a match are stored with the estimate (`calls`, frozen at kick-off) and scored together after the match (`result_calls`: how many of them came true). The Track record page opens with them (hit rate against the chance given, matches with every call right, the last 7 days, by stat, competition and subjective view), `#/calls` lists every match with filters, and each finished match and results list shows its score (e.g. 4/5). Estimates made before 23 Nov 2026 get their calls worked out once from the frozen estimate with the same rule, marked as such.

**Player shooting** (`pipeline/shooting.py`, since 2 Dec 2026): each player's shots and shots on target from ESPN (the only source, so every match shows whether the players add up to ESPN's team total). League pages list the most shots, team pages show each player's league totals, per 90 and accuracy plus how often they reached 1+/2+ shots and 1+ on target in their last 10 starts, and upcoming match pages show the same recent form for each team's regular starters (players listed out are left off). Past numbers only: no estimate or take for players.

**Test.** `backtest/combined.py` fits the weights on 2023-24 and 2024-25 and tests once on 2025-26 (3,357 matches, all eleven competitions, each match estimated with earlier games only). Results in `backtest/results_combined.json`:

| Error (lower is better) | New model | Earlier model | Plain averages |
|---|---|---|---|
| Goals | 1.6610 | 1.6749 | 1.7588 |
| Corners | 0.6442 | 0.6500 | 0.6496 |
| Cards | 0.6052 | 0.6143 | 0.6259 |
| Shots on target | 0.5916 | 0.5958 | 0.6061 |
| Shots (earlier model kept) | 0.5995 | 0.5995 | 0.6112 |

- Win/draw/loss is better than the earlier model and than plain averages in all eleven competitions (7% to 17% better than averages; about 3% in the Segunda División).
- Two small steps back: goals in the Champions League (−0.4%) and shots on target in the Segunda División (−0.5%).
- Corners stay hard: about 1% better than averages, and not better in the Eredivisie and the Europa League.
- The earlier model's own test: `backtest/recipe.py`, `backtest/results_recipe.json`.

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
