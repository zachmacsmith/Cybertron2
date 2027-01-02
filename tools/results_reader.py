"""This tree's reader of results (cybertron2/engine/results.py) as `RS`, whichever tree's engine is playing: a comparison plays an
older engine too, whose acts return plain words and which has no such module. It stands alone, so it loads by its path."""
import importlib.util
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_this_trees_results", Path(__file__).resolve().parents[1] / "cybertron2/engine/results.py")
RS = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = RS                                                  # dataclasses look their module up by name
_spec.loader.exec_module(RS)


def result(x):
    """What an act came to, from either engine: a result as it is, an older engine's words read."""
    return RS.load(x) if isinstance(x, str) else x
