"""The rules read from a run's journal (checks/rules, D4-128): each catches the fault planted for it, passes the same happening done right,
and says "not checked" of a run it cannot read."""
import json

import pytest

from checks import rules as R
from checks import worlds as W
from checks.journal import Change, Event, Journal

SPEC = {"agents": {"Ann": {"household": "Reed", "holdings": {"grain": 8}}, "Bob": {"household": "Reed"}, "Cat": {"household": "Ash"}},
        "buildings": {"reed_house": {"name": "Reed House", "household": "Reed", "stock": {"grain": 5}},
                      "ash_house": {"name": "Ash House", "household": "Ash"}},
        "roads": [["A", "B", 1, {}, "track"]]}
DATA = {"ITEMS": {"grain": {"weight": 1}, "handcart": {"weight": 0, "carry": 115, "track": True}, "crude tool": {"weight": 1.5}},
        "PHYSICS": {"carry": {"foot": 10}}}


class Made(Journal):
    """A journal made of the rows a test gives."""

    def __init__(self, changes=(), events=(), asked=(), spec=SPEC, data=DATA):
        self.spec, self.data, self.events = spec, data, list(events)
        self.changes = [Change(i, *c) for i, c in enumerate(changes)]
        from checks.journal import Asked
        self.asked = [Asked(*q) for q in asked]


def row(prim, day=0, step=None, place="A", cause=None, result=None, **a):
    return (day, step or f"d{day}.work", prim, place, a, cause or {}, result)


def evening(who, did, day=0, acts=()):
    return (day, f"d{day}.evening", who, "evening", f"## This evening\nhome\n\n## Your day\n{did}\n\n## Tonight\n", {"actions": list(acts)})


def morning(who, text, day=1, acts=()):
    return (day, f"d{day}.decide", who, "decision", f"## Now\nday\n\n## What happened yesterday\n{text}\n\n## You\nfed", {"actions": list(acts)})


SLEEP = {"do": "sleep", "at": "Reed House"}
OUT = row("set", step="d0.night", ref=["person", "Ann"], field="slept_out", value={"day": 0})
DIES = (0, "d0.work", "die", "A", {"person": "Ann", "cause": "a bear"}, {}, "A")
TOLD = Event(0, "d0.work", "A", "death", None, "Ann", "Ann died")
GO = row("depart", person="Ann", road="road:A-B", to="B")
GIVE = {"do": "hunt the wild", "with": "Bob"}


def book(*words):
    return row("book", key="house:Reed", value={"rules": [{"words": w} for w in words]})


WEIR = {**SPEC, "buildings": {**SPEC["buildings"], "w": {"name": "the weir", "monument": "weir"}}}
CASES = {                                        # rule: (the fault planted, the same done right)
    "goods": (Made([row("destroy", src="stock:reed_house", item="grain", qty=6, result=6)]),
              Made([row("destroy", src="stock:reed_house", item="grain", qty=5, result=5)])),
    "store in a monument": (Made([row("transfer", src="hands:Ann", dst="stock:w", item="grain", qty=2)], spec=WEIR),
                            Made([row("transfer", src="hands:Ann", dst="stock:reed_house", item="grain", qty=2)], spec=WEIR)),
    "load": (Made([row("create", dst="hands:Ann", item="grain", qty=4), GO]),
             Made([row("create", dst="hands:Ann", item="grain", qty=90), row("create", dst="hands:Ann", item="handcart", qty=1), GO])),
    "dead": (Made([DIES, row("create", dst="hands:Ann", item="grain", qty=1, cause={"actor": "Ann", "verb": "gather"})]),
             Made([row("create", dst="hands:Ann", item="grain", qty=1, cause={"actor": "Ann", "verb": "gather"}), DIES])),
    "death told": (Made([DIES]), Made([DIES], [TOLD])),
    "one place": (Made([row("create", dst="hands:Ann", item="grain", qty=1, cause={"actor": "Ann", "verb": "gather", "node": n}) for n in "AB"]),
                  Made([row("create", dst="hands:Ann", item="grain", qty=1, cause={"actor": "Ann", "verb": "gather", "node": "A"}), GO,
                        row("arrive", day=1, place="B", person="Ann"),
                        row("create", day=1, dst="hands:Ann", item="grain", qty=1, cause={"actor": "Ann", "verb": "gather", "node": "B"})])),
    "bed asked": (Made([OUT], asked=[evening("Ann", "- You rested.", acts=[SLEEP]),
                                     morning("Ann", "You did: You mean to sleep at Reed House tonight, if a bed is free. You slept out.\n"
                                                    "Heard:\n- Bob said: no bed is free")]),
                  Made([OUT], asked=[evening("Ann", "- You rested.", acts=[SLEEP]),
                                     morning("Ann", "You did: You lay down at Reed House, but every bed was taken. You slept out.")])),
    "company asked": (Made(asked=[(0, "d0.decide", "Ann", "decision", "## Now\n", {"actions": [GIVE]}), evening("Ann", "- You hunted the wood."),
                                  evening("Bob", "- You rested.")]),
                      Made(asked=[(0, "d0.decide", "Ann", "decision", "## Now\n", {"actions": [GIVE]}),
                                  evening("Ann", "- You hunted the wood alone: Bob did not hunt today.")])),
    "inner names": (Made(asked=[morning("Ann", "- reed_house, 2 days ago: smoke")]), Made(asked=[morning("Ann", "- Reed House, 2 days ago: smoke")])),
    "others' rules": (Made([OUT], asked=[evening("Cat", "- Against the household's rule 2: Ann ate grain")]),
                      Made([OUT], asked=[evening("Bob", "- Against the household's rule 2: Ann ate grain")])),
    "held twice": (Made([book("keep the seed", "keep the seed")]), Made([book("keep the seed"), book("keep the seed", "bar the door")])),
}


