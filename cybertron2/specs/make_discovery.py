"""Three small worlds for the trial of discovery (thread WD-6; proposals/new_ideas.md; engine/discovery.py), each in two arms. Writes
cybertron2/specs/discovery/<world>_<arm>.yaml:

    python3 cybertron2/specs/make_discovery.py

Six grown people in three houses, all played by Sonnet (D4-132), who know only what everyone knows. Food, fuel and wood are plentiful, so that
hunger does not decide it. Nobody anywhere knows any other craft, and nothing in the worlds was made by one.

- withybank: a slow river, willows, a mere. The thing to be found: a fish trap (and setting it).
- highbyre: a hill farm with cows in milk, and salt in the stores. The thing: cheese.
- greenscar: a crag stained green, with a wood below it. The thing: a tool of copper (five crafts deep).

Arms: `goal`: everyone has wanted the thing since a neighbour told of it years ago, as a line kept for good, and holds its aim as an idea; no
word of how. `none`: the same world without the line or the aim. 20 days, from spring."""
from __future__ import annotations

import os

import yaml

SONNET = "claude-sonnet-5-6"
KNOWS = ("sow", "reap", "hoe", "weed", "firewood", "fell", "cut withies", "bread", "twist cord", "fence")


def parcel(name, cover, size, side, height, text, adj, state=None):
    return {"name": name, "cover": cover, "size": size, "side": side, "height": height, "text": text, "adj": adj, **({"state": state} if state else {})}


def person(hh, sex, age, partner, rel, mem, kept, model, more=()):
    return {"household": hh, "born": -age, "stage": "adult", "sex": sex, "relations": rel, "memories": mem,
            "knows": {t: {"level": "known", "skill": 1.0} for t in (*KNOWS, *more)}, "aware_of": {}, "holdings": {"crude tool": 1}, "concerns": ["food", "family"],
            "parents": [], "partner": partner, "model": model, "born_line": hh, "kept": [{"text": t, "fixed": True} for t in kept]}


