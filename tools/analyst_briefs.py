"""Briefs for the subjective view: posted matches kicking off in the next 3 days (72 h) that need one.

  python tools/analyst_briefs.py OUTDIR [--max 80] [--window-hours 72] [--batch 20] [--only-within H] [--redo-hours H]

Writes OUTDIR/batch_XX.json (one competition per batch, at most --batch matches each) and prints a summary.
Views are written ONLY for matches kicking off within --window-hours (72 h, model/judgement.py JUDGE_HOURS).

Stages (owner, 8 Dec 2026: cut usage, keep the numbers accurate; replaces the 20 Nov tiers 6:3,24:6,48:12,96:24).
Each brief carries `mode` and `budget` (web searches / page fetches for that match, researchers only):
  light  72-48 h  written once when the match enters the window, NO new research: the brief, stored team news
                  and pages already read this run. Never refreshed in this stage.
  full   48-6 h   researched properly ONCE: due when the current view was written more than 48 h before kick-off.
  final  last 6 h changes only (referee, probable line-ups, late news): due once, when the view was written more
                  than 6 h before kick-off.
  gaps   48-6 h   a hard input (team news, referee; tools/view_inputs.py) still missing: only that input is
                  searched again, at most every GAP_RETRY_HOURS (was: every run, 3 a day).
Budget: full research 5 searches / 6 fetches in BIG_COMPS (Champions League + top-5 leagues), 3 / 4 elsewhere.
Each brief also has `context` (owner, 9 Dec 2026): European qualification status, each team's next game, and the
teams' real season averages vs the numbers with flags (tools/analyst_rules.md "Context the numbers can't see").
Priority: (0) no view / no sizes; (1) kick-off within 24 h; (2) the rest. Nearest kick-offs first.
--only-within H: brief only matches kicking off within H hours (manual use).
  deep   17:xx Madrid run only (DEEP_HOURS; or --deep): EVERY match kicking off later TODAY (Madrid date) gets full-depth
         research again (full budget, the whole questions list), whatever its stage and however fresh its view; no other
         matches that run (owner, 9 Dec 2026: "use this hour to develop further research just on the games that will be
         played today. I want this for all tasks at this hour."; replaces the 8 Dec rule "17:07 = kick-offs within 6 h").
  lineups 20:xx Madrid run only (LINEUP_HOURS): every match kicking off within LINEUP_WINDOW h (official XIs are out about
         1 h before kick-off) whose view has no confirmed XI yet: find both confirmed XIs, compare them with the probable
         XIs and team news the view assumed, and change sizes only for the surprises (owner, 10 Dec 2026: "the 20:07 runs
         check for line-ups ... and make changes depending on what you expected before"). Comes first in that run.
         To balance usage, the 17:xx deep run gives matches this check will cover (kick-off LINEUP_KO Madrid) one search
         and one fetch less and does not chase probable XIs for them.
Usage pace (data/state/usage_mode.json, written by the owner's 09:50 pace check): "lean" = only kick-off within 24 h;
"hold" = nothing (the weekly limit is nearly used up; resumes after the reset).
Rules: tools/analyst_rules.md.
"""
import argparse
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from model.judgement import JUDGE_HOURS, MAX_PCT  # noqa: E402
from model.core import TAKE_P  # noqa: E402
from model.usual import pick_take, rate  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import view_inputs  # noqa: E402
STATS = ["goals", "corners", "cards", "shots", "shots_on_target"]
LABEL = {"goals": "goals", "corners": "corners", "cards": "cards", "shots": "shots", "shots_on_target": "shots on target"}


