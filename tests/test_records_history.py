"""A thread's history in chapters (WR-5): begun, written inside, read cold, mended, kept, and taken on without what was finished being touched. The models are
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


def chapters(*firsts):
    return [{**STEP, "title": f"Chapter from {f}", "first": f, "moved_on": STEP["moved_on"] if f != firsts[-1] else ""} for f in firsts]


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
    return {"chapters": [{"chapter": k, "what_for": "light", "changed": "sight", "why_ended": "oil", "lost": bad.get(f"s{k}", [])} for k in ks]}


def begun(w, d):
    history(w, d)
    answer(w, d, {"aim": "Light.", "chapters": chapters(1, 12)})
    answer(w, d, {"chapters": [{"chapter": 1, "start": "Dark.", "decisions": [choice(3)], "end": ""}, {"chapter": 2, "start": "", "decisions": [], "end": ""}]})
    return answer(w, d, heard(1, 2))


def test_a_history_is_begun_read_and_kept(w, tmp_path):
    out = begun(w, tmp_path)
    assert "2 chapters, 1 decisions, 1 with their reason; a new reader could follow every chapter" in out
    page = rec(w, E, "open", "W-7", "chapters")
    assert "1. Chapter from 1" in page and "still under way" in page and "Why:" not in page
    one = rec(w, E, "open", "W-7", "chapter", "1")
    assert "Candles are used. Instead of: Oil." in one and '"because the oil ran low early"' in one
    assert len([x for x in rec(w, E, "open", "W-7", "chapter", "1", "entries").split("\n") if x.startswith("  12-")]) == 11
    assert "history, 2 chapters" in rec(w, E, "open", "W-7") and "has chapters 1 to 2" in rec(w, E, "open", "W-7", "chapter", "9", check=False)
    text = (w / "docs/cybertron2/histories/W-7.md").read_text()
    assert "## In a minute" in text and "may be wrong" in text
    assert "every chapter that has ended has been read" in history(w, tmp_path / "b")


def test_a_reader_who_is_lost_sends_it_back_once_and_then_it_is_marked(w, tmp_path):
    history(w, tmp_path)
    answer(w, tmp_path, {"aim": "Light.", "chapters": chapters(1, 12)})
    answer(w, tmp_path, {"chapters": [{"chapter": k, "start": "", "decisions": [], "end": ""} for k in (1, 2)]})
    assert "lost at: wick" in answer(w, tmp_path, heard(1, 2, s1=["wick"]))
    assert "lost at: wick" in (tmp_path / "task.md").read_text()
    assert "a reader that has seen none of the work" in answer(w, tmp_path, {"aim": "Light.", "chapters": [{"chapter": 1, **STEP, "title": "Mended"}]})
    out = answer(w, tmp_path, heard(1, 2, s1=["wick"]))
    assert "still unclear to a new reader: chapter 1" in out and "1. Mended" in rec(w, E, "open", "W-7", "chapters") and "marked unclear" in rec(w, E, "open", "W-7", "chapters")
    assert "unclear to a new reader in chapter 1" in rec(w, E, "flags", "W-7")


NOW = {"title": "Lighting the hall", "for": "The hall was dark.", "changed": "People can see.", "decisions": [{"chose": "Candles are used.", "instead": "Oil.", "why": "oil is dear", "entry": ""}]}


def chapter(w, a, *more, check=True):
    (w / ".git/s.json").write_text(json.dumps(a))
    r = subprocess.run([sys.executable, "tools/records.py", "chapter", "W-7", ".git/s.json", *more], cwd=w, env=E, capture_output=True, text=True)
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
    form = rec(w, E, "chapter", "W-7")
    assert "has no history yet" in form and "You were there" in form and "Write this as JSON" in form
    assert "needs `aim`" in chapter(w, {"now": NOW}, check=False)
    assert "chapter 1 written" in chapter(w, {"aim": "Light.", "now": NOW})
    assert "earlier entries are not told here" in rec(w, E, "open", "W-7", "chapters")                  # an old thread's past is not made up
    work(w, 2, "more")
    form = rec(w, E, "chapter", "W-7")
    assert "Candles are used. Why: oil is dear" in form and "more 1" in form and "change 2" not in form
    first = sh(w, "git", "rev-parse", "HEAD")
    out = chapter(w, {"now": {"decisions": []}, "ended": "There are more candles than the hall needs.", "left": "Nothing", "next": {"title": "Selling candles", "for": "There is a surplus.", "from": first}})
    assert "chapter 1 written, and chapter 2 begun: Selling candles" in out
    h = kept(w)
    assert [s["title"] for s in h["chapters"]] == ["Lighting the hall", "Selling candles"] and len(h["chapters"][0]["decisions"]) == 1
    assert "more 1" in rec(w, E, "open", "W-7", "chapter", "2", "entries") and "more 1" not in rec(w, E, "open", "W-7", "chapter", "1", "entries")
    assert "nobody has read it cold" in rec(w, E, "commit", "--type", "record", "--thread", "W-7", "-m", "kept")
    before = h["chapters"][0]
    chapter(w, {"now": {"changed": "Half are sold.", "decisions": []}})
    assert kept(w)["chapters"][0] == before                                                           # what has ended is not written again


def test_a_step_its_agent_wrote_is_read_cold_and_said_again_once(w, tmp_path):
    work(w, 3)
    chapter(w, {"aim": "Light.", "now": NOW, "ended": "Done.", "left": "Nothing", "next": {"title": "Selling", "for": "A surplus."}})
    history(w, tmp_path)
    assert (tmp_path / "ask.txt").read_text() .startswith("Chapters 1, as")
    out = answer(w, tmp_path, heard(1, s1=["wick"]))
    assert "not clear" in out and "--mend 1" in out and "unclear" not in kept(w)["chapters"][0]
    chapter(w, {"changed": "People can see at night."}, "--mend", "1")
    history(w, tmp_path)
    answer(w, tmp_path, heard(1))
    assert kept(w)["chapters"][0]["read"] is True and "People can see at night." in rec(w, E, "open", "W-7", "chapters")
    assert "every chapter that has ended has been read" in history(w, tmp_path)


def test_a_step_is_sent_back_when_too_much_or_not_there(w):
    work(w, 3)
    many = [{"chose": f"Choice {k}.", "why": ""} for k in range(6)]
    assert "at most 5" in chapter(w, {"aim": "x", "now": {**NOW, "decisions": many}}, check=False)
    assert "is no entry of W-7" in chapter(w, {"aim": "x", "now": {**NOW, "decisions": [{"chose": "a", "why": "", "entry": "abcdef12"}]}}, check=False)
    assert "needs a title" in chapter(w, {"aim": "x", "now": NOW, "ended": "Done.", "left": "Nothing", "next": {}}, check=False)
    assert not (w / "docs/cybertron2/histories/W-7.json").exists()
    chapter(w, {"aim": "x", "now": {**NOW, "from": "start"}})
    assert "not told here" not in rec(w, E, "open", "W-7", "chapters")


# ---------------------------------------------------------------------- before the context is summarised
def hook(w, what, **kw):
    r = subprocess.run([sys.executable, "tools/records_hooks.py", what], cwd=w, env=E, capture_output=True, text=True, input=json.dumps({"session_id": "a", "trigger": "auto", **kw}))
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout) if r.stdout.strip() else {}


def test_a_summary_waits_until_the_step_is_written(w):
    work(w, 3)
    assert hook(w, "before-summary")["decision"] == "block"
    say = hook(w, "before-summary-tell")["hookSpecificOutput"]["additionalContext"]
    assert "records.py chapter W-7" in say and hook(w, "before-summary-tell") == {}                      # said once
    assert hook(w, "before-summary")["decision"] == "block"
    chapter(w, {"aim": "Light.", "now": NOW})
    assert hook(w, "before-summary") == {} and "was summarised before" not in rec(w, E, "brief")
    assert hook(w, "before-summary") == {}                                                           # nothing new since
    work(w, 3, "later")
    assert hook(w, "before-summary")["decision"] == "block"
    rec(w, E, "chapter", "W-7", "--same")
    assert hook(w, "before-summary") == {}


def test_a_summary_is_not_held_for_ever_nor_when_it_need_not_be(w):
    assert hook(w, "before-summary") == {}                                                           # no work of its own
    work(w, 3)
    assert hook(w, "before-summary", trigger="manual") == {} and hook(w, "before-summary", agent_id="x") == {}
    assert [bool(hook(w, "before-summary")) for _ in range(9)] == [True] * 8 + [False]
    assert "summarised before W-7's chapter was written" in rec(w, E, "brief")
    chapter(w, {"aim": "Light.", "now": NOW})
    assert "summarised before" not in rec(w, E, "brief")
    r = subprocess.run([sys.executable, "tools/records_hooks.py", "before-summary"], cwd=w, env=E, capture_output=True, text=True, input="not json")
    assert r.returncode == 0 and r.stdout == ""


@pytest.mark.parametrize("a, says", [
    ({"aim": "x", "chapters": chapters(2, 5)}, "the first chapter begins at 1"), ({"aim": "x", "chapters": chapters(1, 99)}, "the last entry is"),
    ({"aim": "x", "chapters": [{**STEP, "first": 1, "changed": "word " * 90}]}, "at most"), ({"aim": "x", "chapters": [{**STEP, "first": 1, "for": "As W-28 says."}]}, "is in `for`"),
    ({"aim": "x", "chapters": [{**STEP, "first": 1, "moved_on": ""}, {**STEP, "first": 3}]}, "the chapter has ended"), ({"aim": "", "chapters": []}, "no chapters")])
def test_what_is_sent_back(a, says):
    assert any(says in x for x in Y.check_chapters(a, 30))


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


# ---------------------------------------------------------------------- chapters made one; choices and decisions that no longer hold
def decision(w, i, text, day, **kw):
    item(w, i, kind="decision", state="live", parent='["W-7"]', created=day, body=text, **kw)


def told(w, *ends):
    chapter(w, {"aim": "Light.", "now": {**NOW, "from": "start"}})
    for k, title in enumerate(ends):
        work(w, 1, f"part{k}x")
        chapter(w, {"now": {"decisions": []}, "ended": "The purpose changed.", "left": "Nothing", "next": {"title": title, "for": "It was needed."}})
        chapter(w, {"now": {"changed": "It is there.", "decisions": [{"chose": f"{title} is done.", "why": ""}]}})


def test_the_last_chapters_are_made_one_and_those_further_back_are_not(w):
    told(w, "Wax", "Wicks", "Selling")
    assert "two or three of the last" in chapter(w, {"title": "x"}, "--merge", "1-2", check=False)
    chapter(w, {"title": "Making candles", "for": "Candles were needed.", "changed": "There are candles.", "keep": ["3.1"]}, "--merge", "2-3")
    h = kept(w)
    assert [s["title"] for s in h["chapters"]] == ["Lighting the hall", "Making candles", "Selling"] and [x["chose"] for x in h["chapters"][1]["decisions"]] == ["Wicks is done."]
    assert h["chapters"][1]["moved_on"] == "The purpose changed." and h["chapters"][1]["read"] is False
    es = rec(w, E, "open", "W-7", "chapter", "2", "entries")
    assert "part1x 0" in es and "part2x 0" in es and "part0x 0" not in es


def test_a_choice_done_away_with_says_so_and_its_number_follows_a_merge(w):
    told(w, "Wax", "Selling")
    chapter(w, {"now": {"decisions": [{"chose": "Tallow is used.", "why": "", "replaces": "2.1"}]}})
    assert "[NO LONGER: replaced by 3.2] Wax is done" in rec(w, E, "open", "W-7", "chapter", "2").replace("Wax is done. [NO LONGER: replaced by 3.2]", "[NO LONGER: replaced by 3.2] Wax is done")
    assert "there is no choice 9.9" in chapter(w, {"now": {"decisions": [{"chose": "x", "why": "", "replaces": "9.9"}]}}, check=False)
    chapter(w, {"title": "Candles", "for": "Light.", "changed": "There are candles."}, "--merge", "2-3")
    assert kept(w)["chapters"][1]["decisions"][0]["replaced_by"] == "2.3"


def test_a_recorded_decision_is_shown_as_it_now_stands(w):
    decision(w, "DZ-1", "**title of DZ-1**: Candles light the hall", "2026-12-20")
    chapter(w, {"aim": "Light.", "now": {**NOW, "from": "start", "decisions": [{"entry": "DZ-1", "why": "oil is dear"}]}})
    assert "Candles light the hall" in rec(w, E, "open", "W-7", "chapter", "1")
    decision(w, "DZ-2", "**Lamps light the hall, candles the stairs**", "2026-12-28")
    assert "only another recorded decision" in chapter(w, {"now": {"decisions": [{"chose": "x", "why": "", "replaces": "DZ-1"}]}}, check=False)
    rec(w, E, "replaced", "DZ-1", "--by", "DZ-2", "--part", "candles in the hall")
    assert "[partly replaced by DZ-2: candles in the hall]" in rec(w, E, "open", "W-7", "chapter", "1")
    assert "partly replaced by DZ-2" in (w / "docs/cybertron2/histories/W-7.md").read_text()          # the page follows the record
    rec(w, E, "replaced", "DZ-1", "--by", "DZ-2")
    assert "NO LONGER: " in rec(w, E, "open", "W-7", "chapter", "1")
    now = rec(w, E, "open", "W-7", "now")
    assert "it holds (1)" in now and "Lamps light" in now and "Candles light the hall" not in now


def test_open_items_on_no_thread_are_put_on_theirs_as_a_guess_that_can_be_taken_back(w, tmp_path):
    for i, text in (("L-1", "**Wax keeps in the cold** Done 3 Nov: wax keeps"), ("L-2", "**Wicks of flax**"), ("L-3", "**Bridges over the ford**"), ("L-4", "**Lamps at sea**")):
        item(w, i, text, state="open", created="2026-12-01")
    item(w, "W-8", "**Sea lights**, from L-4", state="active", created="2026-12-01", title="Sea lights")
    rec(w, E, "loose", "--dir", str(tmp_path))
    key = json.loads((tmp_path / "key.json").read_text())
    n, t = {i: k for k, i in key["n"].items()}, {i: k for k, i in key["t"].items()}
    rows = [{"n": n[i], "thread": "none", "sure": "high", "why": ""} for i in n if i != "L-1"]
    a = tmp_path / "answers.jsonl"
    a.write_text("\n".join(map(json.dumps, rows)))
    r = subprocess.run([sys.executable, "tools/records.py", "loose", "--take", str(a), "--dir", str(tmp_path)], cwd=w, env=E, capture_output=True, text=True)
    assert r.returncode == 1 and "no answer on L-1" in r.stdout
    put = {"L-1": ("W-7", "high"), "L-2": ("W-7", "medium"), "L-3": ("W-7", "low")}
    rows = [{"n": n[i], "thread": t[put[i][0]] if i in put else "none", "sure": put.get(i, ("", "high"))[1], "why": "x", "over": "Done 3 Nov: wax keeps" if i == "L-1" else ""} for i in n]
    a.write_text("\n".join(map(json.dumps, rows)))
    out = rec(w, E, "loose", "--take", str(a), "--dir", str(tmp_path))
    assert "3 on a thread" in out and "1 say themselves that they are done" in out
    now = rec(w, E, "open", "W-7", "now")
    assert "(L-1, by a guess)" in now and "(L-2, by a guess)" in now and "L-3" not in now              # a weak guess is left out
    assert "(L-4, by a guess)" in rec(w, E, "open", "W-8", "now")                                     # the thread names it itself
    rec(w, E, "place", "L-1", "--on", "none", "--why", "not its work")
    rec(w, E, "place", "L-2", "--on", "W-8", "--why", "it is theirs")
    assert "L-1" not in rec(w, E, "open", "W-7", "now") and "(L-2)" in rec(w, E, "open", "W-8", "now")


def test_a_finished_chapter_says_what_it_left(w):
    chapter(w, {"aim": "Light.", "now": NOW})
    end = {"now": {"decisions": []}, "ended": "The hall is lit.", "next": {"title": "Selling candles", "for": "There is a surplus."}}
    assert "needs `left`" in chapter(w, end, check=False)
    assert "at most 50" in chapter(w, {**end, "left": "wax " * 51}, check=False)
    chapter(w, {**end, "left": "Lamps for the stairs: no oil could be had."})
    assert "Planned and left: Lamps for the stairs" in sh(w, sys.executable, "tools/records.py", "open", "W-7", "chapter", "1", e=E)
