"""Stage 3: a cat in the store cuts mice more than rats (the wild's vermin rule _stops). Split from the stores' stage 3 test of
vermin taking by where the grain lies (DA-25 item 5a): that half is the stores' exposure, this half the wild's own rule."""
from cybertron2.engine.features.wild import vermin as WVE


def test_a_cat_cuts_mice_more_than_rats():
    class _W:
        s = {"buildings": {"b": {"stock": "x", "fittings": {}}}, "containers": {"x": {"goods": {"cat": 1}}}, "wild": {}}
    assert WVE._stops(_W, "b", "voles and mice") < WVE._stops(_W, "b", "rats")
