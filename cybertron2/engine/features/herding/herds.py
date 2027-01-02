"""Herds that nobody holds, fences round a parcel, and herds on the roads (economy/livestock.md: D2-117, D2-123, D2-124, D2-127,
D2-128, D2-130 to D2-132).

Each night, before the herds eat (farm.py), this settles:
- **fences** (D2-130): the day's work on a fence counts (a wall's only if one who knows walling worked on it); a wood fence loses a level
  each year unless mended (D4-114; once a year old); mending a gappy one brings it back; a fallen one keeps half its build;
- **splitting** (D2-128, D2-131) wherever a herd is held, by how many head the people with it hold together;
- **wandering on the node** (D2-117, D2-123): a herd nobody herded and no shut fence holds takes 0 to 1 steps when fed on good pasture,
  up to 8 when hungry or drawn by a ripe crop, each toward the most attractive parcel near it; a fence is crossed at its odds; from a
  parcel where a road leaves, a step may take the road; in a crop it eats and tramples 1% of it a head;
- **herds on a road** (D2-124): drift a stretch a day, lose head and may be gone for good, come home or stray to the far node; a herd a
  party accompanies moves with it (D2-127).

Finds of a herd on the road and a split noticed while driving are fuse calls (roads.py registers them); noticing a herd that is out,
an open gate, a fence's state and one's own pasture empty are signs read by the noticing rule (signs.py ASTRAY).
"""
from __future__ import annotations
from cybertron2.engine.features.herding import state as HO
from cybertron2.engine.owners import parcels as PA

import math

from cybertron2.engine.features.farming import api as FM
from cybertron2.engine.features.herding import husbandry as HU
from cybertron2.engine.data import FENCES, HERDS
from cybertron2.engine.features.herding.state import ROLES
from cybertron2.engine import minds as MD
from cybertron2.engine import tags as TG
from cybertron2.engine import things as TH
from cybertron2.engine.data import TECHNIQUES
from cybertron2.engine.data import THINGS
from cybertron2.engine.features.weather import api as EV
from cybertron2.engine.features.roads import api as RD
from cybertron2.engine import parcel_graph as PG


def night(w, rec) -> None:
    rec.setdefault("herds", [])
    _fences(w, rec)
    for hid in sorted(w.s["herds"]):
        h = w.s["herds"].get(hid)
        if not h or HO.head(h) <= 0:
            continue
        if h["node"] in w.s["roads"]:
            if not h.get("with"):
                _on_road(w, hid, rec)
            continue
        if h.get("with"):                                                       # led: it stays with its leader (D2-136)
            lead = w.s["people"].get(h["with"]) or {}
            if lead.get("alive") and lead.get("at") == h["node"]:
                continue
            let_go(w, hid, rec, "its leader is gone")
        split(w, hid, rec)
    for hid in sorted(w.s["herds"]):                                            # the groups that broke off wander their own way
        h = w.s["herds"][hid]
        if HO.head(h) > 0 and h["node"] in w.s["nodes"] and not h.get("with"):
            wander(w, hid, rec)
    _merge(w, rec)


# ---------------------------------------------------------------------- fences (D2-130)
def through(w, pid) -> float:
    """The chance a day a herd gets through the fence round this parcel, in or out: 1 if there is none, it is down, or its gate open."""
    fc = w.s["parcels"][pid].get("fence") or {}
    if not fc.get("built") or int(fc.get("level", 0)) <= 0 or fc.get("gate") == "open":
        return 1.0
    return float(FENCES[fc["kind"]]["through"].get(int(fc["level"]), 1.0))


