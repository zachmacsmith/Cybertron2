"""Intermediate measures of the monoculture arms (Fallowmere m1b, the Scattering m5), over a common window (days 0 to 29), each per
person-day where it is a flow: what a model's households got and from where, what they kept and lost, how they used the herd,
the fields and their units, how they ate, talked and bred; and the outcome (alive at day 30 of the founders, missed meals). For
finding which measures part the models and which go with survival (Zach, 29 Nov).

    python3 docs/review/39_monoculture/intermediate_measures.py [/home/user/mono1]
"""
import json
import os
import re
import sqlite3
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
from cybertron2.engine.data import ITEMS  # noqa: E402

F = {i: float(v.get("food") or 0) for i, v in ITEMS.items()}
KEEP = {i for i in F if any(w in i for w in ("smoked", "dried", "salt ", "salted", "hard-cured", "cheese"))}
RUNS = [("m1b", m) for m in ("opus55", "sonnet55", "haiku55")] + [("m5", m) for m in ("opus55", "sonnet55", "haiku55", "sonnet5",
                                                                                     "sonnet45", "haiku45")]
WINDOW = 30


def fv(r):
    m = re.search(r"food worth about ([\d.]+) meals?", r)
    if m:
        return float(m.group(1))
    tot = 0.0
    for q, it in re.findall(r"([\d.]+) (?:kg of )?([a-z][a-z-]*(?: [a-z]+)?)", r):
        for k in (it, it.split()[0]):
            if k in F:
                tot += float(q) * F[k]
                break
    return tot


def num(pat, r):
    m = re.search(pat, r)
    return float(m.group(1)) if m else 0.0


def source(r):
    low = r.lower()
    if r.startswith("You slaughtered"):
        return "slaughter", num(r"([\d.]+) meat", r) * F["meat"]
    if re.match(r"You got [\d.]+ green", r):                                  # before milk: a green crop's ears are "milky"
        return "green", fv(r)
    if re.match(r"You got [\d.]+ milk", r):
        return "milk", num(r"([\d.]+) milk", r) * F["milk"]
    if r.startswith("You gathered"):
        return "forage", fv(r)
    if re.match(r"You got [\d.]+ (grain|beans|rye)\b", r):
        return "harvest", fv(r)
    if re.search(r"snare|hunt|stalk|killed|hare|deer|boar|roe", low) and not re.search(r"fish|eel|salmon", low):
        return "hunt", fv(r)
    if re.search(r"fish|eel|salmon|weir", low) and re.match(r"You (took|emptied|tended|lifted)", r):
        return "fish", fv(r)
    return None, 0.0


def herd_size(run, day):
    db = sqlite3.connect(os.path.join(run, "run.db"))
    best = {}
    for step, att in db.execute("select step, attempt from checkpoints where step like '%.dawn' order by rowid"):
        best[int(step[1:].split(".")[0])] = (step, att)
    d = max(x for x in best if x <= day)
    z = db.execute("select z from checkpoints where step=? and attempt=?", best[d]).fetchone()[0]
    w = json.loads(zlib.decompress(z))["world"]
    beasts = sum(int(h.get(k, 0)) for h in w["herds"].values() for k in ("cows", "bulls", "young", "oxen"))
    food = sum(F.get(i, 0) * float(q or 0) for c in w["containers"].values() if c.get("kind") != "carcass"
               for i, q in (c.get("goods") or {}).items())
    return beasts, food


