"""The estimates for goals, win/draw/loss, corners, cards and shots on target (owner, 29 Dec 2026).

  expected = team ratings x exp(sum of weight x signal)

  team ratings  model/ratings.py: home team's home numbers vs away team's away numbers, opponent-adjusted
  signals       how far those ratings are from the average (they repeat less than they look, so they are pulled
                in), the same for the teams' other stats (shots say a lot about corners, corners about goals...),
                recent form over 6 and 12 games against what the ratings expected; for cards also how even the
                match looks, the referee against the cards expected in the games they had, and derbies
  weights       one per signal and stat, found by a Poisson regression on three past seasons
                (backtest/combined.py -> model/tuned_combined.json); nothing is set by hand or amplified
  missing       a missing player takes off their share of the team's goals (40% of it: the rest is covered),
                at the measured size

Total shots failed the test in the Conference League, so that stat stays on model/recipe.py; this model's shots
(with a recent-level signal) run hidden as a trial. Settings and the list of live stats: tuned_combined.json.
"""
from __future__ import annotations

import math
from collections import defaultdict
from datetime import date

from .core import STATS, count_probabilities, goal_probabilities, has_stat
from .europe import EUROPE_CTX
from .recipe import CAL_W, F_MIN, LABEL, Adj, Recipe

FORM_K = {"goals": 10.0, "corners": 25.0, "cards": 12.0, "shots": 40.0, "shots_on_target": 20.0}
REF_GAMES = 30.0            # average games mixed into a referee's record
EVEN = 0.45                 # typical gap between two teams (log goals), so "how even" is 0 for a usual match
DEFENDER = 0.03             # effect of a missing regular defender or goalkeeper on the other side's goals
MAX_DEFENDERS = 3
CAP = (0.5, 2.0)            # safety limits on all signals together
CARD_SIGNALS = ("even", "favourite", "referee", "derby")
# which adjustment each signal is shown as; the first two are part of the base
SHOWN = {"form6_a": "momentum", "form6_d": "momentum", "form12_a": "momentum", "form12_d": "momentum",
         "even": "balance", "favourite": "balance", "referee": "referee", "derby": "derby",
         "level35": "level", "level70": "level", "level_all": "level"}


def signal_names(stat, level=False):
    out = ["own", "own_opp"]
    for o in STATS:
        if o != stat:
            out += [f"{o}", f"{o}_opp"]
    out += ["form6_a", "form6_d", "form12_a", "form12_d"]
    if stat == "cards":
        out += list(CARD_SIGNALS)
    if level:
        out += ["level35", "level70", "level_all"]
    return out


class Signal(Adj):
    """An adjustment whose size is known directly (log scale)."""

    def __init__(self, kind, stat, side, log_effect, detail, status="measured"):
        super().__init__(kind, stat, side, math.exp(log_effect), detail, status)

    def effect(self):
        return (self.factor - 1) * 100

    def to_dict(self):
        e = round(self.effect(), 1)
        return {"kind": self.kind, "stat": self.stat, "side": self.side, "factor": round(self.factor, 4),
                "effect_pct": e, "measured_pct": e, "detail": self.detail, "status": self.status}


