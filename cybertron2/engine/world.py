"""The world: its state by place, the chokepoint every change goes through, rights read from claims, and the night
(review 38.17; spec/core/architecture.md: D4-34, D4-35).

State (World.s, plain JSON):
    day, seq
    nodes        {id: {name, text}}
    roads        {id: {a, b, days}}
    parcels      {id: {node, name, cover, size, adj, text, res: {plants|game|wood|seam|quarry: {S, K, r}}, crop?, fertility,
                       shares?: [{holder, plots, crop, fertility, broken, last_crop, last_kind, fallow_since}]}}   (a field's holdings,
                       D2-163, D2-172: farm.py; the parcel's own crop and soil are its unclaimed plots')
    buildings    {id: {node, parcel, name, structure, size (its floor), rooms [{kind, floor, storey}], fittings {name: n}, condition,
                       door, fire, stock (container id), tier, description, lines, changes, works?, mending?, monument?,
                       unfinished?: {blueprint, units_left, materials_left, by}}}       (buildings.py; review 02zh)
    herds        {id: {node, parcel, home, name, kind, count, in_milk, milked: {day, n}}}
    containers   {id: {kind: hands|stock|remains, of, node?, goods {item: qty}, wear {item: uses}}}
    people       {name: {stage, sex, model, hunger, missed, frailty, attack, defence, wounded, alive, died, cause, hands, at,
                         transit, relations, notes, pinned, interests, messages, home_seen}}
    institutions {id: {kind, name, members, offices {head}, rules {admit, grant}}}
    claims       {id: {thing: [kind, id], claimant, rights, grounds, since, until, by, plots?, of?, over?, joint?}}   (plots: of a
                       field, pasture or meadow, D2-163; none: all of them)
    offers       {id: {node, by, to, give, get, lots, taken, until, open}}
    agreements   {id: {parties, legs, node, day, witnesses, status}}
    know, mind   per person (knowledge.py, perceive.py)
    events       today's events, each at a place (a node or a road)
    acts         the action record: {day, actor, verb, tech, for, node}
    log          one record per night

Place: every entity has one (D4-35). `place_of(ref)` gives it; `apply` refuses (PlaceError: an engine fault, never an agent's) any
primitive whose entities are not all at the place it acts in.
"""
from __future__ import annotations

import copy
import os
import random

import yaml

from cybertron2.engine.errors import PlaceError, Refused  # noqa: F401  (read through world by most modules)
from cybertron2.engine.amounts import show, show_fine  # noqa: F401  (read through world by most modules)
from cybertron2.engine.amounts import NUM, and_list, num_word, plural  # noqa: F401  (read through world by most modules)
from cybertron2.engine.owners import body as BO
from cybertron2.engine.features.building import api as BL
from cybertron2.engine.owners import goods as GO
from cybertron2.engine.features.herding import api as HG
from cybertron2.engine.features.farming import api as HL
from cybertron2.engine.features.farming import api as FM
from cybertron2.engine.owners import parcels as PA
from cybertron2.engine.owners import people as PE
from cybertron2.engine.owners import sets as SE
from cybertron2.engine.data import RESOURCES, SEASONS  # noqa: F401  (SEASONS read through world)
from cybertron2.engine.data import merge  # noqa: F401  (read through world by landgen and herding)
from cybertron2.engine import packages as PKG
from cybertron2.engine import packs as PK
from cybertron2.engine.features.waters import api as WA
from cybertron2.engine.schema import WORLD_SCHEMA  # noqa: F401  (read through world)
from cybertron2.engine.state import ALL_RIGHTS, CONDITION, MEMBER_RIGHTS, STAGES, State  # noqa: F401  (read through world)
from cybertron2.engine.features.life import api as LF
from cybertron2.engine.features.roads import api as RD
from cybertron2.engine.features.gear import api as GE




def _unit(key) -> float:
    """A stock's spec unit in its goods' units (RESOURCES spec_unit): the old game is x 2.5 into the meat unit (D2-261)."""
    return float(RESOURCES[key].get("spec_unit", 1.0))