def jload(path, default):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def ts(s):
    t = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)  # a time written without its zone counts as UTC


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def our_call(stat, s, usual_comp=None, comp_name="the competition"):
    """Same as the site: the take line, an over or under line with 80%+ chance (model/core.py take_line +
    model/usual.py pick_take; older estimates: the same rule over the shown lines), with how often games in the
    competition do the same."""
    lab = LABEL[stat]
    h = (usual_comp or {}).get(stat)
    cands = s.get("take_line")
    if cands is None:
        cands = {"over": None, "under": None}
        for line, p in (s.get("over_show") or s.get("over") or {}).items():
            for side, q in (("over", p), ("under", 1 - p)):
                if q >= TAKE_P - 1e-9 and (not cands[side] or q < cands[side]["p"]):
                    cands[side] = {"line": line, "p": q, "shown": True}
    tl = pick_take(cands, h)
    if not tl:
        if any(cands.values()):
            return f"none: no line at {round(TAKE_P * 100)}% or more is likelier here than in a usual {comp_name} game"
        return f"no line at {round(TAKE_P * 100)}% or more"
    out = f"{tl['side']} {tl['line']} {lab} ({round(tl['p'] * 100)}%"
    if h:
        r = rate(h, tl["line"])
        r = r if tl["side"] == "over" else 1 - r
        out += f"; {comp_name} games {'go over' if tl['side'] == 'over' else 'stay under'} {tl['line']} in {round(r * 100)}%"
    return out + ")"


MAX_PER_RUN = 35
FULL_FROM = 48       # hours before kick-off: full research once inside this
FINAL_FROM = 6       # hours before kick-off: final check once inside this
GAP_RETRY_HOURS = 12  # a view with a missing hard input is searched again (that input only) at most this often
BUDGET = {"light": {"searches": 0, "fetches": 0}, "full": {"searches": 3, "fetches": 4},
          "final": {"searches": 2, "fetches": 2}, "gaps": {"searches": 2, "fetches": 2},
          "deep": {"searches": 3, "fetches": 4}}
# Owner, 9 Dec 2026: a bigger research budget only where it matters most (replaces "same depth for all", 8 Dec)
BIG_COMPS = {"champions-league", "premier-league", "la-liga", "serie-a", "bundesliga", "ligue-1"}
BUDGET_BIG = {"full": {"searches": 5, "fetches": 6}, "deep": {"searches": 5, "fetches": 6}}
SLOT_ONLY_WITHIN = {}  # Madrid hour -> only kick-offs within N h (17: 6 from 8 Dec 2026 until 9 Dec, replaced by DEEP_HOURS)
DEEP_HOURS = {17}  # Madrid hour of the run -> `deep` research on today's matches only (owner, 9 Dec 2026)
# Owner, 10 Dec 2026: the 20:07 run checks the confirmed line-ups (out ~1 h before kick-off) of the evening matches
LINEUP_HOURS = {20}   # Madrid hour of the run -> `lineups` check first
LINEUP_WINDOW = 1.6   # hours: kick-offs this close get the check (20:09 run -> up to ~21:45)
LINEUP_KO = (20.25, 21.75)  # Madrid kick-off hours the 20:07 check covers; the 17:07 deep run trims their budget
BUDGET["lineups"] = {"searches": 1, "fetches": 2}
DEEP_TRIMMED = {"searches": -1, "fetches": -1}

# --- Context the numbers can't see, worked out for free (owner, 9 Dec 2026: "apply all these changes") ---
# European league phase: games per team, and a rough guide to the points needed (2024-25 Champions League, the
# first season of the format: 16 pts for 8th and 11 for 24th over 8 games = 2.0 and 1.375 per game).
EURO_ROUNDS = {"champions-league": 8, "europa-league": 8, "conference-league": 6}
GUIDE_PPG = {"top 8": 2.0, "top 24": 1.375}
# season check: flag a side whose real season average differs from the numbers by both of these
SEASON_MIN_GAMES = 4
SEASON_FLAG_PCT = 25
SEASON_FLAG_ABS = {"goals": 0.4, "corners": 1.5, "cards": 0.8, "shots": 3.0, "shots_on_target": 1.2}


def budget(mode, comp_key, lineup_later=False):
    b = dict((BUDGET_BIG.get(mode) if comp_key in BIG_COMPS else None) or BUDGET[mode])
    if mode == "deep" and lineup_later:  # the 20:07 run checks this match's XIs: no probable-XI hunt at 17:07
        b = {k: v + DEEP_TRIMMED[k] for k, v in b.items()}
    return b


def lineup_checked_later(ko_madrid):
    h = ko_madrid.hour + ko_madrid.minute / 60
    return LINEUP_KO[0] <= h <= LINEUP_KO[1]