class Combined(Recipe):
    """Same interface as Recipe. `old` is the attached Recipe that makes the stats this model does not."""

    def __init__(self, params, cfg, old=None):
        super().__init__(params, {})
        self.cfg, self.old = cfg, old
        self.w, self.live = cfg.get("weights") or {}, tuple(cfg.get("stats") or ())

    def attach(self, matches, asof, league_fits, joint_fits, referees=None):
        super().attach(matches, asof, league_fits, joint_fits, referees)
        self.start = f"{int(asof[:4]) - 3}{asof[4:]}"
        self.ref_matches = defaultdict(list)
        self.recent = []   # the last 70 days, for the level signal (hidden shots trial)
        a0, refs = date.fromisoformat(asof).toordinal(), referees or {}
        for m in matches:
            if m["date"] >= asof:
                break
            if m["date"] < self.start:
                continue
            r = refs.get(m.get("id")) or refs.get((m["date"], m["home"], m["away"]))
            if r and m.get("hcards") is not None and m.get("acards") is not None:
                self.ref_matches[r].append(m)
            age = a0 - date.fromisoformat(m["date"]).toordinal()
            if age <= 70:
                self.recent.append((age, m))
        self._memo, self._level = {}, {}
        return self

    # ------------------------------------------------------------ settings, per stat
    def rho(self):
        return self.cfg["dc_rho"] if "goals" in self.live else self.old.rho()

    def alpha(self, stat):
        return self.cfg["nb_alpha"][stat] if stat in self.live else self.old.alpha(stat)

    def expect(self, m, stat):
        k = (id(m), stat)
        if k not in self._memo:
            self._memo[k] = self.fit_for(m["ctx"], stat).expect(m["home"], m["away"], m["ctx"])
        return self._memo[k]

    # ------------------------------------------------------------ signals
    def rel(self, home, away, ctx, stat):
        """log(rating / competition average), home and away."""
        f = self.fit_for(ctx, stat)
        b, v = f.expect(home, away, ctx), f.venue(ctx)
        return math.log(b[0] / v[0]), math.log(b[1] / v[1])

    def sums(self, team, stat, n):
        """Scored, expected, conceded, expected over the team's last n games with this stat (any competition)."""
        hk, ak = STATS[stat]
        out = [0.0] * 4
        games = [m for m in self.by_team.get(team, ()) if has_stat(m, stat)][-n:]
        for m in games:
            lh, la = self.expect(m, stat)
            x = (m[hk], lh, m[ak], la) if m["home"] == team else (m[ak], la, m[hk], lh)
            out = [a + b for a, b in zip(out, x)]
        return out, len(games)

    def level(self, stat, ctx):
        """Are recent games above what the ratings expected? Own competition (35 and 70 days) and all (70 days)."""
        if (stat, ctx) not in self._level:
            hk, ak = STATS[stat]
            t = {35: [0.0, 0.0], 70: [0.0, 0.0], "all": [0.0, 0.0]}
            shown = set(self.lf) | {EUROPE_CTX}
            for age, m in self.recent:
                if m["ctx"] not in shown or not has_stat(m, stat):
                    continue
                a, e = m[hk] + m[ak], sum(self.expect(m, stat))
                for k in ([35] if age <= 35 and m["ctx"] == ctx else []) + ([70] if m["ctx"] == ctx else []) + ["all"]:
                    t[k][0] += a
                    t[k][1] += e
            k = FORM_K[stat]
            self._level[(stat, ctx)] = tuple(math.log((t[w][0] + c * k) / (t[w][1] + c * k)) for w, c in ((35, 10), (70, 10), ("all", 40)))
        return self._level[(stat, ctx)]

    def signals(self, home, away, ctx, stat, info=None, level=False):
        """{signal: (value for the home number, value for the away number)}, in the order of signal_names()."""
        info, x = info or {}, {}
        r = {o: self.rel(home, away, ctx, o) for o in STATS}
        for o in [stat] + [o for o in STATS if o != stat]:
            n = "own" if o == stat else o
            x[n], x[f"{n}_opp"] = r[o], r[o][::-1]
        k = FORM_K[stat]
        for n in (6, 12):
            (h, _), (a, _) = self.sums(home, stat, n), self.sums(away, stat, n)
            x[f"form{n}_a"] = (math.log((h[0] + k) / (h[1] + k)), math.log((a[0] + k) / (a[1] + k)))
            x[f"form{n}_d"] = (math.log((a[2] + k) / (a[3] + k)), math.log((h[2] + k) / (h[3] + k)))
        if stat == "cards":
            g = self.fit_for(ctx, "goals").expect(home, away, ctx)
            gap = math.log(g[0] / g[1])
            x["even"], x["favourite"] = (abs(gap) - EVEN,) * 2, (gap, -gap)
            x["referee"] = (self.referee(info.get("referee"), ctx)[0],) * 2
            x["derby"] = (float(bool(info.get("derby"))),) * 2
        if level:
            for n, v in zip(("level35", "level70", "level_all"), self.level(stat, ctx)):
                x[n] = (v, v)
        return x

    def referee(self, name, ctx):
        """(signal, games, cards per game, expected per game) of a referee over the last three years."""
        games = self.ref_matches.get(name, []) if name else []
        if not games:
            return 0.0, 0, 0.0, 0.0
        k = REF_GAMES * sum(self.fit_for(ctx, "cards").venue(ctx))
        tot, exp = sum(m["hcards"] + m["acards"] for m in games), sum(sum(self.expect(m, "cards")) for m in games)
        return math.log((tot + k) / (exp + k)), len(games), tot / len(games), exp / len(games)

    def parts(self, fit, stat, team, ctx, side):
        """The rating's multipliers as they count in the base (pulled in by the "own" weight)."""
        p = 1 + self.w[stat]["own"]
        a, d = fit.parts(team, ctx, side)
        return a ** p, d ** p

    # ------------------------------------------------------------ the estimate
    def numbers(self, home, away, ctx, stat, info=None, weights=None, level=False):
        """(base home, base away), {shown kind: (log home, log away)}, signals."""
        w = weights or self.w[stat]
        b = self.fit_for(ctx, stat).expect(home, away, ctx)
        x = self.signals(home, away, ctx, stat, info, level)
        base = tuple(b[j] * math.exp(w["own"] * x["own"][j] + w["own_opp"] * x["own_opp"][j]) for j in (0, 1))
        groups = {}
        for n in w:
            if n not in ("own", "own_opp"):
                g = groups.setdefault(SHOWN.get(n, "other"), [0.0, 0.0])
                g[0] += w[n] * x[n][0]
                g[1] += w[n] * x[n][1]
        return base, groups, x

    def missing(self, info, hn, an):
        """Missing players: [(side, Signal)] on goals. The parts multiply to exactly the team's total effect."""
        out = []
        for side, other, key in (("home", "away", "home_missing"), ("away", "home", "away_missing")):
            xs = info.get(key) or []
            logs = [(x, math.log(max(1 - x["share"], F_MIN))) for x in xs if x.get("share")]
            tot = sum(v for _, v in logs)
            total = math.log(1 + CAL_W * (max(math.exp(tot), F_MIN) - 1)) if tot else 0.0
            for x, v in logs:
                out.append(Signal("missing", "goals", side, total * v / tot,
                                  f"{x['name']} out ({x.get('reason', 'unavailable')}): {x['share']:.0%} of team goal involvement", "rule"))
            for x in [x for x in xs if x.get("regular_defender")][:MAX_DEFENDERS]:
                out.append(Signal("missing", "goals", other, math.log(1 + DEFENDER),
                                  f"{x['name']} (regular {'goalkeeper' if x.get('position') == 'G' else 'defender'}) out", "rule"))
        return out

    def _adjustments(self, stat, home, away, ctx, groups, x, info, hn, an):
        lab, name, w = LABEL[stat], (hn, an), self.w[stat]
        out, sides = [], ("home", "away")
        for j, side in enumerate(sides):
            team, opp = (home, away)[j], (away, home)[j]
            (s6, n6), (s12, n12) = self.sums(team, stat, 6), self.sums(team, stat, 12)
            (o6, _), (o12, _) = self.sums(opp, stat, 6), self.sums(opp, stat, 12)
            if n6:
                more = f"; last {n12}: {s12[0]:.0f} for (expected {s12[1]:.1f})" if n12 > n6 else ""
                det = (f"{name[j]} {lab} in last {n6}: {s6[0]:.0f} for (expected {s6[1]:.1f}){more}; {name[1 - j]}"
                       f"{chr(39) + 's opponents got' if stat == 'cards' else ' conceded'} {o6[2]:.0f} (expected {o6[3]:.1f})")
                out.append(Signal("momentum", stat, side, groups["momentum"][j], det))
            others = sorted(((o, w[o] * x[o][j] + w[f"{o}_opp"] * x[f"{o}_opp"][j]) for o in STATS if o != stat), key=lambda t: -abs(t[1]))
            det = ", ".join(f"{LABEL[o]} {(math.exp(v) - 1) * 100:+.1f}%" for o, v in others if abs(v) >= 0.0005)
            out.append(Signal("other", stat, side, groups["other"][j], f"What the other stats say about {name[j]}'s {lab}: {det or 'nothing'}"))
        if stat == "goals":
            out += self.missing(info, hn, an)
            for j, side in enumerate(sides):
                rest, euro = info.get(f"{side}_rest_days"), info.get(f"{side}_europe_midweek")
                if (rest is not None and rest < 4) or euro:  # measured at zero: shown as information
                    out.append(Signal("congestion", "goals", side, 0.0, f"{name[j]}: {rest} days' rest{', European game midweek' if euro else ''}", "info"))
        if stat == "cards":
            gap = x["favourite"][0]
            det = ("Close match on paper: even matches bring more cards" if abs(gap) < EVEN
                   else f"{hn if gap > 0 else an} are clear favourites: one-sided matches bring fewer cards")
            for j, side in enumerate(sides):
                out.append(Signal("balance", "cards", side, groups["balance"][j], det))
            ref = info.get("referee")
            if ref:
                _, n, per, exp = self.referee(ref, ctx)
                out.append(Signal("referee", "cards", "both", groups["referee"][0],
                                  f"{ref}: {per:.1f} cards per game in {n} games (expected {exp:.1f} with those teams)" if n else f"{ref}: no past games on record",
                                  "measured" if n else "info"))
            else:
                out.append(Signal("referee", "cards", "both", 0.0, "Referee not announced yet", "info"))
            if info.get("derby"):
                out.append(Signal("derby", "cards", "both", groups["derby"][0], "Derby / rivalry"))
            if info.get("stakes"):  # measured at zero: shown as information
                out.append(Signal("stakes", "cards", "both", 0.0, info["stakes"], "info"))
        return out

    def _numbers_with_missing(self, home, away, ctx, stat, info, adjs=None):
        base, groups, x = self.numbers(home, away, ctx, stat, info)
        log = [sum(g[j] for g in groups.values()) for j in (0, 1)]
        if stat == "goals":
            for a in self.missing(info, "", ""):
                log[0 if a.side == "home" else 1] += math.log(a.factor)
        mult = [min(max(math.exp(v), CAP[0]), CAP[1]) for v in log]
        return base, groups, x, mult

    def predict(self, home, away, ctx_key, info=None, labels=None, fast=False, old=None):
        """old: this match's estimate by the old recipe, when the caller already has it."""
        info, labels = info or {}, labels or {}
        hn, an = labels.get("home", home), labels.get("away", away)
        if self.old is not None and old is None and set(self.live) != set(STATS):
            old = self.old.predict(home, away, ctx_key, info, labels, fast=fast)
        stats, adjs_all, by = {}, [], {}
        for stat in STATS:
            if stat not in self.live:
                stats[stat] = old["stats"][stat]
                if not fast:
                    by[stat] = {**old["recipe"]["by_stat"][stat], "method": "recipe"}
                    adjs_all += [a for a in old["adjustments"] if a["stat"] == stat]
                continue
            fit = self.fit_for(ctx_key, stat)
            base, groups, x, mult = self._numbers_with_missing(home, away, ctx_key, stat, info)
            lh, la = base[0] * mult[0], base[1] * mult[1]
            probs = goal_probabilities(lh, la, self.rho()) if stat == "goals" else count_probabilities(stat, lh, la, self.alpha(stat))
            stats[stat] = {"home": lh, "away": la, "total": lh + la, "base_home": base[0], "base_away": base[1], **probs}
            if fast:
                continue
            adjs = self._adjustments(stat, home, away, ctx_key, groups, x, info, hn, an)
            n = (self.sums(home, stat, 12)[1], self.sums(away, stat, 12)[1])
            by[stat] = {"factor": mult, "form_games": n, "method": "combined"}
            stats[stat]["why"] = self.why(stat, fit, home, away, ctx_key, hn, an)
            stats[stat]["reasoning"] = self.reasoning(stat, fit, home, away, ctx_key, hn, an, sum(base), lh + la, adjs, n)
            adjs_all += [a.to_dict() for a in adjs if not (a.kind in ("momentum", "other", "balance") and abs(a.effect()) < 0.05)]
        out = {"home": home, "away": away, "stats": stats}
        if fast:
            return out
        g = self.fit_for(ctx_key, "goals")
        gh, ga = g.games.get(home, [0, 0]), g.games.get(away, [0, 0])
        meet = [m for m in self.by_team.get(home, ()) if away in (m["home"], m["away"])][-6:]
        out["recipe"] = {"method": "combined", "stats": list(self.live), "by_stat": by}
        out["adjustments"] = adjs_all
        out["sample"] = {"home_games": gh[0], "away_games": ga[1], "home_all": sum(gh), "away_all": sum(ga)}
        out["basis"] = {"min_games": min(gh[0], ga[1]), "team_news": bool(info.get("injuries_known"))}
        out["h2h"] = [{"date": m["date"], "home": m["home"], "away": m["away"], "score": [m["hg"], m["ag"]]} for m in reversed(meet)]
        out["analyst_view"] = info.get("analyst_view") or {}
        return out

    def trial(self, home, away, ctx_key, info=None):
        """Hidden estimates on trial: {stat: {...}} (shots with the recent-level signal)."""
        out = {}
        for stat, t in (self.cfg.get("trial") or {}).items():
            base, groups, _ = self.numbers(home, away, ctx_key, stat, info, t["weights"], level=True)
            l = [base[j] * min(max(math.exp(sum(g[j] for g in groups.values())), CAP[0]), CAP[1]) for j in (0, 1)]
            out[stat] = {"home": l[0], "away": l[1], "total": sum(l), **count_probabilities(stat, *l, t["nb_alpha"])}
        return out
