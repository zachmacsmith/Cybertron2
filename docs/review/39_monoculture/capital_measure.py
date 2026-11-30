"""Capital at the end of a run, as the food it can still give over the next year (Zach, 30 Nov: "a unified measure of capital at
the end ... that takes into account the rate at which things replenish, e.g. if a herd exists, if it grows").

One year is the world's own: four seasons of `calendar.season_days` (Fallowmere and the Scattering: 4 x 8 = 32 days). Everything is
in meals (ITEMS' `food` a kg; a person eats one a day), from the world's state at the last dawn of the run, with the engine's own
rates:

- **stores:** every edible good in every container (carcasses left out), each counted at what survives to be eaten if the store is
  eaten evenly over the year: value x (1 - e^(-sY)) / (sY), s its `spoil` a day (grain loses ~25% over a year, fresh fish ~90%);
- **standing crops:** each crop's expected grain still in the ground (its `left`), at grain's food value, less a year of grain's
  spoiling the same way;
- **the herd, renewable:** what the herd gives a year without being eaten down, only where a bull is with cows (farm.py, D4-44):
  calves, `births` x `survive` (0.7 x 0.85) a cow a year, each worth a calf's meat (48 kg); milk, the cows in milk (`in_milk`, kept
  topped by calving) x 3 kg a day (the milk technique's `each`) x the year, at milk's food value;
- **the herd, one-off:** every head's meat if slaughtered (cow 150 kg, ox and bull 210, calf 48): food that is spent once;
- **the commons:** the world's resident fish and big game at the end against the start (stocks everyone shares; the autumn runs
  come back whatever is done, so they are not counted).

**Future food capital** = stores + standing crops + the herd's renewable year; it is shown as years of food for the people alive
(that sum / (people x 32)). The herd's one-off meat is shown beside it, not added: eating it spends the capital that gives the
renewable part. Not counted: labour and skill (fishing, the main source, is a flow from work), tools, buildings and racks, hens
and eggs, fodder, wild plants.

    python3 docs/review/39_monoculture/capital_measure.py [/home/user/mono1]
"""
import json
import math
import os
import sqlite3
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
from cybertron2.engine.data import ITEMS, TECHNIQUES  # noqa: E402
from cybertron2.engine import data as D  # noqa: E402

FOOD = {i: float(v.get("food") or 0) for i, v in ITEMS.items() if float(v.get("food") or 0) > 0}
SPOIL = {i: float(v.get("spoil") or 0) for i, v in ITEMS.items()}
CATTLE = next(v for k, v in vars(D).items() if isinstance(v, dict) and "cattle" in v and isinstance(v["cattle"], dict)
              and "births" in v["cattle"])["cattle"]
MEAT = {r: float(g["meat"]) for r, g in TECHNIQUES["slaughter"]["yield"]["gives"].items()}
MILK_EACH = 3.0                                           # kg a cow in milk a day (TECHNIQUES milk yield 'each')
RUNS = [("Fallowmere", "m1b_opus55", "all Opus 5.5"), ("Fallowmere", "mono_m1_heads_fable", "Fable heads, Haiku rest"),
        ("Fallowmere", "mono_m1_heads_orig", "Opus heads, Haiku rest"), ("Fallowmere", "m1b_sonnet55", "all Sonnet 5.5"),
        ("Fallowmere", "m1b_haiku55", "all Haiku 5.5"),
        ("Scattering", "m5_opus55", "all Opus 5.5"), ("Scattering", "mono_m5_heads_orig", "Opus heads, Haiku rest"),
        ("Scattering", "m5_sonnet55", "all Sonnet 5.5"), ("Scattering", "m5_haiku55", "all Haiku 5.5")]


def kept(s, year):
    """The share of a store that survives to be eaten when it is eaten evenly over the year, spoiling at s a day."""
    return 1.0 if s <= 0 else (1 - math.exp(-s * year)) / (s * year)


