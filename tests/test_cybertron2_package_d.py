"""Package D (37.2's brief 02w §2): partners, trying and conception, pregnancy, birth, infants and children, coming of age, old
age, succession (spec/life/birth_and_death.md: D2-138 to D2-153)."""
import copy

import pytest

from cybertron2.engine import day as DY

from cybertron2.peoplegen import generate as GEN
from cybertron2.engine.features.life import api as LF
from cybertron2.engine import verbs as V
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.owners import people as PE

SPEC = load_spec("cybertron2/specs/valley_s5.yaml")
COUPLES = [("Rohese", "Warin"), ("Sibyl", "Edric"), ("Edith", "Simkin")]


def world(seed=None, **patch):
    s = copy.deepcopy(SPEC)
    s["children"] = {"on": True, "dial": "low"}
    if seed is not None:
        s["seed"] = seed
    s.update(patch)
    w = World(s)
    w.s["today"] = DY.blank_today()
    return w


def do(w, who, **a):
    return V.do(Here(w, who), Mind(w, who), a).text


def home(w, who):
    return next(b for b in w.homes(who) if w.s["buildings"][b]["node"] == w.at(who))


class Fixed:
    def __init__(self, x):
        self.x = x

    def random(self):
        return self.x

    def choice(self, seq):
        return sorted(seq)[0]


def fix_rng(monkeypatch, w, x, kinds=None):
    real = w.rng
    monkeypatch.setattr(w, "rng", lambda *parts: Fixed(x) if kinds is None or parts[0] in kinds else real(*parts))


def night_life(w, missed=(), where=None):
    rec = {"missed": list(missed)}
    where = where or {n: (home(w, n) if w.homes(n) and w.at(n) else None) for n in w.living()}
    return LF.night(w, w.s["today"], rec, where)


def next_day(w):
    w.s["day"] += 1
    w.s["events"] = []
    w.s["today"] = DY.blank_today()
    DY.dawn(w)


# ---------------------------------------------------------------------- trying (D2-138, D2-146, D2-152)
def test_no_conception_unless_both_try_and_same_sex_or_pregnant_refused(monkeypatch):
    w = world()
    f, m = COUPLES[0]
    assert w.at(f) == w.at(m)
    fix_rng(monkeypatch, w, 0.0, {"conceive"})
    assert do(w, f, do="try", **{"with": m, "units": 2}).startswith("You spent 2 units")
    night_life(w)
    assert w.s["people"][f]["pregnant"] is None                                  # only one of them tried
    w.s["today"] = DY.blank_today()
    do(w, f, do="try", **{"with": m, "units": 1})
    do(w, m, do="try", **{"with": f, "units": 1})
    night_life(w)
    assert w.s["people"][f]["pregnant"] == w.d
    other = next(n for n in w.present(w.at(m)) if n != m and w.s["people"][n]["sex"] == "m" and w.s["people"][n]["stage"] == "adult"
                 ) if any(n != m and w.s["people"][n]["sex"] == "m" and w.s["people"][n]["stage"] == "adult" for n in w.present(w.at(m))) else None
    if other:
        assert do(w, m, do="try", **{"with": other}).startswith("Refused")       # same sex
    w.s["day"] += 1                                                                # her pregnancy shows: refused
    assert do(w, m, do="try", **{"with": f}).startswith("Refused")
    w.s["people"][f].update(pregnant=None, gap_until=w.d + 2)
    assert do(w, f, do="try", **{"with": m}).startswith("Refused")               # in the gap after a birth


def test_children_off_has_no_try():
    w = world(children={"on": False})
    f, m = COUPLES[0]
    assert do(w, f, do="try", **{"with": m}).startswith("Refused")


def test_a_child_does_the_heads_standing_order():
    w = world()
    head = w.head(w.household_of("Piers"))
    assert do(w, head, do="order", what="forage").startswith("Your household's children will")
    assert do(w, "Piers", do="order", what="forage").startswith("Refused") if "Piers" in w.agents_acting() else True
    got = {n: V.do(Here(w, n), Mind(w, n), act).text for n, act in LF.children_orders(w).items()}
    assert "Piers" in got and not got["Piers"].startswith("Refused: work") and not got["Piers"].startswith("Refused: gather: you")


