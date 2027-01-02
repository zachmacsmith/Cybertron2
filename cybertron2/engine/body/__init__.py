"""A person's body, behind one interface (DG-1, DA-14). Nothing outside this folder reads or writes what is in a body: how hungry one
is and the meals missed, wounds, tiredness, a pregnancy, the care a child had (tests/test_arch_body.py holds it). A person's stage, sex,
birth day and whether one is alive are public facts and stay on the person's record.

What happens to a body is told to it by a named call, and each fact is a named argument, so a new cause adds one and old callers stand:
  ate, ate_raw, slept_out, lay_cold, soaked, worked, struck, swallowed, tended, grew, conceived, lost_child, delivered
  passes      the night's turn of what is in it; answers what one dies of, or None
  dies        the one way a person dies, whatever the cause
What others need of it is asked:
  can         what one can do today: units, how well work goes, strength in a fight, the units tiredness takes
  ration, need   what one eats; what tonight's meal must be
  feels       what the person feels, each with how strongly and its words: for their own prompt and mind only
  shows       what another could sense of them; the signs are in body/signs.py
  with_child, late, due, in_gap, showing, father, went_hungry    a pregnancy's turns, and tonight's hunger, for life's rules
  whole       everything, for analyses and the viewer; never in play

A new condition is added here: its state, what it does to `can` and `need`, its entries in `feels` and `shows`, its turn in `passes`.
Its fields are kept on the person's record (s["people"][name]). `at` is the person's place: the node, or the road."""
from __future__ import annotations

from types import SimpleNamespace
from typing import NamedTuple

from cybertron2.engine import needs as NE
from cybertron2.engine.data import ITEMS
from cybertron2.engine.rows.life import LIFE, dial, lifespan, scaled

FIELDS = ("hunger", "missed", "wounded", "frailty", "attack", "defence", "walked", "tired", "slept_out", "ate_raw", "pregnant", "father",
          "gap_until", "cared")
HUNGER = {0: "fed", -1: "hungry", -2: "starving"}


def _b(w, who) -> dict:
    return w.s["people"][who]


def _set(w, at, who, field, value):
    w.apply("set", at, ref=("person", who), field=field, value=value)


def p_harm(w, person, wounded=None, hunger=None):
    """The primitive `harm`: hunger and wounds change."""
    a = _b(w, person)
    if wounded is not None:
        a["wounded"] = wounded
    if hunger is not None:
        a["hunger"] = hunger
    return a


def _hungrier(w, at, who, by=1, **also):
    w.apply("harm", at, person=who, **also, hunger=max(-2, min(0, int(_b(w, who)["hunger"]) - by)))


