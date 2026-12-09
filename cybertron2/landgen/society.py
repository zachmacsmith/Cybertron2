"""The society's holdings, following from each household's living (WV-8; DV-6; design 05 §3.2). Replaces `write.make_holdings`'
fixed tables (TRADES, FARMING, one stock table for every house, two cows each) and `living.py`'s draw over them.

For each village's households, in order:

1. **The living** (05 §3.2 step 3): a village affords a built row when its source is in reach: its own ground by the row's covers;
   a seam within a day for the smith; a brine spring for the salter; a mill site for the miller. Its first household takes the
   village's food living; the rest are drawn to meet the most needs unmet within a day (the rows' `depends.needs`, and the gear
   their crafts set: its maker); never two of one living in a village; a keyed draw on ties. A household stated by hand keeps
   its own. Needs still unmet are reported with the lever that would meet them, never dropped (scenario_design §1).
2. **Ground held** (step 6): the fields dealt among the farming households, the core farmers first and the largest first; a
   household whose core is not farming farms second where it is dealt a field (every household eats bread); meadow, pasture and
   fen to the herders, the meadow else to the core farmer (hay for the oxen); a brine spring to the salter.
3. **Capital** (step 5): a house for every household; the buildings its core row's specialisms work, as many as it will have
   experts (`livelihoods.experts_for`), a chokepoint first, where the ground allows (a mill at a mill site, a salt house on the
   spring, a weir on the river, a smokehouse on waste ground away from the houses); the row's likely buildings (a forge, a
   mill, a salt house).
4. **Herds** (step 7): heads sized to the grazing a household holds (data cattle `grazing`; HEADS_A_PLOT, stocked at STOCKING);
   the core farmer's plough team where the village has grazing; a byre with hay for the winter for each household with beasts.
5. **Stores and kit** (step 8): food for the household's mouths to its first own harvest and a margin, firewood for the same
   nights, seed for the fields it holds; a crude tool and coin to its head.

The run gate cannot run before the people are made (it reads who knows what); a P3 or M1 refusal of a household's drawn living
(its land or its inputs not within a day: a fact no draw elsewhere changes) bars that living in its village and the holdings are
written again (05's lever `living`), at most ROUNDS times, the round with the fewest refusals kept (`make`).

Traders and cottagers are not drawn (QV-8: a carrier and a fallback, drawn only if stated).
"""
from __future__ import annotations

import contextlib
import copy
import hashlib
import io
import math

from cybertron2.engine import livelihoods as LV
from cybertron2.landgen import gate_check as GC, gates as G

FOOD = ("farmer", "herder", "fisher", "hunter")       # the food livings, the first a village affords taken (05: by the food its
NOT_DRAWN = {"cottager", "trader"}                    # ground gives, once one capacity model measures it: A4)
ROUNDS = 4
HEADS_A_PLOT = 2.0          # cattle a plot of pasture carries in summer (data cattle's note, 02o; calibrate)
STOCKING = 0.65             # a herd stocked at D2-161's 60 to 70 % of what its grazing carries (calibrate)
OXEN = 2                    # the plough's team (data `plough`'s animals)
EAT = 1.1                   # food a day a member at work (economy.py's reading of the runs)
MARGIN_DAYS = 4             # food and fuel past a household's first own harvest (economy's runway is 3: calibrate)
BEANS_SHARE = 0.2           # of the store's food, as beans (the old table's 2 to 8)
CROP = {"kind": "barley", "per_plot": 48, "ripe_day": 5}   # a farming household's first field in crop (D2-13: farming under way)
SEED_A_PLOT = 16            # engine capacity.PLOT's seed: held for each field a household holds (the gate's M2)
WEIR_SECTIONS = ["timber", "timber"]   # a weir's sections (W-69: the first in timber; calibrate)
KIT = {"crude tool": 1}     # to the head (the old lines' tools)
PURSE = {"coin": 2}         # to the head
HOUSE_TIMBER = 8            # timber in a house's store for repair (D2-168)

