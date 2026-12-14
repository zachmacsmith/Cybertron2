"""Where food came from in every main run, what each source cost in work, and what it returned on work and on capital (14 Dec,
overnight; feeds the food recalibration, Q-251).

For each run (Narrowdale 1, 2, 3, 7, 8, 9, 10; Marchwater 1, 2; Fallowmere monocultures m1b_*; the Scattering m5_*; the heads arms
mono_m1_heads(_fable), mono_m5_heads(_fable)) it reads, read-only:

  run.db `changes`   every `create` of a food good (the engine's own ledger: item, qty, why, actor), every `destroy` of one (eaten,
                     spoilt, eaten in store by wild kinds, used as seed, used in a craft), and every `transfer` of one (to find set
                     catches tended, carcass meat recovered and food passed between households);
  run.db `events`    every act of work (kind work/make, with its technique), for the acts each source took;
  run.db checkpoints the first and last dawn: food in store, herds, hens, fields, gear, and the wild stocks (fish, shallows, plants,
                     game) the sources draw on;
  days.jsonl         what each person ate (meal items), person-nights, hungry nights and the units of work each person had;
  turns.jsonl        each agent's household.

Food value is ITEMS[item]["food"] (meals a unit, current engine). Units of work per act are TECHNIQUES[tech]["units"] (the engine
records no units spent per act); a day's work is about 6 units (PHYSICS units: 5 to 7 by season).

    python3 docs/review/40_bicultural/overnight_14dec/food_returns.py [--root /home/user/mono1] [--cache DIR] [--jobs 3]

Writes food_returns.json, the tables at the foot of food_returns.md (below its marker line; the findings above it are
kept) and food_returns_*.png beside this file. The
per-run scan is slow (a full pass over each run's change journal, 1 GB for a long run); --cache keeps each run's scan as JSON.
"""
import argparse
import collections
import glob
import json
import os
import sqlite3
import sys
import time
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, REPO)
from cybertron2.engine.data import ITEMS, TECHNIQUES  # noqa: E402

FOOD = {i: float(v.get("food") or 0) for i, v in ITEMS.items() if float(v.get("food") or 0) > 0}
SEEDS = {"grain", "rye", "beans"}

# ---------------------------------------------------------------------------------------------------- what makes food: by `why`
PRIMARY = ["fields", "gathering", "fishing: line", "fishing: by hand", "fishing: weir", "fishing: water sets",
           "hunting: active", "hunting: snares", "milk", "slaughter", "beasts died", "eggs"]
INCOME = [s for s in PRIMARY if s != "beasts died"]         # a herd beast dead of sickness or hunger lies as a carcass: not income
LOSS_WORDS = ("spoilt", "went off", "eaten in store by wild kinds", "robbed", "eaten by vermin", "taken from the snare", "broke free",
              "eaten by carrion")


def is_loss(why):
    """A destroy that is a loss of food (not eaten, sown or worked up), and not of a dead herd beast's carcass."""
    return "(carcass)" not in why and any(why.startswith(w) for w in LOSS_WORDS)
HUNT_TECHS = {"hunt the wild", "stalk", "hunting drive", "den work", "net", "gather young", "hunt"}
PROCESS_WHYS = {"smoke fish", "smoked", "hot smoke fish", "dry fish", "dry", "hot smoke meat", "smoke meat", "dry meat", "salt fish",
                "salt meat", "water mill", "hand mill", "mill", "bread", "cheese", "leach acorns", "butter", "hard cure fish",
                "hard cure meat", "hearth rack", "cure", "bake", "malt"}


def source_of(why, item, dst):
    """The source a food `create` belongs to, 'processing' for a craft's or a process's output, or None (left lying, not income)."""
    w = why or ""
    if w == "reap":
        return "fields"
    if w in ("gather wild food", "forage", "gathered on the way"):
        return "gathering"
    if w == "angle":
        return "fishing: line"
    if w == "fish by hand":
        return "fishing: by hand"
    if w in ("the weir", "the mill race"):
        return "fishing: weir"
    if w == "caught in a set":
        return "fishing: water sets" if item in ("fish", "eel", "salmon", "lamprey") else "hunting: snares"
    if w in ("gill net", "set line", "trap in water"):
        return "fishing: water sets"
    if w == "snare":
        return "hunting: snares"
    if w in HUNT_TECHS:
        return "hunting: active"
    if w == "milk":
        return "milk"
    if w == "slaughter":
        return "slaughter"
    if w.startswith("a dead "):
        return "beasts died"
    if w == "laid":
        return "eggs"
    if w in ("left by the hunter",):
        return None
    return "processing"


# ---------------------------------------------------------------------------------------------------- what work each source took
ACT_SOURCE = {"sow": "fields", "hoe": "fields", "plough": "fields", "weed": "fields", "reap": "fields", "manure": "fields",
              "pest work": "fields", "guard the field": "fields", "burn the stubble": "fields", "clear": "fields", "dung": "fields",
              "select seed": "fields", "ditch": "fields", "terrace": "fields",
              "gather wild food": "gathering", "forage": "gathering",
              "angle": "fishing: line", "fish by hand": "fishing: by hand",
              "trap in water": "fishing: water sets", "gill net": "fishing: water sets", "set line": "fishing: water sets",
              "snare": "hunting: snares",
              "hunt the wild": "hunting: active", "stalk": "hunting: active", "hunting drive": "hunting: active",
              "den work": "hunting: active", "net": "hunting: active", "gather young": "hunting: active", "hunt": "hunting: active",
              "milk": "milk", "slaughter": "slaughter", "herd": "herd upkeep", "hay": "herd upkeep", "shut": "hens and store"}
# the work of a fishing set and a snare line is also its tending: counted from the set's catch taken in hand (one act a set a day)

ITEM_CLASS = {}
for _i in ("grain", "rye", "beans", "green grain", "green rye", "green beans", "flour", "bread", "meal", "malt"):
    ITEM_CLASS[_i] = "grain and beans"
