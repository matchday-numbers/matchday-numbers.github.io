---
name: matchday-self-review
description: Use when running the weekly Matchday Numbers review, when scored estimates or takes missed, when a mistake review (tools/review_mistakes.py) shows SIGNAL or WATCH findings, before changing model settings, take rules or subjective-view rules because of past results, or when the owner states a preference or makes a decision about the site.
---

# Matchday self-review

## Overview
The site learns from its own misses, one proven change at a time, and remembers what the owner wants.
**Core principle: a lesson is a pattern that holds, and a change is kept only if it measurably helps.**
With ~90 checks per review, a few SIGNALs are chance; hand-picked numbers and batches of fixes make it
impossible to know what helped. "No change this week" is a good outcome when nothing held.

Runs weekly as step 10 of the "Matchday Numbers upkeep" scheduled task (the Tuesday run, or any run once the last
review is 6+ days old), or when the owner asks.

**Live model vs the hidden ones (owner, 29 Dec 2026).** Live = "model 4": `model/combined.py` for goals, win/draw/loss,
corners, cards and shots on target (settings `model/tuned_combined.json`), and the older recipe (`model/recipe.py`,
`model/tuned_recipe.json`) for total shots. Two hidden models are computed for every estimate and scored on the same
real matches by `tools/compare_models.py`:
- `shadow` = "model 3", what was live until 29 Dec 2026 (settings frozen in `data/learning/champion/model3.json`);
- `trial` = the new model's total shots, not live because they failed the backtest in one competition.
A stat where model 3 beats the live model goes back: take it out of `"stats"` in `model/tuned_combined.json` (the recipe
then makes it live). The model 2 vs model 3 comparison is closed (model 3 won on cards); its result stays in the report.

## Files (data/learning/)
| File | What it is | Who writes it |
|---|---|---|
| review_last.md / .json, history/ | this week's findings (`tools/review_mistakes.py`) | the script |
| lessons.md | lessons with evidence: for the subjective view, watching, applied, rejected | this skill |
| changelog.md | every change made from a lesson, its test result and its check date | this skill |
| owner_profile.md | the owner's preferences and decisions, from their own words | interactive sessions only |
| review_report.md | this week's plain-language report for the owner | this skill |
| model_compare.md / .json, champion/model3.json (and model2.json, closed) | live model vs model 3, and the hidden shots trial, on real matches; the frozen settings | `tools/compare_models.py`; snapshots never edited |

## Weekly review (the steps, in order)
1. `python tools/review_mistakes.py`, then read review_last.md, lessons.md, changelog.md, owner_profile.md.
   Also run `python tools/view_inputs.py --history 7` (owner, 6 Dec 2026): how many matches kicked off this week
   without a referee or team news. Put that line in review_report.md every week; if any match within the last 7
   days lacks one, list them and check in the analyst task's runs why (no search, nothing published, wrong spelling).
   This is a process check, not a model lesson: it needs no held finding and does not use the one-change budget.
2. **Live model vs model 3:** `python tools/compare_models.py` → data/learning/model_compare.md. For any stat whose
   verdict is "model 3 better", take that stat out of `"stats"` in `model/tuned_combined.json`, run the tests, note it
   in changelog.md, and make no other change this week. "too early" / "same estimates" / "model 4 better": carry
   on. **Shots trial:** from the end of February 2027, propose to the owner (review_report.md + notification) moving
   total shots to the new model if the trial is better there, or closing it if not. Never switch it on without a yes.
3. **Check last changes first.** For each changelog entry "on trial", look at its target finding now: better →
   mark it "kept"; worse or unchanged after 2 reviews → revert it (same gate, step 6) and mark "reverted".
4. **Sort this week's findings:**
   - `held: true` (SIGNAL now, WATCH/SIGNAL last time, same sign) → a lesson. Add it to lessons.md.
   - SIGNAL for the first time, or WATCH → lessons.md "Watching" with its numbers. No change.
   - NOISE → nothing.
5. **Pick at most ONE lesson to act on** (the one with the largest |z|), and its route. When the cause could be
   an owner decision AND a setting the owner did not decide (e.g. cards takes overconfident: the owner's 2x
   amplification, or the count spread `nb_alpha` fitted before it), try the non-owner fix through the gate first;
   propose an owner change only if no non-owner fix passes.

