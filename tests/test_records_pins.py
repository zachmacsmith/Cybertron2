"""What is wanted in an engine version (DR-10, DR-11; WR-5): pinned on the records there are, worked out, and settled before a release. On a scratch clone."""
import json
import os
import re
import sys

import pytest
from test_records_agents import ROOT, clones, env, rec, sh  # noqa: F401
from test_records_threads import commit, item

sys.path.insert(0, os.path.join(ROOT, "tools"))

ME = env("s1", RECORDS_AGENT="h")
SAID = ("--said", "I want it")


@pytest.fixture
def w(clones):  # noqa: F811
    one = clones[0]
    item(one, "W-7", state="queued", created="2026-12-01", title="Pottery")
    item(one, "L-1", state="open", created="2026-12-01", parent='["W-7"]', title="Crocks")
    item(one, "L-2", state="open", created="2026-12-01", parent='["W-7"]', title="Kilns")
    item(one, "L-3", state="open", created="2026-12-01", title="Thatch")
    item(one, "Q-1", state="open", created="2026-12-01", parent='["W-7"]')
    (one / "docs/cybertron2/planned_versions.json").write_text(json.dumps([{"name": "big", "about": "The rebuild"}, {"name": "then", "about": "New things"}]))
    rec(one, ME, "render")
    commit(one, "record W-7: begun\n\nThread: W-7")
    sh(one, "git", "push", "-q", "origin", "HEAD:main")
    sh(one, "git", "fetch", "-q")
    return one


def no(w, *a):
    import subprocess
    r = subprocess.run([sys.executable, "tools/records.py", *a], cwd=w, env=ME, capture_output=True, text=True)
    assert r.returncode, r.stdout
    return r.stdout + r.stderr


def brings(w, i, k=1):
    item(w, f"O-{90 + k}")                                    # any file, so that the change has a commit
    rec(w, ME, "change", "new", f"what {i} asked for", "--line", "next", "--type", "rule", "--part", "fire", "--fulfils", i)


def test_a_version_put_between_moves_no_pin_and_after_is_worked_out(w):
    assert "pinned to big, the next version" in rec(w, ME, "pin", "L-3", "--for", "next", "--want", "redesign", *SAID)
    assert "pinned to then, the one after the next" in rec(w, ME, "pin", "L-1", "--for", "after", "--want", "new", *SAID)
    assert "In order: big, small, then, later" in rec(w, ME, "version", "new", "small", "--after", "next", "--about", "A little")
    assert "(L-1)" in rec(w, ME, "version", "then") and "(L-1)" not in rec(w, ME, "version", "after")
    assert "pinned to small, the one after the next" in rec(w, ME, "pin", "L-2", "--for", "after", "--want", "new", *SAID)
    brings(w, "L-3")
    assert "big is 0.9.0" in rec(w, ME, "version", "release", "big", "--number", "0.9.0")
    assert rec(w, ME, "version", "next").startswith("small, the next version") and rec(w, ME, "version", "after").startswith("then")
    assert "is no planned version" in no(w, "version", "new", "old", "--after", "nowhere", "--about", "x")
    assert "above 0.9.0" in no(w, "version", "release", "small", "--number", "0.9.0")


def test_only_his_word_pins_and_a_suggestion_is_never_counted(w):
    assert "only Zach's word" in no(w, "pin", "L-3", "--for", "next", "--want", "new")
    assert "is a ask" in no(w, "pin", "Q-1", "--for", "next", "--want", "new", *SAID)
    rec(w, ME, "pin", "suggest", "L-3", "--for", "next", "--want", "new", "--why", "roofs burn")
    out = rec(w, ME, "version", "big")
    assert "nothing pinned" in out and "waiting for Zach's yes (1)" in out and "roofs burn" in out
    rec(w, ME, "pin", "L-3", "--for", "next", "--want", "new", *SAID)
    out = rec(w, ME, "version", "big")
    assert "1 wish" in out and "Suggested" not in out


def test_a_cluster_brings_what_is_under_it_but_a_piece_pinned_elsewhere(w):
    rec(w, ME, "pin", "W-7", "--for", "next", "--want", "new", *SAID)
    rec(w, ME, "pin", "L-2", "--for", "after", "--want", "new", *SAID)
    assert "Pottery (W-7): wish; 0 of 1 under it in" in rec(w, ME, "version", "big")
    assert "wanted in big, the next version, as something new, with Pottery (W-7)" in rec(w, ME, "open", "L-1")
    assert "wanted in then" in rec(w, ME, "open", "L-2")
    brings(w, "L-1")
    assert "Pottery (W-7): building; 1 of 1 under it in" in rec(w, ME, "version", "big")      # its own work is not said to be done
    brings(w, "W-7", 2)
    assert "Pottery (W-7): in" in rec(w, ME, "version", "big")


