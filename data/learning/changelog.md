# Changes made from lessons

One entry per change: date; finding (kind/key, n, z); change (file, old -> new); backtest before/after;
status (on trial / kept / reverted); check (target finding at the next 2 reviews).

- 2026-12-29 — **owner decision, on trial**: new model (`model/combined.py`, "model 4") live for goals, win/draw/loss,
  corners, cards and shots on target; total shots stay on the recipe. Not a weekly-review change: evaluated in a session
  at the owner's request. Backtest (weights from 2023-24 and 2024-25, tested once on 2025-26, 3,357 matches), error new /
  old / plain averages: goals 1.6610 / 1.6749 / 1.7588, corners 0.6442 / 0.6500 / 0.6496, cards 0.6052 / 0.6143 / 0.6259,
  shots on target 0.5916 / 0.5958 / 0.6061; win/draw/loss Brier better than the old model in all 11 competitions. Small
  losses: goals objective in the Champions League −0.4%, shots on target in Segunda −0.5%. The previous live model
  ("model 3", settings frozen in champion/model3.json) runs in the shadow; the new shots run hidden as `trial`.
  Check: `tools/compare_models.py` every week. A stat where it says "model 3 better" goes back to the recipe (take it
  out of "stats" in model/tuned_combined.json).
- 2026-12-29 — **owner decision**: a call must also be at least 1 point likelier than in a usual game of the competition
  (`model/usual.py` MIN_EDGE). On 634 scored matches the old rule was right 83.3% (usual 78.4%) and 12.6% of its calls
  were less likely than usual; the new one 82.8% (usual 77.1%) and none.
- 2026-12-08 — **kept** (check 2 of 2 on 22 Dec: since 15 Dec the views leaned on shots 7 more times, all right ([views] shots overall 64 of 153, 42%, was 57 of 146; still SIGNAL only because of the pre-8 Dec views); [take] shots fell to NOISE (−0.10, n = 116, z = −1.18; was −0.21 SIGNAL 8 Dec, −0.17 WATCH 15 Dec).) Earlier: (check 1 of 2 on 15 Dec: improving. Since 9 Dec the views leaned on shots only 2 times in
  125 scored matches, both right; [views] shots overall 57 of 146 (39%), still SIGNAL on the old views; [take] shots
  down from SIGNAL −0.21 to WATCH −0.17, n = 109, z = −1.99. Decide 22 Dec). Finding: [views] shots, lean right 55 of 144 (38%), z = −2.83, HELD (SIGNAL 1 Dec).
  Change: a line in lessons.md "For the subjective view" (route for view lessons; no model setting touched):
  don't lean lower on shots without a concrete new fact (lower leans were wrong 75 of 121). Check: the views-on-shots
  finding and [take] shots at the next 2 reviews (15 and 22 Dec 2026).
- 2026-12-01 — **kept** (check 2 of 2 on 15 Dec: live, model 3 beats model 2 on cards, miss 0.023 smaller per match,
  z = 2.07, n = 210; cards 80% takes 83.8% vs 81.4%. On matches estimated after the change (221 scored, from 2 Dec)
  the [adjust] cards finding fell from −0.08 to −0.03 per match, z = −1.77 (no longer a SIGNAL); momentum on cards
  −0.04 (z = −1.79), referee on cards −0.05 (z = −1.63); cards 80% takes came true 84% of 209 (given 84%). The
  whole-season finding is still SIGNAL (−0.06, n = 453, z = −3.31) because of the pre-change matches.)
  Earlier: (check 1 of 2 on 8 Dec: live, model 3 — which has this change — beats model 2 on cards,
  miss 0.058 smaller per match, z = 3.46, n = 82; cards 80% takes 82.9% vs 78.0%. The review's [adjust] cards finding
  is unchanged at −0.08 (n = 325, z = −3.49), but most of those matches were estimated before 1 Dec. Decide on
  15 Dec with the post-change matches). Finding: [adjust] cards, adjustments hurt by 0.08 per match vs the base alone (n = 244,
  z = −2.76; held since 24 Nov), driven by momentum on cards (n = 226, z = −2.68) and referee on cards (n = 210,
  z = −2.51). Change: model/tuned_recipe.json tuning.form_k.cards 32 → 64 and tuning.referee_k 30 → 60 (cards only;
  nb_alpha and the owner's adj_strength 2.05 unchanged). Where the values came from: the tuner's own grid
  (form_k 16/32/64/128 × referee_k 10/30/60) re-run on 2024-25 with the owner's 2x applied; best cards objective
  64/60 (0.6231 vs 0.6259 for the current 32/30). Backtest gate (2025-26, 3,357 matches, compared with a re-run of the
  old settings on the same data): cards objective 0.6197 → 0.6143, cards MAE 1.762 → 1.742, better in 10 of 11
  comps (Serie A +0.002 worse); win/draw/loss and goals identical in every competition. Model 3 now differs from
  model 2 (cards only), so compare_models will start scoring them. Check: the [adjust] cards finding and
  momentum/referee on cards at the next 2 reviews (8 and 15 Dec 2026); revert if not better.
- 2026-12-15, 2026-12-22 and 2026-12-29 reviews: no new change (nothing held had a testable setting).
- 2026-11-17 and 2026-11-24 reviews: no change (nothing held / no fix passed).
