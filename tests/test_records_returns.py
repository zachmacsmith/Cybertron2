"""Ideas that return (WR-5): the task a model is given, and what is done with its answers. No model is called; played on a scratch clone."""
import json
import os

import pytest
from test_records_agents import clones, env, rec, sh  # noqa: F401
from test_records_threads import commit, item

ME = env("s1")
NOTE = "**Light at night**: Zach, 12 Nov: people should burn tallow or firewood to see by after dark (W-1, docs/x/light.md)"
WORK = "**Time within a day**: work after sunset is slower and darkness is a penalty on every act (see L-1)"


@pytest.fixture
def one(clones):  # noqa: F811
    w = clones[0]
    item(w, "L-1", NOTE, title="Light at night", state="open")
    item(w, "L-2", "**Boats**: Zach, 13 Nov: crossing the lake by raft", title="Boats", state="open")
    item(w, "W-1", "**Old work**", state="active", created="2026-11-20")
    today = sh(w, "date", "-u", "+%Y-%m-%d")
    item(w, "W-2", WORK.replace(" (see L-1)", ""), state="active", created=today)
    item(w, "Q-1", "**Rafts**: may a raft carry a cow over the lake?", state="open", created=today, parent='["W-2"]')
    rec(w, ME, "render")
    commit(w, "record WR-5: items")
    sh(w, "git", "push", "-q", "origin", "HEAD:main")
    return w


def answers(d, *rows):
    key = json.load(open(d / "key.json"))
    t, n = ({v: k for k, v in key[x].items()} for x in ("new", "notes"))
    base = {"relation": "same", "confidence": "high", "why": "both about dark", "forgotten": ""}
    (d / "a.jsonl").write_text("\n".join(json.dumps({**base, "t": t[a], "n": n[b], "note_words": x, "new_words": y, **k}) for a, b, x, y, k in rows))
    return str(d / "a.jsonl")


GOOD = ("W-2", "L-1", "burn tallow or firewood to see by", "darkness is a penalty", {"forgotten": "Does light use up fuel?"})


def test_what_the_model_reads_holds_no_ids_and_only_new_work(one, tmp_path):
    out = rec(one, ME, "returns", "--dir", str(tmp_path))
    new = json.load(open(tmp_path / "key.json"))["new"].values()
    assert "against 2 older notes" in out and {"W-2", "Q-1"} <= set(new) and "W-1" not in new
    text = (tmp_path / "notes.txt").read_text() + (tmp_path / "new.txt").read_text()
    assert "L-1" not in text and "W-1" not in text and "light.md" not in text and "tallow" in text and "(2026-11-12)" in text


def test_a_match_becomes_a_flag_and_no_item_changes(one, tmp_path):
    rec(one, ME, "returns", "--dir", str(tmp_path))
    out = rec(one, ME, "returns", "--dir", str(tmp_path), "--take", answers(
        tmp_path, GOOD, ("Q-1", "L-2", "words that are in neither text", "may a raft carry", {})))
    assert "1 raised as flags" in out and "quoted words are not there" in out
    assert not sh(one, "git", "status", "--porcelain", "docs/cybertron2/items")
    page = rec(one, ME, "open", "W-2")
    assert "may be the idea noted on 12 Nov: Light at night" in page
    assert "Does light use up fuel?" in rec(one, ME, "flags", "FD-1")
    assert "nothing new since the last check" in rec(one, ME, "returns", "--dir", str(tmp_path))


def test_a_rejected_pair_stays_rejected_and_a_settled_one_is_a_link(one, tmp_path):
    raft = ("Q-1", "L-2", "crossing the lake by raft", "may a raft carry", {})
    rec(one, ME, "returns", "--dir", str(tmp_path))
    rec(one, ME, "returns", "--dir", str(tmp_path), "--take", answers(tmp_path, GOOD, raft))
    assert "Boats" in rec(one, ME, "open", "W-2")                     # a flag on a question shows on its thread
    rec(one, ME, "reject", "FD-2", "--why", "cows do not need rafts")
    rec(one, ME, "settle", "FD-1", "--why", "night work now burns fuel")
    assert "taken up by: title of W-2" in rec(one, ME, "open", "L-1")
    rec(one, ME, "returns", "--since", "2026-12-01", "--dir", str(tmp_path))
    out = rec(one, ME, "returns", "--dir", str(tmp_path), "--take", answers(tmp_path, GOOD, raft))
    assert "0 raised as flags, 1 already linked, 1 raised before" in out
    assert "rejected: cows do not need rafts" in out
    assert os.path.exists(tmp_path / "key.json")
