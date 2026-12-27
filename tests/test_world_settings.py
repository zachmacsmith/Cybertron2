"""Every setting the engine reads from a world's file is on the list, with what a world loses without it (DR-6, WR-6)."""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import world_settings as W  # noqa: E402


def test_every_setting_the_engine_reads_is_on_the_list():
    assert W.check() == []


def test_a_feature_says_what_is_lost_without_it():
    L = W.listed()
    assert all(r.get("does") and r.get("without") for part in ("feature", "packs") for r in L[part].values())


def test_a_read_is_found_under_any_name_the_file_is_given():
    code = """
def a(w):
    return w.spec.get("one", 3)
def b(w):
    sp = getattr(w, "spec", None) or {}
    return "two" in sp and sp["three"]
def c(spec):
    return spec.get(
        "four")
def d(here):
    return here.setting("five")
def e(row):
    return row.get("not a setting")
"""
    assert {r[0] for r in W.reads(code, "x")} == {"one", "two", "three", "four", "five"}
    assert ("one", "get", "3", "x:3") in W.reads(code, "x")


def test_what_a_world_has_counts_the_defaults():
    L = W.listed()
    bare = W.has({}, L)
    assert bare["pack farming"] and bare["lore"] and not bare["climate"] and not bare["pack wild"]
    full = W.has({"packs": ["wild"], "packs_off": ["farming"], "climate": {"era": "warm"}, "children": {"on": False}, "lore": False, "evening": "plan"}, L)
    assert full["climate"] and full["shelter_levels"] and full["evening"] and not (full["pack farming"] or full["children"] or full["lore"])
    assert not W.has({"evening": True}, L)["evening"]


def test_a_variant_has_what_its_base_has_and_an_unknown_name_shows():
    ws = W.worlds()
    assert len(ws) > 40 and all("nodes" in w for w in ws.values())
    said = "\n".join(W.table({"a/b/fam/x.yaml": {"nodes": {}, "climat": 1, "tags": True}}, W.listed(), lambda p: p.split("/")[2]))
    assert "`climat` (1)" in said and "`tags` (1)" in said and "| climate | 0 of 1 | none |" in said
