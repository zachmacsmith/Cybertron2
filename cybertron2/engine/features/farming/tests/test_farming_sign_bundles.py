"""Field work heard beyond the field, its crop set with farming's own records (DA-25 R5)."""

from cybertron2.engine import day as DY
from cybertron2.engine import perceive as PC
from cybertron2.engine.features.farming import state as FMS
from cybertron2.engine.here import Here
from cybertron2.engine.world import World, load_spec


VALLEY = "cybertron2/specs/valley_s5.yaml"


def _world(weather="clear", spec=VALLEY, cold=False):
    s = load_spec(spec)
    s["weather"] = {d: weather for d in range(1, 8)}
    if cold:
        s["cold_days"] = list(range(0, 8))
    w = World(s)
    w.s["today"] = DY.blank_today()
    return w


def _at(w, name, parcels):
    w.s["today"]["worked"][name] = list(parcels)
    w.s["today"].setdefault("route", {})[name] = list(parcels)


def _p(w, name, f):
    if f.get("only") is not None and name not in f["only"]:
        return 0.0
    return PC.chance_of(w, name, f)


def _one(F, word):
    return next(f for f in F if word in f["text"])


# ---- 10. ploughing and reaping; 11. quarrying
def test_ploughing_reaping_and_picks_are_heard_beyond_the_field():
    w = _world(cold=True)
    w.event("millbrook", "work", "Edric was ploughing", actor="Edric", about=["parcel:long_field"], tech="plough")
    F = [f for f in PC.facts(Here(w, "Odo")) if "plough" in f["text"]]
    creak = _one(F, "creak of the plough")
    assert "frozen clods" in creak["text"]
    _at(w, "Hamo", ["mb_pasture"])                                                  # two steps off
    assert 0 < _p(w, "Hamo", creak) < 0.5
    c = _world()
    FMS.field(c.s, "long_field")["crop"] = {"kind": "barley", "crop": "grain", "area": 2, "area_left": 2, "ripe_day": 0, "sown": -10,
                                             "seed": 1, "left": 10, "broken": 2}
    c.event("millbrook", "work", "Edric was reaping", actor="Edric", about=["parcel:long_field"], tech="reap")
    assert any("swish of sickles" in f["text"] for f in PC.facts(Here(c, "Odo")))
    q = _world(spec="cybertron2/specs/valley_s5.yaml")
    q.event("coppergate", "work", "Osric was quarrying", actor="Osric", about=["parcel:cg_quarry"], tech="quarry")
    assert any("ring of picks on stone" in f["text"] for f in PC.facts(Here(q, "Rohese")))
