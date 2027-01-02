"""A dry batch left on the rack when the store is full, its room asked of building's own module (DA-25 R5: room_for is no engine code's)."""

import copy
from cybertron2.engine import day as DY
from cybertron2.engine import night as N, prompt as PR, verbs as V
from cybertron2.engine.features.processing import api as PROC
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.features.wild.tests.test_cybertron2_wild import build, generated  # noqa: F401


SPEC = load_spec("cybertron2/specs/valley_s5.yaml")


def world(**patch):
    s = copy.deepcopy(SPEC)
    s.update(patch)
    w = World(s)
    w.s["today"] = DY.blank_today()
    return w


def do(w, who, **a):
    return V.do(Here(w, who), Mind(w, who), a).text


def hand(w, who, **goods):
    w.s["containers"][w.hands(who)]["goods"].update({k.replace("_", " "): float(v) for k, v in goods.items()})


def store(w, bid):
    return w.s["containers"][w.s["buildings"][bid]["stock"]]["goods"]


def racks(w):
    """The lots on the racks (u4, W-99: a lot record in place of the rack)."""
    return PROC.lots(w.s["containers"])


def night(w):
    rec = N.night(w)
    w.s["day"] += 1
    w.s["today"] = DY.blank_today()
    return rec


def test_a_dry_batch_stays_on_the_rack_until_taken_and_a_full_store_leaves_the_rest_on_it():
    w = world()
    hand(w, "Odo", meat=8)
    do(w, "Odo", do="make", what="dry meat")
    (cid, c), = racks(w).items()
    from cybertron2.engine.features.building import buildings as BL
    b = w.s["buildings"]["reed_house"]
    b["fittings"].pop("bins")
    for who in w.living():                                                     # fed from their own hands, the store left alone
        if w.household_of(who) == "Reed":
            hand(w, who, bread=20)
    store(w, "reed_house").update({"bread": 0.0, "grain": 0.0, "timber": 0.0})
    wood = w.apply("new_thing", "millbrook", node="millbrook", parcel=b["parcel"], kind="pile", by="Odo", door="reed_house")
    w.apply("create", "millbrook", dst=wood, item="timber", qty=10.0)          # the fire burns its woodpile at the door
    night(w)
    assert w.s["containers"][cid]["goods"].get("dried meat", 0) > 3.8          # on the rack (u4 Departure 6)
    kn = PR.house_known(Here(w, "Odo"), "reed_house")
    assert any("on the rack by the hearth: 3.9 kg of dried meat, done last night, waiting to be taken down" in x for x in kn), kn
    store(w, "reed_house")["stone"] = round(BL.room_for(b, store(w, "reed_house"), "stone") - 1e-3, 3)   # its floor full
    r = do(w, "Odo", do="take", item="dried meat", **{"from": "Reed House"})   # known without a roll: taken from the rack
    assert "dried meat" in r and not r.startswith("Refused"), r