RENAMED_TECHNIQUES = {"drive": "hunting drive"}      # a craft's old name in worlds made before its rename (W-111, Q-109: "drive" is the
                                                    # herd act)


def renamed(spec: dict) -> dict:
    """A world as written, its people's crafts under their current names (knows, aware_of): a world made before a rename runs."""
    for a in (spec.get("agents") or {}).values():
        for field in ("knows", "aware_of"):
            d = a.get(field)
            if isinstance(d, dict):
                for old, new in RENAMED_TECHNIQUES.items():
                    if old in d and new not in d:
                        d[new] = d.pop(old)
    return spec


def load_spec(path) -> dict:
    """A world's spec; `base: <path>` makes it a variant: the base, with this file's keys merged over it (a comparison arm, a dry
    run). Lists replace; tables merge."""
    with open(path) as f:
        spec = yaml.safe_load(f)
    if spec.get("base"):
        base = spec.pop("base")
        if not os.path.exists(base):
            base = os.path.join(os.path.dirname(path), os.path.basename(base))
        spec = merge(load_spec(base), spec)
    return renamed(spec)


class World(State):
    """A world built from its spec: the state, seeded step by step, with the primitives' table (below) that `apply` reads."""

    def __init__(self, spec: dict):
        super().__init__(renamed(spec))
        for _, step in seed_steps():                                       # the world's seeding, step by step (build plan 1.3)
            step(self, spec)

    def _person(self, name, a):
        """A person's record and hands (D2-139: `born` a day, negative before the run; the stage follows it when given)."""
        s = self.s
        lo, hi = self.p["frailty"]
        blo, bhi = self.p["combat"]["base"]
        cid = GO.hands(s, name, GO.listed(a.get("holdings"), name))
        born = a.get("born")
        stage = a.get("stage", "adult")
        if born is not None:
            stage = LF.stage_of(-int(born), LF.lifespan(self))
        PE.person(s, name, a, cid, stage, born, frailty=round(random.Random(f"{self.seed}|frailty|{name}").uniform(lo, hi), 4),
                  attack=round(random.Random(f"{self.seed}|attack|{name}").uniform(blo, bhi), 4),
                  defence=round(random.Random(f"{self.seed}|defence|{name}").uniform(blo, bhi), 4),
                  messages=self._message_limit(name))


def p_set(w, ref, field, value):
    kind, key = ref
    table = {"building": "buildings", "parcel": "parcels", "herd": "herds", "person": "people", "offer": "offers"}[kind]
    w.s[table][key][field] = value
    return value


def p_set_wild(w, path, value):
    """The wild layer's state (wild_layer.md §3.3, D2-199): set the value at a path of keys under s["wild"] (an area's populations, a
    group, a trace), so the journal records every change of it."""
    d = w.s["wild"]
    for k in path[:-1]:
        d = d.setdefault(k, {})
    if value is None:
        d.pop(path[-1], None)
    else:
        d[path[-1]] = value
    return value


def p_admit(w, person, inst):
    old = w.household_of(person)
    if old and old != inst:
        w.s["institutions"][old]["members"].remove(person)
        if w.s["institutions"][old]["offices"].get("head") == person:
            w.s["institutions"][old]["offices"]["head"] = w._eldest(w.members(old))
    if person not in w.s["institutions"][inst]["members"]:
        w.s["institutions"][inst]["members"].append(person)
    return inst


def p_leave(w, person, inst):
    h = w.s["institutions"][inst]
    if person in h["members"]:
        h["members"].remove(person)
    if h["offices"].get("head") == person:
        h["offices"]["head"] = w._eldest(w.members(inst))
    return inst


def p_found(w, person, name):
    iid = name
    n = 1
    while iid in w.s["institutions"]:
        n += 1
        iid = f"{name} {n}"
    w.s["institutions"][iid] = {"kind": "household", "name": f"the {plural(name)}", "members": [], "offices": {"head": person},
                                "rules": {"admit": "head", "grant": "members"}}
    if w.spec.get("household_models") and (w.s["people"].get(person) or {}).get("model"):   # a world that gives each household a model:
        w.s["institutions"][iid]["model"] = w.s["people"][person]["model"]            # a new household's is its founder's (Zach, 13 Nov)
    p_admit(w, person, iid)
    w.s["institutions"][iid]["offices"]["head"] = person
    return iid


