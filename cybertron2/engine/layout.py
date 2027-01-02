"""The parcel graph inside a node (world/parcel_graph.md; D2-114 to D2-116).

A node's parcels are a graph of neighbours (each parcel's `adj`, two-way), each with a side (centre, north, east, south, west) and a
height (0 the river and low wet ground, 1 the valley floor, 2 slopes, 3 hilltops). No coordinates and no movement inside a node:
distance is steps on the graph. What it is read for: the parcels one passes through between where one slept and where one worked
(presence 0.3 for the noticing rule) and the ones next door (0.1); where a road leaves the node (a side and parcels, D2-90); what
herds wander across (farm.py); the village's layout when one attends to it and a short overview on arriving.

Engine side: agents see it only through `Here` (layout lines, the overview).
"""
from __future__ import annotations


from cybertron2.engine import minds as MD
from cybertron2.engine.data import COVERS, LAYOUT, ROADS
from cybertron2.engine.amounts import and_list, counted
from cybertron2.engine import parcel_graph as PG
from cybertron2.engine.features.building import api as BL
from cybertron2.engine.features.farming import api as FM
from cybertron2.engine.features.herding import api as HG
from cybertron2.engine.features.weather import api as EV

def slept_at(w, name):
    """The parcel one set out from this morning: one's house at this node, else the node's built ground."""
    node = w.at(name)
    if node is None:
        return None
    homes = [b for b in w.homes(name) if BL.node_of(w, b) == node]
    if homes:
        return BL.parcel_of(w, homes[0])
    built = [pid for pid in PG.parcels_of(w, node) if w.s["parcels"][pid]["cover"] == "built"]
    return built[0] if built else None


def worked_parcels(w, name, ordered=False) -> list:
    """The parcels one worked today (a building counts as its parcel): each once, or `ordered` every act in turn."""
    out = []
    for key in (w.s.get("today") or {}).get("worked", {}).get(name, []):
        pid = key if key in w.s["parcels"] else (BL.parcel_of(w, key) if BL.exists(w, key) else None)
        if pid and (ordered or pid not in out):
            out.append(pid)
    return out


def night_at(w, name, start):
    """Where one's day ends: the road's end at this node if one sets off tonight, else the bed one chose, else where one slept."""
    t = w.s.get("today") or {}
    node = w.at(name)
    to = (t.get("travel") or {}).get(name)
    if to and node is not None:
        end = next((e for _, other, e in PG.road_ends(w, node) if other == to), None)
        if end and end.get("parcels"):
            return end["parcels"][0]
    bid = (t.get("sleep") or {}).get(name)
    if BL.exists(w, bid) and BL.node_of(w, bid) == node:
        return BL.parcel_of(w, bid)
    return start


def route(w, name) -> list:
    """One's day as a chain (D4-62): from where one slept, to each parcel one worked in the order of one's acts, to where one ends
    the day; each leg a shortest way, ties broken by a keyed draw (D2-70). Parcels in order, a parcel again when one returns."""
    start = slept_at(w, name)
    if start is None:
        return []
    stops = [start]
    for pid in worked_parcels(w, name, ordered=True):
        if pid != stops[-1]:
            stops.append(pid)
    end = night_at(w, name, start)
    if end != stops[-1]:
        stops.append(end)
    out = [start]
    for i, (a, b) in enumerate(zip(stops, stops[1:])):
        leg = PG.path(w, a, b, (name, i))
        out += leg[1:] if leg else [b]
    return out


def routes(w, today) -> dict:
    """Each acting person's route today, kept in the day's record (today["route"]): the noticing rule reads it in the evening and
    the map (views.frames) draws it."""
    today["route"] = {n: r for n in w.agents_acting() if len(r := route(w, n)) > 1}
    return today["route"]


def passed(w, name) -> set:
    """The parcels one crossed today (D2-115, D4-62): those on one's route, not the parcels worked themselves."""
    t = w.s.get("today") or {}
    r = (t.get("route") or {}).get(name)
    if r is None:
        r = route(w, name)
    return set(r) - set(worked_parcels(w, name))


def next_door(w, name) -> set:
    """The parcels next to where one worked today (D2-115)."""
    work = set(worked_parcels(w, name))
    return {y for pid in work for y in w.s["parcels"][pid]["adj"] if y in w.s["parcels"]} - work


