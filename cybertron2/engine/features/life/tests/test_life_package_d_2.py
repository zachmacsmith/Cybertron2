"""Tests from tests/test_cybertron2_package_d.py that reach inside life (its own modules, tables or underscore rules), moved into its folder by function with the helpers they need (DA-25 item 5a)."""

import copy
from cybertron2.engine import day as DY
from cybertron2.engine.features.life import api as LF
from cybertron2.engine import verbs as V
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.features.life import life as LFM   # life's own module: unit_penalty is not an interface name (DA-25 R5)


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
    return V.do(Here(w, who), Mind(w, who), a)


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


# ---------------------------------------------------------------------- pregnancy and birth (D2-141, D2-147)
def test_pregnancy_food_units_birth_on_the_second_night_and_the_gap(monkeypatch):
    """D2-162: 2 days, the last one a unit lighter; refused while pregnant and for 1 day after the birth."""
    w = world()
    f, m = COUPLES[0]
    w.s["people"][f].update(pregnant=0, father=m)
    assert LF.ration_factor(w, f) == (1.0, 0.3)
    pen, shows = [], []
    for d in range(1, 3):
        w.s["day"] = d
        pen.append(LFM.unit_penalty(w, f))
        shows.append(LF.showing(w, f))
        assert do(w, f, do="try", **{"with": m}).startswith("Refused")           # with child
    assert pen == [0, 1] and shows == [True, True]                              # its last day; signs from the day after
    fix_rng(monkeypatch, w, 0.99, {"birth", "born", "young"})
    w.s["day"] = 1
    night_life(w)
    assert w.s["people"][f]["pregnant"] == 0                                    # not yet
    w.s["day"] = 2
    out = night_life(w)
    assert len(out["births"]) == 1 and w.s["people"][f]["pregnant"] is None
    baby = out["births"][0]["child"]
    b = w.s["people"][baby]
    assert b["stage"] == "infant" and b["parents"] == [f, m] and w.household_of(baby) == w.household_of(f) and w.at(baby) == w.at(f)
    assert w.s["people"][f]["relations"][baby].startswith("your ") and baby in w.s["mind"][m]["kin"]
    assert baby not in w.agents_acting()
    w.s["day"] = 3
    assert do(w, f, do="try", **{"with": m}).startswith("Refused")               # the gap: 1 day
    w.s["day"] = 4
    assert do(w, f, do="try", **{"with": m}).startswith("You spent")
