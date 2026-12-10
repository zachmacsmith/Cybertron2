"""A road's record, its fields declared once and checked when the world seeds (DA-24 rule C, the roads carve)."""
from __future__ import annotations

import copy

import pytest

from cybertron2.engine.features.roads import api as RD
from cybertron2.engine.world import World, load_spec
from cybertron2.engine import bundles as BN
from cybertron2.engine.features.roads import signs as _ROSIGNS   # its own module: not an interface name (DA-25 R5)
from cybertron2.engine.features.roads import state as _ROSTATE   # its own module: not an interface name (DA-25 R5)

SPEC = "tests/fixtures/world0b_sonnet55.yaml"


def test_every_seeded_road_has_its_declared_fields_and_a_bad_one_is_refused():
    w = World(load_spec(SPEC))
    assert w.s["roads"]
    for rid, r in w.s["roads"].items():
        _ROSTATE.check(rid, r)
        assert set(_ROSTATE.FIELDS) <= set(r)
    rid, r = next(iter(w.s["roads"].items()))
    with pytest.raises(ValueError, match=f"road '{rid}': field 'days'"):
        _ROSTATE.check(rid, {**r, "days": "two"})
    with pytest.raises(ValueError, match=f"road '{rid}': field 'ends'"):
        _ROSTATE.check(rid, {k: v for k, v in r.items() if k != "ends"})
    with pytest.raises(ValueError, match="stretches for"):
        _ROSTATE.check(rid, {**r, "stretches": r["stretches"] + [copy.deepcopy(r["stretches"][0])]})



def test_tracks_on_a_marsh_stretch_are_sunk_deep_in_the_mud():
    """Roads' rule E.4 (DA-24, the roads carve): tracks a party left on a marsh stretch read as sunk deep in the mud; on firm ground
    as before."""
    w = World(load_spec(SPEC))
    rid = next(iter(w.s["roads"]))
    tr = {"road": rid, "pos": 1, "day": w.d, "kind": "tracks", "n": 2, "toward": "the next place", "by": []}
    seen = {}
    for terrain in ("marsh", "farmland"):
        w.s["roads"][rid]["stretches"][0]["terrain"] = terrain
        x = _ROSIGNS.trace_context(w, tr)
        x.snow, x.heavy, x.snowed_over = False, False, False
        seen[terrain] = [r["text"](x) for _, r in BN.true_rows(_ROSIGNS.TRACE, x) if r.get("knows") is None]
    assert any("sunk deep in the mud" in t for t in seen["marsh"])
    assert any("tracks going toward" in t for t in seen["farmland"]) and not any("mud" in t for t in seen["farmland"])
