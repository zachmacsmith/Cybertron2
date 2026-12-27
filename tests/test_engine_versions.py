"""The version registry and the wiki made from it (tools/engine_versions.py, tools/wiki.py; DE-6, DR-5): every planted slip is caught."""
import json
import os
import shutil
import sys

import pytest
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import engine_versions as E
import wiki as W

KNOWN = E.versions()


def test_order_and_benchmark():
    assert sorted(["0.10.0", "0.2.0", "0.1.1"], key=E.order) == ["0.1.1", "0.2.0", "0.10.0"]
    assert E.previous("0.1.1", KNOWN) == "0.1.0" and E.previous("0.1.0", KNOWN) is None and E.benchmark("0.12.3") == "0.12"


def test_names():
    assert E.names("engine/data.LIFE.conceive", "engine/data.LIFE.conceive.k")
    assert E.names("engine/run.LIGHTEN", "engine/run.LIGHTEN[2]") and E.names("engine/book", "engine/book:meal")
    assert not E.names("engine/data.LIFE.con", "engine/data.LIFE.conceive.k") and not E.names("engine/night:_eat", "engine/night:_eaten")


def test_every_version_checks():
    assert {v: E.check(v)[0] for v in KNOWN} == {v: [] for v in KNOWN}


@pytest.fixture
def home(tmp_path):
    shutil.copytree(E.HOME, tmp_path / "v")
    return tmp_path / "v"


def rewrite(f, change):
    x = yaml.safe_load(f.read_text())
    f.write_text(yaml.safe_dump(change(x) or x))


def test_a_change_left_out_is_found(home):
    rewrite(home / "changes/0.1.1.yaml", lambda cs: [c for c in cs if "engine/data.PHYSICS.farming.rot" not in c["touches"]])
    assert [w.split(" went")[0] for w in E.check("0.1.1", home)[0]] == ["engine/data.PHYSICS.farming.rot"]


def test_a_change_that_names_nothing_is_found(home):
    rewrite(home / "changes/0.1.1.yaml", lambda cs: cs[0]["touches"].append("engine/data.PHYSICS.farming.pest"))
    assert any("did not change" in w for w in E.check("0.1.1", home)[0])


def test_a_wrong_hash_is_found(home):
    rewrite(home / "0.1.0.yaml", lambda x: x["files"].update({"cybertron2/engine/farm.py": "0" * 16}))
    assert "cybertron2/engine/farm.py" in E.check("0.1.0", home)[0][0]


def test_match():
    for v, x in KNOWN.items():
        assert E.match({**x["files"], "cybertron2/infra/llm.py": "other"}, KNOWN) == v
    f, alt = next(iter(KNOWN["0.1.0"]["also"].items()))
    assert E.match({**KNOWN["0.1.0"]["files"], f: alt[0]["hash"]}, KNOWN) == "0.1.0"
    assert E.match({**KNOWN["0.1.0"]["files"], f: "unknown"}, KNOWN) is None and E.match({}, KNOWN) is None
    assert E.match({k: h for k, h in KNOWN["0.1.0"]["files"].items() if k != f}, KNOWN) is None


def test_a_section_is_read_again_when_its_code_changed():
    s = E.stale("0.1.1")
    assert {"The work", "The harvest"} <= set(s["farming"]) and "New land" not in s["farming"]
    assert "engine/households_known:lines_for" in s[""][""]


def test_wiki(tmp_path):
    rec = {"b": {"modules": KNOWN["0.1.1"]["files"]}, "a": {"modules": KNOWN["0.1.1"]["files"]}, "c": {"modules": {}}}
    made = W.make(tmp_path, rec)
    assert json.loads((tmp_path / "index.json").read_text())[-1] == {"v": "0.1.0"}
    new = json.loads((tmp_path / "0.1.1.json").read_text())
    assert new["runs"] == ["a", "b"] and made["0.1.0"]["runs"] == [] and set(new["pages"]) == set(W.PAGES)
    assert "| Ripe crop lost each day after two days | 25% | 20% |" in new["changed"]
    fixed = {f["title"] for f in made["0.1.0"]["faults"] if f["fixed"] == "Fixed in 0.1.1"}
    assert len(fixed) == 7 and not fixed & {f["title"] for f in new["faults"]}


def test_a_new_version_starts_from_the_last(tmp_path, monkeypatch):
    shutil.copytree(E.HOME, tmp_path / "v")
    shutil.copytree(E.WIKI / "0.1.0", tmp_path / "w/0.1.0")
    monkeypatch.setattr(E, "HOME", tmp_path / "v")
    monkeypatch.setattr(E, "WIKI", tmp_path / "w")
    W.start("0.1.1")
    todo = yaml.safe_load((tmp_path / "w/0.1.1/to_check.yaml").read_text())
    assert "The work" in todo["farming"] and "engine/households_known:lines_for" in todo["new"][""]
    shutil.copy(tmp_path / "w/0.1.0/lists.json", tmp_path / "w/0.1.1/lists.json")
    assert "The work" in W.make(tmp_path / "out", {})["0.1.1"]["unchecked"]["farming"]
