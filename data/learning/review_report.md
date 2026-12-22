# Weekly review, 22 Dec 2026

## Model 2 vs model 3 (live)
| Stat | Verdict | Model 3 gain in average miss (z, matches) | 80% takes came true: model 2 / model 3 |
|---|---|---|---|
| goals | too early (identical) | 0.000 (n 306) | 82.0% / 82.0% |
| corners | too early (identical) | 0.000 (n 306) | 86.6% / 86.6% |
| cards | **model 3 better** | +0.019 cards per match (z 2.18, n 284) | 82.7% / 84.9% |
| shots | too early (identical) | 0.000 (n 306) | 83.0% / 83.0% |
| shots on target | too early (identical) | 0.000 (n 305) | 82.0% / 82.0% |

**Overall: model 3 better** (third week running). The two models differ only on cards. Model 3 stays.

## What was checked
618 scored matches (5 Nov to 21 Dec), about 90 checks: bias, error, how often the 80% takes came true, the
adjustments and the subjective views.

Inputs check: in the last 7 days 84 matches kicked off, 30 without a named referee and 21 without team news.
Most of it is two groups: 17 Conference League games on 17 Dec (researched three times that day: full, gaps and the
17:07 deep run, but referees and confirmed team news were not found for most), and 13 Segunda División / La Liga
games on 19-21 Dec without a referee (the Spanish appointments page was apparently not found or not linked in time).
Usage was normal all week, so this is not the weekly limit. Not a model problem; flagged for the analyst task.

## Last changes
- **Subjective view on shots (8 Dec line): kept.** Since 15 Dec the views leaned on shots 7 more times and were right
  all 7. "Our take" on shots is no longer worse than the numbers in a meaningful way (0.10 shots per match, n 116,
  now within noise; it was 0.21 and a clear signal on 8 Dec). The overall views-on-shots figure (42% right) is still
  low only because of the views written before the line.
- **Cards settings (1 Dec): kept** last week; live, model 3 is still better on cards.

## What held
- Europa League shots on target higher than expected (+1.4 per match, 53 matches) while Champions League shots on
  target come out lower (−1.4, 36). European games share one fit, so no single setting can move both; queued.
- Still queued: higher-than-expected shots in Ligue 1 (+2.3), Bundesliga (+2.1, and shots on target +1.0) and the
  Europa League (+1.8); corners in Serie A (+0.9) and Primeira Liga (+1.0); Premier League shots on target (+0.9).
  Goals 80% takes came true 82% of 568 (we said 85%): slightly overconfident; no setting to test yet.
- Good news: shots, goals and shots on target estimates beat the league averages; the views on corners lean the
  right way 68% of the time (25 of 37).

## Changed
Nothing this week. No held finding has a setting the backtest could test that it has not already fitted (league-level
biases need this season in the backtest, which only has 2024-25 and 2025-26).

## Watching
"Our take" on shots on target (0.05 worse than the numbers, 141 matches), the derby adjustment on cards (16 matches),
Premier League goals and shots slightly higher than expected.

## Waiting for you
Nothing.
