"""One layer a stage (DV-7, DV-10; design 07 A4b; cybertron2/landgen/layers.py): a build started at any stage from the layers before
it makes the world a whole build makes; a layer edited is what the stages after it read; the layers are written into a built world
and read back checked."""
import copy
import io
import json

import numpy as np
import pytest
import yaml

from cybertron2 import world_format as WF
from cybertron2.landgen import layers as LY, write as W
from tests.test_cybertron2_landgen import spec


def _through_files(layer):
    """A layer as world_format writes it and reads it back: JSON and npz."""
    doc, arrays = LY.to_files(layer)
    buf = io.BytesIO()
    np.savez_compressed(buf, **arrays)
    buf.seek(0)
    with np.load(buf, allow_pickle=False) as z:
        return LY.from_files(LY.load(LY.dump(doc)), {k: z[k] for k in z.files})


@pytest.fixture(scope="module")
def whole():
    s = spec(households=[2, 2])
    w, c, r = W.generate(copy.deepcopy(s), people=True)
    return s, w, c, r, {k: _through_files(v) for k, v in r["_layers"].items()}


def _report(r):
    return {k: v for k, v in r.items() if not k.startswith("_")}


@pytest.mark.parametrize("start", LY.STAGES[1:])
def test_a_build_from_any_stage_makes_the_world_a_whole_build_makes(whole, start):
    s, w0, c0, r0, layers = whole
    before = {k: layers[k] for k in LY.STAGES[: LY.STAGES.index(start)]}         # only the layers before it
    w, c, r = W.generate(copy.deepcopy(s), people=True, start=start, before=before)
    assert WF.sha(w) == WF.sha(w0)
    assert WF.land_hashes(c) == WF.land_hashes(c0)
    assert WF.sha(_report(r)) == WF.sha(_report(r0))
    assert sorted(r["_layers"]) == sorted(r0["_layers"])


def test_every_stage_leaves_a_layer_and_the_world_is_the_world_layers_applied(whole):
    s, w0, c0, r0, layers = whole
    assert list(r0["_layers"]) == list(LY.STAGES)
    world = {}
    for name in LY.STAGES[2:]:
        world = LY.apply(world, layers[name])
    world.pop("_society", None)                                                    # finish: the generator's working part
    assert WF.sha(world) == WF.sha(w0)


def test_an_edited_layer_is_what_the_stages_after_it_read(whole):
    s, w0, c0, r0, layers = whole
    places = copy.deepcopy(layers["places"])
    key = next(iter(places["carry"]["nodes"]))
    places["carry"]["nodes"][key]["name"] = "Edited"
    w, _, r = W.generate(copy.deepcopy(s), people=True, start="holdings", before={**layers, "places": places})
    assert w["nodes"][key]["name"] == "Edited" and w0["nodes"][key]["name"] != "Edited"


def test_a_build_from_a_stage_without_the_layers_before_it_is_refused(whole):
    s, *_ = whole
    with pytest.raises(ValueError, match="needs the layers"):
        W.generate(copy.deepcopy(s), people=True, start="people", before={"land": {}})


def test_the_layers_are_written_into_a_built_world_and_read_back_checked(whole, tmp_path):
    s, w0, c0, r0, layers = whole
    wid, d = WF.write(s, w0, c0, {**r0, "_layers": layers}, root=tmp_path)
    m = json.loads((d / "manifest.json").read_text())
    assert sorted(m["stages"]) == sorted(LY.STAGES) and (d / "stages" / "land.npz").exists()
    back = WF.read_stages(d, upto="minds")
    assert list(back) == list(LY.STAGES[:-1])
    w, _, _ = W.generate(copy.deepcopy(s), people=True, start="minds", before=back)
    assert WF.sha(w) == WF.sha(w0)
    doc = json.loads((d / "stages" / "holdings.json").read_text())              # a layer changed in the store: refused
    doc["set"]["roads"] = []
    (d / "stages" / "holdings.json").write_text(json.dumps(doc))
    with pytest.raises(ValueError, match="holdings layer is not as built"):
        WF.read_stages(d, upto="people")


