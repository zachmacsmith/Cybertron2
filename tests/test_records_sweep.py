"""The sweep (WR-5): by hand, end to end, on a scratch clone; the model's part is played by the test."""
import json
import os
import subprocess
import sys

import pytest
from test_records_agents import clones, env, rec, sh  # noqa: F401
from test_records_threads import commit, item

ME = env("s1")


def push(w, msg):
    rec(w, ME, "render")
    commit(w, msg, sh(w, "date", "-u", "+%Y-%m-%d"))
    sh(w, "git", "fetch", "-q", "origin")
    sh(w, "git", "merge", "-q", "--no-edit", "origin/main")
    sh(w, "git", "push", "-q", "origin", "HEAD:main")
    sh(w, "git", "fetch", "-q", "origin")


@pytest.fixture
def one(clones):  # noqa: F811
    w = clones[0]
    today = sh(w, "date", "-u", "+%Y-%m-%d")
    item(w, "L-1", "**Light at night**: Zach, 12 Nov: people should burn tallow to see by", title="Light at night", state="open", created="2026-11-12")
    item(w, "W-1", "**Night work**: darkness slows every act", title="Night work", state="active", created=today)
    item(w, "D2-1", "**Milk goes in the household store**", title="Milk goes in the household store", state="live", by="zach", created="2026-11-20",
         source='conversation (20 Nov: "milk goes in the store")')
    item(w, "Q-1", "**Where does milk go, the household store or the milker?**", title="Where does milk go", state="open", created="2026-12-01", parent='["W-1"]')
    item(w, "Q-2", "**May the milk store be shared?**", title="May the milk store be shared", state="open", created="2026-12-01", parent='["W-1"]')
    push(w, "build W-1: night work slowed\n\nThread: W-1")
    return w


def read(d, triage, **match):
    (d / "triage.jsonl").write_text("\n".join(json.dumps({"by": "", "words": "", "why": "w", "part_of": "", "clash": [], **t}) for t in triage))
    key = json.load(open(d / "returns/key.json"))
    t, n = ({v: k for k, v in key[x].items()} for x in ("new", "notes"))
    (d / "returns/answers.jsonl").write_text(json.dumps({"t": t["W-1"], "n": n["L-1"], "relation": "builds", "confidence": "high", "why": "dark",
                                                         "note_words": "burn tallow to see by", "new_words": "darkness slows every act"}) if match else "")


RULED = {"q": "Q-1", "verdict": "ruled", "by": "D2-1", "words": "milk goes in the store"}


def test_a_sweep_end_to_end_and_the_next_stops_at_once(one, tmp_path):
    out = rec(one, ME, "sweep", "--dir", str(tmp_path))
    assert "Give one agent" in out
    assert "D2-1" in (tmp_path / "questions.txt").read_text()
    read(tmp_path, [RULED, {"q": "Q-2", "verdict": "zach", "part_of": "Q-1"}], match=True)
    out = rec(one, ME, "sweep", "--finish", "--dir", str(tmp_path))
    assert "\"Light at night\" (L-1, FD-1, compare)" in out and "Where does milk go (Q-1): w (D2-1)" in out and "One question with Where does milk go (Q-1): Q-2" in out
    assert len(out.split()) < 500
    assert not sh(one, "git", "status", "--porcelain", "docs/cybertron2/items")                     # nothing closed, nothing corrected
    rec(one, ME, "commit", "-m", "Sweep of the records, today", "--type", "record", "--thread", "W-1")
    sh(one, "git", "fetch", "-q", "origin")
    assert sh(one, "git", "ls-tree", "-r", "--name-only", "origin/main", "docs/review/sweeps")
    before = sh(one, "git", "status", "--porcelain")
    assert "nothing new on main since the last sweep" in rec(one, ME, "sweep", "--dir", str(tmp_path / "b"))
    assert not os.path.exists(tmp_path / "b") and sh(one, "git", "status", "--porcelain") == before
    # the next says what became of the last one's flags
    rec(one, ME, "settle", "FD-1", "--why", "night work burns tallow now")
    rec(one, ME, "commit", "-m", "settled", "--type", "record", "--thread", "W-1")
    push(one, "build W-1: tallow burnt\n\nThread: W-1")
    assert "Give one agent" in rec(one, ME, "sweep", "--dir", str(tmp_path))
    (tmp_path / "triage.jsonl").write_text("")
    if os.path.exists(tmp_path / "returns/key.json"):
        (tmp_path / "returns/answers.jsonl").write_text("")
    assert "The last sweep's 1 flags:** 1 settled" in rec(one, ME, "sweep", "--finish", "--dir", str(tmp_path))


