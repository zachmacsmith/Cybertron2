"""The records (D2-232): the views render from the items exactly, and the items check clean."""
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def run(*args):
    return subprocess.run([sys.executable, os.path.join(ROOT, "tools", "records.py"), *args], cwd=ROOT,
                          capture_output=True, text=True)


def test_views_in_step_with_items():
    r = run("render", "--check")
    assert r.returncode == 0, r.stdout + r.stderr


def test_items_check_clean():
    r = run("check")
    assert r.returncode == 0, r.stdout + r.stderr


def test_show_reads_a_decision_and_a_spec_file():
    assert "decision" in run("show", "D2-232").stdout
    assert "decided:" in run("show", "docs/cybertron2/spec/environment/land.md").stdout


def test_new_ids_carry_the_sessions_code_and_old_ids_still_parse():
    """DV-1: kind letter, session code, number; the bare ids made before 6 Dec still read as their kinds."""
    import re
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import records as R
    for i, kind in (("W-107", "thread"), ("W2-4", "thread"), ("QV-1", "ask"), ("OV-2", "offer"), ("L4-9", "deferred"),
                    ("C1-1", "conflict"), ("D2-232", "decision"), ("DV-1", "decision"), ("H-4", "decision")):
        assert re.fullmatch(R.ID_RE, i), i
        assert R.kind_of(i) == kind, i
    for not_an_id in ("HH10", "BS8", "M1-x", "FI13"):
        assert not re.fullmatch(R.ID_RE, not_an_id)
    assert R.num("W2-4")[0] == "W2" and R.num("W-107")[0] == "W"           # each session its own series
    assert set(R.SESSIONS.values()) and len(set(R.SESSIONS.values())) == len(R.SESSIONS)   # no two sessions share a code
    assert all(len(c) == 1 for c in R.SESSIONS.values())


def test_a_session_without_a_code_cannot_take_an_id():
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import records as R
    import pytest
    with pytest.raises(SystemExit):
        R.session_code("a session nobody named")
    assert R.session_code("37.2") == "2"


def test_a_stale_view_row_never_reverts_a_newer_item_but_a_hand_edit_is_taken_in():
    """A rendered row carries a signature of its own cells: one that still matches is a render from an older item (another
    branch, a checkout of the item alone) and the item wins; one that does not was edited by hand and is taken in (D2-232)."""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import records as R
    cells = ["QA-1", "an ask", "arch"]
    signed = [f"QA-1<!--r:{R.row_sig(cells)}-->"] + cells[1:]
    back, sig = R.unsign(signed)
    assert back == cells and sig == R.row_sig(back)                      # as rendered: matches its signature
    edited, sig2 = R.unsign([signed[0], "an ask, edited by hand", "arch"])
    assert sig2 != R.row_sig(edited)                                     # edited by hand: no longer matches
    assert R.unsign(["QA-2", "a row added by hand"])[1] is None          # no signature: a hand-added row
