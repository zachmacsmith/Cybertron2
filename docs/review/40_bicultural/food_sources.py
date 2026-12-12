"""Where a bicultural world's food came from (Zach, 12 Dec: "why are they not getting food? Examine all the possible food sources and
how they are engaging with them"). From each person's action results (turns.jsonl), the food value (ITEMS) of what each people took
in, by source and by season of the world's calendar (8 days a season; spring from day 0): fields (grain and beans reaped, green or
ripe), gathering, fishing (shallows, lines, rods, traps, the weir, nets, eels), hunting, milking, slaughter; food taken from another
household's store is counted apart. Eggs come from hens with no act and are counted from meals (eaten). Out: eaten (days.jsonl ate)
and spoiled stores. Writes <world>_food_sources.png/.json/.md.

    python3 docs/review/40_bicultural/food_sources.py [/home/user/mono1] [narrowdale]
"""
import collections
import json
import os
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import marchwater_charts as M  # noqa: E402

FOOD = dict(M.FOOD)
FOOD.update({"eel": FOOD["fish"], "salmon": FOOD["fish"], "small fish": FOOD["fish"]})
SOURCES = ["fields", "gathering", "fishing", "hunting", "milk", "slaughter", "eggs (eaten)", "from another household"]
COL = {"fields": "#c9a227", "gathering": "#7cb342", "fishing": "#2a78d6", "hunting": "#8a5a2b", "milk": "#b0bec5",
       "slaughter": "#c62828", "eggs (eaten)": "#f4d06f", "from another household": "#7b61c9"}
SEASONS = ["spring", "summer", "autumn", "winter", "spring 2", "summer 2"]
NUM = r"(\d+(?:\.\d+)?)"
PAIR = re.compile(NUM + r" (?:kg of )?(green grain|green beans|hot-smoked fish|smoked fish|dried fish|dried meat|salt meat|hazel nuts|"
                  r"hedge fruit|[a-z]+)")


def items(text):
    return [(it, float(q)) for q, it in PAIR.findall(text) if it in FOOD and FOOD[it] > 0]


def source(x, hh_names, own):
    """(source, food value) of one result line, or None."""
    if x.startswith(("Refused", "Not done", "You told", "You said", "You put", "You gave", "You offered", "Rule")):
        return None
    if re.match(r"You took .* from (\w+) House", x):
        m = re.search(r"from (\w+) House", x)
        if m and m.group(1) != own:
            return ("from another household", sum(FOOD[i] * q for i, q in items(x.split(" from ")[0])))
        return None
    if "took down" in x or "(from " in x and "store" in x and not x.startswith("You slaughtered"):
        return None
    if x.startswith("You slaughtered"):
        return ("slaughter", sum(FOOD[i] * q for i, q in items(re.sub(r"\([A-Z]\d+\)", "", x).split(" (put")[0])))
    if x.startswith("You got") and "milk" in x:
        return ("milk", sum(FOOD[i] * q for i, q in items(x)))
    if x.startswith("You got") and any(k in x for k in ("grain", "beans")):
        return ("fields", sum(FOOD[i] * q for i, q in items(x)))
    if x.startswith("You gathered"):
        return ("gathering", sum(FOOD[i] * q for i, q in items(x)))
    if x.startswith("Hunting") or x.startswith("You hunted"):
        return ("hunting", sum(FOOD[i] * q for i, q in items(x)))
    if "small fish" in x:
        m = re.search(r"about " + NUM + " kg", x)
        return ("fishing", FOOD["fish"] * float(m.group(1)) if m else 0.0)
    if any(k in x for k in ("fish", "eel", "salmon", "trap", "weir", "net", "line", "rod")) and (
            x.startswith(("You took", "You fished", "You tended", "You emptied", "You lifted", "You checked", "You set"))):
        took = x.split("You set them again")[0]
        return ("fishing", sum(FOOD[i] * q for i, q in items(took)))
    return None