def lineup_due(view, hours):
    """At the 20:xx run: a sized view of a match kicking off within LINEUP_WINDOW h with no confirmed XI yet."""
    if not view or hours > LINEUP_WINDOW:
        return False
    lu = ((view.get("inputs") or {}).get("lineups") or {})
    return lu.get("status") != "confirmed"


def euro_status(row, table, rounds):
    """Qualification picture for a European league-phase team: mathematically through / out / alive, plus how
    many points the usual cut-offs would need from the games left. Ties count against "sure" (no tie-breaks)."""
    left = max(rounds - row["p"], 0)
    mx = row["pts"] + 3 * left
    others = [r for r in table if r is not row]
    sure_above = sum(1 for r in others if r["pts"] > mx)  # finish above even if this team wins every game left
    can_reach = sum(1 for r in others if r["pts"] + 3 * max(rounds - r["p"], 0) >= row["pts"])
    if sure_above >= 24:
        status = "OUT (mathematically eliminated)"
    elif can_reach < 8:
        status = "THROUGH to the last 16 (top 8 sure)"
    elif can_reach < 24:
        status = "THROUGH to at least the play-offs (top 24 sure)" + ("; top 8 no longer possible" if sure_above >= 8 else "")
    else:
        status = "alive" + ("; top 8 no longer possible" if sure_above >= 8 else "")
    out = f"{row['pts']} pts, {left} game{'s' if left != 1 else ''} left incl. this one (max {mx}): {status}"
    if not status.startswith(("OUT", "THROUGH to the last")) and left:
        target = "top 24" if not status.startswith("THROUGH") else "top 8"
        if not (target == "top 8" and sure_above >= 8):
            need = -(-GUIDE_PPG[target] * rounds // 1) - row["pts"]
            if need > 0:
                hint = "out of reach" if need > 3 * left else "long shot" if need > 2 * left else "realistic"
                out += f"; the usual {target} total is about {int(need + row['pts'])} pts, so about {int(need)} from {3 * left} ({hint})"
            else:
                out += f"; already at the usual {target} total (about {int(need + row['pts'])} pts)"
    if left == 1:
        out += "; LAST league-phase game"
    return out


def next_game(slug, kickoff, names):
    """The team's next fixture after this one (rotation risk), from site/data/team/<slug>.json."""
    T = jload(os.path.join(ROOT, "site", "data", "team", f"{slug}.json"), {})
    ko = ts(kickoff)
    later = sorted((u for u in T.get("upcoming", []) if u.get("kickoff") and ts(u["kickoff"]) > ko), key=lambda u: u["kickoff"])
    if not later:
        return None
    u = later[0]
    home = u["home"]["slug"] == slug
    opp = u["away" if home else "home"]["name"]
    days = (ts(u["kickoff"]) - ko).total_seconds() / 86400
    when = ts(u["kickoff"]).astimezone(ZoneInfo("Europe/Madrid")).strftime("%a %d %b")
    return f"{when}: {'home to' if home else 'away at'} {opp} ({names.get(u.get('comp'), u.get('comp'))}), {days:.0f} days after this one"


def season_check(slug, venue, expected, season):
    """The team's real averages this season (all covered competitions) at this venue and over its last 5 games,
    next to what the numbers expect from it here. Returns (summary line, [flags])."""
    T = jload(os.path.join(ROOT, "site", "data", "team", f"{slug}.json"), {})
    start = f"20{season[:2]}-07-01" if season else "0000"
    log = [g for g in T.get("log", []) if (g.get("date") or "") >= start]
    at = [g for g in log if g.get("venue") == venue]
    last5 = log[-5:]
    name = T.get("name") or slug
    where = "at home" if venue == "H" else "away"
    parts, flags = [], []
    for s in STATS:
        vals = [g[s][0] for g in at if isinstance(g.get(s), list) and g[s][0] is not None]
        l5 = [g[s][0] for g in last5 if isinstance(g.get(s), list) and g[s][0] is not None]
        exp = expected[s]
        if len(vals) < SEASON_MIN_GAMES:
            continue
        avg = sum(vals) / len(vals)
        line = f"{LABEL[s]} {avg:.1f} {where} ({len(vals)} games)" + (f", last 5 {sum(l5) / len(l5):.1f}" if len(l5) >= 3 else "") + f" vs numbers {exp:.1f}"
        parts.append(line)
        if avg > 0 and abs(exp - avg) >= SEASON_FLAG_ABS[s] and abs(exp - avg) / avg * 100 >= SEASON_FLAG_PCT:
            flags.append(f"{name} {LABEL[s]}: the numbers expect {exp:.1f} here, {(exp / avg - 1) * 100:+.0f}% vs their real "
                         f"season {where} ({avg:.1f} in {len(vals)} games" + (f"; last 5 games {sum(l5) / len(l5):.1f})" if len(l5) >= 3 else ")"))
    return (f"{name}: " + "; ".join(parts)) if parts else f"{name}: fewer than {SEASON_MIN_GAMES} games {where} with stats this season", flags


def stage(hours):
    return "final" if hours <= FINAL_FROM else "full" if hours <= FULL_FROM else "light"


def plan(hours, view, age, written_before, gaps_now, redo_hours=None):
    """(mode, priority) for a match `hours` from kick-off, or None when nothing is due.
    written_before: how many hours before kick-off the current view was written."""
    sized = bool(view) and all(isinstance((view.get(s_) or {}).get("adjust_pct"), (int, float)) for s_ in STATS)
    st = stage(hours)
    prio = 1 if hours <= 24 else 2
    if view is None or not sized or age is None:
        return st, 0
    if redo_hours is not None and age >= redo_hours:
        return ("full" if st == "light" else st), prio
    if st == "final" and written_before > FINAL_FROM:
        return "final", prio
    if st == "full" and written_before > FULL_FROM:
        return "full", prio
    if st == "full" and "team_news" not in view:  # written before team news moved into the view (2 Dec 2026)
        return "full", prio
    if st != "light" and gaps_now and age >= GAP_RETRY_HOURS:
        return "gaps", prio
    return None


def usage_mode(now=None):
    """The owner's usage pace check (a task on their Mac, 09:50 and 16:50 Madrid) writes data/state/usage_mode.json.
    A setting older than 36 h is ignored (the Mac was off): back to normal."""
    m = jload(os.path.join(ROOT, "data", "state", "usage_mode.json"), {})
    try:
        if (now or datetime.now(timezone.utc)) - ts(m["set_at"]) > timedelta(hours=36):
            return "normal"
    except (KeyError, TypeError, ValueError):
        return "normal"
    return m.get("mode") if m.get("mode") in ("lean", "hold") else "normal"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir")
    ap.add_argument("--max", type=int, default=80)
    ap.add_argument("--window-hours", type=float, default=JUDGE_HOURS)
    ap.add_argument("--only-within", type=float, default=None,
                    help="only matches kicking off within this many hours (default: no limit)")
    ap.add_argument("--redo-hours", type=float, default=None, help="also redo any view at least this old (0 = all)")
    ap.add_argument("--batch", type=int, default=20)
    ap.add_argument("--deep", action="store_true", help="deep research on today's matches (default at the 17:xx Madrid run)")
    a = ap.parse_args()
    now = datetime.now(timezone.utc)
    madrid = ZoneInfo("Europe/Madrid")
    deep = a.deep or now.astimezone(madrid).hour in DEEP_HOURS
    lineup_run = now.astimezone(madrid).hour in LINEUP_HOURS
    only = a.only_within
    if only is None:
        only = SLOT_ONLY_WITHIN.get(now.astimezone(ZoneInfo("Europe/Madrid")).hour)
    pace = usage_mode(now)
    if pace == "hold":
        print("usage pace: hold (weekly limit nearly used up, data/state/usage_mode.json): no briefs this run")
        print(f"needing a view (kick-off within {a.window_hours:.0f} h): 0; briefed 0 in 0 batches")
        return
    if pace == "lean":
        only = min(only or 24, 24)
    meta = jload(os.path.join(ROOT, "site", "data", "meta.json"), {})
    season = meta.get("season")
    comp_names = {l["key"]: l["name"] for l in meta.get("leagues", [])}
    views = jload(os.path.join(ROOT, "data", "overrides", "analyst.json"), {}).get("matches", {})
    usual_rates = jload(os.path.join(ROOT, "site", "data", "usual.json"), {})  # model/usual.py, written by the pipeline
    need = []
    for lg in meta.get("leagues", []):
        L = jload(os.path.join(ROOT, "site", "data", f"league-{lg['key']}.json"), {})
        pos = {r["team"]["slug"]: r for r in L.get("table", [])}
        for u in L.get("upcoming", []):
            if not u.get("prediction"):
                continue
            ko = ts(u["kickoff"])
            if ko <= now:
                continue
            hours = (ko - now).total_seconds() / 3600
            if hours > a.window_hours:
                continue  # no subjective view until JUDGE_HOURS (3 days) before kick-off
            if only is not None and hours > only:
                continue
            if deep and ko.astimezone(madrid).date() != now.astimezone(madrid).date():
                continue  # the 17:xx run only does today's matches
            v = views.get(u["id"])
            age = (now - ts(v["written_at"])).total_seconds() / 3600 if v and v.get("written_at") else None
            written_before = (ko - ts(v["written_at"])).total_seconds() / 3600 if age is not None else None
            sized = bool(v) and all(isinstance((v.get(s_) or {}).get("adjust_pct"), (int, float)) for s_ in STATS)
            if lineup_run and sized and lineup_due(v, hours):
                got = ("lineups", -1)  # first in the run: XIs are out, kick-off is near
            else:
                got = ("deep", 0 if not sized else 1) if deep else \
                    plan(hours, v, age, written_before, view_inputs.gaps(v, hours) if v else [], a.redo_hours)
            if got is None:
                continue
            mode, prio = got
            p = jload(os.path.join(ROOT, "data", "predictions", season, lg["key"], f"{u['id']}.json"), None)
            if not p:
                continue
            P = p["prediction"]

            def team_line(t):
                r = pos.get(t["slug"])
                return f"{t['name']}: {ordinal(r['pos'])} of {len(pos)}, {r['pts']} pts from {r['p']} games, last 5 {r['form'] or '-'}" if r else t["name"]
            numbers = {}
            for s in STATS:
                x = P["stats"][s]  # the numbers alone (before any judgement)
                numbers[s] = {"expected": round(x["total"], 1), "home": round(x["home"], 1), "away": round(x["away"], 1),
                              "site_call": our_call(s, x, usual_rates.get(lg["key"]), lg["name"])}
            g = P["stats"]["goals"]
            # context the numbers can't see (owner, 9 Dec 2026): qualification picture, next game, real season
            context = {}
            if lg["key"] in EURO_ROUNDS:
                context["qualification"] = [f"{t['name']}: {euro_status(pos[t['slug']], list(pos.values()), EURO_ROUNDS[lg['key']])}"
                                            for t in (u["home"], u["away"]) if t["slug"] in pos]
            context["next_game"] = [f"{t['name']}: {next_game(t['slug'], u['kickoff'], comp_names) or 'not known'}" for t in (u["home"], u["away"])]
            sc_lines, sc_flags = [], []
            for side, t, ven in (("home", u["home"], "H"), ("away", u["away"], "A")):
                line, fl = season_check(t["slug"], ven, {s: P["stats"][s][side] for s in STATS}, season)
                sc_lines.append(line)
                sc_flags += fl
            context["season_vs_numbers"] = sc_lines
            context["season_flags"] = sc_flags
            flags = [f"{a_['kind']}: {a_['detail']}" for a_ in P.get("adjustments", []) if a_["kind"] in ("derby", "stakes")]
            need.append((prio, u["kickoff"], lg["key"], {
                "id": u["id"], "mode": mode, "budget": budget(mode, lg["key"], deep and lineup_checked_later(ko.astimezone(madrid))),
                "lineup_check_at_2007": bool(deep and lineup_checked_later(ko.astimezone(madrid))), "competition": lg["name"], "competition_key": lg["key"], "kickoff_utc": u["kickoff"],
                "hours_to_kickoff": round(hours, 1), "max_adjust_pct": MAX_PCT, "home": u["home"]["name"], "away": u["away"]["name"],
                "venue": u.get("venue"), "round": u.get("round"),
                "table": [team_line(u["home"]), team_line(u["away"])],
                "win_draw_loss": {"home_win": round(g["home_win"], 2), "draw": round(g["draw"], 2), "away_win": round(g["away_win"], 2)},
                "numbers": numbers,
                "context": context,
                "missing": {side: [f"{x['name']} ({x.get('reason') or 'out'})" for x in (p.get("missing") or {}).get(side, [])] for side in ("home", "away")},
                "team_news_included": bool(p.get("team_news")), "referee": p.get("referee"), "flags": flags,
                # FotMob's team news feed closed on 1-2 Dec 2026: unless this says "FotMob", the view must carry
                # "team_news" (tools/analyst_rules.md "Team news and referee"), which the numbers then count
                "team_news_source": p.get("team_news_source") or ("FotMob" if p.get("team_news") else None),
                "current_team_news": (v or {}).get("team_news"),
                # what the numbers already moved for (missing players, referee, momentum, derby...): never size these again
                "already_counted": [f"{a_['stat']} {a_.get('side') or 'both'} {a_['kind']} {a_['effect_pct']:+.1f}%: {a_.get('detail') or ''}".strip()
                                    for a_ in P.get("adjustments", [])
                                    if abs(a_.get("effect_pct") or 0) >= (1 if a_["kind"] in ("momentum", "other", "balance", "h2h") else 0.05)],
                "current_view_written_at": (v or {}).get("written_at"),
                "current_view": {k: (v or {}).get(k) for k in ("overall", "goals", "corners", "cards", "shots", "shots_on_target")} if v else None,
                "current_view_needs_sizes": bool(v) and not sized,
                # inputs every stat needs at this distance from kick-off that the current view lacks: find them first
                "input_gaps": (view_inputs.gaps(v, hours) if v else [n for n, h_ in view_inputs.NEEDED_FROM.items() if hours <= h_]),
                "current_inputs": (v or {}).get("inputs"),
            }))
    need.sort(key=lambda x: (x[0], x[1]))
    # a run's web searches are capped (200 per run, shared by every agent): more than about 35 matches leaves the
    # last ones with thin research (2 Dec 2026: 64 at once ran out). Nearest kick-offs come first; the rest wait for
    # the next run (3 a day).
    chosen = need[:min(a.max, MAX_PER_RUN)]
    os.makedirs(a.outdir, exist_ok=True)
    by_comp = defaultdict(list)
    for prio, ko, lg, b in chosen:
        by_comp[lg].append(b)
    n = 0
    for lg, bs in by_comp.items():
        bs.sort(key=lambda b: b["kickoff_utc"])
        k = -(-len(bs) // a.batch)  # equal-sized batches, at most --batch each
        size = -(-len(bs) // k)
        for i in range(0, len(bs), size):
            n += 1
            path = os.path.join(a.outdir, f"batch_{n:02d}_{lg}.json")
            with open(path, "w") as f:
                json.dump({"competition": lg, "written_for": now.isoformat(), "matches": bs[i:i + size]}, f, indent=1, ensure_ascii=False)
            print(f"{path}: {len(bs[i:i + size])} matches")
    modes = defaultdict(int)
    for x in chosen:
        modes[x[3]["mode"]] += 1
    print(f"needing a view (kick-off within {a.window_hours:.0f} h{f', only within {only:.0f} h this run' if only else ''}{', deep run: matches today only' if deep else ''}; "
          f"usage pace {pace}): {len(need)} (new or unsized {sum(1 for x in need if x[0] == 0)}, "
          f"line-up checks {sum(1 for x in need if x[0] == -1)}, within 24 h {sum(1 for x in need if x[0] == 1)}, other {sum(1 for x in need if x[0] == 2)}); "
          f"briefed {len(chosen)} in {n} batches; modes: " + (", ".join(f"{k} {c}" for k, c in sorted(modes.items())) or "none"))

if __name__ == "__main__":
    main()
