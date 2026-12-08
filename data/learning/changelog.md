# Changes made from lessons

One entry per change: date; finding (kind/key, n, z); change (file, old -> new); backtest before/after;
status (on trial / kept / reverted); check (target finding at the next 2 reviews).

- 2026-12-08 — **on trial**. Finding: [views] shots, lean right 55 of 144 (38%), z = −2.83, HELD (SIGNAL 1 Dec).
  Change: a line in lessons.md "For the subjective view" (route for view lessons; no model setting touched):
  don't lean lower on shots without a concrete new fact (lower leans were wrong 75 of 121). Check: the views-on-shots
  finding and [take] shots at the next 2 reviews (15 and 22 Dec 2026).
- 2026-12-01 — **on trial** (check 1 of 2 on 8 Dec: live, model 3 — which has this change — beats model 2 on cards,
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
- 2026-11-17 and 2026-11-24 reviews: no change (nothing held / no fix passed).
