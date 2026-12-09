"""The row files (build plan 1.4): each table of one feature lives in rows/<feature>.py and is read through data.py, the same object."""
import ast
import importlib
import inspect
import pkgutil

from cybertron2.engine import data as D
from cybertron2.engine import rows


def _tables(mod) -> list:
    """The tables a row file defines itself (assigned at its top level), not those it imports."""
    tree = ast.parse(inspect.getsource(mod))
    return [t.id for n in tree.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name) and t.id.isupper()]


def test_every_row_table_is_the_one_data_gives_and_is_defined_once():
    seen = {}
    for m in pkgutil.iter_modules(rows.__path__):
        mod = importlib.import_module(f"cybertron2.engine.rows.{m.name}")
        for name in _tables(mod):
            assert getattr(D, name) is getattr(mod, name), f"rows.{m.name}.{name} is not data.{name}"
            assert name not in seen, f"{name} defined in rows.{seen.get(name)} and rows.{m.name}"
            seen[name] = m.name
    assert seen
