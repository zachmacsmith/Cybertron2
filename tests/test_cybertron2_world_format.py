"""The built world (DV-5; cybertron2/world_format): written as a directory named by its content, read back and checked; the creation
record and the attempts log kept."""
import copy
import json

import numpy as np
import pytest
import yaml

from cybertron2 import world_format as WF
from cybertron2.world_format import attempts as AT
from cybertron2.landgen import write as W

SPEC = "cybertron2/specs/ladder/ladder_b13_gen.yaml"


@pytest.fixture(scope="module")
def built():
    with open(SPEC) as f:
        s = yaml.safe_load(f)
    return s, W.generate(copy.deepcopy(s), SPEC)


def test_a_built_world_is_written_whole_and_read_back(built, tmp_path, monkeypatch):
    monkeypatch.setenv("CYBERTRON2_WORLDS", str(tmp_path / "store"))
    s, (world, cells, report) = built
    att = AT.Attempts("test/ladder").add(s, 11, "kept", measures={"people": 0})
    wid = W.write(world, cells, report, str(tmp_path / "w.yaml"), attempt=att)
    d = WF.find(wid)
    assert d and {p.name for p in d.iterdir()} >= {"manifest.json", "statement.yaml", "world.yaml", "land", "report.json", "creation.jsonl"}
    got = WF.read(d)
    m = got["manifest"]
    assert m["world"] == wid and m["format"] == WF.FORMAT and m["seed"] == 11 and m["attempt"]["try"] == 1
    assert m["edited_after_generation"] is None
    assert got["statement"] == s                                          # the statement as given, generate: block and all
    assert set(got["cells"]) == set(cells) and all(np.array_equal(got["cells"][k], np.asarray(cells[k])) for k in cells)
    assert got["world"]["generated"]["world"] == wid
    with open(tmp_path / "w.yaml") as f:                                   # the world file beside names its built world
        assert yaml.safe_load(f)["generated"]["world"] == wid
    events = [json.loads(x)["event"] for x in (d / "creation.jsonl").read_text().splitlines()]
    assert events[:3] == ["statement read", "land made", "settled"] and "checks" in events and events[-1] == "kept"
    assert AT.read("test/ladder")[0]["outcome"] == "kept"
    assert W.write(world, cells, report, str(tmp_path / "w2.yaml")) == wid   # the same world again: one directory


def test_a_change_after_the_generator_is_named_and_a_tampered_world_refused(built, tmp_path, monkeypatch):
    monkeypatch.setenv("CYBERTRON2_WORLDS", str(tmp_path / "store"))
    s, (world, cells, report) = built
    w2 = copy.deepcopy(world)
    next(iter(w2["herds"].values()))["oxen"] = 0                          # a script's change (make_ladder.no_oxen)
    wid = W.write(w2, cells, report, str(tmp_path / "w.yaml"))
    m = WF.read(WF.find(wid))["manifest"]
    assert m["edited_after_generation"]["layers"] == ["herds"]
    p = WF.find(wid) / "world.yaml"
    p.write_text(p.read_text().replace("oxen: 0", "oxen: 3", 1))
    with pytest.raises(ValueError, match="herds"):
        WF.read(WF.find(wid))


def test_the_id_is_the_content():
    a = {"nodes": {"x": {"name": "X"}}, "generated": {"by": "t"}}
    c = {"h": np.zeros((2, 2), dtype=np.float32)}
    wid = WF.world_id({"s": 1}, c, a)
    assert WF.world_id({"s": 1}, c, {**a, "generated": {"by": "t", "world": "anything"}}) == wid
    assert WF.world_id({"s": 2}, c, a) != wid
    assert WF.world_id({"s": 1}, {"h": np.zeros((2, 2), dtype=np.float64)}, a) != wid
    assert WF.canon({True: 1, "a": (1, 2)}) == {"True": 1, "a": [1, 2]}


def test_a_run_names_the_built_world_it_ran_on(built, tmp_path, monkeypatch):
    monkeypatch.setenv("CYBERTRON2_WORLDS", str(tmp_path / "store"))
    from cybertron2.engine import run as R
    s, (world, cells, report) = built
    wid = W.write(world, cells, report, str(tmp_path / "w.yaml"))
    with open(tmp_path / "w.yaml") as f:
        spec = yaml.safe_load(f)
    out = tmp_path / "run"
    out.mkdir()
    land = R.keep_land(spec, str(tmp_path / "w.yaml"), out)
    assert land["kept"] and land["world"] == wid
    assert json.loads((out / "world.manifest.json").read_text())["world"] == wid and (out / "land.npz").exists()