def p_claim(w, thing, claimant, rights, grounds, until=None, by=None, plots=None, of=None, over=None, joint=None):
    cid = w._claim(tuple(thing), claimant, rights, grounds, until=until, by=by, plots=plots, of=of, over=over, joint=joint)
    if tuple(thing)[0] == "parcel":
        w.claims_changed(thing[1])                                             # the field's holdings follow (D2-163)
    return cid


def p_end_claim(w, claim):
    w.s["claims"][claim]["until"] = w.d - 1
    thing = w.s["claims"][claim]["thing"]
    if thing[0] == "parcel":
        w.claims_changed(thing[1])
    return claim


def p_plots(w, parcel, frm, to, n, why="sold"):
    """n plots of a parcel move from one party to another (D2-163; an agreement's leg): the giver's claims there give them up, the
    newest first (a claim of all the plots becomes one of the rest), and the getter has a claim of n plots; the soil goes with them
    (`parcel.claims`), a crop standing stays its sower's until reaped."""
    size = int(w.s["parcels"][parcel]["size"])
    left = int(n)
    rights = sorted({r for c in w.claims_on(("parcel", parcel)) for r in c["rights"] if c["claimant"] == frm}, key=ALL_RIGHTS.index) or "all"
    for cid, c in reversed([(k, c) for k, c in w.s["claims"].items() if tuple(c["thing"]) == ("parcel", parcel) and c["claimant"] == frm
                            and (c.get("until") is None or c["until"] >= w.d) and c.get("grounds") != "granted"]):
        if left <= 0:
            break
        have = size if c.get("plots") is None else int(c["plots"])
        k = min(have, left)
        if k >= have:
            c["until"] = w.d - 1
        else:
            c["plots"] = have - k
        left -= k
    cid = w._claim(("parcel", parcel), to, rights, "bought" if why == "sold" else why, by=frm, plots=int(n) - left)
    w.claims_changed(parcel)
    return cid


def p_die(w, person, cause, to=None):
    """Death (09 §2d, D2-87, D2-96): the body lies where one died, at a parcel of the node or on the road, with what one carried (or
    a killer takes what one carried); then the features answer it (`person.died`: life's household rules and the partner)."""
    from cybertron2.engine import things as TH
    a = w.s["people"][person]
    place = w.place_of(("person", person))
    spot = TH.spot_of(w, person) if a["at"] is not None else None
    house = TH.house_at_death(w, person, spot)
    a["alive"], a["died"], a["cause"] = False, w.d, cause
    hands = w.goods(a["hands"])
    left = {i: q for i, q in hands.items() if q > 1e-9}
    if to:
        for i, q in left.items():
            GO.add(w.goods(w.hands(to)), i, q)
        left = {}
    if place is not None:                                                     # at a node, or on the road where one fell
        w.s["seq"] += 1
        cid = f"remains:{w.s['seq']}"
        w.s["containers"][cid] = {"kind": "remains", "of": person, "node": place, "parcel": spot, "goods": dict(left), "wear": {},
                                  "on_road": place not in w.s["nodes"], "body": True, "died": w.d, "in": house,
                                  "stretch": _stretch_of(w, a) if place not in w.s["nodes"] else None}
    for i in list(hands):
        hands[i] = 0.0
    for f in PKG.hook("person.died"):                                          # its features' answers: life's household rules,
        f(w, person)                                                           # head and heirs (D2-143), and the partner widowed
    return place


def p_traces(w, add, day):
    """Traces left on a road (D2-88), and those older than they last faded."""
    from cybertron2.engine.data import ROADS
    w.s.setdefault("traces", []).extend(dict(x) for x in add)
    w.s["traces"] = [x for x in w.s["traces"] if day - x["day"] <= int(ROADS["trace_days"][x["kind"]])]
    return len(w.s["traces"])


