"""Brief 4c of the wild layer (proposals/hunt_calibration.md §3.1, §3.3, §5, §9): the take as a baseline times multipliers, hunting
worth learning (the pace, learning behind a better hunter, teaching over days), and the crew's kill bonus for the drive only."""
import math

from cybertron2.engine import knowledge as KN, settle as ST
from cybertron2.engine.features.wild import layer as WL
from cybertron2.engine.features.wild import hunting as WHU
from cybertron2.engine.data import SKILL, TECHNIQUES
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.features.wild.kinds import HUNT
from cybertron2.engine.owners import body as BO

from tests.test_cybertron2_wild import _hunters, _party_hunt, generated  # noqa: F401


# ---------------------------------------------------------------------------------------------------------------- §3.1 the chance
def test_the_chance_is_one_minus_e_to_the_baseline_times_the_multipliers():
    for tech in ("hunt the wild", "stalk", "hunting drive"):
        base = float(TECHNIQUES[tech]["take_base"])
        assert math.isclose(WHU.take_chance(tech, 1.0, 1.0, 0.0, 1.0), 1 - math.exp(-base))       # a bare-handed novice: at base
        p0 = WHU.take_chance(tech, 1.0, 1.0, 0.5, 1.0)
        armed = WHU.gear(tech, {"crude weapon": 1})
        assert armed > 1.0 and WHU.gear(tech, {}) == 1.0                                             # gear as a multiplier, by item
        assert WHU.take_chance(tech, 1.0, armed, 0.5, 1.0) > p0                                      # each multiplier raises it
        assert WHU.take_chance(tech, 3.0, 1.0, 0.5, 1.0) > p0
        assert WHU.take_chance(tech, 1.0, 1.0, 0.5, 1.35) > p0
        assert WHU.take_chance(tech, 1.0, 1.0, 0.8, 1.0) < p0                                        # a beast quicker to flee: less
        top = WHU.take_chance(tech, 8.0, armed, 0.0, 1.35)
        assert 0.95 < top < 1.0 or top > WHU.take_chance(tech, 7.0, armed, 0.0, 1.35)               # no clip at 0.95: still rising
    assert WL.chance(20.0) < 1.0 and WL.chance(3.0) > 0.95                                          # never certain, never clipped


def test_the_crew_bonus_is_for_the_drive_only():
    flee, fam = 0.5, 1.0
    assert TECHNIQUES["hunting drive"].get("crew")
    assert WHU.take_chance("hunting drive", 1.0, 1.0, flee, fam, n_out=3) > WHU.take_chance("hunting drive", 1.0, 1.0, flee, fam, n_out=1)
    x1 = float(TECHNIQUES["hunting drive"]["take_base"]) * (1 - flee)
    assert math.isclose(WHU.take_chance("hunting drive", 1.0, 1.0, flee, fam, n_out=3), 1 - math.exp(-x1 * (1 + 2 * float(HUNT["crew"]))))
    for tech in ("hunt the wild", "stalk"):                                                         # a party's gain there is the carry,
        assert WHU.take_chance(tech, 1.0, 1.0, flee, fam, n_out=3) == WHU.take_chance(tech, 1.0, 1.0, flee, fam, n_out=1)   # the eyes


def test_skill_finds_more_game_only_above_the_capable():
    cap = float(SKILL["capable_hard"])
    for tech in ("hunt the wild", "stalk"):
        assert WHU.find_x(tech, 1.0) == WHU.find_x(tech, cap) == 1.0                                # novice to capable: as found
        assert WHU.find_x(tech, 8.0) > WHU.find_x(tech, 5.0) > 1.0                                    # a master comes on more
        assert math.isclose(WHU.find_x(tech, 8.0), (8.0 / cap) ** float(SKILL["find_hard"]))
    assert WHU.find_x("net", 8.0) == 1.0                                                             # not the hunt's curve: none


def test_no_wild_method_keeps_a_weapon_ceiling():
    for tech in ("hunt the wild", "stalk", "hunting drive", "snare", "net", "trap in water", "den work"):
        assert "weapon" not in TECHNIQUES[tech] and isinstance(TECHNIQUES[tech].get("gear"), dict), tech


