"""Tests from tests/test_cybertron2_buildings.py that reach inside building (its own modules, tables or underscore rules), moved into its folder by function with the helpers they need (DA-25 item 5a)."""

from cybertron2.engine import day as DY
from cybertron2.engine import verbs as V
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.world import World, load_spec


SPEC = "cybertron2/specs/combe.yaml"


def world(spec=None, **give):
    w = World(spec or load_spec(SPEC))
    w.s["today"] = DY.blank_today()
    stuff = {"timber": 4000, "stone": 20000, "straw": 1000, "withies": 1000, "copper": 30, "crude tool": 2, **give}   # in the
    # handling units (D2-288, W-97): a timber room's 160 timber, a stone one's 1,600 stone
    for n in ("Ivo", "Margery"):
        for item, q in stuff.items():
            w.apply("create", "combe", dst=w.hands(n), item=item, qty=q, why="test")
    for t in ("medium room", "hall", "water wheel"):
        w.apply("learn", "combe", person="Ivo", tech=t, level="known", source="test")
    w.apply("learn", "combe", person="Ivo", tech="hearth", level="known", source="test")   # a mason's craft: Ivo is a mason
    w.apply("learn", "combe", person="Ivo", tech="wall", level="known", source="test")     # and walls: he builds in stone (D4-97)
    for t in list(w.s["know"]["Ivo"]):
        w.s["know"]["Ivo"][t]["skill"] = 1.0
    return w


def do(w, n, **a):
    return V.do(Here(w, n), Mind(w, n), a)


def test_a_painted_line_on_wattle_fades_with_a_break_in_levels_as_without(monkeypatch):
    """building_lines.md: one painted line on a wattle building fades with each break; with shelter in levels a lost level is the
    break (DA-24 item 4, E.4: it faded only without levels)."""
    from cybertron2.engine.features.building import api as BA, night as BN
    w = world()
    bid = next(b for b, x in w.s["buildings"].items() if x["name"] == "Hobb House")
    w.s["buildings"][bid]["structure"] = "wattle"
    assert do(w, "Margery", do="write", at="Hobb House", text="Margery's house").startswith("You painted over the door of Hobb House")
    w.s["buildings"][bid]["level"] = 5
    monkeypatch.setattr(BN, "wear", lambda w_, b_, x_, p_: b_ == bid)          # tonight's weather takes a level from it alone
    rec = {"breaks": []}
    BA.breaks(w, rec, True)
    b = w.s["buildings"][bid]
    assert rec["breaks"] == [bid] and not [ln for ln in b["lines"] if ln.get("how") == "paint"]
    assert "have faded away with the damp" in b["changes"][-1]["text"]
