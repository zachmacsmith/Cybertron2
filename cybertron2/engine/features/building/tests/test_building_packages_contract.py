"""The package contract's test that a package gives its own fields to a building made and never the core's, moved into building's folder: it calls building's given, which no engine code outside building uses (DA-25 R5)."""

import pytest
from cybertron2.engine.features.wild import api as WMI
from cybertron2.engine.features.building import state as _BUSTATE   # its own module: not an interface name (DA-25 R5)


def test_a_package_gives_its_own_fields_to_a_building_made_and_never_the_cores():
    from cybertron2.engine.features.building import api as BD
    assert WMI.made({"crew": ["Ada", "Bo"], "gap": "shut", "name": "x"}) == {"crew": ["Ada", "Bo"], "gap": "shut"}
    s = {"buildings": {"b1": {"name": "a weir"}}}
    _BUSTATE.given(s, "b1", {"gap": "open"})
    assert s["buildings"]["b1"] == {"name": "a weir", "gap": "open"}
    with pytest.raises(ValueError, match="core's fields"):
        _BUSTATE.given(s, "b1", {"name": "taken"})
