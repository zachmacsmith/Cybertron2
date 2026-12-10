"""The leftover fixes' test of the roads' own pick-up (a road pick-up counts a carried infant). Moved from tests/test_cybertron2_leftover_fixes.py (DA-25 item 5a): it reads the roads' underscore rules."""

import contextlib
import io
import pytest
from cybertron2.engine import day as DY
from cybertron2.engine import things as TH
from cybertron2.engine.features.roads import roads as RD
from cybertron2.engine.features.life import life as LFM   # life's own module: its load reads its carried_weight
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.owners import people as PE
from cybertron2.engine.features.herding import api as HG


@pytest.fixture()
def eel():
    with contextlib.redirect_stdout(io.StringIO()):
        w = World(load_spec("cybertron2/specs/nutrition/eelmouth.yaml"))
    w.s["today"] = DY.blank_today()
    return w


def test_a_road_pick_up_counts_a_carried_infant(eel, monkeypatch):
    road = sorted(eel.s["roads"])[0]
    n = next(n for n, a in sorted(eel.s["people"].items()) if a.get("sex") == "f" and a.get("alive"))
    eel.s["containers"][eel.hands(n)]["goods"] = {}
    PE.placed(eel.s, n, road)                                              # on the road, where the thing lies
    eel.s["containers"]["thing:test"] = {"kind": TH.KINDS[0], "node": road, "stretch": 1, "goods": {"timber": 50.0}, "wear": {}}
    e = {"thing": "thing:test", "road": road}
    cap = HG.capacity(eel, n, eel.s["roads"][road].get("track", False))
    monkeypatch.setattr(LFM, "carried_weight", lambda w, name: cap if name == n else 0.0)  # an infant that fills her carrying (life's load reads it)
    assert RD._ch_take(eel, eel.s["today"], n, e, {}) == "You could carry nothing more."
    monkeypatch.setattr(LFM, "carried_weight", lambda w, name: 0.0)
    assert RD._ch_take(eel, eel.s["today"], n, e, {}).startswith("You took")
