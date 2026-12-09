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


def test_a_part_that_does_not_take_its_declared_arguments_is_refused(monkeypatch):
    monkeypatch.setitem(PKG._REFS, "fake:rule", lambda p, res: 0.0)
    monkeypatch.setattr(PKG, "slot", lambda name: [("fake", {"rule": "fake:rule"})] if name == "renewal" else [])
    with pytest.raises(TypeError, match="does not take 3 arguments"):
        PKG.check()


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


def test_a_hook_point_that_does_not_take_its_declared_arguments_is_refused(monkeypatch):
    monkeypatch.setitem(PKG._REFS, "fake:meet", lambda here: None)
    monkeypatch.setattr(PKG, "_paths", lambda name, point: ["fake:meet"] if (name, point) == ("work", "meet") else [])
    monkeypatch.setattr(PKG, "RECORDS", {})
    with pytest.raises(TypeError, match="work.meet"):
        PKG.check()
