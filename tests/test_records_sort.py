"""Work on no thread, sorted afterwards by a model (WR-10): every placement shows its mark, nothing is worked out from it, and it can be taken back. The model is played by
what it would answer. On a clone of a scratch repository; no network."""
import json
import os
import subprocess
import sys

import pytest
from test_records_agents import clones, env, rec, sh  # noqa: F401
from test_records_threads import commit, item, q

E = env("s1", RECORDS_AGENT="h")
MARK = "sorted here afterwards by a model"


@pytest.fixture
def w(clones):  # noqa: F811
    one = clones[0]
    item(one, "W-7", "**Candles**", state="active", created="2026-12-01", title="Candles")
    item(one, "W-8", "**Sea lights**", state="active", created="2026-12-01", title="Sea lights")
    item(one, "L-1", "**Wax keeps in the cold (W-7)**", state="open", created="2026-12-01", title="Wax keeps in the cold")
    item(one, "L-2", "**Bridges**", state="open", created="2026-12-02", title="Bridges")
    item(one, "L-3", "**Undated wax**", state="open", title="Undated wax")
    commit(one, "build W-7: dip the wicks\n\nThread: W-7", day="2026-12-01", **{"tools__dip.py": "x"})
    sh(one, "git", "push", "-q", "origin", "HEAD:main")
    sh(one, "git", "fetch", "-q")
    return one


def fails(w, *a):
    r = subprocess.run([sys.executable, "tools/records.py", *a], cwd=w, env=E, capture_output=True, text=True)
    assert r.returncode, r.stdout
    return r.stdout + r.stderr


def sort(w, d, **put):
    """One sorting, each piece answered as `put` says: {piece: (thread, how sure, the words)}."""
    out = rec(w, E, "loose", "--from", "2026-11-10", "--dir", str(d))
    key = json.loads((d / "key.json").read_text())
    t = {i: k for k, i in key["t"].items()} | {"none": "none", "unknown": "unknown"}
    rows = [{"n": n, "thread": t[p[0]], "sure": p[1], "rests": p[2], "why": "x"} for n, i in key["n"].items() for p in [put.get(i.replace("-", ""), ("none", "sure", ""))]]
    (d / "1/answers.jsonl").write_text("\n".join(map(json.dumps, rows)))
    return key, out, rec(w, E, "loose", "--take", "--dir", str(d))


def test_a_model_is_told_no_id_and_asked_once(w, tmp_path):
    late = commit(w, "trim the wax for L-2\n\nClaude-Session: x", day="2026-12-20", **{"docs__wax.md": "x"})
    key, _, out = sort(w, tmp_path, **{late: ("W-7", "likely", "trim the wax"), "L1": ("W-7", "guess", "Wax keeps in")})
    given = (tmp_path / "1/work.txt").read_text()
    assert "trim the wax for" in given and "L-2" not in given and "W-7" not in given and "Claude-Session: x" not in given and "docs/wax.md" in given
    assert "L-3" not in key["n"].values()                                                     # the records give it no date
    assert "1 placed" in out and "1 a guess" in out and "2 none" in out
    assert "no model needed" in rec(w, E, "loose", "--from", "2026-11-10", "--dir", str(tmp_path))      # every answer is kept, so none is asked again
    assert "L-1" not in rec(w, E, "open", "W-7", "now")


def test_words_that_are_not_there_place_nothing(w, tmp_path):
    _, _, out = sort(w, tmp_path, L1=("W-7", "sure", "beeswax burns brighter than tallow"))
    assert "1 placed" not in out and "its words not found" in out and q(w, "select count(*) from sorted") == [("0",)]


