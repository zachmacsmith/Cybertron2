"""Livelihood bots (W-69; D2-256): scripted players that live off a livelihood competently and plainly, by rules, not search, so a
world's live model runs can be read against what the world allows.

A run selects one with `--bots POLICY` (`python3 -m cybertron2.engine run WORLD --bots runs ...`): run.run writes the run's spec
`bot_livelihood` (a policy name, or {"policy": name, ...knobs}), so a resume or a replay keeps it, and every bot then plays by it
instead of run.bot_plan's smoke-test rules. The world files carry nothing for it. Unit seams (D2-244, feature_packages.md §9):
this module is the whole feature (engine/features/bots/, DA-25 item 2c; outside code imports only its `api`).
  - data: POLICIES (name -> the policy), KNOBS (each policy's defaults); nothing is written to the world;
  - verbs: only the engine's own acts, as a model would send them (gather, take, move, make, work, set, order, rest);
  - signs: none of its own; it reads the state a person there could see (its traps, the stores, the racks, the weir's sections,
    the run at the village's water when its sign would show, the river's height tonight, what wild food stands);
  - processes: none; run.bot_plan calls `plan` when `on(w)`.

A fair player, not an optimiser: it knows the year (the run windows, as a fisher knows the seasons), sees what is at hand, and
plays by plain rules; it never reads a draw before it is made (a catch, a wreck, tomorrow's weather). Where its read is wider than
the engine's signs, it says so (`river_tonight`: the flow from the catchment's rain, where the signs show only local rain).

How a day is planned. Each person's plan is a list of acts; the engine plays everyone's first act, then everyone's second, and so
on, so a plan is written in phases by index: phase A (lifting what was caught, the catch into the house's store) for everyone,
then phase B (what is done with it: preserving at the racks, salting), each person's phase B starting after the longest phase A of
their household (padded with `rest`, which costs nothing). Every person of a household computes the same household plan from the
same morning state and takes their own part (roles by rank: the head is the household's keeper), so no message is needed. Units
left go to wild food where a gather is worth its work, else are rested (work costs food: labour.work_need).

The rules shared by every livelihood (`_common`): the catch and hand food moved into the house's store (the night eats the most
perishable first: night.eat_order), firewood kept for the hearth and the smoke, the children set to gather firewood, wild food
worth the work with what is left. A livelihood adds its own acts: a package registers its policies through the `bot_policies` slot (the wild
package's `runs`, in engine/features/wild/bot.py: the river's runs, traps in the water, nets, the weir and its gap, smoking, drying at the hearth,
salting, boiling salt, mending the weir), and what a person does with units left through `day.bot_spare` (the wild package's: wild food
worth the work).

Adding a livelihood (farming, herding, hunting with trips to wild nodes, gathering, foraging): write a function
`(view: Day) -> Plan` that adds its phase A and phase B acts and its fallback, with its knobs in KNOBS, and register it with
`@policy("<name>")`; a run selects it with `--bots <name>`. The Day view (the household, its store and fittings, the
calendar) and `_common` (food into store, firewood, children, wild food) are shared. A trip away (hunting at a wild node, droving)
is a `travel` act at the end of a plan, after the day's work at home, as run.bot_plan's own travel; the policy keeps its own
schedule by the calendar, so a bot needs no memory beyond the state.
"""
from __future__ import annotations

import math

from cybertron2.engine.data import EDIBLE, TECHNIQUES
from cybertron2.engine.features.building import api as BL
from cybertron2.engine.features.life import api as LF
from cybertron2.engine.features.processing import api as PROC
from cybertron2.engine import packages as PKG
from cybertron2.engine.features.weather import api as EV

POLICIES = {}


KNOBS = {}


# rules shared by every livelihood (calibrate): a person's ration in food, kept in hand from the catch; firewood a hearth burns on
# a normal night and a cold one, the nights of it a household keeps in store, the least it keeps; firewood a unit of gathering;
# the children's standing work; the least food a gather of wild food must look to give to be worth its work
COMMON = {"ration": 1.3, "hearth_fuel": 1.0, "hearth_fuel_cold": 4.0, "fuel_nights": 6, "fuel_least": 15, "wood_a_unit": 3.0,
          "children": "firewood", "forage_least": 0.12}


FOODS = tuple(sorted(i for i in EDIBLE))


def _load() -> None:
    """The installed packages' policies, registered when their modules are read (`bot_policies`)."""
    PKG.calls("bot_policies")


def policy(name, **knobs):
    """Register a livelihood policy under `name`, with its knobs' defaults."""
    def reg(fn):
        POLICIES[name] = fn
        KNOBS[name] = dict(knobs)
        return fn
    return reg


