"""What a run is called, which run it is, and what it is for (naming.py, experiments.py; DE-2, DE-3)."""
import json
import re
from types import SimpleNamespace

import pytest

from cybertron2.engine import branch as BR, exchange as EX, experiments as XP, journal as JN, naming as NM, run as R

SPEC = "cybertron2/specs/valley_s5.yaml"
H, O, F = "claude-haiku-5-5", "claude-opus-5-6", "claude-fable-5-2"


@pytest.fixture
def hub_tools():
    """What exporting and publishing need, which CI does not install (as test_cybertron2_exchange.py)."""
    pytest.importorskip("pyarrow")
    pytest.importorskip("huggingface_hub")


def world(models: dict, peoples=None, seats=None, name="mono_x", place="The Scattering"):
    """{household: [head's model, another's model]}, as much of a world as a name needs."""
    people = {f"{h}{i}": {"household": h, "stage": "adult", "model": m} for h, ms in models.items() for i, m in enumerate(ms)}
    people["kid"] = {"household": next(iter(models)), "stage": "child", "model": None}
    inst = {h: {"kind": "household", "offices": {"head": f"{h}0"}} for h in models}
    spec = {"name": name, "world": place, "peoples": peoples or {}, "agents": {n: dict(a) for n, a in people.items()}, **({"seat_models": seats} if seats else {})}
    return SimpleNamespace(spec=spec, s={"people": people, "institutions": inst})


def test_models_are_said_short():
    assert [NM.short(m) for m in (O, "claude-haiku-4-5-20251001", "claude-sonnet-5", "bot")] == ["opus56", "haiku45", "sonnet5", "bot"]


def test_a_name_says_when_where_and_who(tmp_path):
    assert NM.new_dir(world({"A": [O, O]}), tmp_path, now=1798117864).name == "20261224-131104_the-scattering_opus56"
    assert NM.players(world({"A": [F, H]})) == "fable52-haiku55"
    assert NM.players(world({"A": [H, H]}, seats={"head": O, "rest": H})) == "opus56-haiku55"     # seated at the first dawn, said now
    two = {"Ashfolk": ["A"], "Reedfolk": ["B"]}
    assert NM.players(world({"A": [F, H], "B": [O, H]}, two)) == "ash-fable52-haiku55_reed-opus56-haiku55"
    assert NM.players(world({"A": [H, H], "B": [H, H]}, two)) == "haiku55"
    assert NM.players(world({"A": [F, H], "B": [O, "claude-sonnet-5-5"]})) == "mixed"


def test_two_runs_started_in_one_second_have_two_names(tmp_path):
    w = world({"A": [O, O]})
    assert [NM.new_dir(w, tmp_path, now=1798117864).name[-8:] for _ in range(3)] == ["g_opus56", "opus56-2", "opus56-3"]


@pytest.fixture(scope="module")
def named(tmp_path_factory):
    return R.run(SPEC, days=2, bots=True, under=tmp_path_factory.mktemp("runs"), declared={"experiment": "x", "arm": "y"})


def test_the_engine_names_a_run_and_a_resume_keeps_its_id(named):
    assert re.fullmatch(r"\d{8}-\d{6}_[a-z0-9-]+_bot", named.name)
    before = NM.identity(named)
    assert re.fullmatch(r"[0-9a-f]{32}", before)
    R.run(None, named, mode="resume")
    assert NM.identity(named) == before


def test_a_run_is_never_started_over_another(named):
    with pytest.raises(SystemExit, match="holds a run already"):
        R.run(SPEC, named, days=1, bots=True)


def test_a_branch_is_another_run_that_names_its_parent(named, tmp_path):
    a = BR.fork(named, "d0.memory", NM.branch_dir(named, under=tmp_path))
    b, c = BR.replicates(named, "d0.memory", tmp_path, 2)
    assert len({NM.identity(r) for r in (named, a, b, c)}) == 4 and len({r.name for r in (a, b, c)}) == 3
    meta = dict(JN.read(a / "run.db", "SELECT key, value FROM meta"))
    assert "experiment" not in meta                                         # what its parent was for is not what it is for
    parent = json.loads(JN.read(a / "run.db", "SELECT parent FROM segments ORDER BY id DESC LIMIT 1")[0][0])
    assert parent["id"] == NM.identity(named) and parent["step"] == "d0.memory"


class Hub:
    """The dataset as files on disk, as HfFileSystem reads it."""
    def __init__(self, root):
        self.at = lambda p: root / p.removeprefix("datasets/a/b/")

    def exists(self, p):
        return self.at(p).exists()

    def open(self, p, *a):
        return self.at(p).open("rb")


def test_a_name_on_the_hub_is_only_for_the_same_run(named, tmp_path, hub_tools):
    hub = Hub(tmp_path)
    NM.refuse_taken([named], "a/b", hub)                                    # the name is free
    EX.export(named, tmp_path / "runs")
    NM.refuse_taken([named], "a/b", hub)                                    # the same run, published again as it goes on
    other = R.run(SPEC, tmp_path / "other" / named.name, days=1, bots=True)
    with pytest.raises(SystemExit, match="as another run"):
        NM.refuse_taken([other], "a/b", hub)


