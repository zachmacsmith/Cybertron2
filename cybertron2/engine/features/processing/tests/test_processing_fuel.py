"""A test from tests/test_cybertron2_stage3_keeping.py of processing's fire fuel (fuel_tonight, process.py, not on its interface: DA-25 R5), moved into its folder with the helpers it needs (DA-25 item 5a)."""

import copy
from cybertron2.engine import day as DY
from cybertron2.engine import night as N, prompt as PR, verbs as V
from cybertron2.engine.features.processing import api as PROC
from cybertron2.engine.features.processing import process as PRS   # fuel_tonight: not on the interface (DA-25 R5)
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


def store(w, bid):
    return w.s["containers"][w.s["buildings"][bid]["stock"]]["goods"]


def lots(w, bid=None):
    return PROC.lots(w.s["containers"], bid)


def night(w):
    rec = N.night(w)
    w.s["day"] += 1
    w.s["today"] = DY.blank_today()
    return rec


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


def test_the_fuel_is_by_the_kg_loaded_and_short_fuel_kills_the_night():
    w = fish_world(wood=10)
    me = RP["me"]
    hand(w, me, fish=250)
    r = do(w, me, do="make", what="smoke fish", qty=9)
    assert "only 10 bundles of firewood are there of about 37.5 it wants" in r, r
    assert abs(PRS.fuel_tonight(w.s["containers"], "smokehouse") - 37.5 * 0.5) < 1e-9
    rec = night(w)
    assert rec["smokehouse"]["smokehouse"]["lit"] is False
    assert store(w, "smokehouse")["firewood"] == 10.0                           # all or none
    c = next(iter(lots(w, "smokehouse").values()))
    assert c["lot"]["out"] == 0 and c["lot"]["had"] == 0
    kn = PR.house_known(Here(w, me), "smokehouse")
    assert any("the fire died last night" in x for x in kn) and any("not enough firewood for tonight's fire (37.5 bundles needed, 10 there)" in x for x in kn), kn
