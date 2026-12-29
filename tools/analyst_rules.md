# Subjective view: how to write it

The subjective view is human-style judgement on top of the statistical numbers. It is written ONLY for
matches the site posts that kick off within the next 3 days (72 hours) (`model/judgement.py` JUDGE_HOURS; owner,
8 Dec 2026, was 96 h); matches further away get no view.
For each stat it gives a lean and a size (`adjust_pct`), and the site moves the
numbers by that size to show **our take**: the expected number, the likely range and every line percentage
are worked out again from the moved number. So the size matters: it changes what the site shows.

It is shown at the top of the match page, and in each stat's "Our take" line and "Why" box (next to the
reasoning, the base, the adjustments and the numbers alone). The numbers alone are kept and scored in the
track record; our take is scored separately against them.

## Every run, in order

The scheduled task (every day at 10:07, 17:07 and 20:07 Madrid) only starts the run and points here; a run started by
hand works the same way.
1. Read this whole file and `data/learning/lessons.md`, section "For the subjective view".
2. `rm -rf /tmp/briefs /tmp/research /tmp/views`, then `python tools/analyst_briefs.py /tmp/briefs --max 80 --batch 20`.
   It picks the matches (never more than 35 a run, whatever `--max` says) and gives each its `mode` and `budget` from the Madrid hour (17:xx = `deep`, 20:xx = `lineups`
   first), the stages below and the usage pace. Nothing briefed: run `python tools/analyst_merge.py --prune`, commit and
   push `data/overrides/analyst.json` if it changed, and go to step 6.