def test_an_answer_that_proves_nothing_is_thrown_away_and_an_unread_sweep_does_not_finish(one, tmp_path):
    rec(one, ME, "sweep", "--dir", str(tmp_path))
    r = subprocess.run([sys.executable, "tools/records.py", "sweep", "--finish", "--dir", str(tmp_path)], cwd=one, env=ME, capture_output=True, text=True)
    assert r.returncode and "the reading is not done" in r.stderr
    read(tmp_path, [{**RULED, "words": "Zach never said any of this"}, {"q": "Q-2", "verdict": "dead", "by": "D2-999", "words": "milk goes in the store"},
                    {"q": "Q-77", "verdict": "zach"}])
    out = rec(one, ME, "sweep", "--finish", "--dir", str(tmp_path))
    assert "Thrown away:** 3 answers" in out and "not sure, 2" in out and "Settled by" not in out


def test_new_decisions_are_read_by_an_agent_of_their_own_and_it_is_due_by_what_has_gathered(one, tmp_path):
    for k in range(3, 7):
        item(one, f"D2-{k}", f"**Milk goes to rule {k}, each household keeping its own**", title=f"Milk rule {k}", state="live", created=sh(one, "date", "-u", "+%Y-%m-%d"), seq=k)
    push(one, "decide W-1: milk\n\nThread: W-1")
    assert "due: 6 new pieces" in rec(one, ME, "sweep", "--due")                                    # few, but no sweep for a week
    out = rec(one, ME, "sweep", "--dir", str(tmp_path))
    assert "4 new decisions against older ones" in out and "Give another this" in out
    read(tmp_path, [], match=True)
    bad = subprocess.run([sys.executable, "tools/records.py", "sweep", "--finish", "--dir", str(tmp_path)], cwd=one, env=ME, capture_output=True, text=True)
    assert "the reading of the decisions is not done" in bad.stderr
    key = json.loads((tmp_path / "overruled/key.json").read_text())
    rows = []
    for b, under in key["under"].items():
        hit = [a for a in under if key["old"][a] == "D2-1" and key["new"][b] == "D2-3"]
        rows.append({"new": b, "holds": [a for a in under if a not in hit], "over": [{"old": a, "how": "whole", "sure": "high", "no_longer": "one store for milk",
                                                                                       "old_words": "goes in the household store", "new_words": "each household keeping its own"} for a in hit]})
    (tmp_path / "overruled/answers.jsonl").write_text("\n".join(map(json.dumps, rows)))
    out = rec(one, ME, "sweep", "--finish", "--dir", str(tmp_path))
    assert "may no longer hold (1 flags)" in out and "(D2-1), by" in out
    rec(one, ME, "commit", "-m", "Sweep of the records, today", "--type", "record", "--thread", "W-1")
    assert "not due" in rec(one, ME, "sweep", "--due")


def test_only_the_one_who_sweeps_is_told(one):
    for k in range(3, 8):
        item(one, f"D2-{k}", f"**Rule {k}**", title=f"Rule {k}", state="live", created=sh(one, "date", "-u", "+%Y-%m-%d"), seq=k)
    assert "A sweep is due" not in rec(one, env("s9", RECORDS_AGENT="bench"), "brief") and "A sweep is due" in rec(one, env("s8", RECORDS_AGENT="critic"), "brief")
