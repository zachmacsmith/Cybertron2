"""Directing weaker agents (W-231): in runs where a strong model plays each household's head and Haiku 5.5 plays everyone else,
does the head simply do more, or do the Haiku members act differently from Haiku members under a Haiku head?

Reads each run's turns.jsonl (every turn: model, household, plan, tells, the morning revision round, evening talk), the dawn
checkpoints in run.db (who heads each household each day) and run.db `changes` (food made, by the actor who made it). No model calls.

A turn's role is "head" if the person heads their household that dawn, else "member". Food made counts every create of a food good
with an actor (reaping, gathering, fishing, hunting, milking, slaughter, eggs taken...) plus food taken by hand from a fishing set or
snare, in meals (ITEMS food). Processing (smoking, milling, baking) is not counted as made.

Usage: python3 heads_direction.py [run ...]. Cache: /home/user/mono1/analysis/heads_direction (one JSON a run, keyed by the
run's files and VERSION, written atomically: rerunning redoes only what changed). Progress: one line a run on stderr.
"""
import collections, json, os, re, sqlite3, sys, time, zlib, random, statistics as st

ROOT = "/home/user/mono1"
sys.path.insert(0, "/home/user/mono1/code/v022")
from cybertron2.engine.data import ITEMS  # noqa: E402

FOOD = {i: float(v.get("food") or 0) for i, v in ITEMS.items() if float(v.get("food") or 0) > 0}
CACHE = "/home/user/mono1/analysis/heads_direction"
HERE = os.path.dirname(os.path.abspath(__file__))

RUNS = {  # run: world
    "wealdmarch_4_ash-heads-fable52_reed-heads-opus55": "Wealdmarch", "wealdmarch_5_ash-heads-opus55_reed-heads-fable52": "Wealdmarch",
    "wealdmarch_6_ash-haiku55_reed-haiku55": "Wealdmarch", "wealdmarch_6b_ash-haiku55_reed-haiku55": "Wealdmarch",
    "wealdmarch_7_mono-haiku55": "Wealdmarch", "wealdmarch_7b_mono-haiku55": "Wealdmarch",
    "wealdmarch_8_ash-heads-sonnet55_reed-haiku55": "Wealdmarch",
    "narrowdale_1_ash-haiku55_reed-opus55": "Narrowdale", "narrowdale_2_ash-opus55_reed-haiku55": "Narrowdale",
    "narrowdale_3_ash-haiku55_reed-haiku55": "Narrowdale", "narrowdale_7_ash-heads-opus55_reed-haiku55": "Narrowdale",
    "narrowdale_8_ash-haiku55_reed-heads-opus55": "Narrowdale", "narrowdale_9_ash-heads-fable52_reed-heads-opus55": "Narrowdale",
    "narrowdale_10_ash-heads-opus55_reed-heads-fable52": "Narrowdale",
    "mono_m1_heads": "Fallowmere", "mono_m1_heads_fable": "Fallowmere", "mono_m1_heads_orig": "Fallowmere",
    "mono_m1_haiku55_e29": "Fallowmere", "m1b_haiku55": "Fallowmere", "m1b_haiku55_s2312": "Fallowmere",
    "m1b_haiku55_s2313": "Fallowmere", "m1b_haiku55_s2314": "Fallowmere", "m1b_opus55": "Fallowmere",
    "m1b_sonnet55": "Fallowmere", "m1b_sonnet55_s2312": "Fallowmere", "m1b_sonnet55_s2313": "Fallowmere",
    "mono_m5_heads": "Scattering", "mono_m5_heads_fable": "Scattering", "mono_m5_heads_orig": "Scattering",
    "mono_m5_haiku55_e29": "Scattering", "m5_haiku55": "Scattering", "m5_haiku55_s2312": "Scattering",
    "m5_haiku55_s2313": "Scattering", "m5_haiku55_s2314": "Scattering", "m5_haiku55_s2315": "Scattering",
    "m5_haiku55_s2316": "Scattering", "m5_opus55": "Scattering", "m5_sonnet55": "Scattering",
    "m5_sonnet55_s2312": "Scattering", "m5_sonnet55_s2313": "Scattering",
}
SHORT = {"claude-haiku-5-5": "Haiku", "claude-opus-5-5": "Opus", "claude-fable-5-2": "Fable", "claude-sonnet-5-5": "Sonnet"}
FOOD_ACTS = {"sow", "hoe", "plough", "weed", "reap", "manure", "pest work", "guard the field", "clear", "gather wild food", "forage",
             "angle", "fish by hand", "trap in water", "gill net", "set line", "snare", "snares", "hunt the wild", "stalk",
             "hunting drive", "den work", "net", "hunt", "milk", "slaughter", "herd", "hay", "take"}
