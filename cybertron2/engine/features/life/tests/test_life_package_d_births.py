"""Package D's tests that run life's own birth and conception rules directly (care of an infant by work and the dial; couples who try have births near the model). Moved from tests/test_cybertron2_package_d.py (DA-25 item 5a): they call life's underscore _birth and _conceive."""

import copy
from cybertron2.engine import day as DY
from cybertron2.engine.features.life import life as LF
from cybertron2.engine import verbs as V
from cybertron2.engine.data import LIFE
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.owners import body as BO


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


# ---------------------------------------------------------------------- infants and children (D2-142, D2-145, D2-150)
def _infant(w, mother="Rohese"):
    w.s["people"][mother].update(pregnant=w.d - 5)
    out = {"births": [], "deaths": []}
    real = w.rng
    w.rng = lambda *p: Fixed(0.99) if p[0] == "birth" else real(*p)
    LF._birth(w, mother, {mother: home(w, mother)}, {"missed": []}, out)
    w.rng = real
    return out["births"][0]["child"]


def test_care_by_work_and_the_dial(monkeypatch):
    w = world()
    baby = _infant(w)
    assert do(w, "Warin", do="work", what="care", at=baby).startswith("You looked after")
    assert w.s["today"]["care"][baby] == 1 and "Warin" in w.s["today"]["care_by"][baby]
    assert LF.ration_factor(w, baby) == (0.5, 0.0)
    BO.grew(w, w.place_of(("person", baby)), baby, "child")
    assert LF.ration_factor(w, baby)[0] == 0.7 and LF.dial(w)["child_works"] == 1.0
    hi = world(children={"on": True, "dial": "high"})
    assert LF.dial(hi)["infant_care"] == 3 and LF.ration_factor(hi, "Piers")[0] == 1.0


# ---------------------------------------------------------------------- the whole: births near 02ze's
def _births_a_woman(share, seeds=24):
    """Births to each woman over an adult span at the default lifespan, the couple trying (1 unit each) on `share` of the nights."""
    import random
    adult = dict(LF.spans(LIFE["lifespan"]))["adult"]
    births, n = 0, 0
    for seed in range(seeds):
        w, pick = world(seed=seed), random.Random(seed)
        for d in range(adult):
            w.s["day"] = d
            w.s["today"] = DY.blank_today()
            LF.dawn(w)
            for f, m in COUPLES:
                if pick.random() < share:
                    for a, b in ((f, m), (m, f)):
                        do(w, a, do="try", **{"with": b, "units": 1})
            out = {"conceived": [], "lost": [], "births": [], "deaths": [], "old_age": []}
            LF._conceive(w, w.s["today"], {"missed": []}, {x: "same" for x in w.living()}, out)
            for x in w.living():                                                    # births, without the risks
                a = w.s["people"][x]
                if a.get("pregnant") is not None and d - a["pregnant"] >= LF.pregnancy_days(w):
                    a["pregnant"], a["gap_until"] = None, d + 1 + LIFE["gap"]
                    births += 1
        n += len(COUPLES)
    return births / n


def test_couples_who_try_have_births_near_the_model():
    """D2-162 (02ze): about 3.0 births a woman trying every night, about 1.96 trying half the nights."""
    assert 2.7 <= _births_a_woman(1.0) <= 3.3
    assert 1.65 <= _births_a_woman(0.5) <= 2.25