def p_born(w, mother, father=None):
    """A child born (spec/life/birth_and_death.md, D2-141): a new person, an infant, where its mother is, in her household, named
    from its line's names (one of its forebears' not in use, else a name nobody here has), with both parents in the family tree."""
    from cybertron2.engine import knowledge as KN, names as NM, perceive as PC
    m = w.s["people"][mother]
    rng = w.rng("born", w.d, mother)
    sex = rng.choice("mf")
    hh = w.household_of(mother)
    used = set(w.s["people"])
    line = m.get("born_line") or hh
    forebears = [x["name"] for x in (w.spec.get("tree") or []) if x.get("sex") == sex and line in (x.get("line"), x.get("line_born"))]
    pool = [n for n in forebears if n not in used] or [n for n in (NM.MALE if sex == "m" else NM.FEMALE) if n not in used]
    name = rng.choice(sorted(pool)) if pool else f"{mother}'s child {w.d}"
    while name in used:
        name += " the younger"
    w._person(name, {"sex": sex, "household": hh, "born_line": hh, "born": w.d, "parents": [x for x in (mother, father) if x]})
    a = w.s["people"][name]
    a["at"], a["transit"] = m["at"], (dict(m["transit"]) if m.get("transit") else None)
    if hh:
        w.s["institutions"][hh]["members"].append(name)
    from cybertron2.engine.data import LIFE
    KN.seed(w, name, {"knows": {t: {"level": "known", "skill": LIFE["child_skill"]} for t in LIFE["children_work"]}})
    PC.seed(w, name, {})
    from cybertron2.engine import memory as MEM
    MEM.inherit_goal(w, name, mother)                                           # its mother's goal, kept for good (D5-22)
    w.s["mind"][name]["places"] = copy.deepcopy(w.s["mind"][mother]["places"])   # it grows up knowing the places its mother knows
    sib = [x for x, y in w.s["people"].items() if x != name and y["alive"] and set(y.get("parents") or []) & {mother}]
    kin = {mother: ("your mother", "your son" if sex == "m" else "your daughter")}
    if father in w.s["people"]:
        kin[father] = ("your father", "your son" if sex == "m" else "your daughter")
    for x in sib:
        kin[x] = ("your brother" if w.s["people"][x]["sex"] == "m" else "your sister", "your brother" if sex == "m" else "your sister")
    for x in (w.members(hh) if hh else []):
        if x != name and x not in kin:
            kin[x] = ("of your household", f"{mother}'s child, of your household")
    for x, (theirs, mine) in kin.items():
        a["relations"][x] = theirs
        w.s["people"][x]["relations"][name] = mine
        homes = w.homes(x)
        lives = f"{w.s['buildings'][homes[0]]['name']}, {w.s['nodes'][w.s['buildings'][homes[0]]['node']]['name']}" if homes else "no house"
        w.s["mind"][name]["kin"][x] = {"rel": theirs, "lives": lives, "household": w.household_of(x), "alive": True, "seen": w.d}
        w.s["mind"][x]["kin"][name] = {"rel": mine, "lives": lives, "household": hh, "alive": True, "seen": w.d}
    return name


def p_office(w, inst, field, value, by=None):
    """A household's heir, its standing order for its children, or a member's naming of the next head (D2-143, D2-148)."""
    h = w.s["institutions"][inst]
    if field == "named":
        h["succession"].setdefault("named", {})[by] = value
    elif field == "head":                                                      # the head the members named (D2-143)
        h["offices"]["head"] = value
    elif field == "succession" and value is None:                              # the naming over
        h.pop("succession", None)
    else:
        h[field] = value
    return value


def _stretch_of(w, a):
    return RD.position(w, a["transit"]) if a.get("transit") else None


def p_set_thing(w, cid, field, value):
    w.s["containers"][cid][field] = value
    return value


def p_learn(w, person, tech, level, source):
    from cybertron2.engine import knowledge as KN
    return KN._set(w, person, tech, level, source)