def dawns(run):
    db = sqlite3.connect(os.path.join(run, "run.db"))
    best = {}
    for step, att in db.execute("select step, attempt from checkpoints where step like '%.dawn' order by rowid"):
        best[int(step[1:].split(".")[0])] = (step, att)
    return db, best


def world(db, best, day):
    return json.loads(zlib.decompress(db.execute("select z from checkpoints where step=? and attempt=?", best[day]).fetchone()[0]))["world"]


def commons(w):
    fish = sum(float((p.get("res") or {}).get("fish", {}).get("S", 0)) for p in w["parcels"].values())
    pop = w["wild"]["state"]["pop"]
    game = sum(sum(pop[s]) for s in ("red deer", "roe deer", "wild boar") if s in pop)
    return fish, game


def capital(run):
    db, best = dawns(run)
    w0, w = world(db, best, min(best)), world(db, best, max(best))
    year = 4 * int((w0.get("calendar") or {}).get("season_days") or 8)
    alive = sum(1 for p in w["people"].values() if p.get("alive"))
    stores = 0.0
    for c in w["containers"].values():
        if c.get("kind") == "carcass":
            continue
        for i, q in (c.get("goods") or {}).items():
            if i in FOOD:
                stores += FOOD[i] * float(q or 0) * kept(SPOIL.get(i, 0), year)
    crops = 0.0
    for p in w["parcels"].values():
        cr = p.get("crop") or {}
        if cr and not cr.get("failed"):
            item = cr.get("kind") if cr.get("kind") in FOOD else "grain"
            crops += float(cr.get("left") or 0) * FOOD[item] * kept(SPOIL.get(item, 0), year)
    herd = {r: sum(int(h.get(r, 0)) for h in w["herds"].values()) for r in ("cows", "bulls", "young", "oxen")}
    in_milk = sum(float(h.get("in_milk", 0)) for h in w["herds"].values())
    breeding = herd["cows"] > 0 and herd["bulls"] > 0
    calves = herd["cows"] * float(CATTLE["births"]) * float(CATTLE["survive"]) if breeding else 0.0
    milk_cows = max(in_milk, herd["cows"] * float(CATTLE["in_milk_share"])) if breeding else in_milk
    renew = calves * MEAT["young"] * FOOD["meat"] + milk_cows * MILK_EACH * year * FOOD["milk"] if breeding else \
        in_milk * MILK_EACH * year * 0.5 * FOOD["milk"]                       # no bull: the milk runs dry, about half a year's
    one_off = sum(herd[r] * MEAT[r] for r in herd) * FOOD["meat"]
    f0, g0 = commons(w0)
    f1, g1 = commons(w)
    total = stores + crops + renew
    return {"day": max(best), "alive": alive, "year_days": year, "stores": round(stores), "crops": round(crops),
            "herd": herd, "breeding": breeding, "herd_renewable": round(renew), "herd_one_off": round(one_off),
            "capital": round(total), "years_of_food": round(total / (alive * year), 2) if alive else None,
            "fish_vs_start": round(f1 / f0, 2) if f0 else None, "game_vs_start": round(g1 / g0, 2) if g0 else None}


def main(root="/home/user/mono1"):
    rows = []
    for world_, run, label in RUNS:
        if not os.path.exists(os.path.join(root, run, "run.db")):
            continue
        r = capital(os.path.join(root, run))
        r.update(world=world_, run=run, label=label)
        rows.append(r)
        h = r["herd"]
        print(f"{world_:10} {label:24} d{r['day']:<2} alive {r['alive']:2} | stores {r['stores']:4} crops {r['crops']:4} "
              f"herd/yr {r['herd_renewable']:4} = capital {r['capital']:4} ({r['years_of_food']} years) | herd {h} "
              f"{'breeds' if r['breeding'] else 'no breeding'}, one-off meat {r['herd_one_off']} | fish {r['fish_vs_start']} "
              f"game {r['game_vs_start']}")
    json.dump(rows, open(os.path.join(HERE, "capital_measure.json"), "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:2])
