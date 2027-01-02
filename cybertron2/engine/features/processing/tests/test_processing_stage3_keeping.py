"""Tests from tests/test_cybertron2_stage3_keeping.py that reach inside processing (its own modules, tables or underscore rules), moved into its folder by function with the helpers they need (DA-25 item 5a)."""

import copy
from cybertron2.engine import day as DY
from cybertron2.engine import verbs as V
from cybertron2.engine.features.processing import api as PROC
from cybertron2.engine.features.processing import process as PRP, state as PST   # names the engine does not use (DA-25 R5): the modules
from cybertron2.engine.features.building import api as BL
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.world import World, load_spec


RIVER = load_spec("cybertron2/specs/water/river.yaml")


AUTUMN = {"season": "autumn", "day": 1, "season_days": 8}


def world(spec, buildings=None, **patch):
    s = copy.deepcopy(spec)
    s.update(patch)
    s["buildings"].update(buildings or {})
    w = World(s)
    w.s["today"] = DY.blank_today()
    return w


def smokehouse(parcel="mb_green", household="Reed", structure="wattle", wood=60, sets=1, name="the Smokehouse", key="smokehouse", **kw):
    return {key: {"parcel": parcel, "household": household, "structure": structure, "name": name,
                  "fittings": {"smoke racks": sets}, "stock": {"firewood": wood} if wood else {}, **kw}}


def do(w, who, **a):
    return V.do(Here(w, who), Mind(w, who), a).text


def hand(w, who, **goods):
    w.s["containers"][w.hands(who)]["goods"].update({k.replace("_", " "): float(v) for k, v in goods.items()})


def lots(w, bid=None):
    return PROC.lots(w.s["containers"], bid)


def fed(w, household):
    for who in w.living():
        if w.household_of(who) == household:
            hand(w, who, bread=30)


def river_places():
    w = World(copy.deepcopy(RIVER))
    pid = next(p for p, x in sorted(w.s["parcels"].items()) if "brine" in x["res"])
    node = w.s["parcels"][pid]["node"]
    hh = next(c["claimant"] for c in w.claims_on(("parcel", pid)) if c["claimant"] in w.s["institutions"])
    adults = sorted(n for n in w.living() if w.s["people"][n]["stage"] == "adult" and w.s["people"][n]["at"] == node)
    me = next(n for n in adults if w.household_of(n) == hh)
    house = next(b for b in w.homes(me) if w.s["buildings"][b]["fittings"].get("beds"))
    return {"node": node, "household": hh, "me": me, "house": house, "parcel": w.s["buildings"][house]["parcel"],
            "other": next(n for n in adults if w.household_of(n) != hh), "mates": [n for n in adults if w.household_of(n) == hh]}


RP = river_places()


def fish_world(**kw):
    w = world(RIVER, smokehouse(parcel=RP["parcel"], household=RP["household"], **kw), calendar=AUTUMN)
    fed(w, RP["household"])
    return w


def test_the_building_caps_the_sets_of_racks_keeping_its_work_floor():
    w = fish_world(sets=1, wood=0)
    me = RP["me"]
    b = w.s["buildings"]["smokehouse"]
    assert BL.floor(b) == 6 and PROC.work_floor(b) == 2
    hand(w, me, withies=20, timber=20)
    w.apply("learn", w.at(me), person=me, tech="smoke racks", level="known", source="test")
    r = do(w, me, do="build", what="smoke racks", at="the Smokehouse", qty=5)
    assert not r.startswith("Refused") and "3 smoke racks" in r, r              # 6 spaces: 1 set, 3 more, 2 kept free
    b["fitting_work"] = None
    b["fittings"]["smoke racks"] = 4
    r = do(w, me, do="build", what="smoke racks", at="the Smokehouse")
    assert r.startswith("Refused") and "needs 2 spaces free to work and keep the fire" in r, r
    assert PRP.capacity(w, "smokehouse", "keeping smoke") == 1000


def test_the_lots_the_acts_make_carry_exactly_their_declared_fields():
    """Rule C (DA-24): a lot hung on the racks and one laid to ret are checked as they are made, and hold the fields processing
    declares (LOT; `ground` for retting), nothing else."""
    w = fish_world()
    hand(w, RP["me"], fish=30)
    do(w, RP["me"], do="make", what="smoke fish")
    (_, c), = lots(w, "smokehouse").items()
    assert set(c["lot"]) == set(PST.LOT)
    w = world(RIVER, calendar=AUTUMN)
    hand(w, RP["me"], flax=50)
    water = next(p for p, x in sorted(w.s["parcels"].items()) if x["node"] == RP["node"] and x["cover"] == "water")
    do(w, RP["me"], do="make", what="ret flax", at=w.s["parcels"][water]["name"])
    c = next(iter(PROC.lots(w.s["containers"], pid=water).values()))
    assert set(c["lot"]) == set(PST.LOT) | {"ground"}
    for cid, c in PROC.lots(w.s["containers"]).items():
        PST.check(cid, c["lot"])


# ---------------------------------------------------------------------------------------------------------------------- u5
def house(spec_world, fittings=None, goods=None):
    b = {"structure": "wattle", "fittings": fittings or {}, "rooms": [{"kind": "small room", "floor": 6, "storey": 1},
                                                                      {"kind": "small room", "floor": 6, "storey": 1}]}
    return b, dict(goods or {})