for _i in ("fish", "smoked fish", "hot-smoked fish", "dried fish", "salt fish", "hard-cured fish", "smoking fish", "drying fish", "eel",
           "salmon"):
    ITEM_CLASS[_i] = "fish"
for _i in ("meat", "smoked meat", "hot-smoked meat", "dried meat", "salt meat", "hard-cured meat", "smoking meat", "drying meat",
           "offal"):
    ITEM_CLASS[_i] = "meat"
for _i in ("milk", "cheese", "butter", "curd"):
    ITEM_CLASS[_i] = "milk and cheese"
ITEM_CLASS["egg"] = "eggs"
for _i in ("greens", "roots", "berries", "hedge fruit", "hazel nuts", "beech nuts", "acorns", "acorn meal", "mushrooms",
           "watercress", "samphire", "wild food"):
    ITEM_CLASS[_i] = "wild plants"

GEAR = ("fishing rod", "hand line", "crude weapon", "copper weapon", "snares", "wicker trap", "gill net", "dip net", "crude tool",
        "copper tool", "wooden plough", "harness", "hen")


# ---------------------------------------------------------------------------------------------------- the runs
def runs(root):
    out = []
    pats = ["narrowdale_1_*", "narrowdale_2_*", "narrowdale_3_*", "narrowdale_7_*", "narrowdale_8_*", "narrowdale_9_*",
            "narrowdale_10_*", "marchwater_1_ash-sonnet55_reed-haiku55", "marchwater_2_ash-haiku55_reed-sonnet55", "m1b_*", "m5_*",
            "mono_m1_heads", "mono_m1_heads_fable", "mono_m5_heads", "mono_m5_heads_fable"]
    for p in pats:
        for r in sorted(glob.glob(os.path.join(root, p))):
            if os.path.isdir(r) and not r.endswith("aborted_d0") and "bot8" not in r and os.path.exists(os.path.join(r, "run.db")):
                out.append(r)
    return out


def world_of(name):
    if name.startswith("narrowdale"):
        return "Narrowdale"
    if name.startswith("marchwater"):
        return "Marchwater"
    if name.startswith(("m1b", "mono_m1")):
        return "Fallowmere"
    return "the Scattering"


def label_of(name, spec):
    if name.startswith(("narrowdale", "marchwater")):
        n = name.split("_")[1]
        rest = name.split("_", 2)[2].replace("heads-", "heads ").replace("ash-", "Ash ").replace("reed-", "Reed ")
        return f"{world_of(name)} {n} ({rest.replace('_', ', ')})"
    if name.startswith("mono_"):
        return f"{world_of(name)} heads: " + ("Fable" if "fable" in name else "Opus") + " heads, Haiku rest"
    m = name.split("_")[1]
    seed = name.split("_s")[-1] if "_s23" in name else str(spec.get("seed"))
    return f"{'Fallowmere' if name.startswith('m1b') else 'Scattering'} {m} s{seed}"


# ---------------------------------------------------------------------------------------------------- one run's scan
def load_ck(db, step):
    row = db.execute("select z from checkpoints where step=? order by attempt desc limit 1", (step,)).fetchone()
    return json.loads(zlib.decompress(row[0]))["world"] if row else None


def dawns(db):
    st = [s for (s,) in db.execute("select step from checkpoints where step like '%.dawn'")]
    return sorted(set(st), key=lambda s: int(s[1:].split(".")[0]))


def hh_maps(w, agent_hh):
    """person -> household, building -> household, from a world (institutions, claims) and the agents' turns."""
    person = dict(agent_hh)
    for iid, i in (w.get("institutions") or {}).items():
        if i.get("kind") == "household":
            for m in i.get("members") or []:
                person[m] = iid
    hh_names = {iid: (i.get("name") or iid) for iid, i in (w.get("institutions") or {}).items() if i.get("kind") == "household"}
    bld = {}
    for c in (w.get("claims") or {}).values():
        t = c.get("thing") or []
        if len(t) == 2 and t[0] == "building" and c.get("grounds") not in ("granted", "disputed"):
            cl = c.get("claimant")
            if cl in hh_names or cl in set(person.values()):
                bld.setdefault(t[1], cl)
            elif cl in person:
                bld.setdefault(t[1], person[cl])
    return person, bld, hh_names


def snapshot(w, person, bld):
    """Food, gear, herds, hens, fields and wild stocks in a world."""
    food = collections.Counter()
    food_hh = collections.Counter()
    gear = collections.Counter()
    seed = 0.0
    for cid, c in (w.get("containers") or {}).items():
        kind = c.get("kind")
        for i, q in (c.get("goods") or {}).items():
            q = float(q or 0)
            if i in GEAR:
                gear[i] += q
            if i in FOOD and kind not in ("carcass", "set", "remains"):
                food[kind] += FOOD[i] * q
                h = person.get(c.get("of")) if kind == "hands" else bld.get(c.get("of"))
                food_hh[h or "none"] += FOOD[i] * q
                if i in SEEDS and kind == "stock":
                    seed += q
    herds = collections.Counter()
    for h in (w.get("herds") or {}).values():
        for r in ("cows", "oxen", "bulls", "young"):
            herds[r] += int(h.get(r, 0) or 0)
        herds["in_milk"] += float(h.get("in_milk", 0) or 0)
    fields = {"parcels": 0, "plots": 0.0, "broken": 0.0, "crop_left": 0.0}
    res = collections.defaultdict(lambda: [0.0, 0.0])
    seen = set()
    for p in (w.get("parcels") or {}).values():
        if p.get("cover") == "field":
            fields["parcels"] += 1
            fields["plots"] += float(p.get("size") or 0)
            fields["broken"] += float(p.get("broken") or 0) * float(p.get("size") or 0)
        for rec in [p] + list(p.get("shares") or []):
            c = rec.get("crop")
            if c and isinstance(c, dict):
                fields["crop_left"] += float(c.get("left") or 0)
        for k, r in (p.get("res") or {}).items():
            if not isinstance(r, dict) or "S" not in r:
                continue
            key = (k, round(float(r.get("S", 0)), 4), round(float(r.get("K", 0)), 4), json.dumps(r.get("seasons"), sort_keys=True))
            if k == "fish" and key in seen:                          # a body of water's stock is shared (D2-229): count once
                continue
            seen.add(key)
            if k in ("fish", "shallows", "wild greens", "roots", "watercress", "berries", "hedge fruit", "hazel nuts", "mushrooms",
                     "acorns", "samphire", "grass"):
                res[k][0] += float(r.get("S", 0))
                res[k][1] += float(r.get("K", 0))
    game = {}
    wild = w.get("wild") or {}
    areas = ((wild.get("land") or {}).get("areas") or {})
    km2 = [float(a.get("km2") or 0) for a in areas.values()]
    for k, v in ((wild.get("state") or {}).get("pop") or {}).items():
        if isinstance(v, list) and km2 and len(v) == len(km2):
            game[k] = round(sum(float(x) * a for x, a in zip(v, km2)), 1)
    alive = sum(1 for x in (w.get("people") or {}).values() if x.get("alive"))
    return {"food": {k: round(v, 1) for k, v in food.items()}, "food_total": round(sum(food.values()), 1),
            "food_hh": {k: round(v, 1) for k, v in food_hh.items()}, "gear": {k: round(v, 2) for k, v in gear.items()},
            "seed_in_store": round(seed, 1), "herds": dict(herds), "fields": {k: round(v, 2) for k, v in fields.items()},
            "res": {k: [round(a, 1), round(b, 1)] for k, (a, b) in res.items()}, "game_heads": game, "alive": alive}