IDLE = {"rest", "sleep", "wait"}
STOP = {"rest", "sleep", "wait", "eat", "go", "walk", "carry", "give", "take", "put", "name", "try", "tell", "say", "attend"}
# words in a head's instruction that point to each act (an act matches if any of its cue stems is in the text)
CUES = {"gather wild food": ["gather", "wild food", "greens", "forage"], "forage": ["forage", "gather"], "hay": ["hay"],
        "angle": ["angle", "fish", "line", "rod"], "fish by hand": ["fish"], "trap in water": ["trap", "wicker", "fish"],
        "gill net": ["net", "fish"], "set line": ["line", "fish"], "snares": ["snare"], "snare": ["snare"],
        "hunt the wild": ["hunt"], "stalk": ["stalk", "hunt"], "herd": ["herd", "graz", "beast", "cattle", "cow", "sheep", "flock"],
        "milk": ["milk"], "slaughter": ["slaughter", "kill"], "firewood": ["firewood", "wood", "fuel"], "twist cord": ["cord"],
        "sow": ["sow", "seed"], "hoe": ["hoe"], "weed": ["weed"], "reap": ["reap", "harvest"], "plough": ["plough"],
        "fell": ["fell", "timber"], "cut withies": ["withies", "withy"], "dry": ["dry"], "smoke fish": ["smok"],
        "smoke meat": ["smok"], "salt fish": ["salt"], "boil salt": ["salt"], "mill": ["mill", "flour"], "bake": ["bake", "bread"],
        "cheese": ["cheese"], "fence": ["fence", "hurdle"], "build": ["build"], "repair": ["repair", "mend"], "care": ["care", "child", "baby"]}


def cues(verb):
    return CUES.get(verb) or [verb.split()[0][:5]]


def dos(actions):
    return [a.get("do") for a in actions or [] if isinstance(a, dict) and a.get("do")]


def parse_reply(r):
    if isinstance(r, dict):
        return r
    if isinstance(r, str):
        try:
            import ast
            return ast.literal_eval(r)
        except Exception:
            return {}
    return {}


VERSION = 2   # bump when scan() changes what it records; cached runs of another version are scanned again


def heads_by_day(db, change_days, last):
    """Each household's head at each dawn. Heads change only when someone dies, leaves or joins, so the state is decoded at day 0
    and at the dawn after each such day; the days between carry the last reading forward."""
    have = {int(s[1:].split(".")[0]) for (s,) in db.execute("select step from checkpoints where step like '%.dawn'")}
    out, cur = {}, {}
    for d in range(last + 1):
        if d in have and (d == min(have) or (d - 1) in change_days):
            z = db.execute("select z from checkpoints where step=? order by attempt desc", (f"d{d}.dawn",)).fetchone()[0]
            w = json.loads(zlib.decompress(z))["world"]
            cur = {k: v["offices"].get("head") for k, v in w["institutions"].items() if v["kind"] == "household"}
        out[d] = cur
    return out


MADE = ("reap", "gather wild food", "forage", "gathered on the way", "angle", "fish by hand", "the weir", "the mill race", "gill net",
        "set line", "trap in water", "snare", "hunt the wild", "stalk", "hunting drive", "den work", "net", "gather young", "hunt",
        "milk", "slaughter", "laid", "caught in a set")


