"""Flags (WR-5): raised on a thread, seen by whoever works there, answered, settled, rejected and pooled. Two agents on two scratch clones."""
import subprocess
import sys

import pytest
from test_records_agents import clones, env, rec, sh  # noqa: F401
from test_records_threads import commit, item

A, B = env("s1"), env("s2")


def err(w, e, *a):
    r = subprocess.run([sys.executable, "tools/records.py", *a], cwd=w, env=e, capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


@pytest.fixture
def two(clones):  # noqa: F811
    """`asker` in one clone; `worker`, who has committed on W-1, in the other. Both know W-1, W-2 and L-1."""
    one, other = clones
    for i, k in (("W-1", {}), ("W-2", {}), ("L-1", {})):
        item(one, i, state="active" if i[0] == "W" else "open", created="2026-11-20", **k)
    rec(one, A, "render")
    commit(one, "record WR-5: items")
    sh(one, "git", "push", "-q", "origin", "HEAD:main")
    sh(other, "git", "pull", "-q", "origin", "main")
    rec(one, A, "whoami", "asker")
    rec(other, B, "whoami", "worker")
    commit(other, "build W-1: work\n\nAgent: worker\nThread: W-1")
    return one, other


def send(w, e):
    out = rec(w, e, "commit", "-m", "flags", "--type", "record")
    assert "landed" in out, out


def fresh(w):
    sh(w, "git", "fetch", "-q", "origin", "main")


def test_a_flag_reaches_whoever_is_on_the_thread_and_the_reply_comes_back(two):
    one, other = two
    assert rec(one, A, "flag", "W-1", "--line", "Does night work use up fuel for light?", "--evidence", "'tallow' in L-1") == "FD-1"
    send(one, A)
    assert "for you" in rec(one, A, "flags") and "FD-1" not in rec(one, A, "flags")             # its own is not news to it
    fresh(other)
    assert "1 new flag on W-1" in err(other, B, "find", "nothing")[2]                         # after any command, with no merge
    page = rec(other, B, "open", "W-1").split("\n")
    assert "FLAGS to answer, 1" in page[1] and "next word: whoever is on W-1" in page[2]
    assert "new flag" not in err(other, B, "find", "nothing")[2]                                # said once
    assert "next word: asker (D)" in rec(other, B, "reply", "FD-1", "Only outside the hearth's light. Do you mean indoors too?")
    send(other, B)
    fresh(one)
    assert "1 new flag on W-1" in err(one, A, "find", "nothing")[2]
    assert "next word: worker (E)" in rec(one, A, "reply", "FD-1", "Yes, indoors.")
    assert "indoors too?" in rec(one, A, "flags", "FD-1")


def test_a_thread_is_not_done_while_a_flag_is_unanswered(two):
    one, _ = two
    rec(one, A, "flag", "W-1", "--line", "A real worry", "--kind", "concern")
    rec(one, A, "flag", "W-1", "--line", "Only a note", "--kind", "note")
    for a in (("close", "W-1", "--by", "agent"), ("set", "W-1", "state=done")):
        code, _, e = err(one, A, *a)
        assert code and "FD-1" in e and "FD-2" not in e
    rec(one, A, "settle", "FD-1", "--why", "tallow is counted now")
    assert err(one, A, "close", "W-1", "--by", "agent")[0] == 0
    assert "tallow is counted now" in rec(one, A, "flags", "W-1")


def test_a_rejected_pair_is_not_raised_again(two):
    one, _ = two
    pair = ("--kind", "looks-like", "--line", "This may be the older idea", "--source", "returning ideas")
    rec(one, A, "flag", "W-1", "--about", "L-1", *pair)
    rec(one, A, "reject", "FD-1", "--why", "a different matter")
    code, out, _ = err(one, A, "flag", "W-1", "--about", "L-1", *pair)
    assert code and "FD-1 (rejected: a different matter)" in out
    assert "the returning ideas check: 1 raised; 1 rejected" in rec(one, A, "flags", "--sources")


def test_a_group_is_one_line_and_settled_together_and_there_is_no_cap(two):
    one, _ = two
    for k in range(12):
        rec(one, A, "flag", "W-1" if k % 2 else "W-2", "--line", f"about light {k}")
    assert "12 open flags in all" in rec(one, A, "flags", "--all")
    rec(one, A, "group", "light", *[f"FD-{k}" for k in range(1, 12)])
    out = rec(one, A, "flags", "--all")
    assert "group light, 11 flags on W-1, W-2" in out and out.count("\n") == 4
    rec(one, A, "settle", "light", "--why", "one rule for light")
    assert "1 open flag in all" in rec(one, A, "flags", "--all")


def test_a_flag_put_to_zach_waits_on_him_and_private_text_is_refused(two):
    one, _ = two
    rec(one, A, "flag", "W-1", "--line", "Which light?")
    rec(one, A, "settle", "FD-1", "--why", "his to choose", "--asked", "Q-1")
    assert "asked of Zach (Q-1)" in rec(one, A, "flags", "W-1")
    code, _, e = err(one, A, "flag", "W-1", "--line", "see /home/someone/notes.txt")
    assert code and "privacy" in e
    code, _, e = err(one, A, "flag", "W-1", "--line", "word " * 31)
    assert code and "30 words" in e


def test_a_flag_says_how_seriously_to_take_it(two):
    one, other = two
    rec(one, A, "flag", "W-1", "--about", "L-1", "--kind", "looks-like", "--tier", "context", "--line", "An older idea nearby")
    rec(one, A, "flag", "W-1", "--about", "W-2", "--kind", "looks-like", "--line", "The same idea")
    send(one, A)
    fresh(other)
    assert "1 new flag on W-1" in err(other, B, "find", "nothing")[2]                         # background is not news
    page = rec(other, B, "open", "W-1")
    assert page.index("compare, 1: open the older one") < page.index("context, 1: possible background")
    assert "never a question for Zach" in page and "no reply needed" in page
    assert err(one, A, "close", "W-1", "--by", "agent")[0] == 0                                # neither blocks