def test_the_command_line_builds_from_a_stage_of_a_stored_world(tmp_path, monkeypatch):
    from cybertron2.landgen import __main__ as CLI
    monkeypatch.setenv("CYBERTRON2_WORLDS", str(tmp_path / "store"))
    s = spec(households=[2, 2])
    p = tmp_path / "s.yaml"
    p.write_text(yaml.safe_dump(s))
    assert CLI.main([str(p), "--out", str(tmp_path / "a.yaml"), "--people"]) == 0
    wid = yaml.safe_load((tmp_path / "a.yaml").read_text())["generated"]["world"]
    edited = tmp_path / "places.json"
    doc = LY.load((tmp_path / "store" / wid / "stages" / "places.json").read_text())
    key = next(iter(doc["carry"]["nodes"]))
    doc["carry"]["nodes"][key]["name"] = "Edited"
    edited.write_text(LY.dump(doc))
    assert CLI.main([str(p), "--out", str(tmp_path / "b.yaml"), "--people", "--from", wid, "--start", "people"]) == 0
    assert yaml.safe_load((tmp_path / "b.yaml").read_text())["generated"]["world"] == wid    # the same world: one directory
    assert CLI.main([str(p), "--out", str(tmp_path / "c.yaml"), "--people", "--from", wid, "--start", "holdings",
                     "--layer", f"places={edited}"]) == 0
    c = yaml.safe_load((tmp_path / "c.yaml").read_text())
    assert c["nodes"][key]["name"] == "Edited" and c["generated"]["world"] != wid
    made = [json.loads(x) for x in (tmp_path / "store" / c["generated"]["world"] / "creation.jsonl").read_text().splitlines()]
    assert any(e["event"] == "started at a stage" and e["built_from"] == wid and e["edited"] == ["places"] for e in made)


def test_a_layer_part_whose_keys_are_not_text_is_refused():
    with pytest.raises(TypeError, match="not text"):
        LY.dump({"stage": "holdings", "set": {"roads": [["a", "b", 1, {"stretches": {1: {}}}]]}})


def test_an_arm_varies_the_minds_stage_and_shares_every_layer_before_it(whole):
    """DV-15: an experiment arm says other minds words (no founders' lines, no lore, a custom of its own) and is built from the
    layers before minds, unchanged: only what people know of the world differs."""
    s, w0, c0, r0, layers = whole
    arm = copy.deepcopy(s)
    hh = sorted({a["household"] for a in w0["agents"].values()})[0]
    custom = "In our house the eldest speaks first at the hearth."
    arm["generate"]["minds"] = {"lines": False, "lore": False, "customs": [{"text": custom, "households": [hh]}]}
    before = {k: layers[k] for k in LY.STAGES[: LY.STAGES.index("minds")]}
    w, _, r = W.generate(arm, people=True, start="minds", before=before)
    assert w["skills"]["depth"] == "none" and w["lore"] is False
    for n, a in w["agents"].items():
        kept = a.get("kept") or []
        assert all(x.get("tag") == "custom" for x in kept), n
        assert ([x["text"] for x in kept] == [custom]) == (hh in (a["household"], a.get("born_line"))), n
    assert any(a.get("kept") for a in w0["agents"].values())                  # the whole build had seeded lines
    strip = lambda x: {k: v for k, v in x.items() if k not in ("kept", "ways", "skills", "lore")}   # noqa: E731
    assert WF.sha({n: strip(a) for n, a in w["agents"].items()}) == WF.sha({n: strip(a) for n, a in w0["agents"].items()})


def test_the_minds_words_are_checked():
    from cybertron2.landgen import statement as ST
    bad = ST.check({"generate": {"minds": {"lines": "no", "lore": {"no such line": False}, "customs": [{"text": "x", "who": 1}],
                                           "places": 1}}, "lore": False})
    assert len(bad) == 5 and all("minds" in f or "lore:" in f for f in bad)
    assert ST.check({"generate": {"minds": {"lines": False, "ways": True, "lore": {"sowing": False},
                                            "customs": [{"text": "We share the plough.", "households": ["A"], "fixed": True}]}}}) == []