def test_a_release_waits_for_every_pin(w):
    rec(w, ME, "pin", "L-1", "L-3", "--for", "next", "--want", "new", *SAID)
    brings(w, "L-3")
    out = no(w, "version", "release", "big", "--number", "0.9.0")
    assert "1 pinned to it are not in" in out and "(L-1)" in out and "(L-3)" not in out
    assert "Zach's word" in no(w, "version", "release", "big", "--number", "0.9.0", "--move-open-to", "after")
    assert "above" in no(w, "version", "release", "big", "--number", "soon")
    assert "only that can be released" in no(w, "version", "release", "then", "--number", "0.9.0")
    out = rec(w, ME, "version", "release", "big", "--number", "0.9.0", "--move-open-to", "after", *SAID)
    assert "1 moved to then: L-1" in out and "1 changes on the next line are in 0.9.0" in out
    assert "moved 1 time" in rec(w, ME, "version", "next") and "released as 0.9.0" in rec(w, ME, "version", "big")


def test_moving_asks_for_a_reason_and_dropping_leaves_the_record(w):
    rec(w, ME, "pin", "L-3", "--for", "next", "--want", "redesign", *SAID)
    assert "needs the reason" in no(w, "pin", "L-3", "--for", "later", *SAID)
    assert "moved from big to later" in rec(w, ME, "pin", "L-3", "--for", "later", *SAID, "--why", "too much at once")
    assert "still wanted?" in rec(w, ME, "pin", "L-3", "--for", "after", *SAID, "--why", "he has time")
    rec(w, ME, "pin", "drop", "L-3", *SAID, "--why", "thatch is fine")
    assert "nothing pinned" in rec(w, ME, "version", "then") and "wanted in" not in rec(w, ME, "open", "L-3")
    assert "deferred, open" in rec(w, ME, "open", "L-3")
    head = (w / "docs/cybertron2/items/L-3.md").read_text()
    assert head.count('"said": "I want it"') == 4                                             # every row is kept


def test_how_far_each_is_is_worked_out(w):
    rec(w, ME, "pin", "L-3", "--for", "next", "--want", "redesign", *SAID)
    item(w, "D2-5", "**Thatch burns**", state="live", created="2026-11-01", parent='["L-3"]')
    assert "(L-3): wish" in rec(w, ME, "version", "big", "--design")                          # decided before it was to be redesigned
    (w / "docs/cybertron2/proposals").mkdir(exist_ok=True)
    (w / "docs/cybertron2/proposals/thatch.md").write_text("# Thatch\n\n**Status:** discussion\n**For:** L-3\n")
    assert "(L-3): designing" in rec(w, ME, "version", "big", "--design")
    item(w, "D2-6", "**Thatch is turf**", state="live", created="2099-01-01", parent='["L-3"]')
    assert "(L-3): designed" in rec(w, ME, "version", "big") and "(L-3)" not in rec(w, ME, "version", "big", "--design")
    rec(w, ME, "commit", "--type", "record", "--thread", "W-7", "-m", "pins", "docs/cybertron2")
    sh(w, "git", "checkout", "-q", "-b", "claude/thatch")
    commit(w, "build W-7: turf\n\nThread: W-7\nBuilds: L-3", day="2026-12-05", **{"tools__turf.py": "x"})
    assert "(L-3): building; no commit for" in rec(w, ME, "version", "big")
    p = w / "docs/cybertron2/items/L-3.md"
    p.write_text(p.read_text().replace("state: open", "state: closed"))
    assert "(L-3): closed, nothing changed" in rec(w, ME, "version", "big")


def test_a_wish_with_no_record_is_opened_and_pinned_in_one_act(w):
    out = rec(w, ME, "pin", "--new", "Smoke holes", "--parent", "W-7", "--for", "later", "--want", "new", *SAID)
    assert re.search(r"Smoke holes \(L\w+-1\): pinned to", out) and "later, with no version yet" in out
    assert "0 errors" in rec(w, ME, "check")


def test_what_a_version_does_not_take_is_said(w):
    rec(w, ME, "version", "new", "tidy", "--after", "big", "--about", "Repairs", "--takes", "fix,redesign")
    assert "takes only fix and redesign, and L-1 is something else" in rec(w, ME, "pin", "L-1", "--for", "tidy", "--want", "new", *SAID)
    assert "takes only" not in rec(w, ME, "pin", "L-3", "--for", "tidy", "--want", "redesign", *SAID)
    assert "takes only" not in rec(w, ME, "pin", "L-2", "--for", "big", "--want", "new", *SAID)       # says nothing of it, so takes all
    assert "--takes is some of" in no(w, "version", "new", "odd", "--about", "x", "--takes", "magic")


def test_a_release_with_nothing_logged_says_so(w):
    assert "No change is logged for it" in rec(w, ME, "version", "release", "big", "--number", "0.9.0")
    brings(w, "L-3")
    assert "No change is logged" not in rec(w, ME, "version", "release", "then", "--number", "0.9.1")
