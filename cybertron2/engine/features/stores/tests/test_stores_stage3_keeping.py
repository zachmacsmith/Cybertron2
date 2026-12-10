"""Tests from tests/test_cybertron2_stage3_keeping.py that reach inside stores (its own modules, tables or underscore rules), moved into its folder by function with the helpers they need (DA-25 item 5a)."""

import copy
import pytest
from cybertron2.engine import day as DY
from cybertron2.engine.features.stores import stores as SR   # monkeypatched below: the module itself
from cybertron2.engine.data import ITEMS, PHYSICS
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.features.wild import vermin as WVE


VALLEY = load_spec("cybertron2/specs/valley_s5.yaml")


RIVER = load_spec("cybertron2/specs/water/river.yaml")


AUTUMN = {"season": "autumn", "day": 1, "season_days": 8}


def world(spec, buildings=None, **patch):
    s = copy.deepcopy(spec)
    s.update(patch)
    s["buildings"].update(buildings or {})
    w = World(s)
    w.s["today"] = DY.blank_today()
    return w


def hand(w, who, **goods):
    w.s["containers"][w.hands(who)]["goods"].update({k.replace("_", " "): float(v) for k, v in goods.items()})


def store(w, bid):
    return w.s["containers"][w.s["buildings"][bid]["stock"]]["goods"]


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


# ---------------------------------------------------------------------------------------------------------------------- u5
def house(spec_world, fittings=None, goods=None):
    b = {"structure": "wattle", "fittings": fittings or {}, "rooms": [{"kind": "small room", "floor": 6, "storey": 1},
                                                                      {"kind": "small room", "floor": 6, "storey": 1}]}
    return b, dict(goods or {})


def test_the_sort_puts_grain_in_the_bins_the_chest_the_sacks_and_then_loose_and_nothing_keeps_below_its_base():
    b, g = house(None, {"bins": 1}, {"grain": 1170, "chest": 1, "sack": 4})   # 12 spaces: the bins 1, the chest and sacks 2, 9 free
    from cybertron2.engine.features.building import buildings as BB
    sp = BB.space_of(b)
    pt = SR.portions(sp, g)
    where = {}
    for x in pt["portions"]:
        if x["item"] == "grain":
            where[x["kind"]] = where.get(x["kind"], 0.0) + x["qty"]
    assert where == {"chest": 400.0, "bins": 300.0, "sack": 200.0, "floor": 270.0}, where
    base = ITEMS["grain"]["spoil"]
    for k in where:
        assert SR.rate(PHYSICS, "grain", k, "autumn", False) >= base - 1e-12
    assert SR.rate(PHYSICS, "grain", "chest", "autumn", False) == pytest.approx(base)
    assert SR.factor("grain", "sack") == 1.5 and SR.factor("grain", "floor") == 2.0
    assert "1170 grain (400 in the chest, 300 in the bins, 200 in 4 sacks, 270 loose on the floor)" in SR.store_line(sp, g), SR.store_line(sp, g)
    assert SR.store_line(sp, {"timber": 3}) == "3 timber"
    assert not SR.portions(sp, {**g, "grain": 1200})["left"] == {}                # 30 more find no room


def test_fresh_fish_keeps_at_its_base_in_a_store_worse_in_hand_and_in_a_creel_at_base():
    assert SR.rate(PHYSICS, "fish", "floor", "autumn", False) == pytest.approx(ITEMS["fish"]["spoil"])   # no x2 (u5 Departure 1)
    w = world(RIVER, calendar=AUTUMN)
    me = RP["me"]
    hand(w, me, fish=10)
    r_hand = SR.in_hand_rate(w, me, "fish", "autumn", False)
    assert r_hand == pytest.approx(1 - (1 - ITEMS["fish"]["spoil"]) ** 1.5)
    hand(w, me, creel=1)
    assert SR.in_hand_rate(w, me, "fish", "autumn", False) == pytest.approx(ITEMS["fish"]["spoil"])


def test_a_cellar_takes_the_summer_off_fresh_meat_and_gives_grain_its_damp():
    assert SR.rate(PHYSICS, "meat", "cellar", "summer", False) < SR.rate(PHYSICS, "meat", "floor", "summer", False)
    assert SR.rate(PHYSICS, "meat", "cellar", "summer", False) == pytest.approx(1 - (1 - ITEMS["meat"]["spoil"]) ** 1.5)   # the flies stay
    assert SR.factor("grain", "cellar") == 2.0 and SR.factor("grain", "upper floor") == 1.0


def test_salt_fish_keeps_at_its_base_in_a_tub_and_worse_out_of_brine():
    assert SR.rate(PHYSICS, "salt fish", "salting tub", "autumn", False) == pytest.approx(ITEMS["salt fish"]["spoil"])
    assert SR.factor("salt fish", "floor") == 1.5


def test_vermin_take_by_where_the_grain_lies_and_a_cat_cuts_mice_more_than_rats():
    assert SR.exposure("floor", "rats") / SR.exposure("chest", "rats") == pytest.approx(5.0)
    class _W:
        s = {"buildings": {"b": {"stock": "x", "fittings": {}}}, "containers": {"x": {"goods": {"cat": 1}}}, "wild": {}}
    assert WVE._stops(_W, "b", "voles and mice") < WVE._stops(_W, "b", "rats")


def test_a_village_of_chests_shows_less_exposed_store_than_one_of_floors():
    w = world(VALLEY)
    bid = "reed_house"
    st = store(w, bid)
    for k in list(st):
        st.pop(k)
    st["grain"] = 200.0
    w.s["buildings"][bid]["fittings"]["bins"] = 0
    loose = SR.exposed(w, bid)
    st["chest"] = 1.0
    chest = SR.exposed(w, bid)
    assert loose > 3 * chest > 0


def test_vermins_illness_factor_by_rats_and_the_households_exposure(monkeypatch):
    w = world(VALLEY)
    name = "Odo"
    assert SR.illness(w, name) == 1.0                                          # no rats
    monkeypatch.setattr(SR, "rats_at", lambda w_, node: float(SR.ILLNESS["rats"]))   # at the saturation (D5-15: 1200)
    monkeypatch.setattr(SR, "household_exposure", lambda w_, hh: 1.0)
    assert SR.illness(w, name) == pytest.approx(3.0)
    monkeypatch.setattr(SR, "household_exposure", lambda w_, hh: 0.2)
    assert SR.illness(w, name) == pytest.approx(1.4)


def test_the_store_line_and_the_nights_loss_read_the_portions():
    w = world(VALLEY, calendar=AUTUMN)
    st = store(w, "reed_house")
    for k in list(st):
        st.pop(k)
    st.update({"grain": 100.0, "chest": 1.0, "bread": 30.0})
    r = SR.rates(w, "reed_house")
    assert r["grain"] == pytest.approx(ITEMS["grain"]["spoil"])                  # all in the chest
    st["grain"] = 900.0                                                         # 200 now loose on the floor at x2
    r2 = SR.rates(w, "reed_house")["grain"]
    assert ITEMS["grain"]["spoil"] < r2 < SR.rate(PHYSICS, "grain", "floor", "autumn", False)