# ---------------------------------------------------------------------- days everywhere (D2-139, D2-153)
def test_the_stages_follow_days_since_birth_and_scale_with_the_lifespan():
    assert LF.spans() == [("infant", 2), ("child", 4), ("youth", 6), ("adult", 20)]
    assert LF.spans(16) == [("infant", 1), ("child", 2), ("youth", 3), ("adult", 10)]
    w = world(agents={**SPEC["agents"], "Piers": {**SPEC["agents"]["Piers"], "born": -7}})
    assert w.s["people"]["Piers"]["stage"] == "youth"
    w.s["day"] = 6
    LF.dawn(w)
    assert w.s["people"]["Piers"]["stage"] == "adult"


def test_a_generated_world_is_dated_in_days():
    base = load_spec("cybertron2/specs/valley.yaml") if __import__("os").path.exists("cybertron2/specs/valley.yaml") else None
    if base is None:
        pytest.skip("no valley base")
    spec = GEN.build(copy.deepcopy(base), 5)
    for n, a in spec["agents"].items():
        assert isinstance(a["born"], int) and a["born"] <= 0
        assert LF.stage_of(-a["born"], LF.lifespan()) == a["stage"]
    assert not any("age" in a for a in spec["agents"].values())


def test_succession_heir_else_most_named_else_eldest():
    w = world()
    hh = w.household_of("Edric")
    head = w.head(hh)
    heir = next(x for x in w.members(hh) if x != head and w.s["people"][x]["stage"] == "adult")
    assert do(w, head, do="name", heir=heir).startswith("You named")
    w.apply("die", w.at(head), person=head, cause="old age")
    assert w.head(hh) == heir
    w2 = world()
    head = w2.head(hh)
    w2.apply("die", w2.at(head), person=head, cause="old age")
    sc = w2.s["institutions"][hh]["succession"]
    assert sc and w2.head(hh) is not None                                          # the eldest for now
    grown = [x for x in w2.members(hh) if w2.s["people"][x]["alive"] and w2.s["people"][x]["stage"] in ("adult", "elder")]
    pick = sorted(grown)[-1]
    for x in grown:
        assert do(w2, x, do="name", head=pick).startswith("You named")
    w2.s["day"] = sc["until"]
    LF.dawn(w2)
    assert w2.head(hh) == pick and not w2.s["institutions"][hh].get("succession")


def test_nothing_is_paid_to_the_dead():
    from cybertron2.engine import agreements as AG
    w = world()
    a, b = "Warin", "Edric"
    w.s["containers"][w.hands(a)]["goods"]["grain"] = 5.0
    w.apply("agree", w.at(a), node=w.at(a), rec={"parties": [a, b], "legs": [{"from": a, "to": b, "item": "grain", "qty": 2, "when": {"by": 0}, "paid": 0, "arrears": 0}]})
    PE.placed(w.s, b, w.at(a))
    w.apply("die", w.at(b), person=b, cause="old age")
    AG.settle(w)
    assert w.goods(w.hands(a))["grain"] == 5.0


def test_the_mother_and_father_are_told_of_a_birth_and_a_mother_of_a_loss():
    """Seen in w1: Lucy was never told she had given birth and went on believing she was with child (review 38.36)."""
    import copy as _copy
    from cybertron2.engine import day as _DY
    from cybertron2.engine.world import World as _World, load_spec as _load
    w = _World(_copy.deepcopy(_load("cybertron2/specs/wide_s7.yaml")))
    w.s["today"] = _DY.blank_today()
    mother = next(n for n, a in w.s["people"].items() if a["sex"] == "f" and a["stage"] == "adult" and a.get("partner"))
    father = w.s["people"][mother]["partner"]
    child = w.apply("born", w.at(mother), mother=mother, father=father)
    rec = {"missed": [], "short": [], "ate": {}, "cold_falls": [], "deaths": [], "hearth": {}, "breaks": [],
           "life": {"births": [{"mother": mother, "child": child}], "lost": [mother]}}
    lines = _DY.night_lines(w, rec)
    assert any(f"you gave birth to" in x and child in x for x in lines[mother])
    assert any(f"{mother} gave birth to your" in x for x in lines[father])
    assert "You lost the child you were carrying." in lines[mother]
