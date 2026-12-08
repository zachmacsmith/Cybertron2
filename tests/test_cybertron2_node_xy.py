"""Node positions reach the world's state (W4-1; spec/core/world_schema.md version 16): a generated world's node `xy` is copied into
s["nodes"], so a road's heading ('to the south') can be told to people; a hand-made world without positions has none and no heading."""
import copy
import math

from cybertron2.engine.here import Here
from cybertron2.engine.world import World, load_spec

RUNS = load_spec("cybertron2/specs/water/runs.yaml")                           # generated: every node has xy
COMBE = load_spec("cybertron2/specs/combe.yaml")                               # hand-made: no node has xy


def test_a_generated_worlds_node_positions_are_carried_into_state():
    w = World(copy.deepcopy(RUNS))
    for nid, n in RUNS["nodes"].items():
        assert w.s["nodes"][nid]["xy"] == [float(v) for v in n["xy"]], nid


def test_a_road_between_two_placed_nodes_has_a_heading_from_their_positions():
    w = World(copy.deepcopy(RUNS))
    who = next(k for k, v in w.s["people"].items() if v.get("at"))
    here = Here(w, who)
    roads = [r for r in w.s["roads"].values() if here.node in (r["a"], r["b"])]
    assert roads, here.node
    for r in roads:
        other = r["b"] if r["a"] == here.node else r["a"]
        (ax, ay), (bx, by) = RUNS["nodes"][here.node]["xy"], RUNS["nodes"][other]["xy"]
        ang = math.degrees(math.atan2(bx - ax, by - ay)) % 360                  # from the file, y north
        want = ["north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west"][round(ang / 45) % 8]
        assert here._heading(other) == f"to the {want}", (here.node, other)


def test_a_hand_made_world_without_positions_has_no_xy_and_no_heading():
    w = World(copy.deepcopy(COMBE))
    assert not any("xy" in n for n in w.s["nodes"].values())
    who = next(k for k, v in w.s["people"].items() if v.get("at"))
    here = Here(w, who)
    r = next(r for r in w.s["roads"].values() if here.node in (r["a"], r["b"]))
    assert here._heading(r["b"] if r["a"] == here.node else r["a"]) == ""
