# Upkeep run — 2026-12-04 08:38–08:50 Madrid (Friday)

Previous report: 2 Dec 15:35 (2 days old, not stale). Weekly review: not due (review_last.json made 1 Dec 07:40 UTC, 3 days old).
GitHub job logs / workflow dispatch: not used (no failures to read); status taken from data/state/actions_status.json.

**Checked**
- actions_status.json: written 04:39 UTC (3 h ago), no error. Last update runs all success (update + publish); tests latest success (2 Dec). live_site ok (live meta = committed meta, 02:43 UTC).
- last_run.json (finished 04:41 UTC): only error is the expected "fotmob refused us (HTTP 401)"; calls.fotmob 0 (FotMob still closed). Model 13,457 matches, 546 teams, referees_linked 7,826. 377 estimates made/updated, 324 frozen and scored. Usual rates: all 11 comps, 225–635 games each. Every league has events (108–264), predictions (18–60), cross-check conflicts 2–13 (mostly yellow-card counts, normal), single ≤1. meta.json updated_at 04:39 UTC.
- Estimates (377 upcoming, all made <6 h): 0 stats without a ≥80% take_line (stats and take), all have shadow (differs from model 2 because of the card-settings change on trial since 1 Dec, expected), all have calls. calls.json + usual.json in the 04:41 data commit; calls.json has matches through 3 Dec (Tottenham–Fulham 4/5).
- Views: coverage 74 of 77 posted matches within 96 h; 0 unsized; 6 due a match-day refresh (analyst task's next run 10:07). View adjust_pct = take adjust_pct on every match. 63 of 74 matches with a view have team_news from "news".
- Double-counting spot-check (Chelsea–Liverpool 5 Dec): goals −4 rests on Joao Pedro/Gakpo doubts (not in the missing list), shots −3 on short rest + Gravenberch (congestion/missing only applied to goals). No double counting. Small wording slip: cards text says "no referee is named" while the numbers carry a referee adjustment — not acted on (views are left alone).
- Card ban: Andorra–Oviedo (Segunda, 5 Dec) Lachhab yellow-card ban (5 yellows) — Oviedo/Andorra have no earlier unplayed Segunda fixture, rule OK.

**Found / fixed**: nothing broken; no changes made.
