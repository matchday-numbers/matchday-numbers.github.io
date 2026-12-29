"""Validates subjective views (tools/analyst_rules.md) and merges them into data/overrides/analyst.json.

  python tools/analyst_merge.py --check FILE...     validate only (exit 1 if any entry has a problem)
  python tools/analyst_merge.py FILE...             validate, merge the valid entries, prune views of matches
                                                    that kicked off or are more than 3 days (72 h) away, and report
                                                    coverage of the posted matches kicking off within 3 days
  python tools/analyst_merge.py --coverage          coverage report only
"""
import argparse
import glob
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from model.judgement import JUDGE_HOURS, MAX_PCT  # noqa: E402

PATH = os.path.join(ROOT, "data", "overrides", "analyst.json")
STATS = ["goals", "corners", "cards", "shots", "shots_on_target"]
FORBIDDEN = re.compile(r"\b(lock|locks|sure thing|guarantee[ds]?|banker|nailed[- ]on|bet|bets|betting|wager)\b", re.I)
BETTING_SITE = re.compile(r"(bet365|betexplorer|oddschecker|oddsportal|williamhill|betfair|paddypower|skybet|draftkings|fanduel|"
                          r"betway|unibet|bwin|888sport|ladbrokes|coral\.co|betmgm|caesars|pointsbet|bovada|1xbet|stake\.com|"
                          r"tipster|betting|freebet|bettingexpert|forebet|predictz|windrawwin)", re.I)


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import view_inputs  # noqa: E402  what every stat needs before kick-off (owner, 6 Dec 2026)
from analyst_briefs import plan  # noqa: E402  which stage of the view is due (owner, 8 Dec 2026)


def ts(s):
    t = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)  # a time written without its zone counts as UTC


def team_news_problems(tn, view_sources):
    """The view's "team_news" (tools/analyst_rules.md "Team news and referee"): who is out / doubtful for each team and
    the referee, each with the page it came from; the pipeline counts it in the numbers when FotMob has none."""
    out = []
    if not isinstance(tn, dict):
        return ["team_news must be an object"]
    try:
        ts(tn.get("checked"))
    except (TypeError, ValueError):
        out.append("team_news.checked must be an ISO time")
    for side in ("home", "away"):
        s = tn.get(side, "missing")
        if s is None:  # no reliable team news found for this team: unknown (the numbers keep card-based bans only)
            continue
        if not isinstance(s, dict):
            out.append(f"team_news.{side} must be null or an object with out/doubtful lists")
            continue
        for kind in ("out", "doubtful"):
            rows = s.get(kind, [])
            if not isinstance(rows, list):
                out.append(f"team_news.{side}.{kind} must be a list")
                continue
            for x in rows:
                if not isinstance(x, dict) or not isinstance(x.get("name"), str) or len(x["name"].strip()) < 3:
                    out.append(f"team_news.{side}.{kind}: each player needs a name")
                elif not isinstance(x.get("reason"), str) or not x["reason"].strip():
                    out.append(f"team_news.{side}.{kind}: {x['name']} needs a reason")
                elif not isinstance(x.get("source"), str) or not x["source"].startswith("http"):
                    out.append(f"team_news.{side}.{kind}: {x['name']} needs a source URL")
                elif BETTING_SITE.search(x["source"]):
                    out.append(f"team_news.{side}.{kind}: betting site as source")
    ref = tn.get("referee")
    if ref is not None and not (isinstance(ref, dict) and isinstance(ref.get("name"), str) and ref["name"].strip()
                                and isinstance(ref.get("source"), str) and ref["source"].startswith("http")):
        out.append("team_news.referee must be null or {name, source URL}")
    return out


def problems(e):
    out = []
    if not isinstance(e, dict):
        return ["not an object"]
    ov = e.get("overall")
    if not isinstance(ov, str) or len(ov) < 60:
        out.append("overall missing or too short")
    for s in STATS:
        x = e.get(s)
        if not isinstance(x, dict):
            out.append(f"{s} missing")
            continue
        if x.get("lean") not in ("higher", "lower", "same"):
            out.append(f"{s}.lean must be higher/lower/same")
        c = x.get("call")
        if not isinstance(c, str) or not 2 <= len(c.strip()) <= 48 or "%" in c:
            out.append(f"{s}.call missing, too long or has a percentage")
        t = x.get("text")
        if not isinstance(t, str) or len(t.strip()) < 40:
            out.append(f"{s}.text missing or too short")
        p = x.get("adjust_pct")
        if not isinstance(p, (int, float)) or isinstance(p, bool) or p != p or abs(p) > MAX_PCT:
            out.append(f"{s}.adjust_pct must be a number from -{MAX_PCT:.0f} to {MAX_PCT:.0f}")
        elif (x.get("lean") == "higher" and p <= 0) or (x.get("lean") == "lower" and p >= 0) or (x.get("lean") == "same" and p != 0):
            out.append(f"{s}.adjust_pct must agree with the lean (higher > 0, lower < 0, same = 0)")
    src = e.get("sources")
    if not isinstance(src, list) or not src or not all(isinstance(u, str) and u.startswith("http") for u in src):
        out.append("sources must be a non-empty list of URLs")
    elif any(BETTING_SITE.search(u) for u in src):
        out.append("betting site in sources")
    text = " ".join([str(e.get("overall", ""))] + [str((e.get(s) or {}).get(k, "")) for s in STATS for k in ("call", "text")])
    m = FORBIDDEN.search(text)
    if m:
        out.append(f"wording not allowed: {m.group(0)!r}")
    if "team_news" in e:
        out += team_news_problems(e["team_news"], src if isinstance(src, list) else [])
    if e.get("written_at"):
        try:
            ts(e["written_at"])
        except ValueError:
            out.append("written_at is not an ISO time")
    return out


