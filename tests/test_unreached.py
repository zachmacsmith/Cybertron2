"""The nightly list of engine code no world reaches (WR-7): what is counted, and how the three kinds are told apart. No world is played here."""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import unreached as U  # noqa: E402


def test_the_engines_functions_are_found_where_python_says_they_start():
    fns = U.functions()
    assert len(fns) > 1000 and not any("/generate.py" in f or "/founders.py" in f for f in fns)
    from cybertron2.engine import packs
    assert fns[f"cybertron2/engine/packs.py:{packs.of_spec.__code__.co_firstlineno}"] == "of_spec"


def test_the_three_kinds_are_told_apart():
    fns = {"cybertron2/engine/a.py:1": "played", "cybertron2/engine/a.py:5": "toured", "cybertron2/engine/a.py:9": "of_spec",
           "cybertron2/engine/b.py:1": "zz_" + "named_nowhere"}
    text = U.report({"cybertron2/engine/a.py:1"}, {"cybertron2/engine/a.py:5"}, fns, ["w"], 1)
    assert "1 reached in play, 1 only by the act tour, **2 by nothing**" in text
    assert "| engine/a.py | 3 | 1: of_spec | 1: toured |" in text and "| engine/b.py | 1 | 1: " in text
