"""The body is closed behind its interface (DG-1): what is in a person's body is read and written in engine/body/ alone, and every death
goes through it. Counted on the syntax tree: a field's name read by key from anything, and the primitives that change a body applied
anywhere else. A name held in a variable is not seen."""
import ast
import pathlib

from cybertron2.engine import body

ENGINE = pathlib.Path(__file__).resolve().parents[1] / "cybertron2" / "engine"
HIDDEN = set(body.FIELDS)
# Places where the same word is another thing, or that make the record: (file, field) with the reason.
ALLOWED = {
    ("owners/people.py", "hunger"): "the record made, from the world file", ("owners/people.py", "missed"): "the same",
    ("owners/people.py", "pregnant"): "the same", ("owners/people.py", "gap_until"): "the same",
    ("world.py", "frailty"): "PHYSICS frailty: the range a person's is drawn from",
    ("features/wild/groups.py", "hunger"): "a wild kind's drive", ("features/wild/conditions.py", "wounded"): "a wounded beast",
}
ANALYSES = {"tables.py"}                                                      # tables made from a saved run of any engine version (DA-14: analyses read all)
# BODY: its groups of signs; body: what body.whole answered
RECORDS = {"rec", "log", "d.rec", "n.rec", "self.rec"}                        # the night's and the book's records: "missed" is a list there


def _trees():
    for p in sorted(ENGINE.rglob("*.py")):
        rel = p.relative_to(ENGINE)
        if "tests" not in rel.parts and rel.parts[0] != "body" and str(rel) not in ANALYSES:
            yield str(rel), ast.parse(p.read_text())


def _key(n):
    if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant):
        return n.slice.value, ast.unparse(n.value)
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("get", "setdefault", "pop") and n.args \
            and isinstance(n.args[0], ast.Constant):
        return n.args[0].value, ast.unparse(n.func.value)
    return None, None


def test_nothing_outside_the_body_reads_what_is_in_it():
    bad = []
    for rel, tree in _trees():
        for n in ast.walk(tree):
            k, of = _key(n)
            if k in HIDDEN and (rel, k) not in ALLOWED and of not in RECORDS and of not in ("BODY", "body"):
                bad.append(f"{rel}:{n.lineno} {of}[{k}]")
    assert not bad, f"ask the body (engine/body/) instead: {bad}"


def test_only_the_body_changes_a_body_or_carries_out_a_death():
    bad = []
    for rel, tree in _trees():
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "apply" and n.args \
                    and isinstance(n.args[0], ast.Constant):
                field = next((k.value.value for k in n.keywords if k.arg == "field" and isinstance(k.value, ast.Constant)), None)
                if n.args[0].value in ("harm", "die") or field in HIDDEN:
                    bad.append(f"{rel}:{n.lineno} {n.args[0].value} {field or ''}")
    assert not bad, f"tell the body what happened (engine/body/) instead: {bad}"


def test_a_condition_added_to_the_body_shows_with_no_other_edit():
    """A group of signs the person's rows do not name is still among them, last."""
    from cybertron2.engine import signs as SG
    from cybertron2.engine.body.signs import GROUPS
    ids = {id(r) for r in SG.PERSON}
    assert all(id(r) in ids for rows in GROUPS.values() for r in rows)


def test_a_death_of_any_cause_in_a_body_is_told_by_that_cause(monkeypatch):
    """What a body dies of comes from the body: the night names no condition of its own."""
    from cybertron2.engine import night as N
    from cybertron2.engine.world import World, load_spec
    w = World(load_spec("cybertron2/specs/valley_s5.yaml"))
    who = w.agents_acting()[0]
    monkeypatch.setattr(body, "passes", lambda w_, n: "a fever" if n == who else None)
    n = N.begin(w)
    N.bodies(n)
    assert n.rec["deaths"] == [who] and not w.s["people"][who]["alive"]
    assert [e["text"] for e in w.s["events"] if e["kind"] == "death"] == [f"{who} died in the night, of a fever"]
