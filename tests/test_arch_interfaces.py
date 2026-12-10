"""Every name a feature's interface lists can be read (DA-25 item 5c).

The interfaces load their behaviour on first use (`__getattr__` over name lists: FARM, SIGNS, LAZY and the rest), so a name removed
from its module or misspelt in a list fails only when some code first reads it. This reads every listed name of every feature, one
test per feature, so such a name fails here at once.
"""
from __future__ import annotations

import ast
import importlib
import pathlib

import pytest

FEATURES = pathlib.Path(__file__).resolve().parents[1] / "cybertron2" / "engine" / "features"


def _listed(path: pathlib.Path) -> list:
    """The names an interface lists: what it imports by name, the strings of its upper-case tuples, and the keys of its LAZY table."""
    names = []
    for node in ast.parse(path.read_text()).body:
        if isinstance(node, ast.ImportFrom) and node.module and node.module != "__future__":
            names += [a.asname or a.name for a in node.names]
        targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) else []
        for t in targets:
            if not (isinstance(t, ast.Name) and t.id.isupper() and node.value is not None):
                continue
            v = node.value
            if isinstance(v, ast.Tuple) and v.elts and all(isinstance(e, ast.Constant) and isinstance(e.value, str) for e in v.elts):
                names += [e.value for e in v.elts]
            elif t.id == "LAZY" and isinstance(v, ast.Dict):
                names += [k.value for k in v.keys if isinstance(k, ast.Constant)]
    return sorted(set(names))


def _features() -> list:
    return sorted(p.parent.name for p in FEATURES.glob("*/api.py"))


def test_every_feature_has_an_interface_read_here():
    assert _features(), "no feature interfaces found under engine/features/*/api.py"


@pytest.mark.parametrize("feature", _features())
def test_every_name_an_interface_lists_can_be_read(feature):
    api = importlib.import_module(f"cybertron2.engine.features.{feature}.api")
    names = _listed(FEATURES / feature / "api.py")
    assert names, f"{feature}'s interface lists no names"
    missing = []
    for n in names:
        try:
            getattr(api, n)
        except AttributeError as e:
            missing.append(f"{n}: {e}")
    assert not missing, f"{feature}'s interface lists names that cannot be read: {missing}"
