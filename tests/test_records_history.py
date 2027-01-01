"""A thread's history in steps (WR-5): begun, written inside, read cold, mended, kept, and taken on without what was finished being touched. The models are
played by what they would answer. On a clone of a scratch repository; no network."""
import json
import os
import subprocess
import sys

import pytest
from test_records_agents import ROOT, clones, env, rec, sh  # noqa: F401
from test_records_threads import commit, item

sys.path.insert(0, os.path.join(ROOT, "tools"))
import records_history as Y  # noqa: E402

E = env("s1", RECORDS_AGENT="h")
STEP = {"title": "Lighting the hall", "for": "The hall was dark.", "changed": "People could see.", "moved_on": "The oil ran out."}


def steps(*firsts):
    return [{**STEP, "title": f"Step from {f}", "first": f, "moved_on": STEP["moved_on"] if f != firsts[-1] else ""} for f in firsts]


def choice(n, why="oil ran low", words="because the oil ran low early", why_n=None):
    return {"chose": "Candles are used.", "instead": "Oil.", "n": n, "why": why, "why_n": why_n or n, "words": words}


@pytest.fixture
def w(clones, tmp_path):  # noqa: F811
    one = clones[0]
    item(one, "W-7", state="active", created="2026-12-01")
    rec(one, E, "render")
    commit(one, "record W-7: begun\n\nThread: W-7", day="2026-12-01")
    for k in range(32):
        commit(one, f"build W-7: change {k} because the oil ran low early\n\nThread: W-7", day=f"2026-12-{2 + k // 4:02}", **{})
    sh(one, "git", "push", "-q", "origin", "HEAD:main")
    sh(one, "git", "fetch", "-q")
    return one


def history(w, d, *a, check=True):
    r = subprocess.run([sys.executable, "tools/records.py", "history", "W-7", "--dir", str(d), *a], cwd=w, env=E, capture_output=True, text=True)
    assert not check or r.returncode == 0, r.stdout + r.stderr
    return r.stdout + r.stderr


def answer(w, d, a, check=True):
    (d / "answer.json").write_text(json.dumps(a))
    return history(w, d, "--take", str(d / "answer.json"), check=check)


def heard(*ks, **bad):
    return {"steps": [{"step": k, "what_for": "light", "changed": "sight", "why_ended": "oil", "lost": bad.get(f"s{k}", [])} for k in ks]}


def begun(w, d):
    history(w, d)
    answer(w, d, {"aim": "Light.", "steps": steps(1, 12)})
    answer(w, d, {"steps": [{"step": 1, "start": "Dark.", "decisions": [choice(3)], "end": ""}, {"step": 2, "start": "", "decisions": [], "end": ""}]})
    return answer(w, d, heard(1, 2))


def test_a_history_is_begun_read_and_kept(w, tmp_path):
    out = begun(w, tmp_path)
    assert "2 steps, 2 of them written now; 1 decisions, 1 with their reason; a new reader could follow every step" in out
    page = rec(w, E, "open", "W-7", "steps")
    assert "1. Step from 1" in page and "still under way" in page and "Why:" not in page
    one = rec(w, E, "open", "W-7", "step", "1")
    assert "Candles are used. Instead of: Oil." in one and '"because the oil ran low early"' in one
    assert len([x for x in rec(w, E, "open", "W-7", "step", "1", "entries").split("\n") if x.startswith("  12-")]) == 11
    assert "history, 2 steps" in rec(w, E, "open", "W-7") and "has steps 1 to 2" in rec(w, E, "open", "W-7", "step", "9", check=False)
    text = (w / "docs/cybertron2/histories/W-7.md").read_text()
    assert "## In a minute" in text and "may be wrong" in text
    assert "up to date" in history(w, tmp_path / "b")


def test_a_reader_who_is_lost_sends_it_back_once_and_then_it_is_marked(w, tmp_path):
    history(w, tmp_path)
    answer(w, tmp_path, {"aim": "Light.", "steps": steps(1, 12)})
    answer(w, tmp_path, {"steps": [{"step": k, "start": "", "decisions": [], "end": ""} for k in (1, 2)]})
    assert "lost at: wick" in answer(w, tmp_path, heard(1, 2, s1=["wick"]))
    assert "lost at: wick" in (tmp_path / "task.md").read_text()
    assert "reader that has not seen them" in answer(w, tmp_path, {"aim": "Light.", "steps": [{"step": 1, **STEP, "title": "Mended"}]})
    out = answer(w, tmp_path, heard(1, 2, s1=["wick"]))
    assert "still unclear to a new reader: step 1" in out and "1. Mended" in rec(w, E, "open", "W-7", "steps") and "marked unclear" in rec(w, E, "open", "W-7", "steps")
    assert "unclear to a new reader in step 1" in rec(w, E, "flags", "W-7")