def posted():
    """{match id: kickoff} for every upcoming match the site shows with an estimate."""
    meta = json.load(open(os.path.join(ROOT, "site", "data", "meta.json")))
    out = {}
    for lg in meta["leagues"]:
        try:
            L = json.load(open(os.path.join(ROOT, "site", "data", f"league-{lg['key']}.json")))
        except (OSError, ValueError):
            continue
        for u in L.get("upcoming", []):
            if u.get("prediction"):
                out[u["id"]] = u["kickoff"]
    return out


def kickoffs():
    out = {}
    for f in glob.glob(os.path.join(ROOT, "data", "predictions", "*", "*", "*.json")):
        out[os.path.basename(f)[:-5]] = None
    for f in glob.glob(os.path.join(ROOT, "data", "predictions", "*", "*", "*.json")):
        try:
            out[os.path.basename(f)[:-5]] = json.load(open(f))["kickoff"]
        except (OSError, ValueError, KeyError):
            pass
    return out


def due(view, ko, now):
    """True when the stages (tools/analyst_briefs.py plan) ask for this view to be done again now."""
    if not view.get("written_at"):
        return True
    hours, age = (ts(ko) - now).total_seconds() / 3600, (now - ts(view["written_at"])).total_seconds() / 3600
    return plan(hours, view, age, hours + age, view_inputs.gaps(view, hours)) is not None


def coverage(views):
    now = datetime.now(timezone.utc)
    ps = {i: ko for i, ko in posted().items() if now < ts(ko) <= now + timedelta(hours=JUDGE_HOURS)}
    missing = [i for i in ps if i not in views]
    unsized = [i for i in ps if i in views and not all(isinstance((views[i].get(s) or {}).get("adjust_pct"), (int, float)) for s in STATS)]
    stale = [i for i, ko in ps.items() if i in views and due(views[i], ko, now)]
    gap = {}
    for i, ko in ps.items():
        if i in views:
            for n in view_inputs.gaps(views[i], (ts(ko) - now).total_seconds() / 3600):
                gap[n] = gap.get(n, 0) + 1
    gap_txt = ", ".join(f"{n} {c}" for n, c in sorted(gap.items())) or "none"
    print(f"coverage: {len(ps) - len(missing)} of {len(ps)} posted matches kicking off within {JUDGE_HOURS} h have a subjective view; "
          f"{len(missing)} missing, {len(unsized)} without sizes, {len(stale)} due their next check (full research, last 6 h, or a missing input); "
          f"missing inputs: {gap_txt} (python tools/view_inputs.py lists them)")
    return missing, stale


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--coverage", action="store_true")
    ap.add_argument("--prune", action="store_true", help="only prune (no files to merge)")
    a = ap.parse_args()
    store = json.load(open(PATH)) if os.path.exists(PATH) else {"matches": {}}
    views = store.setdefault("matches", {})
    if a.coverage:
        coverage(views)
        return
    if a.prune:
        a.files = []
    now = datetime.now(timezone.utc)
    ko_all = kickoffs()
    good, bad = {}, 0
    for f in a.files:
        try:
            data = json.load(open(f))
        except (OSError, ValueError) as ex:
            print(f"{f}: unreadable ({ex})")
            bad += 1
            continue
        for mid, e in (data.get("matches") or {}).items():
            pr = problems(e)
            k = ko_all.get(str(mid))
            if k and isinstance(e, dict):  # an input missing at this distance from kick-off must say what was searched
                h = (ts(k) - now).total_seconds() / 3600
                for n in view_inputs.unexplained(e, h):
                    pr.append(f"{n} missing {h:.0f} h before kick-off: fill it, or say what was searched in inputs.{n}.searched")
            if pr:
                bad += 1
                print(f"{f} {mid}: " + "; ".join(pr))
            else:
                e.setdefault("written_at", now.isoformat(timespec="seconds"))
                tn = e.get("team_news") or {}
                urls = [x.get("source") for side in ("home", "away") for k in ("out", "doubtful")
                        for x in ((tn.get(side) or {}).get(k) or [])] + [(tn.get("referee") or {}).get("source")]
                e["sources"] = list(dict.fromkeys(e["sources"] + [u for u in urls if u]))  # shown on the site too
                good[str(mid)] = e
    print(f"{len(good)} valid views, {bad} with problems")
    if a.check:
        sys.exit(1 if bad else 0)
    views.update(good)
    ko = kickoffs()
    for mid in list(views):
        k = ko.get(mid)
        if not k or now - ts(k) > timedelta(days=3) or ts(k) - now > timedelta(hours=JUDGE_HOURS):
            del views[mid]  # no estimate on file, kicked off over 3 days ago, or not yet within JUDGE_HOURS (3 days) of kick-off
    with open(PATH, "w") as f:
        json.dump(store, f, indent=1, ensure_ascii=False)
    print(f"analyst.json now holds {len(views)} views")
    coverage(views)


if __name__ == "__main__":
    main()