def scan(run):
    name = os.path.basename(run)
    spec = json.load(open(os.path.join(run, "run.json")))["spec"]
    agent_hh = {}
    for line in open(os.path.join(run, "turns.jsonl")):
        t = json.loads(line)
        if t.get("household"):
            agent_hh[t["agent"]] = t["household"]
    days = [json.loads(x) for x in open(os.path.join(run, "days.jsonl"))]
    last = days[-1]["day"] if days else 0
    db = sqlite3.connect(f"file:{run}/run.db?mode=ro", uri=True)
    ds = dawns(db)
    w0, w1 = load_ck(db, ds[0]), load_ck(db, ds[-1])
    p0, b0, hn0 = hh_maps(w0, agent_hh)
    p1, b1, hn1 = hh_maps(w1, agent_hh)
    person = {**p0, **p1}
    bld = {**b0, **b1}

    def hh_of_container(cid):
        k, _, of = cid.partition(":")
        if k == "hands":
            return person.get(of)
        if k == "stock":
            return bld.get(of)
        return None

    prod = collections.defaultdict(lambda: collections.defaultdict(float))       # source -> household -> meals
    prod_season = collections.defaultdict(lambda: collections.defaultdict(float))  # source -> season index -> meals
    prod_items = collections.defaultdict(lambda: collections.defaultdict(float))   # source -> item -> qty
    whys = collections.Counter()
    destroyed = collections.defaultdict(float)                                    # why -> meals
    eaten_items = collections.Counter()
    seed = collections.Counter()                                                  # item -> qty sown
    seed_hh = collections.Counter()
    craft_in = 0.0
    set_taken = collections.defaultdict(float)                                    # source -> meals taken from its sets by hand
    set_tends = {}                                                                # (day, actor, set) -> source
    set_src = {}                                                                  # set container -> the source its catch is
    carcass_taken = 0.0
    flows = collections.defaultdict(float)                                        # (verb, from hh, to hh) -> meals
    q = ("select day, step, primitive, arguments, cause from changes where primitive in ('create','destroy','transfer')")
    for day, step, prim, args, cause in db.execute(q):
        if day is not None and day > last:
            continue
        a = json.loads(args)
        it = a.get("item")
        if it not in FOOD:
            continue
        qty = float(a.get("qty") or 0)
        v = qty * FOOD[it]
        cz = json.loads(cause) if cause and cause != "null" else {}
        if prim == "create":
            src = source_of(a.get("why"), it, a.get("dst", ""))
            whys[f"{a.get('why')} | {it}"] += v
            if src is None:
                continue
            actor = cz.get("actor")
            h = person.get(actor) if actor else hh_of_container(a.get("dst", ""))
            prod[src][h or "none"] += v
            prod_season[src][(day or 0) // 8] += v
            if a.get("dst", "").startswith(("set:", "carcass:")):
                set_src.setdefault(a["dst"], src)
            prod_items[src][it] += qty
        elif prim == "destroy":
            why = a.get("why") or ""
            if why == "used" and cz.get("verb") == "work" and it in SEEDS:
                seed[it] += qty
                seed_hh[person.get(cz.get("actor")) or "none"] += qty * FOOD[it]
                destroyed["seed sown"] += v
            elif why == "used":
                destroyed["used in a craft"] += v
                craft_in += v
            else:
                ck = a.get("src", "").split(":")[0]
                if ck in ("carcass", "set", "remains", "pile"):                # where it went off: a carcass, a set, left lying
                    why = f"{why} ({ck})"
                destroyed[why] += v
                if why == "eaten":
                    eaten_items[it] += v
        else:                                                                     # transfer
            s, d = a.get("src", ""), a.get("dst", "")
            verb = cz.get("verb")
            if s.startswith("set:"):
                ss = set_src.get(s, "fishing: water sets" if it in ("fish", "eel", "salmon", "lamprey") else "hunting: snares")
                set_taken[ss] += v
                set_tends[(day, cz.get("actor"), s)] = ss
            elif s.startswith("carcass:"):
                carcass_taken += v
            hs, hd = hh_of_container(s), hh_of_container(d)
            if hs and hd and hs != hd:
                flows[f"{verb} | {hs} | {hd}"] += v
    acts = collections.defaultdict(lambda: collections.defaultdict(int))          # tech -> household -> acts
    for kind, actor, extra in db.execute("select kind, actor, extra from events where kind in ('work','make') and day<=?", (last,)):
        e = json.loads(extra) if extra else {}
        tech = e.get("tech")
        if tech:
            acts[tech][person.get(actor) or "none"] += 1
    weir_builds = db.execute("select count(*) from events where kind='build' and text like '%weir%' and day<=?", (last,)).fetchone()[0]
    for (d, actor, s), ss in set_tends.items():
        acts[f"(tending) {ss}"][person.get(actor) or "none"] += 1
    # days.jsonl
    pn = 0
    hungry = 0
    ate = 0.0
    ate_hh = collections.Counter()
    pn_hh = collections.Counter()
    diet = collections.Counter()
    units_avail = 0.0
    units_hh = collections.Counter()
    for d in days:
        for n, qv in (d.get("ate") or {}).items():
            pn += 1
            ate += float(qv)
            h = person.get(n) or agent_hh.get(n) or "none"
            ate_hh[h] += float(qv)
            pn_hh[h] += 1
        for n, m in (d.get("meal") or {}).items():
            for src, item, qv in m.get("ate") or []:
                diet[ITEM_CLASS.get(item, "other")] += FOOD.get(item, 0) * float(qv)
            if m.get("how") == "hungry":
                hungry += 1
        for n, wk in (d.get("work") or {}).items():
            u = float(wk.get("units") or 0)
            units_avail += u
            units_hh[person.get(n) or agent_hh.get(n) or "none"] += u
    return {"run": name, "world": world_of(name), "label": label_of(name, spec), "last_day": last,
            "models": spec.get("household_models"), "seat_models": spec.get("seat_models"),
            "households": sorted(set(person.values())), "person_nights": pn, "person_nights_hh": dict(pn_hh),
            "hungry_nights": hungry, "ate": round(ate, 1), "ate_hh": {k: round(v, 1) for k, v in ate_hh.items()},
            "diet": {k: round(v, 1) for k, v in diet.items()}, "units_available": units_avail, "units_hh": dict(units_hh),
            "prod": {s: {h: round(v, 2) for h, v in hs.items()} for s, hs in prod.items()},
            "prod_season": {s: {str(k): round(v, 2) for k, v in hs.items()} for s, hs in prod_season.items()},
            "prod_items": {s: {i: round(v, 2) for i, v in its.items()} for s, its in prod_items.items()},
            "whys": {k: round(v, 2) for k, v in whys.items()}, "destroyed": {k: round(v, 2) for k, v in destroyed.items()},
            "eaten_items": {k: round(v, 2) for k, v in eaten_items.items()},
            "seed": {k: round(v, 2) for k, v in seed.items()}, "seed_hh": {k: round(v, 2) for k, v in seed_hh.items()},
            "set_taken": dict(set_taken), "carcass_taken": round(carcass_taken, 2),
            "flows": {k: round(v, 2) for k, v in flows.items()},
            "acts": {t: dict(hs) for t, hs in acts.items()}, "weir_builds": weir_builds,
            "start": snapshot(w0, p0, b0), "end": snapshot(w1, p1, b1), "first_dawn": ds[0], "last_dawn": ds[-1]}


def eat_ledger(run):
    """Whose food each household ate (days.jsonl meals by the container eaten from): its own hands and store, or another
    household's store or hands (hosted, fed, or eating at a house not its own). Cheap: the journal is not read."""
    agent_hh = {}
    for line in open(os.path.join(run, "turns.jsonl")):
        t = json.loads(line)
        if t.get("household"):
            agent_hh[t["agent"]] = t["household"]
    db = sqlite3.connect(f"file:{run}/run.db?mode=ro", uri=True)
    ds = dawns(db)
    person, bld = dict(agent_hh), {}
    for st in (ds[0], ds[-1]):
        p_, b_, _ = hh_maps(load_ck(db, st), agent_hh)
        person.update(p_)
        bld.update(b_)
    out = collections.defaultdict(lambda: collections.Counter())
    for line in open(os.path.join(run, "days.jsonl")):
        d = json.loads(line)
        for n, m in (d.get("meal") or {}).items():
            h = person.get(n) or "none"
            for src, item, qv in m.get("ate") or []:
                k, _, of = str(src).partition(":")
                owner = person.get(of) if k == "hands" else bld.get(of) if k == "stock" else None
                key = "own" if owner == h else ("another household's" if owner else "unknown")
                out[h][key] += FOOD.get(item, 0) * float(qv)
    return {h: {k: round(v, 1) for k, v in c.items()} for h, c in out.items()}


def scan_cached(args):
    run, cache = args
    path = os.path.join(cache, os.path.basename(run) + ".json") if cache else None
    if path and os.path.exists(path) and "narrowdale_10" not in run:
        r = json.load(open(path))
        if "eat_from" not in r:
            r["eat_from"] = eat_ledger(run)
            json.dump(r, open(path, "w"))
        return r
    t0 = time.time()
    r = scan(run)
    r["eat_from"] = eat_ledger(run)
    if path:
        json.dump(r, open(path, "w"))
    print(f"{os.path.basename(run)}: {time.time() - t0:.0f}s", file=sys.stderr, flush=True)
    return r


# ---------------------------------------------------------------------------------------------------- summaries
def units(tech):
    return float((TECHNIQUES.get(tech) or {}).get("units", 1) or 1)


def summarise(r):
    """Per source: meals, acts, units, meals an act, meals a unit; diet shares; capital returns; drawdown."""
    out = {}
    acts_src = collections.Counter()
    units_src = collections.Counter()
    for tech, hs in r["acts"].items():
        n = sum(hs.values())
        if tech.startswith("(tending) "):                                      # taking a set's or the weir's catch: an act
            acts_src[tech[10:]] += n
            units_src[tech[10:]] += n
            continue
        src = ACT_SOURCE.get(tech)
        if src:
            acts_src[src] += n
            units_src[src] += n * units(tech)
    meals = {s: sum(hs.values()) for s, hs in r["prod"].items()}
    for s in PRIMARY + ["herd upkeep", "hens and store", "processing"]:
        m = meals.get(s, 0.0)
        a, u = acts_src.get(s, 0.0), units_src.get(s, 0.0)
        out[s] = {"meals": round(m, 1), "acts": round(a, 1), "units": round(u, 1), "meals_per_act": round(m / a, 2) if a else None,
                  "meals_per_unit": round(m / u, 2) if u else None}
    # fields net of seed
    seed_meals = sum(FOOD[i] * q for i, q in r["seed"].items())
    f = out["fields"]
    f["seed_meals"] = round(seed_meals, 1)
    f["net_meals"] = round(f["meals"] - seed_meals, 1)
    f["net_per_unit"] = round(f["net_meals"] / f["units"], 2) if f["units"] else None
    f["reaped_over_seed"] = round(f["meals"] / seed_meals, 2) if seed_meals else None
    crop0, crop1 = r["start"]["fields"]["crop_left"], r["end"]["fields"]["crop_left"]
    f["crop_standing_start"], f["crop_standing_end"] = crop0, crop1
    # herds: milk + slaughter + dead beasts over milk, slaughter and herding work
    herd_meals = sum(out[s]["meals"] for s in ("milk", "slaughter"))
    herd_units = sum(out[s]["units"] for s in ("milk", "slaughter", "herd upkeep"))
    out["herd, all"] = {"meals": round(herd_meals, 1), "units": round(herd_units, 1),
                        "meals_per_unit": round(herd_meals / herd_units, 2) if herd_units else None}
    total = sum(out[s]["meals"] for s in INCOME)
    for s in INCOME:
        out[s]["share"] = round(out[s]["meals"] / total, 3) if total else 0.0
    out["beasts died"]["share"] = 0.0
    fu = sum(out[s]["units"] for s in PRIMARY + ["herd upkeep", "hens and store"])
    days_n = r["last_day"] + 1
    h0, h1 = r["start"]["herds"], r["end"]["herds"]
    head0 = sum(h0.get(k, 0) for k in ("cows", "oxen", "bulls", "young"))
    head1 = sum(h1.get(k, 0) for k in ("cows", "oxen", "bulls", "young"))
    hens0, hens1 = r["start"]["gear"].get("hen", 0), r["end"]["gear"].get("hen", 0)
    hen_days = (hens0 + hens1) / 2 * days_n
    cows_milk = (h0.get("in_milk", 0) + h1.get("in_milk", 0)) / 2 * days_n
    res0, res1 = r["start"]["res"], r["end"]["res"]
    return {"by_source": out, "primary_total": round(total, 1), "food_units": round(fu, 1),
            "food_unit_share": round(fu / r["units_available"], 3) if r["units_available"] else None,
            "per_person_night": round(total / max(1, r["person_nights"]), 2),
            "ate_per_person_night": round(r["ate"] / max(1, r["person_nights"]), 2),
            "store_start": r["start"]["food_total"], "store_end": r["end"]["food_total"],
            "store_start_per_person": round(r["start"]["food_total"] / max(1, r["start"]["alive"]), 1),
            "herd_head": [head0, head1], "hens": [hens0, hens1],
            "eggs_per_hen_day": round(out["eggs"]["meals"] / hen_days, 3) if hen_days else None,
            "milk_per_cow_in_milk_day": round(out["milk"]["meals"] / cows_milk, 2) if cows_milk else None,
            "field_plots": r["start"]["fields"]["plots"],
            "fields_per_plot_per_season": round(f["meals"] / max(1e-9, r["start"]["fields"]["plots"]) / (days_n / 8), 2)
            if r["start"]["fields"]["plots"] else None,
            "fish_SK": [round(res0.get("fish", [0, 1])[0] / max(1e-9, res0.get("fish", [0, 1])[1]), 2),
                        round(res1.get("fish", [0, 1])[0] / max(1e-9, res1.get("fish", [0, 1])[1]), 2)],
            "shallows_SK": [round(res0.get("shallows", [0, 1])[0] / max(1e-9, res0.get("shallows", [0, 1])[1]), 2),
                            round(res1.get("shallows", [0, 1])[0] / max(1e-9, res1.get("shallows", [0, 1])[1]), 2)],
            "diet_share": {k: round(v / max(1e-9, sum(r["diet"].values())), 3) for k, v in r["diet"].items()},
            "set_caught": round(out["fishing: water sets"]["meals"] + out["hunting: snares"]["meals"], 1),
            "set_taken": round(r["set_taken"].get("fishing: water sets", 0) + r["set_taken"].get("hunting: snares", 0), 1),
            "losses": {k: round(v, 1) for k, v in r["destroyed"].items() if is_loss(k)},
            "loss_total": round(sum(v for k, v in r["destroyed"].items() if is_loss(k)), 1),
            "eaten_destroyed": round(r["destroyed"].get("eaten", 0.0), 1),
            "beasts_died_meals": out["beasts died"]["meals"], "carcass_taken": r["carcass_taken"]}


# ---------------------------------------------------------------------------------------------------- tables and charts
GROUPS = [("Narrowdale", lambda r: r["world"] == "Narrowdale"), ("Marchwater", lambda r: r["world"] == "Marchwater"),
          ("Fallowmere, monocultures", lambda r: r["run"].startswith("m1b")),
          ("the Scattering, monocultures", lambda r: r["run"].startswith("m5")),
          ("heads arms", lambda r: r["run"].startswith("mono_"))]
SHORT = {"fields": "fields", "gathering": "gather", "fishing: line": "line", "fishing: by hand": "hand-fish", "fishing: weir": "weir",
         "fishing: water sets": "water sets", "hunting: active": "hunt", "hunting: snares": "snares", "milk": "milk",
         "slaughter": "slaughter", "beasts died": "died", "eggs": "eggs"}


def pooled(rs, srcs):
    out = {}
    for s in srcs:
        m = sum(x["sum"]["by_source"][s]["meals"] for x in rs)
        a = sum(x["sum"]["by_source"][s]["acts"] for x in rs)
        u = sum(x["sum"]["by_source"][s]["units"] for x in rs)
        out[s] = {"meals": m, "acts": a, "units": u, "per_act": m / a if a else None, "per_unit": m / u if u else None}
    return out


CAPITAL_NOTE = {"fields": "seed, field plots, oxen and plough (to break ground)", "gathering": "none", "fishing: line": "a hand line or rod",
                "fishing: by hand": "none", "fishing: weir": "a weir (built: 12 units, 20 timber, 10 withies)",
                "fishing: water sets": "wicker traps, gill nets, set lines", "hunting: active": "a weapon (x2 to x6)",
                "hunting: snares": "snares", "milk": "cows in milk", "slaughter": "the herd itself (drawn down)", "eggs": "hens"}


def table0(res):
    """By source, all runs pooled (Marchwater's 8 days left out: nothing sown there could ripen)."""
    rs = [x for x in res if x["world"] != "Marchwater"]
    P = pooled(rs, INCOME)
    tot = sum(P[s]["meals"] for s in INCOME)
    seed = sum(sum(FOOD[i] * q for i, q in x["seed"].items()) for x in rs)
    L = ["| Source | Meals made | Share of food made | Acts | Units of work | Meals an act | Meals a unit | Rules' nominal a unit | "
         "Capital it needs |", "|---|---|---|---|---|---|---|---|---|"]
    for s in INCOME:
        p = P[s]
        pu = p["per_unit"]
        extra = ""
        if s == "fields":
            extra = f" (net of seed: {(p['meals'] - seed) / p['units']:.2f})"
        L.append(f"| {s} | {p['meals']:.0f} | {100 * p['meals'] / tot:.0f}% | {p['acts']:.0f} | {p['units']:.0f} | "
                 f"{(p['per_act'] or 0):.2f} | {(pu or 0):.2f}{extra} | {NOMINAL.get(s, '-')} | {CAPITAL_NOTE[s]} |")
    return "\n".join(L) + "\n"


def tables(res):
    L = []
    L.append("## Table 0. By source, all runs pooled (Narrowdale, Fallowmere, the Scattering, the heads arms; Marchwater's 8 days "
             "left out)\n")
    L.append("Fields' nominal is net of seed (a hoed, weeded plot); milk's is a full act (6 cows in milk); slaughter's a cow. Eggs "
             "take no act. The weir's acts are the takings from it.\n")
    L.append(table0(res))
    L.append("## Table 1. Food made by source, every run (meals; share of all food made in brackets)\n")
    L.append("Food made = the food value of every good the source brought into being (the engine's `create` ledger), days 0 to the "
             "run's last day. Not counted as made: herd beasts that died (`died`: their meat lay as a carcass; `taken`: what of it "
             "anyone took up). Lost = spoilt in store, gone off in hand or in a set, eaten in store or robbed by wild kinds. "
             "Eaten and stores in meals; a person eats about 1.0 to 1.3 a night.\n")
    L.append("| Run | Days | Person-nights | " + " | ".join(SHORT[s] for s in INCOME) + " | made a person-night | eaten a "
             "person-night | lost | store at start (a head) | store at end | died / taken |")
    L.append("|---" * (len(INCOME) + 9) + "|")
    for g, f in GROUPS:
        rs = [x for x in res if f(x)]
        if not rs:
            continue
        L.append(f"| **{g}** |" + " |" * (len(INCOME) + 8))
        for x in rs:
            s = x["sum"]
            b = s["by_source"]
            L.append(f"| {x['label']} | {x['last_day'] + 1} | {x['person_nights']} | " + " | ".join(
                (f"{b[k]['meals']:.0f} ({100 * b[k]['share']:.0f}%)" if b[k]["meals"] >= 0.5 else "") for k in INCOME)
                + f" | {s['per_person_night']:.2f} | {s['ate_per_person_night']:.2f} | {s['loss_total']:.0f} | {s['store_start']:.0f} "
                  f"({s['store_start_per_person']:.0f}) | {s['store_end']:.0f} | {s['beasts_died_meals']:.0f} / {s['carcass_taken']:.0f} |")
    L.append("\n## Table 2. Work by source and its return, pooled by world (acts, units of work, meals an act and a unit)\n")
    L.append("Units: TECHNIQUES units an act (hunt the wild 2, stalk 3, a drive 4, slaughter 2, guard the field 2, most others 1); "
             "a working day is about 6 units. Fields: every field act (sow, hoe, plough, weed, reap, manure, pest work, guarding, "
             "clearing); the meals are gross, net of seed in Table 3. Sets: setting acts plus one tending act a set a day.\n")
    srcs = PRIMARY[:-3] + ["herd upkeep"]
    L.append("| Group | " + " | ".join(f"{SHORT.get(s, s)}: acts / meals an act / a unit" for s in PRIMARY if s not in ("beasts died", "eggs"))
             + " |")
    L.append("|---" * (len(PRIMARY) - 1) + "|")
    for g, f in GROUPS + [("all runs", lambda r: True)]:
        rs = [x for x in res if f(x)]
        if not rs:
            continue
        P = pooled(rs, PRIMARY)
        cells = []
        for s in PRIMARY:
            if s in ("beasts died", "eggs"):
                continue
            p = P[s]
            cells.append(f"{p['acts']:.0f} / {p['per_act']:.2f} / {p['per_unit']:.2f}" if p["acts"] else
                         (f"0 / - / - ({p['meals']:.0f} meals)" if p["meals"] else "0"))
        L.append(f"| {g} | " + " | ".join(cells) + " |")
    L.append("\n## Table 3. Fields: seed, reaped, and the return on seed and on work, by run\n")
    L.append("Reaped = grain, rye and beans reaped (green at their green value), all sowings, including crops standing at the "
             "start. Seed = grain, rye and beans used in sowing. Standing at start/end: the food a standing crop would give if "
             "reaped (its `left`, in kg of grain). Net = reaped minus seed, in meals. A unit of work is a field act's unit.\n")
    L.append("| Run | Field plots | Seed sown (kg) | Reaped (meals) | Reaped / seed (food value) | Standing at start (kg) | "
             "Standing at end (kg) | Field units | Net meals a unit | Field units a share of all work |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for x in res:
        f = x["sum"]["by_source"]["fields"]
        sd = sum(x["seed"].values())
        L.append(f"| {x['label']} | {x['sum']['field_plots']:.0f} | {sd:.0f} | {f['meals']:.0f} | "
                 f"{(f['reaped_over_seed'] or 0):.2f} | {f['crop_standing_start']:.0f} | {f['crop_standing_end']:.0f} | "
                 f"{f['units']:.0f} | {(f['net_per_unit'] if f['net_per_unit'] is not None else 0):.2f} | "
                 f"{100 * f['units'] / max(1, x['units_available']):.1f}% |")
    L.append("\n## Table 4. Herds, hens, stocks: sustainable or drawn down, by run\n")
    L.append("Herd head = cows + oxen + bulls + calves, first and last dawn. Milk a cow-day: meals of milk a cow in milk a day "
             "(mean of the first and last dawn's cows in milk). Eggs a hen-day: meals. Fish and shallows S/K: the stock over its "
             "capacity, summed over the world's waters, first and last dawn. Set catch: what snares and water sets caught; "
             "taken: what was taken out of them by hand.\n")
    L.append("| Run | Herd head | Slaughter meals | Beasts died (meals) / carcass meat taken | Milk meals / a cow-day | Hens | "
             "Eggs meals / a hen-day | Fish S/K | Shallows S/K | Set catch / taken (meals) | Weir builds |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for x in res:
        s = x["sum"]
        b = s["by_source"]
        L.append(f"| {x['label']} | {s['herd_head'][0]} to {s['herd_head'][1]} | {b['slaughter']['meals']:.0f} | "
                 f"{b['beasts died']['meals']:.0f} / {s['carcass_taken']:.0f} | {b['milk']['meals']:.0f} / "
                 f"{s['milk_per_cow_in_milk_day'] or 0:.2f} | {s['hens'][0]:.0f} to {s['hens'][1]:.0f} | {b['eggs']['meals']:.0f} / "
                 f"{s['eggs_per_hen_day'] or 0:.3f} | {s['fish_SK'][0]:.2f} to {s['fish_SK'][1]:.2f} | "
                 f"{s['shallows_SK'][0]:.2f} to {s['shallows_SK'][1]:.2f} | {s['set_caught']:.0f} / {s['set_taken']:.0f} | "
                 f"{x['weir_builds']} |")
    L.append("\n## Table 5. What was eaten, by kind of food (share of meals eaten), by run\n")
    cls = ["grain and beans", "fish", "meat", "milk and cheese", "eggs", "wild plants", "other"]
    L.append("| Run | " + " | ".join(cls) + " | hungry nights a person-night |")
    L.append("|---" * (len(cls) + 2) + "|")
    for x in res:
        d = x["sum"]["diet_share"]
        L.append(f"| {x['label']} | " + " | ".join(f"{100 * d.get(c, 0):.0f}%" for c in cls)
                 + f" | {x['hungry_nights'] / max(1, x['person_nights']):.2f} |")
    L.append("\n## Table 7. Households: what each made, ate and got from other households (pooled over the runs of a world; "
             "meals a person-night)\n")
    L.append("Made: food the household's members brought into being, by source (eggs to the house whose hens laid; a set's or the "
             "weir's catch, which comes by night, as what was taken out of them, shared by the household's tending acts). From others: "
             "food passed into the household's hands or store from another household's (given, taken, accepted), less what went "
             "the other way. A pooled figure hides the runs' spread; the json has each run.\n")
    L.append("| World | Household | Person-nights | " + " | ".join(SHORT[s] for s in INCOME) + " | made | eaten | of it from another "
             "household's store or hands | net passed in from others |")
    L.append("|---" * (len(INCOME) + 7) + "|")
    for wname in ("Narrowdale", "Marchwater", "Fallowmere", "the Scattering"):
        rs = [x for x in res if x["world"] == wname and not x["run"].startswith("mono_")]
        hhs = collections.Counter()
        for x in rs:
            for h, n in x["person_nights_hh"].items():
                hhs[h] += n
        for h, n in sorted(hhs.items()):
            if h == "none" or n < 30:
                continue
            made = {s_: sum(x["prod"].get(s_, {}).get(h, 0.0) for x in rs) for s_ in INCOME}
            for s_ in ("fishing: weir", "fishing: water sets", "hunting: snares"):   # a set's catch is made by night, in no
                made[s_] = 0.0                                                     # one's hands: to the households that took it,
                for x in rs:                                                       # by their tending acts
                    t = x["acts"].get(f"(tending) {s_}") or {}
                    if sum(t.values()):
                        made[s_] += x["set_taken"].get(s_, 0.0) * t.get(h, 0) / sum(t.values())
            ate = sum(x["ate_hh"].get(h, 0.0) for x in rs)
            other = sum((x.get("eat_from") or {}).get(h, {}).get("another household's", 0.0) for x in rs)
            net = 0.0
            for x in rs:
                for k, v in x["flows"].items():
                    verb, a_, b_ = k.split(" | ")
                    if verb == "move":
                        continue
                    net += v if b_ == h else (-v if a_ == h else 0.0)
            L.append(f"| {wname} | {h} | {n} | " + " | ".join(f"{made[s_] / n:.2f}" if made[s_] / n >= 0.005 else "" for s_ in INCOME)
                     + f" | {sum(made.values()) / n:.2f} | {ate / n:.2f} | {other / n:.2f} | {net / n:+.2f} |")
    L.append("\n## Table 6. Every way food came into being (all runs pooled; meals), from the engine's ledger\n")
    tot = collections.Counter()
    for x in res:
        tot.update(x["whys"])
    L.append("| why the engine made it, item | meals | counted as |\n|---|---|---|")
    for k, v in tot.most_common():
        if v < 1:
            continue
        why, _, it = k.partition(" | ")
        L.append(f"| {k} | {v:.0f} | {source_of(why, it, '') or 'not income (left lying)'} |")
    return "\n".join(L) + "\n"


def charts(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    col = {"fields": "#c9a227", "gathering": "#7cb342", "fishing: line": "#2a78d6", "fishing: by hand": "#8fb8e8",
           "fishing: weir": "#174a8b", "fishing: water sets": "#4fa3c7", "hunting: active": "#8a5a2b", "hunting: snares": "#c49a6c",
           "milk": "#b0bec5", "slaughter": "#c62828", "beasts died": "#ef9a9a", "eggs": "#f4d06f"}
    # 1. food made a person-night by source, each run
    rows = list(res)
    fig, ax = plt.subplots(figsize=(12, 0.28 * len(rows) + 1.8))
    y = list(range(len(rows)))[::-1]
    for yi, x in zip(y, rows):
        left = 0.0
        n = max(1, x["person_nights"])
        for s in PRIMARY:
            v = x["sum"]["by_source"][s]["meals"] / n
            if v > 0:
                ax.barh(yi, v, left=left, color=col[s] if s != "beasts died" else "white", height=0.7, lw=0.6,
                        edgecolor="white" if s != "beasts died" else col[s], hatch=None if s != "beasts died" else "////")
            left += v
        ax.plot([x["sum"]["ate_per_person_night"]] * 2, [yi - 0.38, yi + 0.38], color="#191919", lw=1.6)
    ax.set_yticks(y)
    ax.set_yticklabels([x["label"] for x in rows], fontsize=7.5)
    ax.axvline(1.0, color="#999", lw=0.8, ls=":")
    from matplotlib.patches import Patch
    ax.legend([Patch(color=col[s]) if s != "beasts died" else Patch(facecolor="white", edgecolor=col[s], hatch="////")
               for s in PRIMARY], [s if s != "beasts died" else "herd beasts died\n(carcass; not counted as made)" for s in PRIMARY],
              fontsize=7.5, frameon=False, loc="center left",
              bbox_to_anchor=(1.01, 0.5))
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.set_xlabel("food made a person-night, by source (meals); black tick: eaten a person-night; dotted: 1 meal", fontsize=8)
    ax.set_title("Where the food came from, every main run (days 0 to each run's last)", loc="left", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "food_returns_by_run.png"), dpi=140)
    plt.close(fig)
    # 2. meals a unit of work by source, pooled by world, against the nominal
    srcs = ["fields", "gathering", "fishing: line", "fishing: by hand", "fishing: weir", "fishing: water sets", "hunting: active",
            "hunting: snares", "milk", "slaughter"]
    groups = [(g, [x for x in res if f(x)]) for g, f in GROUPS if g != "Marchwater"]   # 8 days: no harvest yet
    groups = [(g, rs) for g, rs in groups if rs]
    fig, ax = plt.subplots(figsize=(12, 5.2))
    wbar = 0.8 / len(groups)
    gc = ["#2a78d6", "#c9a227", "#7b61c9", "#eb6834", "#00a37a"]
    for gi, (g, rs) in enumerate(groups):
        P = pooled(rs, srcs)
        xs = [i + (gi - (len(groups) - 1) / 2) * wbar for i in range(len(srcs))]
        seed = sum(sum(FOOD[i] * q for i, q in x["seed"].items()) for x in rs)
        vals = [((P[s]["meals"] - seed) / P[s]["units"] if s == "fields" else P[s]["per_unit"]) or 0 for s in srcs]
        ax.bar(xs, vals, width=wbar, color=gc[gi % len(gc)], label=g)
        for xx, v, s in zip(xs, vals, srcs):
            if P[s]["units"] < 20 and P[s]["meals"] > 0:
                ax.text(xx, v, "*", ha="center", va="bottom", fontsize=8)
    for i, s in enumerate(srcs):
        nm = NOMINAL.get(s)
        if nm:
            ax.plot([i - 0.42, i + 0.42], [nm, nm], color="#191919", lw=1.2, ls="--")
    ax.set_xticks(range(len(srcs)))
    ax.set_xticklabels([s.replace(": ", ":\n") for s in srcs], fontsize=8)
    ax.set_ylabel("meals a unit of work (fields: net of seed)", fontsize=8.5)
    ax.set_yscale("symlog", linthresh=1.0)
    ax.axhline(0, color="#999", lw=0.6)
    ax.legend(fontsize=8, frameon=False)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.set_title("Return on work by source, pooled by world; dashed: the rules' nominal return a unit at a full stock "
                 "(fields net of seed, a hoed, weeded plot); *: under 20 units of work", loc="left", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "food_returns_per_unit.png"), dpi=140)
    plt.close(fig)


# the rules' return a unit of work at a full stock, an ordinary (unskilled, crude-tooled) worker (worked out in food_returns.md §6)
NOMINAL = {"fields": 1.6, "gathering": 0.45, "fishing: line": 0.46, "fishing: by hand": 0.28, "fishing: water sets": 1.5,
           "hunting: active": 0.5, "hunting: snares": 0.5, "milk": 4.6, "slaughter": 45.0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="/home/user/mono1")
    ap.add_argument("--cache", default=os.environ.get("FOOD_RETURNS_CACHE"))
    ap.add_argument("--jobs", type=int, default=3)
    a = ap.parse_args()
    if a.cache:
        os.makedirs(a.cache, exist_ok=True)
    rl = runs(a.root)
    if a.jobs > 1:
        import multiprocessing as mp
        with mp.Pool(a.jobs) as pool:
            res = pool.map(scan_cached, [(r, a.cache) for r in rl], chunksize=1)
    else:
        res = [scan_cached((r, a.cache)) for r in rl]
    for r, path in zip(res, rl):
        r["label"] = label_of(r["run"], json.load(open(os.path.join(path, "run.json")))["spec"])
        r["sum"] = summarise(r)
    json.dump({"runs": res, "nominal_per_unit": NOMINAL}, open(os.path.join(HERE, "food_returns.json"), "w"), indent=0)
    md = os.path.join(HERE, "food_returns.md")
    mark = "<!-- the tables below are written by food_returns.py; edit above this line -->"
    head = open(md).read().split(mark)[0] if os.path.exists(md) else "# Food returns\n\n"
    open(md, "w").write(head + mark + "\n\n" + tables(res))
    charts(res)
    print(tables(res))


if __name__ == "__main__":
    main()