def test_it_goes_on_from_the_last_step_and_leaves_the_others_alone(w, tmp_path):
    begun(w, tmp_path)
    before = json.loads((w / "docs/cybertron2/histories/W-7.json").read_text())
    rec(w, E, "commit", "--type", "record", "--thread", "W-7", "-m", "kept")
    assert Y.load is not None and "is due" not in rec(w, E, "commit", "--type", "check", "--thread", "W-7", "-m", "x", "--body", "Cause: a", _code(w, "a"))
    rec(w, E, "turn", "W-7", "Selling candles", "--why", "there are more candles than the hall needs")
    assert "W-7's history is due: the thread has turned" in rec(w, E, "commit", "--type", "record", "--thread", "W-7", "-m", "turned")
    d = tmp_path / "on"
    history(w, d)
    es = (d / "entries.txt").read_text().strip().split("\n")
    assert "change 10 " not in es[0] and any("TURN: Selling candles" in x for x in es)               # only what follows the last finished step
    n = next(k for k, x in enumerate(es, 1) if "TURN:" in x)
    new = [{**s, "start": "", "decisions": [choice(n, "too many", "more candles than the hall needs")] if k else [], "end": ""} for k, s in enumerate(steps(1, n))]
    answer(w, d, {"aim": "Light.", "steps": new})
    assert (d / "ask.txt").read_text() == "Steps 2, 3\n"
    answer(w, d, heard(2, 3))
    after = json.loads((w / "docs/cybertron2/histories/W-7.json").read_text())
    assert len(after["steps"]) == 3 and after["steps"][0] == before["steps"][0]
    assert "more candles than the hall needs" in rec(w, E, "open", "W-7", "step", "3")


def _code(w, name):
    (w / f"cybertron2/{name}.py").write_text("x = 1\n")
    return f"cybertron2/{name}.py"


@pytest.mark.parametrize("a, says", [
    ({"aim": "x", "steps": steps(2, 5)}, "the first step begins at 1"), ({"aim": "x", "steps": steps(1, 99)}, "the last entry is"),
    ({"aim": "x", "steps": [{**STEP, "first": 1, "changed": "word " * 90}]}, "at most"), ({"aim": "x", "steps": [{**STEP, "first": 1, "for": "As W-28 says."}]}, "is in `for`"),
    ({"aim": "x", "steps": [{**STEP, "first": 1, "moved_on": ""}, {**STEP, "first": 3}]}, "the step has ended"), ({"aim": "", "steps": []}, "no steps")])
def test_what_is_sent_back(a, says):
    assert any(says in x for x in Y.check_steps(a, 30))


def test_a_reason_not_in_the_words_it_names_is_taken_out():
    es = [("a", "", "build", "Done because the oil ran low early.", True)]
    s = {"decisions": [choice(1), choice(1, words="the king wished it so"), choice(1, words="because the")]}
    wrong, thrown = Y.check_inside(s, es)
    assert not wrong and len(thrown) == 2 and [bool(x["why"]) for x in s["decisions"]] == [True, False, False]
    assert Y.check_inside({"decisions": [choice(7)]}, es)[0]


def test_work_filed_on_the_wrong_thread_is_put_right_and_threads_are_joined_by_what_names_them(w):
    item(w, "W-8", state="active", created="2026-12-01")
    c = commit(w, "build W-7: belongs to the other, see W-8\n\nThread: W-7") or sh(w, "git", "rev-parse", "HEAD")
    c = sh(w, "git", "rev-parse", "HEAD")[:8]
    assert "(W-8): 1: " in rec(w, E, "open", "W-7", "threads")
    rec(w, E, "place", c, "--on", "W-8", "--why", "it is the other's work")
    assert c in rec(w, E, "open", "W-8", "entries") and c not in rec(w, E, "open", "W-7", "entries", "all")
