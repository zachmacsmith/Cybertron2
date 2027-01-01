"""A written history is kept only when its entries and its quoted reasons hold (WR-5). No model, no network."""
import copy
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import records_outline as O  # noqa: E402

ES = [["aaaaaaaa", "2026-12-01", "build", "The page is built."], ["bbbbbbbb", "2026-12-02", "record", "Stopped: too many options at once, Zach said."],
      ["cccccccc", "2026-12-05", "build", "A new page."]]
GOOD = {"phases": [{"title": "First", "first": 1, "last": 2, "what": "A page was built [1]. It was stopped [2].",
                    "why": [{"about": "it was stopped", "n": 2, "words": "too many options at once"}], "no_reason": []},
                   {"title": "Second", "first": 3, "last": 3, "what": "Another was built [3].", "why": [], "no_reason": ["the new page"]}],
        "now": "The new page stands [3].", "later": [], "questions": ["Why a new page?"]}


def test_a_good_one_is_kept_with_its_label_dates_and_ids():
    a = copy.deepcopy(GOOD)
    assert O.check(a, ES) == ([], [])
    s = O.page("WZ-1", "The page", a, ES)
    for w in ("A model's reading, which may be wrong", "First (12-01 to 12-02, 2 entries)", 'too many options at once" (bbbbbbbb)', "Reason not recorded:** the new page",
              "It was stopped (bbbbbbbb)", "aaaaaaaa bbbbbbbb cccccccc"):
        assert w in s, w


@pytest.mark.parametrize("words, n", [("the owner disliked the colours", 2), ("too many options at once", 1), ("options", 2), ("too many options at once", 9)])
def test_a_reason_whose_words_are_not_there_becomes_one_not_recorded(words, n):
    a = copy.deepcopy(GOOD)
    a["phases"][0]["why"][0].update(words=words, n=n)
    wrong, thrown = O.check(a, ES)
    assert not wrong and len(thrown) == 1 and a["phases"][0]["why"] == [] and a["phases"][0]["no_reason"] == ["it was stopped"]


@pytest.mark.parametrize("change, says", [
    (lambda a: a["phases"][1].update(first=2), "comes next"), (lambda a: a["phases"].pop(), "but there are 3 entries"),
    (lambda a: a["phases"][0].update(what="A page was built."), "no entry given for"), (lambda a: a.update(now="It stands [7]."), "there is no entry 7")])
def test_an_outline_that_leaves_entries_out_or_names_none_is_sent_back(change, says):
    a = copy.deepcopy(GOOD)
    change(a)
    assert any(says in w for w in O.check(a, ES)[0])


def test_how_much_is_newer_is_counted(tmp_path, monkeypatch):
    monkeypatch.setattr(O, "HOME", str(tmp_path))
    assert O.standing("WZ-1", []) == ""
    (tmp_path / "WZ-1.md").write_text(O.page("WZ-1", "The page", copy.deepcopy(GOOD), ES))
    assert "1 entries are newer" in O.standing("WZ-1", ["aaaaaaaa", "bbbbbbbb", "cccccccc", "dddddddd"])