def p_raise(w, node, parcel, rec):
    """A new building on a lot (D2-9): unfinished until its work is done."""
    w.s["seq"] += 1
    bid = f"b{w.s['seq']}"
    BL.made(w, bid, {"parcel": parcel, **rec})
    return bid


def p_offer(w, by, rec):
    w.s["seq"] += 1
    oid = f"O{w.s['seq']}"
    w.s["offers"][oid] = {"node": w.place_of(("person", by)), "by": by, **rec}
    return oid


def p_close_offer(w, offer, why=""):
    w.s["offers"][offer]["open"] = False
    w.s["offers"][offer]["closed"] = why
    return offer


def p_agree(w, node, rec):
    w.s["seq"] += 1
    aid = f"A{w.s['seq']}"
    w.s["agreements"][aid] = {"node": node, "day": w.d, "status": "open", **rec}
    return aid


def p_close_agreement(w, agreement, status):
    w.s["agreements"][agreement]["status"] = status
    return status


def p_leg(w, agreement, leg, **fields):
    w.s["agreements"][agreement]["legs"][leg].update(fields)
    return fields


def _r(kind, *keys):
    return lambda kw: [(kind, kw[k]) for k in keys if kw.get(k) is not None]


def _rc(*keys):
    return lambda kw: [("container", kw[k]) for k in keys]


PRIMITIVES = {
    "transfer": (GO.p_transfer, _rc("src", "dst")),
    "create": (GO.p_create, _rc("dst")),
    "destroy": (GO.p_destroy, _rc("src")),
    "draw": (PA.p_draw, _r("parcel", "parcel")),
    **HL.PRIMITIVES,                                                            # reap, set_share, shares (farming's records)
    "add_res": (PA.p_add_res, _r("parcel", "parcel")),
    "wear": (GO.p_wear, _rc("container")),
    "set": (p_set, lambda kw: [tuple(kw["ref"])]),
    **HG.PRIMITIVES,                                                            # new_herd, split_herd (herding's records)
    "admit": (p_admit, _r("person", "person")),
    "leave": (p_leave, _r("person", "person")),
    "found": (p_found, _r("person", "person")),
    "claim": (p_claim, lambda kw: [tuple(kw["thing"])] if kw["thing"][0] in ("parcel", "building", "herd") else []),
    "end_claim": (p_end_claim, lambda kw: []),
    "plots": (p_plots, _r("parcel", "parcel")),
    "depart": (PE.p_depart, _r("person", "person")),
    "arrive": (PE.p_arrive, lambda kw: []),                                   # checked by arrival: the person is on the road
    "harm": (BO.p_harm, _r("person", "person")),
    "die": (p_die, _r("person", "person")),
    "born": (p_born, _r("person", "mother")),
    "partner": (PE.p_partner, lambda kw: [("person", kw["person"]), ("person", kw["other"])]),
    "office": (p_office, _r("person", "by")),
    "learn": (p_learn, _r("person", "person")),
    "new_thing": (GO.p_new_thing, _r("parcel", "parcel")),
    "set_thing": (p_set_thing, _rc("cid")),
    "raise": (p_raise, _r("parcel", "parcel")),
    "offer": (p_offer, _r("person", "by")),
    "close_offer": (p_close_offer, _r("offer", "offer")),
    "agree": (p_agree, lambda kw: []),                                     # made at a node by parties present (checked by the verb)
    "leg": (p_leg, lambda kw: []),
    "close_agreement": (p_close_agreement, lambda kw: []),
    "set_res": (PA.p_set_res, _r("parcel", "parcel")),
    "transit": (PE.p_transit, _r("person", "person")),
    "traces": (p_traces, lambda kw: []),                                   # at the road the party is on (checked by the caller)
    "set_wild": (p_set_wild, lambda kw: []),                               # the wild layer's state (D2-199), at the area's node
}
from cybertron2.engine import book as _BK                                      # noqa: E402  the household book written whole (u6)
PRIMITIVES["book"] = (_BK.p_book, lambda kw: [])
PRIMITIVES.update({                                                            # gear laid and taken up, worn, rotted and
    "lay": (GE.p_lay, _rc("src", "dst")),                                      # mended (u2 §3, u3 §3; the gear unit, D2-244)
    "unlay": (GE.p_unlay, _rc("src", "dst")),
    "gear_night": (SE.p_gear_night, _rc("cid")),
    "rot": (GE.p_rot, _rc("container")),
    "mend": (GE.p_mend, _rc("container")),
})
World.primitives = PRIMITIVES                                                  # the table `apply` reads (state.py)