def _fences(w, rec):
    year = w.year_days()
    new_year = (int(w.calendar(w.d + 1)["year_day"]) % year) == 0                # the year turns tonight (D4-114: a fence wears by
                                                                                 # the year, not the season)
    for pid, par in sorted(w.s["parcels"].items()):
        fc = par.get("fence")
        if not fc:
            continue
        fc = dict(fc)
        d = FENCES[fc["kind"]]
        need = PA.fence_need(par, fc["kind"])["units"]
        p = (fc.get("pending") or {}).get(str(w.d))
        if p and p["led"] and not fc.get("built"):
            fc["units"] = round(fc["units"] + p["units"], 3)
            if fc["units"] >= need - 1e-6:
                fc.update(built=True, level=2, gate="shut", mend=0.0, since=w.d)
                w.event(par["node"], "fence", f"the {PA.fence_word(fc['kind'])} round {par['name']} is finished", about=[f"parcel:{pid}"],
                        salience=0.4, tags=["animals", "farming"])
                rec["herds"].append(("fence", pid, fc["kind"]))
        fc["pending"] = {}
        quarter = float(d["mend"]) * need
        if fc.get("built") and 0 < int(fc["level"]) < 2 and float(fc.get("mend", 0.0)) >= quarter - 1e-6:
            fc.update(level=int(fc["level"]) + 1, mend=round(float(fc["mend"]) - quarter, 3))
        if new_year and fc.get("built") and d["decays"] and int(fc["level"]) > 0 and w.d - int(fc.get("since", 0)) >= year:
            if float(fc.get("mend", 0.0)) + 1e-6 < quarter:
                fc["level"] = int(fc["level"]) - 1
                rec["herds"].append(("fence decayed", pid, fc["level"]))
            fc["mend"] = 0.0
        PA.fence(w, par["node"], pid, fc)


# ---------------------------------------------------------------------- wandering on the node (D2-117, D2-123)
def held(w, h) -> bool:
    """Herded today: someone did herding work with it."""
    return h["watched"] == w.d


def value(w, h, pid) -> float:
    """How strongly a parcel draws this herd by day: the share of its need it would eat there (grazing, or a crop at the trampling
    rate), a ripe crop's pull beyond that, and water when hungry. Cows in milk go home at dusk (`home_at_dusk`)."""
    dr = HERDS["draw"]
    par = w.s["parcels"][pid]
    n = max(1, HO.head(h))
    hungry = int(h["hungry"]) > 0
    food = 0.0
    crops = [c for _, _, c in FM.standing(w, pid) if c.get("area_left", 0) > 1e-6]  # every holding's crop (D2-172)
    food += sum(float(c.get("left", 0.0)) for c in crops) * float(HERDS["trample"])
    g = par["res"].get("grass")
    if g and g["K"] > 0:
        food += max(0.0, g["S"] - 0.05 * g["K"]) / n
    v = min(1.0, food)
    if any(w.d >= int(c["ripe_day"]) for c in crops):
        v += float(dr["ripe"]) * v                                             # a ripe crop pulls while there is much of it left
    if hungry and par["cover"] == "water":
        v += float(dr["water"])
    return v


def drawn(w, h) -> bool:
    """A ripe crop within reach pulls even a fed herd far (D2-123)."""
    reach = PG.layers(w, h["parcel"])
    return any(d <= int(HERDS["steps"]["drawn"]) and q != h["parcel"] and any(
        c.get("area_left", 0) > 1e-6 and w.d >= int(c["ripe_day"]) for _, _, c in FM.standing(w, q)) for q, d in reach.items())


def target(w, h, pid) -> str:
    """The parcel the herd heads for: the best value, falling off with the steps to it and the fences in the way (keyed ties)."""
    dist = PG.layers(w, pid)
    rng = w.rng("herd-target", w.d, h["name"], pid)
    best = max(dist, key=lambda q: (round(value(w, h, q) * 0.8 ** dist[q] * (1.0 if q == pid else through(w, q)), 6), rng.random()))
    return best


def gadding(w, h) -> bool:
    """Cattle gadding in the heat (brief 2 K1): a hot, still summer day (the place's weather values, D4-109) with the herd on open
    grazing and no water or wood on its parcel or next to it: the flies drive them through their fence."""
    gd = HERDS.get("gad")
    if not gd or h["kind"] != "cattle" or w.calendar()["season"] != "summer":
        return False
    par = w.s["parcels"].get(h["parcel"]) or {}
    if par.get("cover") not in ("pasture", "meadow"):
        return False
    v = EV.values(w, h["node"])
    if not v or float(v["temp"]) < float(gd["temp"]) or float(v["wind"]) > float(gd["wind"]) \
            or float(v.get("rain", 0.0)) > float(gd.get("rain", 99.0)):
        return False
    near = [par] + [w.s["parcels"][a] for a in par.get("adj") or [] if a in w.s["parcels"]]
    return not any(p_.get("cover") in ("water", "forest", "scrub") for p_ in near)