WORLDS = {
    "withybank": {
        "seed": 921, "place": "Withybank", "text": "three houses on a green above a slow river, with willows along it",
        "households": (("Marl", "Hob", "Ysolt"), ("Tarn", "Edric", "Maud"), ("Fenn", "Osric", "Golda")),
        "parcels": lambda: {
            "green": parcel("the Green", "built", 3, "centre", 1, "a green with three houses on it", ["river", "withies", "field", "mead", "copse"]),
            "river": parcel("the Lode", "water", 2, "west", 0, "a slow brown river with fish in it", ["withies", "mead"],
                            {"fish": {"K": 22, "S": 22, "r": 0.3}}),
            "withies": parcel("Withy Bed", "fen", 2, "west", 0, "wet ground by the river, thick with willows", ["river", "mead"],
                              {"willow": {"K": 60, "S": 60, "r": 0.3}, "plants": {"K": 4, "S": 4, "r": 0.3}}),
            "field": parcel("the Strips", "field", 3, "east", 1, "a field in strips", ["mead"]),
            "mead": parcel("Lode Mead", "meadow", 2, "south", 0, "a meadow beside the river", [], {"plants": {"K": 4, "S": 4, "r": 0.3}, "grass": {"K": 60, "S": 60, "r": 0.3}}),
            "copse": parcel("the Copse", "forest", 2, "north", 1, "a hazel and ash copse", ["field"], {"wood": {"kind": "copse"}, "plants": {"K": 3, "S": 3, "r": 0.2}})},
        "herds": {}, "stock": {"grain": 90, "beans": 10, "firewood": 40, "timber": 20, "withies": 4, "cord": 1, "stone": 6, "salt": 2},
        "aim": ("aim_wicker_trap",
                "A traveller once told of a thing that lies in the river by itself and catches fish while all sleep. Nobody here knows how it is made. All Withybank wants one, this year.")},
    "highbyre": {
        "seed": 922, "knows": ("milk", "herd", "hay"), "place": "Highbyre", "text": "three houses on a green among hill pastures",
        "households": (("Byre", "Hob", "Ysolt"), ("Combe", "Edric", "Maud"), ("Thorn", "Osric", "Golda")),
        "parcels": lambda: {
            "green": parcel("the Green", "built", 3, "centre", 1, "a green with three houses on it", ["pasture", "field", "mead", "wood"]),
            "pasture": parcel("High Pasture", "pasture", 4, "west", 2, "wide hill grazing, where the cows go", ["mead"],
                              {"grass": {"K": 160, "S": 160, "r": 0.3}, "plants": {"K": 2, "S": 2, "r": 0.2}}),
            "field": parcel("the Strips", "field", 3, "east", 1, "a field in strips", ["mead"]),
            "mead": parcel("Long Mead", "meadow", 2, "south", 1, "a hay meadow", [], {"plants": {"K": 4, "S": 4, "r": 0.3}, "grass": {"K": 80, "S": 80, "r": 0.3}}),
            "wood": parcel("Byre Wood", "forest", 3, "north", 2, "an oak wood", ["pasture"], {"wood": {"kind": "copse"}, "plants": {"K": 3, "S": 3, "r": 0.2}})},
        "herds": {"cows": {"name": "the village cattle", "kind": "cattle", "parcel": "pasture", "cows": 8, "oxen": 2, "bulls": 1, "young": 6, "in_milk": 6}},
        "stock": {"grain": 90, "beans": 10, "firewood": 40, "timber": 30, "salt": 4, "cord": 1, "stone": 10, "hide": 1},
        "aim": ("aim_cheese",
                "A traveller once gave us a taste of a food made from cows' milk that had kept all winter. Nobody here knows how it is made. All Highbyre wants it, this year.")},
    "greenscar": {
        "seed": 923, "place": "Greenscar", "text": "three houses on a green below a crag stained with green",
        "households": (("Crag", "Hob", "Ysolt"), ("Holt", "Edric", "Maud"), ("Stane", "Osric", "Golda")),
        "parcels": lambda: {
            "green": parcel("the Green", "built", 3, "centre", 1, "a green with three houses on it", ["scar", "field", "mead", "wood"]),
            "scar": parcel("the Green Scar", "rock", 2, "north", 3, "a crag of grey rock with green stains down it", ["wood"],
                           {"seam": {"K": 120, "S": 120, "r": 0.0, "ore": "copper ore"}, "quarry": {"K": 500, "S": 500, "r": 0.0}}),
            "field": parcel("the Strips", "field", 3, "east", 1, "a field in strips", ["mead"]),
            "mead": parcel("Scar Mead", "meadow", 2, "south", 1, "a hay meadow", [], {"plants": {"K": 4, "S": 4, "r": 0.3}, "grass": {"K": 60, "S": 60, "r": 0.3}}),
            "wood": parcel("Scar Wood", "forest", 4, "west", 2, "an oak wood under the crag", ["mead"], {"wood": {"kind": "copse"}, "plants": {"K": 3, "S": 3, "r": 0.2}})},
        "herds": {}, "stock": {"grain": 90, "beans": 10, "firewood": 20, "timber": 15, "hide": 3, "cord": 1, "stone": 8, "salt": 2},
        "aim": ("aim_copper_tool",
                "A traveller once showed us a red, bright tool, sharper than stone, that came out of rock like our crag. Nobody here knows how it is made. All Greenscar wants one, this year.")},
}


# what the country round each village is, as shares: the wild layer's land (engine/wild.py), written here since no map was drawn
COUNTRY = {"withybank": ({"meadow": 0.35, "pasture": 0.25, "forest": 0.25, "fen": 0.1, "water": 0.05}, 45.0, 1.0, 0.6),
           "highbyre": ({"pasture": 0.6, "forest": 0.25, "meadow": 0.1, "fen": 0.05}, 220.0, 0.5, 0.0),
           "greenscar": ({"forest": 0.5, "pasture": 0.35, "meadow": 0.1, "fen": 0.05}, 260.0, 0.5, 0.0)}
ECO = {"meadow": "hay meadow", "pasture": "grassland", "forest": "oak-ash wood", "fen": "fen", "water": "water"}


