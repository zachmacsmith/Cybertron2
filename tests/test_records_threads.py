"""Threads as histories (WR-5): entries from git and the items, copies joined, state worked out and shown where the typed one differs.
Played on a scratch clone."""
import os

import pytest
from test_records_agents import clones, env, rec, sh  # noqa: F401

ME = env("s1")


def item(w, i, body="", **f):
    kind = {"W": "thread", "Q": "ask", "D": "decision", "O": "offer", "L": "deferred"}[i[0]]
    head = "\n".join(f"{k}: {v}" for k, v in {"id": i, "kind": kind, "title": f"title of {i}", "seq": 1, **f}.items())
    (w / f"docs/cybertron2/items/{i}.md").write_text(f"---\n{head}\n---\n{body}\n")


def commit(w, msg, day="2026-11-25", **files):
    for p, t in files.items():
        p = w / p.replace("__", "/")
        os.makedirs(p.parent, exist_ok=True)
        p.write_text(t)
    sh(w, "git", "add", "-A")
    sh(w, "git", "commit", "-q", "--allow-empty", "-m", msg, e={**env("x"), "GIT_AUTHOR_DATE": f"{day}T10:00:00Z"})
    return sh(w, "git", "rev-parse", "HEAD")[:8]


@pytest.fixture
def one(clones):  # noqa: F811
    w = clones[0]
    item(w, "W-1", state="active", created="2026-11-20", next="Zach answers Q-1")
    item(w, "Q-1", state="open", created="2026-11-20", parent='["W-1"]')
    item(w, "W-2", state="active", created="2026-11-20", next="see Q-2")
    item(w, "Q-2", state="closed", created="2026-11-20")
    item(w, "W-3", state="queued", created="2026-11-20", next='"Done 25 Nov: all of it"')
    item(w, "W-4", state="active", created="2026-11-20")
    item(w, "D2-1", "**The hearth burns wood**", state="live", created="2026-11-20", parent='["W-1"]',
         source='conversation (20 Nov: "burn wood")')
    item(w, "D2-10", "**Another**", state="live", created="2026-11-20")
    return w


def q(w, sql):
    return [tuple(x.split("\t")) for x in rec(w, ME, "sql", sql).split("\n")[1:-1]]


def test_entries_are_placed_and_copies_are_one(one):
    a = commit(one, "build W-1: the hearth\n\nAs D2-1 says.\n\nAgent: a\nThread: W-1", **{"cybertron2__hearth.py": "BURNS = 1\n"})
    b = commit(one, "a hearth fix with no thread", "2026-11-26", **{"cybertron2__hearth.py": "BURNS = 1\nX = 2\n"})
    old = commit(one, "from before the thread", "2026-10-01", **{"cybertron2__hearth.py": "BURNS = 1\nX = 3\n"})
    sh(one, "git", "checkout", "-q", "-b", "copy", "HEAD~3")   # a rebased copy and a landed one
    sh(one, "git", "cherry-pick", a)
    commit(one, f"build W-1: the hearth\n\nThread: W-1\nLanded-From: {sh(one, 'git', 'rev-parse', a)}", "2026-11-28")
    got = {i: (t, p) for i, t, p in q(one, "select id, thread, placed from entries where placed!='item' and type='build'")}
    assert got[a] == ("W-1", "trailer") and got[b] == ("W-1", "files") and got[old][1] == "none"
    assert q(one, "select count(*) from entries where line='the hearth'") == [("1",)]
    assert "~build: a hearth fix" in rec(one, ME, "open", "W-1")


def test_state_is_worked_out_and_shown_where_the_record_differs(one):
    for t in ("W-1", "W-2", "W-3"):
        commit(one, f"build {t}: work on {t}\n\nThread: {t}")
    got = dict(q(one, "select id, state from threads where id like 'W-_'"))
    assert got == {"W-1": "waiting", "W-2": "ready", "W-3": "done", "W-4": "not begun"}
    out = rec(one, ME, "status", "--differ")
    assert "(W-1): says active, is waiting: on Q-1" in out and "(W-3): says queued, is done" in out
    sh(one, "git", "commit", "-q", "--allow-empty", "-m", "build W-4: today\n\nThread: W-4")
    assert dict(q(one, "select id, state from threads where id='W-4'")) == {"W-4": "active"}       # rebuilt when git moved
    assert "(W-4)" not in rec(one, ME, "status", "--differ")


def test_a_thread_on_another_branch_alone_is_found(one):
    commit(one, "record W-1: items")
    sh(one, "git", "checkout", "-q", "-b", "claude/other")
    item(one, "W-9", state="active", created="2026-12-01")
    commit(one, "record W-9: opened\n\nThread: W-9")
    sh(one, "git", "push", "-q", "origin", "claude/other")
    sh(one, "git", "checkout", "-q", "claude/one")
    assert "only on the branch claude/other" in rec(one, ME, "open", "W-9")


def test_why_goes_from_a_line_to_zachs_words(one):
    commit(one, "build W-1: the hearth\n\nAs D2-1 says.\n\nThread: W-1", **{"cybertron2__hearth.py": "BURNS = 1\n"})
    for x in ("cybertron2/hearth.py:1", "BURNS"):
        out = rec(one, ME, "why", x)
        assert "the hearth" in out and "(W-1)" in out and "burn wood" in out, out
    assert "built or used in" in rec(one, ME, "why", "D2-1") and "built or used in" not in rec(one, ME, "why", "D2-10")


def test_since_remembers_when_it_was_last_asked(one):
    commit(one, "build W-1: older\n\nThread: W-1", "2026-11-25")
    assert "older" in rec(one, ME, "since", "2026-11-24", "--all")
    rec(one, ME, "since", "--all")
    assert "when you last asked" in rec(one, ME, "since", "--all")


def test_answers_are_a_page_and_sql_cannot_write(one):
    for k in range(30):
        commit(one, f"build W-1: step {k} " + "word " * 20 + "\n\nThread: W-1")
    for a in (("open", "W-1"), ("open", "W-1", "entries"), ("since", "2026-11-01", "--all"), ("sql", "select line from entries")):
        out = rec(one, ME, *a)
        assert 20 < len(out.split()) < 420, (a, len(out.split()))
    assert "readonly" in rec(one, ME, "sql", "delete from entries", check=False)
