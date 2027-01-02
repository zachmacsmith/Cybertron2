"""The wiki's lists (acts, crafts, goods, buildings, crops), read from one engine as a world of its version runs it.
Run by wiki.py inside that engine:  python3 tools/wiki_lists.py <engine's folder> <world, a file in it> <out.json>"""

import collections
import json
import re
import sys
from pathlib import Path

import yaml

# a craft's heading in the list: the first whose test it passes
KIND = [
    ("Ways of doing it", lambda t: t["verb"] == "modifier"),
    ("Building", lambda t: t["verb"] == "build"),
    ("Setting traps, nets and lines", lambda t: t["verb"] == "set"),
    (
        "Mining, stone and salt",
        lambda t: (
            set(t["tags"]) & {"mining", "smithing"}
            or "boil salt" in t["aliases"]
            or ("salt" in t["tags"] and "food" not in t["tags"])
            or ("stone" in t["tags"])
        ),
    ),
    (
        "Cooking and keeping food",
        lambda t: (
            t["verb"] == "make"
            and "food" in t["tags"]
            and ("ret flax" not in t["aliases"])
            and (t.get("process") != "retting")
            or "cooking" in t["tags"]
            or t.get("process")
        ),
    ),
    ("Fishing", lambda t: "fishing" in t["tags"]),
    ("Hunting", lambda t: "hunting" in t["tags"]),
    ("Farming", lambda t: "farming" in t["tags"]),
    ("Animals", lambda t: "animals" in t["tags"]),
    ("Woods and fuel", lambda t: set(t["tags"]) & {"timber", "woodland", "fuel"}),
    ("Gathering food", lambda t: "food" in t["tags"] and t["verb"] == "gather"),
    ("Care and upkeep", lambda t: t["verb"] == "work"),
    ("Making things", lambda t: t["verb"] == "make"),
    ("Everything else", lambda t: True),
]
MOVE = {"ret flax": "Making things", "twist cord": "Making things", "quarry": "Mining, stone and salt"}
# what a slow process is called, and what comes of acts that are not crafts
LAB = {"keeping smoke": "smoking {}", "hard cure": "hard curing {}", "hearth rack": "drying {} at a fire", "retting": "retting {}"}
ELSE = {
    "reaping": "rye,beans,straw",
    "reaping early": "green grain,green rye,green beans",
    "pulling flax": "flax seed",
    "gathering": "greens,roots,mushrooms,watercress,samphire,berries,hedge fruit,hazel nuts,beech nuts,acorns",
    "slaughter, hunting": "hide,tallow",
    "hunting": "antler,beaver pelt,castoreum",
    "hens": "egg",
}


def ins(m):
    return [[k, round(float(v), 4)] for k, v in (m or {}).items()]


