"""The rules written blind from the wiki (checks/rules/life.py, page.py; W4-6): each catches the fault planted for it, passes the same
done right, and looks at a case at all: a rule that finds nothing must be shown able to."""
import pytest

from checks import rules as R
from tests.test_journal_rules import DATA, Made, row

LIFE = {"lifespan": 32, "pregnancy": {"days": 2}}
ITEMS = {"grain": {"weight": 1, "food": 0.7, "raw": 0.2, "cook": True}, "milk": {"weight": 1, "food": 0.25}, "crude tool": {"weight": 1.5}}
SPEC = {"lifespan": 32, "agents": {"Ann": {"household": "Reed", "born": -20, "stage": "adult", "role": "head", "holdings": {"grain": 8}},
                                   "Bob": {"household": "Reed", "born": -20, "stage": "adult"}, "Cat": {"household": "Ash", "born": -20, "stage": "adult"}},
        "buildings": {"reed_house": {"name": "Reed House", "household": "Reed", "stock": {"grain": 50}}},
        "herds": {"h": {"cows": 2, "oxen": 1, "bulls": 0}}}
TABLES = {**DATA, "ITEMS": ITEMS, "LIFE": LIFE}
LONG = "I will sow our two plots by the river first and then gather firewood at the copse."


def made(changes=(), asked=()):
    return Made(changes, asked=asked, spec=SPEC, data=TABLES)


def person(field, value, day=0, step=None, who="Ann", **k):
    return row("set", day, step or f"d{day}.night", ref=["person", who], field=field, value=value, **k)


def thing(kind, which, field, value, day=0, **k):
    return row("set", day, f"d{day}.night", ref=[kind, which], field=field, value=value, **k)


def page(who, text, day=1, **reply):
    return (day, f"d{day}.decide", who, "decision", text, reply)


def asks(who, kind, day=0, text="## Now\n", **reply):
    return (day, f"d{day}.{'decide' if kind == 'decision' else kind}", who, kind, text, reply)


def dies(of, day=0):
    return (day, f"d{day}.night", "die", "A", {"person": "Ann", "cause": of}, {}, "A")


def born(day, mother="Ann", who="Dot"):
    return row("born", day, f"d{day}.night", mother=mother, father="Bob", result=who)


WORK = row("create", 1, dst="hands:Cat", item="grain", qty=1)
GAVE = row("transfer", src="hands:Bob", dst="hands:Ann", item="grain", qty=2, cause={"actor": "Bob", "verb": "give"})
OWES = row("agree", node="A", rec={"made_by": ["Ann", "Bob"], "status": "open", "legs": []}, result="A7")
LEGS = {"made_by": ["Ann", "Bob"], "status": "done", "legs": [{"item": "grain", "qty": 2, "when": {"now": True}, "from": "Ann", "to": "Bob"}]}
BARGAIN = row("agree", node="A", rec=LEGS, result="A8", cause={"actor": "Bob", "verb": "accept"})
HOME = asks("Ann", "evening", text="You are at Reed House for the evening. With you: Bob.")
HUNGRY = [person("missed", 1), WORK]
TELL = [{"to": "Bob", "text": LONG}]
STAGES = [person("stage", "elder", 20 + d, who=w) for w, d in (("Ann", 0), ("Bob", 0))]

