"""R5 of the run record (spec/record/exchange.md, views.md): views, export to Parquet, import, publish through the privacy gate."""
import json
import sqlite3

import pytest

pytest.importorskip("pyarrow")

from cybertron2.engine import exchange as EX, journal as JN, run as R, views as VW   # noqa: E402

SPEC = "cybertron2/specs/valley_s5.yaml"
SECRET = "SESSION-5ec2e7-id"


@pytest.fixture(scope="module")
def model_run(tmp_path_factory):
    """A 3-day run with a stubbed model whose usage carries a private id (as a CLI session id would)."""
    from cybertron2.infra import llm
    out = tmp_path_factory.mktemp("mrun")
    seen = []
    real = llm._api

    def api(model, system, user, schema, thinking_budget, max_tokens):
        seen.append(str(user))
        raw = json.dumps({"why": "steady", "actions": [{"do": "gather", "what": "forage"}],
                          "tell": [{"to": "Edric", "text": "Meet me at the copse."}]})
        return raw, json.loads(raw), "", {"input_tokens": 3, "session": SECRET}
    llm._api = api
    gate = R.start_gate                     # conftest's gate stub is per test; this run is made once for the module, before it
    R.start_gate = lambda spec, ungated=False: {"line": "gate: not checked (tests)", "verdict": "not checked", "ungated": False,
                                                "refuse": [], "waived": []}
    try:
        R.run(SPEC, out, backend="api", days=3)
    finally:
        llm._api = real
        R.start_gate = gate
    return out, seen


def _tables(db):
    con = sqlite3.connect(str(db))
    out = {t: con.execute(f"SELECT * FROM {t} ORDER BY rowid").fetchall() for t in JN.TABLES}
    con.close()
    return out


def test_export_import_and_replay_reproduce_the_run(model_run, tmp_path):
    run, _ = model_run
    exp = EX.export(run, tmp_path / "exp")
    man = json.loads((exp / "manifest.json").read_text())
    assert man["journal"]["checkpoints"]["rows"] == len(VW.steps(run))
    back = EX.import_(exp, tmp_path / "back")
    assert _tables(back / "run.db") == _tables(run / "run.db")             # exactly
    rep = R.run(None, back, backend="api", mode="replay")
    assert rep["mismatches"] == [] and rep["checked"] == len(VW.steps(run))
    (exp / "journal" / "events.parquet").write_bytes(b"tampered")
    with pytest.raises(SystemExit):
        EX.import_(exp, tmp_path / "bad")


def test_an_agents_context_is_its_conversation_as_sent(model_run):
    run, seen = model_run
    reqs = [r for r in VW.requests(run) if r["kind"] == "decision"]
    ctxs = [VW.context(run, r["key"]) for r in reqs if r["step"] == "d1.decide"]
    ctx = next(c for c in ctxs if c["conversation"].endswith("@0"))        # a conversation begun on day 0 (they start staggered)
    assert ctx["system"] and ctx["schema"]["type"] == "object" and ctx["turns"]                 # day 0's exchange came first
    assert ctx["turns"][0]["reply"].startswith('{"why": "steady"') and ctx["answer"]["why"] == "steady"
    assert any(ctx["message"] in s for s in seen)                                                # what the model was sent
    assert VW.requests(run, pending=True) == []


def test_the_view_tables(model_run):
    run, _ = model_run
    v = EX.view_tables(run)
    people = {r["name"] for r in v["people_days"] if r["day"] == 0}
    assert len(v["people_days"]) == 3 * len(people)
    assert {r["id"] for r in v["layout"] if r["kind"] == "node"} == set(VW.state(run, "d0.dawn")["nodes"])
    assert any(r["kind"] == "person" for r in v["frames"]) and v["calls"] and v["holdings"]
    assert any(m["to"] == "Edric" and "copse" in m["text"] for m in v["messages"])


def test_publish_redacts_this_machines_ids_and_the_gate_checks(model_run, tmp_path, monkeypatch):
    run, _ = model_run
    assert EX.scan(EX.export(run, tmp_path / "raw"), [SECRET])            # unredacted, the gate would refuse
    monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", SECRET)
    root = EX.publish([run], staging=tmp_path / "stage")
    assert (root / run.name / "journal" / "responses.parquet").exists()
    assert EX.scan(root, [SECRET]) == []