def test_a_run_from_before_ids_is_known_by_its_start(named, tmp_path, hub_tools):
    import shutil
    import sqlite3
    old = tmp_path / "old_name"
    shutil.copytree(named, old)
    con = sqlite3.connect(old / "run.db")
    con.execute("DELETE FROM meta WHERE key = 'run_id'")
    con.commit()
    con.close()
    EX.export(old, tmp_path / "runs")
    assert NM.identity(old).startswith("started:") and NM.published_identity("a/b", "old_name", Hub(tmp_path)) == NM.identity(old)


def test_publishing_stops_before_anything_goes_up_when_the_name_is_taken(named, tmp_path, monkeypatch, hub_tools):
    import huggingface_hub
    monkeypatch.setenv("HF_TOKEN", "x")
    monkeypatch.setattr(NM, "published_identity", lambda *a: "another")
    monkeypatch.setattr(huggingface_hub, "HfApi", lambda: pytest.fail("reached the upload"))
    with pytest.raises(SystemExit, match="as another run"):
        EX.publish([named], staging=tmp_path / "s", push=True, repo="a/b")


def test_the_catalogue_says_which_run_when_and_for_what(named, tmp_path, hub_tools):
    from cybertron2.engine import tables as TB
    root = EX.publish([named], staging=tmp_path / "stage")
    e = TB.after_publish(root, [named.name], [], "a/b", push=False)[named.name]
    assert e["run_id"] == NM.identity(named) and e["started"][:10].replace("-", "") == named.name[:8]
    assert e["declared"] == {"experiment": "x", "arm": "y"} and e["cast"] == "all bots" and e["parent"] is None


def test_a_run_resumed_from_its_last_day_has_no_parent(tmp_path, hub_tools):
    from cybertron2.engine import tables as TB
    out = R.run(SPEC, tmp_path / "a", days=2, bots=True, until="d0.memory")
    R.run(None, out, mode="resume_last")
    assert BR.branches(out)["segments"][-1]["parent"] is None
    root = EX.publish([out], staging=tmp_path / "stage")
    assert TB.after_publish(root, ["a"], [], "a/b", push=False)["a"]["parent"] is None


def test_a_title_says_who_plays():
    from cybertron2.engine.tables import cast
    two = lambda a, b, ra, rb: {"Ashfolk": {"head": [a], "other": [ra]}, "Reedfolk": {"head": [b], "other": [rb]}}
    assert cast(two(F, O, H, H)) == "Ashfolk heads Fable 5.2, Reedfolk heads Opus 5.6, others Haiku 5.5"
    assert cast(two(O, H, O, H)) == "Ashfolk Opus 5.6, Reedfolk Haiku 5.5"
    assert cast(two(O, H, H, H)) == "Ashfolk heads Opus 5.6, others Haiku 5.5"
    assert cast(two(O, O, H, H)) == "heads Opus 5.6, others Haiku 5.5" and cast({"all": {"head": [H], "other": [H]}}) == "all Haiku 5.5"
    assert cast({"all": {"head": [H, F, O], "other": [O, F, H]}}) == "a mix of Fable 5.2, Haiku 5.5 and Opus 5.6"


def test_the_experiments_table_is_sound():
    t = XP.load()
    assert XP.problems(t) == [] and len(t["experiments"]) > 30


def test_a_comparisons_faults_are_named():
    line = lambda a, b: {"roles": {"A": {"head": [a], "other": [H]}, "B": {"head": [b], "other": [H]}}}
    t = {"areas": {}, "worlds": {}, "experiments": [], "ceilings": {},
         "setups": {"w": {"world": "W", "plays": "heads", "peoples": ["A", "B"], "runs": [{"run": "r1", "models": ["Opus 5.6", "Fable 5.2"]},
                                                                                         {"run": "r2", "models": ["Opus 5.6", "Fable 5.2"]}]}},
         "sets": {"s": {"title": "t", "question": "q", "day": 9, "setups": ["w"], "models": ["Opus 5.6"], "counts": {"w": ["r1", "r9"]}, "pilots": ["r3"]}}}
    found = XP.problems(t, ["r1", "r2", "r3", "r4"], {"r1": line(O, F), "r2": line(F, O)})
    assert found == ["setup w: r2 is filed under Opus 5.6 for the A, but was played by heads ['Fable 5.2'], others ['Haiku 5.5']",
                     "setup w: r2 is filed under Fable 5.2 for the B, but was played by heads ['Opus 5.6'], others ['Haiku 5.5']",
                     "set s: r9 counts in w, which has no such run"]
    assert XP.unsorted(t, ["r1", "r2", "r3", "r4"]) == ["r4"]


def test_the_tables_faults_are_named():
    x = {"id": "e", "area": "a", "title": "t", "question": "q", "status": "done", "runs": [{"run": "r1"}, {"run": "r1"}, {"run": "gone"}]}
    t = {"areas": {"a": "A"}, "worlds": {}, "experiments": [x]}
    assert XP.problems(t, ["r1", "r2", "r3"]) == ["e: r1 is in it twice", "e: gone is not a run on the Hub"]
    assert XP.unsorted(t, ["r1", "r2", "r3"], declared=["r3"]) == ["r2"]
    with pytest.raises(SystemExit, match="no experiment"):
        XP.check_id("fallowmere-modles")
