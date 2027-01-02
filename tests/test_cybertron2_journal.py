"""The run's journal, R1 of the run record (spec/record/journal.md, execution.md; D1-1 to D1-5): written alongside a run's other files,
changing nothing the run does."""
import json

import pytest

from cybertron2.engine import day as DY, journal as JN, run as RUN

SPEC = "cybertron2/specs/valley_s5.yaml"
STEPS = DY.STEPS                                                             # the journal's steps, from the day (DA-16)


@pytest.fixture(scope="module")
def bot_run(tmp_path_factory):
    out = tmp_path_factory.mktemp("journal_bots")
    RUN.run(SPEC, out, days=3, bots=True)
    return out


def test_every_step_is_committed_in_order_with_a_checkpoint(bot_run):
    db = bot_run / "run.db"
    rows = JN.read(db, "SELECT step, attempt, status, checkpoint FROM steps ORDER BY started")
    names = [r[0] for r in rows]
    assert names[:2] == ["d0.dawn", "d0.decide"] and names[-1] == "d2.memory"
    assert all(r[1] == 1 and r[2] == "committed" and r[3] for r in rows)
    assert {n.split(".", 1)[1] for n in names} <= set(STEPS)
    assert len(JN.read(db, "SELECT step FROM checkpoints")) == len(rows)


def test_the_last_checkpoint_is_the_saved_state(bot_run):
    cp = JN.checkpoint(bot_run / "run.db", "d2.memory")
    saved = json.loads((bot_run / "state.json").read_text())
    assert json.loads(json.dumps(cp["world"])) == json.loads(json.dumps(saved))
    assert set(cp["runner"]) == {"cost", "conversations", "carry"} and "results" in cp["runner"]["carry"]


def test_inputs_requests_events_and_changes_are_kept(bot_run):
    db = bot_run / "run.db"
    meta = dict(JN.read(db, "SELECT key, value FROM meta"))
    prov = json.loads(meta["provenance"])
    assert prov["modules"]["cybertron2/engine/world.py"] and "python" in prov and json.loads(meta["seed"]) is not None
    assert {"PHYSICS", "ITEMS", "TECHNIQUES"} <= {r[0] for r in JN.read(db, "SELECT name FROM data")}
    turns = [json.loads(l) for l in (bot_run / "turns.jsonl").read_text().splitlines()]
    reqs = JN.read(db, "SELECT key, step, agent, kind, responder FROM requests WHERE kind = 'decision'")
    assert len(reqs) == sum(1 for t in turns if not t.get("on_road"))
    assert all(k == f"{s}.{a}.1" and r == "bot" for k, s, a, _, r in reqs)
    assert len(JN.read(db, "SELECT key FROM responses")) == len(JN.read(db, "SELECT key FROM requests"))
    prims = dict(JN.read(db, "SELECT primitive, COUNT(*) FROM changes GROUP BY primitive"))
    assert prims.get("set_res") and prims.get("harm")                       # nature's night and eating go through apply now
    ev = JN.read(db, "SELECT id, step FROM events")
    assert ev and all(s for _, s in ev)
    assert json.loads(meta["journal_failures"]) == 0


def test_a_models_request_records_what_it_was_given(tmp_path, monkeypatch):
    from cybertron2.infra import llm
    seen = []

    def api(model, system, user, schema, thinking_budget, max_tokens):
        seen.append(str(user))
        raw = json.dumps({"why": "test", "actions": []})
        return raw, json.loads(raw), "", {"input_tokens": 1}
    monkeypatch.setattr(llm, "_api", api)
    RUN.run(SPEC, tmp_path, backend="api", days=1)
    db = tmp_path / "run.db"
    rows = JN.read(db, "SELECT key, conversation, idx, system_sha, schema_sha, message_sha, responder FROM requests WHERE kind = 'decision'")
    assert rows and len(JN.read(db, "SELECT key FROM requests")) == len(seen)   # the morning's decisions and the evening's calls
    key, conv, idx, sys_sha, schema_sha, msg_sha, responder = rows[0]
    assert key.startswith("d0.decide.") and conv.endswith("@0") and idx == 0 and responder.startswith("model:")
    assert "## " in JN.unblob(db, msg_sha) and JN.unblob(db, sys_sha) and json.loads(JN.unblob(db, schema_sha))["type"] == "object"
    parsed = JN.read(db, "SELECT parsed, attempts FROM responses WHERE key = ?", (key,))[0]
    assert json.loads(parsed[0])["why"] == "test" and json.loads(parsed[1])[0]["raw"]