def setting(w) -> dict | None:
    """The world's `bot_livelihood`, as {"policy": name, ...knobs} with the policy's defaults; None when it has none."""
    _load()
    x = (getattr(w, "spec", None) or {}).get("bot_livelihood")
    if not x:
        return None
    s = {"policy": str(x)} if isinstance(x, str) else dict(x)
    if s.get("policy") not in POLICIES:
        raise ValueError(f"bot_livelihood: no policy {s.get('policy')!r} (policies: {', '.join(sorted(POLICIES))})")
    return {**COMMON, **KNOBS[s["policy"]], **s}


def check(name: str) -> str:
    """A policy's name as `--bots` gives it, checked."""
    _load()
    if name not in POLICIES:
        raise SystemExit(f"--bots {name}: no livelihood policy of that name (policies: {', '.join(sorted(POLICIES))})")
    return name


def on(w) -> bool:
    return setting(w) is not None


def plan(w, name, talk=None, kind="decision") -> dict:
    """A person's answer: the day's plan in the morning, nothing at the evening's hearth or in talk (bots do not talk)."""
    if kind != "decision":
        return {"why": "bot", "actions": []}
    s = setting(w)
    day = Day(w, name, s)
    p = Plan(day)
    _common_a(day, p)
    POLICIES[s["policy"]](day, p)
    _common_b(day, p)
    return p.answer()


# ---------------------------------------------------------------------- the day's view
class Day:
    """What a person of a household sees this morning, read once from the state (nothing is written)."""

    def __init__(self, w, name, s):
        from cybertron2.engine.here import Here, Mind
        self.w, self.name, self.s = w, name, s
        self.here, self.mind = Here(w, name), Mind(w, name)
        self.node = w.at(name)
        self.hh = w.household_of(name)
        acting = set(w.agents_acting())
        mem = [m for m in (w.members(self.hh) if self.hh else [name]) if m in acting and w.at(m) == self.node]
        head = w.head(self.hh) if self.hh else None
        self.members = sorted(mem, key=lambda m: (m != head, w.s["people"][m]["stage"] != "adult", m))
        self.role = self.members.index(name) if name in self.members else 0
        self.home = next(iter(w.dwellings(name)), None)
        self.home_b = self.home if self.home and BL.exists(w, self.home) else None   # its house, by id
        cal = w.calendar()
        self.season, self.cold = cal["season"], EV.cold(w, self.node)
        self.units = {m: int(LF.units(w, m)) for m in self.members}

    # the household's house and store
    def store(self) -> dict:
        return dict(self.w.goods(BL.store_of(self.w, self.home_b))) if self.home_b else {}

    def reach(self, item) -> float:
        """What of an item a person can draw on here: hands and the stores they may take from."""
        return sum(float(self.w.goods(c).get(item, 0.0)) for c in self.w.takeable(self.name, self.node))

    def fits(self, f) -> int:
        return int(BL.fitted(self.w, self.home_b, f)) if self.home_b else 0

    def smokehouse(self):
        """The household's smoke racks here: its smokehouse, a building of its own apart from the houses (brief 5 §4a), else racks
        in the house itself (an older world); None without."""
        own = [b for b in self.w.homes(self.name) if BL.node_of(self.w, b) == self.node
               and PROC.is_smokehouse(self.w, b)]
        return sorted(own, key=lambda b: (b == self.home, b))[0] if own else None

    def knows(self, tech, who=None) -> bool:
        k = ((self.w.s["know"].get(who or self.name) or {}).get(tech) or {})
        if k:
            return k.get("level") not in (None, "aware")
        return bool(TECHNIQUES.get(tech, {}).get("basic"))

    def parcels(self, covers) -> list:
        return sorted(pid for pid, p in self.here.parcels().items() if p["cover"] in covers)

    def pname(self, pid) -> str:
        return self.w.s["parcels"][pid]["name"]

    def bname(self, bid) -> str:
        return BL.name_of(self.w, bid)

    def hearth_fuel(self) -> float:
        n = self.fits("hearth")
        return n * float(self.s["hearth_fuel_cold"] if self.season == "winter" or self.cold else self.s["hearth_fuel"])

    def ration(self, who) -> float:
        """What one eats a night, as the night feeds them (life.ration_factor: a youth, a child, an infant, a pregnancy), on the
        bot's own ration."""
        mult, extra = LF.ration_factor(self.w, who)
        return float(self.s["ration"]) * mult + extra


class Plan:
    """A person's plan in phases: `a` (lifts and stores, first), `b` (after the household's longest phase a), `fallback`."""

    def __init__(self, day):
        self.day = day
        self.a, self.b, self.fallback = [], [], []
        self.reserve = 0                                  # units left unplanned for the household's chores (u6 §5)
        self.a_len = {}                                   # phase a's length for each member of the household (to align b)
        self.cost = 0
        self.made = {}                                    # gear made earlier in the plan, to be laid later in it

    def left(self) -> int:
        return self.day.units[self.day.name] - self.cost - self.reserve

    def add(self, phase, act, units=0) -> bool:
        if units and self.cost + units > self.day.units[self.day.name] - (self.reserve if phase == "b" else 0):
            return False
        getattr(self, phase).append(act)
        self.cost += units
        return True

    def answer(self) -> dict:
        start = max([len(self.a)] + list(self.a_len.values()))
        acts = self.a + [{"do": "rest"}] * (start - len(self.a)) + self.b if self.b else list(self.a)
        if len(acts) > 10:                                # run.MAX_ACTIONS: the padding goes first
            acts = [x for x in acts if x.get("do") != "rest"][:10]
        return {"why": "bot", "actions": acts, "attend": "the place in general", "say": [], "fallback": self.fallback[:3]}


