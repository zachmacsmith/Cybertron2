"""The overhaul's ratchets (W-112, DA-18): counts of the joins the restructure removes. Each may only fall. When a change lowers
one, lower its number here in the same commit; a change that raises one is refused until it is written another way.

- `._w`: a view (Here, Mind) reaching through to its world outside here.py and the features' place.py files.
- `._w place`: the same in the features' place.py files (the view's queries each feature owns, moved out of here.py by DA-25 item
  2a; QA-101), counted on their own so a new one shows.
- generic set: writes through the untyped `apply("set", ...)` primitive instead of a named one.
- mind writers: files that touch `s["mind"]` (the target is one, the Minds owner).
- world imports: engine modules world.py imports.
- here imports: names here.py imports from the package's other modules (the view is the kernel's gateway and should name no
  feature; each forwarder to a feature adds one).
- data layers: writes onto a table in data.py after its own rows: each layer of a `_joined` composition, and any top-level patch
  (a call, a loop, a write into a subscript).
- data feature imports: names data.py imports from feature modules to fill its tables.
- engine imports tools: import statements in engine/ (features included) that name a tool above the engine (the land generator,
  the people generator, the capacity model, the world specs' makers); the target is none, the tools importing the engine and the
  engine none of them (DA-24, item 6).
- core names wild: lines in engine/ that import or call the wild package (cybertron2.engine.features.wild, its layer as WL); the target is none,
  the package reaching the core only through its slots (engine/packages.py).
"""
from __future__ import annotations

import ast
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import arch_measure as AM  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
PKG = ROOT / "cybertron2"

CEILING = {
    "._w": 65,
    "._w place": 8,      # 3 -> 5 (DA-25 2b): life's place module answers the load one carries and one's units with the view;
                         # 5 -> 8 (DA-25 2a): gear's place module answers one's gear in hand
    "generic set": 28,
    "mind writers": 2,
    "world imports": 33,   # 36 -> 33 (10 Dec): fallen with DA-25 items 1 and 2 (world.py asks building by id, its seeding moved)
    "here imports": 43,
    "data layers": 15,
    "data feature imports": 1,
    "core names wild": 16,
    "engine imports tools": 0,
    "tests reach feature modules": 31,   # DA-25 item 5b: (test file, module) pairs outside a feature's folder past its interface;
                                         # 83 -> 31 (10 Dec): the wild's tests moved into its folder (its lane); 30 -> 31, the wild's
                                         # bot-policy test asks the bots' Day and setting of their module, which left the interface (R5).
                                         # Each left seeds or patches another feature's records (QA-105 (10))
}


def _py(skip=()):
    for p in sorted(PKG.rglob("*.py")):
        if not any(part in skip for part in p.parts) and "tests" not in p.relative_to(PKG).parts:
            yield p


def _place(p) -> bool:
    return p.name == "place.py" and p.parent.parent.name == "features"


def count_w() -> int:
    return sum(len(re.findall(r"\._w\b", p.read_text())) for p in _py() if p != PKG / "engine" / "here.py" and not _place(p))


def count_w_place() -> int:
    return sum(len(re.findall(r"\._w\b", p.read_text())) for p in _py() if _place(p))


def count_set() -> int:
    return sum(p.read_text().count('apply("set"') for p in _py())


def count_mind_writers() -> int:
    return sum(1 for p in _py() if 's["mind"]' in p.read_text())


def count_here_imports() -> int:
    n = 0
    for s in ast.walk(ast.parse((PKG / "engine" / "here.py").read_text())):
        if isinstance(s, ast.ImportFrom) and s.module and s.module.startswith("cybertron2"):
            n += len(s.names)
    return n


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


def _layers(s) -> int:
    """The layers of a `TABLE = _joined(TABLE, *layers)` statement."""
    v = s.value if isinstance(s, ast.Assign) else None
    if isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id == "_joined":
        return sum(1 for a in v.args[1:] if not isinstance(a, ast.Starred))     # a package's layers are its own
    return 0


def count_data_layers() -> int:
    return sum(_layers(s) + (1 if _mutates(s) else 0) for s in _data_tree().body)


def count_core_names_wild() -> int:
    pat = re.compile(r"cybertron2\.(?:engine\.features\.)?wild\b|\b_?WL\d?\.|\bhere_?\.wild\b")
    return sum(1 for p in (PKG / "engine").glob("*.py") for line in p.read_text().splitlines() if pat.search(line))


def count_data_feature_imports() -> int:
    n = 0
    for s in _data_tree().body:
        if isinstance(s, ast.ImportFrom) and s.module and s.module.startswith("cybertron2.") and ".rows." not in s.module + ".":
            n += len(s.names)
    return n


TOOLS = ("cybertron2.landgen", "cybertron2.peoplegen", "cybertron2.capacity", "cybertron2.specs")


def count_engine_imports_tools() -> int:
    """Import statements anywhere in engine/ (inside functions too) naming one of the tools above it."""
    n = 0
    for p in sorted((PKG / "engine").rglob("*.py")):
        if "tests" in p.relative_to(PKG).parts:                               # a feature's own tests may use the tools (DA-25 item 5a)
            continue
        for s in ast.walk(ast.parse(p.read_text())):
            names = [s.module or ""] if isinstance(s, ast.ImportFrom) else [a.name for a in s.names] if isinstance(s, ast.Import) else []
            if isinstance(s, ast.ImportFrom) and s.module == "cybertron2":
                names = [f"cybertron2.{a.name}" for a in s.names]
            n += sum(1 for m in names if any(m == t or m.startswith(t + ".") for t in TOOLS))
    return n


COUNTS = {
    "._w": count_w,
    "._w place": count_w_place,
    "generic set": count_set,
    "mind writers": count_mind_writers,
    "world imports": count_world_imports,
    "here imports": count_here_imports,
    "data layers": count_data_layers,
    "data feature imports": count_data_feature_imports,
    "core names wild": count_core_names_wild,
    "engine imports tools": count_engine_imports_tools,
    "tests reach feature modules": lambda: sum(AM.test_module_reaches().values()),
}


def test_the_joins_only_fall():
    over = {k: (f(), CEILING[k]) for k, f in COUNTS.items() if f() > CEILING[k]}
    assert not over, f"over the ratchet (now, ceiling): {over}"
