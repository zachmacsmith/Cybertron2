"""Package A's test of the roads' tracks (tracks are plain in snow and a hunter counts them), moved into the roads' folder: it reads the roads' TRACE row and trace_context, which no engine code outside the roads uses (DA-25 R5)."""

import copy
from cybertron2.engine import day as DY
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.features.roads import api as RD
from cybertron2.engine import bundles as BN
from cybertron2.engine.features.roads import signs as _ROSIGNS   # its own module: not an interface name (DA-25 R5)


SPEC = load_spec("cybertron2/specs/valley_s5.yaml")


def world(**patch):
    s = copy.deepcopy(SPEC)
    s.update(patch)
    w = World(s)
    w.s["today"] = DY.blank_today()
    return w


def test_tracks_are_plain_in_snow_and_a_hunter_counts_them():
    w = world(weather={1: "snow", 2: "clear", 3: "clear"}, cold_days=[1, 2, 3])
    w.cold_days = {0, 1, 2}
    w.s["day"] = 2
    tr = {"road": next(iter(w.s["roads"])), "pos": 1, "day": 1, "kind": "tracks", "n": 3, "toward": "Ashwood", "by": []}
    x = _ROSIGNS.trace_context(w, tr)
    texts = {r.get("knows"): r["text"](x) for _, r in BN.true_rows(_ROSIGNS.TRACE, x)}
    assert "plain in the snow" in texts[None] and "three people" in texts["hunt"]
    assert "three" not in " ".join(BN.roll(_ROSIGNS.TRACE, x, w.rng("t"), know=set()))
