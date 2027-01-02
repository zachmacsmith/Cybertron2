"""Package D's tests of life's own rules (37.2's brief 02w §2; spec/life/birth_and_death.md: D2-138 to D2-153): the chance a night, birth risks, an uncared infant, a child's coming of age, old age. Moved from tests/test_cybertron2_package_d.py (DA-25 item 5a): they read life's underscore rules."""

import copy
from cybertron2.engine import day as DY
from cybertron2.engine.features.life import life as LF
from cybertron2.engine import verbs as V
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.features.weather import api as EV
from cybertron2.engine.features.weather import environment as EN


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


def went_hungry(w, missed):
    """Whose last meal was missed, as the night's meal leaves it on their bodies."""
    for x in w.living():
        w.s["people"][x]["missed"] = 1 if x in missed else 0


def night_life(w, missed=(), where=None):
    rec = {"missed": list(missed)}
    went_hungry(w, missed)
    where = where or {n: (home(w, n) if w.homes(n) and w.at(n) else None) for n in w.living()}
    return LF.night(w, w.s["today"], rec, where)


def test_the_chance_a_night_matches_the_formula_and_hungry_or_apart_none(monkeypatch):
    for u, p in ((1, 0.315), (2, 0.506), (3, 0.622), (6, 0.760)):                # D2-162
        assert abs(LF.chance(u) - p) < 0.002
    f, m = COUPLES[0]
    for case in ("hungry", "apart"):
        w = world()
        fix_rng(monkeypatch, w, 0.0, {"conceive"})
        do(w, f, do="try", **{"with": m, "units": 3})
        do(w, m, do="try", **{"with": f, "units": 3})
        where = {n: home(w, n) for n in (f, m)}
        if case == "apart":
            where[m] = None
        night_life(w, missed=[m] if case == "hungry" else [], where=where)
        assert w.s["people"][f]["pregnant"] is None
    w = world()                                                                  # the units: the lesser of the two
    rates = []
    for u in (1, 3):
        hits = 0
        for k in range(400):
            w.s["day"] = k
            w.s["people"][f].update(pregnant=None, gap_until=None)
            w.s["today"] = DY.blank_today()
            do(w, f, do="try", **{"with": m, "units": u})
            do(w, m, do="try", **{"with": f, "units": u})
            LF._conceive(w, w.s["today"], {"missed": []}, {f: "x", m: "x"}, {"conceived": []})
            hits += w.s["people"][f]["pregnant"] is not None
        rates.append(hits / 400)
    assert abs(rates[0] - LF.chance(1)) < 0.06 and abs(rates[1] - LF.chance(3)) < 0.07


def test_birth_risks_halve_with_another_adult_and_are_worse_out(monkeypatch):
    def mother_dies(x, helped, housed=True):
        w = world()
        f, m = COUPLES[0]
        w.s["day"] = 5
        w.s["people"][f].update(pregnant=0, father=m)
        where = {n: "elsewhere" for n in w.living()}
        where[f] = home(w, f) if housed else None
        if helped:
            where[m] = where[f]
        fix_rng(monkeypatch, w, x, {"birth"})
        LF._birth(w, f, where, {"missed": []}, {"births": [], "deaths": []})
        return not w.s["people"][f]["alive"]
    assert mother_dies(0.015, helped=False) and not mother_dies(0.015, helped=True)     # 0.02 against 0.01
    assert mother_dies(0.05, helped=False, housed=False) and not mother_dies(0.05, helped=False)   # out: 0.06


# ---------------------------------------------------------------------- infants and children (D2-142, D2-145, D2-150)
def _infant(w, mother="Rohese"):
    w.s["people"][mother].update(pregnant=w.d - 5)
    out = {"births": [], "deaths": []}
    real = w.rng
    w.rng = lambda *p: Fixed(0.99) if p[0] == "birth" else real(*p)
    LF._birth(w, mother, {mother: home(w, mother)}, {"missed": []}, out)
    w.rng = real
    return out["births"][0]["child"]


def test_an_uncared_infant_dies_at_four_times_and_hunger_and_cold_double_it(monkeypatch):
    w = world()
    baby = _infant(w)
    w.s["day"] += 1
    where = {baby: home(w, "Rohese")}

    def dies(x, care, missed=(), cold=False):
        w.s["people"][baby].update(alive=True)
        w.s["today"] = DY.blank_today()
        if care:
            w.s["today"]["care"] = {baby: 1}
        monkeypatch.setattr(EV, "cold", lambda w_, at, day=None: cold)               # the weather's cold, held
        monkeypatch.setattr(EN, "cold", lambda w_, at, day=None: cold)
        fix_rng(monkeypatch, w, x, {"young"})
        went_hungry(w, missed)
        LF._young(w, w.s["today"], {"missed": list(missed)}, where, {"deaths": []})
        return not w.s["people"][baby]["alive"]
    assert dies(0.05, care=False) and not dies(0.05, care=True)                  # 0.08 against 0.02
    assert dies(0.03, care=True, missed=[baby]) and not dies(0.03, care=True)    # hungry: x2
    assert dies(0.03, care=True, cold=True)                                      # a cold night without a fire: x2


# ---------------------------------------------------------------------- coming of age (D4-20, D2-144)
def test_a_child_becomes_a_youth_agent_after_six_days_with_memories(monkeypatch):
    w = world()
    baby = _infant(w)
    w.s["today"]["care_by"] = {baby: ["Warin"]}
    w.event(w.at(baby), "death", "Odo died in the night", salience=1.0, tags=["death"])
    LF._childhood(w, w.s["today"], {"missed": []})
    born = w.s["people"][baby]["born"]
    for d in range(born + 1, born + 6):
        w.s["day"] = d
        LF.dawn(w)
        assert baby not in w.agents_acting()
    w.s["day"] = born + 6
    LF.dawn(w)
    a = w.s["people"][baby]
    assert a["stage"] == "youth" and baby in w.agents_acting() and a["model"]
    lasting = " ".join(w.s["mind"][baby]["lasting"])
    assert "Warin looked after you" in lasting and "Odo died" in lasting


# ---------------------------------------------------------------------- old age and succession (D2-143, D2-149)
def test_old_age_rises_with_days_into_old_age(monkeypatch):
    w = world()
    w.s["people"]["Odo"]["born"] = -32 - 40                                      # 40 days into old age: 0.01 x 4
    fix_rng(monkeypatch, w, 0.035, {"old-age"})
    out = {"old_age": []}
    LF._old_age(w, out)
    assert "Odo" in out["old_age"]
