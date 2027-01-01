"""B4-16: a journal write that fails (a full disk) is printed and passed over, and the day goes on. The step is left open, the questions
asked while it lasts are missing from the record, and going on from the last day marks the step aborted and wipes the count of failures.
Run from the repository's root. No model is called: the answers are written here. Prints STILL THERE or gone; --all shows the controls."""
import contextlib
import io
import json
import sqlite3
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import yaml

from cybertron2.engine import journal as JN
from cybertron2.engine import run as R
from cybertron2.infra import llm

SPEC = "cybertron2/specs/nutrition/eelmouth_small.yaml"
COMMIT, RESPONSE, CALL = JN.Journal.commit, JN.Journal.response, llm.call
people = []


def answer(backend, model, system, sent, schema, thinking_budget=0, attempts=None, **k):
    """Everyone tells every other person something, every morning; nobody does anything else."""
    out = {"why": "x", "actions": [], "tell": [{"to": n, "text": "the river is high"} for n in people], "memory": "a quiet day"}
    attempts.append({"ok": True, "raw": json.dumps(out), "error": None, "latency_s": 0.0})
    return out, None, {}


def play(full, stops=False):
    """Two days, the disk full from the commit of day 2's decisions until the third answer of its talk; then on to day 3."""
    spec = yaml.safe_load(Path(SPEC).read_text())
    spec["days"] = 2
    for n, a in spec["agents"].items():
        if a.get("model"):
            a["model"] = "claude-haiku-5-5"
    people[:] = [n for n, a in spec["agents"].items() if a.get("model")]
    d, state = Path(tempfile.mkdtemp(prefix="b416_")), {"full": False, "was": False, "n": 0}
    (d / "w.json").write_text(json.dumps(spec))

    def room(j, n):
        j.db.execute(f"PRAGMA max_page_count = {n}")

    def commit(j, *a, **k):
        if full and j.step == "d1.decide" and not state["was"]:
            state.update(full=True, was=True)
            room(j, 1)                                                      # sqlite takes the size it has: not a page more
        before = j.failures
        COMMIT(j, *a, **k)
        if stops and j.failures > before:                                   # the control: a commit that failed stops the run
            raise sqlite3.OperationalError(f"{j.step} could not be committed")

    def response(j, key, *a, **k):
        RESPONSE(j, key, *a, **k)
        state["n"] += key.startswith("d1.talk")
        if state["full"] and state["n"] >= 3:
            state["full"] = False
            room(j, 2**30)

    JN.Journal.commit, JN.Journal.response, llm.call = commit, response, answer
    R.day0_capacity = R.start_gate = lambda *a: {}                          # slow checks of a world before it starts, not the matter here
    said, run = io.StringIO(), d / "run"
    try:
        with contextlib.redirect_stdout(said):
            try:
                R.run(str(d / "w.json"), str(run), "claude_code", workers=1, ungated=True)
            except Exception as e:                                          # noqa: BLE001 (an engine that stops here is what is wanted)
                print("stopped:", repr(e)[:100])
                R.run(None, str(run), "claude_code", workers=1, mode="resume")
            fails = JN.read(run / "run.db", "SELECT value FROM meta WHERE key = 'journal_failures'")[0][0]
            R.run(None, str(run), "claude_code", workers=1, days=3, mode="resume_last")
    finally:
        JN.Journal.commit, JN.Journal.response, llm.call = COMMIT, RESPONSE, CALL
    q = lambda s: JN.read(run / "run.db", s)
    st = q("SELECT step, status FROM steps ORDER BY rowid")
    ok = {s for s, x in st if x == "committed"}
    passed = [(s, x) for i, (s, x) in enumerate(st) if s not in ok and any(y == "committed" for _, y in st[i + 1:])]
    asked = {s: n for s, n in q("SELECT step, COUNT(*) FROM requests WHERE step LIKE '%.talk.0' GROUP BY step")}
    turns = {(a, s.split(".")[1]): i for a, s, i in q("SELECT agent, step, idx FROM requests WHERE step LIKE 'd1.%' ORDER BY idx DESC")}
    had = [a for a in people if turns.get((a, "evening"), 0) - turns.get((a, "decide"), 0) == 2 and (a, "talk") not in turns]
    unrecorded = [a for a in had if not q(f"SELECT 1 FROM requests WHERE key = 'd1.talk.0.{a}.1'")]
    world = JN.checkpoint(run / "run.db", "d1.memory")["world"]
    return {"passed over, never committed": passed, "asked in the talk, by the record": asked,
            "asked, though the record lacks it": len(unrecorded), "failures counted before going on": fails,
            "and after": q("SELECT value FROM meta WHERE key = 'journal_failures'")[0][0],
            "said": [x[:90] for x in said.getvalue().splitlines() if x.startswith(("journal", "stopped"))]}, JN.sha(JN.dumps(world))


if __name__ == "__main__":
    bad, w1 = play(True)
    print(json.dumps(bad, indent=1))
    if "--all" in sys.argv:
        for title, k in (("the same, with room on the disk", {"full": False}), ("a full disk, but a failed commit stops the run", {"full": True, "stops": True})):
            r, w = play(**k)
            print(title, json.dumps(r, indent=1), "the same world after day 2:", w == w1)
    print("STILL THERE" if bad["passed over, never committed"] or bad["asked, though the record lacks it"] else "gone")