# ---------------------------------------------------------------------------------------------------------------- §3.3 the pace
def test_practice_raises_the_hunts_multiplier_from_one_toward_its_top():
    lo, hi = KN.curve("stalk", ("wild",))
    assert (lo, hi) == (1.0, 8.0) and not KN.hard("gather wild food")                          # gathering's curve unchanged
    assert KN.skill_of_practice("gather wild food", 30, ("wild",)) == round(KN.curve("gather wild food", ("wild",))[0] + (KN.curve("gather wild food", ("wild",))[1]
                                                                 - KN.curve("gather wild food", ("wild",))[0]) * (1 - math.exp(-30 / SKILL["tau"])), 4)
    top = float(SKILL["top_hard"])
    xs = [KN.skill_of_practice("stalk", p, ("wild",)) for p in (0, 10, 20, top / 2, top * 0.8, top, 2 * top)]
    assert xs[0] == 1.0 and all(b > a for a, b in zip(xs, xs[1:-1])) and xs[-2] == xs[-1] == 8.0
    assert 2.5 <= KN.skill_of_practice("stalk", top / 2, ("wild",)) <= 3.5                                    # capable about half way
    for p in (5.0, 25.0, 40.0):
        assert math.isclose(KN.practice_of_skill("stalk", KN.skill_of_practice("stalk", p, ("wild",)), ("wild",)), p, rel_tol=1e-3)


def test_hunting_practice_lifts_the_multiplier_and_a_youth_learns_twice_as_fast(generated):  # noqa: F811
    w, _, wood = _hunters(generated, n=2, knows=("hunt the wild",))
    for n in ("H0", "H1"):
        w.s["know"][n]["hunt the wild"]["skill"] = 1.0
    BO.grew(w, w.place_of(("person", "H1")), "H1", "youth")
    for n in ("H0", "H1"):
        KN.tried(Here(w, n), Mind(w, n), "hunt the wild", True, units=10)
    adult, youth = (float(w.s["know"][n]["hunt the wild"]["skill"]) for n in ("H0", "H1"))
    assert adult > 1.0
    assert math.isclose(KN.practice_of_skill("hunt the wild", youth, ("wild",)), 2 * KN.practice_of_skill("hunt the wild", adult, ("wild",)), rel_tol=1e-3)


def test_the_hunts_pace_scales_with_the_lifespan(generated):  # noqa: F811
    w, _, wood = _hunters(generated, n=1, knows=("hunt the wild",))
    w.s["know"]["H0"]["hunt the wild"]["skill"] = 1.0
    w.spec["lifespan"] = 64                                                                      # twice the default: half the pace
    KN.tried(Here(w, "H0"), Mind(w, "H0"), "hunt the wild", True, units=10)
    assert math.isclose(KN.practice_of_skill("hunt the wild", w.s["know"]["H0"]["hunt the wild"]["skill"], ("wild",)), 5.0, rel_tol=1e-3)


def test_a_hunt_is_practised_by_how_it_went(generated):  # noqa: F811
    w, _, wood = _hunters(generated, n=1, knows=("hunt the wild",))
    w.s["know"]["H0"]["hunt the wild"]["skill"] = 1.0
    ms = [WHU.member(Here(w, "H0"), Mind(w, "H0"), Here(w, "H0").hands, 1.0, 2.0)]
    WHU.practise(ms, "hunt the wild", {"kills": {"H0": 0}, "t": {"H0": 2.0}})
    miss = KN.practice_of_skill("hunt the wild", w.s["know"]["H0"]["hunt the wild"]["skill"], ("wild",))
    WHU.practise(ms, "hunt the wild", {"kills": {"H0": 1}, "t": {"H0": 2.0}})
    both = KN.practice_of_skill("hunt the wild", w.s["know"]["H0"]["hunt the wild"]["skill"], ("wild",))
    assert math.isclose(miss, 2.0, rel_tol=1e-3) and math.isclose(both - miss, 2.0 * float(SKILL["kill_hard"]), rel_tol=1e-3)


def test_behind_a_master_a_novice_learns_about_twice_as_fast_as_alone(generated):  # noqa: F811
    w, _, wood = _hunters(generated, n=3, knows=("hunt the wild",))
    w.s["know"]["H0"]["hunt the wild"]["skill"] = 8.0                                          # the master leads
    for n in ("H1", "H2"):
        w.s["know"][n]["hunt the wild"]["skill"] = 1.0
    party = [WHU.member(Here(w, n), Mind(w, n), Here(w, n).hands, KN.skill(Mind(w, n), "hunt the wild"), 2.0) for n in ("H0", "H1")]
    alone = [WHU.member(Here(w, "H2"), Mind(w, "H2"), Here(w, "H2").hands, 1.0, 2.0)]
    for _ in range(5):                                                                           # the same trips: no kill on any
        WHU.practise(party, "hunt the wild", {"kills": {"H0": 0, "H1": 0}, "t": {"H0": 2.0, "H1": 2.0}})
        WHU.practise(alone, "hunt the wild", {"kills": {"H2": 0}, "t": {"H2": 2.0}})
    pr = lambda n: KN.practice_of_skill("hunt the wild", w.s["know"][n]["hunt the wild"]["skill"], ("wild",))   # noqa: E731
    assert 1.7 <= pr("H1") / pr("H2") <= float(SKILL["lead_hard"]) + 1e-9


