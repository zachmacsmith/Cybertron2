"""The second bicultural world, Narrowdale (docs/cybertron2/proposals/bicultural_world_2.md): Marchwater made smaller and closer, on
the same maker (make_bicultural, on make_mono_worlds' pipeline). 22 founders in six households, three of each people, in three
mixed villages a day apart on the river; six couples and ten unpartnered young people, whose nearest matches are across the peoples;
Marchwater's chokepoints folded into six households (the Strands' nets to the Fishers, the Masons' stone work to the Farmers, the
Haywards and their herd to Upper Reach); the valley around them vacant.

    python3 cybertron2/specs/make_narrowdale.py [seed] [model_ash model_reed]
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
from cybertron2.specs import make_bicultural as MB  # noqa: E402

MM = MB.MM
KEY = "B2"
ASH = ["Smith", "Hayward", "Miller"]
REED = ["Forester", "Fisher", "Farmer"]

MM.FOUNDERS[KEY] = {   # (name, sex, age in days, partner); the head first. Lifespan 64: grown at 24, children until 64
    "Highcairn": {"Smith": [("Ralph", "m", 30, "Edith"), ("Edith", "f", 28, "Ralph"), ("Hawise", "f", 23, None)],
                  "Forester": [("Gilbert", "m", 30, "Avice"), ("Avice", "f", 28, "Gilbert"), ("Benet", "m", 25, None)]},
    "Upper Reach": {"Hayward": [("Thomas", "m", 30, "Sabina"), ("Sabina", "f", 28, "Thomas"), ("Simon", "m", 25, None),
                                ("Roger", "m", 22, None)],
                    "Fisher": [("Nicholas", "m", 31, "Isolda"), ("Isolda", "f", 29, "Nicholas"), ("Lettice", "f", 25, None),
                               ("Rose", "f", 22, None)]},
    "Millbridge": {"Miller": [("Geoffrey", "m", 32, "Emma"), ("Emma", "f", 30, "Geoffrey"), ("Alice", "f", 25, None),
                              ("Joan", "f", 22, None)],
                   "Farmer": [("Henry", "m", 31, "Margery"), ("Margery", "f", 29, "Henry"), ("John", "m", 26, None),
                              ("Wat", "m", 22, None)]},
}
MM.KIN[KEY] = {}                                                          # no children: every founder is grown or nearly
MM.SIBLINGS[KEY] = [("Edith", "Hawise"), ("Avice", "Benet"), ("Thomas", "Simon"), ("Sabina", "Roger"), ("Nicholas", "Lettice"),
                    ("Isolda", "Rose"), ("Geoffrey", "Alice"), ("Emma", "Joan"), ("Margery", "John"), ("Henry", "Wat")]
MM.SKILLS[KEY] = {
    "Smith": {"livelihoods": ["smith"], "experts": ["smelting", "mining_and_charcoal"]},
    "Forester": {"livelihoods": ["woodsman", "hunter"], "experts": ["charcoal"]},
    "Hayward": {"livelihoods": ["herder"], "experts": ["dairy", "stock"]},
    "Fisher": {"livelihoods": ["fisher", "cord and nets"], "experts": ["traps_and_runs", "keeping", "weir_and_nets"]},
    "Miller": {"livelihoods": ["miller"], "experts": ["the_mill", "the_oven"]},
    "Farmer": {"livelihoods": ["farmer"], "experts": ["ploughman", "seed_and_harvest"]},   # stone work seeded by name (CRAFTS)
}
MM.FOOD.update({"Forester": "dried meat", "Hayward": "cheese", "Fisher": "smoked fish"})
MM.WEIR[KEY] = {"household": "Fisher", "home": "Upper Reach", "sections": ["wattle"], "knows": "capable"}
MM.GEAR[KEY] = {
    "Forester": {"each": {"crude weapon": 1, "pack": 1, "snare": 4}, "knows": {}, "smokehouse": True},
    "Fisher": {"each": {"wicker trap": 3, "gill net": 1, "set line": 1},
               "knows": {"trap in water": "capable", "gill net": "capable", "set line": "capable"}},
    "Smith": {"each": {"copper ore": 3}, "knows": {}},
}
MM.CRAFTS[KEY] = {   # every niche craft known by two at least, the young among them where it should outlast the couple
    "Ralph": {"mine": "capable", "smelt": "capable", "copper tool": "capable", "copper hook": "capable", "coin": "capable", "charcoal": "rough"},
    "Edith": {"smelt": "rough", "copper tool": "rough", "coin": "rough"},
    "Hawise": {"mine": "rough", "copper hook": "rough", "copper tool": "rough"},
    "Gilbert": {"smoke meat": "capable", "tend the smoke": "capable", "charcoal": "capable", "stalk": "capable", "hunting drive": "capable",
                "den work": "rough", "barrel": "capable", "chest": "capable"},
    "Avice": {"smoke meat": "capable", "tend the smoke": "capable", "stalk": "rough"},
    "Benet": {"charcoal": "rough", "stalk": "rough", "barrel": "rough", "chest": "rough"},
    "Thomas": {"cheese": "capable", "harness": "capable"},
    "Sabina": {"cheese": "rough", "harness": "rough"},
    "Simon": {"cheese": "rough"},
    "Nicholas": {"wicker trap": "capable", "trap in water": "capable", "hard cure fish": "capable", "boil salt": "capable", "brine pan": "rough",
                 "gill nets": "capable", "set lines": "capable", "dip net": "capable", "salting tub": "capable", "dress and spin": "capable"},
    "Isolda": {"boil salt": "rough", "brine pan": "rough", "gill nets": "rough", "dress and spin": "rough"},
    "Lettice": {"wicker trap": "rough", "hard cure fish": "rough", "set lines": "rough"},
    "Geoffrey": {"mill": "capable", "water mill": "capable", "oven bread": "capable", "wooden plough": "capable", "handcart": "capable"},
    "Alice": {"water mill": "rough", "mill": "rough", "oven bread": "rough", "handcart": "rough"},
    "Emma": {"wooden plough": "rough"},
    "Henry": {"plough": "capable", "select seed": "capable", "ditch": "capable", "terrace": "rough", "quarry": "rough", "millstones": "rough"},
    "Margery": {"plough": "rough", "select seed": "rough", "ditch": "rough"},
    "John": {"quarry": "capable", "wall": "capable", "hearth": "capable", "oven": "capable", "millstones": "capable", "medium room": "capable",
             "hall": "rough"},
    "Wat": {"wall": "rough", "oven": "rough", "hearth": "rough"},
}
MM.FAR[KEY] = {"salt": "Brinewick"}
MM.CAP = 10 ** 6                                                          # no seeded line trimmed (D5-19): counted and read by hand

VALLEY = [   # what everyone in the valley knows of it (D5-18): its places and roads, its households and their trades; never their people
    "Highcairn in the hills: the Smiths work copper from the seam and keep the forge; the Foresters fell timber, burn charcoal and hunt.",
    "Upper Reach on the river, a day below Highcairn: the Haywards keep the valley's herd and its only bull; the Fishers keep the weir.",
    "At Upper Reach the Haywards make cheese in their cellar, and the Fishers make traps, nets and lines and cut willow.",
    "Millbridge, a day below Upper Reach: the Millers keep the mill and the oven; the Farmers plough the best fields and dress stone.",
    "Brinewick in the fens, a day east of Upper Reach: a brine spring gives salt all the year, and nobody works it.",
    "Saltmouth at the river's mouth, a day below Millbridge: a saltmarsh gives salt in summer; nobody lives there.",
    "Oakholt, a day west of Highcairn, is old forest with deer and boar, and wolves; Broadvale, a day west of Millbridge, is rich empty land.",
    "The river road from Highcairn to Saltmouth has a track for carts.",
]


def land(world):
    """The homes' land made to the design where the generator laid every home as a village, and Saltmouth's shore: Highcairn's
    open hillside wooded for the Foresters (four plots of wood or more), and a saltmarsh at Saltmouth (summer salt; the generator
    laid that coast with no water); each change named in made_by_maker."""
    made = world.setdefault("made_by_maker", [])
    pars = world["nodes"]["Highcairn"]["parcels"]
    housed = {b["parcel"] for b in world["buildings"].values()}
    cand = sorted((pid for pid, p in pars.items() if p.get("cover") in ("pasture", "heath", "scrub") and pid not in housed
                   and not p.get("holder")), key=lambda q: (-int(pars[q].get("size") or 1), q))
    for pid in cand:
        if sum(int(p.get("size") or 1) for p in pars.values() if p.get("cover") == "forest") >= 4:
            break
        p, sz = pars[pid], int(pars[pid].get("size") or 1)
        p.update({"cover": "forest", "ecosystem": "oak-ash wood", "text": "oak and ash over hazel on the hill's flank"})
        p["state"] = {"plants": {"K": round(1.44 * sz, 2), "S": round(1.44 * sz, 2), "r": 0.3}, "wood": {"kind": "old forest"},
                      "game": {"K": round(2.8 * sz, 2), "S": round(2.8 * sz, 2), "r": 0.25}}
        made.append(f"Highcairn: {pid} made wood (the Foresters' timber, charcoal and game)")
    pars = world["nodes"]["Saltmouth"]["parcels"]
    if not any(p.get("cover") == "saltmarsh" for p in pars.values()):
        pid = sorted((q for q, p in pars.items() if p.get("cover") in ("meadow", "pasture", "heath")),
                     key=lambda q: (pars[q].get("cover") != "meadow", int(pars[q].get("size") or 1), q))[0]
        pars[pid].update({"cover": "saltmarsh", "ecosystem": "saltmarsh", "terrain": "saltmarsh",
                          "text": "saltmarsh by the shore, its pools crusted white in summer"})
        pars[pid].setdefault("state", {})["salt"] = {"K": 1000, "S": 1000, "r": 0.0}
        made.append(f"Saltmouth: {pid} made saltmarsh (summer salt; the generator laid the coast with no water)")
    return world


def holdings(world):
    """The chokepoints to their holders, as Marchwater's: the forge to the Smiths, the stone mill with a stone oven to the Millers, a
    cellar and the valley's two cats to the Haywards, with the valley's herd and its only bull; stone in the Farmers' store for
    their stone work; flax seed for the Fishers' nets; Highcairn's stores larger, its land poor."""
    made = world.setdefault("made_by_maker", [])
    peoples = {**{h: "Ashfolk" for h in ASH}, **{h: "Reedfolk" for h in REED}}
    head = {hh: next(n for n, a in world["agents"].items() if a["household"] == hh) for hh in peoples}
    forge = next((b for b in world["buildings"].values() if (b.get("fittings") or {}).get("anvil")), None)
    if forge is None:
        raise MM.DesignRefused("no forge (anvil) built at Highcairn")
    forge.update({"household": "Smith", "structure": "stone", "name": "the Smithy", "keeper": head["Smith"]})
    mill = next((b for b in world["buildings"].values() if (b.get("fittings") or {}).get("water wheel")), None)
    if mill is None:
        raise MM.DesignRefused("no mill (water wheel) built at Millbridge")
    mill.update({"household": "Miller", "structure": "stone", "name": "the Mill", "keeper": head["Miller"]})
    mill.setdefault("fittings", {})["oven"] = 1
    mill.setdefault("stock", {}).update({"firewood": 30, "stone": 4})
    house = {hh: next(b for b in world["buildings"].values() if b.get("household") == hh and (b.get("fittings") or {}).get("beds"))
             for hh in peoples}
    house["Hayward"].setdefault("fittings", {})["cellar"] = 1
    house["Hayward"].setdefault("stock", {})["cat"] = 2
    house["Farmer"].setdefault("stock", {})["stone"] = 8
    house["Fisher"].setdefault("stock", {})["flax seed"] = 6
    for hh in ("Smith", "Forester"):                                       # Highcairn's land feeds little in early spring
        st = house[hh].setdefault("stock", {})
        k = sum(1 for a in world["agents"].values() if a["household"] == hh)
        st["grain"] = int(st.get("grain") or 0) + round(MM.FIRST * k * 0.8)
        st["beans"] = int(st.get("beans") or 0) + round(MM.FIRST * k * 0.2)
    herd = next(h for h in world["herds"].values() if h.get("holder") == "Hayward")
    herd.update({"cows": 6, "in_milk": 3, "young": 2, "bulls": 1})
    pars = world["nodes"]["Upper Reach"]["parcels"]                       # the herd's hay meadows: Upper Reach's field, the Haywards';
    for pid, p in pars.items():                                             # the fen kept for the Fishers' willow; the Fishers, no
        if p.get("cover") == "field":                                       # farmers, keep no field and no seed for one
            sz = int(p.get("size") or 1)
            p.update({"cover": "meadow", "text": "hay meadow by the river, deep in grass", "holder": "Hayward"})
            p["state"] = MB._grass_like(pars, sz)
            st = house["Fisher"].setdefault("stock", {})
            st["grain"] = max(0, int(st.get("grain") or 0) - sz * MM.PLOT_SEED)
            for c in world.get("claims") or []:
                if isinstance(c, dict) and str(c.get("thing", "")) == f"parcel:{pid}":
                    c["claimant"] = "Hayward"
            made.append(f"Upper Reach: {pid} made hay meadow, the Haywards' (the herd's grazing); the Fishers' seed for it taken out")
    bulls = [(h.get("holder"), int(h.get("bulls", 0))) for h in (world.get("herds") or {}).values() if int(h.get("bulls", 0))]
    if [x for x in bulls if x[0] != "Hayward"]:
        raise MM.DesignRefused(f"a bull held beyond the Haywards: {bulls}")
    MB.lay_track(world, [("Highcairn", "Upper Reach"), ("Upper Reach", "Millbridge"), ("Millbridge", "Saltmouth")])   # the river road
    made.append("the forge to the Smiths (stone), the mill and a stone oven to the Millers, a cellar, two cats and the only bull to the "
                "Haywards, stone to the Farmers, flax seed to the Fishers")
    return world


def setup():
    MB.KEY, MB.ASH, MB.REED = KEY, ASH, REED
    MB.PEOPLE = {**{h: "Ashfolk" for h in ASH}, **{h: "Reedfolk" for h in REED}}
    MB.NAMES = {h: f"the {h}s" for h in ASH + REED}
    MB.VALLEY = VALLEY
    MB.VALLEY_PLACES = ["Highcairn", "Upper Reach", "Millbridge", "Brinewick", "Saltmouth", "Oakholt", "Broadvale"]
    MB.WORLD = "narrowdale"
    MB.LAND, MB.HOLDINGS = land, holdings
    MB.EXTRA_CHECK = MB.road_check


if __name__ == "__main__":
    setup()
    args = sys.argv[1:]
    seed = int(args[0]) if args else 2501
    models = tuple(args[1:3]) if len(args) >= 3 else ("claude-opus-5-5", "claude-sonnet-5-5")
    for i in range(8):                                                     # a seed whose land misses the design: the next seed
        try:
            if MB.make(seed + i, models) is not None:
                print("built on seed", seed + i)
                break
        except MM.DesignRefused as e:
            print("design refused:", e, flush=True)
    else:
        raise SystemExit(f"no seed of 8 from {seed} meets the design")
