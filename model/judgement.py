"""Our take: the numbers adjusted by the subjective view (owner's choice, 15 Nov 2026).

The subjective view (data/overrides/analyst.json, tools/analyst_rules.md) is written only for matches in
the next JUDGE_HOURS. For each stat it gives a lean (higher / lower / same) and a size, `adjust_pct`:
how far the analyst would move the expected total (at most MAX_PCT either way). Our take multiplies both
teams' expected numbers by (1 + adjust_pct / 100) and recomputes every probability with the same
distributions as the numbers (Dixon-Coles for goals, negative binomial for the rest), so the line
percentages, the range and the most likely scores all follow the judgement.

The numbers alone are kept unchanged in prediction["stats"] (shown under each stat's "Why" and scored
in the track record); the take is stored next to them in prediction["take"] and scored separately.
"""
from __future__ import annotations

import copy
import re

from .core import STATS, count_probabilities, goal_probabilities

JUDGE_HOURS = 72      # subjective views (and so the take) only for matches kicking off within this many hours (owner, 8 Dec 2026; was 96)
MAX_PCT = 25.0        # largest move a judgement may make, either way
DEFAULT_PCT = 5.0     # size used when an older view gives a lean but no size


def view_pct(v):
    """(adjust_pct, sized) for one stat's view: the size, forced to agree with the lean."""
    if not isinstance(v, dict):
        return 0.0, False
    lean = v.get("lean")
    sign = 1 if lean == "higher" else -1 if lean == "lower" else 0
    p = v.get("adjust_pct")
    if isinstance(p, (int, float)) and not isinstance(p, bool) and p == p:  # p == p: not NaN
        p = min(abs(float(p)), MAX_PCT)
        return sign * p, True
    return sign * DEFAULT_PCT, False


def apply(stats, view, rho, alpha_of):
    """Take for every stat. stats: prediction["stats"]; view: the match's analyst view (or None);
    rho: Dixon-Coles rho; alpha_of(stat): negative binomial alpha. Returns None without a view."""
    if not view or not isinstance(view, dict):
        return None
    out = {"applied": False, "written_at": view.get("written_at")}
    for stat in STATS:
        s = stats[stat]
        pct, sized = view_pct(view.get(stat))
        f = 1 + pct / 100
        lh, la = s["home"] * f, s["away"] * f
        if stat == "goals":
            probs = goal_probabilities(lh, la, rho)
        else:
            probs = count_probabilities(stat, lh, la, alpha_of(stat))
        out[stat] = {"home": lh, "away": la, "total": lh + la, "adjust_pct": pct, "sized": sized,
                     "lean": (view.get(stat) or {}).get("lean") if isinstance(view.get(stat), dict) else None, **probs}
        out["applied"] = out["applied"] or pct != 0
    return out


def merged(stats, take):
    """Stats as published: the take's numbers over the numbers alone (reasoning etc. kept)."""
    if not take:
        return stats
    return {k: {**v, **(take.get(k) or {})} for k, v in stats.items()}


# ---------------------------------------------------------------- keeping a view's quoted totals current
# A view says "The numbers say 2.4 goals, 1.0 for A and 1.4 for B ... so I stay at 2.4". The numbers are worked out
# again every few hours, so without this about 1 page in 6 showed a text with one total next to another.
SAID = re.compile(r"\b(numbers(?: alone)?(?: say| give| have| expect| show)?(?: about| around)? )(\d+(?:\.\d)?)(?=[ ,.;])", re.I)
SPLIT = re.compile(r"^([^.;]{1,30}?[,:(] ?)(\d+(?:\.\d)?)( for )([^,.;()\d]{2,40}?)( and )(\d+(?:\.\d)?)( for )")
PAREN = re.compile(r"^([^.;(]{0,24}\()([^,()\d]{2,30}? )(\d+(?:\.\d)?)(, )([^,()\d]{2,30}? )(\d+(?:\.\d)?)(\))")   # (A 1.7, B 1.2)
STAY = re.compile(r"\b((?:stay|stays|staying|sit|leave it|leaving it|keep it|keeping it|take is|take:|lands?|go|goes|move|moves)"
                  r"(?: at| to| on)?(?: about| around)? ?)(\d+(?:\.\d)?)(?![\d%]|\.\d)")
CALL = re.compile(r"^((?:around|about|near|close to|just under|just over) )(\d+(?:\.\d)?)(?= )", re.I)
CHANCES = re.compile(r"The numbers (?:[^.!?]|\.(?=\d))*[.!?](?=\s|$)")        # a whole sentence about the numbers
BRACKET = re.compile(r"\((\d+)% home win, (\d+)% draw, (\d+)% away win\)|\((\d+)% away win, (\d+)% draw, (\d+)% home win\)")
PCT = re.compile(r"([^%]*?)(\d+)%")
MOVED = 0.03  # a total that moved by less than this (and 0.1) is not worth a note