# ------------------------------------------------------------------ seeding a world (build plan 1.3)
# A world is built by these steps, in this order; each is one part of a world file made state. A feature's seeding
# becomes a step here, named, rather than a line inside the constructor.

def seed_places(w, spec) -> None:
    """Places, their parcels and what lies on them; parcels adjoin both ways."""
    s = w.s
    stocked = PKG.hook("place.stocked")                                     # a package's switches on what is stocked (`place.stocked`)
    for nid, n in spec["nodes"].items():
        s["nodes"][nid] = {"name": n["name"], "text": n.get("text", ""), "unexplored": bool(n.get("unexplored"))}      # D4-47
        if n.get("xy"):                                                # where the place lies, km (y north), as the generator
            s["nodes"][nid]["xy"] = [float(n["xy"][0]), float(n["xy"][1])]  # writes it; a road's heading reads it (W4-1)
        for pid, p in (n.get("parcels") or {}).items():
            st = copy.deepcopy(p.get("state") or {})
            given = {}                                                     # a package's stocks seeded from the state (`place.stocks`):
            for f in PKG.hook("place.stocks"):                               # the woods' trees, young growth, dead wood (D2-156)
                given.update(f(p["cover"], int(p.get("size", 1)), st, 4 * w.season_len))
            for k, v in st.items():                                        # a stock no package took: its package is not installed
                if isinstance(v, dict) and k not in RESOURCES and k not in ("crop", "works"):
                    raise ValueError(f"parcel {pid}: no stock {k!r} (its package is not installed: packages.INSTALLED)")
            res = {k: {"S": float(v["S"]) * _unit(k), "K": float(v["K"]) * _unit(k), "r": float(v.get("r", 0.3)),
                       **{x: v[x] for x in ("run_K", "run_r", "run_seasons", "renewal", "response") if x in v}} if k != "seam" else
                   {"S": float(v.get("S", v.get("left", 0))), "K": float(v.get("K", v.get("S", v.get("left", 0)))), "r": 0.0}
                   for k, v in st.items() if k in RESOURCES and PK.on(RESOURCES[k], PK.of(w)) and all(f(spec, k) for f in stocked)}   # a pack
                                                                   # off: no stock (D4-103); nor a food source switched off (W-69)
            res.update(given)
            cp = w.p["cattle"]
            share = float((cp.get("grazing") or {"pasture": 1.0, "meadow": 1.0}).get(p["cover"], 0.0))
            if share > 0 and "grass" not in res:            # grazing (D4-45; 02o: 2 head a plot); rough grazing less (D2-189)
                g_ = float(cp["grass_per_plot"]) * int(p.get("size", 1)) * share
                res["grass"] = {"S": g_, "K": g_, "r": float(cp["grass_r"])}
            par = {"node": nid, "name": p.get("name", pid), "cover": p["cover"], "size": int(p.get("size", 1)),
                   "adj": list(p.get("adj") or []), "text": p.get("text", ""), "res": res,
                   "ground": p.get("ground"), "side": p.get("side", "centre"), "height": int(p.get("height", 1))}   # D2-114
            if p.get("land"):                                                    # the land's fixed properties (D4-112)
                par["land"] = dict(p["land"])
            if p.get("ecosystem") and "wild" in PK.of(w):                     # what grows there, for the wild layer
                par["ecosystem"] = p["ecosystem"]                                # (wild_layer.md §3.1, D2-199); only with its pack
            if p.get("fence"):                                                   # a fence round it (D2-130): {kind, level, gate}
                fz = p["fence"]
                need = PA.fence_need(par, fz.get("kind", "wood"))["units"]
                par["fence"] = {"kind": fz.get("kind", "wood"), "units": need, "level": int(fz.get("level", 2)), "built": True,
                                "gate": fz.get("gate", "shut"), "mend": float(fz.get("mended", 0.25)) * need,   # kept this season
                                "pending": {}, "since": -1}
            PA.parcel(s, pid, par)
            FM.seed_record(w, pid, par, p, st)                                    # farming's record of it: soil, works, crop
    for a, b in [(a, b) for a, p in s["parcels"].items() for b in p["adj"]]:
        if a not in s["parcels"][b]["adj"]:
            PA.joined(s, a, b)