def test_viewer_files_are_built_from_the_local_run_redacted_and_only_when_finished(model_run, tmp_path, monkeypatch):
    from c2viz.site import viewer_publish as VP
    run, _ = model_run
    root = EX.publish([run], staging=tmp_path / "stage")
    sent = []
    monkeypatch.setattr(VP, "put_up", lambda repo, folder, out, entries, names, key, gone=(): sent.append((out, entries, names)))
    monkeypatch.setattr(VP, "finished", lambda r: False)
    assert VP.after_publish([run], tmp_path / "stage", [SECRET], "a/b", EX.FOLDER) == [] and sent == []
    private = [SECRET, "Meet me at the copse."]                            # the second is in the day's words: it must go from the files too
    assert VP.after_publish([run], tmp_path / "stage", private, "a/b", EX.FOLDER, always=True) == [run.name]
    out, entries, names = sent[0]
    viewer = out / EX.FOLDER / run.name / "viewer"
    day = (viewer / "day" / "1.json").read_text()
    assert names == [run.name] and entries[run.name]["days"] == 3 and json.loads((viewer / "head.json").read_text())["meta"]["cast"]
    assert "<redacted>" in day and EX.scan(out, private) == []
    assert (root / run.name / "manifest.json").exists()


def test_a_failed_viewer_build_leaves_the_run_published(model_run, tmp_path, monkeypatch, capsys):
    import huggingface_hub
    from c2viz.site import viewer_publish as VP
    run, _ = model_run
    up = []
    monkeypatch.setenv("HF_TOKEN", "x")
    monkeypatch.setattr(huggingface_hub, "HfApi", lambda: type("A", (), {"upload_folder": lambda self, **k: up.append(k)})())

    def broken(*a, **k):
        raise RuntimeError("no world")
    monkeypatch.setattr(VP, "after_publish", broken)
    EX.publish([run], staging=tmp_path / "s1", push=True, repo="a/b")
    sent = lambda: [k["allow_patterns"] for k in up]
    assert sent() == [["runs/**"], [f"runs/{run.name}/site/**"]] and "viewer files are not" in capsys.readouterr().out
    EX.publish([run], staging=tmp_path / "s2", push=True, repo="a/b", viewer=False)
    assert sent()[2:] == sent()[:2] and "viewer files are not" not in capsys.readouterr().out


def test_the_tables_and_the_chart_file_agree_with_the_world(model_run, tmp_path):
    from cybertron2.engine import tables as TB
    run, _ = model_run
    root = EX.publish([run], staging=tmp_path / "stage")
    entries = TB.after_publish(root, [run.name], [], "a/b", push=False)
    out = root.parent / "tables"
    rows = TB.Published(out / "runs" / run.name).rows
    chart = json.loads((out / "charts" / f"{run.name}.json").read_text())
    w = VW.state(run, "d2.memory")
    assert chart["days"] == 3 and sum(g["alive"][-1] for g in chart["groups"]) == sum(1 for a in w["people"].values() if a["alive"])
    assert {k for k in TB.TABLES} == set(json.loads((out / "runs" / run.name / "tables" / "index.json").read_text())["tables"])
    assert len(rows("tables/nights.parquet")) == 3 * len(w["people"])
    from cybertron2.engine.data import ITEMS
    stock = sum(q * ITEMS[i]["food"] for c in w["containers"].values() for i, q in (c.get("goods") or {}).items())
    assert abs(chart["food"][2] - stock) < 0.02
    flow = lambda d, sign: sum(v[d] for k, v in chart["food_flow"].items() if k[0] == sign)
    for d in (1, 2):                                                           # what was gained and lost is what the stock changed by
        assert abs(chart["food"][d] - chart["food"][d - 1] - flow(d, "+") + flow(d, "-")) < 0.2
    assert sum(r["meals"] for r in rows("tables/goods.parquet") if r["why"] == "eaten") > 0
    line = json.loads((out / "charts" / "catalog.json").read_text())["runs"][0]["engine"]
    assert len(line["files"]) == 16 and line["version"] is None                # today's engine has no number yet
    assert entries[run.name]["days"] == 3 and json.loads((out / "charts" / "catalog.json").read_text())["runs"][0]["name"] == run.name


def test_the_tables_pass_the_privacy_gate_or_nothing_goes_up(model_run, tmp_path, monkeypatch):
    from cybertron2.engine import tables as TB
    run, _ = model_run
    root = EX.publish([run], staging=tmp_path / "stage")
    sent = []
    monkeypatch.setattr(TB, "put_up", lambda *a: sent.append(a))
    with pytest.raises(RuntimeError, match="privacy gate"):
        TB.after_publish(root, [run.name], ["Meet me at the copse."], "a/b")   # said in the run, so it is in the diaries
    assert sent == []


def test_which_runs_compare_is_worked_out_from_what_they_were():
    from cybertron2.engine import tables as TB
    H, O = "claude-haiku-5-5", "claude-opus-5-5"
    run = lambda name, a, b, world="w", settings="s": {"name": name, "world": world, "settings": settings, "roles": {"Ash": {"head": [a], "other": [H]}, "Reed": {"head": [b], "other": [H]}}}
    c = {r["name"]: r for r in TB.compare([run("a", O, H), run("a2", O, H), run("b", H, O), run("null", H, H), run("far", H, O, world="x")])}
    assert c["a"]["repeats"] == ["a2"] and c["a"]["swaps"] == ["b"] and c["a"]["references"] == ["null"]
    assert c["b"]["swaps"] == ["a", "a2"] and c["null"]["swaps"] == [] and c["far"]["references"] == []


