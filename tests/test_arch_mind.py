"""A mind and a skill are closed behind their interfaces (DG-1, QA-38), and what a person is told without noticing it is on one list
(engine/looks.py). Counted on the syntax tree; a name held in a variable is not seen."""
import ast
import pathlib

from cybertron2.engine import looks, minds

ENGINE = pathlib.Path(__file__).resolve().parents[1] / "cybertron2" / "engine"
MINDS = {"minds.py", "perceive.py", "memory.py", "prompt.py", "view.py", "core.py"}     # the minds' own modules
VIEWS = {"here.py", "views.py"}                                                 # a person's view of themselves; analyses of a saved run
SKILL = {"knowledge.py", "learning.py"}


def _trees():
    for p in sorted(ENGINE.rglob("*.py")):
        rel = p.relative_to(ENGINE)
        if "tests" not in rel.parts:
            yield str(rel), ast.parse(p.read_text())


def _table(n, key) -> bool:
    """`s["key"]` or `s.get("key")` on a world's state."""
    if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant) and n.slice.value == key:
        of = ast.unparse(n.value)
    elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("get", "setdefault") and n.args \
            and isinstance(n.args[0], ast.Constant) and n.args[0].value == key:
        of = ast.unparse(n.func.value)
    else:
        return False
    return of in ("s", "w") or of.endswith(".s")


def test_only_the_minds_own_modules_open_a_mind():
    bad = []
    for rel, tree in _trees():
        if rel in MINDS | VIEWS:
            continue
        for n in ast.walk(tree):
            opens = _table(n, "mind") or (isinstance(n, ast.Attribute) and n.attr == "store" and ast.unparse(n.value).split(".")[-1] in ("mind", "m")) \
                or (isinstance(n, ast.Call) and ast.unparse(n.func) in ("MD.of", "PC.store"))
            if opens:
                bad.append(f"{rel}:{n.lineno} {ast.unparse(n)[:60]}")
    assert not bad, f"go through minds.takes_in, hears, reads or knows instead: {bad}"


def test_only_the_skill_modules_open_what_one_knows_how_to_do():
    bad = []
    for rel, tree in _trees():
        if rel in SKILL | VIEWS:
            continue
        for n in ast.walk(tree):
            if _table(n, "know") or (isinstance(n, ast.Attribute) and n.attr == "know" and ast.unparse(n.value).split(".")[-1] == "mind"):
                bad.append(f"{rel}:{n.lineno} {ast.unparse(n)[:60]}")
    assert not bad, f"ask knowledge.how_well, level_of, held or rec instead: {bad}"


def _taken_from_the_world() -> dict:
    """{name: where}: what the writers of messages ask of the place view, the world, or another module given either."""
    out = {}
    for m in looks.WRITERS:
        for n in ast.walk(ast.parse((ENGINE / f"{m}.py").read_text())):
            if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in ("here", "w"):
                out.setdefault(f"{n.value.id}.{n.attr}", f"{m}.py:{n.lineno}")
            elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) \
                    and n.func.value.id.isupper() and n.func.value.id not in ("PR", "MD") and n.args and isinstance(n.args[0], ast.Name) \
                    and n.args[0].id in ("here", "w"):
                out.setdefault(f"{n.func.value.id}.{n.func.attr}", f"{m}.py:{n.lineno}")
    return out


def test_what_a_person_is_told_without_noticing_is_on_the_list_of_looks():
    used, listed = _taken_from_the_world(), {x for names in looks.LOOKS.values() for x in names} | set(looks.NOT_FACTS)
    new = {k: v for k, v in used.items() if k not in listed}
    assert not new, f"plain to see? then list it with its reason in engine/looks.py; else it goes through the mind: {new}"
    assert not listed - set(used), f"listed in engine/looks.py and used by nothing: {sorted(listed - set(used))}"


def test_an_undeclared_way_or_kind_is_refused():
    import pytest

    class W:
        s, d = {"mind": {"Ann": {"today": {"heard": []}}}}, 3
    minds.takes_in(W, "Ann", "saw", ("thing", "x"), {"text": "a pot"})
    assert minds.knows(W, "Ann", "thing", "x") == {"text": "a pot"} and minds.knows(W, "Ann", "way", "x") is None
    assert minds.hears(W, "Ann", "Bob", "rain soon", "told") == "Bob: rain soon"
    assert minds.today(W, "Ann", "heard") == ["(to you) Bob told you: rain soon"]
    for way, about in (("dreamt", ("thing", "x")), ("saw", ("mood", "x"))):
        with pytest.raises(KeyError):
            minds.takes_in(W, "Ann", way, about, {})
