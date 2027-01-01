"""The now page (WR-3, WR-5): worked out from events and never kept up by hand. On a clone of a scratch repository; GitHub is played by a script."""
import json
import os
import subprocess
import sys

import pytest
from test_records_agents import ROOT, clones, env, rec, sh  # noqa: F401
from test_records_threads import commit, item

sys.path.insert(0, os.path.join(ROOT, "tools"))
import records_now as N  # noqa: E402

E = env("s1", RECORDS_AGENT="h")


@pytest.fixture
def w(clones):  # noqa: F811
    one = clones[0]
    item(one, "W-7", state="active", created="2026-12-01", next="Zach says whether to buy candles")
    item(one, "Q-5", state="open", created="2026-12-02", owner="h", parent='["W-7"]')
    item(one, "O-3", state="open", created="2026-12-02", owner="h")
    rec(one, E, "render")
    commit(one, "record W-7: begun\n\nThread: W-7", day="2026-12-01")
    sh(one, "git", "push", "-q", "origin", "HEAD:main")
    sh(one, "git", "fetch", "-q")
    return one


def read(w, *a, gh=None):
    e = dict(E)
    if gh is not None:
        d = os.path.join(w, ".git", "bin")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "gh"), "w") as f:
            f.write(f"#!/bin/sh\ncase \"$2\" in *check-runs*) echo '{json.dumps(gh[1])}';; *) echo '{json.dumps(gh[0])}';; esac\n")
        os.chmod(f.name, 0o755)
        e["PATH"] = d + os.pathsep + e["PATH"]
    return subprocess.run([sys.executable, "tools/records.py", "open", *a], cwd=w, env=e, capture_output=True, text=True, check=True).stdout


def work(w, branch, name="tools/wick.py", said="cut the wicks"):
    sh(w, "git", "checkout", "-q", "-b", branch, "origin/main")
    os.makedirs(os.path.dirname(os.path.join(w, name)), exist_ok=True)
    open(os.path.join(w, name), "w").write(said)
    commit(w, f"build W-7: {said}\n\nAgent: h\nThread: W-7", day="2026-12-05")
    sh(w, "git", "push", "-q", "origin", branch)
    sh(w, "git", "checkout", "-q", "-")


def note(w, text, day):
    p = os.path.join(w, "docs/cybertron2/items/W-7.md")
    s = open(p).read().split("\n")
    open(p, "w").write("\n".join(f"next: {json.dumps(text)}" if x.startswith("next:") else x for x in s))
    commit(w, "record W-7: the plan\n\nThread: W-7", day=day)


def test_work_in_flight_is_found_from_the_trailers(w):
    assert "no code of this thread is off main" in read(w, "W-7", "now", gh=([], {}))
    work(w, "claude/wicks")
    out = read(w, "W-7", "now", gh=([], {}))
    assert "claude/wicks: 1 commit of code not on main; the last 5 Dec by h, \"cut the wicks\"; no pull request open" in out
    pull = {"number": 12, "draft": False, "created_at": "2026-12-06T10:00:00Z", "title": "Wicks", "head": {"ref": "claude/wicks", "sha": "abc"}}
    run = {"name": "unit", "status": "completed", "conclusion": "failure"}
    assert "pull request 12, open since 6 Dec, checks failed: unit" in read(w, "W-7", "now", gh=([pull], {"check_runs": [run]}))
    sh(w, "git", "push", "-q", "origin", "claude/wicks:main")
    sh(w, "git", "fetch", "-q")
    assert "no code of this thread is off main" in read(w, "W-7", "now", gh=([], {}))


def test_it_says_so_when_github_cannot_be_asked(w):
    assert "GitHub could not be asked" in read(w, "W-7", "now")


def test_what_waits_has_who_and_since_when(w):
    out = read(w, "W-7", "now", gh=([], {}))
    assert "(Q-5): asked by h, since 2 Dec" in out
    assert "its next note waits on Zach, and names no open question" in out


def test_the_next_note_has_its_date_and_what_is_over_since(w):
    note(w, "Zach answers Q-5, then buy the candles by the gross", "2026-12-10")
    p = os.path.join(w, "docs/cybertron2/items/Q-5.md")
    s = open(p).read().replace("state: open", "state: closed")
    open(p, "w").write(s)
    commit(w, "record W-7: answered\n\nThread: W-7", day="2026-12-12")
    out = read(w, "W-7", "now", gh=([], {}))
    assert "The next note, written 10 Dec, 1 entry ago (what was thought then, not a state): Zach answers Q-5" in out
    assert "over since it was written: Q-5 answered 12 Dec" in out


def test_past_plans_join_rewordings_and_never_guess_an_end(w):
    note(w, "Melt the tallow in the great kitchen cauldron", "2026-12-08")
    note(w, "Melt the tallow slowly in the great kitchen cauldron", "2026-12-09")
    out = read(w, "W-7", "plans")
    assert "W-7: 2 plans in 3 wordings" in out
    assert out.index("slowly in the great") < out.index("whether to buy candles")
    assert "What became of it: unknown" in out


def test_a_wait_on_zach_needs_something_to_answer():
    items = {"Q-1": {"kind": "ask", "state": "open"}, "Q-2": {"kind": "ask", "state": "closed"}}
    for text, bad in (("Zach: stop here or play on", True), ("Waiting on Zach", True), ("Zach on whether to stop (Q-1)", False), ("Zach on whether to stop (Q-2)", True),
                      ("Pull request 12 waits for Zach", False), ("Paused (Zach, 27 Dec)", False), ("Stopped at Zach's word", False), ("Build the kiln", False)):
        assert N.no_question("W-7", text, items) is bad, text


def test_a_commit_says_a_wait_on_zach_names_no_question(w):
    rec(w, E, "set", "W-7", "next=Zach to say which wax")
    out = rec(w, E, "commit", "--type", "record", "--thread", "W-7", "-m", "The wax")
    out = out if isinstance(out, str) else out.stdout
    assert "W-7's next note waits on Zach and names no open question" in out and "(Q-5)" in out
    rec(w, E, "set", "W-7", "next=Zach to say which wax (Q-5)")
    out = rec(w, E, "commit", "--type", "record", "--thread", "W-7", "-m", "The wax, named")
    assert "names no open question" not in (out if isinstance(out, str) else out.stdout)


def test_an_offer_shows_whose_next_step_it_is(w):
    assert "the next step of: no thread" in read(w, "O-3") and "(O-3)" in read(w, "offers")
    note(w, "Take up the offer of beeswax (O-3)", "2026-12-08")
    assert "(W-7)" in read(w, "O-3") and "(O-3)" not in read(w, "offers")


def test_it_stays_short_on_a_thread_with_much_under_it(w):
    for k in range(1, 15):
        item(w, f"D2-{k}", f"**Candle {k} is dipped twice. {'It is long in the telling. ' * 30}**", state="live", created="2026-12-02", parent='["W-7"]')
        item(w, f"L-{k}", state="open", created="2026-12-02", parent='["W-7"]', title=f"Candle stand {k} " + "of oak and iron " * 9)
        item(w, f"Q-{k + 5}", state="open", created="2026-12-03", owner="h", parent='["W-7"]')
    out = read(w, "W-7", "now", gh=([], {}))
    assert len(out.split()) < 330 and "11 more: open W-7 links" in out and "Put off (14): Candle stand" in out and "10 more, all later" in out
    assert "Candle 1 is dipped twice" in out or "is dipped twice (D2-" in out