# ---------------------------------------------------------------------- hidden ways (D2-90, D2-92, D2-98)
def opened(w, pid) -> bool:
    """Whether a parcel's land shows a way: its cover lets sight through (more than `hides`), or its wood is felled."""
    par = w.s["parcels"][pid]
    return float(COVERS.get(par["cover"], {}).get("sight", 1.0)) > float(ROADS["hidden"]["hides"]) or EV.felled(w, pid)


def way_own(w, rid, node) -> float:
    """A hidden end's own conspicuousness: a game trail, worn by each party passing; shown at once where the land is opened."""
    end = (w.s["roads"][rid].get("ends") or {}).get(node) or {}
    hd = ROADS["hidden"]
    if any(opened(w, p) for p in end.get("parcels") or []):
        return float(hd["exposed"])
    return min(float(hd["exposed"]), float(hd["own"]) + float(end.get("worn", 0.0)))


def way_known(w, name, rid, node) -> bool:
    """A road end is known to everyone at the node unless hidden; a hidden one only to those who found it, came by it, or were
    told; one worn to a path is known to all (one only shown by felling must still be noticed)."""
    end = (w.s["roads"][rid].get("ends") or {}).get(node) or {}
    hd = ROADS["hidden"]
    if not end.get("hidden") or float(hd["own"]) + float(end.get("worn", 0.0)) >= float(hd["exposed"]) - 1e-9:
        return True                                                            # worn to a path by use: everyone knows it
    return MD.knows(w, name, "way", f"{rid}@{node}") is not None


def learn_way(w, name, rid, node, how) -> bool:
    if MD.knows(w, name, "way", f"{rid}@{node}") is not None:
        return False
    MD.takes_in(w, name, "heard" if how.startswith("told") else "always knew" if how == "seeded" else "saw", ("way", f"{rid}@{node}"),
                {"day": w.d, "how": how})
    return True


def wear_way(w, rid, node) -> None:
    """A party passing wears a hidden end toward a path (D2-92)."""
    end = (w.s["roads"][rid].get("ends") or {}).get(node)
    if end and end.get("hidden"):
        end["worn"] = round(float(end.get("worn", 0.0)) + float(ROADS["hidden"]["wear"]), 4)
        end["used"] = w.d


def regrow(w) -> None:
    """Unused, a worn hidden end grows back toward a game trail over about a season where the land regrows (D2-92)."""
    k = 1.0 / max(1, int(w.season_len))
    for rid, r in w.s["roads"].items():
        for node, end in (r.get("ends") or {}).items():
            if end.get("hidden") and float(end.get("worn", 0.0)) > 0 and end.get("used") != w.d and any(
                    w.s["parcels"][p]["cover"] in ROADS["hidden"]["regrows"] for p in end.get("parcels") or []):
                end["worn"] = round(max(0.0, float(end["worn"]) - k * float(end["worn"]) * 3), 4)


def find_ways(w, name, rng, target=None) -> list:
    """The noticing rule on the hidden ends at one's node (D2-98): found, one learns that a way leaves there, as an unexplored way."""
    from cybertron2.engine import noticing as NT
    node = w.at(name)
    out = []
    for rid, other, end in PG.road_ends(w, node):
        if not end.get("hidden") or way_known(w, name, rid, node):
            continue
        own = way_own(w, rid, node)
        for pid in end.get("parcels") or []:
            if rng.random() < NT.spot_chance(w, name, node, pid, own, target):
                learn_way(w, name, rid, node, "found")
                out.append((rid, other, pid, end))
                break
    return out


# ---------------------------------------------------------------------- words (D2-116)
def side_words(s) -> str:
    return "in the middle" if s == "centre" else f"on the {s} side"


def height_words(h) -> str:
    return LAYOUT["height"][max(0, min(3, int(h)))]