def test_a_day_with_half_its_calls_failed_is_abandoned_and_played_again_on_resume(tmp_path, monkeypatch):
    """cybertron 1's fail-stop: a usage limit drops the day and stops the run; resumed later, it ends as if nothing happened."""
    from cybertron2.infra import llm
    limited = {"on": False}

    def api(model, system, user, schema, thinking_budget, max_tokens):
        if limited["on"] and "day 2 of these days" in str(user):
            raise RuntimeError("claude -p error (exit 1): You've hit your session limit · resets 2:20pm (UTC)")
        raw = json.dumps({"why": "steady", "actions": [{"do": "gather", "what": "forage"}]})
        return raw, json.loads(raw), "", {}
    monkeypatch.setattr(llm, "_api", api)
    RUN.run(SPEC, tmp_path / "full", backend="api", days=3)
    limited["on"] = True
    RUN.run(SPEC, tmp_path / "cut", backend="api", days=3)
    stop = (tmp_path / "cut" / "STOPPED.md").read_text()
    assert "Day 2 of 3 was abandoned" in stop and "session limit" in stop and not (tmp_path / "cut" / "state.json").exists()
    db = tmp_path / "cut" / "run.db"
    assert JN.read(db, "SELECT COUNT(*) FROM abandoned")[0][0] > 0
    assert not JN.read(db, "SELECT step FROM steps WHERE step LIKE 'd1.%' AND status = 'committed'")
    limited["on"] = False                                                  # the limit has reset
    RUN.run(None, tmp_path / "cut", backend="api", mode="resume")
    assert not (tmp_path / "cut" / "STOPPED.md").exists() and "Day 2" in (tmp_path / "cut" / "stop_history.md").read_text()
    _same_end(tmp_path / "full", tmp_path / "cut")


# ---------------------------------------------------------------------- R2: resume, pause, replay (execution.md)
def _same_end(a, b):
    for f in ("state.json", "days.jsonl", "memory.jsonl"):
        assert (a / f).read_text() == (b / f).read_text(), f


def test_a_run_killed_mid_step_resumes_to_the_same_end(tmp_path, monkeypatch):
    RUN.run(SPEC, tmp_path / "full", days=5, bots=True)
    real, hit = DY.N.begin, []

    def crash(w):
        if w.d == 2 and not hit:
            hit.append(1)
            raise KeyboardInterrupt("killed in the night")
        return real(w)
    monkeypatch.setattr(DY.N, "begin", crash)
    with pytest.raises(KeyboardInterrupt):
        RUN.run(SPEC, tmp_path / "killed", days=5, bots=True)
    assert JN.read(tmp_path / "killed" / "run.db", "SELECT step FROM steps WHERE status = 'open'") == [("d2.night",)]
    RUN.run(None, tmp_path / "killed", mode="resume")
    _same_end(tmp_path / "full", tmp_path / "killed")
    steps = JN.read(tmp_path / "killed" / "run.db", "SELECT step, attempt, status FROM steps WHERE step = 'd2.night' ORDER BY attempt")
    assert steps == [("d2.night", 1, "aborted"), ("d2.night", 2, "committed")]


def test_paused_and_resumed_a_models_answers_are_never_asked_twice(tmp_path, monkeypatch):
    from cybertron2.infra import llm
    asked = []

    def api(model, system, user, schema, thinking_budget, max_tokens):
        asked.append(str(user)[:200])
        raw = json.dumps({"why": "steady", "actions": [{"do": "gather", "what": "forage"}]})
        return raw, json.loads(raw), "", {"input_tokens": 1}
    monkeypatch.setattr(llm, "_api", api)
    RUN.run(SPEC, tmp_path / "full", backend="api", days=2)
    whole = len(asked)
    asked.clear()
    RUN.run(SPEC, tmp_path / "paused", backend="api", days=2, until="d1.decide")
    RUN.run(None, tmp_path / "paused", backend="api", mode="resume")
    assert len(asked) == whole
    _same_end(tmp_path / "full", tmp_path / "paused")


