"""The heap senses' test that a fitting begun shows on its building, moved into building's folder: it reads building's space_words, which no engine code outside building uses (DA-25 R5)."""

from cybertron2.engine import day as DY
from cybertron2.engine.features.building import api as BL
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.features.building import buildings as _BUBUILDINGS   # its own module: not an interface name (DA-25 R5)


SPEC = "cybertron2/specs/wenbridge.yaml"


def _w():
    w = World(load_spec(SPEC))
    w.s["today"] = DY.blank_today()
    return w


def test_a_fitting_begun_shows_on_its_building():
    w = _w()
    b = w.s["buildings"]["mill_house"]
    assert "a water wheel and leat begun, its materials in (about 150 units of work left)" in _BUBUILDINGS.space_words(b, w.goods(b["stock"]))
