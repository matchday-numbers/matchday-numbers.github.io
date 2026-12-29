"""What usually happens: how often games in a competition go over each line (17 Nov 2026).

usual rate = share of games in the competition, last season and this one, that went over the line. The site
shows it next to every line ("usual NN%" and a faint tick) and next to the take (model/core.py take_line,
the line with 80%+ chance), so a reader can tell a real signal from what happens anyway.
Fewer than MIN_GAMES games with a stat -> no usual rates for it.
"""
from __future__ import annotations

from .core import STATS, TAKE_P

MIN_GAMES = 100


def histograms(matches, since, key_of):
    """{comp: {"since", stat: {"n", "mean", "hist": {total: games}}}} from model match records.
    key_of(match) -> competition key or None (skipped)."""
    out = {}
    for m in matches:
        if (m.get("date") or "") < since:
            continue
        comp = key_of(m)
        if not comp:
            continue
        c = out.setdefault(comp, {"since": since})
        for stat, (hk, ak) in STATS.items():
            hv, av = m.get(hk), m.get(ak)
            if hv is None or av is None:
                continue
            tot = int(round(hv + av))
            s = c.setdefault(stat, {"n": 0, "sum": 0, "hist": {}})
            s["n"] += 1
            s["sum"] += tot
            s["hist"][str(tot)] = s["hist"].get(str(tot), 0) + 1
    for c in out.values():
        for stat in STATS:
            s = c.get(stat)
            if not s:
                continue
            s["mean"] = round(s.pop("sum") / s["n"], 2)
            if s["n"] < MIN_GAMES:
                del c[stat]
    return out


def rate(h, line):
    """Share of games that went over `line` (h = one stat's entry from histograms)."""
    n = h["n"]
    return sum(c for t, c in h["hist"].items() if int(t) > float(line)) / n if n else None


MIN_EDGE = 0.01  # a call must be at least this much more likely than in a usual game of the competition


def usual_of(c, h):
    """How often a usual game in the competition does what the call says (None without usual rates)."""
    r = rate(h, c["line"]) if h else None
    return None if r is None else r if c["side"] == "over" else 1 - r


def pick_take(cands, h=None):
    """The call from model/core.py take_line candidates (an over or under line with 80%+ chance). Only lines this
    match makes MORE likely than a usual game in the competition count (h = usual histogram): an 80% line that
    happens 85% of the time anyway says nothing, so it is never highlighted (critique of 29 Dec 2026; until then
    shown lines came first and about 1 call in 8 was less likely than usual). Among those, shown lines first, then
    the side that beats usual by more; ties go to the over. None = nothing unusual about this stat. Without usual
    rates: shown lines first, then the tightest. Returns {"side", "line", "p", "shown"}. app.js takeLine mirrors it."""
    c = [{"side": side, **v} for side, v in (cands or {}).items() if v]

    def edge(x):
        return x["p"] - usual_of(x, h) if h else -x["p"]
    if h:
        c = [x for x in c if edge(x) >= MIN_EDGE - 1e-9]
    if any(x["shown"] for x in c):
        c = [x for x in c if x["shown"]]
    return max(c, key=lambda x: (round(edge(x), 9), x["side"] == "over")) if c else None


def candidates(s):
    """Take candidates for one stat (model/core.py take_line); estimates made before take lines existed: the same
    rule over the shown lines only (app.js takeCands mirrors this)."""
    if s.get("take_line"):
        return s["take_line"]
    out = {"over": None, "under": None}
    for line, p in (s.get("over_show") or s.get("over") or {}).items():
        for side, q in (("over", p), ("under", 1 - p)):
            if q >= TAKE_P - 1e-9 and (not out[side] or q < out[side]["p"] - 1e-9):
                out[side] = {"line": line, "p": q, "shown": True}
    return out


def calls(stats, comp_usual=None):
    """The highlighted call of every stat in one match (what the site shows): {stat: {"side", "line", "p", "shown",
    "usual"}}; usual = how often the same line comes true in the competition. A stat with nothing unusual has none.
    stats = our take (numbers moved by the view) when there is one, else the numbers; comp_usual = usual.json[comp]."""
    out = {}
    for st, s in (stats or {}).items():
        if st not in STATS or not isinstance(s, dict):
            continue
        h = (comp_usual or {}).get(st)
        c = pick_take(candidates(s), h)
        if c:
            out[st] = {k: c[k] for k in ("side", "line", "p", "shown") if k in c}
            if h:
                out[st]["usual"] = usual_of(c, h)
    return out