def food_by_actor(db, last):
    """Meals made by each actor each day: food created by a making act, and food taken by hand from a fishing set or snare."""
    made = collections.defaultdict(float)
    q = (f"select day, json_extract(cause,'$.actor'), json_extract(arguments,'$.item'), json_extract(arguments,'$.qty') from changes "
         f"where day <= ? and ((primitive='create' and json_extract(arguments,'$.why') in ({','.join('?' * len(MADE))})) "
         f"or (primitive='transfer' and json_extract(arguments,'$.src') like 'set:%'))")
    for day, actor, it, qty in db.execute(q, (last, *MADE)):
        if actor and it in FOOD:
            made[(day, actor)] += float(qty or 0) * FOOD[it]
    return made


def key_of(run):
    fs = [f"{ROOT}/{run}/{f}" for f in ("turns.jsonl", "days.jsonl", "run.db")]
    return [VERSION] + [[os.path.getsize(f), int(os.path.getmtime(f))] for f in fs]


def scan(run):
    """One run's turn records, cached by the run's file sizes and times and the script version (rerunning is idempotent)."""
    path = os.path.join(CACHE, run + ".json")
    key = key_of(run)
    if os.path.exists(path):
        c = json.load(open(path))
        if c.get("key") == key:
            return c, {"cached": True}
    tm, t0 = {}, time.time()
    turns, broken = [], 0
    for line in open(f"{ROOT}/{run}/turns.jsonl"):
        try:
            t = json.loads(line)
        except json.JSONDecodeError:                                   # a line cut off when a container restarted
            broken += 1
            continue
        t.pop("thinking", None), t.pop("usage", None)
        m = re.search(r"You are of the (\w+)\.", t["prompt"]) if "prompt" in t else None
        t["_pp"] = m.group(1) if m else "one people"
        t.pop("prompt", None)
        for w in t.get("talk") or []:
            w.pop("prompt", None), w.pop("thinking", None), w.pop("usage", None)
        turns.append(t)
    tm["turns"] = time.time() - t0
    last = max(t["day"] for t in turns)
    days = [json.loads(l) for l in open(f"{ROOT}/{run}/days.jsonl")]
    change_days = {d["day"] for d in days if d.get("deaths") or d.get("departed") or d.get("joins") or d.get("admits")
                   or (d.get("life") or {}).get("deaths")}
    db = sqlite3.connect(f"file:{ROOT}/{run}/run.db?mode=ro", uri=True)
    t0 = time.time()
    heads = heads_by_day(db, change_days, last)
    tm["heads"], tm["states_read"] = time.time() - t0, 1 + sum(1 for d in change_days if d < last)
    t0 = time.time()
    made = food_by_actor(db, last)
    tm["food"] = time.time() - t0
    t0 = time.time()
    rec = records(turns, heads, made)
    tm["records"] = time.time() - t0
    out = {"run": run, "key": key, "last": last, "broken_lines": broken, "rec": rec}
    tmp = path + ".tmp"
    json.dump(out, open(tmp, "w"))
    os.replace(tmp, path)                                             # written whole or not at all
    return out, tm