CASES = {                                        # rule: (the fault planted, the same done right)
    "age": (made([*STAGES, person("stage", "elder", 30, who="Cat")]), made([*STAGES, person("stage", "elder", 20, who="Cat")])),
    "birth": (made([born(2)]), made([person("pregnant", 0), born(2)])),
    "hunger count": (made([person("missed", 1), person("missed", 3, 1)]), made([person("missed", 1), person("missed", 2, 1), person("missed", 0, 2)])),
    "cause of death": (made([dies("old age")]), made([person("stage", "elder"), dies("old age", 1)])),
    "fire": (made([thing("building", "reed_house", "fire", True)]),
             made([row("destroy", step="d0.night", src="stock:reed_house", item="firewood", qty=1, why="fire"), thing("building", "reed_house", "fire", True)])),
    "building": (made([thing("building", "reed_house", "level", 3)]),
                 made([thing("building", "reed_house", "level", 4), thing("building", "reed_house", "level", 5, 1, cause={"actor": "Ann"})])),
    "herds": (made([thing("herd", "h", "oxen", 2)]),
              made([row("split_herd", like="h", take={"cows": 1}, result="h-2"), thing("herd", "h", "oxen", 0, 1)])),
    "head": (made([dies("a bear"), row("create", 9, dst="hands:Bob", item="grain", qty=1)], [page("Bob", "", d) for d in range(10)]),
             made([dies("a bear"), row("office", 1, "d1.dawn", inst="Reed", field="head", value="Bob"),
                   row("create", 9, dst="hands:Bob", item="grain", qty=1)], [page("Bob", "", d) for d in range(10)])),
    "milk": (made([row("create", dst="hands:Ann", item="milk", qty=2), row("rot", step="d0.night", container="hands:Ann", result={"milk": 1}), WORK]),
             made([row("create", dst="hands:Ann", item="milk", qty=2), row("rot", step="d0.night", container="hands:Ann", result={"milk": 2}), WORK])),
    "carried told": (made([WORK], [page("Ann", "You are fed. You carry: 5 grain (weight 5 of the 10 you can travel with).")]),
                     made([WORK], [page("Ann", "You are fed. You carry: 8 grain (weight 8 of the 10 you can travel with).")])),
    "store told": (made([WORK], [page("Ann", "- Reed House's store since you last looked: grain -3 (now 40).")]),
                   made([WORK], [page("Ann", "- Reed House's store since you last looked: grain -3 (now 50).")])),
    "hunger told": (made([row("harm", step="d0.night", person="Ann", hunger=-1), WORK], [page("Ann", "You are fed. You carry: 8 grain")]),
                    made([row("harm", step="d0.night", person="Ann", hunger=-1), WORK], [page("Ann", "You are hungry. You carry: 8 grain")])),
    "company told": (made(asked=[page("Ann", "You are at Ford. Here today: Cat."), page("Bob", "You are at Ford. Here today: Ann, Cat.")]),
                     made(asked=[page("Ann", "You are at Ford. Here today: Bob, Cat."), page("Bob", "You are at Ford. Here today: Ann, Cat.")])),
    "private word": (made(asked=[asks("Ann", "evening", tell=TELL), page("Bob", "- nothing"), asks("Bob", "evening")]),
                     made(asked=[asks("Ann", "evening", tell=TELL), asks("Bob", "evening"), page("Bob", f"- Ann told you in the evening: {LONG}")])),
    "memory kept": (made(asked=[asks("Ann", "memory", memory=LONG), page("Ann", "## Your memory\nI will sow our two plots by the river first and then")]),
                    made(asked=[asks("Ann", "memory", memory=LONG), page("Ann", f"## Your memory\n{LONG}")])),
    "no goods in hand": (made([row("create", dst="hands:Cat", item="grain", qty=1)], [asks("Ann", "evening", text="## Your day\n- Refused: move: there is no grain in your hands\n")]),
                         made([row("destroy", src="hands:Ann", item="grain", qty=8, result=8)],
                              [asks("Ann", "evening", text="## Your day\n- Refused: move: there is no grain in your hands\n")])),
    "hungry beside food": (made(HUNGRY, [HOME, page("Ann", "- Reed House this morning: quiet.\nLast night you ate nothing: there was nothing more you could eat.")]),
                           made(HUNGRY, [HOME, page("Ann", "- Reed House this morning: quiet.\nLast night you ate nothing: rule 1 kept back the grain.")])),
    "gift told": (made([GAVE], [asks("Ann", "evening"), page("Ann", "- a quiet night")]),
                  made([GAVE], [asks("Ann", "evening"), page("Ann", "- Bob gave 2 grain to Ann")])),
    "debt told": (made([OWES], [page("Ann", "nothing owed")]), made([OWES], [page("Ann", "- A7: you owe Bob 2 grain")])),
    "trade": (made([BARGAIN]), made([row("transfer", src="hands:Ann", dst="hands:Bob", item="grain", qty=2, cause={"actor": "Bob"}), BARGAIN])),
}


def test_every_trial_rule_has_a_planted_fault():
    assert set(CASES) == {k for k, v in R.STATE.items() if v == "trial"}


@pytest.mark.parametrize("name", CASES)
def test_the_planted_fault_is_caught_and_the_right_way_passes(name):
    bad, good = CASES[name]
    got = R.run(bad, [name])[name]
    assert isinstance(got, list) and got, got
    assert R.run(good, [name])[name] == [] and R.LOOKED[name] > 0


def test_a_reply_lost_past_the_third_word_is_its_own_kind():
    words = [{"to": "Bob", "text": f"{n}: {LONG}"} for n in ("one", "two", "three", "four")]
    heard = " ".join(f"- Ann: {w['text']}" for w in words[:3])
    got = R.run(made(asked=[asks("Ann", "decision", tell=words), asks("Bob", "evening", text=heard), page("Bob", "")]), ["private word"])["private word"]
    assert [b.group for b in got] == ["past the third word of one reply"]


def test_a_memory_lost_at_a_change_of_model_says_so():
    got = R.run(made([person("model", "another", 1, "d1.dawn")], [asks("Ann", "memory", memory=LONG), page("Ann", "nothing")]), ["memory kept"])["memory kept"]
    assert [b.group for b in got] == ["lost when another model took over"]