def seed_roads(w, spec) -> None:
    """Roads between places, their stretches and ends (roads' seed step)."""
    RD.seed(w, spec)


def seed_buildings(w, spec) -> None:
    """Buildings, the free floor that fits, and shelter in levels (building's seed step)."""
    BL.seed(w, spec)


def seed_herds(w, spec) -> None:
    """Herds by role, and their tags (the herds' owner)."""
    HG.seed(w, spec)


def seed_households(w, spec) -> None:
    """The households a world names."""
    s = w.s
    for iid, h in (spec.get("households") or {}).items():
        s["institutions"][iid] = {"kind": "household", "name": h.get("name", f"the {plural(iid)}"), "members": [],
                                  "offices": {"head": h.get("head")}, "rules": {"admit": "head", "grant": "members", **(h.get("rules") or {})}}


def seed_people(w, spec) -> None:
    """People, and the households they belong to."""
    s = w.s
    for name, a in spec["agents"].items():
        w._person(name, a)
        hh = a.get("household")
        if hh:
            s["institutions"].setdefault(hh, {"kind": "household", "name": f"the {plural(hh)}", "members": [], "offices": {"head": None},
                                              "rules": {"admit": "head", "grant": "members"}})["members"].append(name)
            if a.get("role") == "head":
                s["institutions"][hh]["offices"]["head"] = name


def seed_claims(w, spec) -> None:
    """Seeded claims, and a parcel's or a herd's holder."""
    for c in spec.get("claims") or []:                                     # seeded claims (D4-21, D4-23)
        w._claim(tuple(c["thing"]), c["claimant"], c.get("rights", "all"), c.get("grounds", "seeded"), since=-1,
                    plots=c.get("plots"), of=c.get("of"), over=c.get("over"), joint=c.get("joint"))   # plots of a field (D2-163)
    for kind, table in (("parcel", {p: x for n in spec.get("nodes", {}).values() for p, x in (n.get("parcels") or {}).items()}),
                        ("herd", spec.get("herds") or {})):                 # `holder:` on a parcel or herd: a seeded claim
        for key, x in table.items():
            if (x or {}).get("holder") and not w.claims_on((kind, key)):
                w._claim((kind, key), x["holder"], "all", "seeded", since=-1)


def seed_fields(w, spec) -> None:
    """A field's holdings, and its crops by holding."""
    s = w.s
    for nd in spec["nodes"].values():                                      # a field's holdings, and its crops by holding (D2-163)
        for pid, p in (nd.get("parcels") or {}).items():
            if s["parcels"][pid]["cover"] == "field":
                w.claims_changed(pid, carry=True)                      # a seeded crop goes with the plots to a whole holder
                if (p.get("state") or {}).get("crops"):
                    FM.seed_crops(w, pid, p["state"]["crops"])


def seed_houses(w, spec) -> None:
    """A house claimed by its household unless given."""
    s = w.s
    for bid in s["buildings"]:                                  # a house claimed by its household unless given
        hh = (spec["buildings"][bid] or {}).get("household")
        if hh and not w.claims_on(("building", bid)):
            w._claim(("building", bid), hh, "all", "seeded", since=-1)