def test_the_mark_shows_everywhere_and_nothing_is_worked_out_from_it(w, tmp_path):
    before = sorted(q(w, "select id, state, why, first, last, entries from threads"))
    late = commit(w, "trim the wax", day="2027-06-20", **{"tools__trim.py": "x"})
    sort(w, tmp_path, **{late: ("W-7", "likely", "trim the wax"), "L1": ("W-7", "sure", "Wax keeps in the cold")})
    assert sorted(q(w, "select id, state, why, first, last, entries from threads")) == before          # not its state, nor its dates, nor how much it has
    assert q(w, f"select thread, placed from entries where id='{late}'") == [("W-7", "model")]
    assert q(w, "select count(*) from entry_threads where entry in (select entry from sorted)") == [("0",)]
    for at in (("open", "W-7", "entries"), ("open", "W-7"), ("open", "W-7", "now"), ("open", late), ("open", "L-1")):
        assert MARK in rec(w, E, *at), at
    out = rec(w, E, "open", "W-7", "entries")
    assert "2 of them sorted here afterwards" in out and f"{MARK}, " in out and ", likely]" in out and ", sure]" in out
    assert 'it rests on: "trim the wax"' in rec(w, E, "open", late) and MARK in rec(w, E, "why", "tools/trim.py")
    assert MARK not in next(l for l in out.split("\n") if "dip the wicks" in l)
    assert "trim the wax" not in rec(w, E, "open", "W-7", "now").split("Waiting")[0]                 # nor what is in flight


def test_a_chapter_is_not_out_of_date_for_it(w, tmp_path):
    late = commit(w, "trim the wax", day="2027-06-20")
    form = tmp_path / "c.json"
    form.write_text(json.dumps({"aim": "Light.", "now": {"title": "Dipping", "for": "The hall was dark.", "changed": "It is lit.", "from": "start", "decisions": []}}))
    rec(w, E, "chapter", "W-7", str(form))
    sort(w, tmp_path, **{late: ("W-7", "likely", "trim the wax")})
    assert "entries are newer" not in rec(w, E, "open", "W-7")
    assert MARK in rec(w, E, "open", "W-7", "chapter", "1", "entries")


def test_one_or_all_of_it_can_be_taken_back_and_one_made_sure(w, tmp_path):
    late = commit(w, "trim the wax", day="2026-12-20")
    sort(w, tmp_path, **{late: ("W-7", "likely", "trim the wax"), "L1": ("W-7", "sure", "Wax keeps in the cold"), "L2": ("W-8", "sure", "Bridges")})
    rec(w, E, "place", late, "--on", "W-7", "--why", "I read it")
    assert MARK not in rec(w, E, "open", late) and q(w, f"select thread from entry_threads where entry='{late}'") == [("W-7",)]       # now it is work of the thread
    rec(w, E, "place", "L-1", "--on", "W-8", "--why", "it is theirs")
    assert MARK not in rec(w, E, "open", "L-1") and 'parent: ["W-8"]' in (w / "docs/cybertron2/items/L-1.md").read_text()
    batch = q(w, "select batch from sorted")[0][0]
    assert f"1 pieces of {batch}" in rec(w, E, "place", "--batch", batch, "--on", "none", "--why", "a trial")
    assert q(w, "select count(*) from sorted") == [("0",)] and q(w, f"select count(*) from entry_threads where entry='{late}'") == [("1",)]   # what a person put stays
    assert "0 pieces" in fails(w, "place", "--batch", batch, "--on", "none", "--why", "again")
    assert "no model placed" in fails(w, "place", late, "--on", "none", "--why", "x")


def test_a_wrong_label_is_moved_with_the_old_one_kept(w, tmp_path):
    a = commit(w, "build W-8: pour the wax\n\nThread: W-8", day="2026-12-03")
    item(w, "D2-5", "**Wax is poured cold**", state="live", created="2026-12-03", parent='["W-8"]', title="Wax is poured cold")
    f = tmp_path / "m.jsonl"
    f.write_text("\n".join(json.dumps({"entry": i, "thread": "W-7", "sure": "sure", "rests": "wax", "why": "its own words"}) for i in (a, "D2-5")))
    rec(w, E, "place", "--moves", str(f), "--batch", "labels")
    for i in (a, "D2-5"):
        assert f"{MARK}, " in rec(w, E, "open", i) and "was on W-8" in rec(w, E, "open", i)
        assert q(w, f"select count(*) from entry_threads where entry='{i}'") == [("0",)]
    rec(w, E, "place", "--batch", "labels", "--on", "none", "--why", "no")
    assert q(w, f"select thread from entry_threads where entry in ('{a}', 'D2-5')") == [("W-8",), ("W-8",)]