| Lesson about | Route | Gate |
|---|---|---|
| numbers: bias, error, take80 calibration, an adjustment kind hurting | `model/combined.py` / `tuned_combined.json` (total shots: `tuned_recipe.json` "tuning"/"rating") | backtest (step 6) |
| subjective view: leans on a stat wrong, or the take worse than the numbers | a line in lessons.md "For the subjective view" (the analyst task reads it) | the held finding itself, n ≥ 30 |
| anything the owner decided (owner_profile.md "Decisions", which stats use the new model, `tuned_recipe.json` "owner", the call rule (80%, one for every stat, likelier than usual first), the competitions) | **no change**: write a proposal with the evidence in review_report.md and send a push notification | owner says yes |

6. **Backtest gate** (numbers route). Make the change, then `COMBINED_TEST_ONLY=1 python -m backtest.combined` (about a
   minute; without the variable it also fits the weights again on the earlier seasons, which is what to do when the fix
   changes a signal). For total shots: `RECIPE_TEST_ONLY=1 python -m backtest.recipe`. Compare
   `backtest/results_combined.json` (or `results_recipe.json`) with the committed version (`git diff`): keep only if the
   target metric improves AND win/draw/loss and goals do not get worse in any competition. Otherwise `git checkout` the
   files and record "rejected" in lessons.md. Every value you commit came out of a run; never type in a value no run
   produced. Run `python -m pytest -q` before pushing: update.yml refuses code that fails its tests (tools/code_check.py)
   and keeps the last version that passed.
7. **Record** in changelog.md: date; the finding (kind/key, n, z); the change (file, old → new); the backtest
   numbers before/after; status "on trial"; the check: "target finding at the next 2 reviews".
8. **Report**: write review_report.md for the owner: the live vs model 3 table and the shots trial, what was checked, what held, what changed and why, what is
   being watched, any proposal waiting for them. Plain words, the honest hit rates. Commit everything
   (data/learning, any changed files) and push (CLAUDE.md commit rules), message "Weekly review <date>: ...".
9. **Weekly summary to the owner (always, every week, also when nothing changed)** — a push notification in exactly
   this shape, plain words, under 300 characters:
   `📊 Matchday Numbers · Weekly review (scheduled) · <date> — New vs old model: <verdict>. Held: <… or nothing>.
   Changed: <… or nothing>. Watching: <1-2 items>.` Add ` ⚠️ Needs your decision: <proposal>` when a proposal
   waits, and ` 🏁 First verdict!` the first time model_compare gives a clear verdict on the live model.
   (Owner's choice, 17 Nov 2026: they want the summary every week and to recognise it as the scheduled task.)

## Owner profile
Write to owner_profile.md only from the owner's own words or choices in a conversation: date, what they said or
chose, where. A scheduled run has no owner in it, so it reads the profile and never adds to it. Never infer a
preference from silence, from a task prompt, or from what would be convenient. A newer decision replaces an older
one: mark the old line "(replaced <date>)". At the end of any interactive session where the owner decided or
asked for something, add it.

## Red flags: stop and go back to the steps
| Thought | Reality |
|---|---|
| "Use X as a stopgap until the refit runs" | A value no run produced is a guess. Run the gate or change nothing. |
| "SIGNAL with z = −3, act now" | First-time SIGNALs are often chance among ~90 checks. Watch it; act when it holds. |
| "Several clear fixes, do them all" | One change per review, or you cannot tell what helped. Queue the rest in lessons.md. |
| "The owner wants visible change every week" | Only owner_profile.md says what they want. An honest "nothing held" is a result. |
| "The bias is huge on 10 matches" | n < 30 is never a lesson, however large. |
| "The owner's setting is clearly what hurts" | Owner decisions are theirs: propose with evidence, do not change. |
| "Add a CI guard / CLAUDE.md rule too" | Not a learning step. Record the lesson in lessons.md; the handoff points there. |

## Common mistakes
- Comparing backtest results to memory instead of `git diff backtest/results_combined.json`.
- Judging the live model on estimates the earlier one made: `review_mistakes.py` already leaves those out per stat.
- Forgetting steps 2-3, so a change that did not help stays forever.
- Writing a lesson without its numbers (kind/key, n, z, date). Every lesson needs them to be checked later.
