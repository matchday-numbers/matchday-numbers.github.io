# Weekly review, 15 Dec 2026

## Model 2 vs model 3 (live)
| Stat | Verdict | Model 3 gain in average miss (z, matches) | 80% takes came true: model 2 / model 3 |
|---|---|---|---|
| goals | too early (identical) | 0.000 (n 222) | 81.1% / 81.1% |
| corners | too early (identical) | 0.000 (n 222) | 84.7% / 84.7% |
| cards | **model 3 better** | +0.023 cards per match (z 2.07, n 210) | 81.4% / 83.8% |
| shots | too early (identical) | 0.000 (n 222) | 82.0% / 82.0% |
| shots on target | too early (identical) | 0.000 (n 221) | 83.7% / 83.7% |

**Overall: model 3 better** (second week running). 421 scored matches carry the shadow; 222 differ (cards only).
Model 3 stays.

## What was checked
534 scored matches (5 Nov to 14 Dec), about 90 checks: bias, error, how often the 80% takes came true, the
adjustments and the subjective views.

Inputs check: in the last 7 days 134 matches kicked off, 43 without a named referee and 44 without team news
(10 Dec 12, 11 Dec 4, 12 Dec 14, 13 Dec 29, 14 Dec 2). Why: the weekly usage limit ran close (80% on 11 Dec,
projected 115%), so the analyst task went to "lean" mode and the runs of 12 Dec 20:07 and 13 Dec 10:07 left no
commit (most likely skipped at the limit, which reset on 13 Dec at 17:00); the 13 Dec 17:07 deep run then covered
13 of that day's matches. On 10 Dec many Europa/Conference views had a referee but no team news. Since the reset
(14 Dec) only 2 matches missed a referee. Not a model problem; the usage-pace check is doing its job, but a full
weekend costs more than the remaining weekly budget when the week starts heavy.

## Last changes
- **Cards settings (1 Dec): kept.** Live, model 3 is closer on cards and its 80% cards takes come true more often.
  On matches estimated after the change the cards adjustments now cost only 0.03 cards per match (was 0.08) and
  are no longer a clear signal; cards takes came true 84% of 209 times, exactly what we said.
- **Subjective view on shots (8 Dec line): on trial, improving.** Since then the views leaned on shots only twice in
  125 matches (both right), so "our take" on shots no longer drags it down as much (now 0.17 shots worse than the
  numbers alone over 109 matches, was 0.21). Decide next week.

## What held
- Europa League shots on target higher than expected (+1.4 per match, 53 matches) while Champions League shots on
  target come out lower (−1.4, 36). European games share one fit, so no single setting can move both; queued.
- Still queued: Bundesliga shots +2.8 (45), Ligue 1 shots +2.3 (45), Europa League shots +1.8 (53), Serie A corners
  +1.1 (50), Premier League shots on target +0.8 (59). Goals 80% takes came true 81% of 484 (we said 85%): slightly
  overconfident; no setting to test yet.
- Good news: shots and goals estimates beat the league averages (0.29 shots and 0.05 goals closer per match).

## Changed
Nothing this week (no held finding had a setting the backtest could test that it has not already fitted).

## Watching
Our take on shots (back to WATCH), the derby adjustment on cards (16 matches), corners higher in Ligue 1 and
Primeira Liga.

## Waiting for you
Nothing.
