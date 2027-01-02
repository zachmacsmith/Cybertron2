"""Code reads what a result carries, never its words (WF-2, DF-7; BG-1): in the engine and the tools nothing asks how a line of the day
begins. And a result says what it is: its kind and code from the lists, its facts kept through a checkpoint."""
import ast
import json
import pathlib

import pytest

from cybertron2.engine import results as RS

ROOT = pathlib.Path(__file__).resolve().parents[1]
STARTS = ("Refused", "Not done", "You said", "You told", "You offered", "You noted", "You let go", "You rested", "You pushed on")
# results.py reads the words of runs made before results had facts, for analyses of finished runs.
ALLOWED = {"cybertron2/engine/results.py"}


def _files():
    for top in ("cybertron2", "tools"):
        for p in sorted((ROOT / top).rglob("*.py")):
            rel = str(p.relative_to(ROOT))
            if "tests" not in p.parts and rel not in ALLOWED:
                yield rel, ast.parse(p.read_text())


def _words(n):
    return [c.value for c in ast.walk(n) if isinstance(c, ast.Constant) and isinstance(c.value, str) and c.value.startswith(STARTS)]


def test_nothing_reads_a_result_by_its_words():
    bad = []
    for rel, tree in _files():
        for n in ast.walk(tree):
            asks = (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.args
                    and n.func.attr in ("startswith", "removeprefix", "split", "partition", "find", "index", "match", "search") and _words(ast.Tuple(n.args, ast.Load()))) \
                or (isinstance(n, ast.Compare) and _words(n))
            if asks:
                bad.append(f"{rel}:{n.lineno} {ast.unparse(n)[:80]}")
    assert not bad, f"read the result's kind, ok, code or facts (engine/results.py) instead: {bad}"


def test_a_result_is_what_the_lists_say_and_survives_a_checkpoint():
    for x in (RS.told("Ann", "rain: soon", last=True), RS.said("to everyone", "hello"), RS.refused("travel", "no road", "unknown"),
              RS.not_done("gather", "gather hay", 2, 1), RS.Result("act", "You cut hay.", verb="gather", units=2)):
        assert RS.load(json.loads(json.dumps(x.json()))) == x
    assert RS.told("Ann", "rain: soon").facts == {"to": "Ann", "words": "rain: soon"}
    for bad in (dict(kind="mused", text="x"), dict(kind="act", text="x", ok=False), dict(kind="act", text="x", code="short")):
        with pytest.raises(ValueError):
            RS.Result(**bad)


def test_an_older_runs_lines_are_still_read():
    told, said, no, act = RS.of_turn({"results": ["You told Ann: rain", "You said (to everyone): hello", "Refused: travel: no road", "You cut hay."]})
    assert (told.facts["to"], told.facts["words"], said.facts["where"], no.ok, act.kind) == ("Ann", "rain", "to everyone", False, "act")


def test_every_refusal_says_why_in_a_code():
    bad = []
    for rel, tree in _files():
        if not rel.startswith("cybertron2/engine/"):
            continue
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and (getattr(n.func, "id", None) or getattr(n.func, "attr", None)) == "Refused":
                code = next((k.value for k in n.keywords if k.arg == "code"), None)
                if not isinstance(code, ast.Constant) or code.value not in RS.CODES or code.value == "unsorted":
                    bad.append(f"{rel}:{n.lineno}")
    assert not bad, f"give the refusal a code (results.CODES): {bad}"


def test_the_tools_that_play_an_older_engine_read_its_words():
    """The behaviour check plays the merge base with this tree's tools: that engine's acts return words, and it has no results module."""
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    import act_tour
    from results_reader import RS as OWN, result
    no, yes = result("Refused: travel: no road"), result("You cut hay.")
    assert (no.ok, no.text, yes.ok) == (False, "Refused: travel: no road", True)
    x = OWN.Result("act", "You cut hay.", verb="gather")
    assert result(x) is x
    old, new = ({"results": {"a": {"r": "Refused: x", "ok": False, "code": c, "c": 0, "h": "1"}}} for c in ("unsorted", "unclear"))
    assert act_tour.compare(old, new)["changed"] == []