def wander(w, hid, rec) -> list:
    """A day's wandering; returns the parcels it crossed."""
    h = w.s["herds"][hid]
    if held(w, h):
        return []
    node, pid = h["node"], h["parcel"]
    rng = w.rng("herd-wander", w.d, hid)
    gad = gadding(w, h)
    over = (lambda p_: max(through(w, p_), float(HERDS["gad"]["through"]))) if gad else (lambda p_: through(w, p_))   # gadding: the
    if over(pid) < 1.0 and rng.random() >= over(pid):                         # fence is a smaller thing to them
        return []                                                             # the fence held them
    if gad:
        rec["herds"].append((hid, "gadding", pid))
    hungry = int(h["hungry"]) > 0 or gad
    g = w.s["parcels"][pid]["res"].get("grass")
    good = bool(g and g["K"] > 0 and g["S"] / g["K"] >= float(HERDS["good_grass"]))
    far = hungry or drawn(w, h) or not good
    n = 1 + int(rng.random() * int(HERDS["steps"]["drawn"])) if far else int(rng.random() * (int(HERDS["steps"]["fed"]) + 1))
    road_at = {p: (rid, other) for rid, other, end in PG.road_ends(w, node) if not end.get("hidden") for p in end["parcels"]}
    way = []
    for _ in range(n):
        goal = target(w, h, pid)
        if goal == pid:
            break
        if pid in road_at and rng.random() < float(HERDS["onto_road"]):     # a step from a road-end parcel may take the road
            if way:
                HO.move(w, node, hid, pid)
            onto_road(w, hid, road_at[pid][0], node, rec)
            return way
        step = PG.path(w, pid, goal, (hid,))[1]
        if over(step) < 1.0 and rng.random() >= over(step):
            break                                                             # the fence round it kept them out
        pid = step
        way.append(pid)
    if way:
        HO.move(w, node, hid, pid)
        rec["herds"].append((hid, "wandered", way))
    trample(w, hid, rec)
    home_at_dusk(w, hid, rec, rng)
    return way


def home_at_dusk(w, hid, rec, rng) -> bool:
    """A herd that wandered may walk home at dusk (livestock.md; D4-54): likely for cows in milk, less for others, and less the
    better it is feeding where it stands, so a herd in good feed often stays the night; a shut fence round home lets it back in only at
    its odds."""
    h = w.s["herds"][hid]
    home = h["home"]
    if h["parcel"] in (None, home) or home not in w.s["parcels"] or w.s["parcels"][home]["node"] != h["node"]:
        return False
    if int(h["hungry"]) > 0:
        return False                                                            # a hungry herd stays out after food
    d = HERDS["dusk"]
    base = float(d["milk"] if float(h["in_milk"]) >= 0.5 else d["dry"])
    fed_here = min(1.0, value(w, h, h["parcel"]))
    if rng.random() >= base * (1.0 - float(d["fed_here"]) * fed_here):
        return False
    way = PG.path(w, h["parcel"], home, (hid, "dusk"))
    if not way or (through(w, home) < 1.0 and rng.random() >= through(w, home)):
        return False
    HO.move(w, h["node"], hid, home)
    rec["herds"].append((hid, "home at dusk", way[1:]))
    return True


def trample(w, hid, rec) -> float:
    """In a field each head eats and tramples about 1% of the standing crop a day (D2-123): recorded with the herd and its holders.
    On a field held in shares every holding's crop loses that share of what stands, so the loss falls by their plots (D2-172)."""
    h = w.s["herds"][hid]
    pid = h["parcel"]
    total = 0.0
    holders = sorted({cl["claimant"] for cl in w.claims_on(("herd", hid))})
    for hd, _, c in FM.standing(w, pid):
        if c.get("area_left", 0) <= 1e-6 or c.get("left", 0) <= 1e-9:
            continue
        q = round(float(c["left"]) * min(1.0, float(HERDS["trample"]) * HO.head(h)), 4)
        if q <= 1e-9:
            continue
        FM.trampled(w, h["node"], pid, hd, q, hid, holders)
        total = round(total + q, 4)
    if total <= 1e-9:
        return 0.0
    HO.ate(w, h["node"], hid, w.d, total)                                        # what it ate there (farm._herds)
    rec["herds"].append((hid, "trampled", pid, total))
    return total


