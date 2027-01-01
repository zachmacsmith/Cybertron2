"""A thread's history in steps (WR-5): begun, written inside, read cold, mended, kept, and taken on without what was finished being touched. The models are
played by what they would answer. On a clone of a scratch repository; no network."""
import datetime as dt
import itertools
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
    assert "2 steps, 1 decisions, 1 with their reason; a new reader could follow every step" in out
    page = rec(w, E, "open", "W-7", "steps")
    assert "1. Step from 1" in page and "still under way" in page and "Why:" not in page
    one = rec(w, E, "open", "W-7", "step", "1")
    assert "Candles are used. Instead of: Oil." in one and '"because the oil ran low early"' in one
    assert len([x for x in rec(w, E, "open", "W-7", "step", "1", "entries").split("\n") if x.startswith("  12-")]) == 11
    assert "history, 2 steps" in rec(w, E, "open", "W-7") and "has steps 1 to 2" in rec(w, E, "open", "W-7", "step", "9", check=False)
    text = (w / "docs/cybertron2/histories/W-7.md").read_text()
    assert "## In a minute" in text and "may be wrong" in text
    assert "every step that has ended has been read" in history(w, tmp_path / "b")


def test_a_reader_who_is_lost_sends_it_back_once_and_then_it_is_marked(w, tmp_path):
    history(w, tmp_path)
    answer(w, tmp_path, {"aim": "Light.", "steps": steps(1, 12)})
    answer(w, tmp_path, {"steps": [{"step": k, "start": "", "decisions": [], "end": ""} for k in (1, 2)]})
    assert "lost at: wick" in answer(w, tmp_path, heard(1, 2, s1=["wick"]))
    assert "lost at: wick" in (tmp_path / "task.md").read_text()
    assert "a reader that has seen none of the work" in answer(w, tmp_path, {"aim": "Light.", "steps": [{"step": 1, **STEP, "title": "Mended"}]})
    out = answer(w, tmp_path, heard(1, 2, s1=["wick"]))
    assert "still unclear to a new reader: step 1" in out and "1. Mended" in rec(w, E, "open", "W-7", "steps") and "marked unclear" in rec(w, E, "open", "W-7", "steps")
    assert "unclear to a new reader in step 1" in rec(w, E, "flags", "W-7")


NOW = {"title": "Lighting the hall", "for": "The hall was dark.", "changed": "People can see.", "decisions": [{"chose": "Candles are used.", "instead": "Oil.", "why": "oil is dear", "entry": ""}]}


def step(w, a, *more, check=True):
    (w / ".git/s.json").write_text(json.dumps(a))
    r = subprocess.run([sys.executable, "tools/records.py", "step", "W-7", ".git/s.json", *more], cwd=w, env=E, capture_output=True, text=True)
    assert not check or r.returncode == 0, r.stdout + r.stderr
    return r.stdout + r.stderr


MINUTE = itertools.count(1)


def work(w, n, what="change"):
    """Commits by the agent at work, a minute apart."""
    for k in range(n):
        at = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=600 - next(MINUTE))).strftime("%Y-%m-%dT%H:%M:00Z")
        (w / f"cybertron2/{what}{k}.py").write_text(f"x = '{what}{k}'\n")
        rec(w, {**E, "GIT_AUTHOR_DATE": at, "GIT_COMMITTER_DATE": at}, "commit", "--type", "build", "--thread", "W-7", "-m", f"{what} {k}", f"cybertron2/{what}{k}.py")


def kept(w):
    return json.loads((w / "docs/cybertron2/histories/W-7.json").read_text())


def test_the_agent_at_work_begins_goes_on_and_ends_a_step(w):
    work(w, 3)
    form = rec(w, E, "step", "W-7")
    assert "has no history yet" in form and "You were there" in form and "Write this as JSON" in form
    assert "needs `aim`" in step(w, {"now": NOW}, check=False)
    assert "step 1 written" in step(w, {"aim": "Light.", "now": NOW})
    assert "earlier entries are not told here" in rec(w, E, "open", "W-7", "steps")                  # an old thread's past is not made up
    work(w, 2, "more")
    form = rec(w, E, "step", "W-7")
    assert "Candles are used. Why: oil is dear" in form and "more 1" in form and "change 2" not in form
    first = sh(w, "git", "rev-parse", "HEAD")
    out = step(w, {"now": {"decisions": []}, "ended": "There are more candles than the hall needs.", "next": {"title": "Selling candles", "for": "There is a surplus.", "from": first}})
    assert "step 1 written, and step 2 begun: Selling candles" in out
    h = kept(w)
    assert [s["title"] for s in h["steps"]] == ["Lighting the hall", "Selling candles"] and len(h["steps"][0]["decisions"]) == 1
    assert "more 1" in rec(w, E, "open", "W-7", "step", "2", "entries") and "more 1" not in rec(w, E, "open", "W-7", "step", "1", "entries")
    assert "nobody has read it cold" in rec(w, E, "commit", "--type", "record", "--thread", "W-7", "-m", "kept")
    before = h["steps"][0]
    step(w, {"now": {"changed": "Half are sold.", "decisions": []}})
    assert kept(w)["steps"][0] == before                                                           # what has ended is not written again