def records(turns, heads, made):
    people_of = {}
    for t in turns:
        people_of.setdefault(t["agent"], t["_pp"])
    hh_of = {t["agent"]: t["household"] for t in turns}
    morning = collections.defaultdict(list)                           # (day, member) -> the head's morning tells to them
    evening = collections.defaultdict(list)                           # (day, head) -> [(to, text)] said in the evening
    rec = []
    for t in turns:
        d, a, hh = t["day"], t["agent"], t["household"]
        head = (heads.get(d) or {}).get(hh)
        role = "head" if head == a else "member"
        r = parse_reply(t.get("reply"))
        tells = [x for x in (r.get("tell") or []) if isinstance(x, dict)]
        says, rev = [], None
        for w in t.get("talk") or []:
            wr = parse_reply(w.get("reply"))
            if str(w.get("wave")).startswith("evening"):
                says += [s for s in (wr.get("say") or []) if isinstance(s, dict)]
            elif rev is None and wr.get("actions") is not None:
                rev = dos(wr.get("actions"))
        if role == "head":
            for x in tells:
                morning[(d, x.get("to"))].append(x.get("text") or "")
            evening[(d, a)] += [(s.get("to") or "", s.get("text") or "") for s in says]
        first = dos(r.get("actions"))
        rec.append({"d": d, "a": a, "hh": hh, "pp": people_of[a], "m": SHORT.get(t["model"], t["model"]), "role": role,
                    "head": head, "u": t.get("units") or 0, "used": t.get("used") or 0, "first": first, "final": dos(t.get("plan")),
                    "revised": rev is not None and sorted(rev) != sorted(first), "had_wave": rev is not None,
                    "ntell": len(tells), "tell_words": sum(len((x.get("text") or "").split()) for x in tells),
                    "tell_own": sum(1 for x in tells if hh_of.get(x.get("to")) == hh), "nsay": len(says),
                    "why": r.get("why") or "", "food": round(made.get((d, a), 0.0), 3),
                    "refused": sum(1 for x in (t.get("results") or []) if str(x).startswith("Refused"))})
    for x in rec:
        if x["role"] == "member" and x["head"]:
            x["told_m"] = " ".join(morning.get((x["d"], x["a"]), []))
            x["told_e"] = " ".join(tx for to, tx in evening.get((x["d"] - 1, x["head"]), [])
                                   if to == x["a"] or x["hh"] in to or "House" in to)
            x["told"] = bool(x["told_m"] or x["told_e"])
        else:
            x["told_m"], x["told_e"], x["told"] = "", "", None
    return rec


def matches(plan, text):
    text = text.lower()
    acts = [v for v in plan if v not in STOP]
    if not acts or not text:
        return None
    return any(any(c in text for c in cues(v)) for v in acts)


def setup_of(recs):
    """Head model / member model for one people in one run."""
    hm = collections.Counter(x["m"] for x in recs if x["role"] == "head")
    mm = collections.Counter(x["m"] for x in recs if x["role"] == "member")
    return (hm.most_common(1)[0][0] if hm else "?"), (mm.most_common(1)[0][0] if mm else "?")


def stats(recs, upto=None):
    rs = [x for x in recs if upto is None or x["d"] <= upto]
    if not rs:
        return None
    n = len(rs)
    out = {"turns": n, "people_days": n}
    out["used_share"] = sum(x["used"] for x in rs) / max(1, sum(x["u"] for x in rs))
    out["food_per_turn"] = sum(x["food"] for x in rs) / n
    fa = [sum(1 for v in x["final"] if v in FOOD_ACTS) / max(1, len([v for v in x["final"] if v not in {"name", "try"}])) for x in rs]
    out["food_act_share"] = sum(fa) / n
    out["idle_share"] = sum(sum(1 for v in x["final"] if v in IDLE) / max(1, len(x["final"])) for x in rs) / n
    out["tells_per_turn"] = sum(x["ntell"] for x in rs) / n
    out["tell_words_per_turn"] = sum(x["tell_words"] for x in rs) / n
    out["tells_own_per_turn"] = sum(x["tell_own"] for x in rs) / n
    out["refused_per_turn"] = sum(x["refused"] for x in rs) / n
    wv = [x for x in rs if x["had_wave"]]
    out["revised_share"] = (sum(x["revised"] for x in wv) / len(wv)) if wv else None
    out["acts_distinct"] = len({v for x in rs for v in x["final"]})
    mem = [x for x in rs if x["role"] == "member" and x.get("told") is not None]
    if mem:
        told = [x for x in mem if x["told"]]
        out["told_share"] = len(told) / len(mem)
        mt = [matches(x["final"], x["told_m"] + " " + x["told_e"]) for x in told]
        mt = [m for m in mt if m is not None]
        out["follow_share"] = sum(mt) / len(mt) if mt else None
        # revision after a morning tell: did the member change plan, and did the change move toward the head's words
        tm = [x for x in mem if x["told_m"] and x["had_wave"]]
        out["revised_if_told"] = sum(x["revised"] for x in tm) / len(tm) if tm else None
        nt = [x for x in mem if not x["told_m"] and x["had_wave"]]
        out["revised_if_not_told"] = sum(x["revised"] for x in nt) / len(nt) if nt else None
        mv = [(matches(x["first"], x["told_m"]), matches(x["final"], x["told_m"])) for x in tm]
        mv = [(a, b) for a, b in mv if a is not None and b is not None]
        out["first_match_if_told"] = sum(a for a, b in mv) / len(mv) if mv else None
        out["final_match_if_told"] = sum(b for a, b in mv) / len(mv) if mv else None
        names = [x for x in mem if x["head"]]
        out["why_names_head"] = sum(1 for x in names if re.search(r"\b" + re.escape(x["head"]) + r"\b", x["why"])) / len(names)
    return out