def stray(w, node, inc) -> None:
    """A world file's incident (day.dawn): a herd broke through into a crop at dawn and is trampling it (D2-123); every holding's
    crop loses its share of what it eats, by what stands (D2-172)."""
    hid, pid = inc["herd"], inc["into"]
    h = w.s["herds"][hid]
    HO.move(w, node, hid, pid)
    crops = [(hd, c) for hd, _, c in FM.standing(w, pid) if c.get("area_left", 0) > 1e-6]
    tot = sum(float(c["left"]) for _, c in crops)
    for hd, c_ in crops:                                            # every holding's crop, by what stands (D2-172)
        share = float(inc.get("eats", 2)) * (float(c_["left"]) / tot if tot > 1e-9 else 1.0 / len(crops))
        w.apply("reap", node, parcel=pid, qty=round(min(c_["left"], share), 4), **({"holder": hd} if hd is not None else {}))
    c = FM.main_crop(w, pid)
    holders = [m for m in w.living() if any(cl["claimant"] in (m, w.household_of(m)) for cl in w.claims_on(("parcel", pid)))]
    w.event(node, "stray", f"{h['name']} broke through into {w.s['parcels'][pid]['name']} at dawn and are trampling the "
            f"{c.get('kind', 'crop') if c else 'ground'}", about=[f"parcel:{pid}"], salience=0.7, tags=["farming", "animals", "food"],
            concerns=holders, dawn=True)


# ---------------------------------------------------------------------- herds on a road (D2-124, D2-127)
def onto_road(w, hid, rid, node, rec):
    r = w.s["roads"][rid]
    pos = 1 if node == r["a"] else int(r["days"])
    HO.onto_road(w, node, hid, rid, pos, w.d)
    rec["herds"].append((hid, "onto the road", rid))


def off_road(w, hid, node, rec, why="came"):
    """Off an end of the road onto that node: home if it came from there, else a stray at the far node, on the road's end."""
    h = w.s["herds"][hid]
    rid = h["node"]
    end = (w.s["roads"][rid].get("ends") or {}).get(node) or PG.default_end(w, node)
    home = h["home"] if h["home"] in w.s["parcels"] and w.s["parcels"][h["home"]]["node"] == node else None
    pid = home or (end["parcels"] or PG.parcels_of(w, node))[0]
    HO.off_road(w, rid, node, hid, pid, w.d, stray=not home)
    rec["herds"].append((hid, "home" if home else "strayed to", node))
    if not home:
        w.event(node, "herd", f"{HO.herd_words(h)} that nobody here knows wandered in off the road onto {w.s['parcels'][pid]['name']}",
                about=[f"herd:{hid}", f"parcel:{pid}"], salience=0.6, tags=["animals"])


def _on_road(w, hid, rec):
    h = w.s["herds"][hid]
    rid = h["node"]
    r = w.s["roads"][rid]
    rd = HERDS["road"]
    rng = w.rng("herd-road", w.d, hid)
    if rng.random() < float(rd["gone"]):                                      # wandered beyond finding (D2-124)
        HO.gone(w, rid, hid, w.d)
        rec["herds"].append((hid, "gone", rid))
        return
    die = float(rd["die_winter" if w.calendar()["season"] == "winter" else "die"])
    for role in ROLES:
        n = int(h.get(role, 0))
        dead = sum(1 for _ in range(n) if rng.random() < die)
        if dead:
            HO.lose(w, rid, hid, role, dead, recount_=False)
            rec["herds"].append((hid, "died on the road", role, dead))
            for k in range(dead):                                               # by the road, off it out of sight, or nowhere (D4-52)
                _road_carcass(w, hid, role, rid, int(h["pos"]), w.rng("carcass", w.d, hid, role, k))
    HO.recount(w, rid, hid)
    if HO.head(w.s["herds"][hid]) <= 0:
        return
    pos = int(h["pos"]) + (1 if rng.random() < 0.5 else -1)                 # a stretch a day, either way (keyed)
    if pos < 1:
        off_road(w, hid, r["a"], rec)
    elif pos > int(r["days"]):
        off_road(w, hid, r["b"], rec)
    else:
        HO.along(w, rid, hid, pos)