def test_a_step_its_agent_wrote_is_read_cold_and_said_again_once(w, tmp_path):
    work(w, 3)
    step(w, {"aim": "Light.", "now": NOW, "ended": "Done.", "next": {"title": "Selling", "for": "A surplus."}})
    history(w, tmp_path)
    assert (tmp_path / "ask.txt").read_text() .startswith("Steps 1, as")
    out = answer(w, tmp_path, heard(1, s1=["wick"]))
    assert "not clear" in out and "--mend 1" in out and "unclear" not in kept(w)["steps"][0]
    step(w, {"changed": "People can see at night."}, "--mend", "1")
    history(w, tmp_path)
    answer(w, tmp_path, heard(1))
    assert kept(w)["steps"][0]["read"] is True and "People can see at night." in rec(w, E, "open", "W-7", "steps")
    assert "every step that has ended has been read" in history(w, tmp_path)


def test_a_step_is_sent_back_when_too_much_or_not_there(w):
    work(w, 3)
    many = [{"chose": f"Choice {k}.", "why": ""} for k in range(6)]
    assert "at most 5" in step(w, {"aim": "x", "now": {**NOW, "decisions": many}}, check=False)
    assert "is no entry of W-7" in step(w, {"aim": "x", "now": {**NOW, "decisions": [{"chose": "a", "why": "", "entry": "abcdef12"}]}}, check=False)
    assert "needs a title" in step(w, {"aim": "x", "now": NOW, "ended": "Done.", "next": {}}, check=False)
    assert not (w / "docs/cybertron2/histories/W-7.json").exists()
    step(w, {"aim": "x", "now": {**NOW, "from": "start"}})
    assert "not told here" not in rec(w, E, "open", "W-7", "steps")


# ---------------------------------------------------------------------- before the context is summarised
def hook(w, what, **kw):
    r = subprocess.run([sys.executable, "tools/records_hooks.py", what], cwd=w, env=E, capture_output=True, text=True, input=json.dumps({"session_id": "a", "trigger": "auto", **kw}))
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout) if r.stdout.strip() else {}


def test_a_summary_waits_until_the_step_is_written(w):
    work(w, 3)
    assert hook(w, "before-summary")["decision"] == "block"
    say = hook(w, "before-summary-tell")["hookSpecificOutput"]["additionalContext"]
    assert "records.py step W-7" in say and hook(w, "before-summary-tell") == {}                      # said once
    assert hook(w, "before-summary")["decision"] == "block"
    step(w, {"aim": "Light.", "now": NOW})
    assert hook(w, "before-summary") == {} and "was summarised before" not in rec(w, E, "brief")
    assert hook(w, "before-summary") == {}                                                           # nothing new since
    work(w, 3, "later")
    assert hook(w, "before-summary")["decision"] == "block"
    rec(w, E, "step", "W-7", "--same")
    assert hook(w, "before-summary") == {}


def test_a_summary_is_not_held_for_ever_nor_when_it_need_not_be(w):
    assert hook(w, "before-summary") == {}                                                           # no work of its own
    work(w, 3)
    assert hook(w, "before-summary", trigger="manual") == {} and hook(w, "before-summary", agent_id="x") == {}
    assert [bool(hook(w, "before-summary")) for _ in range(9)] == [True] * 8 + [False]
    assert "summarised before W-7's step was written" in rec(w, E, "brief")
    step(w, {"aim": "Light.", "now": NOW})
    assert "summarised before" not in rec(w, E, "brief")
    r = subprocess.run([sys.executable, "tools/records_hooks.py", "before-summary"], cwd=w, env=E, capture_output=True, text=True, input="not json")
    assert r.returncode == 0 and r.stdout == ""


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