def test_replay_checks_every_committed_step(tmp_path):
    RUN.run(SPEC, tmp_path, days=3, bots=True)
    rep = RUN.run(None, tmp_path, mode="replay")
    assert rep["mismatches"] == [] and rep["checked"] == len(JN.read(tmp_path / "run.db", "SELECT step FROM steps"))
    rep = RUN.run(None, tmp_path, mode="replay", until="d1.work")
    assert rep["at"] == "d1.work"


def test_a_checkpoint_in_pieces_goes_back_together_to_the_byte():
    parts = {}

    def keep(t):
        parts[JN.sha(t)] = t
        return JN.sha(t)
    x = {"world": {"mind": {"Ann": {"days": [{"day": d, "heard": ["said \x01 \"$part\" é" * 9] * 40} for d in range(90)], "text": "w" * 9000}},
                   "acts": [{"day": d, 3: None, "f": 0.1 + d} for d in range(500)], "empty": {}, "none": [], "z": (1, {"b", "a"})}, "runner": {}}
    text = JN.pack(x, keep)
    assert len(text) < 1000 and JN.unpack(text, parts.get) == JN.dumps(x)
    n = len(parts)
    x["world"]["acts"].append({"day": 501})                                  # a day later: only what changed is new
    x["world"]["mind"]["Ann"]["days"].append({"day": 90, "heard": ["x" * 5000]})
    text = JN.pack(x, keep)
    assert JN.unpack(text, parts.get) == JN.dumps(x) and len(parts) - n <= 8


def test_checkpoints_share_their_pieces_and_pruning_keeps_those_in_use(bot_run, tmp_path):
    import shutil
    import sqlite3
    import zlib
    con = sqlite3.connect(str(bot_run / "run.db"))
    con.execute("PRAGMA wal_checkpoint(FULL)")
    con.close()
    shutil.copy(bot_run / "run.db", tmp_path / "run.db")
    con = sqlite3.connect(str(tmp_path / "run.db"))
    shas = dict(con.execute("SELECT step, sha FROM checkpoints"))
    whole = {s: JN.dumps(cp) for s, _, cp in JN.checkpoints(con)}
    assert {s: JN.sha(t) for s, t in whole.items()} == shas                    # every one, byte for byte
    stored = sum(len(z) for t in ("parts", "checkpoints") for (z,) in con.execute(f"SELECT z FROM {t}"))
    assert stored < sum(len(zlib.compress(t.encode(), 6)) for t in whole.values())
    assert JN.prune_parts(con) == 0
    con.execute("DELETE FROM checkpoints WHERE step NOT LIKE 'd0.%'")
    con.execute("DELETE FROM steps WHERE step NOT LIKE 'd0.%'")
    assert JN.prune_parts(con) > 0
    assert all(JN.sha(JN.dumps(cp)) == shas[s] for s, _, cp in JN.checkpoints(con))


def test_code_not_on_main_is_kept_with_the_run(tmp_path):
    import subprocess
    root, other = tmp_path / "repo", tmp_path / "other"

    def git(*a, cwd=root):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *a], cwd=cwd, check=True,
                              capture_output=True, text=True).stdout
    (root / "cybertron2").mkdir(parents=True)
    (root / "cybertron2" / "a.py").write_text("a = 1\n")
    git("init", "-q")
    git("add", ".")
    git("commit", "-qm", "main")
    git("update-ref", "refs/remotes/origin/main", "HEAD")
    assert JN.code_changes(root)["patch"] == ""
    (root / "cybertron2" / "a.py").write_text("a = 2\n")
    git("commit", "-qam", "never pushed")
    (root / "cybertron2" / "a.py").write_text("a = 3\n")                       # not committed, and a file git does not know
    (root / "cybertron2" / "b.py").write_text("b = 1\n")
    code = JN.code_changes(root)
    git("clone", "-q", str(root), str(other), cwd=tmp_path)
    git("checkout", "-q", code["base"], cwd=other)
    subprocess.run(["git", "apply"], input=code["patch"], cwd=other, check=True, text=True)
    assert (other / "cybertron2" / "a.py").read_text() == "a = 3\n" and (other / "cybertron2" / "b.py").read_text() == "b = 1\n"