def _road_carcass(w, hid, role, rid, pos, rng) -> str:
    cr = THINGS["carcass_road"]
    u = rng.random()
    if u < float(cr["none"]):
        return ""                                                               # it wandered off to die where nobody will find it
    h = w.s["herds"][hid]
    holders = [c["claimant"] for c in w.claims_on(("herd", hid))]
    return TH.leave_carcass(w, rid, HO.ROLE_WORD[role][0], h["base_name"] or h["name"], holders, "road",
                            TECHNIQUES["slaughter"]["yield"]["gives"][role], stretch=pos,
                            hidden="off the road" if u < float(cr["none"]) + float(cr["hidden"]) else None)


def on_stretch(w, rid, pos) -> dict:
    return {hid: h for hid, h in w.s["herds"].items() if h["node"] == rid and int(h.get("pos") or 0) == pos and HO.head(h) > 0}


def drive_stretch(w, hid, toward) -> None:
    """Driven a stretch toward a node and left there (D2-127); off the end, onto that node."""
    h = w.s["herds"][hid]
    r = w.s["roads"][h["node"]]
    pos = int(h["pos"]) + (1 if toward == r["b"] else -1)
    if pos < 1 or pos > int(r["days"]):
        off_road(w, hid, toward, {"herds": []})
    else:
        HO.along(w, h["node"], hid, pos)


def accompany(w, hid, lead) -> None:
    HO.led(w, w.s["herds"][hid]["node"], hid, lead)


def follow(w) -> None:
    """Herds a party accompanies are where the party is tonight (D2-127)."""
    for hid, h in w.s["herds"].items():
        lead = h.get("with")
        if not lead or h["node"] not in w.s["roads"]:
            continue
        t = w.s["people"][lead].get("transit")
        if t and t["road"] == h["node"] and w.s["people"][lead]["alive"]:
            HO.along(w, h["node"], hid, RD.position(w, t))
        elif not t or not w.s["people"][lead]["alive"]:
            HO.led(w, h["node"], hid, None)


def arrive_with(w, name, node) -> list:
    """A party that arrives brings the herd it accompanied onto the node (D2-127); a pack ox stays its leader's to lead on (D2-136)."""
    out = []
    for hid, h in list(w.s["herds"].items()):
        if h.get("with") == name and h["node"] in w.s["roads"]:
            if h.get("pack"):                                                   # it stays led: with its leader, where they came in
                rid = h["node"]
                end = (w.s["roads"][rid].get("ends") or {}).get(node) or PG.default_end(w, node)
                HO.in_with(w, rid, node, hid, (end["parcels"] or PG.parcels_of(w, node))[0])
                w.event(node, "arrive", f"{h['name']} came in, led by {name}", actor=name, about=[f"herd:{hid}"], salience=0.5,
                        tags=["animals", "travel"], dawn=True)
            else:
                off_road(w, hid, node, {"herds": []})
            out.append(hid)
    return out


# ---------------------------------------------------------------------- size and splitting (D2-128, D2-131)
def split_chance(head, cap) -> float:
    sp = HERDS["split"]
    if head <= cap:
        return float(sp["under"])
    return min(float(sp["max"]), float(sp["over"]) * (head / cap - 1))


def share(rng) -> float:
    """The share that breaks off (D2-131): a quarter x 2^z, z Laplace centred on 0 with a standard deviation of one doubling, drawn
    again if above half."""
    sh = HERDS["share"]
    b = float(sh["sd"]) / math.sqrt(2)
    while True:
        u = rng.random() - 0.5
        z = -b * math.copysign(1, u) * math.log(1 - 2 * abs(u))
        x = float(sh["centre"]) * 2 ** z
        if x <= float(sh["max"]):
            return x


def split(w, hid, rec, drove=0) -> str:
    """A day's chance that a group breaks off, by how many head the people with it hold (D2-128). Returns the new herd's id, or ''."""
    h = w.s["herds"][hid]
    n = HO.head(h)
    if n < 2:
        return ""
    cap = HU.herd_capacity(w.p, h, w.d, drovers=drove)
    rng = w.rng("herd-split", w.d, hid)
    if rng.random() >= split_chance(n, cap):
        return ""
    k = max(1, min(n - 1, round(share(rng) * n)))
    take, left = {}, k
    for role in ("young", "cows", "oxen", "bulls"):                            # the young and the cows go first
        q = min(int(h.get(role, 0)), left)
        if q:
            take[role] = q
            left -= q
    new = HO.break_off(w, w.place_of(("herd", hid)), hid, take)
    for cl in w.claims_on(("herd", hid)):
        w.apply("claim", w.place_of(("herd", hid)), thing=("herd", new), claimant=cl["claimant"], rights=cl["rights"], grounds=cl["grounds"])
    rec["herds"].append((hid, "split", new, k))
    return new