# ---------------------------------------------------------------------- the rules every livelihood shares
def _common_a(day, p) -> None:
    """The head sets the children to a standing work (the head's order, D2-148)."""
    w = day.w
    if day.role == 0 and day.hh and w.s["people"][day.name]["stage"] == "adult":
        order = (w.s["institutions"].get(day.hh) or {}).get("order")
        want = day.s.get("children")
        if want and (not order or order.get("what") != want) and any(
                w.s["people"][m]["stage"] == "child" and w.s["people"][m]["alive"] for m in w.members(day.hh)):
            p.add("a", {"do": "order", "what": want})


def store_moves(day, who, coming: dict, keep: float = 0.0) -> list:
    """Into the house's store: the food in a person's hands and what their lifts bring (`coming`), less `keep` of fish left in hand
    for their own supper; firewood and salt in hand too. Moving costs nothing (verbs.VERB move)."""
    if not day.home_b:
        return []
    hands = {i: float(q) for i, q in day.w.goods(day.w.hands(who)).items()}
    for i, q in coming.items():
        hands[i] = hands.get(i, 0.0) + float(q)
    out = []
    for item in sorted(hands):
        q = hands[item] - (keep if item == "fish" else 0.0)
        if q > 1e-6 and (item in EDIBLE or item in ("firewood", "salt")):
            out.append({"do": "move", "item": item, "qty": round(q + 1e-4, 4), "to": "store", "at": day.bname(day.home)})
    return out


def _firewood_need(day) -> float:
    """Firewood the household wants in store: its hearths' nights (cold nights burn four times as much) and a smoke fire's."""
    nights = float(day.s["fuel_nights"])
    smoke = 1.0 if day.smokehouse() else 0.0                               # carried to a smokehouse apart (the book's rule 4)
    return max(float(day.s["fuel_least"]), nights * (day.hearth_fuel() + smoke))


def wood_units(day) -> int:
    """Units of gathering firewood the household wants today (one person's share), from its store's shortfall."""
    have = float(day.store().get("firewood", 0.0))
    short = _firewood_need(day) - have
    return 0 if short <= 0 else min(4, math.ceil(short / float(day.s["wood_a_unit"])))


def fuel_way(day, tool):
    """The best way to gather firewood here: of the techniques that give it and are tagged fuel (the woods': young growth cut with a
    tool, 5 a unit; dead wood by hand, 3), the best yield one can do: one needing a tool only with a tool in hand and known. None if
    no installed package gives firewood."""
    ways = sorted(((float((t.get("yield") or {}).get("base", 0.0)), k) for k, t in TECHNIQUES.items()
                   if t.get("verb") == "gather" and t.get("gives") == "firewood" and "fuel" in (t.get("tags") or [])), reverse=True)
    for _, k in ways:
        tools = TECHNIQUES[k].get("tools")
        if not tools or "bare" in tools or (tool and day.knows(k)):
            return k
    return None


def gather_wood(day, p, units) -> None:
    """Firewood by the best way to gather it (`fuel_way`), at the parcel richest in what it draws; then into the store (that move is
    in phase b, after the gathering)."""
    if units <= 0 or not day.home_b:
        return
    tool = day.here.carried().get("crude tool", 0.0) >= 1
    tech = fuel_way(day, tool)
    if tech is None:
        return
    key = TECHNIQUES[tech]["draws"]
    ps = [pid for pid in day.parcels(TECHNIQUES[tech]["at"]["covers"]) if float((day.w.s["parcels"][pid]["res"].get(key) or {}).get("S", 0)) > 5]
    if not ps:
        return
    pid = max(ps, key=lambda q: (float(day.w.s["parcels"][q]["res"][key]["S"]), q))
    n = 0
    for _ in range(units):
        if p.add("b", {"do": "gather", "what": tech, "at": day.pname(pid)}, 1):
            n += 1
    if n:
        p.add("b", {"do": "move", "item": "firewood", "qty": 999, "to": "store", "at": day.bname(day.home)})


def _common_b(day, p) -> None:
    """Units left: what the installed packages do with them (`day.bot_spare`: the wild package's wild food near home, or the woods);
    else rest, which costs no food."""
    for f in PKG.hook("day.bot_spare"):
        f(day, p)
