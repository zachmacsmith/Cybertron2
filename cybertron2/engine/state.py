"""The world's state (DA-25 item 2b): its records by place, the chokepoint every change goes through (`apply`), events, the action
record, rights read from claims, and the reads every module makes of a person, a household or a container. It names no feature:
a world built and seeded from a spec, with the primitives' table that `apply` reads, is world.py's World (a State).

The state's layout (World.s, plain JSON) and the place rule are written at the head of world.py.
"""
from __future__ import annotations

import contextlib
import json
import random

from cybertron2.engine.errors import PlaceError
from cybertron2.engine.data import ITEMS, PHYSICS, SEASONS, TOOLS, WEAPONS, merge
from cybertron2.engine import labour as LA
from cybertron2.engine import minds as MD
from cybertron2.engine import packages as PKG
from cybertron2.engine import packs as PK
from cybertron2.engine.schema import WORLD_SCHEMA

STAGES = {0: "fed", -1: "hungry", -2: "starving"}
CONDITION = {2: "sound", 1: "damaged", 0: "ruined"}
ALL_RIGHTS = ("access", "withdrawal", "management", "exclusion", "alienation")
MEMBER_RIGHTS = ("access", "withdrawal")                        # holding.md: members work it; the head manages it


class State:
    """A world's state and the reads and changes every module makes of it; it names no feature (DA-25 item 2b). The world that is
    built and seeded from a spec, with the primitives' table, is world.py's World."""
    primitives: dict = {}                                                  # prim -> (fn, refs(kw)): the builder's table (world.py)

    def __init__(self, spec: dict):
        self.spec = spec
        PK.of(self)                                                             # a world's packs_off is checked when it is built
        self.seed = int(spec.get("seed", 1))
        self.days = int(spec["days"])
        self.p = merge(PHYSICS, spec.get("physics") or {})
        cal = spec.get("calendar") or {}
        self.season_len = int(cal.get("season_days", 6))
        self.start = (SEASONS.index(cal.get("season", "summer")), int(cal.get("day", 1)) - 1)
        self.cold_days = {int(d) - 1 for d in spec.get("cold_days") or ()}
        self.hooks = {}                                                    # (when, primitive) -> [fn]
        self._cause = []
        self.journal = None                                                # the run's journal, if one is kept (spec/record)
        self._depth = 0
        s = self.s = {"day": 0, "seq": 0, "nodes": {}, "roads": {}, "parcels": {}, "buildings": {}, "herds": {}, "containers": {},
                      "people": {}, "institutions": {}, "claims": {}, "offers": {}, "agreements": {}, "know": {}, "mind": {},
                      "events": [], "acts": [], "log": [], "left": []}
        s["world_schema"] = WORLD_SCHEMA                                   # the shape of this record (spec/core/world_schema.md, D4-100)

    def _eldest(self, members):
        order = {"elder": 0, "adult": 1, "youth": 2, "child": 3, "infant": 4}
        live = [m for m in members if self.s["people"][m]["alive"] and self.s["people"][m]["stage"] in ("adult", "elder")]
        return sorted(live, key=lambda m: (order[self.s["people"][m]["stage"]], self.s["people"][m].get("born") or 0))[0] if live else None

    def _message_limit(self, name) -> int:
        m = self.p["messages"]
        w = {int(k): float(v) for k, v in m["jitter"].items()}
        extra = random.Random(f"{self.seed}|messages|{name}").choices(list(w), weights=list(w.values()))[0]
        return min(int(m["max"]), int(m["per_day"]) + extra)

    # ------------------------------------------------------------------ time and chance
    @property
    def packs(self) -> tuple:
        """The world's switched-on packs (D4-103), read from its file each time: the world's own, never a module's (build plan 1.1)."""
        return PK.of(self)

    @property
    def d(self) -> int:
        return self.s["day"]

    def rng(self, *parts) -> random.Random:
        salt = [self.s["salt"]] if self.s.get("salt") else []               # a replicate's draws after its fork point (branching.md)
        return random.Random("|".join([str(self.seed)] + salt + [str(p) for p in parts]))

    def calendar(self, day=None) -> dict:
        day = self.d if day is None else day
        k = self.start[0] * self.season_len + self.start[1] + day
        at = k % self.season_len
        return {"season": SEASONS[(k // self.season_len) % 4], "day": at + 1, "left": self.season_len - at - 1, "year_day": k}

    def knows_place(self, name, nid) -> bool:
        """An unexplored place is known only to those who have been there or were told of it (D4-47)."""
        return not self.s["nodes"][nid].get("unexplored") or nid in MD.of(self, name)["places"]

    def year_days(self) -> int:
        return 4 * self.season_len

    # ------------------------------------------------------------------ places
    def node_of(self, pid):
        return self.s["parcels"][pid]["node"]

    def at(self, name):
        return self.s["people"][name]["at"]

    def place_of(self, ref):
        """The place of an entity: a node id, or a road id for a traveller and its hands (D4-35)."""
        kind, key = ref
        s = self.s
        if kind == "person":
            p = s["people"][key]
            return p["at"] if p["at"] is not None else (p["transit"] or {}).get("road")
        if kind == "container":
            c = s["containers"][key]
            if c["kind"] == "hands":
                return self.place_of(("person", c["of"]))
            if c["kind"] == "stock":
                return s["buildings"][c["of"]]["node"]
            return c["node"]
        if kind in ("parcel", "building", "herd", "offer"):
            return s[{"parcel": "parcels", "building": "buildings", "herd": "herds", "offer": "offers"}[kind]][key]["node"]
        raise PlaceError(f"no place for {ref}")

    def living(self) -> list:
        return sorted(n for n, a in self.s["people"].items() if a["alive"])

    def present(self, node) -> list:
        return [x for x in self.living() if self.s["people"][x]["at"] == node]

    def company(self, name) -> list:
        """Who is with someone: those at its node; on the road, its party and any party it is meeting tonight (D2-110, D2-120)."""
        if self.at(name) is not None:
            return self.present(self.at(name))
        t = self.s["people"][name]["transit"] or {}
        key = lambda n: tuple((self.s["people"][n]["transit"] or {}).get(k) for k in ("road", "from", "to", "left", "arrive"))
        out = {n for n in self.living() if self.s["people"][n]["transit"] and key(n) == key(name)}
        for m in ((self.s.get("today") or {}).get("road") or {}).get("meetings", []):
            if any(name in p for p in m["parties"]):
                out |= {n for p in m["parties"] for n in p if self.s["people"][n]["alive"]}
        return sorted(out | {name}) if t else [name]

    def agents_acting(self) -> list:
        return [n for n in self.living() if self.s["people"][n]["stage"] not in ("infant", "child") and self.s["people"][n]["at"] is not None]

    # ------------------------------------------------------------------ the chokepoint
    @contextlib.contextmanager
    def cause(self, actor=None, verb=None, for_=None, node=None):
        self._cause.append({"actor": actor, "verb": verb, "for": for_, "node": node})
        try:
            yield
        finally:
            self._cause.pop()

    def hook(self, when, prim, fn):
        self.hooks.setdefault((when, prim), []).append(fn)

    def apply(self, prim, place, **kw):
        """Every change of state (core/architecture.md): place check, before-hooks (may refuse), the change, after-hooks."""
        fn, refs = self.primitives[prim]
        for ref in refs(kw):
            if ref is not None and self.place_of(ref) != place:
                raise PlaceError(f"{prim}: {ref} is at {self.place_of(ref)}, not {place}")
        call = {"prim": prim, "place": place, "kw": kw, "cause": self._cause[-1] if self._cause else None, "day": self.d}
        for h in self.hooks.get(("before", prim), []):
            h(self, call)
        self._depth += 1
        try:
            out = fn(self, **kw)
        finally:
            self._depth -= 1
        for h in self.hooks.get(("after", prim), []):
            h(self, call, out)
        if self.journal is not None:                                       # every change, with its cause (journal.md); one made
            if self._depth:                                                # inside another primitive is marked so, for replay
                call = {**call, "cause": {**(call["cause"] or {}), "within": True}}
            self.journal.change(call, out)
        return out

    def event(self, place, kind, text, actor=None, target=None, about=(), salience=0.3, tags=(), sense="sight", concerns=(), **extra):
        """Something that happened, at a place (D4-35): a node or a road. Perception reads it there."""
        if place is None or (place not in self.s["nodes"] and place not in self.s["roads"]):
            raise PlaceError(f"event {kind!r} without a place")
        self.s["seq"] += 1
        e = {"id": f"E{self.s['seq']}", "day": self.d, "place": place, "kind": kind, "actor": actor, "target": target,
             "about": list(about), "text": text, "salience": salience, "tags": list(tags), "sense": sense, "concerns": sorted(set(concerns))}
        e.update(extra)
        self.s["events"].append(e)
        if self.journal is not None:
            self.journal.event(e, self._cause[-1] if self._cause else None)
        return e

    def record(self, actor, verb, tech=None, for_=None, node=None, **extra):
        """The action record: what each did and for whom (D2-39 duties are checked against it)."""
        self.s["acts"].append({"day": self.d, "actor": actor, "verb": verb, "tech": tech, "for": for_, "node": node or self.at(actor), **extra})

    # ------------------------------------------------------------------ goods
    def goods(self, cid) -> dict:
        return self.s["containers"][cid]["goods"]

    def hands(self, name) -> str:
        return self.s["people"][name]["hands"]

    def carry(self, name, track=False) -> float:
        """What one can carry on foot, more with a pack, more again with a cart on a road with a track (transport.md, D2-135; the
        best one counts). A pack ox led is herding's (herding's capacity)."""
        g = self.goods(self.hands(name))
        return float(self.p["carry"]["foot"]) + max((ITEMS[i].get("carry", 0) for i in g if g[i] >= 1 and ITEMS[i].get("carry")
                                                     and (track or not ITEMS[i].get("track"))), default=0)

    def goods_weight(self, name) -> float:
        """The weight of the goods in one's hands (a carried infant is life's: life's load)."""
        return sum(ITEMS[i]["weight"] * q for i, q in self.goods(self.hands(name)).items() if q > 1e-9)

    def best_tool(self, name, table):
        """The carried tool with the best multiplier in this table (recipes.md §8), or bare hands."""
        g = self.goods(self.hands(name))
        best = (None, table.get("bare")) if "bare" in table else (None, None)
        for t in TOOLS:
            if g.get(t, 0) >= 1 and ITEMS[t]["tool"] in table and (best[1] is None or table[ITEMS[t]["tool"]] > best[1]):
                best = (t, table[ITEMS[t]["tool"]])
        return best

    def weapon(self, name):
        g = self.goods(self.hands(name))
        return max((w for w in WEAPONS if g.get(w, 0) >= 1), key=lambda w: ITEMS[w]["weapon"], default=None)

    # ------------------------------------------------------------------ institutions and claims (D4-18, D4-23, D4-36)
    def household_of(self, name):
        return next((iid for iid, h in self.s["institutions"].items() if h["kind"] == "household" and name in h["members"]), None)

    def members(self, iid) -> list:
        return [m for m in self.s["institutions"][iid]["members"] if self.s["people"].get(m, {}).get("alive")]

    def head(self, iid):
        h = self.s["institutions"][iid]["offices"].get("head")
        return h if h and self.s["people"].get(h, {}).get("alive") else None

    def claims_on(self, thing) -> list:
        thing = tuple(thing)
        return [c for c in self.s["claims"].values() if tuple(c["thing"]) == thing and (c.get("until") is None or c["until"] >= self.d)]

    def claims_changed(self, parcel, carry=False) -> None:
        """The claims on a parcel changed (one made or ended, plots moved, seeded, inherited): its features answer
        (`parcel.claims`: farming's holdings follow the claims, D2-163). Called inside the primitive that changed them."""
        for f in PKG.hook("parcel.claims"):
            f(self, parcel, carry)

    def _claim(self, thing, claimant, rights, grounds, since=None, until=None, by=None, plots=None, **extra):
        """A claim; on a field, pasture or meadow it may name a number of plots (D2-163; none: all of them), and `of`/`over` say
        whose plots it overlaps (a dispute), `joint` who hold it together."""
        self.s["seq"] += 1
        cid = f"C{self.s['seq']}"
        self.s["claims"][cid] = {"thing": list(thing), "claimant": claimant, "rights": list(ALL_RIGHTS) if rights == "all" else list(rights),
                                 "grounds": grounds, "since": self.d if since is None else since, "until": until, "by": by}
        if plots is not None:
            self.s["claims"][cid]["plots"] = int(plots)
        self.s["claims"][cid].update({k: v for k, v in extra.items() if v is not None})
        return cid

    def rights(self, name, thing) -> set:
        """What this person may do with a thing, by the claims on it (D4-23): its own, its household's (members: access and
        withdrawal; the head: all the household holds), or a grant to anyone."""
        out = set()
        hh = self.household_of(name)
        for c in self.claims_on(thing):
            if c["claimant"] in (name, "anyone") or name in (c.get("joint") or ()):      # co-heirs hold together (D2-163)
                out |= set(c["rights"])
            elif c["claimant"] == hh:
                out |= set(c["rights"]) if self.head(hh) == name else set(c["rights"]) & set(MEMBER_RIGHTS)
        return out

    def may_grant(self, name, thing) -> bool:
        """Exclusion is the right to let others in: the household's rule says whether any member may use it (05 §3)."""
        if "exclusion" in self.rights(name, thing):
            return True
        hh = self.household_of(name)
        rule = self.s["institutions"][hh]["rules"].get("grant") if hh else None
        return bool(hh and rule == "members" and any(c["claimant"] == hh and "exclusion" in c["rights"] for c in self.claims_on(thing)))

    def holders(self, thing) -> list:
        return [c["claimant"] for c in self.claims_on(thing) if "alienation" in c["rights"] or "exclusion" in c["rights"]]

    def homes(self, name) -> list:
        """The buildings one may use as a member of its household, or by its own claim (D4-36: home is not fixed)."""
        hh = self.household_of(name)
        held = [bid for bid, b in self.s["buildings"].items() if not b.get("unfinished")
                and any(c["claimant"] in (name, hh) and "access" in c["rights"] and c["grounds"] != "granted"
                        for c in self.claims_on(("building", bid)))]
        return sorted(held, key=lambda b: -int(self.s["buildings"][b]["fittings"].get("beds", 0)))     # dwellings first

    def dwellings(self, name) -> list:
        """Homes one can sleep in: held buildings with beds."""
        return [b for b in self.homes(name) if self.s["buildings"][b]["fittings"].get("beds")]

    def may_take(self, name, cid) -> bool:
        c = self.s["containers"][cid]
        if c["kind"] == "hands":
            return c["of"] == name
        if c["kind"] == "stock":
            return "withdrawal" in self.rights(name, ("building", c["of"]))
        return False

    def takeable(self, name, node=None) -> list:
        """Containers at this node one may take from: one's hands, then stores where one has withdrawal, then what was left at
        those stores' doors (goods that overflow at a door stay the house's: D4-89) or hangs inside their houses (a rack at the
        hearth: brief 4c §6.2)."""
        node = node or self.at(name)
        out = [self.hands(name)]
        mine = set()
        for bid, b in self.s["buildings"].items():
            if b["node"] == node and self.may_take(name, b["stock"]):
                out.append(b["stock"])
                mine.add(bid)
        out += [cid for cid, c in self.s["containers"].items() if c.get("kind") == "pile" and (c.get("door") in mine or c.get("in") in mine)
                and not c.get("hidden") and c.get("node") == node]
        return out

    def can_enter(self, name, bid) -> bool:
        """Physics (D4-23): an open door lets anyone at the node in; a barred one only those with access."""
        b = self.s["buildings"][bid]
        return b["node"] == self.at(name) and (b["door"] != "barred" or "access" in self.rights(name, ("building", bid)))

    # ------------------------------------------------------------------ the day's budget
    def base_units(self, name) -> int:
        """One's work units a day by the season, one's stage, hunger, wounds, a late arrival and yesterday's tiredness; at least 1. A
        late pregnancy's unit fewer is life's (life's units)."""
        a = self.s["people"][name]
        base = int(self.p["units"][self.calendar()["season"]])
        if a["stage"] in ("youth", "elder"):
            base = min(base, int(self.p[f"{a['stage']}_units"]))
        if a["hunger"] == -1:
            base = max(2, base - 1)
        elif a["hunger"] == -2:
            base = min(2, base)
        if a["wounded"]:
            base = max(1, base - 2)
        if a.get("arrived") == self.d and a.get("arrived_by") == "midday":     # in at midday from a night on the road (D4-67)
            base = max(1, base // 2)
        base = base - LA.tired_units(self, name) if LA.tired_units(self, name) else base    # tired from yesterday (D4-103 phase 2)
        return max(1, base)

    def yield_mult(self, name) -> float:
        return float(self.p["hunger_yield"][str(self.s["people"][name]["hunger"])])

    def save(self, path):
        with open(path, "w") as f:
            json.dump(self.s, f)


# ---------------------------------------------------------------------------------------------------------------- primitives