def _merge(w, rec):
    """A group that split off and its herd on the same parcel again, held the same way, are one herd."""
    for hid, h in sorted(w.s["herds"].items()):
        of = h.get("split_of")
        g = w.s["herds"].get(of)
        if not of or not g or HO.head(h) <= 0 or h.get("with") or int(h.get("split_day", -1)) >= w.d or h["node"] != g["node"] or h["parcel"] is None or h["parcel"] != g["parcel"]:
            continue
        HO.merge(w, h["node"], of, hid)
        rec["herds"].append((hid, "rejoined", of))


# ---------------------------------------------------------------------- the pack ox (transport.md, D2-136)
def pack_ox_for(w, name, want=None):
    """A herd at one's node with an ox to lead as a pack ox; one must carry a harness. Any ox here will do (D4-114): one's own
    household's (or nobody's) first; leading another's is allowed and seen (verbs.travel)."""
    node = w.at(name)
    if node is None or w.goods(w.hands(name)).get("harness", 0.0) < 1:
        return None
    mine = {name, w.household_of(name), "anyone"}
    want = str(want or "").strip().lower().removeprefix("the ")

    def others(hid):
        holders = {c["claimant"] for c in w.claims_on(("herd", hid))}
        return bool(holders) and not (mine & holders)
    for hid, h in sorted(w.s["herds"].items(), key=lambda kv: (others(kv[0]), kv[0])):
        if h["node"] != node or int(h["oxen"]) < 1:
            continue
        names = {h["name"].lower().removeprefix("the "), str(h["base_name"] or "").lower().removeprefix("the "), "ox", "the ox",
                 "pack ox", "oxen", hid}
        if not want or want in names or want in ("yes", "true", "an ox", "the pack ox") or any(want in x for x in names if x):
            return hid
    return None


def pack_oxen(w, name) -> int:
    return sum(int(h["oxen"]) for h in w.s["herds"].values() if h.get("with") == name and h.get("pack") and HO.head(h) > 0)


def capacity(w, name, track=False, oxen=None) -> float:
    """What one can carry: on foot, a pack, a cart on a track (the state's), or a pack ox led (transport.md, D2-135, D2-136; the
    best one counts). `oxen` given, those oxen; else the pack oxen one leads."""
    cap = w.carry(name, track)
    oxen = pack_oxen(w, name) if oxen is None else oxen
    if oxen:
        cap = max(cap, float(HERDS["pack_ox"]["carry"]) * oxen)
    return cap


def let_go(w, hid, rec=None, why="let go") -> None:
    """A led beast let go (turned out, or its leader gone): an ordinary herd where it stands, known by memory and noticing (D4-56)."""
    h = w.s["herds"][hid]
    HO.unled(w, h["node"], hid)
    if rec is not None:
        rec.setdefault("herds", []).append((hid, "let go", why))


def led_by(w, name) -> list:
    """The beasts one is leading where one is (D2-136)."""
    return sorted(hid for hid, h in w.s["herds"].items() if h.get("with") == name and h.get("pack") and HO.head(h) > 0
                  and h["node"] == w.place_of(("person", name)))


def lead_ox(w, name, hid, rid, pos) -> str:
    """One ox split off its herd to go with the traveller's party (D2-136): an accompanied herd that carries. One already led goes on
    as it is."""
    node = w.s["herds"][hid]["node"]
    h0 = w.s["herds"][hid]
    if h0.get("with") == name and h0.get("pack"):
        HO.on_road_again(w, node, hid, rid, pos)
        return hid
    new = HO.break_off(w, node, hid, {"oxen": 1})
    for cl in w.claims_on(("herd", hid)):
        w.apply("claim", node, thing=("herd", new), claimant=cl["claimant"], rights=cl["rights"], grounds=cl["grounds"])
    base = w.s["herds"][hid].get("base_name") or w.s["herds"][hid]["name"]
    led = base if HO.head(w.s["herds"][hid]) == 0 else f"an ox of {base}"           # the whole herd, or one ox from it
    led = TG.label(led, w.s["herds"][new].get("tag"))                          # its own tag (D4-68)
    HO.pack(w, node, new, led, name, rid, pos)
    return new


