"""Package C's tests of herding's own night rules (fences wearing by the year, a herd on a road, beasts dying on the road). Moved from tests/test_cybertron2_package_c.py (DA-25 item 5a): they read herding's underscore rules."""

import copy
from cybertron2.engine import day as DY
from cybertron2.engine import night as N
from cybertron2.engine.features.roads import roads as RDR
from cybertron2.engine import verbs as V
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.features.herding import state as HO
from cybertron2.engine.features.herding import api as HG, road as HGR
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.owners import parcels as PA


SPEC = load_spec("cybertron2/specs/valley_s5.yaml")


def world(roads=None, **patch):
    s = copy.deepcopy(SPEC)
    if roads is not None:
        s["roads"] = roads
    s.update(patch)
    w = World(s)
    w.s["today"] = DY.blank_today()
    return w


def do(w, who, **a):
    return V.do(Here(w, who), Mind(w, who), a).text


def depart(w, who, to, **choices):
    w.s["today"].setdefault("travel", {})[who] = to
    if choices:
        w.s["today"].setdefault("travel_choices", {})[who] = choices


# ---------------------------------------------------------------------- C2: the parcel graph (D2-114 to D2-116)
BF = load_spec("cybertron2/specs/barleyfield_a.yaml")


def barleyfield(**patch):
    s = copy.deepcopy(BF)
    s.update(patch)
    w = World(s)
    w.s["today"] = DY.blank_today()
    return w


# ---------------------------------------------------------------------- C3 to C6: fences, wandering, roads, splitting
def _fence(w, pid, kind="wood", level=2, gate="shut"):
    w.s["parcels"][pid]["fence"] = {"kind": kind, "units": 99.0, "level": level, "built": True, "gate": gate, "mend": 0.0, "pending": {}}


def test_a_wood_fence_unmended_loses_a_level_a_year_and_a_finished_fence_needs_its_materials():
    from cybertron2.engine.features.herding import herds as HD
    w = barleyfield()
    w.s["containers"][w.hands("Bennet")]["goods"]["timber"] = 20.0
    r = do(w, "Bennet", do="work", what="fence", at="West Field")
    assert "worked on a fence round West Field" in r
    need = PA.fence_need(w.s["parcels"]["west_field"], "wood")
    used = 20.0 - w.goods(w.hands("Bennet"))["timber"]                              # in proportion to the work done (bare hands: half)
    assert 0 < used <= need["inputs"]["timber"] / need["units"] + 1e-6
    HD._fences(w, {"herds": []})
    assert w.s["parcels"]["west_field"]["fence"]["units"] > 0
    _fence(w, "west_field")
    year = w.year_days()

    def to_year_turn():
        while int(w.calendar(w.d + 1)["year_day"]) % year != 0:
            w.s["day"] += 1
    to_year_turn()
    HD._fences(w, {"herds": []})
    assert w.s["parcels"]["west_field"]["fence"]["level"] == 2                      # no loss in its first year (D4-114)
    w.s["day"] += 1
    to_year_turn()
    HD._fences(w, {"herds": []})
    assert w.s["parcels"]["west_field"]["fence"]["level"] == 1                      # a year unmended (D4-114)


def test_a_herd_on_a_road_drifts_loses_head_and_a_searcher_finds_it_far_more_often(monkeypatch):
    from cybertron2.engine.features.herding import herds as HD
    from cybertron2.engine.data import HERDS
    w = world(roads=[["millbrook", "ashwood", 3, {"terrain": "woodland"}]])
    rid = "road:millbrook-ashwood"
    HD.onto_road(w, "cattle", rid, "millbrook", {"herds": []})
    HO.along(w, rid, "cattle", 2)
    monkeypatch.setitem(HERDS["road"], "gone", 0.0)
    start = dict(w.s["herds"]["cattle"], cows=10, oxen=0, bulls=0, young=0)
    lost, moved = {"winter": [], "else": []}, 0
    for d in range(800):
        w.s["herds"]["cattle"] = dict(start)
        w.s["day"] = 10 + d
        HD._on_road(w, "cattle", {"herds": []})
        h = w.s["herds"]["cattle"]
        lost["winter" if w.calendar()["season"] == "winter" else "else"].append(10 - FM_head(h))
        moved += h.get("pos") != 2
    mean = {k: sum(v) / len(v) for k, v in lost.items()}
    assert 1.3 < mean["else"] < 1.7 and 2.6 < mean["winter"] < 3.4 and moved == 800   # 0.15 a head a day, 0.3 in winter (D2-124)
    w.s["herds"]["cattle"] = dict(start)
    depart(w, "Edric", "ashwood", searching="the Millbrook cattle")
    depart(w, "Sibyl", "ashwood")
    N.departures(w, w.s["today"])
    assert HGR.searching_for(w, "Edric", "cattle") and not HGR.searching_for(w, "Sibyl", "cattle")
    assert HGR.herd_chance(w, "Edric", "cattle", 2) >= 3 * HGR.herd_chance(w, "Sibyl", "cattle", 2)   # x5, capped at 1 (D2-125)


def FM_head(h):
    return HG.head(h)


def test_beasts_dying_on_the_road_leave_nothing_a_hidden_carcass_or_one_by_the_road():
    from cybertron2.engine.features.herding import herds as HD
    w = world(roads=[["millbrook", "ashwood", 2, {"terrain": "plain"}]])
    rid = "road:millbrook-ashwood"
    out = {"none": 0, "hidden": 0, "open": 0}
    for k in range(600):
        cid = HD._road_carcass(w, "cattle", "cows", rid, 1, w.rng("t-carcass", k))
        if not cid:
            out["none"] += 1
        else:
            out["hidden" if w.s["containers"][cid].get("hidden") else "open"] += 1
    assert 0.25 < out["none"] / 600 < 0.35 and 0.25 < out["hidden"] / 600 < 0.35       # D4-52 (calibrate)
    c = next(c for c in w.s["containers"].values() if c["kind"] == "carcass" and not c.get("hidden"))
    h = next(c for c in w.s["containers"].values() if c["kind"] == "carcass" and c.get("hidden"))
    from cybertron2.engine import things as TH
    assert TH.own(w, h) < TH.own(w, c) * 0.3
    assert c in RD_things(w, rid, 1)


def RD_things(w, rid, pos):
    return list(RDR.things_on(w, rid, pos).values())