def layout_lines(w, name) -> list:
    """How the village fits together, in words: each parcel with its neighbours, side and height, and where the roads leave."""
    node = w.at(name)
    out = []
    names = {pid: w.s["parcels"][pid]["name"] for pid in PG.parcels_of(w, node)}
    for pid in sorted(names, key=lambda p: (PG.height(w, p), PG.SIDES.index(PG.side(w, p)) if PG.side(w, p) in PG.SIDES else 0, names[p])):
        p = w.s["parcels"][pid]
        nb = [names[x] for x in p["adj"] if x in names]
        what = COVERS.get(p["cover"], {}).get("words", p["cover"])
        where = [side_words(PG.side(w, pid))] if PG.side(w, pid) != "centre" else []
        where += [height_words(PG.height(w, pid))] if PG.height(w, pid) != 1 else []      # a world that sets none: no words for them
        out.append(f"{names[pid]} ({what})" + (" lies " + ", ".join(where) if where else "")
                   + (f"; next to {and_list(nb)}" if nb else "; set apart from the rest"))
    for bid in sorted(BL.ids(w, node=node, built=True)) if node is not None else ():   # rich and grand: named in the overview (D2-171)
        rich = BL.tier_words(w, bid)
        if rich:
            out.append(f"{rich} on {names.get(BL.parcel_of(w, bid), BL.parcel_of(w, bid))}")
    for rid, other, end in PG.road_ends(w, node):
        if not way_known(w, name, rid, node):
            continue
        where = and_list([names.get(p, p) for p in end["parcels"]]) or "the village"
        to = w.s["nodes"][other]["name"] if w.knows_place(name, other) else w.s["roads"][rid].get("way", "an unexplored way")
        out.append(f"the way to {to} leaves from {where}" + (f", {side_words(end['side'])}" if end["side"] != "centre" else ""))
    return out


def overview(w, node, viewer=None) -> list:
    """What strikes one first on arriving: 3 to 5 lines, the largest and busiest things, not positions (D2-116). The people about the
    place are the others there, not the one arriving (W-111: a lone traveller read "one person about the place")."""
    cands = []
    for bid, b in w.s["buildings"].items():
        if b["node"] != node or b.get("unfinished"):
            continue
        fit = [f for f in b["fittings"] if f in LAYOUT["seen"]]
        if fit:
            cands.append((3.0, f"{LAYOUT['seen'][fit[0]]} at {w.s['parcels'][b['parcel']]['name']}"))
        rich = BL.tier_words(w, bid)
        if rich:                                                               # rich and grand: named on arrival (D2-171)
            cands.append((4.5 if b.get("tier") == "grand" else 4.0, f"{rich} on {w.s['parcels'][b['parcel']]['name']}"))
        if b.get("fire"):
            cands.append((1.5, f"smoke from {b['name']}"))
    for pid in PG.parcels_of(w, node):
        p = w.s["parcels"][pid]
        houses = [b for b in BL.ids(w, built=True) if BL.parcel_of(w, b) == pid]
        if p["cover"] == "built" and houses:
            cands.append((2.5 + 0.1 * len(houses), f"{p['name']}, with {counted(len(houses), 'house')}"))
        c = FM.main_crop(w, pid)                                               # the field's largest standing crop (D2-172)
        if c and c.get("area_left", 0) > 1e-6:
            stage = "ripe" if w.d >= int(c.get("ripe_day", 10 ** 9)) else ("green" if w.d - int(c.get("sown", w.d)) > 3 else "new sown")
            cands.append((1.0 + 0.2 * p["size"] + (1.0 if stage == "ripe" else 0.0), f"{c.get('kind', 'a crop')} {stage} on {p['name']}"))
        elif p["cover"] in ("forest", "water", "rock") and p["size"] >= 2:
            cands.append((0.8 + 0.1 * p["size"], f"{COVERS[p['cover']]['words']}: {p['name']}"))
        elif p["cover"] != "built":
            cands.append((0.3 + 0.05 * p["size"], f"{COVERS.get(p['cover'], {}).get('words', p['cover'])}: {p['name']}"))
    people = [n for n in w.present(node) if w.s["people"][n]["stage"] != "child" and n != viewer]
    if people:
        cands.append((0.9, f"{counted(len(people), 'person')} about the place" if len(people) > 1 else "one person about the place"))
    for n, kind, pid in HG.grazing_at(w, node):
        cands.append((1.2 + 0.05 * n, f"{counted(n, kind)} on {w.s['parcels'][pid]['name']}"))
    cands.sort(key=lambda x: -x[0])
    lines = list(dict.fromkeys(t for _, t in cands))
    lo, hi = LAYOUT["overview"]
    return lines[:hi] if len(lines) >= lo else lines