def test_every_rule_has_a_planted_fault():
    from tests.test_blind_rules import CASES as BLIND
    assert set(CASES) | set(BLIND) == set(R.RULES)


@pytest.mark.parametrize("name", sorted(CASES))
def test_a_rule_catches_its_fault_and_passes_the_same_done_right(name):
    bad, good = (R.run(j, [name])[name] for j in CASES[name])
    assert isinstance(bad, list) and len(bad) >= 1, bad
    assert good == []


def test_a_second_death_is_caught():
    got = R.run(Made([DIES, DIES], [TOLD]), ["dead"])["dead"]
    assert [b.group for b in got] == ["dies twice"]


def test_a_run_a_rule_cannot_read_is_not_checked_never_passed():
    empty = Made(spec=SPEC, data={})
    got = R.run(empty, ["goods", "load", "bed asked", "company asked", "inner names", "others' rules"])
    assert all(isinstance(v, str) for v in got.values()), got


def test_a_bot_runs_journal_is_read_and_its_goods_add_up(tmp_path):
    from cybertron2.engine import run as Run
    Run.run("cybertron2/specs/valley_s5.yaml", str(tmp_path / "r"), days=2, bots=True)
    j = Journal(tmp_path / "r")
    got = R.run(j)
    assert j.changes and j.events and isinstance(got["goods"], list)
    assert got["goods"] == [] and got["dead"] == [] and got["one place"] == []


def test_a_resumed_steps_earlier_answers_are_read():
    class J(Made):
        def _table(self, name, cols):
            return {"steps": [("d0.evening", 1, "aborted"), ("d0.evening", 2, "committed"), ("d1.evening", 1, "aborted")],
                    "responses": [(k, json.dumps({"n": k})) for k in ("Ann.1", "Ann.2", "later")],
                    "requests": [("Ann.1", "d0.evening", "Ann", "evening", "x"), ("Ann.2", "d0.evening", "Ann", "evening", "x"),
                                 ("unanswered", "d0.evening", "Bob", "evening", "x"), ("later", "d1.evening", "Ann", "evening", "x")],
                    "blobs": []}[name]
    j = J()
    del j.__dict__["asked"]
    assert [q.reply["n"] for q in j.asked] == ["Ann.1", "Ann.2"]                # both waves, though the first was asked before the stop


def test_every_world_file_has_one_job():
    import yaml
    assert W.faults(yaml.safe_load(W.LIST.read_text()), W.files()) == []


def test_the_world_list_refuses_what_it_should():
    listed = {"jobs": {"recipe": "", "trial": ""}, "worlds": {"a": ["trial", "x", "y"], "b": ["toy", "x", "y"], "c": ["trial", "x"], "d": ["recipe", "x", "y"]}}
    got = "\n".join(W.faults(listed, {"b", "c", "d", "e"}, read=lambda f: "agents: {}"))
    for bit in ("e: not on the list", "a: on the list, and there is no such file", "b: 'toy' is not a job", "c: wants three things", "d: is a recipe but has people"):
        assert bit in got


def test_a_step_the_day_went_on_from_is_read_though_it_was_never_marked_done():
    from checks.journal import Journal

    class Told(Journal):
        def __init__(self, steps):
            self.tables = {"steps": steps, "responses": [("a", '{"why": "x"}')], "requests": [("a", "d3.decide", "Ann", "decision", "m")], "blobs": []}

        def _table(self, name, cols):
            return self.tables[name]
    assert len(Told([("d3.decide", 1, "aborted"), ("d3.talk.0", 1, "committed")]).asked) == 1
    assert len(Told([("d3.decide", 1, "aborted"), ("d4.dawn", 1, "committed")]).asked) == 0


def test_a_weir_refused_is_told_though_the_refusal_calls_it_a_build():
    from checks.rules.asked import AS
    assert "build" in AS["weir"]