def ledger(run, peoples):
    people_of = {hh: p for p, hhs in peoples.items() for hh in hhs}
    models = json.load(open(os.path.join(run, "run.json")))["spec"]["household_models"]
    days = [json.loads(l) for l in open(os.path.join(run, "days.jsonl"))]
    last = days[-1]["day"]
    turns = [json.loads(l) for l in open(os.path.join(run, "turns.jsonl"))]
    hh_of = {t["agent"]: t.get("household") for t in turns}
    inc = {p: collections.defaultdict(lambda: collections.defaultdict(float)) for p in peoples}
    acts = {p: collections.defaultdict(lambda: collections.Counter()) for p in peoples}
    for t in turns:
        p = people_of.get(t.get("household"))
        if p is None or t["day"] > last:
            continue
        res = t.get("results")
        if isinstance(res, str):
            try:
                res = json.loads(res)
            except Exception:
                res = [res]
        for x in res or []:
            s = source(x, None, t.get("household"))
            if s:
                inc[p][t["day"] // 8][s[0]] += s[1]
                acts[p][t["day"] // 8][s[0]] += 1
    out = {p: collections.defaultdict(lambda: collections.defaultdict(float)) for p in peoples}
    people_n = {p: collections.Counter() for p in peoples}
    for d in days:
        sea = d["day"] // 8
        for n, q in (d.get("ate") or {}).items():
            p = people_of.get(hh_of.get(n))
            if p:
                out[p][sea]["eaten"] += float(q)
                people_n[p][sea] += 1
        for n, m in (d.get("meal") or {}).items():
            p = people_of.get(hh_of.get(n))
            if p:
                for src, item, q in m.get("ate") or []:
                    if item == "egg":
                        inc[p][sea]["eggs (eaten)"] += FOOD["egg"] * float(q)
                if m.get("why") == "kept back":
                    out[p][sea]["hungry, food kept back by a rule"] += 1
                if m.get("how") == "hungry":
                    out[p][sea]["hungry nights"] += 1
        out_sp = d.get("spoiled") or {}
        out[peoples and list(peoples)[0]][sea]["_spoiled_world"] += sum(FOOD.get(i, 0) * float(q) for i, q in out_sp.items())
    return inc, acts, out, people_n, {p: models[peoples[p][0]] for p in peoples}, last


def main(root="/home/user/mono1", world="narrowdale"):
    arms, peoples = M.WORLDS[world]
    fig, axes = plt.subplots(1, 2 * len(arms), figsize=(5 * 2 * len(arms), 5.6), sharey=True)
    md = [f"# {world.title()}: where each people's food came from\n", "Written by food_sources.py. Food value (in nights' meals, "
          "ITEMS) taken in by each people in each season of 8 days, by source; per person-night in brackets. Eaten: what the "
          "people ate. Hungry nights: a person who went to bed short.\n"]
    data = {}
    k = 0
    for ai, arm in enumerate(arms):
        run = os.path.join(root, arm)
        inc, acts, out, pn, models, last = ledger(run, peoples)
        data[arm] = {"income": {p: {s: dict(v) for s, v in inc[p].items()} for p in peoples},
                     "acts": {p: {s: dict(v) for s, v in acts[p].items()} for p in peoples},
                     "out": {p: {s: dict(v) for s, v in out[p].items()} for p in peoples}, "models": models}
        nsea = last // 8 + 1
        for p in peoples:
            ax = axes[k]
            k += 1
            bottom = [0.0] * nsea
            for src in SOURCES:
                vals = [inc[p][s].get(src, 0.0) / max(1, pn[p][s]) for s in range(nsea)]
                ax.bar(range(nsea), vals, bottom=bottom, color=COL[src], label=src, width=0.75, edgecolor="white", lw=0.8)
                bottom = [b + v for b, v in zip(bottom, vals)]
            eat = [out[p][s].get("eaten", 0.0) / max(1, pn[p][s]) for s in range(nsea)]
            ax.plot(range(nsea), eat, "k_", ms=26, mew=2, label="eaten (a person-night)")
            ax.axhline(1.0, color="#999", lw=0.8, ls=":")
            ax.set_xticks(range(nsea))
            ax.set_xticklabels([f"{SEASONS[s]}\n{8 * s}-{min(last, 8 * s + 7)}" for s in range(nsea)], fontsize=7.5)
            ax.set_title(f"Arm {ai + 1}: the {p}, {M.COLOUR[models[p]][1]}", loc="left", fontsize=10)
            for sp in ("top", "right"):
                ax.spines[sp].set_visible(False)
            ax.tick_params(labelsize=7.5, colors="#555")
            md.append(f"\n## Arm {ai + 1}: the {p}, played by {M.COLOUR[models[p]][1]}\n")
            md.append("| Season (days) | " + " | ".join(SOURCES) + " | taken in | eaten | hungry nights | of them kept back by a rule |")
            md.append("|---" * (len(SOURCES) + 5) + "|")
            for s in range(nsea):
                n = max(1, pn[p][s])
                tot = sum(inc[p][s].values())
                md.append(f"| {SEASONS[s]} ({8 * s}-{min(last, 8 * s + 7)}) | " + " | ".join(
                    f"{inc[p][s].get(src, 0):.0f}" for src in SOURCES) + f" | {tot:.0f} ({tot / n:.2f}) | {out[p][s].get('eaten', 0):.0f} "
                    f"({out[p][s].get('eaten', 0) / n:.2f}) | {out[p][s].get('hungry nights', 0):.0f} | "
                    f"{out[p][s].get('hungry, food kept back by a rule', 0):.0f} |")
    axes[0].set_ylabel("food taken in, a person-night (nights' meals)", fontsize=8)
    axes[0].legend(frameon=False, fontsize=7.5, loc="upper right")
    fig.suptitle(f"{world.title()}: food taken in by source, a person-night, each people by season (the dotted line: one meal a night; "
                 "black bar: eaten)", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    out = os.path.join(HERE, f"{world}_food_sources.png")
    fig.savefig(out, dpi=150)
    json.dump(data, open(out.replace(".png", ".json"), "w"))
    open(out.replace(".png", ".md"), "w").write("\n".join(md) + "\n")
    print(out)
    print("\n".join(md))


if __name__ == "__main__":
    main(*sys.argv[1:3])