def land(key: str, parcels: dict) -> dict:
    """The village's own ground, the ring round it and four blocks of country beyond."""
    share, height, river, big = COUNTRY[key]
    def area(kind, km2, cover, xy, names=()):
        forest = cover.get("forest", 0)
        return {"kind": kind, "node": key, "parcels": list(names), "km2": km2, "xy_km": xy, "cover": {k: round(v, 4) for k, v in cover.items()},
                "eco": {ECO[k]: round(v, 4) for k, v in cover.items() if k in ECO}, "old_wood_km2": round(0.2 * forest, 4), "wood_edge_km2": round(0.2 * forest, 4),
                "wet": 0.4, "elevation": height, "temp": 8.8, "texture": {"loam": 1.0}, "rock": 0.15 if key == "greenscar" else 0.0,
                "river_km": round(river * km2 ** 0.5, 2), "big_river_km": round(big * km2 ** 0.5, 2), "lake_km2": 0.0}
    own = {}
    for p in parcels.values():
        own[p["cover"]] = own.get(p["cover"], 0) + 0.0225 * p["size"]
    rocky = own.pop("rock", 0)
    areas = {"a0": area("home", round(sum(own.values()) + rocky, 4), own, [10.0, 10.0], parcels), "a1": area("ring", 19.0, {k: 19 * v for k, v in share.items()}, [10.0, 10.0])}
    for i, xy in enumerate(([4.0, 10.0], [16.0, 10.0], [10.0, 4.0], [10.0, 16.0])):
        areas[f"a{i + 2}"] = area("wild", 60.0, {k: 60 * v for k, v in share.items()}, xy)
    water = [n for n, p in parcels.items() if p["cover"] == "water"]
    waters = {f"reach:{a}": {"kind": "reach", "river_km": v["river_km"], "big_river_km": v["big_river_km"], "areas": {a: v["river_km"]}, "parcels": water if a == "a0" else []}
              for a, v in areas.items() if water or a != "a0"}
    return {"version": 1, "km": 0.15, "ring_km": 2.5, "block_km": 8.0, "areas": areas,
            "links": [["a0", "a1", 6.0], *(["a1", f"a{i}", 4.0] for i in range(2, 6)), ["a2", "a4", 7.0], ["a4", "a3", 7.0], ["a3", "a5", 7.0], ["a5", "a2", 7.0]],
            "down": {"a2": "a1", "a0": "a1", "a1": "a3", "a3": "out", "a4": "a1", "a5": "a1"}, "home": {key: "a0"}, "waters": waters}


def world(key: str, arm: str, days=20, seed=None, model=SONNET, dial=1.0) -> dict:
    d = WORLDS[key]
    aim, line = d["aim"]
    w = {"name": f"discovery_{key}_{arm}", "seed": seed or d["seed"], "days": days, "calendar": {"season": "spring", "day": 2, "season_days": 8},
         "packs": ["wild", "water", "discovery"], "prompt": "core", "learning": "record", "children": {"on": False}, "lifespan": 64, "view": "beliefs", "evening": True,
         "tags": True, "ages": True, "llm": {"week_stop": 0.9},
         "gate": {"waive": {"P3": "the trial of discovery (WD-6): everyone starts with only what everyone knows; what they live by is what they find"}}, "cold_days": [], "incidents": [], "herds": d["herds"], "claims": [], "customs": [],
         "memory": {"kept": {"words": 60}}, "discovery": {"dial": dial, "matcher": SONNET}, "roads": [],
         "nodes": {key: {"name": d["place"], "text": d["text"], "parcels": {f"{key[:2]}_{k}": {**p, "adj": [f"{key[:2]}_{x}" for x in p["adj"]]}
                                                                            for k, p in d["parcels"]().items()}}}}
    w["wild"] = {"land": land(key, w["nodes"][key]["parcels"]), "methods_known": {hh: [] for hh, _, _ in d["households"]}}
    w["herds"] = {k: {**v, "parcel": f"{key[:2]}_{v['parcel']}"} for k, v in d["herds"].items()}
    w["buildings"], w["agents"] = {}, {}
    ages = ((38, 35), (44, 41), (29, 27))
    for (hh, man, woman), (a, b) in zip(d["households"], ages):
        w["buildings"][f"{hh.lower()}_house"] = {"name": f"the {hh} house", "parcel": f"{key[:2]}_green", "household": hh, "structure": "timber",
                                                 "rooms": [{"kind": "medium room"}], "fittings": {"beds": 2, "hearth": 1, "bins": 2}, "stock": dict(d["stock"])}
        kept = [line] if arm == "goal" else []
        w["agents"][man] = person(hh, "m", a, woman, {woman: "your wife"}, [f"The {hh}s have lived at {d['place']} for three generations."], kept, model, d.get("knows", ()))
        w["agents"][woman] = person(hh, "f", b, man, {man: "your husband"}, [f"You keep the {hh} house with {man}."], kept, model, d.get("knows", ()))
    if arm == "goal":
        w["discovery"]["start"] = {n: [aim] for n in w["agents"]}
    return w


class _Plain(yaml.SafeDumper):
    def ignore_aliases(self, data):
        return True


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "discovery")
    os.makedirs(out, exist_ok=True)
    for key in WORLDS:
        for arm in ("goal", "none"):
            with open(os.path.join(out, f"{key}_{arm}.yaml"), "w") as f:
                f.write("# Written by cybertron2/specs/make_discovery.py (WD-6).\n")
                yaml.dump(world(key, arm), f, Dumper=_Plain, sort_keys=False, allow_unicode=True, width=160)


if __name__ == "__main__":
    main()