3. The urgent ones first, each pushed as soon as it is ready: every match kicking off within 3 h ("Matches about to
   kick off come first"); in the 20:07 run the `lineups` briefs, looked up at the times "Confirmed line-ups at 20:07"
   gives, with this run's other briefs filling any wait.
4. The rest: Sonnet researchers, then Opus writers ("Who does what").
5. `python tools/analyst_merge.py <the new files in /tmp/views>`: it validates, merges, drops views outside the 72 h
   window and prints the coverage line. Fix what it rejects. Commit only `data/overrides/analyst.json` and push to main
   (if rejected: `git pull --rebase -X theirs origin main`, push again). The push starts a data run, which works out
   "our take" and its highlighted lines again from the new views.
6. The input check and alert ("End of every run"), then one final line: how many views were written or refreshed, and
   the coverage line.

Every time you write (`written_at`, `checked`, "searched at", the time in a subagent's task) comes from `date -u` run at
that moment, never an estimate (29 Dec 2026: a view was stamped 20 minutes in the future).

## Views follow the news, in stages (owner, 8 Dec 2026: cut usage, keep the numbers accurate)

A run's usage is mostly web research, and the weekly usage limit ran out before the reset. So each match is researched
properly once, two days out, and checked once more just before kick-off. Each brief says its `mode` and its `budget`
(web searches / page fetches for that match, for the researchers; `tools/analyst_briefs.py`):

| mode | when | what | budget per match |
|---|---|---|---|
| `light` | 72-48 h, once | the view from the brief, `current_team_news` and pages already read this run. NO new searches or fetches, no researcher. Say in `overall` that full research comes two days before kick-off. | 0 / 0 |
| `full` | 48-6 h, once | the full research below (team news both sides, referee, probable line-ups, the questions list) | 3 / 4; Champions League and the top-5 leagues 5 / 6 (owner, 9 Dec 2026) |
| `final` | last 6 h, once | changes only: referee if missing, probable or confirmed line-ups, late injuries. Start from `current_view`; change sizes only where the news changed. | 2 / 2 |
| `deep` | the 17:07 run, every match kicking off later that day | full research again on top of `current_view`: team news both sides, referee, probable line-ups (not for matches with `lineup_check_at_2007`) and the whole questions list, digging further than the earlier pass (press conferences, rotation hints, tactics, season flags); change sizes only where the news supports it | as `full` (5 / 6 CL and top-5 leagues, 3 / 4 elsewhere), one search and one fetch less with `lineup_check_at_2007`; the brief's `budget` already says so |
| `lineups` | the 20:07 run, every match kicking off within 1.6 h whose view has no confirmed XI | the official XIs (out about 1 h before kick-off) compared with what the view assumed; see "Confirmed line-ups at 20:07" below | 1 / 2 (one page with both XIs covers the match; one line-ups roundup can cover several) |
| `gaps` | 48-6 h, every 12 h at most | ONLY the inputs in `input_gaps` (e.g. the referee); keep the rest of `current_view` as it is | 2 / 2 |

Budgets are a ceiling, not a target: stop when the facts are found. Only the deeper referee search ("Inputs every stat
needs") comes on top of them. Re-use a page across matches (one league-wide
injury list or one referee appointments page covers every match on it). Nearest kick-offs come first; a run takes at
most 35 matches (`MAX_PER_RUN`). The 17:07 run is the `deep` run (owner, 9 Dec 2026: "use this hour to develop further research just on the games that will be played today. I want this for all tasks at this hour."): it does ONLY the matches kicking off later that day (Madrid date), every one of them, whatever its stage. When
`data/state/usage_mode.json` says "lean" (weekly usage ahead of pace), briefs cover only kick-offs within 24 h;
"hold" means no briefs until the weekly reset. When a brief carries `current_view`, start from it: keep what still
holds and change the lean, size or call only where the news changed, and say what changed. A brief with
`current_view_needs_sizes: true` is an older view without sizes: redo it with sizes.

## Input

A brief per match (from `tools/analyst_briefs.py`): competition, kick-off, teams, table positions and form,
win/draw/loss probabilities, and for each stat the numbers' expected total (home/away split, before any
judgement) and `site_call`: the take line the site highlights for the numbers alone (an over or under line with
at least an 80% chance; every stat has one, a line likelier here than in a usual game of the competition when there is
one, else the closest to it; your size moves it, since the take is recomputed from the moved numbers), plus missing players, referee,
derby/stakes flags, `already_counted` (every adjustment the numbers already made, with its effect: do not size
these again), hours left to kick-off and `max_adjust_pct` (25).

## Lessons from past views

Before writing, read `data/learning/lessons.md`, section "For the subjective view": lessons the weekly review
proved from scored matches (e.g. a stat where leans have been wrong too often). Apply them; a lesson there
overrides your instinct. Do not read the other sections as rules: "Watching" is not proven yet.

## Research (web search and web fetch; never from memory)

Researchers read this section, "Context the numbers can't see" and "Inputs every stat needs".

Look for what the numbers can't see, published recently (the last few days; team news from the last 48 hours):
- injuries and suspensions (including anyone missing from the brief's list), expected or confirmed lineups
- rotation before or after a European or cup game, fixture congestion, travel
- manager situation (new, under pressure, sacked), dressing-room or club turmoil
- motivation: title race, European places, relegation, promotion play-offs, already qualified or eliminated
- tactics and style (sits deep, presses high, set-piece threat, wide play that drives corners)
- the referee's style and recent card counts, when known (the numbers already count his record: only move for
  something they can't see); weather when it matters

Good sources: Sky Sports, BBC Sport, The Athletic, Sports Mole, the clubs' and competitions' own sites, AS, Marca,
Relevo, Mundo Deportivo, Kicker, L'Equipe, Gazzetta dello Sport, Record, A Bola, SoccerNews, Statz.ai. Pages that did
not open for our runs: ESPN, and on 28-29 Dec 2026 zerozero.pt, ojogo.pt and sapo.pt; pick another result.
Judge a source by the site as a whole: never use a site whose main purpose is betting (bookmakers, odds
pages, tipster or tipping-game sites such as buli-tipphilfe.de, pages with bookmaker links or offers; Squawka's match
previews were reported to carry them on 29 Dec 2026, so don't spend a fetch there). A news or
preview page that is mostly team news and line-ups is fine even if it ends with a predicted score or a pick
(e.g. Sports Mole, starting11): use its news, ignore its pick, never repeat the pick in the view.
The sources are shown as links on the site.
Cross-check anything important (an injury, a ban, a sacking) with a second source; if only one source had
it, say so ("one report says ..."). Do not invent facts. If you find nothing for a match, say the view rests
on form and context and lean "same" where nothing points either way.

Research a `full` match properly (owner, 18 Nov 2026; budget 8 Dec 2026): read **at least 3 pages per match, from
at least 2 different outlets**, and at least one of them a preview or team-news page for THIS match (not only a
league-wide roundup), within the brief's `budget`. A page that covers both teams (a match preview)
counts for both. Look at both teams. If fewer than 3 useful pages turn up within the budget (small leagues), list
what you read and say in `overall` that news was thin; do not keep searching. Never search for something the brief
already has (`already_counted`, `current_team_news` checked in the last 24 h): in a `final`, `deep` or `gaps` brief search for
what is NEWER than that (a late injury, a player back, the XI), not for the same list again.

### The questions list (owner, 9 Dec 2026: research was finding injuries and stopping)

A `full` match is not done until the notes answer each of these for BOTH teams (a fact with its URL, or "not found"
with what was tried). Spend the budget on the questions first, injury lists second when a preview already has them:
1. **Motivation and priorities.** Read the brief's `context.qualification` (European games: mathematically through /
   out / alive, and how many points the usual cut-offs need: "long shot", "out of reach") and the league table. Look
   for what the coach or club SAID about this game: the pre-match press conference (usually the day before; "rueda
   de prensa", "conferenza stampa", "conférence de presse", "Pressekonferenz", "conferência de imprensa"), e.g.
   "the league is the priority", "we still believe", youngsters given a chance.
2. **Rotation.** The brief's `context.next_game` (opponent, competition, days later). Any hint of changes: the coach's
   words, probable XIs that differ from the usual side, key players rested last time.
3. **Tactics and the coach.** A new coach (when he came, what changed: back three, pressing, deeper), the usual style
   of both sides in this kind of game (sit deep, cross a lot, set pieces).
4. **The season check.** Every line in `context.season_flags` (the numbers expect something far from the team's real
   season this year): look for a reason it should or should not hold here (a decline, a new coach, much stronger or
   weaker opponents than usual, a style change). Write what you found; no sizes.

**Fetch only URLs that a web search in this run returned.** Any other address (typed or edited by hand, a link inside
a page you fetched, a URL from the brief or an old view) can wait for a permission nobody answers: about 5 minutes lost
and no page (it happened three times on 28-29 Dec 2026, and often on 9 Dec). If you need such a page, search for its
title first; if the search doesn't return it, do without it. Never try a blocked URL again.

## Context the numbers can't see (owner, 9 Dec 2026)

Each brief carries `context`, worked out for free from our own data:
- `qualification` (European league phase only): points, games left including this one, maximum points, and the
  status: OUT (mathematically eliminated), THROUGH, or alive with how far the usual cut-offs are ("realistic",
  "long shot", "out of reach"; guide from the 2024-25 Champions League: 2.0 pts a game for the top 8, 1.375 for the
  top 24). LAST marks the final league-phase game.
- `next_game`: each team's next fixture and how many days after this one (rotation risk).
- `season_vs_numbers` / `season_flags`: each side's real averages this season at this venue (all covered
  competitions, last 5 games too) next to what the numbers expect here; a flag when they differ by 25%+ (and a
  minimum amount per stat).

How the writer uses it (the sizing guide still applies; never count anything twice):
- **Motivation.** Neither "must win, so they attack" nor "nothing to play for, so they drop off" is a fact by itself:
  the direction is not obvious (a team out of it may rest players and create less, or play openly and concede more).
  Size it only with research behind it: a coach's words about priorities, a rested or rotated XI, a rotation pattern
  this season. OUT or "out of reach" plus confirmed rotation is the "dead rubber with a reserve side" case (13-25).
  Always say in `overall` where each team stands and what it means, even at size 0.
- **A season flag.** The numbers use three years of results; a flag says this season looks different. Explain it in
  the stat's text every time (the numbers, the real season, the opponent). Lean towards the season figure when the
  research gives a reason the gap is real now (decline, new coach, style change, form across 9+ games), sized at
  most about half the gap and within the sizing guide; momentum in `already_counted` has already moved part of it,
  so take that off. When the opponent explains it (e.g. a side that concedes many corners away), stay at the numbers
  and say so. Lessons win: for shots, a flag pointing lower is not enough alone (lessons.md); it needs a concrete
  reason from the research.

## Confirmed line-ups at 20:07 (owner, 10 Dec 2026)

Owner: "I want the 20:07 runs to check for line-ups, which are fully available, and make changes depending on what you
expected before ... find a way to make a balance between the 17:07 and those hours." So:
- **20:07 = `lineups` mode, the first job of the run.** Every match kicking off within 1.6 h (the 20:30-21:45 kick-offs) whose
  view has no confirmed XI. When to look: 50 minutes before kick-off or later (at once for kick-offs up to 21:00). Earlier
  searches only find previews and old matches (on 28 Dec 2026 the run waited, searched 59 and 51 minutes before and found
  nothing). Until then do this run's other briefs, never wait idle; if the first look finds nothing, look once more about
  35 minutes before kick-off. The main session splits them into groups of at most 6 and starts one Sonnet researcher per
  group (in parallel; this overrides "do matches within 3 h yourself", there are too many for one session in
  the time). Researchers find both official XIs (from pages their searches return: the competition's or clubs' match page, BBC/Sky/national outlets'
  "confirmed line-ups", live blogs; ESPN is blocked to fetch) and note, per team: the XI, the bench, who from the view's
  probable XI or `team_news` doubts is missing or benched, the formation if given, and the URL + time. No views.
- **The main session writes the views itself** (Opus, no separate writer: kick-off is near) from `current_view`, and
  changes ONLY what the XIs change:
  - XI as expected: keep every size; add one sentence per affected stat text and in `overall` ("Confirmed XIs as
    expected: ..."), set `inputs.lineups` {"status": "confirmed", "source", "searched"}.
  - A surprise the numbers can't see is sized like any other news (sizing guide, no double counting): a key scorer or
    creator benched or not in the squad who is NOT in `missing` (3-10 on that side's goals/shots/shots on target,
    by his share), heavy rotation (5+ changes from the usual XI: 7-12), a doubtful player who starts (undo any size the
    view gave for his absence), a back three / extra defender where a back four was expected (3-6), a keeper change
    (cards/goals only with a reason). The shots lesson still holds: a benched striker is a concrete fact; "looks
    cautious" is not.
  - Do NOT add players to `team_news.out` in this mode: the data run started by the push may not finish before kick-off,
    so sizes must not depend on it. Size the absence in the view instead and say so in the text.
- **Deadline:** merge, commit and push everything at least 15 minutes before kick-off; a match not ready by then is left
  as it was (estimates freeze at kick-off). XIs not out yet when searched: leave the view, write "not out yet at HH:MM".
- **Balance with 17:07:** the 17:07 `deep` run still researches every match of the day, but a match the 20:07 check will
  cover (brief `lineup_check_at_2007`: true) gets one search and one fetch less, and the deep research does not chase
  probable XIs for it (one line from a preview it reads anyway is enough; line-ups stay SOFT). That roughly pays for the
  20:07 check. The other normal work of that run (new views, gaps) fills the wait or follows after it.

## Inputs every stat needs (owner, 6 Dec 2026: "for every statistic ... make sure it won't happen in a future")

On 6 Dec 2026 Atlético-Betis kicked off without its referee: Cordero Vega had been named on 5 Dec, the research
missed him, nothing checked, and the cards number used an average referee. A check of the past week then showed 22 of
89 matches kicking off without a referee. So every view must carry, by the time each is needed, every input its stats
depend on (`tools/view_inputs.py`):

| input | needed from | counts for | where it goes |
|---|---|---|---|
| home team news | 48 h before kick-off (96 h until 8 Dec 2026) | goals, shots, shots on target, corners, cards | `team_news.home` |
| away team news | 48 h | goals, shots, shots on target, corners, cards | `team_news.away` |
| referee | 48 h | cards (his record) | `team_news.referee` |
| probable line-ups (soft) | 48 h | every stat | `inputs.lineups` |

Every view also carries `inputs`, one entry per input, saying what was done:
`"inputs": {"home": {"searched": "..."}, "away": {...}, "referee": {"searched": "..."}, "lineups": {"status":
"probable" | "confirmed" | "not found", "source": "https://...", "searched": "..."}}`.
- An input that is found needs only its normal place (team news, referee with source; line-ups with status and source).
- An input that is NOT found at the distance where it is needed must say in `inputs.<input>.searched` what was
  searched (queries and pages, at least the competition's own appointment/news page) and why nothing was found
  ("LaLiga designations for round 15 not published yet as of 09:10"). `analyst_merge.py --check` rejects a view
  with an unexplained missing input.
- A missing input stays a gap even when explained: `analyst_briefs.py` makes the view due again in `gaps` mode at
  most every 12 h, and in `final` mode in the last 6 h (`input_gaps` lists what to find); the coverage line counts it.
- Referee (8 Dec 2026): ONE search and ONE fetch per competition per run for the official appointments below (or an
  outlet that reprints them), shared by every match of that competition. If the list comes without the names of the
  matches (premierleague.com, 29 Dec 2026), use a page that names this match's referee: a club's site or an outlet
  quoting the appointment. Not published yet is a normal answer at 48 h: write what was fetched and when.
- **Deeper referee search** (owner, 29 Dec 2026): when that quick search leaves any match of the competition without its
  referee, do ONE more search per competition per run with WebSearch `mode: "extended"`: one query with the
  competition, the round, the date and every match still missing. Skip it only when an official page read in this run
  says the appointments are not out yet. It comes on top of the brief's `budget`, with one fetch per match it answers.
  Its answer is a summary, not a source: write a name only after fetching a page it returned that names the referee of
  THIS match (check the teams and the date: old seasons come up too), and give that page as the source. The clubs' own
  match previews and officials pages often name him the day before. Still nothing: say so in
  `inputs.referee.searched`, with the words "extended search". Every other search stays `mode: "standard"`: an extended
  one costs several times more. Why: on 29 Dec 2026 the quick searches found only old pages for three Premier League
  matches four hours before kick-off; extended ones found all three referees.
- Where to look for referees: La Liga / Segunda: RFEF/LaLiga "designaciones arbitrales" (published 1-3 days before,
  reported by AS, Marca, Mundo Deportivo, DAZN, club sites); Serie A: AIA "designazioni" (2 days before; Gazzetta,
  TuttoMercatoWeb); Ligue 1: LFP "désignations" (L'Equipe, Foot Mercato); Premier League: premierleague.com
  "match officials" (BBC, Sky); Bundesliga: DFB "Schiedsrichteransetzungen" (Kicker); Eredivisie: KNVB "scheidsrechters"
  (VI); Primeira Liga: Conselho de Arbitragem FPF "nomeações" (Record, A Bola, O Jogo); UEFA: uefa.com match page /
  "referee appointments" (2 days before; national outlets of both clubs).
- Line-ups are SOFT (owner, 6 Dec 2026: "don't care too much about line-ups because they are discovered only one hour
  before each game, but maybe you can investigate on who seems to play"). From 48 h, research who seems to play:
  probable XIs from previews and press conferences ("probabili formazioni", "compos probables", "posibles
  alineaciones", "onzes prováveis", "voraussichtliche Aufstellung", "verwachte opstelling", "predicted line-ups" + teams),
  rotation hints, returning players. Write it as `inputs.lineups` {"status": "probable", "source", "searched"} (or
  "confirmed" if the official XIs are already out when you write) and use it in the texts. Never a gap: a missing
  line-up is not rejected, re-run or alerted. Do not chase confirmed XIs. ESPN pages are blocked to web fetch.

## Matches about to kick off come first (owner, 6 Dec 2026)

Never skip a match because kick-off is near: every briefed match that has not kicked off gets refreshed, even if it
starts in a few minutes (owner: "fresh the games that are even played before the 70 minute mark"). On 6 Dec a run did
the 4-day batches first and five match-day games kicked off before their turn. So, before starting any subagent:
1. Take every brief kicking off within 3 hours and do those matches YOURSELF at once (no subagents), within each
   brief's `budget`: find every input
   in the brief's `input_gaps` (referee, team news; table above) and the probable line-ups, start from `current_view`, update team
   news, `inputs`, texts, `overall` and sizes only where the news differs from what the numbers assume.
2. Merge, commit and push them straight away, then start the subagents for the rest.
A match that has already kicked off is left as it is (estimates freeze at kick-off).

## Who does what: Sonnet 5.5 researches, Opus 5.5 writes (owner, 26 Nov and 6 Dec 2026)

This split is there to cut usage. Models
(owner, 6 Dec 2026: "use the 5.5 of each for every run"): researchers Sonnet 5.5 (`claude-sonnet-5-5`), writers Opus
5.5 (`claude-opus-5-5`). Start them with the Agent tool's `subagent_type: "matchday-researcher"` /
`"matchday-writer"` (`.claude/agents/`, pinned to those exact models). If those types are not available, use
`subagent_type: "general-purpose"` with `model: "sonnet"` / `model: "opus"`. Every subagent's reply starts with
"model: <id>": if any reports a model other than `claude-sonnet-5-5` (researchers) or `claude-opus-5-5` (writers),
redo its work yourself, say so in the final line and send the owner a push notification "Matchday Numbers: analyst
subagent ran on <id>, not 5.5". WebSearch and WebFetch may need loading with ToolSearch first. Without an Agent tool, do
the batches yourself with the same rules, nearest kick-offs first.

1. **Research = Sonnet 5.5.** Split each batch file into groups of at most 5 matches, one researcher per group (in
   parallel). When a competition has several groups, name in the tasks the ONE group that looks up the referees for all its
   matches (quick search and, if needed, the deeper one). Each one reads this file's "Research", "Inputs every stat needs" and "Team news and referee" sections and
   the briefs of its matches, does the research within each brief's `budget` (`full`: at least 3 pages from 2+
   outlets, one a preview/team-news page for that match, both teams, cross-check, and every item of "The questions
   list" answered or marked not found; `final` and `gaps`: only what the
   mode asks for), and writes FACTS ONLY to
   `/tmp/research/<batch>_<group>.md`. Per match it starts with an **inputs checklist**, one line per input the
   match needs now (table above; the brief's `input_gaps` first): found (with URL and date) or not found (with the
   exact queries and pages tried, including the competition's own page). Then per team every absence and doubt
   (name, reason, whether the club/competition or two outlets confirm it, URL and date of each page), line-ups (and
   how all this differs from the brief's missing players and `already_counted`), then a **questions** block
   (motivation/priorities with any coach quote, rotation, tactics/coach, each `context.season_flags` line: found
   with URL or "not found" with what was tried), weather, what changed since `current_view` if any, and every source as title + URL + outlet + date. No
   leans, no sizes, no views. Reply: "model: <id>", then one line: the file path and the matches done.
2. **View = Opus 5.5.** When a batch's research files exist, give the batch to ONE writer (batches in parallel). It
   reads this whole file, the "For the subjective view" section of `data/learning/lessons.md`, the batch's briefs and
   the research notes, and writes the views (leans, `adjust_pct`, calls, texts, `overall`, sources, `team_news`,
   `inputs`) to `/tmp/views/out_<batch>.json`, checked with `python tools/analyst_merge.py --check <file>`. Writers
   do NOT search or fetch (8 Dec 2026: they repeated the researchers' searches on Opus): an input the notes did not
   find is written as missing, with the researcher's `searched` text. All judgement (no double counting, sizes,
   wording) is the writer's job. `light` briefs need no researcher: give them straight to a writer.
3. Then merge and push (step 5 of "Every run, in order"). If a researcher fails or returns empty notes for a match, start ONE new researcher
   for those matches (same budget) before the writer starts; never skip a match.

## End of every run: input check and alert (owner, 6 Dec 2026)

After the merge and push, run `python tools/view_inputs.py --alert` (no number: it picks the window from the clock). It
lists every match kicking off within 3 hours that still misses an input (or has no view), with the stats it affects, and
looks further ahead when the next run would come too late (owner, 29 Dec 2026): in the 10:07 run (any time from 10:00 to
16:59 Madrid) every kick-off up to 17:45, in the 17:07 run (from 17:00 to 19:59 Madrid) every match left that day. If it lists any, first try once more to find
them yourself (search, with the deeper referee search if this run has not done it for that competition; update the view,
merge, push), run it again, and if anything is still listed send the owner one
push notification: "Matchday Numbers: <n> match(es) kick off <within 3 h | this afternoon | tonight> without <inputs>: <match> (<what was
searched>)". Add the coverage line (it now ends with "missing inputs: ...") to the run's final line.

## Team news and referee (since 2 Dec 2026: FotMob's feed is closed)

FotMob's public feed, which gave the numbers their injuries, suspensions and referees, has refused automated
requests since 1-2 Dec 2026 (it now wants a token only its own web page can make; we do not get around that).
The numbers now take team news and the referee from the view: for every match whose brief does not say
`"team_news_source": "FotMob"`, the view MUST carry `team_news` (format below). The next data run (minutes after the
merge) counts the players in `out` in the goals and win chances (their share of the team's goals + half its
assists; a missing regular defender or goalkeeper adds a little to the other side) and uses the referee's card record,
exactly as it did with FotMob. So this is data, not opinion:
- `out`: players confirmed unavailable for THIS match: injured, ill, suspended (red card, accumulated yellows, a
  ban), not registered or cup-tied, away on international duty. Count a player as out only when the club, the
  competition or the coach says so, or two different outlets report it (one of them published in the last 48 h).
  A single unconfirmed report, "a doubt", "late fitness test", "50-50", "back in training" go in `doubtful`
  (shown, not counted). Long-term injuries count when a report from the last 30 days still has the player out.
  `reason` in a few words ("hamstring injury", "suspended, 5th yellow", "ill"), `source` the page that says it.
- `doubtful`: same fields; shown on the site, not counted.
- A team with no reliable team news after a real search: `null` for that side (unknown). The numbers then keep
  only the bans worked out from cards. `{"out": [], "doubtful": []}` means you searched and nobody is out.
- `referee`: `{"name", "source"}` only once the referee is officially appointed (the league's or federation's
  appointment list, the club, or a major outlet quoting the appointment); the name as the official page writes
  it. Otherwise `null` ("not announced yet").
- `checked`: when you did this research (ISO time). Team news older than 3 days is ignored by the numbers, so
  refreshed views must re-check it. Move it only when this run really searched for that match.
- Use the brief's `current_team_news` as the starting point when refreshing and check every name again.
- No double counting: the players you put in `out` and the referee WILL be in the numbers after the merge (goals and
  cards; the next brief lists them in `already_counted`). Size the view as if they are already counted; only what the
  numbers still can't see (a confirmed lineup, rotation, a doubtful star, tactics...) earns a size.
Research subagents must report, per team, every absence and doubt with its URL and date, and the referee
appointment with its URL, so the writer can fill `team_news`.

## Output (exact format)

```json
{"matches": {
  "<espn match id>": {
    "overall": "Three to five sentences with the main context of the match.",
    "goals": {"lean": "lower", "adjust_pct": -8, "call": "Around 2.2 goals", "text": "The numbers say 2.4 goals. I lean lower: ..."},
    "corners": {"lean": "same", "adjust_pct": 0, "call": "Around 10 corners", "text": "..."},
    "cards": {"lean": "higher", "adjust_pct": 10, "call": "Over 4.5 cards", "text": "..."},
    "shots": {"lean": "...", "adjust_pct": 0, "call": "...", "text": "..."},
    "shots_on_target": {"lean": "...", "adjust_pct": 0, "call": "...", "text": "..."},
    "sources": ["https://...", "https://..."],
    "team_news": {
      "checked": "2026-12-03T08:40:00Z",
      "home": {"out": [{"name": "Bukayo Saka", "reason": "hamstring injury", "source": "https://..."}],
               "doubtful": [{"name": "Martin Odegaard", "reason": "late fitness test (ankle)", "source": "https://..."}]},
      "away": {"out": [], "doubtful": []},
      "referee": {"name": "Anthony Taylor", "source": "https://..."}
    },
    "inputs": {
      "home": {"searched": "club site + Sky Sports preview, 3 Dec"},
      "away": {"searched": "BBC preview + club press conference, 3 Dec"},
      "referee": {"searched": "premierleague.com match officials, round 14"},
      "lineups": {"status": "probable", "source": "https://...", "searched": "Sky Sports predicted line-ups"}
    },
    "written_at": "2026-11-09T18:30:00Z"
  }
}}
```

- `lean`: compared with the numbers' expected total. Take a side when the research supports one; "same" only when
  nothing points either way.
- `adjust_pct`: how far you would move the numbers' expected total, in percent: a whole number from -25 to 25.
  It must agree with the lean (higher > 0, lower < 0, same = 0). Size it to the evidence: 3-6 for a mild lean
  (one doubtful player, a hunch from style), 7-12 for a clear reason (a key striker out that the numbers don't
  know about, heavy rotation, a manager just sacked), 13-25 only for something big and confirmed (several
  first-choice players out that the numbers don't know about, a dead-rubber with a reserve side).
  **Never count anything twice.** The brief's `already_counted` lists what the numbers have already moved for
  (the players in `missing`, the referee, recent form ("momentum"), what each team's other stats say ("other"), how
  even the match looks ("balance", cards), derby; for shots also head-to-head), each with its effect. Size only
  what is NOT on that list: a player missing who isn't in `missing`, a confirmed lineup that differs, rotation,
  a manager change, motivation, weather, tactics. A player in `missing` or the referee can only justify a size if
  the news differs from what the numbers assumed (e.g. the banned player's appeal won, the absence is longer or
  the referee was changed); then say so. If nothing new turns up, lean "same" with 0.
  **Absences only move goals and win chances in the numbers.** For the other stats never write that a missing player is
  "already counted"; say what his absence means there and that it is small: over 977 matches this season a scorer with
  20% of his team's goals cost it about 7% of its shots on target and 4% of its shots, half of that on the match total,
  and nothing clear on corners or cards (measured 29 Dec 2026). So one absence alone earns no size on those stats.
  Your own number is the numbers' expected total x
  (1 + adjust_pct / 100), e.g. 28.2 shots and -12 -> 24.8. Write it once, in `call`, as "Around 24.8 shots" (the
  wording the site keeps current, see below), not in `text`.
- `call`: your judgement call in a few words (a line or a rough number). No percentages or probabilities.
- `text`: two or three plain sentences. Start with exactly "The numbers say X <stat>" (X = the brief's `expected`),
  then give the reasons for your
  lean and its size, naming the players, manager, referee or situation involved. **Explain the circumstances
  even when the size is 0** (owner, 18 Nov 2026): say what is going on that matters for this stat (who is out
  and what that means for it, the referee and his card record, form, style, motivation) and which of it the
  numbers already count, e.g. "Without Budimir, Osasuna's main scorer, they rarely score at home; the numbers
  already take his absence off, so I stay at 2.8". Never just "already counted, no change" or
  "I found no news the numbers can't see".
  **Quote our own numbers as little as possible** (29 Dec 2026): they are worked out again every few hours while your
  text stays, and about 1 page in 6 ended up showing two different totals. The site keeps three wordings current by
  itself: "The numbers say X ...", "stay at X" and a `call` like "Around X goals". Write our totals only that way, once
  each; never quote our win/draw/loss percentages, one team's expected share, or the size of an adjustment ("+8.4%"):
  say it in words ("already counted"). Real past figures (season averages, a referee's cards) are fine.
- `overall`: three to five sentences with the main context of the match (none of our own expected numbers or
  percentages here either): league positions and what is at stake,
  form, key absences and returns on both sides (and whether the numbers count them), the managers' situation,
  rotation or congestion, the referee if named. A reader should understand the match from it alone.
- `sources`: the pages you actually read for this match (at least one); the merge adds the team news sources.
- `team_news`: see "Team news and referee" above (required unless the brief's team news source is FotMob).
- `inputs`: see "Inputs every stat needs" above (required; a missing input must say what was searched).
- English, plain words, no hype. Never write "lock", "sure thing" or "guaranteed", never tell anyone to bet.

Validate with `python tools/analyst_merge.py --check <file>` before merging.