def _team(words, label):
    """Does this bit of text name the team?"""
    w = {x for x in re.split(r"[^\w]+", str(label).lower()) if len(x) >= 4} or {str(label).lower()}
    return any(x in words.lower() for x in w)


def _chances(text, goals, labels):
    """The overall's quoted win/draw/loss chances brought up to today's: (text, what they were or None)."""
    now = {k: round(100 * goals[k]) for k in ("home_win", "draw", "away_win")}
    b = BRACKET.search(text)
    if b:
        x = [int(v) for v in b.groups() if v]
        home_first = b.group(1) is not None
        then = {"home_win": x[0] if home_first else x[2], "draw": x[1], "away_win": x[2] if home_first else x[0]}
        order = ("home_win", "draw", "away_win") if home_first else ("away_win", "draw", "home_win")
        name = {"home_win": "home win", "draw": "draw", "away_win": "away win"}
        rest = re.sub(r"^( with )\d\.\d(?= goals)", lambda m: f"{m.group(1)}{goals['total']:.1f}", text[b.end():])
        return f"{text[:b.start()]}({', '.join(f'{now[k]}% {name[k]}' for k in order)}){rest}", then
    for m in CHANCES.finditer(text):
        parts = PCT.findall(m.group(0))[:3]
        if len(parts) < 3 or not 98 <= sum(int(v) for _, v in parts) <= 102:
            continue
        at = {}
        for words, v in parts:
            who = ("draw" if re.search(r"\bdraw\b", words, re.I) else "home_win" if _team(words, labels.get("home", ""))
                   else "away_win" if _team(words, labels.get("away", "")) else None)
            if who and who not in at:
                at[who] = int(v)
        left = [k for k in now if k not in at]
        if len(left) == 1:
            at[left[0]] = 100 - sum(at.values())
        if len(at) < 3:
            continue
        return (f"{text[:m.start()]}The numbers give {labels['home']} {now['home_win']}%, the draw {now['draw']}% and {labels['away']} "
                f"{now['away_win']}%, and expect about {goals['total']:.1f} goals.{text[m.end():]}"), at
    return text, None


def refreshed(view, stats, take, labels=None):
    """A copy of the view as the site shows it: the totals it quotes brought up to today's numbers and, for stats that
    moved since it was written, "moved": {stat: [then, now]}. The stored view is never touched."""
    if not view or not isinstance(view, dict):
        return view
    out, labels = copy.deepcopy(view), labels or {}
    moved = {}
    for stat in STATS:
        v = out.get(stat)
        if not isinstance(v, dict) or not isinstance(v.get("text"), str):
            continue
        said = SAID.search(v["text"])
        if not said:
            continue
        then, now = float(said.group(2)), stats[stat]["total"]
        new = (take or {}).get(stat, {}).get("total", now)
        old = then * (1 + view_pct(v)[0] / 100)      # the take at the time
        if abs(now - then) >= max(0.1, MOVED * then):
            moved[stat] = [then, round(now, 1)]
        head, rest = v["text"][:said.start(2)], v["text"][said.end(2):]
        for pat, na, nb, name in ((SPLIT, 2, 6, 4), (PAREN, 3, 6, 2)):  # each team's part of the total
            sp = pat.match(rest)
            if sp and abs(float(sp.group(na)) + float(sp.group(nb)) - then) <= 0.16:
                first = "home" if _team(sp.group(name), labels.get("home")) else "away" if _team(sp.group(name), labels.get("away")) else None
                if first:
                    part = list(sp.groups())
                    part[na - 1], part[nb - 1] = f"{stats[stat][first]:.1f}", f"{stats[stat]['away' if first == 'home' else 'home']:.1f}"
                    rest = "".join(part) + rest[sp.end():]
                break
        text = f"{head}{now:.1f}{rest}"
        keep = {f"{then:.1f}": f"{now:.1f}", f"{old:.1f}": f"{new:.1f}"}  # the numbers, and the take
        text = STAY.sub(lambda m: m.group(1) + keep.get(m.group(2), m.group(2)), text)
        v["text"] = text
        c = CALL.match(v.get("call") or "")
        if c and abs(float(c.group(2)) - old) <= 0.51:
            v["call"] = f"{c.group(1)}{new:.1f}{v['call'][c.end():]}"
    if isinstance(out.get("overall"), str) and labels.get("home") and labels.get("away") and "home_win" in stats["goals"]:
        text, then = _chances(out["overall"], stats["goals"], labels)
        now = {k: round(100 * stats["goals"][k]) for k in ("home_win", "draw", "away_win")}
        if then and any(abs(now[k] - then[k]) >= 2 for k in now):  # a point of rounding is not news
            out["overall"], out["chances_moved"] = text, {"then": then, "now": now}
    if moved:
        out["moved"] = moved
    return out
