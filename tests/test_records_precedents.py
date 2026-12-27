"""Precedents (WR-5): what is found, its weight, and that what changed a ruling is never cut off. The cases here are made up; the last test
reads the real decisions and changes nothing."""
import os
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import records as R  # noqa: E402
import records_precedents as P  # noqa: E402


def d(i, body, words="", **k):
    return i, {"id": i, "kind": "decision", "state": "live", "by": "zach", "created": "2026-11-20", "seq": R.num(i)[1], "body": f"**{body}**",
               "source": f"conversation (20 Nov: \"{words}\")" if words else "conversation", **k}


ITEMS = dict([
    d("D2-1", "Milk goes into the household's store", "put the milk in the store because everyone eats from it"),
    d("D2-2", "A granary is built for grain", "sure, maybe a granary"),
    d("D2-3", "Every id carries its session's code", "make that a rule that everyone knows"),
    d("D2-4", "The lake freezes in winter"),
    d("D2-5", "Milk from a cow one tends oneself may be drunk at once", "let them drink it there", created="2026-11-22",
      replaces_text="D2-1's store for milk that is drunk on the spot " + "and a long tail of words " * 40 + "END"),
    d("D2-6", "Ice thaws by the week", "yes to all", created="2026-11-23", replaces=["D2-4"]),
    d("D2-7", "An agent's own default about milk", "", by="agent", source="agent"),
    ("L-1", {"id": "L-1", "kind": "deferred", "state": "open", "body": "**Cheese**: Zach, 20 Nov: \"cheese from milk would be nice\"", "created": "2026-11-20"}),
])
ITEMS["D2-4"]["state"] = "replaced"


@pytest.fixture
def ask(monkeypatch, capsys):
    monkeypatch.setattr(R, "load_items", lambda: ITEMS)

    def go(q, **k):
        P.cmd_precedent(q, **k)
        return capsys.readouterr().out
    return go


def block(out, i):
    return out.split(f"{i} · ", 1)[1].split("why it fits")[0]


def test_a_ruling_comes_with_its_reason_its_change_whole_and_the_newer_ones(ask):
    b = block(ask("does milk go in the household store?"), "D2-1")
    assert b.index("CHANGED IN PART by D2-5") < b.index("outcome:") and "END" in b            # first, and the whole of it
    assert "RULING" in b and "reason: \"put the milk in the store because" in b
    assert "D2-5, 2026-11-22" in b.split("newer rulings")[1]


def test_weights_start_at_the_lowest_the_words_allow(ask):
    cs = P.cases(ITEMS)
    assert "D2-7" not in cs                                             # an agent's default is not a precedent
    w = {i: P.weight(c) for i, c in cs.items()}
    assert {i: x[0] for i, x in w.items()} == {"D2-1": "ruling", "D2-2": "ruling", "D2-3": "rule", "D2-4": "remark", "D2-5": "ruling",
                                               "D2-6": "ruling", "L-1": "remark"}
    assert "hedged (\"maybe\")" in w["D2-2"][1] and "reason: not given" in block(ask("granary for grain"), "D2-2")


def test_a_ruling_replaced_whole_says_so_and_nothing_close_says_nothing(ask):
    assert "CHANGED by D2-6" in block(ask("when does the lake freeze in winter?"), "D2-4")
    assert "No precedent" in ask("xylophones")


def test_the_real_change_that_five_readers_missed_is_shown():
    ch = P.changes(R.load_items())
    assert "D2-337" in [n for n, _, _ in ch["D2-274"]]
    assert "how a rule is written" in "\n".join(P.changed_lines("D2-274", R.load_items(), ch))