# a holding the rows name, as a building (design 05 §3.2 step 5): where it stands, its frame, fittings and store
CAPITAL = {
    "forge": {"on": "built", "structure": "timber", "size": 4, "fittings": {"hearth": 1, "anvil": 1}, "stock": {"charcoal": 4},
              "name": "{hh}'s Forge"},
    "mill": {"on": "mill site", "structure": "stone", "size": 4, "fittings": {"millstones": 1, "water wheel": 1, "bins": 1}, "stock": {},
             "name": "{place} Mill"},
    "oven": {"on": "built", "structure": "stone", "size": 2, "fittings": {"oven": 1}, "stock": {"firewood": 6}, "name": "the {hh} Oven"},
    "smokehouse": {"on": "waste", "structure": "wattle", "size": 2, "fittings": {"smoke racks": 1}, "stock": {"firewood": 6},
                   "name": "the {hh} Smokehouse"},
    "salt house": {"on": "spring", "structure": "wattle", "size": 2, "fittings": {"brine pan": 1}, "stock": {"firewood": 20},
                   "name": "the Salt House"},
    "weir": {"on": "river", "structure": "timber", "name": "the {place} Weir"},
}


def _key(*parts) -> float:
    return int(hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


# ----------------------------------------------------------------------------------------------------------------- the living
def within_a_day(nodes, roads) -> dict:
    """{node: {nodes within a day by road}}, itself included."""
    out = {nid: {nid} for nid in nodes}
    for a, b, days, *_ in roads or []:
        if float(days) <= 1:
            out[a].add(b)
            out[b].add(a)
    return out


def affords(nodes, nid, reach, mill_sites) -> list:
    """The built livelihoods a village's land fits, each by its own source: the row's covers on the village's own ground, a seam
    within a day for the smith, a brine spring for the salter, a mill site for the miller."""
    ps = list((nodes[nid].get("parcels") or {}).values())
    covers = {p["cover"] for p in ps}
    springs = {p.get("spring") for p in ps}
    seam = any("seam" in (p.get("state") or {}) for m in reach[nid] for p in (nodes[m].get("parcels") or {}).values())
    out = []
    for lv, row in LV.ROWS.items():
        if row.get("status") != "built" or lv in NOT_DRAWN:
            continue
        f = row["fits"]
        if lv == "smith":
            ok = seam
        elif f.get("mill_site"):
            ok = nid in mill_sites
        else:
            ok = bool(covers & set(f.get("covers") or [])) or bool(f.get("spring") and f["spring"] in springs)
        if ok:
            out.append(lv)
    return out


def crafts(lv) -> set:
    r = LV.ROWS[lv]
    return set(r["broad"]) | set(r["capable"]) | {t for d in r["specialisms"].values() for t in d.get("crafts") or []}


def gives(lv) -> set:
    r = LV.ROWS[lv]
    return set(r["depends"]["gives"]) | {"gear:" + c for c in r["broad"] + r["capable"]}


def needs(lvs, known=()) -> set:
    """What a household of these livings needs within a day: its rows' needs, and the maker of the gear its crafts set (M6), its
    rows' and the methods it knows by its land (`known`)."""
    from cybertron2.engine.gear import craft_of
    out = {g for lv in lvs for g in LV.ROWS[lv]["depends"]["needs"]}
    for t in set(known).union(*[crafts(lv) for lv in lvs]):
        item = G.GEAR_OF.get(t)
        if item and craft_of(item):
            out.add("gear:" + craft_of(item))
    return out


def draw(nodes, roads, vil, seed, mill_sites, barred=(), stated=None, known=None) -> tuple[dict, dict]:
    """{household: [core row]} for every household, and what was drawn from: each village's afforded rows."""
    reach = within_a_day(nodes, roads)
    aff = {nid: [lv for lv in affords(nodes, nid, reach, mill_sites) if (nid, lv) not in barred] for nid in vil}
    livs = {h: list(v)[:1] for h, v in (stated or {}).items() if any(h in hs for hs in vil.values())}
    for nid, hhs in vil.items():                                            # the food living first
        food = next((lv for lv in FOOD if lv in aff[nid]), None)
        free = [h for h in hhs if h not in livs]
        if food and free and not any(livs[h][0] in FOOD for h in hhs if h in livs):
            livs[free[0]] = [food]
    while True:                                                             # then the rest, one household at a time
        need = {}
        for nid, hhs in vil.items():
            for hh in hhs:
                for g in needs(livs.get(hh, []), (known or {}).get(hh, ())):
                    need.setdefault((nid, g), []).append(hh)
        open_ = {(nid, g) for (nid, g) in need if not any(g in gives(lv) for m in reach[nid] for hh in vil.get(m, [])
                                                               for lv in livs.get(hh, [])[:1])}
        best = None
        for nid, hhs in vil.items():
            free = [hh for hh in hhs if hh not in livs]
            if not free:
                continue
            here = {livs[h][0] for h in hhs if h in livs}
            for lv in aff[nid]:
                if lv in here:
                    continue
                met = sum(len(need[(m, g)]) for (m, g) in open_ if nid in reach[m] and g in gives(lv))
                chk = any(LV.HOLDINGS[k]["chokepoint"] for k in (LV.ROWS[lv]["capital"].get("likely") or []) if k in LV.HOLDINGS)
                near = any(livs.get(h, [None])[0] == lv for m in reach[nid] for h in vil.get(m, []))
                sc = (met, not near, chk, _key(seed, nid, lv))
                if best is None or sc > best[0]:
                    best = (sc, free[0], lv)
        if best is None:
            break
        livs[best[1]] = [best[2]]
    for hhs in vil.values():
        for hh in hhs:
            livs.setdefault(hh, ["cottager"])                               # a village that affords nothing more: a fallback
    return livs, {"affords": aff}


def gaps(nodes, roads, vil, livs, aff, known=None) -> list:
    """Every need left unmet within a day, with the lever that would meet it."""
    reach = within_a_day(nodes, roads)
    out = []
    need = {}
    for nid, hhs in vil.items():
        for hh in hhs:
            for g in needs(livs.get(hh, []), (known or {}).get(hh, ())):
                need.setdefault((nid, g), []).append(hh)
    for (nid, g), hhs in sorted(need.items()):
        if any(g in gives(lv) for m in reach[nid] for hh in vil.get(m, []) for lv in livs.get(hh, [])):
            continue
        could = sorted({m for m in vil if any(g in gives(lv) for lv in aff[m])})
        out.append({"village": nid, "need": g, "households": hhs,
                    "lever": f"a road of a day or less to {', '.join(could)}" if could else "a living no village's land affords: the land"})
    return out


# --------------------------------------------------------------------------------------------------------------- the holdings
def _grazing(p) -> float:
    from cybertron2.engine.data import PHYSICS
    return float((PHYSICS["cattle"].get("grazing") or {}).get(p["cover"], 0.0)) * int(p.get("size", 1))


def _river(p) -> bool:
    return p["cover"] == "water" and (p.get("land") or {}).get("river") in ("river", "brook")


def plan(nodes, roads, vil, people, seed, mill_sites, barred=(), stated=None, known=None) -> dict:
    """The holdings of every household, from its living. `people`: {household: (mouths, working)}; `known`: {household: the
    methods it knows by its land} once the people are made (`by_land`). Returns {living, holders, crops, buildings, herds, kit,
    affords, gaps, why}: what `write` puts in the world."""
    core, rep = draw(nodes, roads, vil, seed, mill_sites, barred, stated, known)
    livs = {hh: list(v) for hh, v in core.items()}
    holders, crops, buildings, herds, kit, why = {}, {}, {}, {}, {}, {}
    for nid, hhs in vil.items():
        place = nodes[nid]["name"]
        ps = nodes[nid].get("parcels") or {}
        built = next((pid for pid, p in sorted(ps.items()) if p["cover"] == "built"), next(iter(sorted(ps))))
        first = lambda lv: [h for h in hhs if livs[h][0] == lv]            # noqa: E731
        # ground: fields to the farming households, core farmers first; farming second where a field is dealt
        fields = sorted((pid for pid, p in ps.items() if p["cover"] == "field"), key=lambda q: (-int(ps[q]["size"]), q))
        farmers = first("farmer") + sorted((h for h in hhs if livs[h][0] != "farmer" and (stated or {}).get(h) is None),
                                           key=lambda h: _key(seed, "field", h))
        if farmers:
            for i, pid in enumerate(fields):
                holders[pid] = farmers[i % len(farmers)]
        for h in hhs:
            if livs[h][0] != "farmer" and h in holders.values() and "farmer" not in livs[h]:
                livs[h].append("farmer")
        for h in hhs:                                                   # each farming household's first field in crop; the rest
            mine = [pid for pid in fields if holders.get(pid) == h]     # fallow or in legumes, by turns
            for i, pid in enumerate(mine):
                crops[pid] = ({"crop": {"kind": CROP["kind"], "left": CROP["per_plot"] * int(ps[pid]["size"]), "ripe_day": CROP["ripe_day"]}}
                              if i == 0 else {"last_crop": "fallow" if i % 2 else "legumes"})
        herders = first("herder")
        graze = sorted((pid for pid, p in ps.items() if _grazing(p) > 0), key=lambda q: (-_grazing(ps[q]), q))
        for i, pid in enumerate(graze):
            if herders:
                holders[pid] = herders[i % len(herders)]
            elif ps[pid]["cover"] == "meadow" and first("farmer"):
                holders[pid] = first("farmer")[0]                          # hay for the oxen
        for pid, p in ps.items():
            if p.get("spring") == "brine" and first("salter"):
                holders[pid] = first("salter")[0]
        # herds: the plough team to the core farmer where there is grazing; the herd sized to the grazing a herder holds (else the
        # core farmer keeps the village's grazing as cows: a mixed farm)
        carry = sum(_grazing(ps[q]) for q in graze)
        for h in hhs:
            held = sum(_grazing(ps[q]) for q in graze if holders.get(q) == h)
            team = OXEN if (livs[h][0] == "farmer" and h == (first("farmer") or [None])[0] and graze) else 0
            if livs[h][0] == "herder":
                heads = int(HEADS_A_PLOT * held * STOCKING)
            elif team and not herders:
                heads = int(HEADS_A_PLOT * carry * STOCKING) - team
            else:
                heads = 0
            if heads <= 0 and not team:
                continue
            heads = max(heads, 0)
            bulls = 1 if heads >= 5 else 0
            young = int(round(0.25 * heads))
            cows = heads - bulls - young
            on = next((q for q in graze if holders.get(q) == h), graze[0] if graze else built)
            herds[f"{h.lower()}_cattle"] = {"name": f"the {h} cattle" if cows else f"the {h} oxen", "kind": "cattle", "parcel": on,
                                            "cows": cows, "oxen": team, "bulls": bulls, "young": young,
                                            "in_milk": int(round(0.6 * cows)), "holder": h}
            stock = {"hay": 2 * (heads + team), "straw": 10, "dung": 10}
            if team:
                stock.update({"wooden plough": 1, "harness": 2})
            buildings[f"{h.lower()}_byre"] = {"name": f"the {h} Byre", "parcel": built, "household": h, "structure": "wattle", "size": 4,
                                              "fittings": {"bins": 1}, "stock": stock}
            on_ = held if livs[h][0] == "herder" else carry
            why[f"{h}: herd"] = (f"{heads + team} head: {team} oxen for the plough, {heads} more on the {on_:g} plots of grazing "
                                 f"{'it holds' if on_ == held else 'of the village'} at {HEADS_A_PLOT:g} a plot stocked at {STOCKING:g}")
        # capital: the core row's buildings, as many as its experts, a chokepoint first, where the ground allows
        for h in hhs:
            row = LV.ROWS[livs[h][0]]
            mouths, working = people.get(h, (0, 0))
            want = [k for k in row["capital"].get("likely") or [] if k in CAPITAL]
            specs = sorted((k for d in row["specialisms"].values() if d.get("built", True) for k in d.get("capital") or [] if k in CAPITAL),
                           key=lambda k: (not LV.HOLDINGS[k]["chokepoint"], k))
            n = LV.experts_for(working) if working else 1
            for k in specs:
                if k not in want and len([x for x in want if x in specs]) < n:
                    want.append(k)
            for k in want:
                c = CAPITAL[k]
                pid = _site(c["on"], ps, built, nid, mill_sites, buildings)
                if pid is None:
                    why[f"{h}: {k}"] = f"not built: no {c['on']} ground in {place}"
                    continue
                bid = f"{h.lower()}_{k.replace(' ', '')}" if k != "mill" else f"{nid}_mill"
                b = {"name": c["name"].format(hh=h, place=place), "parcel": pid, "household": h, "structure": c["structure"]}
                if k == "weir":
                    b.update({"monument": "weir", "tier": "plain", "fittings": {}, "rooms": [], "gap": "shut", "crew": [],
                              "sections": [{"m": m, "foot": False, "level": 5} for m in WEIR_SECTIONS]})
                else:
                    b.update({"size": c["size"], "fittings": dict(c["fittings"]), "stock": dict(c["stock"])})
                buildings[bid] = b
        # the house: a bed each and one spare (D4-86); food to the first own harvest and a margin; fuel for those nights
        for h in hhs:
            mouths, working = people.get(h, (0, 0))
            mine = [pid for pid in fields if holders.get(pid) == h]
            first_own = CROP["ripe_day"] if mine else 0
            days = first_own + MARGIN_DAYS
            food = mouths * EAT * days
            from cybertron2.engine.data import ITEMS
            stock = {"grain": round((1 - BEANS_SHARE) * food / float(ITEMS["grain"]["food"]) + SEED_A_PLOT * len(mine), 1),
                     "beans": round(BEANS_SHARE * food / float(ITEMS["beans"]["food"]), 1),
                     "timber": HOUSE_TIMBER, "firewood": math.ceil(days / float(ITEMS["firewood"]["heat"]))}
            beds = max(4, mouths + 1)
            buildings[f"{h.lower()}_house"] = {"name": f"{h} House", "parcel": built, "household": h, "structure": "wattle", "size": beds,
                                               "fittings": {"beds": beds, "hearth": 1, "bins": 1}, "stock": stock}
            kit[h] = {**KIT, **PURSE}
            why[f"{h}: stores"] = (f"{mouths} mouths, {days} days ({'the harvest on day %d and ' % first_own if first_own else ''}"
                                   f"{MARGIN_DAYS} more) at {EAT:g} food a day; seed for {len(mine)} fields")
    return {"living": livs, "holders": holders, "crops": crops, "buildings": buildings, "herds": herds, "kit": kit,
            "affords": rep["affords"], "gaps": gaps(nodes, roads, vil, livs, rep["affords"], known), "why": why}


def _site(on, ps, built, nid, mill_sites, buildings):
    taken = {b["parcel"] for b in buildings.values()}
    if on == "built":
        return built
    if on == "mill site":
        return built if nid in mill_sites else None
    if on == "spring":
        return next((pid for pid, p in sorted(ps.items()) if p.get("spring") == "brine"), None)
    if on == "river":
        return next((pid for pid, p in sorted(ps.items(), key=lambda kv: (-int(kv[1].get("size", 1)), kv[0])) if _river(p)), None)
    if on == "waste":                                                       # away from the houses (a smokehouse fire spreads on its
        waste = [pid for pid, p in sorted(ps.items(), key=lambda kv: (-int(kv[1].get("size", 1)), kv[0]))   # parcel: brief 5 §4a)
                 if p["cover"] in ("scrub", "heath", "pasture", "meadow") and pid not in taken]
        return waste[0] if waste else built
    raise ValueError(on)


def write(world: dict, made: dict) -> None:
    """The holdings into the world (nodes' parcels, buildings, herds; the lines' kit). Replaces what an earlier write put there."""
    clear(world)
    for nd in world["nodes"].values():
        for pid, p in (nd.get("parcels") or {}).items():
            if pid in made["holders"]:
                p["holder"] = made["holders"][pid]
            if pid in made["crops"]:
                p.setdefault("state", {}).update(copy.deepcopy(made["crops"][pid]))
    world.setdefault("buildings", {}).update(copy.deepcopy(made["buildings"]))
    world.setdefault("herds", {}).update(copy.deepcopy(made["herds"]))
    world["_society"] = {"buildings": sorted(made["buildings"]), "herds": sorted(made["herds"]), "holders": sorted(made["holders"]),
                         "crops": sorted(made["crops"]), "kit": copy.deepcopy(made["kit"])}


def clear(world: dict) -> None:
    s = world.pop("_society", None)
    if not s:
        return
    for k in s["buildings"]:
        world["buildings"].pop(k, None)
    for k in s["herds"]:
        world["herds"].pop(k, None)
    for nd in world["nodes"].values():
        for pid, p in (nd.get("parcels") or {}).items():
            if pid in s["holders"]:
                p.pop("holder", None)
            if pid in s["crops"]:
                for k in ("crop", "last_crop"):
                    (p.get("state") or {}).pop(k, None)


# ------------------------------------------------------------------------------------------------- the fill and the run gate
def fill(world, livs) -> dict:
    """The living as the households' pins, then `livelihoods.fill` (bands, experts, keepers, knows, gear, the cast). Returns its
    report. A weir's crew is its keeper and the household's grown who know the weir."""
    sk = world.setdefault("skills", {})
    hh_pins = sk.setdefault("households", {})
    for hh, lv in livs.items():
        hh_pins.setdefault(hh, {})["livelihoods"] = lv
    with contextlib.redirect_stdout(io.StringIO()):
        rep = LV.fill(world, sk, seed=(world.get("generated") or {}).get("seed", 0), lines=False)   # the seeded lines: minds (DV-14)
    kit = (world.get("_society") or {}).get("kit") or {}
    for n, a in sorted(world["agents"].items()):                              # the kit and the purse to each head
        if a.get("role") == "head" and a.get("household") in kit:
            for k, q in sorted(kit[a["household"]].items()):
                a.setdefault("holdings", {})[k] = q
    people_facts(world, rep)
    for b in world["buildings"].values():
        if b.get("monument") == "weir" and b.get("household"):
            b["crew"] = sorted(n for n, a in world["agents"].items() if a.get("household") == b["household"]
                               and a.get("stage") in ("adult", "elder") and "weir" in (a.get("knows") or {}))
    return rep


def by_land(world, settings) -> dict:
    """{household: the wild methods it knows by its land}: the engine teaches them when it builds the world (wild/methods.py
    `seed_by_land`, from the wild populations about the village), so they are read from a world built once the people are made."""
    from cybertron2.engine.world import World
    from cybertron2.wild.methods import TAKE_METHODS
    with contextlib.redirect_stdout(io.StringIO()):
        built = World({**settings, **copy.deepcopy({k: v for k, v in world.items() if k != "_society"})})
    out = {}
    for n, a in world["agents"].items():
        if a.get("household"):
            out.setdefault(a["household"], set()).update(t for t, r in (built.s["know"].get(n) or {}).items()
                                                         if t in TAKE_METHODS and (r or {}).get("level") in G.LEVELS)
    return out


def known_at_load(world, settings) -> dict:
    """What the engine's load adds to what each person knows of work (DV-13: written in the work stage): the methods by the land
    (`wild/methods.seed_by_land`), each craft known somewhere (`knowledge.seed_world`), the mason's walling (`knowledge.seed`),
    read from a world built from this one and written into each person's `knows` at the level and skill the load gives, so the
    load finds them there and adds nothing. Returns {technique: how many people} added."""
    from cybertron2.engine.world import World
    with contextlib.redirect_stdout(io.StringIO()):
        built = World({**settings, **copy.deepcopy({k: v for k, v in world.items() if k != "_society"})})
    added = {}
    for n, a in sorted(world["agents"].items()):
        kn = a.setdefault("knows", {})
        for t, r in sorted((built.s["know"].get(n) or {}).items()):
            if t in kn or (r or {}).get("level") not in G.LEVELS:
                continue
            kn[t] = {"level": r["level"], "skill": r["skill"]}
            added[t] = added.get(t, 0) + 1
    return dict(sorted(added.items()))


def customs_and_lore(world, settings, customs, lore) -> dict:
    """The minds stage's customs and family lore (DV-15), written into each person's kept lines by the engine's own rules (a custom
    to those of its households or places, `perceive.seed_knowledge`; the lore to those who hold a field, `lore.seed`), read from
    a world built from this one with them, before the person's other lines as the load puts them. Each is tagged (`custom`,
    `lore`), so the gate keeps them outside the seeded lines' cap as before; the world then says `lore: false`, so the load adds
    none. Returns how many lines of each were written."""
    from cybertron2.engine import memory as MEM
    from cybertron2.engine.world import World
    spec = {**settings, **copy.deepcopy({k: v for k, v in world.items() if k != "_society"}), "customs": list(customs or []),
            "lore": lore}
    with contextlib.redirect_stdout(io.StringIO()):
        built = World(spec)
    tags = {"a custom": "custom", "family lore": "lore"}
    words = MEM.kept_settings(built)["words"]
    out = {"customs": 0, "lore": 0}
    for n, a in sorted(world["agents"].items()):
        own = {MEM.line(x if isinstance(x, str) else x.get("text"), words) for x in a.get("kept") or []}   # as the load stores them
        new = [{"text": x["text"], "source": x["source"], "fixed": bool(x.get("fixed")), "tag": tags[x["source"]]}
               for x in MEM.kept(built, n)["lines"] if x["source"] in tags and x["text"] not in own]
        if new:
            a["kept"] = new + list(a.get("kept") or [])
            for x in new:
                out["customs" if x["tag"] == "custom" else "lore"] += 1
    world["lore"] = False
    return out


def people_facts(world, rep) -> None:
    """What a person's living gives them beyond their crafts, from the fill (the people were written with no crafts): what they
    attend to (the tags of what they know, four at most), their trade in words, and a youth's aim to learn a craft another
    household of their village lives by."""
    from cybertron2.engine.data import TECHNIQUES
    from cybertron2.engine.world import plural
    hh_of = rep.get("households") or {}
    village = {}
    for b in world["buildings"].values():
        if (b.get("fittings") or {}).get("beds") and b.get("household"):
            village[b["household"]] = next(nid for nid, nd in world["nodes"].items() if b["parcel"] in (nd.get("parcels") or {}))
    for n, a in sorted(world["agents"].items()):
        if a.get("stage") not in ("youth", "adult", "elder"):
            continue
        tags = []
        for t in a.get("knows") or {}:
            tags += [g for g in (TECHNIQUES.get(t) or {}).get("tags") or [] if g not in tags]
        a["concerns"] = tags[:4]
        livs = (hh_of.get(a.get("household")) or {}).get("livelihoods") or []
        a["trade"] = LV.ROWS[livs[0]]["words"]["lives"] if livs and a["stage"] != "youth" else ""
        if a["stage"] == "youth" and a.get("aim") == "Prove yourself to your family.":
            other = sorted((t, h) for h, r in hh_of.items() if h != a.get("household") and village.get(h) == village.get(a.get("household"))
                           for lv in r["livelihoods"][:1] for t in LV.ROWS[lv]["broad"]
                           if t in TECHNIQUES and t not in (a.get("knows") or {}) and not TECHNIQUES[t].get("basic"))
            if other:
                t, h = other[int(_key("aim", n) * len(other))]
                a["aim"] = f"Prove yourself to your family, and learn {TECHNIQUES[t]['label']} as the {plural(h)} do it."


def gate(world, settings, making_probe=False) -> dict:
    with contextlib.redirect_stdout(io.StringIO()):
        g = GC.at_start({**settings, **copy.deepcopy(world)}, making_probe=making_probe)
    count = lambda xs: dict(sorted({x["check"]: sum(1 for y in xs if y["check"] == x["check"]) for x in xs}.items()))  # noqa: E731
    return {"verdict": g["verdict"], "refuse": count(g["refuse"]), "warn": count(g["warn"]), "raw": g["refuse"],
            "refuse_text": [f"{x['check']} {x['text'][:160]}" for x in g["refuse"]]}


def make(world, settings, seed, vil, people, mill_sites=()) -> tuple[dict, dict]:
    """The holdings written, the people's livings filled and the run gate, a few rounds: a household refused by P3 or M1 has its
    living barred in its village and the holdings are written again. Returns the world kept and the report."""
    where = {hh: nid for nid, hhs in vil.items() for hh in hhs}
    stated = {h: list(p["livelihoods"]) for h, p in (((world.get("skills") or {}).get("households")) or {}).items()
              if (p or {}).get("livelihoods")}
    barred, rounds, best = {}, [], None
    known = by_land(world, settings)
    for rnd in range(ROUNDS):
        made = plan(world["nodes"], world.get("roads") or [], vil, people, seed, set(mill_sites), barred, stated, known)
        livs = {hh: lv for hh, lv in made["living"].items() if hh not in stated}   # a household stated by hand keeps its own
        w = copy.deepcopy(world)
        write(w, made)
        fr = fill(w, livs)
        g = gate(w, settings)
        new = {}
        for x in g["raw"]:
            hh = x.get("who")
            if x["check"] in ("P3", "M1") and hh in livs and livs[hh][0] != "farmer":
                new.setdefault((where[hh], livs[hh][0]), x["check"] + " " + x["text"][:160])
        rounds.append({"round": rnd, "drew": livs, "refuse": g["refuse"], "barred": {f"{k[0]}: {k[1]}": v for k, v in new.items()}})
        if best is None or len(g["raw"]) < len(best[3]["raw"]):            # a bar can cost more than it mends: the round with the
            best = (w, made, fr, g, rnd)                                    # fewest refusals is kept
        if g["verdict"] == "pass" or not new:
            break
        barred.update(new)
    w, made, fr, g, kept = best
    w.pop("_society", None)
    g = {k: v for k, v in g.items() if k != "raw"}
    return w, {"affords": made["affords"], "drew": {h: lv for h, lv in made["living"].items() if h not in stated},
               "gaps": made["gaps"], "why": made["why"], "rounds": rounds, "kept_round": kept,
               "fill": {"refused": fr.get("refused"), "skipped": fr.get("skipped"), "households": fr.get("households")}, "gate": g}