def test_a_party_hunt_practises_each_member_once_when_it_is_settled(generated):  # noqa: F811
    w, _, wood = _hunters(generated, n=2, knows=("hunt the wild",))
    w.s["know"]["H0"]["hunt the wild"]["skill"] = 8.0
    w.s["know"]["H1"]["hunt the wild"]["skill"] = 1.0
    for n in ("H0", "H1"):
        w.s["containers"][w.s["people"][n]["hands"]]["goods"]["crude weapon"] = 1
    _party_hunt(w, ["H0", "H1"], {"do": "gather", "what": "hunt the wild", "at": wood})
    p = KN.practice_of_skill("hunt the wild", w.s["know"]["H1"]["hunt the wild"]["skill"], ("wild",))
    t = float(TECHNIQUES["hunt the wild"]["units"])
    lead = min(float(SKILL["lead_hard"]), 1 + 7.0 / 8.0)
    assert math.isclose(p, t * lead, rel_tol=1e-3) or math.isclose(p, t * lead * float(SKILL["kill_hard"]), rel_tol=1e-3), p


# ---------------------------------------------------------------------------------------------------------------- §3.3 teaching
def _teach_day(w, teacher, learner, tech):
    from cybertron2.engine import day as DY
    w.s["today"] = DY.blank_today()
    w.s["today"]["teach"].append({"by": teacher, "to": learner, "tech": tech})
    w.s["today"]["learn"].append({"by": learner, "from": teacher, "tech": tech})
    return ST.settle_teaching(w, w.s["today"])


def test_ten_days_teaching_bring_a_youth_near_the_teacher_with_no_level_cap(generated):  # noqa: F811
    w, _, wood = _hunters(generated, n=3, knows=("stalk",))
    w.s["know"]["H0"]["stalk"]["skill"] = 8.0
    BO.grew(w, w.place_of(("person", "H1")), "H1", "youth")
    for n in ("H1", "H2"):
        w.s["know"][n].pop("stalk", None)
    first = None
    for d in range(10):
        out = _teach_day(w, "H0", "H1", "stalk")
        _teach_day(w, "H0", "H2", "stalk")
        if d == 0:
            first = float(w.s["know"]["H1"]["stalk"]["skill"])
        assert not any("nothing more" in x for x in out.get("H1", [])), out                        # no refusal after the first day
    youth, adult = (float(w.s["know"][n]["stalk"]["skill"]) for n in ("H1", "H2"))
    lo = KN.curve("stalk", ("wild",))[0]
    assert first < 4.0                                                                           # a day gives a share, not a jump
    assert youth >= 8.0 - 0.1 * (8.0 - lo)                                                       # near the teacher: 97% of the gap
    assert lo + 0.7 * (8.0 - lo) <= adult < youth                                                # an adult about 80%
    assert w.s["know"]["H1"]["stalk"]["level"] == "known" and w.s["know"]["H2"]["stalk"]["level"] == "capable"


def test_a_craft_off_the_hunts_curve_is_taught_by_the_lesson(generated):  # noqa: F811
    w, _, wood = _hunters(generated, n=2, knows=("plough",))                   # record learning's lesson for every craft off the
    assert not KN.hard("plough")                                                # hunt's curve (u9 §4.6; DA-10: the one learning)
    w.s["know"]["H0"]["plough"].update(level="known", skill=2.0)
    w.s["know"]["H1"].pop("plough", None)
    out = _teach_day(w, "H0", "H1", "plough")
    r = w.s["know"]["H1"]["plough"]
    first = r["skill"]
    assert r["level"] == "capable" and 0.6 < first < 2.0 and any("(aware -> capable)" in x for x in out["H1"])
    out = _teach_day(w, "H0", "H1", "plough")                                   # the second session: further, never past the teacher
    assert r["level"] == "known" and first < r["skill"] <= 2.0 and any("(capable -> known)" in x for x in out["H1"])


def test_teaching_is_refused_only_when_nothing_is_left_to_give(generated):  # noqa: F811
    w, _, wood = _hunters(generated, n=2, knows=("stalk",))
    w.s["know"]["H0"]["stalk"]["skill"] = 3.0
    w.s["know"]["H1"]["stalk"] = dict(w.s["know"]["H0"]["stalk"], level="capable", skill=3.0)
    out = _teach_day(w, "H0", "H1", "stalk")
    assert any("nothing more" in x for x in out["H1"])


# ---------------------------------------------------------------------------------------------------------------- the rule code
def test_no_kind_or_method_is_named_in_the_take_rule():
    import inspect
    src = (inspect.getsource(WHU.take_chance) + inspect.getsource(WHU.gear) + inspect.getsource(WHU.practise)).lower()
    import re
    assert not [k for k in ("deer", "hare", "boar", "pigeon", "hunting drive", "drive", "stalk", "hunt the wild", "crude weapon")
                if re.search(r"\b" + k + r"s?\b", src)]
