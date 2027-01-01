"""Decisions a later one has overruled, found afterwards (WR-5): the model proposes, its words are checked, and only an agent's settling marks anything."""
import json
import os
import subprocess
import sys

import pytest
from test_records_agents import ROOT, clones, env, rec  # noqa: F401
from test_records_threads import item

sys.path.insert(0, os.path.join(ROOT, "tools"))
E = env("s1", RECORDS_AGENT="v")


@pytest.fixture
def w(clones):  # noqa: F811
    one = clones[0]
    for i, day, text in (("DZ-1", "2026-10-02", "**Every village stands within a day of another**. Villages have a mill each."), ("DZ-2", "2026-10-03", "**Bread is baked at home by each household**"),
                         ("DZ-3", "2026-12-30", "**Villages may stand as far apart as the land asks, three days or more**"), ("DZ-4", "2026-12-31", "**Ovens have a cost in clay and work**")):
        item(one, i, kind="decision", state="live", created=day, body=text)
    return one


def begin(w, d):
    """The task written; {decision: its number} for the older ones under each new one, and the pairs."""
    out = rec(w, E, "overruled", "--since", "2026-12-01", "--dir", str(d))
    key = json.loads((d / "key.json").read_text())
    return out, {(key["new"][b], key["old"][a]): (b, a) for b, xs in key["under"].items() for a in xs}, key


def give(w, d, key, *over, leave=()):
    rows = [{"new": b, "holds": [a for a in xs if a not in leave and all(a != m["old"] for m in over)], "over": [m for m in over if m["old"] in xs]} for b, xs in key["under"].items()]
    (d / "a.jsonl").write_text("\n".join(json.dumps(r) for r in rows))
    r = subprocess.run([sys.executable, "tools/records.py", "overruled", "--take", str(d / "a.jsonl"), "--dir", str(d)], cwd=w, env=E, capture_output=True, text=True)
    return r.stdout + r.stderr


def found(old, **kw):
    return {"old": old, "how": "whole", "sure": "high", "no_longer": "the day between villages", "old_words": "stands within a day of another", "new_words": "as far apart as the land asks", **kw}


def test_a_find_is_a_flag_and_settling_it_marks_the_older(w, tmp_path):
    out, at, key = begin(w, tmp_path)
    assert "2 new decisions, each against the 12 older ones" in out and "DZ-1" not in (tmp_path / "pairs.txt").read_text()
    b, a = at["DZ-3", "DZ-1"]
    assert "no verdict on 1 pairs" in give(w, tmp_path, key, leave=[a])                                # every pair is judged
    out = give(w, tmp_path, key, found(a), found(at["DZ-4", "DZ-1"][1]))
    assert "1 raised as flags" in out and "1 thrown away" in out and "quoted words are not there" in out
    assert "state: live" in (w / "docs/cybertron2/items/DZ-1.md").read_text()                         # found is not marked
    flag = out.split(" on DZ-3")[0].split()[-1]
    rec(w, E, "settle", flag, "--why", "three days is out of reach of one")
    text = (w / "docs/cybertron2/items/DZ-1.md").read_text()
    assert "state: replaced" in text and "(replaced by DZ-3)" in text and 'replaces: ["DZ-1"]' in (w / "docs/cybertron2/items/DZ-3.md").read_text()
    assert "no model needed" in rec(w, E, "overruled", "--dir", str(tmp_path / "b"))                  # each is read once


def test_a_part_leaves_the_rest_standing_and_a_rejected_one_marks_nothing(w, tmp_path):
    _, at, key = begin(w, tmp_path)
    out = give(w, tmp_path, key, found(at["DZ-3", "DZ-1"][1], how="part"), found(at["DZ-4", "DZ-2"][1], old_words="baked at home by each", new_words="have a cost in clay"))
    one, two = (x.split()[0] for x in out.split("\n") if " about DZ-" in x)
    rec(w, E, "settle", one, "--why", "the mill still holds")
    rec(w, E, "reject", two, "--why", "both can be followed")
    text = (w / "docs/cybertron2/items/DZ-1.md").read_text()
    assert "state: live" in text and "(partly replaced by DZ-3: the day between villages)" in text
    assert "replaced" not in (w / "docs/cybertron2/items/DZ-2.md").read_text()


def test_by_hand_only_a_newer_decision_replaces(w):
    assert "is not newer" in _err(w, "replaced", "DZ-4", "--by", "DZ-1") and "is no decision" in _err(w, "replaced", "WB-1", "--by", "DZ-1")


def _err(w, *a):
    r = subprocess.run([sys.executable, "tools/records.py", *a], cwd=w, env=E, capture_output=True, text=True)
    assert r.returncode
    return r.stderr


def test_a_decision_that_names_what_it_replaces_marks_it_as_it_is_recorded(w):
    new = rec(w, E, "decide", "--rule", "Villages have a mill between two", "--quote", "one between two", "--replaces", "DZ-1's mill in each").split("\n")[-1]
    assert f"HOLDS IN PART: partly replaced by {new}: DZ-1's mill in each" in rec(w, E, "open", "DZ-1").split("\n")[2]
    out = rec(w, E, "decide", "--rule", "Clay is dug by hand. This does not replace DZ-3, and replaces DZ-9's spade.", "--quote", "by hand")
    assert "speaks of replacing DZ-3" in out and "HOLDS" not in rec(w, E, "open", "DZ-3")              # a sentence is not a designation: shown, not marked
    whole = rec(w, E, "decide", "--rule", "Bread is baked in the village oven", "--quote", "one oven", "--replaces", "DZ-2").split("\n")[-1]
    assert f"NO LONGER HOLDS: replaced by {whole}" in rec(w, E, "open", "DZ-2")
    rec(w, E, "decide", "--rule", "Ovens are built by two", "--quote", "two", "--replaces", "one pair of hands, which was replaced by DZ-4")
    assert "HOLDS" not in rec(w, E, "open", "DZ-4")                                                 # named the other way round
