# Upkeep run — 2026-12-25 08:38–08:50 Madrid (Friday)

Previous report: 22 Dec 08:39 (3 days old, not stale). No weekly review today (review_last.json made 22 Dec, 3 days old).
GitHub job logs / workflow dispatch: not used (status from data/state/actions_status.json).

## Checked
- actions_status.json written 03:01 UTC (4.6 h before this run, over the usual 3.5 h; overnight timer slots are often
  late/skipped and the next one had not fired yet): last update runs all success (update + publish), none failed;
  tests latest success; live_site ok (live meta = committed meta 01:26 UTC).
- last_run.json (finished 03:02 UTC): only error the expected FotMob refusal (HTTP 403; calls.fotmob 0, still closed).
  Model 13,483 matches, 544 teams, referees_linked 8,029. 355 estimates made/updated, 621 frozen, 620 scored.
  team_news_linked 327.
- Leagues: all 8 have events (162–264), 0 single (La Liga 2), normal conflicts (3–17), predictions 27–59 each.
  CL/EL 144 events, 18 predictions each; UECL 0 predictions (no games within 31 days, expected).
- usual.json: all 11 comps, 261–671 games each; usual.json and calls.json in the latest data commit (bc80359);
  calls.json has the 21–22 Dec matches scored (e.g. Sporting–Estoril 5/5, Braga–Académico Viseu 3/5). meta.json 03:01 UTC.
- Take lines / shadow / calls: all 355 upcoming estimates have take_line ≥0.80 on every stat (numbers and take),
  a shadow and calls.
- Coverage: 11 of 11 matches within 72 h have a sized view. Missing inputs: referee for 6 Boxing Day PL matches,
  team news for Newcastle–Man City (light/full stages; due at the 10:07 analyst run). Within 96 h, 6 of 11 viewed
  estimates have team_news (source "news"); the other 5 are light views for 27 Dec (no research yet, expected).
  Usage mode normal (12%).
- Spot-check Hull–Liverpool: take adjust_pct (goals −3, rest 0) = view; the −3 rests on McBurnie/Ekitike, which are
  not in the adjustments (only Araujo and Gravenberch are): no double counting.
- Card bans: Wissa (Newcastle, 26 Dec), Colwill (Chelsea, 27 Dec), Eddy Doué (Santa Clara), Nacho Pérez / Boyomo
  (La Liga, 2 Jan), Juan Jesus (Torino): each the team's next match in that competition; rule OK.

## Fixed
Nothing needed fixing.
