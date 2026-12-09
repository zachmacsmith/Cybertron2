"""A road's record, its fields declared once and checked when the world seeds (DA-24 rule C, the roads carve)."""
from __future__ import annotations

import copy

import pytest

from cybertron2.engine.features.roads import api as RD
from cybertron2.engine.world import World, load_spec

SPEC = "tests/fixtures/world0b_sonnet55.yaml"


def test_every_seeded_road_has_its_declared_fields_and_a_bad_one_is_refused():
    w = World(load_spec(SPEC))
    assert w.s["roads"]
    for rid, r in w.s["roads"].items():
        RD.check(rid, r)
        assert set(RD.FIELDS) <= set(r)
    rid, r = next(iter(w.s["roads"].items()))
    with pytest.raises(ValueError, match=f"road '{rid}': field 'days'"):
        RD.check(rid, {**r, "days": "two"})
    with pytest.raises(ValueError, match=f"road '{rid}': field 'ends'"):
        RD.check(rid, {k: v for k, v in r.items() if k != "ends"})
    with pytest.raises(ValueError, match="stretches for"):
        RD.check(rid, {**r, "stretches": r["stretches"] + [copy.deepcopy(r["stretches"][0])]})

