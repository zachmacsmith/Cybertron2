"""Stage 2's test of a kill on several of one's own (it needs its target), moved into herding's folder: it calls herding's apart and part, which no engine code outside herding uses (DA-25 R5)."""

from cybertron2.engine import day as DY
from cybertron2.engine import verbs as V
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.features.herding import api as HO
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.owners import people as PE
from cybertron2.engine.features.herding import api as HG
from cybertron2.engine.features.wild.tests.test_cybertron2_water5_river import adults, do, fresh, morning, pulse, river, water   # noqa: F401
from cybertron2.engine.features.herding import state as _HESTATE   # its own module: not an interface name (DA-25 R5)


def test_a_kill_on_several_of_ones_own_needs_its_target():
    """D2-304: slaughtering from a herd when several of one's own stand there is refused, naming them."""
    w = World(load_spec("cybertron2/specs/valley_s5.yaml"))
    w.s["today"] = DY.blank_today()
    hid, h = next((k, x) for k, x in sorted(w.s["herds"].items()) if HG.head(x) > 1)
    holder = next(c["claimant"] for c in w.s["claims"].values() if tuple(c["thing"]) == ("herd", hid))
    who = next(m for m in w.s["institutions"][holder]["members"] if w.s["people"][m]["stage"] == "adult") \
        if holder in w.s["institutions"] else holder
    new = _HESTATE.apart(w, h["node"], hid, h["parcel"])
    _HESTATE.part(w, h["node"], hid, new, {"cows": 1}, 0.0)                            # a cow driven apart, on the same parcel
    w.apply("claim", h["node"], thing=("herd", new), claimant=holder, rights="all", grounds="seeded")
    PE.placed(w.s, who, h["node"])
    r = V.do(Here(w, who), Mind(w, who), {"do": "work", "what": "slaughter", "at": w.s["parcels"][h["parcel"]]["name"]}).text
    assert r.startswith("Refused") and ("more than one herd" in r or "say which" in r), r   # unnamed: refused, listing them (D2-304)
