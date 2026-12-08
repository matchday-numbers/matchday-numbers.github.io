# Weekly review, 8 Dec 2026

## Model 2 vs model 3 (live)
| Stat | Verdict | Model 3 gain in average miss (z, matches) | 80% takes came true: model 2 / model 3 |
|---|---|---|---|
| goals | too early (identical) | 0.000 (n 88) | 81.8% / 81.8% |
| corners | too early (identical) | 0.000 (n 88) | 79.5% / 79.5% |
| cards | **model 3 better** | +0.058 cards per match (z 3.46, n 82) | 78.0% / 82.9% |
| shots | too early (identical) | 0.000 (n 88) | 81.8% / 81.8% |
| shots on target | too early (identical) | 0.000 (n 87) | 90.8% / 90.8% |

**Overall: model 3 better** — the first verdict. 287 scored matches carry the shadow; 88 differ (cards only, since
the 1 Dec change). On those, the new cards settings are closer to what happened and their 80% takes came true more
often. Model 3 stays.

## What was checked
400 scored matches (5 Nov to 7 Dec), about 90 checks: bias, error, how often the 80% takes came true, the
adjustments and the subjective views. Also the inputs check: in the last 7 days 89 matches kicked off, 22 without a
named referee and 4 without team news. All of them kicked off on or before 6 Dec at 20:00 UTC, i.e. before the
"every stat needs its inputs" rule went in that evening; none since.

## What held (a pattern seen two weeks running)
- **Subjective view on shots leans the wrong way:** right only 55 of 144 times (38%). It almost always leaned
  "lower" (121 times) and was wrong 75 of those. Our take on shots ended up a bit further off than the numbers
  alone (0.21 shots per match, 107 matches). Acted on (below).
- **Cards adjustments** still look slightly harmful over the whole month (0.08 cards per match, 325 matches), but most
  of those were made before last week's fix; the live comparison above says the fix helps. Kept on trial one more week.
- Queued (one change a week): Bundesliga shots come out higher than expected (+3.2 per match, 36 matches), Ligue 1
  shots too (+2.0, 36), Serie A corners (+1.2, 40), Premier League shots on target (+0.9, 49), Serie A cards lower
  (−0.6, 36). Corners 80% takes came true 78% of 310 (we said 83%); the one fix available was tested on 17 Nov and
  did not help.
- Good news: goals estimates beat the league averages (0.04 goals closer per match, 400 matches).

## Changed
One line for the subjective view (lessons.md, read by the analyst task): keep shots at "same" unless a concrete new
fact, not already in the numbers, points to fewer shots. No model setting changed this week.

## Watching
Champions League shots on target and goals lower than expected (18 matches, too few yet); the derby adjustment on
cards (13 matches); Europa League shots higher (35 matches).

## Waiting for you
Nothing.