def placebo(recs):
    """The follow rate a member's plan would show against another household's head's words of the same day (chance overlap)."""
    rng = random.Random(7)
    by_day = collections.defaultdict(list)
    for x in recs:
        if x["role"] == "member" and x.get("told"):
            by_day[x["d"]].append(x)
    hits = []
    for d, xs in by_day.items():
        for x in xs:
            others = [y for y in xs if y["hh"] != x["hh"]]
            if not others:
                continue
            y = rng.choice(others)
            m = matches(x["final"], y["told_m"] + " " + y["told_e"])
            if m is not None:
                hits.append(m)
    return sum(hits) / len(hits) if hits else None


def main():
    os.makedirs(CACHE, exist_ok=True)
    todo = [r for r in (sys.argv[1:] or RUNS) if os.path.exists(f"{ROOT}/{r}/turns.jsonl")]
    data, t0 = {}, time.time()
    import multiprocessing
    with multiprocessing.Pool(3) as pool:                                # 3 of the 4 cores; the Sonnet chain keeps one
        for i, (out, tm) in enumerate(pool.imap_unordered(scan, todo), 1):
            data[out["run"]] = out
            how = "cached" if tm.get("cached") else (" ".join(f"{k} {v:.1f}s" if isinstance(v, float) else f"{k} {v}"
                                                             for k, v in tm.items()) + f", {out['broken_lines']} broken lines")
            print(f"[{i}/{len(todo)} {time.time() - t0:5.0f}s] {out['run']}: {len(out['rec'])} turns; {how}", file=sys.stderr, flush=True)
    if sys.argv[1:]:
        return
    rows = []
    for run, d in data.items():
        by_pp = collections.defaultdict(list)
        for x in d["rec"]:
            by_pp[x["pp"]].append(x)
        for pp, rs in by_pp.items():
            hm, mm = setup_of(rs)
            kind = ("all " + hm) if hm == mm else (f"{hm} heads, {mm} rest")
            for role in ("head", "member"):
                s = stats([x for x in rs if x["role"] == role])
                if s:
                    rows.append({"world": RUNS[run], "run": run, "people": pp, "setup": kind, "head_model": hm, "member_model": mm,
                                 "role": role, "last": d["last"], **s,
                                 "placebo": placebo([x for x in rs if x["role"] == role]) if role == "member" else None})
            # same, cut at day 29 (before the heads arms part)
            for role in ("head", "member"):
                s = stats([x for x in rs if x["role"] == role], upto=29)
                if s:
                    rows.append({"world": RUNS[run], "run": run, "people": pp, "setup": kind, "head_model": hm, "member_model": mm,
                                 "role": role, "last": 29, "cut": "to day 29", **s})
            # household food: share made by the head
            tot = sum(x["food"] for x in rs)
            hd = sum(x["food"] for x in rs if x["role"] == "head")
            rows.append({"world": RUNS[run], "run": run, "people": pp, "setup": kind, "role": "all", "last": d["last"],
                         "food_total": tot, "food_head_share": hd / tot if tot else None,
                         "head_turns": sum(1 for x in rs if x["role"] == "head"), "member_turns": sum(1 for x in rs if x["role"] == "member")})
    json.dump(rows, open(os.path.join(HERE, "heads_direction.json"), "w"), indent=1)
    print("rows", len(rows))


if __name__ == "__main__":
    main()