# ---------------------------------------------------------------------------------------------------------------------- what one can do
class Can:
    """What a body can do today. Each answer is worked out when it is asked."""
    __slots__ = ("w", "who")

    def __init__(self, w, who):
        self.w, self.who = w, who

    @property
    def units(self) -> int:
        """Work units today by the season, one's stage, hunger, wounds, a late arrival and yesterday's tiredness, one fewer late in a
        pregnancy (D2-141); at least 1."""
        w, a = self.w, _b(self.w, self.who)
        base = int(w.p["units"][w.calendar()["season"]])
        if a["stage"] in ("youth", "elder"):
            base = min(base, int(w.p[f"{a['stage']}_units"]))
        if a["hunger"] == -1:
            base = max(2, base - 1)
        elif a["hunger"] == -2:
            base = min(2, base)
        if a["wounded"]:
            base = max(1, base - 2)
        if a.get("arrived") == w.d and a.get("arrived_by") == "midday":        # in at midday from a night on the road (D4-67)
            base = max(1, base // 2)
        base = max(1, base - self.worn)
        return max(1, base - (int(LIFE["pregnancy"]["late_units"]) if late(w, self.who) else 0))

    @property
    def worn(self) -> int:
        """The units yesterday's pushing on and walking take from today (D4-103 phase 2, D4-108)."""
        t = _b(self.w, self.who).get("tired")
        return int(t["units"]) if t and t.get("day") == self.w.d else 0

    @property
    def work(self) -> float:
        """How well work goes, a multiplier, by hunger."""
        return float(self.w.p["hunger_yield"][str(_b(self.w, self.who)["hunger"])])

    def _strength(self, side) -> float:
        wpn = self.w.weapon(self.who)
        return _b(self.w, self.who)[side] * self.work + (ITEMS[wpn]["weapon"] if wpn else 0.0)

    @property
    def attack(self) -> float:
        """Strength in setting on another: one's own by one's fitness, and the weapon's."""
        return self._strength("attack")

    @property
    def defence(self) -> float:
        return self._strength("defence")


def can(w, who) -> Can:
    return Can(w, who)


# ---------------------------------------------------------------------------------------------------------------------- food
class Need(NamedTuple):
    """Tonight's meal: what fills one (`food`), the least that leaves one no hungrier (`least`: a ration and the day's work), the ration
    alone (`base`), the work's part (`work`), and how hard the cold pulls (`fall`)."""
    food: float
    least: float
    base: float
    work: float
    fall: float


def ration(w, who) -> tuple:
    """(multiplier on the ration, food added): an infant eats 0.5, a child by the dial, a youth 0.8 (D2-330); a pregnancy adds 0.3 (D2-141)."""
    a = _b(w, who)
    if a["stage"] == "infant":
        return float(LIFE["infant"]["eats"]), 0.0
    if a["stage"] == "child":
        return float(dial(w)["child_eats"]), 0.0
    extra = float(LIFE["pregnancy"]["food"]) if a.get("pregnant") is not None else 0.0
    return (float(LIFE.get("youth", {}).get("eats", 0.8)) if a["stage"] == "youth" else 1.0), extra


def work_food(p, today, who) -> float:
    """The food tonight's need gains for today's work and watch (D4-103 phase 2; PHYSICS labour)."""
    lb = p.get("labour") or {}
    u = (today.get("units") or {}).get(who)
    need_ = 0.0
    if u and float(lb.get("work_food", 0) or 0):
        over = int(u.get("over", 0))
        need_ += float(lb["work_food"]) * (int(u["used"]) - over + over * float(lb.get("over_food", 1.0)))
    if float(lb.get("guard_food", 0) or 0) and (who in (today.get("guards") or {}) or who in (today.get("night_watch") or {})):
        need_ += float(lb["guard_food"])                                       # a night on guard or on watch (D2-21)
    return round(need_, 4)


def need(w, who, **night) -> Need:
    """What tonight's meal must be. `night`: how one sleeps, as needs.food reads it (state, cold, inside, camp, warm, hearth, fire, gear,
    open_fire, fire_gone, fed_on_road, care_fed)."""
    mult, extra = ration(w, who)
    wk = work_food(w.p, w.s.get("today") or {}, who)
    food, fall = NE.food(w.p, {**night, "mult": mult, "extra": extra, **({"work": wk} if wk else {})})
    base = float(w.p["ration"]) * mult + extra
    return Need(food, base + wk, base, wk, fall)


def ate(w, at, who, food, need) -> str:
    """Tonight's meal eaten: "fed" (a step less hungry), "short" (enough, not one's fill) or "missed" (a step hungrier)."""
    missed = int(_b(w, who)["missed"])
    how = "fed" if food + 1e-9 >= need.food else "short" if food + 1e-9 >= need.least else "missed"
    if how != "short":
        _hungrier(w, at, who, 1 if how == "missed" else -1)
    _set(w, at, who, "missed", missed + 1 if how == "missed" else 0)
    return how


def ate_raw(w, at, who) -> None:
    """Food that wants a fire, eaten raw: seen on one tomorrow (D2-160)."""
    _set(w, at, who, "ate_raw", w.d)


def went_hungry(w, who) -> bool:
    """Whether the last meal was missed."""
    return int(_b(w, who)["missed"]) > 0


def swallowed(w, at, who, kills=None) -> None:
    """Bad food: brought up again, a step hungrier; deadly if `kills` names the cause."""
    _hungrier(w, at, who)
    if kills:
        dies(w, at, who, kills)


# ---------------------------------------------------------------------------------------------------------------------- the day and the night
def worked(w, at, who, over=0, legs=0, watched=False) -> None:
    """The day closed (D4-103 phase 2; PHYSICS labour): units pushed past one's strength, legs walked past the free ones (kept as a share
    until they make a unit) and a night watch each take units from tomorrow."""
    lb, a = w.p.get("labour") or {}, _b(w, who)
    off = over * int(lb.get("fatigue", 0) or 0) + (int(lb.get("watch_tired", 0) or 0) if watched else 0)     # D2-21
    step = float(lb.get("step", 0) or 0)
    if step:
        was = float(a.get("walked", 0.0))
        walked = round(was + legs * step, 4)
        whole = int(walked + 1e-9)
        if whole:
            off += whole
            walked = round(walked - whole, 4)
        if walked != was:
            _set(w, at, who, "walked", walked)
    if off:
        tired(w, at, who, w.d + 1, off)


def tired(w, at, who, day, units) -> None:
    """Units fewer on a day."""
    _set(w, at, who, "tired", {"day": day, "units": units})


def slept_out(w, at, who, day, cold) -> None:
    """A night slept out of any house, and whether it was cold."""
    _set(w, at, who, "slept_out", {"day": day, "cold": cold})


def soaked(w, who) -> None:
    """Soaked to the skin today: the cold bites tonight."""
    w.s["today"].setdefault("soaked", []).append(who)


def lay_cold(w, at, who, cold, fall) -> bool:
    """A night out with no roof: the cold, or being soaked, may leave one starving, by how hard it pulls (`fall`). Whether it did."""
    wet = who in ((w.s.get("today") or {}).get("soaked") or [])
    if not (cold or wet) or w.rng("cold", w.d, who).random() >= float(w.p["cold_starving"]) * max(fall, 0.5 if wet else 0):
        return False
    w.apply("harm", at, person=who, hunger=-2)
    return True


def passes(w, who) -> str | None:
    """The night's turn of what is in a body. Answers what one dies of tonight, or None: three meals missed and on, hunger, by frailty,
    the step and the rounds."""
    a = _b(w, who)
    if a["missed"] >= 3:
        k = a["missed"] - 2
        hz = min(1.0, a["frailty"] + float(w.p["hazard"]["step"]) * (k - 1))
        if w.rng("hazard", w.d, who).random() < hz or k >= int(w.p["hazard"]["max_rounds"]):
            return "starvation"
    return None


# ---------------------------------------------------------------------------------------------------------------------- hurt, and death
def struck(w, at, who, beaten=False, kills=None, to=None) -> None:
    """A blow: a wound. `beaten`: by a person, and left starving too. Mortal if `kills` names the cause; `to`: the killer, who takes what
    one carried."""
    if kills:
        dies(w, at, who, kills, to=to)
    elif beaten:
        w.apply("harm", at, person=who, wounded=True, hunger=-2)
    else:
        w.apply("harm", at, person=who, wounded=True)


def dies(w, at, who, cause, to=None) -> None:
    """The one way a person dies: the body lies where they fell, with what they carried (or a killer takes it), and the features answer
    (world.p_die)."""
    w.apply("die", at, person=who, cause=cause, **({"to": to} if to else {}))


# ---------------------------------------------------------------------------------------------------------------------- a life's turns
def grew(w, at, who, stage) -> None:
    """Into the next stage of life (D2-139)."""
    _set(w, at, who, "stage", stage)


def tended(w, at, who, day, units, by) -> None:
    """An infant's or child's care tonight: the units given and by whom (D2-150)."""
    _set(w, at, who, "cared", {"day": day, "units": units, "by": by})


def conceived(w, at, who, day, father) -> None:
    """With child, from a day, by a father (D2-141)."""
    _set(w, at, who, "pregnant", day)
    _set(w, at, who, "father", father)


def lost_child(w, at, who) -> None:
    """A pregnancy lost (late, on the road: D2-141)."""
    _set(w, at, who, "pregnant", None)


def delivered(w, at, who, gap_until) -> None:
    """Delivered of a child: no longer with child, not again before a day (D2-142)."""
    _set(w, at, who, "pregnant", None)
    _set(w, at, who, "gap_until", gap_until)
    _set(w, at, who, "father", None)


def _term(w) -> int:
    return scaled(LIFE["pregnancy"]["days"], lifespan(w))


def _carried(w, who):
    day = _b(w, who).get("pregnant")
    return None if day is None else w.d - int(day)


def with_child(w, who) -> bool:
    return _carried(w, who) is not None


def father(w, who):
    """Who fathered the child one carries."""
    return _b(w, who).get("father")


def showing(w, who) -> bool:
    """A pregnancy shows from LIFE's signs_from (D2-141; the day after conception at 2 days, fertility.md Q5)."""
    d = _carried(w, who)
    return d is not None and d >= scaled(LIFE["pregnancy"]["signs_from"], lifespan(w))


def late(w, who) -> bool:
    """In a pregnancy's last days."""
    d = _carried(w, who)
    return d is not None and d > _term(w) - scaled(LIFE["pregnancy"]["late"], lifespan(w))


def due(w, who) -> bool:
    """The night ending a pregnancy's last day."""
    d = _carried(w, who)
    return d is not None and d >= _term(w)


def in_gap(w, who) -> bool:
    """Gave birth lately, and cannot conceive yet."""
    g = _b(w, who).get("gap_until")
    return g is not None and w.d < int(g)


# ---------------------------------------------------------------------------------------------------------------------- what comes out
class Felt(NamedTuple):
    what: str
    strong: int
    words: str                                                                # after "You are"; "" where another line says it


def feels(w, who) -> list:
    """What the person feels of their own body, each with how strongly and in what words: hunger always first. For their own prompt and mind
    only; it says what is felt, never what to do nor an emotion (D4-72)."""
    a = _b(w, who)
    out = [Felt("hunger", -int(a["hunger"]), HUNGER[a["hunger"]])]
    if a["wounded"]:
        out.append(Felt("wound", 1, "hurt"))
    worn = can(w, who).worn
    if worn:
        out.append(Felt("worn", worn, ""))
    return out


def shows(w, who) -> SimpleNamespace:
    """What another could sense of a body: read by its signs (body/signs.py), by those who mind a child, and by a household's rule on the
    starving."""
    a = _b(w, who)
    out = a.get("slept_out")
    return SimpleNamespace(hunger=int(a["hunger"]), wounded=bool(a["wounded"]), near_time=showing(w, who), ate_raw=a.get("ate_raw") == w.d - 1,
                           slept_out=out if (out or {}).get("day") == w.d else None, cared=dict(a.get("cared") or {}))


def whole(w, who) -> dict:
    """Everything in a body, for analyses, the capacity tool and the viewer. Never in play. `w`: a world, or a saved one's state."""
    a = getattr(w, "s", w)["people"][who]
    return {k: a.get(k) for k in FIELDS}
