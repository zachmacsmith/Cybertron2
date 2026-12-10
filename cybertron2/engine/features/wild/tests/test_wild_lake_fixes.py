"""Tests from tests/test_cybertron2_lake_fixes.py that reach inside wild (its own modules, tables or underscore rules), moved into its folder by function with the helpers they need (DA-25 item 5a)."""

import copy
from cybertron2.engine import day as DY
from cybertron2.engine.here import Here
from cybertron2.engine.world import World, load_spec
from cybertron2.engine import perceive as PC
from cybertron2.engine.features.wild import riverside as WRS
from cybertron2.engine.features.wild import conditions as WCN


LAKE = load_spec("cybertron2/specs/water/lake.yaml")


def world():
    w = World(copy.deepcopy(LAKE))
    w.s["today"] = DY.blank_today()
    return w


# ---------------------------------------------------------------------- 4. the cat comes to hand only when it does
def test_the_cat_sign_says_it_came_to_hand_only_when_picked_up():
    from cybertron2.engine.features.wild.kinds import WORK_NOTICES
    row = next(n for n in WORK_NOTICES["hunt"] if (n.get("find") or {}).get("item") == "cat")
    assert "came to your hand" not in row["rows"][0]["text"](None) if callable(row["rows"][0].get("text")) else True
    assert row["find"]["took"] == "it came to your hand" and row["find"].get("left")


def test_a_raid_on_the_dead_and_on_food_left_out_has_its_own_signs():
    from cybertron2.engine.features.wild.kinds import NEAR_PEOPLE, RAID_SIGNS
    assert all(t.get("sign") == "carcass" for k in NEAR_PEOPLE.values() for t in k["targets"] if t.get("what") == "carcass")
    assert all(t.get("sign") == "door" for k in NEAR_PEOPLE.values() for t in k["targets"] if t.get("what") == "left out")
    w = world()
    pid = "Meresby_5"
    w.s["wild"].setdefault("traces", {})[pid] = [{"kind": "wolf", "what": "raid:carcass", "day": w.d - 1, "n": 3, "beast": "cow"},
                                                 {"kind": "fox", "what": "raid:door", "day": w.d - 1, "n": 1, "house": "Marsh House"}]
    t = " | ".join(f["text"] for f in PC.facts(Here(w, "Ralf")))
    assert "the dead cow at the Common dragged and torn open in the night" in t
    assert "what was left at the door of Marsh House is gone: scraps and tracks" in t
    assert "wolves were at the dead cow at the Common" in t
    assert RAID_SIGNS["carcass"]["*"] and RAID_SIGNS["door"]["*"]


def test_fowl_come_back_on_the_thaw_and_fowlers_see_fewer_after_a_great_freeze(monkeypatch):
    from cybertron2.engine.features.wild import api as WL2
    w = world()
    w.s["day"] = max(1, w.d)
    monkeypatch.setattr(WCN, "frozen_run", lambda w_, node, day=None, most=6: 0 if day == w.d else 6)
    m, land = WL2.model(w), w.s["wild"]["land"]
    ri = next(i for i, a in enumerate(m.ids) if land["areas"][a]["kind"] == "ring" and land["areas"][a]["node"] == "Meresby")
    w.s["wild"]["state"]["pop"]["wildfowl"][ri] = 40.0                          # fowl in the ring, water in it
    out = []
    from cybertron2.engine.features.wild import api as WS
    WS.thaw(Here(w, "Ralf"), lambda about, text, sal, *a, **k: out.append((text, k)))
    assert out
    if True:
        assert any("back on the water" in t and "fewer" not in t and k.get("lay") == "net" for t, k in out)
        assert any("fewer than before the freeze" in t and k.get("knows") == "net" for t, k in out)


def test_traps_crammed_full_in_a_run_are_seen_by_their_setter(monkeypatch):
    from cybertron2.engine.features.wild import runs as RU2
    w = World(copy.deepcopy(load_spec("cybertron2/specs/water/river.yaml")))
    w.s["today"] = DY.blank_today()
    node = next(n for n in w.s["nodes"] if any(WRS._river_parcel(w, p) for p, x in w.s["parcels"].items() if x["node"] == n))
    pid = next(p for p, x in sorted(w.s["parcels"].items()) if x["node"] == node and WRS._river_parcel(w, p))
    who = next(n for n in w.living() if w.at(n) == node)
    cid = w.apply("new_thing", node, node=node, parcel=pid, kind="set", by=who, set={"method": "trap in water", "set_day": w.d - 1})
    w.s["containers"][cid]["goods"]["fish"] = 10.0                             # a trap's hold, 10 kg (D2-258; was 3 food)
    monkeypatch.setattr(RU2, "today", lambda m, st, day: [{"g": f"v:{node}", "k": "eel", "dir": "down", "n": 9.0}])
    out = []
    from cybertron2.engine.features.wild import api as WS
    WS.river(Here(w, who), lambda about, text, sal, *a, **k: out.append((text, k)))
    full = [(t, k) for t, k in out if "crammed full" in t]
    assert full and full[0][1].get("only") == [who]
