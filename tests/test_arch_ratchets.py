"""The overhaul's ratchets (W-112, DA-18): counts of the joins the restructure removes. Each may only fall. When a change lowers
one, lower its number here in the same commit; a change that raises one is refused until it is written another way.

- `._w`: a view (Here, Mind) reaching through to its world outside here.py.
- generic set: writes through the untyped `apply("set", ...)` primitive instead of a named one.
- mind writers: files that touch `s["mind"]` (the target is one, the Minds owner).
- world imports: engine modules world.py imports.
- data mutations: top-level statements in data.py that change a table after it is written (a patch, an update, a registration).
- data feature imports: feature modules data.py imports to fill its tables.
"""
from __future__ import annotations

import ast
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PKG = ROOT / "cybertron2"

CEILING = {
    "._w": 74,
    "generic set": 188,
    "mind writers": 12,
    "world imports": 55,
    "data mutations": 18,
    "data feature imports": 8,
}


def _py(skip=()):
    for p in sorted(PKG.rglob("*.py")):
        if not any(part in skip for part in p.parts):
            yield p


def count_w() -> int:
    return sum(len(re.findall(r"\._w\b", p.read_text())) for p in _py() if p != PKG / "engine" / "here.py")


def count_set() -> int:
    return sum(p.read_text().count('apply("set"') for p in _py())


def count_mind_writers() -> int:
    return sum(1 for p in _py() if 's["mind"]' in p.read_text())


def count_world_imports() -> int:
    return sum(1 for line in (PKG / "engine" / "world.py").read_text().splitlines() if "from cybertron2" in line)


def _data_tree():
    return ast.parse((PKG / "engine" / "data.py").read_text())


def _mutates(s) -> bool:
    """A call, a loop, or a write into a subscript at the top level of data.py."""
    if isinstance(s, ast.Expr):
        return isinstance(s.value, ast.Call)
    if isinstance(s, ast.Assign):
        return any(isinstance(t, ast.Subscript) for t in s.targets)
    if isinstance(s, ast.AugAssign):
        return isinstance(s.target, ast.Subscript)
    return isinstance(s, (ast.For, ast.While))


def count_data_mutations() -> int:
    return sum(1 for s in _data_tree().body if _mutates(s))


def count_data_feature_imports() -> int:
    n = 0
    for s in _data_tree().body:
        if isinstance(s, ast.ImportFrom) and s.module and s.module.startswith("cybertron2.") and ".rows." not in s.module + ".":
            n += len(s.names)
    return n


COUNTS = {
    "._w": count_w,
    "generic set": count_set,
    "mind writers": count_mind_writers,
    "world imports": count_world_imports,
    "data mutations": count_data_mutations,
    "data feature imports": count_data_feature_imports,
}


def test_the_joins_only_fall():
    over = {k: (f(), CEILING[k]) for k, f in COUNTS.items() if f() > CEILING[k]}
    assert not over, f"over the ratchet (now, ceiling): {over}"