def test_the_viewers_lean_import_reads_a_checkpoint_in_pieces(model_run, tmp_path, monkeypatch):
    import shutil

    import huggingface_hub
    from c2viz.site import viewer_publish as VP
    run, _ = model_run
    exp = EX.export(run, tmp_path / "hub")
    prefix = "datasets/a/b@rev/runs/"

    def download(repo_id, filename, repo_type, revision, local_dir):
        to = local_dir / filename
        to.parent.mkdir(parents=True, exist_ok=True)
        return shutil.copy(exp.parent / filename.removeprefix("runs/"), to)
    monkeypatch.setattr(huggingface_hub, "hf_hub_download", download)
    monkeypatch.setattr(huggingface_hub, "HfFileSystem", lambda: type("F", (), {"open": lambda self, p, **k: open(exp.parent / p.removeprefix(prefix), "rb")})())
    out = VP.lean_import("a/b", "runs", run.name, "rev", tmp_path / "lean" / "run")
    assert JN.read(run / "run.db", "SELECT COUNT(*) FROM parts")[0][0] > 0
    assert JN.checkpoint(out / "run.db", "d2.memory") == JN.checkpoint(run / "run.db", "d2.memory")


def test_the_tables_a_runs_page_reads(model_run, tmp_path):
    """c2viz/site/run_tables: a published run's folder in, tables by day out, each part where the index says it is."""
    import pyarrow.parquet as pq

    from c2viz.site import viewer_publish as VP
    from c2viz.site.run_tables import __main__ as RT, source
    from cybertron2.engine import tables as TB
    run, _ = model_run
    hub = tmp_path / "hub"
    exp = EX.export(run, hub / "runs")
    TB.write(TB.Published(exp), hub, json.loads((exp / "manifest.json").read_text())["exported"])
    spec = json.loads((exp / "run.json").read_text())["spec"]
    VP.build_run(VP.about(exp.name, spec) | {"revision": "x"}, run, tmp_path / "cache", "runs", hub)
    said = RT.build(source.Run(exp), tmp_path / "out", jobs=1)
    at = tmp_path / "out" / "runs" / exp.name / "site"
    assert said["days"] == 3 and said["unheard"] == 0 and sum(f.stat().st_size for f in at.iterdir()) > 1000
    core, index, feet = json.loads((at / "core.json").read_text()), json.loads((at / "index.json").read_text())["tables"], (at / "feet.bin").read_bytes()
    people = VW.state(run, "d2.memory")["people"]
    assert core["n"] == 3 and {n for n, d in core["pd"].items() if d[2] and not d[2].get("dead")} == {n for n, x in people.items() if x["alive"]}
    for t, e in index.items():
        b = (at / f"{t}.parquet").read_bytes()
        assert len(b) == e["size"] and feet[e["at0"]:e["at0"] + e["foot"]] == b[-e["foot"]:]                    # its footer, in the file of all of them
        f = pq.ParquetFile(at / f"{t}.parquet")
        assert [f.metadata.row_group(i).num_rows for i in range(f.num_row_groups)] == [z - a for _, a, z in e["at"]]
    told = pq.read_table(at / "messages.parquet").to_pylist()
    assert any(m["to"] == "Edric" and m["text"] == "Meet me at the copse." for m in told)
    heard = {i for r in pq.read_table(at / "replies.parquet").to_pylist() if r["name"] == "Edric" for i in r["heard"] or []}
    assert {m["n"] for m in told if m["to"] == "Edric"} <= heard
    assert [e[0] for e in index["map"]["at"]] == [0, 1, 2] and {e[0] for e in index["minds"]["at"]} == {n.lower() for n in core["names"]}


def test_a_published_runs_page_files_come_from_what_was_staged(model_run, tmp_path, monkeypatch):
    """run_tables.after_publish, with no viewer days made (a stopped run): built here, private ids gone, one upload of the site folder only."""
    from c2viz.site.run_tables import __main__ as RT
    from cybertron2.engine import tables as TB
    run, _ = model_run
    root, sent = tmp_path / "runs", []
    EX.export(run, root, redact=["Meet me at the copse"])
    TB.after_publish(root, [run.name], [], "x/y", push=False)
    monkeypatch.setattr("huggingface_hub.HfApi.upload_folder", lambda self, **k: sent.append(k))
    assert RT.after_publish([run], root, ["Meet me at the copse"], "x/y") == [run.name]
    assert sent[0]["allow_patterns"] == [f"runs/{run.name}/site/**"] and (tmp_path / "pages" / "out" / "runs" / run.name / "site" / "index.json").exists()
    (tmp_path / "pages" / "out" / "runs" / run.name / "site" / "more.json").write_text('"Meet me at the copse"')
    with pytest.raises(RuntimeError, match="privacy gate"):
        RT.up("x/y", tmp_path / "pages" / "out", [run.name], ["Meet me at the copse"])
