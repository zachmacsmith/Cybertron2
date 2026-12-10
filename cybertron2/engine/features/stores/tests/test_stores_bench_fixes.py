"""The vermin's illness at the worlds' rat densities, the rat term asked of the stores' own module (DA-25 R5: ILLNESS is no engine code's)."""

import contextlib
import io
import pytest
from cybertron2.engine import day as DY
from cybertron2.engine.world import World, load_spec


@pytest.fixture()
def eel():
    with contextlib.redirect_stdout(io.StringIO()):
        w = World(load_spec("cybertron2/specs/nutrition/eelmouth.yaml"))
    w.s["today"] = DY.blank_today()
    return w


def test_vermins_illness_follows_the_rats_at_the_worlds_densities(eel):
    """D5-15 (Q-108): the rat term no longer saturates below every world's own density: at a home's rats (about 300 a km2) a store's
    usual exposure gives well under x2, and more rats give more."""
    from cybertron2.engine.features.stores import api as SR, stores as SRS
    assert SRS.ILLNESS["rats"] >= 1000
    f = SR.illness(eel, "Peter")
    assert 1.0 < f < 1.9, f
