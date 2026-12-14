"""Every household and its people known to all from the start (D5-32; engine/households_known.py)."""
import copy
import os

import yaml

from cybertron2.engine import memory as MEM
from cybertron2.engine.world import World

HERE = os.path.dirname(os.path.abspath(__file__))
SPECS = os.path.join(HERE, "..", "cybertron2", "specs")
_ND = yaml.safe_load(open(os.path.join(SPECS, "bicultural", "narrowdale.yaml")))
PEOPLES = {"Ashfolk": ["Smith", "Hayward", "Miller"], "Reedfolk": ["Forester", "Fisher", "Farmer"]}


def _nd(**extra):
    s = copy.deepcopy(_ND)
    s.update(extra)
    return World(s)


def _lines(w, name):
    return [x["text"] for x in MEM.kept(w, name)["lines"] if x.get("tag") == "households"]


def test_everyone_known_with_their_people():
    w = _nd(peoples=PEOPLES)
    kin = w.s["mind"]["Ralph"]["kin"]
    assert set(kin) == set(w.s["people"]) - {"Ralph"}                        # every founder, Millbridge's too (D5-17: the village)
    assert kin["Henry"]["rel"] == "of the Farmer household, of the Reedfolk"
    assert kin["Gilbert"]["rel"] == "of the Forester household, of the Reedfolk"
    assert kin["Edith"]["rel"] == "your wife"                               # kin kept as kin
    got = _lines(w, "Ralph")
    assert got[0].startswith("Of the Ashfolk, your own people:") and "the Millers at Millbridge" in got[0]
    assert got[1].startswith("Of the Reedfolk:") and "the Farmers at Millbridge" in got[1]
    assert _lines(w, "Henry")[0].startswith("Of the Reedfolk, your own people:")
    assert all(x["fixed"] for x in MEM.kept(w, "Ralph")["lines"] if x.get("tag") == "households")


def test_one_people_world_and_heads_only_and_off():
    w = _nd()                                                               # no peoples named: one line, every household
    assert _lines(w, "Ralph") == [_lines(w, "Ralph")[0]] and _lines(w, "Ralph")[0].startswith("The households of this land")
    assert w.s["mind"]["Ralph"]["kin"]["Henry"]["rel"] == "of the Farmer household"
    w = _nd(peoples=PEOPLES, households_known={"people": "heads"})
    kin = w.s["mind"]["Ralph"]["kin"]
    assert "Henry" in kin and "Margery" in kin and "Wat" not in kin         # heads and their partners beyond one's village
    w = _nd(peoples=PEOPLES, households_known=False)
    assert _lines(w, "Ralph") == [] and "Henry" not in w.s["mind"]["Ralph"]["kin"]


def test_unexplored_homes_known():
    s = copy.deepcopy(_ND)
    s["peoples"] = PEOPLES
    s["nodes"]["Millbridge"]["unexplored"] = True
    for a in s["agents"].values():
        a["places"] = [p for p in a.get("places") or [] if p != "Millbridge"]
    w = World(s)
    assert "Millbridge" in w.s["mind"]["Ralph"]["places"]


def test_a_child_inherits_what_its_mother_knew():
    w = _nd(peoples=PEOPLES)
    place = w.place_of(("person", "Edith"))
    child = w.apply("born", place, mother="Edith", father="Ralph")
    assert _lines(w, child) == _lines(w, "Edith")
    assert w.s["mind"][child]["kin"]["Henry"]["rel"] == "of the Farmer household, of the Reedfolk"