def test_run_settings_are_not_the_world(built, tmp_path, monkeypatch):
    """The same world run longer or under another cast is one world (DV-5): run settings are kept in the statement, not in the
    world's id or its world.yaml."""
    monkeypatch.setenv("CYBERTRON2_WORLDS", str(tmp_path / "store"))
    s, (world, cells, report) = built
    wid = W.write(world, cells, report, str(tmp_path / "a.yaml"))
    w2, r2 = {**world, "days": 40, "cast": {"head": "x"}}, {**report, "_statement": {**s, "days": 40}}
    assert W.write(w2, cells, r2, str(tmp_path / "b.yaml")) == wid
    got = WF.read(WF.find(wid))
    assert "days" not in got["world"] and "cast" not in got["world"] and {"days", "cast"} <= set(got["manifest"]["run_settings"])


def test_a_statement_with_a_word_nothing_reads_is_refused():
    from cybertron2.landgen import statement as SM
    s = {"generate": {"seed": 1, "settlment": 3, "places": {"A": {"on": "the river", "is": ["by the sea", "near a wood"], "colour": "red"}}}}
    faults = SM.check(s)
    assert any("generate.settlment" in f for f in faults) and any("places.A.on" in f for f in faults)
    assert any("'near a wood'" in f for f in faults) and any("places.A.colour" in f for f in faults) and len(faults) == 4
    with pytest.raises(SM.StatementError):
        W.generate(s)


def test_three_fixes(tmp_path, monkeypatch):
    """A statement with a tuple and a numpy number is written (safe_dump refuses both); a second run's attempts go on numbering;
    the tests never write into a store the machine has set."""
    import os
    monkeypatch.setenv("CYBERTRON2_WORLDS", str(tmp_path / "store"))
    w = {"nodes": {"x": {"name": "X"}}, "generated": {"by": "t"}}
    c = {"h": np.zeros((2, 2), dtype=np.float32)}
    wid, d = WF.write({"generate": {"seed": np.int64(3), "parcels": (6, 15)}}, w, c, {"seed": 3})
    assert WF.read(d)["statement"]["generate"] == {"seed": 3, "parcels": [6, 15]}
    AT.Attempts("t/x").add(None, 1, "error")
    assert AT.Attempts("t/x").add(None, 2, "error")["try"] == 2
    monkeypatch.undo()
    assert "pytest" in os.environ["CYBERTRON2_WORLDS"] or "worlds" in os.environ["CYBERTRON2_WORLDS"]


def test_a_missing_layer_or_field_is_caught_and_attempts_join_their_world(tmp_path, monkeypatch):
    monkeypatch.setenv("CYBERTRON2_WORLDS", str(tmp_path / "store"))
    w = {"nodes": {"x": {"name": "X"}}, "herds": {"h": {"kind": "cattle"}}, "generated": {"by": "t"}}
    c = {"h": np.zeros((2, 2), dtype=np.float32), "sea": np.zeros((2, 2), dtype=bool)}
    st = {"days": 12, "seed": 3, "generate": {"seed": 3}}
    att = AT.Attempts("t/join").add(st, 3, "kept")
    wid, d = WF.write(st, w, c, {"seed": 3}, attempt=att)
    assert WF.read(d)["manifest"]["statement"] == att["statement"]
    assert AT.Attempts("t/join").add({**st, "seed": 4, "generate": {"seed": 4}}, 4, "refused")["family"] == att["family"]
    p = d / "world.yaml"
    text = p.read_text()
    p.write_text(text.split("herds:")[0])                                  # a whole layer gone
    with pytest.raises(ValueError, match="herds"):
        WF.read(d)
    p.write_text(text)
    z = dict(np.load(d / "land" / "cells.npz"))
    z.pop("sea")
    np.savez_compressed(d / "land" / "cells.npz", **z)                     # a field gone
    with pytest.raises(ValueError, match="land.sea"):
        WF.read(d)


def test_range_report_resume_builds_only_the_seeds_not_yet_logged(tmp_path, monkeypatch):
    """An interrupted sweep picks up where it stopped: seeds logged by the same code and statement are read back, not built."""
    import importlib.util
    import os
    import sys
    import yaml as Y
    sys.path.insert(0, os.path.dirname(__file__))
    import test_cybertron2_landgen as TL
    monkeypatch.setenv("CYBERTRON2_WORLDS", str(tmp_path / "store"))
    spec_path = tmp_path / "small.yaml"
    spec_path.write_text(Y.safe_dump(TL.spec()))
    spec_ = importlib.util.spec_from_file_location("range_report", os.path.join(os.path.dirname(__file__), "..", "tools", "range_report.py"))
    RR = importlib.util.module_from_spec(spec_)
    spec_.loader.exec_module(RR)
    built = []
    real = RR.build
    monkeypatch.setattr(RR, "build", lambda args: built.append(args[1]) or real(args))
    RR.main([str(spec_path), "--seeds", "1-2"])
    assert built == [1, 2]
    built.clear()
    RR.main([str(spec_path), "--seeds", "1-3", "--resume"])
    assert built == [3]
    lines = [x for x in (tmp_path / "store" / "attempts").glob("*.jsonl")]
    assert len(lines) == 1 and len(lines[0].read_text().splitlines()) == 3
