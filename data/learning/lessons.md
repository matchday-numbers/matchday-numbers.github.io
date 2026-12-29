# Lessons

Kept by the matchday-self-review skill (.claude/skills/matchday-self-review/SKILL.md). Every lesson carries its
evidence: finding kind/key, n, z and the review date. Newest first in each section.

## For the subjective view (the analyst view task reads this before writing views)
- 2026-12-08 — SHOTS: do not lean "lower" on shots by default. Evidence: [views] shots, lean right 55 of 144 (38%),
  z = −2.83, HELD (SIGNAL 1 Dec, 47 of 117; WATCH 24 Nov). Almost all leans were "lower" (121 of 144) and those were
  wrong 75 of 121 times (62%); "higher" was wrong 14 of 23. Our take on shots also missed by 0.21 more than the
  numbers alone (n = 107, z = −2.5). The numbers already run LOW on shots in some leagues (Bundesliga +3.2 per match,
  n = 36; Ligue 1 +2.0, n = 36). So: keep shots at "same, 0" unless a concrete fact NOT on `already_counted` points to
  fewer shots (a confirmed rotated/weakened attack, a stated low-block plan); a hunch about rotation, fatigue, a tight
  game or "both sides cautious" is not enough. Explain the circumstances in the text as always.

## Held lessons, no change possible yet
- 2026-12-29 (after the review): the live model changed for every stat except total shots, so the findings below about
  goals, corners, cards and shots on target (bias, adjust, take80) describe the EARLIER model. `tools/review_mistakes.py`
  now judges the numbers only on estimates made by the model that is live for each stat, so these start again from zero.
  The new model has no "queued" league-level fixes: its weights were fitted on all three past seasons.
- 2026-12-29: still held, no change this week (same picture as 22 Dec). Largest |z| held: [bias] europa-league shots on
  target +1.41 (n = 53, z = 3.31) — one joint European fit, Champions League shots on target run the other way (−1.43,
  n = 36, z = −2.69, held), so no joint setting can fix both. [adjust] cards (−0.05, n = 543, z = −3.23), momentum on
  cards (n = 470, z = −3.19), referee on cards (n = 340, z = −2.79): whole-season, mostly pre-1 Dec matches (that change
  is kept; live model 3 beats model 2 on cards, z = 2.28, n = 300). Queued: ligue-1 shots +2.25 (n = 45, z = 2.6);
  europa-league shots +1.81 (n = 53, z = 2.52); serie-a corners +0.89 (n = 60, z = 2.39, held 6th time); bundesliga shots
  on target +1.02 (n = 54, z = 2.28) and shots +2.12 (z = 2.24); primeira-liga corners +1.01 (n = 48, z = 2.19);
  premier-league shots on target +0.65 (n = 79, z = 2.12); [take80] goals 81% of 584 (given 85%), z = −2.29 (no
  non-owner setting to test). Good news held: [error] shots better than league averages by 0.29 (n = 634, z = 3.01),
  goals by 0.05 (z = 2.63), shots on target by 0.08 (z = 2.13); [views] corners lean right 26 of 38 (68%, z = 2.27).
  League-level biases still need this season in the backtest before a setting can be tested.
- 2026-12-22: still held, no change this week. Largest |z| held: [bias] europa-league shots on target +1.41 (n = 53,
  z = 3.31, held again) — same as 15 Dec: one joint European fit, Champions League shots on target run the other way
  (−1.43, n = 36, z = −2.69, held), so no joint setting can fix both. [adjust] cards (−0.05, n = 527, z = −3.19),
  momentum on cards (n = 458, z = −3.2) and referee on cards (n = 327, z = −2.74) still held on the whole season, mostly
  pre-1 Dec matches (that change is kept; live model 3 beats model 2 on cards, z = 2.18, n = 284). Queued: europa-league
  shots +1.81 (n = 53, z = 2.52); bundesliga shots +2.12 (n = 54, z = 2.24) and shots on target +1.02 (n = 54, z = 2.28,
  first time held); ligue-1 shots +2.25 (n = 45, z = 2.6); serie-a corners +0.89 (n = 60, z = 2.39, held 5th time);
  primeira-liga corners +1.02 (n = 42, z = 2.03, first time held); premier-league shots on target +0.90 (n = 69,
  z = 2.84); [take80] goals 82% of 568 (given 85%), z = −2.14 (held 2nd time; no non-owner setting to test). Good news
  held: [error] shots better than league averages by 0.28 (n = 618, z = 2.89), goals by 0.04 (z = 2.54), shots on target
  by 0.08 (z = 2.12, first time held); [views] corners lean right 25 of 37 (68%, z = 2.14): nothing to fix.
  [views] shots (z = −2.02) is the 8 Dec line's target, now kept. Retest league-level biases once this season can be
  added to the backtest.
