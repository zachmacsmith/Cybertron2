"""The packages' declared parts (QA-67): a keyed slot's records are checked for shape at load and for the arguments each part
takes once the engine is imported."""
import pytest

from cybertron2.engine import packages as PKG


def test_the_installed_packages_parts_take_the_arguments_the_core_passes():
    PKG.check()


def test_a_record_with_an_unknown_or_missing_part_or_a_key_twice_is_refused():
    parts = PKG.RECORDS["renewal"]
    with pytest.raises(ValueError, match="missing"):
        PKG._shape("renewal", parts, [("x", {"context": "m:f"})])
    with pytest.raises(ValueError, match="unknown"):
        PKG._shape("renewal", parts, [("x", {"rule": "m:f", "later": "m:g"})])
    with pytest.raises(ValueError, match="twice"):
        PKG._shape("renewal", parts, [("x", {"rule": "m:f"}), ("x", {"rule": "m:g"})])


def _fake(tmp_path, monkeypatch, src):
    (tmp_path / "fake_package_code.py").write_text(src)
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.setattr(PKG, "_DEFS", {})


def test_a_part_that_does_not_take_its_declared_arguments_is_refused_with_no_import(tmp_path, monkeypatch):
    import sys
    _fake(tmp_path, monkeypatch, "raise RuntimeError('imported')\ndef rule(p, res):\n    return 0.0\n")
    pk = PKG.Package(name="fake", renewal=(("fake", {"rule": "fake_package_code:rule"}),))
    with pytest.raises(TypeError, match="does not take 3 arguments"):
        PKG._check((pk,))
    assert "fake_package_code" not in sys.modules


def test_a_renewal_rule_record_gives_its_rule_context_and_after():
    from cybertron2.engine import renewal as RN
    assert {"shallows", "willow"} <= set(RN.NIGHTLY)
    assert set(RN.CONTEXT) == {"shallows", "willow"} and set(RN.AFTER) == {"willow"}


def test_a_monument_record_names_a_monument_row_and_is_found_by_its_kind():
    from cybertron2.engine.data import MONUMENTS
    for kind, _ in PKG.slot("monuments"):
        assert kind in MONUMENTS
    assert set(PKG.keyed("monuments", "weir")) == {"site", "upgrade", "repair", "sound", "broke_signs"}
    assert PKG.keyed("monuments", None) == {} and PKG.keyed("monuments", "no such kind") == {}


def test_a_hook_point_is_declared_and_its_callables_come_in_load_order():
    assert [f.__name__ for f in PKG.hook("work.lead")] == ["lead"]
    with pytest.raises(KeyError):
        PKG.hook("work.no_such_point")


def test_a_hook_point_that_does_not_take_its_declared_arguments_or_is_not_a_function_is_refused(tmp_path, monkeypatch):
    _fake(tmp_path, monkeypatch, "def meet(here):\n    return None\nlater = meet\ndef any_(*xs):\n    return None\n")
    with pytest.raises(TypeError, match="work.meet"):
        PKG._check((PKG.Package(name="fake", work={"meet": "fake_package_code:meet"}),))
    with pytest.raises(TypeError, match="not a function"):
        PKG._check((PKG.Package(name="fake", work={"meet": "fake_package_code:later"}),))
    PKG._check((PKG.Package(name="fake", work={"meet": ("fake_package_code:any_",)}),))


def test_a_package_gives_its_own_fields_to_a_building_made_and_never_the_cores():
    from cybertron2.engine.features.building import state as BD
    from cybertron2.engine.features.wild import layer as WL
    assert WL.made({"crew": ["Ada", "Bo"], "gap": "shut", "name": "x"}) == {"crew": ["Ada", "Bo"], "gap": "shut"}
    s = {"buildings": {"b1": {"name": "a weir"}}}
    BD.given(s, "b1", {"gap": "open"})
    assert s["buildings"]["b1"] == {"name": "a weir", "gap": "open"}
    with pytest.raises(ValueError, match="core's fields"):
        BD.given(s, "b1", {"name": "taken"})


def test_a_registry_entry_is_checked_at_load_for_its_key_and_what_it_names(tmp_path, monkeypatch):
    _fake(tmp_path, monkeypatch, "TABLE = {}\ndef when(here, v):\n    return True\nclass View:\n    def __init__(self, here, w):\n"
                                 "        pass\ndef reads(what):\n    return False\n")
    PKG._check((PKG.Package(name="fake", when=(("flow", "fake_package_code:when"),), here=(("v", "fake_package_code:View"),),
                            rows=(("ITEMS", "add", "fake_package_code:TABLE"),)),))
    with pytest.raises(ValueError, match="twice"):
        PKG._check((PKG.Package(name="fake", when=(("flow", "fake_package_code:when"), ("flow", "fake_package_code:when"))),))
    with pytest.raises(TypeError, match="who"):
        PKG._check((PKG.Package(name="fake", who=(("gap", "fake_package_code:when"),)),))
    with pytest.raises(TypeError, match="not a class"):
        PKG._check((PKG.Package(name="fake", here=(("v", "fake_package_code:when"),)),))
    with pytest.raises(TypeError, match="not defined"):
        PKG._check((PKG.Package(name="fake", rows=(("ITEMS", "add", "fake_package_code:NOTHING"),)),))
    with pytest.raises(TypeError, match="build"):
        PKG._check((PKG.Package(name="fake", builds=("fake_package_code",)),))


def test_rows_added_after_a_row_go_in_right_after_it_and_a_missing_row_is_refused():
    from cybertron2.engine import data as D
    t = D._joined({"a": {}, "b": {}, "c": {}}, ("add", {"x": {"n": 1}, "b": {"n": 2}}, "a"))
    assert list(t) == ["a", "x", "b", "c"] and t["b"] == {}                  # a row already there is kept
    with pytest.raises(KeyError, match="no such row"):
        D._joined({"a": {}}, ("add", {"x": {}}, "z"))
    assert list(D.TECHNIQUES).index("fell") == list(D.TECHNIQUES).index("hunt") + 1   # the woods' rows at their old places
    assert list(D.TECHNIQUES).index("cut") == list(D.TECHNIQUES).index("clear") + 1
    assert list(D.RESOURCES)[list(D.RESOURCES).index("game") + 1:][:3] == ["wood", "young", "dead"]


def test_a_rows_entry_places_only_rows_added_and_names_its_place_as_after(tmp_path, monkeypatch):
    _fake(tmp_path, monkeypatch, "ROWS = {}\n")
    for bad in (("RESOURCES", "fields", "fake_package_code:ROWS", ("after", "game")),
                ("RESOURCES", "add", "fake_package_code:ROWS", ("before", "game")),
                ("RESOURCES", "add", "fake_package_code:ROWS", "early")):
        with pytest.raises(TypeError, match="the fourth part"):
            PKG._check((PKG.Package(name="fake", rows=(bad,)),))
    PKG._check((PKG.Package(name="fake", rows=(("RESOURCES", "add", "fake_package_code:ROWS", ("after", "game")),)),))