def seed_starting_places(w, spec) -> None:
    """Everyone starts where the world puts them, else at their house's place."""
    s = w.s
    for name, a in spec["agents"].items():                                 # everyone starts at its house's node
        home = w.homes(name)
        PE.placed(s, name, a.get("at") or (s["buildings"][home[0]]["node"] if home else next(iter(s["nodes"]))))


def seed_heads(w, spec) -> None:
    """A household's head by default: the eldest adult member."""
    s = w.s
    for h in s["institutions"].values():                               # a head by default: the eldest adult member
        if not h["offices"].get("head") and h["members"]:
            h["offices"]["head"] = w._eldest(h["members"])


def seed_things(w, spec) -> None:
    """Things lying at a spot from the start."""
    s = w.s
    for t in spec.get("things") or []:                                     # things lying at a spot from the start (D2-85)
        if t.get("road"):                                                  # on a stretch of road (world/roads.md)
            rid = RD.between(s, *t["road"])
            cid = GO.p_new_thing(w, rid, None, t.get("kind", "pile"), by=t.get("by"), hidden=t.get("hidden"),
                              stretch=int(t.get("stretch", 1)))
        else:
            node = s["parcels"][t["parcel"]]["node"]
            cid = GO.p_new_thing(w, node, t["parcel"], t.get("kind", "pile"), by=t.get("by"), hidden=t.get("hidden"),
                              untaught=bool(t.get("untaught")))
        GO.lying(w, cid, t, GO.listed(t.get("goods"), cid))                  # a body lying there (seeded remains), its goods, its age
        for who in t.get("known_by") or []:
            w.s.setdefault("_seed_things", []).append((who, cid))


def seed_agreements(w, spec) -> None:
    """Seeded debts, and agreements' own processes."""
    for ag in spec.get("agreements") or []:                               # seeded debts (D4-21): open legs in arrears
        p_agree(w, None, {k: v for k, v in ag.items() if k != "status"})
    from cybertron2.engine import agreements as AG
    AG.install(w)


def seed_knowledge(w, spec) -> None:
    """What each person knows and notices, and who knows where a seeded thing lies."""
    from cybertron2.engine import knowledge as KN, perceive as PC
    for name, a in spec["agents"].items():
        KN.seed(w, name, a)
        PC.seed(w, name, a)
    KN.seed_world(w)                                                    # dibbling known to someone (D2-129)
    PC.seed_knowledge(w)
    from cybertron2.engine import things as TH
    for who, cid in w.s.pop("_seed_things", []):                        # who knows where a seeded thing lies
        TH.remember(w, who, cid, "put")


def seed_stores(w, spec) -> None:
    """What does not fit in a store lies at its door."""
    BL.install(w)                                                       # what does not fit in a store lies at its door (D2-155)


def seed_book(w, spec) -> None:
    """Goods arriving go by the household's book."""
    from cybertron2.engine import book as BK
    BK.install(w)                                                       # goods arriving go by the household's book (u6 §4)


def seed_waters(w, spec) -> None:
    """One fish stock a water body."""
    WA.seed(w, spec)                                                    # one fish stock a water body (D2-229)


SEED_STEPS = (
    ("places", seed_places),
    ("roads", seed_roads),
    ("buildings", seed_buildings),
    ("herds", seed_herds),
    ("households", seed_households),
    ("people", seed_people),
    ("claims", seed_claims),
    ("fields", seed_fields),
    ("houses", seed_houses),
    ("starting places", seed_starting_places),
    ("heads", seed_heads),
    ("things", seed_things),
    ("agreements", seed_agreements),
    ("knowledge", seed_knowledge),
    ("stores", seed_stores),
    ("book", seed_book),
    ("waters", seed_waters),
)


def seed_steps() -> tuple:
    """The seed steps in order: the core's, with each package's (the `seed` slot: name, ref, after) after the step it names."""
    out = list(SEED_STEPS)
    for name, ref, after in PKG.slot("seed"):
        at = next((i for i, (k, _) in enumerate(out) if k == after), None)
        if at is None:
            raise KeyError(f"seed step {name!r} follows {after!r}, which is not a seed step")
        out.insert(at + 1, (name, PKG.ref(ref)))
    return tuple(out)