- 2026-12-15: still held, no change this week. The largest |z| held finding was a tie (3.31): [adjust] cards (the
  1 Dec change's target, now kept; on post-change matches it is −0.03, z = −1.77, not a SIGNAL) and [bias]
  europa-league shots on target +1.41 (n = 53, z = 3.31, held: WATCH 8 Dec). The Europe bias has no setting to test:
  European games use one joint fit, and Champions League shots on target run the other way (−1.43, n = 36, z = −2.69,
  held), so a joint spread change cannot fix both; the tuner already chose joint_tau_by_stat on 2024-25 and a re-tune
  on the same seasons reproduces it. Queued with the others: europa-league shots +1.81 (n = 53, z = 2.52);
  bundesliga shots +2.84 (n = 45, z = 2.66); ligue-1 shots +2.25 (n = 45, z = 2.6); serie-a corners +1.05 (n = 50,
  z = 2.51, held 4th time); premier-league shots on target +0.78 (n = 59, z = 2.22); [take80] goals 81% of 484
  (given 85%), z = −2.31 (first time held; no non-owner setting to test yet). Good news held: [error] shots better
  than league averages by 0.29 (n = 534, z = 2.78); goals by 0.05 (n = 534, z = 2.62). [views] shots (z = −2.65) is
  the 8 Dec line's target (on trial). Retest league-level biases once this season can be added to the backtest.
- 2026-12-08: still held, queued (one change per review; the shots-view line above took this week's change):
  [bias] bundesliga shots +3.18 (n = 36, z = 2.66); serie-a corners +1.18 (n = 40, z = 2.56, held 3rd time);
  ligue-1 shots +1.97 (n = 36, z = 2.18); premier-league shots on target +0.85 (n = 49, z = 2.11, held again);
  serie-a cards −0.62 (n = 36, z = −2.04); [take80] corners 78% of 310 (given 83%), z = −2.08 (nb_alpha refit
  already rejected 17 Nov; no new fix to test); [error] goals better than league averages by 0.04 (n = 400, z = 2.08:
  good news, nothing to fix). [adjust] cards (n = 325, z = −3.49), momentum on cards (z = −3.29) and referee on
  cards (z = −2.93) are the on-trial change's target (see changelog; most of these 325 matches predate the 1 Dec change).
- 2026-12-01: [views] shots: lean right 47 of 117 (40%), z = −2.13, HELD (WATCH 24 Nov, 23 of 60). Route: a line
  in "For the subjective view". Not written this week (one change per review; the cards fix had the larger |z|).
  Queued: if it still holds next review, add the line.
- 2026-12-01: [bias] premier-league shots_on_target: actual − expected +1.21 (n = 30, z = 2.52), HELD (WATCH 24 Nov).
  Queued (one change per review); route would be a rating/tuning setting through the gate.
- 2026-12-01: [bias] serie-a corners: actual − expected +1.20 (n = 30, z = 2.09), HELD. Queued, same route.
- 2026-11-24: [take80] corners: 80% takes came true 74% of 91 (given 83%), z = −2.23, HELD (WATCH on 17 Nov).
  Misses on both sides (under 39/51, over 32/40 in calls.json), so the spread looks too narrow live, not a bias.
  The only non-owner fix (refit `nb_alpha`) was tested on 17 Nov and rejected: on 2025-26 (3,357 matches) the
  current spread is already right, and a rerun on the same seasons gives the same values. No change; retest the
  refit once this season's matches can be added to the backtest. No owner proposal: the backtest includes the
  owner's 2x and is calibrated, so there is no evidence the 2x causes it.
- 2026-11-24: [adjust_kind] missing on goals: the number got closer by 0.02 per match (n = 126, z = 2.12), HELD.
  Working as intended; no change needed.

## Watching (not acted on yet)
- 2026-12-29 (interactive session): missing players only move goals and win chances in the numbers. Measured on this
  season's line-ups (977 matches, on top of the new model): a team without players worth 20% of its goals scored about
  13% fewer (z = 3.2), took 4% fewer shots (z = 2.4) and 7% fewer on target (z = 1.8); corners (z = 1.0) and cards
  (z = 1.1) unclear. One season only, so no change to the model: test it again when a second season of line-ups exists.
- 2026-12-29: WATCH: [views] shots lean right 66 of 156 (42%, z = −1.92, down from SIGNAL; the 8 Dec line's target,
  kept); [take] shots on target −0.05 vs the numbers (n = 143, z = −1.5); [take] cards +0.05 better (n = 53, z = 1.88);
  derby on cards hurt 0.44 (n = 16); [error] cards 0.05 worse than league averages (n = 578, z = −1.72, was NOISE);
  serie-a shots on target +0.91 and shots +1.32 (n = 60); ligue-1 corners +0.94 (n = 45); goals higher than expected in
  bundesliga (+0.44), primeira-liga (+0.39), europa-league (+0.38), serie-a (+0.35).
- 2026-12-22: WATCH: [take] shots on target −0.05 vs the numbers (n = 141, z = −1.58, was NOISE); [take] cards +0.05
  better (n = 53, z = 1.88); derby on cards hurt 0.44 (n = 16); serie-a shots on target +0.91 (n = 60, z = 2.0);
  premier-league goals +0.32 and shots +1.07 (n = 70); ligue-1 corners +0.94 (n = 45); europa-league goals +0.38.
- 2026-12-15: WATCH: [take] shots −0.17 (n = 109, z = −1.99, was SIGNAL); views on corners right 21 of 31 (z = 1.98);
  bundesliga shots on target +1.01 (n = 45); derby on cards hurt 0.44 (n = 16); ligue-1 corners +0.94 (n = 45),
  primeira-liga corners +0.95 (n = 35); serie-a shots +1.55 (n = 50); europa-league goals +0.38, bundesliga goals +0.46.
- 2026-12-08: [take] shots: take missed by 0.21 more than numbers (n = 107, z = −2.5), first-time SIGNAL (tied to the
  shots-view lesson above). [error] shots: numbers better than league averages by 0.26 (n = 400, z = 2.16), first time.
  WATCH: champions-league shots on target −2.43 (n = 18), goals −0.65 (n = 18); derby on cards hurt 0.53 (n = 13);
  europa-league shots +1.70 (n = 35, z = 1.95); bundesliga cards −0.59 (n = 31); goals 80% takes 81% of 350 (given 85%).
- 2026-12-01: [bias] champions-league shots on target −2.43 (n = 18, z = −3.28), goals −0.65 (n = 18); serie-a cards
  −0.97 (n = 26, z = −3.1, WATCH twice, n < 30); primeira-liga corners +1.34 (n = 17).
- 2026-12-01: [take80] corners 77% of 222 (given 83%), z = −1.99, back to WATCH (held 24 Nov). Cards takes now fine:
  85% of 217 (given 84%).
- 2026-12-01: [adjust_kind] h2h on goals helped by 0.02 per match (n = 134, z = 1.67), WATCH.
- 2026-11-24: [adjust] cards: adjustments hurt by 0.09 per match vs base (n = 119, z = −2.07), first-time SIGNAL;
  inside it momentum on cards (n = 107, z = −2.09) and referee on cards (n = 106, z = −2.02), also first-time.
  If it holds next week, the route is a "tuning" setting (form_k / referee_k for cards) through the gate; the
  owner's 2x amplifies these, so propose only if no tuning fix passes.
- 2026-11-24: [adjust_kind] h2h on goals helped by 0.03 per match (n = 92, z = 2.25), first-time SIGNAL.
- 2026-11-24: [take80] cards: 77% of 92 (given 84%), z = −1.72, down from SIGNAL to WATCH.
- 2026-11-24: [views] shots: lean right 23 of 60 (38%), z = −1.81. WATCH; for the view lessons it needs to hold.
- 2026-11-24: [bias] serie-a cards −1.40 (n = 16), la-liga goals −0.60 (n = 20, WATCH twice), premier-league shots on target +1.44 (n = 20).
- 2026-11-17: [take80] cards: 80% takes came true 65% of 31 times (given 84%), z = −3.0. First-time SIGNAL; act
  if it holds at the next review. Possible cause to test then: count spreads (`nb_alpha`) were fitted before
  the owner's 2x amplification.
- 2026-11-17: [take80] corners: 70% of 23 (given 83%), z = −1.63. Same direction as cards.
- 2026-11-17: [adjust_kind] momentum on goals helped by 0.04 per match (n = 44, z = 2.22). Tiny effect.
- 2026-11-17: [bias] la-liga goals −1.08 (n = 10), premier-league corners −1.55 (n = 10), conference-league goals −0.60 (n = 18).

## Applied (see changelog.md)
- 2026-12-08 (KEPT 22 Dec): [views] shots (n = 144, z = −2.83, held): line added to "For the subjective view" (lean lower on shots
  only with a concrete new fact). Check: the views-on-shots finding at the next 2 reviews (15 and 22 Dec).
- 2026-12-01 (KEPT 15 Dec): [adjust] cards: adjustments hurt by 0.08 per match vs base (n = 244, z = −2.76), HELD (SIGNAL 24 Nov,
  n = 119, z = −2.07); inside it momentum on cards (n = 226, z = −2.68) and referee on cards (n = 210, z = −2.51).
  Fix: cards momentum and referee strengths refitted on 2024-25 WITH the owner's 2x on (the tuner had fitted them
  without it): form_k cards 32 → 64, referee_k 30 → 60. Owner's 2x untouched. On trial.

## Rejected (tested, did not help)
- 2026-11-17: refit the count spread (`nb_alpha`) with the owner's 2x on, fitted on 2024-25, judged on 2025-26
  (3,357 matches). Cards: 80% takes came true 84.1% (given 83.7%) now vs 84.2% refit; log loss 2.1858 now vs
  2.1862 refit (worse). Corners, shots, shots on target: same picture. The spread is already right on a full
  season, so the live cards miss (65% of 31) is not a spread problem; keep watching it (small sample, or
  something this season the backtest lacks: team news, subjective views).