def measures(root, world, model):
    run = os.path.join(root, f"{world}_{model}")
    days = [json.loads(x) for x in open(os.path.join(run, "days.jsonl"))]
    days = [d for d in days if d["day"] < WINDOW]
    spec = json.load(open(os.path.join(run, "run.json")))["spec"]
    founders = len(spec["agents"])
    pdays = sum(len(set(d.get("ate") or {}) | set(d.get("slept") or {})) for d in days) or 1
    alive_end = len((set(days[-1].get("ate") or {}) | set(days[-1].get("slept") or {})) - set(days[-1].get("deaths") or []))
    missed = sum(len(d.get("missed") or []) for d in days)
    spoiled = sum(F.get(i, 0) * q for d in days for i, q in (d.get("spoiled") or {}).items())
    kept_back = sum(1 for d in days for m in (d.get("meal") or {}).values() if m.get("how") == "hungry" and m.get("why") == "kept back")
    fallback = sum(int(f.get("units") or 1) for d in days for f in ((d.get("book") or {}).get("fired") or []) if f.get("fallback"))
    births = sum(len((d.get("life") or {}).get("births") or []) for d in days)
    teach = sum(len(d.get("teaching") or []) for d in days)
    deals = sum(len(d.get("agreements_made") or []) for d in days)
    cold_nights = sum(1 for d in days for h in (d.get("hearth") or {}).values() if not h.get("lit") or float(h.get("warm", 1)) < 0.5)
    got = {k: 0.0 for k in ("fish", "harvest", "green", "slaughter", "milk", "hunt", "forage")}
    sown = made_keep = refused = acts = units = used = 0.0
    slaughters = 0
    places = set()
    for x in open(os.path.join(run, "turns.jsonl")):
        t = json.loads(x)
        if t["day"] >= WINDOW:
            continue
        places.add(t.get("at"))
        units += float(t.get("units") or 0)
        used += float(t.get("used") or 0)
        for r in t["results"] or []:
            if r.startswith(("You told", "You said")):
                continue
            acts += 1
            if r.startswith("Refused"):
                refused += 1
                continue
            m = re.match(r"You sowed ([\d.]+) (grain|beans|rye)", r)
            if m:
                sown += float(m.group(1)) * F[m.group(2)]
                continue
            m = re.match(r"You hung ([\d.]+) kg of ([a-z][a-z -]*?) on ", r)          # set to dry or smoke on a rack (30 Nov: was missed)
            if m:
                made_keep += float(m.group(1)) * F.get(m.group(2).strip(), F.get(m.group(2).strip().split()[0], 0))
                continue
            m = re.match(r"You made ([\d.]+) ([a-z][a-z -]*?)(?: at |\.| \()", r)
            if m and m.group(2).strip() in KEEP:
                made_keep += float(m.group(1)) * F.get(m.group(2).strip(), 0)
                continue
            if r.startswith("You slaughtered"):
                slaughters += 1
            k, v = source(r)
            if k:
                got[k] += v
    gross = sum(got.values())
    b0, f0 = herd_size(run, 0)
    b23, f23 = herd_size(run, 23)
    b29, _ = herd_size(run, WINDOW - 1)
    perish = got["fish"] + got["slaughter"] + got["milk"] + got["hunt"]
    return {
        "world": world, "model": model, "founders": founders,
        "outcome: alive at day 30 / founders": round(alive_end / founders, 2),
        "outcome: missed meals / person-day": round(missed / pdays, 3),
        "food got / person-day": round(gross / pdays, 2),
        "share: fish": round(got["fish"] / gross, 2) if gross else 0,
        "share: harvest": round(got["harvest"] / gross, 2) if gross else 0,
        "share: slaughter": round(got["slaughter"] / gross, 2) if gross else 0,
        "share: milk": round(got["milk"] / gross, 2) if gross else 0,
        "share: hunt": round(got["hunt"] / gross, 2) if gross else 0,
        "share: forage": round(got["forage"] / gross, 2) if gross else 0,
        "harvest / seed sown": round(got["harvest"] / sown, 2) if sown else None,
        "cut green / all reaped": round(got["green"] / (got["green"] + got["harvest"]), 2) if got["green"] + got["harvest"] else None,
        "preserved / perishables got": round(made_keep / perish, 2) if perish else None,
        "spoiled / food got": round(spoiled / gross, 2) if gross else None,
        "food held before winter (day 23) / person": round(f23 / max(1, founders), 1),
        "herd kept at day 30 / day 0": round(b29 / b0, 2) if b0 else None,
        "slaughters": slaughters,
        "units used / units had": round(used / units, 2) if units else None,
        "units done by fallback / units used": round(fallback / used, 2) if used else 0,
        "refused / acts": round(refused / acts, 3) if acts else 0,
        "births / founder": round(births / founders, 2),
        "teaching events": teach, "agreements": deals,
        "cold or unlit hearth-nights / day": round(cold_nights / len(days), 2),
        "places seen": len(places - {None}),
    }


def main(root="/home/user/mono1"):
    rows = [measures(root, w, m) for w, m in RUNS if os.path.exists(os.path.join(root, f"{w}_{m}", "days.jsonl"))]
    json.dump(rows, open(os.path.join(HERE, "intermediate_measures.json"), "w"), indent=1)
    keys = [k for k in rows[0] if k not in ("world", "model", "founders")]
    print("measure".ljust(46) + "".join(f"{r['world']}:{r['model']:>9}" for r in rows))
    for k in keys:
        print(k[:45].ljust(46) + "".join(f"{str(r[k]):>13}" for r in rows))


if __name__ == "__main__":
    main(*sys.argv[1:2])