def lists(world) -> dict:
    from cybertron2.engine import clocks as C
    from cybertron2.engine import data as d
    from cybertron2.engine import iface as I
    from cybertron2.engine import knowledge as K
    from cybertron2.engine import packs
    from cybertron2.engine import shapes as SH
    from cybertron2.engine import verbs as V
    from cybertron2.engine.world import World

    try:  # the overhaul's layout (W-112); before it, both were in the engine's own folder
        from cybertron2.engine import workable as WK
        from cybertron2.engine.features.processing import api as PR
    except ImportError:
        from cybertron2.engine import process as PR

        WK = None

    w = World(yaml.safe_load(Path(world).read_text()))
    P = packs.of(w)

    def on(row):
        return packs.on(row, P)

    acts = []
    for v, row in V.VERB.items():
        for f in row["iface"]:
            if f.get("via") or f.get("retired"):
                continue
            try:
                n = V.verb_units(d.PHYSICS, v)
            except (KeyError, TypeError):
                n = None
            acts.append(
                {
                    "v": v,
                    "word": f.get("what") or f["word"],
                    "shape": f["shape"],
                    "does": f["does"],
                    "needs": f.get("needs") or "",
                    "cost": f.get("cost") or (I._units(n) if n is not None else ""),
                    "args": [
                        {
                            "k": a["key"],
                            "req": bool(a["req"]),
                            "is_": a.get("is") or "",
                            "opts": [[str(k), str(x)] for k, x in (a.get("opts") or {}).items()],
                        }
                        for a in f["args"]
                    ],
                }
            )
    via = [v for v, row in V.VERB.items() if any(f.get("via") for f in row["iface"])]
    shapes = [[k, s["line"]] for k, s in SH.SHAPES.items()]
    crafts = []
    makes = collections.defaultdict(list)
    uses = collections.defaultdict(list)
    for k, t in d.TECHNIQUES.items():
        if not on(t):
            continue
        lab, body = WK.craft_parts(k, "known", {}, w) if WK else K.craft_parts(k, "known", {}, w, iface=True)
        body = body.replace("known: ", "", 1)
        body = "" if body == "known" else body
        if t["verb"] == "build":
            body = ""
        if isinstance(t.get("gives"), dict):
            body = re.sub("gives as much [^;]+", lambda m, t=t: "gives " + " and ".join((f"{float(v):g} {x}" for x, v in t["gives"].items())), body)
        body = re.sub("at a (?=smoke racks|dressed millstones|beds|bins|stalls)", "at ", body).replace(" on water or fen", " in water or fen")
        nm = I.craft_name(k).replace("method: ", "")
        g = t.get("gives")
        gv = [g] if isinstance(g, str) and g else list(g or {})
        for x in gv:
            makes[x].append(nm)
        for x in t.get("inputs") or {}:
            uses[x].append(nm)
        crafts.append(
            {
                "n": nm,
                "k": k,
                "verb": t["verb"],
                "kind": MOVE.get(nm) or next((a for a, f in KIND if f(t))),
                "does": lab,
                "body": body,
                "hint": t.get("hint") or "",
                "needs": I._needs_words(t),
                "tools": I._tools_words(t),
                "known": bool(t.get("basic")),
                "trade": t.get("trade") or "",
                "season": max(t["by_season"].items(), key=lambda q: q[1])[0] if t.get("by_season") else "",
            }
        )
    for k, v in PR.PROCESSES.items():
        if k in LAB:
            for i, (mid, out, q) in v["in"].items():
                makes[out].append(LAB[k].format(i))
    for src, L in ELSE.items():
        for x in L.split(","):
            makes[x] = makes[x] or [src]
    goods = []
    for k, t in d.ITEMS.items():
        if not on(t):
            continue
        kd = d.KEEP_DAYS.get(k)
        goods.append(
            {
                "n": k,
                "kg": t["weight"],
                "food": t["food"],
                "raw": t.get("raw"),
                "cook": bool(t.get("cook")),
                "keep": round(d.keep_nights(kd), 1) if kd else None,
                "off": k in d.GOES_OFF,
                "made": makes.get(k, []),
                "used": uses.get(k, []),
            }
        )
    rooms = []
    for k, r in d.ROOMS.items():
        for st in ("wattle", "timber", "stone"):
            if st in r:
                rooms.append(
                    {
                        "n": k,
                        "st": st,
                        "floor": r["floor"],
                        "places": r["places"],
                        "mat": ins(r[st]["materials"]),
                        "units": C.capital_units(r[st], w),
                        "trade": r[st].get("trade") or "",
                    }
                )
    fit = [
        {
            "n": f["label"],
            "about": f.get("about") or "",
            "does": f.get("does") or "",
            "mat": ins(f["materials"]),
            "units": C.capital_units(f, w),
            "per": f.get("per") or "",
            "trade": f.get("trade") or "",
            "spaces": f.get("spaces"),
        }
        for f in d.FITTINGS.values()
        if on(f)
    ]
    crops = [
        {"n": k, "seed": c["seed"], "gives": c["gives"], "share": c["share"], "growth": c["growth"], "hardy": c["hardy"]}
        for k, c in d.CROPS.items()
        if on(c)
    ]
    return {
        "acts": acts,
        "via": via,
        "shapes": shapes,
        "crafts": crafts,
        "goods": goods,
        "rooms": rooms,
        "fit": fit,
        "crops": crops,
        "year": C.days_a_year(w),
        "units": d.PHYSICS["units"],
    }


if __name__ == "__main__":
    sys.path.insert(0, sys.argv[1])
    with open(sys.argv[3], "w") as f:
        json.dump(lists(sys.argv[2]), f, ensure_ascii=False, indent=0)