def feed_pack(w) -> list:
    """Each night on the road a pack ox grazes where the stretch passes grass, else eats hay from its leader's load (D2-136)."""
    po = HERDS["pack_ox"]
    out = []
    for hid, h in sorted(w.s["herds"].items()):
        if not h.get("pack") or not h.get("with") or h["node"] not in w.s["roads"] or HO.head(h) <= 0:
            continue
        st = RD.stretch(w, h["node"], int(h["pos"]))
        grass = (st["terrain"] or "plain") in po["graze"] or any(l["kind"] in po["graze_landmarks"] for l in st["landmarks"])
        lead = h["with"]
        if grass:
            HO.hunger(w, h["node"], hid, 0)
            out.append((hid, "grazed"))
            continue
        need = float(po["hay"]) * HO.head(h)
        have = w.goods(w.hands(lead)).get("hay", 0.0)
        if have + 1e-9 >= need:
            w.apply("destroy", h["node"], src=w.hands(lead), item="hay", qty=need, why="the pack ox's fodder")
            HO.hunger(w, h["node"], hid, 0)
            out.append((hid, "hay"))
        else:
            HO.hunger(w, h["node"], hid, int(h["hungry"]) + 1)
            RD.note(w, lead, "no grass on the way and no hay: the ox went hungry", first=True)
            out.append((hid, "hungry"))
    return out


def remember(w, name, hid, how) -> None:
    """What one knows of one's household's beasts: how many, where, when last seen (memory, not the state: D4-35). Updated when one
    notices them or works with them; their home pasture found empty says only that they are not there."""
    h = w.s["herds"][hid]
    k = MD.knows(w, name, "beasts")
    if how == "missing":
        r = k.get(hid) or {"name": h["name"], "words": HO.herd_words(h)}
        home = w.s["parcels"].get(h["home"] or "", {}).get("name", "their pasture")
        MD.takes_in(w, name, "saw", ("beasts", hid), {**r, "where": f"not on {home}; where they are you do not know", "day": w.d, "how": "missing"})
        return
    where = w.s["parcels"][h["parcel"]]["name"] if h["parcel"] in w.s["parcels"] else "on the road"
    MD.takes_in(w, name, {"known": "always knew", "with": "did"}.get(how, "saw"), ("beasts", hid),
                {"name": h["name"], "words": HO.herd_words(h), "where": f"on {where}" if h["parcel"] else where,
                 "day": -1 if how == "known" else w.d, "how": how})
    root = hid.split("-")[0]                                                    # seeing the beasts, one counts them: groups that are
    for other in [x for x in MD.knows(w, name, "beasts") if x != hid and x.split("-")[0] == root]:        # no more (rejoined, led off, dead) leave one's list
        if HO.head(w.s["herds"].get(other) or {}) <= 0:
            MD.unlearns(w, name, "beasts", other)


def leading(w, name) -> list:
    """The beasts one is leading, here with one (D2-136): [(id, name, oxen)]."""
    return [(hid, w.s["herds"][hid]["name"], int(w.s["herds"][hid].get("oxen", 0))) for hid in led_by(w, name)]


def remember_at_start(w, name, mine) -> None:
    """One's household's beasts, as one knows them at the start (livestock.md "What agents see")."""
    for hid in HO.held_by(w, mine):
        remember(w, name, hid, "known")


def notice_own(w, name, mine, facts, worked) -> None:
    """What one saw today of one's own beasts (a fact about them, or their pasture found empty) and the beasts one worked with
    (herding, milking, driving: the parcels one worked)."""
    for f in facts:
        if f.get("missing") and HO.exists(w, f["missing"]):
            remember(w, name, f["missing"], "missing")
        for sub in f.get("about") or []:
            if sub.startswith("herd:") and HO.exists(w, sub[5:]) and mine & {c["claimant"] for c in w.claims_on(("herd", sub[5:]))}:
                remember(w, name, sub[5:], "saw")
    for key in worked:
        for hid in HO.held_on(w, mine, key):
            remember(w, name, hid, "with")
