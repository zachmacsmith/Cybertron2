"""The wild's groups on the land: their ranges, who leads, what they raid and get into, gaps, scaring and watching (moved from layer.py).
"""
from __future__ import annotations

from cybertron2.engine.owners import dead as DE
from cybertron2.engine.features.herding import api as HG
import math
import numpy as np
from cybertron2.engine.features.farming import farm as FM
from cybertron2.engine.features.wild.kinds import CARCASS_PULL
from cybertron2.engine.features.wild.kinds import GAPS
from cybertron2.engine.features.wild.kinds import LEADERS
from cybertron2.engine.features.wild.kinds import LEFT_OUT
from cybertron2.engine.features.wild.kinds import WARY
from cybertron2.engine.stores import VERMIN as DRY_STORES
from cybertron2.engine.features.wild import carrion as WCA
from cybertron2.engine.features.wild import layer as WL
from cybertron2.engine.features.wild import vermin as WVE


def _fields(w, node) -> list:
    """The node's fields with a standing crop, the parcel ids in order."""
    return [pid for pid, par in sorted(w.s["parcels"].items()) if par["node"] == node and any(
        c.get("area_left", 0) > 1e-6 and float(c.get("left", 0)) > 1e-9 for _, _, c in FM.standing(par))]


def _edge_of(w, pid) -> str:
    """The parcel a group comes out of on its way to a field: a wood or scrub beside it, else the field itself."""
    par = w.s["parcels"][pid]
    for q in par.get("adj") or []:
        if w.s["parcels"].get(q, {}).get("cover") in ("forest", "scrub"):
            return q
    return pid


def _trace(traces, pid, kind, what, day, n, scare=None, by=None, **extra):
    lst = [t for t in traces.get(pid, []) if day - int(t["day"]) <= 3]
    lst.append({k: v for k, v in dict(kind=kind, what=what, day=day, n=int(n), scare=scare, by=by, **extra).items() if v is not None})
    traces[pid] = lst


def _raid_words(w, t, tgt) -> dict:
    """What a raid's sign names (signs pass, 17 Nov): the dead beast of a carcass, the house at whose door food was left."""
    if t.get("what") == "carcass":
        return {"beast": (w.s["containers"].get(tgt) or {}).get("beast")}
    if t.get("what") == "left out":
        c = w.s["containers"].get(tgt) or {}
        bid = c.get("in") or c.get("door")
        return {"house": (w.s["buildings"].get(bid) or {}).get("name")}
    return {}


def _items_of(spec) -> list:
    return list(DRY_STORES) if spec == "dry" else list(spec or [])


def _targets(w, node, t) -> list:
    """What a target row names at a node: [(target id, the parcel it is on)]. A field with a standing crop; a herd at a parcel (not
    on the road, not led); a building whose store holds one of the row's items; a parcel of the row's covers holding its stock."""
    what = t.get("what", "crop") if isinstance(t, dict) else t
    if what == "crop":
        return [(pid, pid) for pid in _fields(w, node)]
    if what == "herd":
        return [(hid, h["parcel"]) for hid, h in sorted(w.s["herds"].items()) if h.get("node") == node and h.get("parcel")
                and not h.get("with") and HG.head(h) > 0]
    if what in ("items", "hens"):
        items = _items_of(t.get("items", ["hen"])) if isinstance(t, dict) else ["hen"]
        return [(bid, b["parcel"]) for bid, b in sorted(w.s["buildings"].items()) if b.get("node") == node and b.get("stock")
                and any(float((w.s["containers"].get(b["stock"], {}).get("goods") or {}).get(i, 0)) >= 1 for i in items)]
    if what == "res":
        return [(pid, pid) for pid, par in sorted(w.s["parcels"].items()) if par["node"] == node and par["cover"] in (t.get("covers") or [])
                and float(((par.get("res") or {}).get(t["res"]) or {}).get("S", 0)) > 1.0]
    if what == "left out":                                                # food left out at a house's door (brief 4 §4.1), and
        return [(cid, w.s["buildings"][c.get("door") or c["in"]]["parcel"])  # a rack inside, reached as the store is (4c §6.2)
                for cid, c in WVE._left_out(w, node) + WVE._racks_in(w, node)]
    if what == "carcass":                                                 # the dead lying open, or shallow for a digger (brief 3 §3)
        return [(cid, c["parcel"]) for cid, c in WCA._dead_at(w, node, t if isinstance(t, dict) else {})]
    return []


def _count(m, st, kind, land, node, ring_i, gather):
    import numpy as np
    idx = [ring_i] if gather != "far" else WL._reach(m, land, node, "far")     # the village's own land too: what the dead draw in (4b §2.5)
    return sum(float(np.asarray(st["pop"][kind])[i]) * float(m.km2[i]) for i in idx)


def _answer(rng, g, np_, scare, bold=0.0):
    """D2-198: whether a harmless scare (or the dog) turns the group tonight, and what it learns; a bold group (hungry, in snow, in
    the rut) turns that much less."""
    ans = np_["answer"]
    harm = (np_.get("harm") or {}).get(scare)
    keep = 1.0 - float(bold)
    if harm:
        turned = rng.random() < float(harm["turn_p"]) * keep
        harmed = turned and rng.random() < float(harm["harm_p"])
        return turned, harmed
    if ans["type"] == "habituate":
        turned = rng.random() < float(ans["turn_p"]) * (1 - float(g["habit"].get(scare, 0.0))) * keep
        if turned:
            g["habit"][scare] = min(1.0, float(g["habit"].get(scare, 0.0)) + float(ans["gain"]))
        return turned, False
    if ans["type"] == "scared_off":
        return rng.random() < float(ans["turn_p"]) * keep, False
    return False, False


SIZE_ORDER = ("tiny", "small", "medium", "large")


def gaps_pass(b, kind) -> bool:
    """Whether a kind gets through a building's own gaps (brief 2 §4): its structure's gaps (wattle and timber small, stone tiny; a
    damaged building one size larger) against the smallest gap the kind passes."""
    from cybertron2.engine.data import RESOURCES
    kg = ((RESOURCES.get(kind) or {}).get("body") or {}).get("gap")
    if kg not in SIZE_ORDER:
        return False
    bg = GAPS["structure"].get(b.get("structure"), "small")
    if b.get("level") is not None:                                         # in levels (brief 4 §3): as built through worn; a size
        lv = int(b["level"])                                               # larger gappy; large (the fox, a dog) holed; anything
        if lv <= 1:                                                        # failing
            return True
        if lv == 2:
            bg = "large"
        elif lv == 3:                                                       # gappy: a size larger, never fox-sized (only holed is)
            bg = SIZE_ORDER[min(SIZE_ORDER.index("small"), SIZE_ORDER.index(bg) + 1)]
    elif int(b.get("condition", 2)) < 2:
        bg = SIZE_ORDER[min(len(SIZE_ORDER) - 1, SIZE_ORDER.index(bg) + int(GAPS["damaged"]))]
    return SIZE_ORDER.index(kg) <= SIZE_ORDER.index(bg)


def _fenced(w, pid, np_, rng, kind=None) -> bool:
    """A fence round the parcel keeps the group out by its level (FENCES' through, as for herds), a leaping kind more often over; a
    kind small enough for its gaps passes any fence (brief 2 §4)."""
    from cybertron2.engine.data import FENCES, RESOURCES
    if ((RESOURCES.get(kind) or {}).get("body") or {}).get("gap") in ("tiny", "small"):
        return False
    fc = (w.s["parcels"].get(pid) or {}).get("fence") or {}
    if not fc.get("built") or fc.get("kind") not in FENCES or int(fc.get("level", 0)) <= 0:
        return False
    through = float(FENCES[fc["kind"]]["through"].get(int(fc["level"]), 1.0)) * float(np_.get("fence", 1.0))
    return rng.random() >= min(1.0, through)


def _raid(w, g, np_, kind, t, tgt, parcel, scare, rng) -> dict:
    """What a group does at its target when nothing turns it, by the target row: eats and tramples a field, kills a beast of a herd,
    takes from a store (hens, grain, hay: a door shut keeps most out), strips a parcel's stock (bark and young growth)."""
    from cybertron2.engine import things as TH
    from cybertron2.engine.data import TECHNIQUES
    node = g["node"]
    what = t.get("what", "crop")
    met = float(np_["met_share"]) if scare is not None else 1.0
    if what == "crop":
        share = min(0.5, float(t.get("trample", 0.0)) * g["n"] * met)
        fb = (getattr(w, "_flock_budget", None) or {}).get(node) if np_.get("flock") else None
        if fb is not None:                                                # a flock eats its night's part here (brief 4 §4.3)
            here_left = sum(float(c.get("left", 0.0)) for _, _, c in FM.standing(w.s["parcels"][tgt]))
            share = min(share, fb["qty"] / here_left) if here_left > 1e-9 else 0.0
        lost = 0.0
        for hd, _, c in FM.standing(w.s["parcels"][tgt]):
            q = round(float(c.get("left", 0.0)) * share, 4)
            if c.get("area_left", 0) > 1e-6 and q > 1e-9:
                w.apply("reap", node, parcel=tgt, qty=q, **({"holder": hd} if hd is not None else {}))
                lost += q
        if fb is not None:
            fb["qty"] = max(0.0, fb["qty"] - lost)
        return {"lost": round(lost, 4)}
    if what == "herd":
        h = w.s["herds"][tgt]
        role = next((r for r in ("young", "cows", "oxen", "bulls") if int(h.get(r, 0)) > 0), None)
        if role is None:
            return {"killed": None}
        HG.lose(w, node, tgt, role)
        TH.leave_carcass(w, node, HG.ROLE_WORD[role][0], h["name"], [c["claimant"] for c in w.claims_on(("herd", tgt))], "killed",
                         TECHNIQUES["slaughter"]["yield"]["gives"][role], parcel=parcel, by=kind)
        w.event(node, "herd", f"a {HG.ROLE_WORD[role][0]} of {h['name']} was killed in the night", about=[f"herd:{tgt}"], salience=0.6,
                tags=["animals", "danger"])
        return {"killed": role}
    if what == "left out":                                                # food at a door: taken as it lies (brief 4 §4.1)
        c = w.s["containers"].get(tgt) or {}
        took = 0.0
        if c.get("in") in w.s["buildings"] and not _gets_in(w, c["in"], kind, rng):   # inside: only as into the store (4c §6.2)
            return {"took": 0}
        for item in LEFT_OUT["items"]:
            q = float((c.get("goods") or {}).get(item, 0.0))
            if q > 1e-9:
                k = round(q * min(1.0, float(t.get("share", 0.5)) * met), 4)
                w.apply("destroy", node, src=tgt, item=item, qty=k, why=f"taken by {WL._a(kind)}")
                took += k
        return {"took": round(took, 4)}
    if what == "carcass":                                                 # the dead: eat a share by the group's size (brief 3 §3)
        c = w.s["containers"].get(tgt)
        if not c:
            return {"ate": 0.0}
        out = {}
        if c.get("depth") == "shallow" and c.get("dug") is None:          # a shallow grave dug open: what is left of it lies open
            DE.dug_open(w, node, tgt, w.d)
            w.event(node, "death", f"something dug into the grave at {TH.parcel_name(w, c)} in the night", about=[f"parcel:{parcel}"],
                    salience=0.5, tags=["animals", "death"])
            out["dug"] = True
        ate = TH.eat_flesh(w, tgt, float(t.get("eat", 1.0)) * g["n"] * met, f"eaten by {WL._a(kind)}")
        if t.get("cache") and ate > 0:                                    # a bear covers its find and lies up near (brief 3 §3)
            lo, hi = t["cache"]
            DE.cached(w, node, tgt, kind, w.d + int(lo + rng.random() * (int(hi) - int(lo) + 1)))
        g["fed_at"] = {"node": node, "day": w.d}
        herd_rows = [r for r in (np_.get("targets") or []) if r.get("what") == "herd"]
        if herd_rows and ate > 0:                                         # the herd seen from the dead: remembered (brief 4 §4.5)
            from cybertron2.engine import layout as LY
            herds = _targets(w, node, {"what": "herd"})
            if herds:
                cp = (w.s["containers"].get(tgt) or {}).get("parcel")
                hid, hp = min(herds, key=lambda x: (LY.steps(w, cp, x[1]) if cp and LY.steps(w, cp, x[1]) is not None else 99, x[0]))
                g["seen_herd"] = {"hid": hid, "parcel": hp, "day": w.d}
        return {"ate": round(ate, 4), **out}
    if what in ("items", "hens"):
        b = w.s["buildings"][tgt]
        if t.get("door", False) and not _gets_in(w, tgt, kind, rng):
            return {"took": 0}
        goods = w.s["containers"][b["stock"]].get("goods") or {}
        took = 0.0
        for item in _items_of(t.get("items")):
            have = float(goods.get(item, 0))
            if have <= 0:
                continue
            if t.get("heads"):                                                # beasts of a kind: a few, or once in, all
                k = min(have, have if rng.random() < float(t.get("all_p", 0.0)) else float(t["heads"]))
                k = float(int(k))
            else:
                k = round(have * min(0.5, float(t.get("share", 0.01)) * g["n"] * met), 4)
            if k >= (1 if t.get("heads") else 1e-4):
                w.apply("destroy", node, src=b["stock"], item=item, qty=k, why=f"taken by {WL._a(kind)}")
                took += k
        return {"took": round(took, 4), **({"hens": took} if "hen" in _items_of(t.get("items")) else {})}
    if what == "res":
        r = w.s["parcels"][tgt]["res"][t["res"]]
        q = round(float(r["S"]) * min(0.3, float(t.get("share", 0.003)) * g["n"] * met), 4)
        if q > 1e-6:
            w.apply("draw", node, parcel=tgt, key=t["res"], qty=q)
        return {"stripped": q}
    return {}


def _gets_in(w, bid, kind, rng) -> bool:
    """Whether a kind that comes for what is inside a house gets in tonight: through its gaps (a holed house for a fox, brief 4 §3),
    else by the door, seldom when shut up for the night, often when left (D2-207)."""
    shut = int(((w.s["wild"].get("shut") or {}).get(bid) or {}).get("day", -9)) == w.d
    passes = gaps_pass(w.s["buildings"][bid], kind)                         # the building's own gaps against the kind's (§4)
    return rng.random() < (0.9 if passes else (0.02 if shut else 0.6))


def rng_l(w, gid) -> float:
    return w.rng("wild-leader", gid, w.d).random()


def _did(res) -> bool:
    return res.get("lost", 0) > 1e-6 or bool(res.get("killed")) or res.get("took", 0) > 0 or res.get("stripped", 0) > 1e-6 \
        or res.get("ate", 0) > 1e-6


RANGE_PICK = {"memory": 3.0}    # a ranging group's pull to the village it remembers (raided unopposed, a herd seen; calibrate, 4c);


def _raidable(w, node) -> bool:
    """Whether a node has anything a group could come for (brief 4c §7.2): a herd out, a field with a standing crop, a store with
    goods in it, the dead lying open. Only such a node is a village to a ranging group, and to the generator's check."""
    from cybertron2.engine import things as TH
    if any(h.get("node") == node and h.get("parcel") and not h.get("with") and HG.head(h) > 0 for h in w.s["herds"].values()):
        return True
    if _fields(w, node):
        return True
    if any(b.get("node") == node and b.get("stock") and any(float(q) > 0 for q in ((w.s["containers"].get(b["stock"]) or {}).get("goods")
                                                                                 or {}).values()) for b in w.s["buildings"].values()):
        return True
    return bool(TH.open_dead(w, node))


def _range_km2(m, kind) -> float:
    """The land a kind's group ranges over (brief 4c §7.2: `range_km2` on the kind's group); 0 for a group tied to one node."""
    return float(((m.kinds.get(kind) or {}).get("group") or {}).get("range_km2") or 0.0)


def _range_geom(m, km2):
    """A range of km2 about each area's centre, from the areas' positions (brief 4c §7.2): W[c, i] the share of area i inside the
    range centred on area c (each area taken as a disc of its own size about its centre, the range as a disc of km2), D[c, i] the
    distance between their centres (km), and the range's radius. None for a land without positions."""
    import numpy as np
    cache = m.__dict__.setdefault("_ranges", {})
    if km2 in cache:
        return cache[km2]
    areas = [m.land["areas"][a] for a in m.ids]
    if not areas or any("xy_km" not in a for a in areas):
        cache[km2] = None
        return None
    xy = np.array([a["xy_km"] for a in areas], dtype=float)
    D = np.hypot(xy[:, None, 0] - xy[None, :, 0], xy[:, None, 1] - xy[None, :, 1])
    R = math.sqrt(float(km2) / math.pi)
    r = np.sqrt(np.maximum(np.asarray(m.km2, float), 1e-12) / math.pi)[None, :] * np.ones_like(D)
    inner = np.pi * np.minimum(R, r) ** 2                                  # one disc inside the other
    d = np.maximum(D, 1e-9)
    with np.errstate(invalid="ignore"):
        a1 = r ** 2 * np.arccos(np.clip((d ** 2 + r ** 2 - R ** 2) / (2 * d * r), -1, 1))
        a2 = R ** 2 * np.arccos(np.clip((d ** 2 + R ** 2 - r ** 2) / (2 * d * R), -1, 1))
        a3 = 0.5 * np.sqrt(np.clip((-d + r + R) * (d + r - R) * (d - r + R) * (d + r + R), 0, None))
    lens = a1 + a2 - a3
    ov = np.where(D >= R + r, 0.0, np.where(D <= np.abs(R - r), inner, lens))
    W = np.clip(ov / (np.pi * r ** 2), 0.0, 1.0)
    cache[km2] = (W, D, R)
    return cache[km2]


def _adults(m, st, kind):
    """A kind's heads by area, the year's young left out until the next births (brief 4c §7.1: `yearling`, kept by the ecology for
    a ranging kind: born on the births' day, an area's losses taken off them first)."""
    import numpy as np
    pop = np.asarray(st["pop"][kind], float)
    y = (st.get("yearling") or {}).get(kind)
    if y is not None and len(y) == m.n:
        pop = np.maximum(pop - np.asarray(y, float), 0.0)
    return pop * np.asarray(m.km2, float)


def range_count(m, st, kind, node, land) -> float:
    """The adults of a ranging kind within its range of a node's site (the generator's check and the traces, brief 4c §7.3)."""
    geo = _range_geom(m, _range_km2(m, kind))
    aid = (land.get("home") or {}).get(node)
    if geo is None or aid not in m.ids:
        return 0.0
    return float((_adults(m, st, kind) * geo[0][m.ids.index(aid)]).sum())


def within_range(w) -> dict:
    """For each village (a node with something to come for, `_raidable`), the whole-counted kinds that come near people for their
    beasts, stores or dead (not the fields alone) and could reach it: the grown heads within a ranging kind's range of its site (brief 4c §7.2), or
    within a node-bound kind's reach, against the least group (the generator's check, §7.3).
    {village name: {kind: {"heads", "least", "range_km2" or "reach"}}}."""
    if not WL.on(w) or not (w.s.get("wild") or {}).get("state"):
        return {}
    m, st, land = WL.model(w), w.s["wild"]["state"], w.s["wild"]["land"]
    ix = {a: i for i, a in enumerate(m.ids)}
    rings = {a["node"]: ix[aid] for aid, a in land["areas"].items() if a["kind"] == "ring"}
    homes = sorted(nd for nd in rings if _raidable(w, nd))                # a village: a node with something to come for
    out = {}
    for node in homes:
        row = {}
        for kind in m.names:
            np_, spec = WL._near(kind), m.kinds[kind]
            if not np_ or spec.get("count") != "whole" or np_.get("flock") \
                    or all(t.get("what", "crop") in ("crop", "res") for t in np_.get("targets") or []):   # beasts, not the fields alone
                continue
            least = int(((spec.get("group") or {}).get("size") or [2, 10])[0])
            km2 = _range_km2(m, kind)
            if km2 > 0 and _range_geom(m, km2) is not None:
                row[kind] = {"heads": round(range_count(m, st, kind, node, land), 2), "least": least, "range_km2": km2}
            else:
                row[kind] = {"heads": round(_count(m, st, kind, land, node, rings[node], np_.get("gather")), 2), "least": least,
                             "reach": np_.get("gather") or "ring"}
        out[w.s["nodes"][node].get("name", node)] = row
    return out


def _leader(w, g, gid, kind, count, new) -> float:
    """A group's leader, named on demand (D2-195), and what it does to the drive."""
    ld = LEADERS.get(kind)
    if new and ld and count >= float(ld["least"]) and rng_l(w, gid) < float(ld["p"]):
        g["leader"] = {"name": ld["name"], "alive": True}
    if ld and (g.get("leader") or {}).get("alive"):
        return float(ld["drive"])
    if ld and (g.get("leader") or {}).get("died") is not None and w.d - int(g["leader"]["died"]) <= int(ld["dead"]["days"]):
        return float(ld["dead"]["drive"])
    return 1.0


def _rows_at(w, node, np_, ef) -> list:
    """A kind's target rows in season at a village tonight, the dead weighted by their pull there."""
    rows = [t for t in list(np_["targets"]) + ef["targets"] if WL._season_window(w, w.d, t["seasons"])]
    return [dict(t, attr=float(t["attr"]) * WCA._carcass_pull(w, node, t)) if t.get("what") == "carcass" else t for t in rows]


def _groups(w, m, st) -> dict:
    """Whole-counted kinds with a group near a village: condense from the land around (the ring, or for a pack the land beyond),
    set out on a drive from the area's hunger and the kind's conditions (frost, snow, the mast, the rut: kinds.WHEN), leave traces on
    the way, raid their target (a field, a herd, a store, a parcel's stock) unless a fence keeps them out, a watch at the gap they use
    meets them, or a watch or a dog turns them by the kind's answer to scares (D2-198), and remember. A kind that ranges (its group's
    `range_km2`, brief 4c §7.2) condenses its adults over the range of its densest area that takes in a village, one group wherever it
    raids, and sets out for one of the villages in its range by what draws it there, how far it is and what it remembers."""
    import copy
    import numpy as np
    wild = w.s["wild"]
    groups = copy.deepcopy(wild.get("groups") or {})
    traces = {pid: [t for t in lst if w.d - int(t["day"]) <= 3] for pid, lst in copy.deepcopy(wild.get("traces") or {}).items()}
    traces = {pid: lst for pid, lst in traces.items() if lst}
    watch = {pid: v for pid, v in (wild.get("watch") or {}).items() if int(v.get("day", -9)) == w.d}
    out = {}
    land = wild["land"]
    ix = {a: i for i, a in enumerate(m.ids)}
    rings = {a["node"]: ix[aid] for aid, a in land["areas"].items() if a["kind"] == "ring"}

    def night_of(gid, g, node, ri, kind, np_, ef, rows, attr, hunger, lmul, rng, knows_here=True):
        """One group's night at a village: the raid it is ready for, its lead at the wood's edge, or whether it sets out (D2-197,
        D2-198); `knows_here`: whether the village is where it last raided (a ranging group's memory, brief 4c §7.2)."""
        if g["pos"] == "ready" and w.d >= g["raid"]:
            g["pos"] = "home"
            t = dict(g.get("trow") or {"what": g.get("what") or "crop"})
            t.setdefault("what", "crop")
            tg = dict(_targets(w, node, t))
            tgt = g["target"] if g["target"] in tg else (next(iter(tg)) if tg else None)
            if tgt is None:
                return

            def attempt(tgt, first=True):
                """One target tonight: met at its gap, kept out by a fence, turned by a scare, or raided (D2-198)."""
                parcel = tg[tgt]
                gap = _edge_of(w, parcel)
                seen = watch.get(parcel)
                scare = seen.get("scare") if seen else None
                if scare is None and t.get("what") == "herd" and w.s["herds"][tgt].get("watched") == w.d:
                    scare = "herding"                                      # people with the herd: a watch of a kind
                if scare is None and t.get("what") in ("items", "hens") and (w.s["buildings"][tgt].get("fittings") or {}).get("dog"):
                    scare = "dog"
                if gap != parcel and watch.get(gap):                       # met at the gap they come through (L3)
                    gw = watch[gap]
                    g["rest"] = w.d + int(np_["answer"].get("rest", np_["answer"].get("off_days", 2)))
                    if rng.random() < 0.3:
                        g["wary"], g["habit"] = w.d + int(np_["wary_after_harm"]), {}
                    _trace(traces, gap, kind, "turned", w.d, g["n"], gw.get("scare"), gw.get("by"))
                    return {"at": tgt, "what": t.get("what"), "turned": True, "scare": gw.get("scare"), "gap": True}, gap
                if t.get("what") in ("crop", "herd", "res") and _fenced(w, parcel, np_, rng, kind):
                    _trace(traces, parcel, kind, "turned", w.d, g["n"], "fence", None)
                    return {"at": tgt, "what": t.get("what"), "turned": True, "scare": "fence"}, gap
                if scare is not None:
                    turned, harmed = _answer(rng, g, np_, scare, ef["bold"])
                    if harmed:
                        g["wary"], g["habit"] = w.d + int(np_["wary_after_harm"]), {}
                    if turned:
                        g["rest"] = w.d + int(np_["answer"].get("rest", np_["answer"].get("off_days", 2)))
                        _trace(traces, parcel, kind, "turned", w.d, g["n"], scare, (seen or {}).get("by"))
                        return {"at": tgt, "what": t.get("what"), "turned": True, "scare": scare}, gap
                words = _raid_words(w, t, tgt)                             # before the raid: what it names (signs pass)
                res = _raid(w, g, np_, kind, t, tgt, parcel, scare, rng)
                tr = ("raid" if _did(res) else "tried") + (f":{t['sign']}" if t.get("sign") and _did(res) else "")
                _trace(traces, parcel, kind, tr, w.d, g["n"], scare, (seen or {}).get("by"), **(words if _did(res) else {}))
                return {"at": tgt, "what": t.get("what"), "turned": False, "scare": scare, **res}, gap

            probe = int(t.get("probe") or 0) if t.get("what") in ("items", "hens") else 0
            if probe:                                                       # the lapse probe (D2-207, brief 2 §2): the doors of
                order = sorted(tg, key=lambda b: (b != g.get("target"), w.rng("wild-probe", w.d, gid, b).random()))   # the hamlet,
                res, tried = None, []                                       # the one it fed at first, then the rest, keyed
                for b in order[:probe]:
                    r, _ = attempt(b)
                    tried.append(b)
                    res = res or r
                    if not r.get("turned") and _did(r):
                        res = r
                        g["target"], g["parcel"] = b, tg[b]
                        g["found"] = w.d
                        break
                out[gid] = dict(res or {}, tried=tried)
                return
            res, gap = attempt(tgt)
            if not res.get("turned"):
                g["found"] = w.d
            elif np_.get("displace"):                                       # turned: one more target the same night, the
                near = [(b, WL.layout_steps(w, gap, p)) for b, p in tg.items()  # nearest unwatched one from the edge it came out of
                        if b != tgt and p != tg[tgt] and not watch.get(p)]  # (D2-207, brief 2 §2)
                near = [(b, d) for b, d in near if d is not None]
                if near:
                    b2 = min(near, key=lambda x: (x[1], x[0]))[0]
                    res2, _ = attempt(b2, first=False)
                    res = dict(res, displaced_to=b2, then=res2)
                    if not res2.get("turned"):
                        g["target"], g["parcel"], g["found"], g["rest"] = b2, tg[b2], w.d, -1
            out[gid] = res
        elif g["pos"] == "edge":
            if rng.random() < float(np_["lead_sign_p"]):
                _trace(traces, _edge_of(w, g.get("parcel") or g.get("target")), kind, "edge", w.d, g["n"])
            if w.d - g["t"] >= int(np_["lead_nights"]) - 1:
                g["pos"], g["raid"] = "ready", w.d + 1
        elif g["pos"] == "home" and w.d >= g["rest"] and w.d >= g["wary"] and attr > 0:
            fed = g.get("fed_at") or {}                                    # fed at the dead here lately: bolder, and any of its
            spill = fed.get("node") == node and 0 <= w.d - int(fed.get("day", -99)) <= int(CARCASS_PULL["spill_nights"])   # rows
            trow = max(rows, key=lambda t: t["attr"])
            sh = g.get("seen_herd") or {}
            herd_row = next((t for t in rows if t.get("what") == "herd"), None)
            if spill and herd_row and sh and w.d - int(sh["day"]) <= int(np_["memory_days"]) \
                    and sh["hid"] in dict(_targets(w, node, herd_row)):
                trow = herd_row                                            # back for the herd seen from the dead (brief 4 §4.5)
                g["target"], g["found"] = sh["hid"], int(sh["day"])
            elif spill:                                                    # (brief 3 §3: the fox at the dead calf tries the hens)
                live = [t for t in rows if t["attr"] > 0 and _targets(w, node, t)]
                if live:
                    u, acc = rng.random() * sum(t["attr"] for t in live), 0.0
                    for t in live:
                        acc += t["attr"]
                        if u < acc:
                            trow = t
                            break
            tg = _targets(w, node, trow)
            if not tg:
                return
            lw = WL.learned(float(((st.get("wary") or {}).get(kind) or [0.0] * m.n)[ri]))   # hunted game is less bold (4b §2.1)
            p = min(1.0, attr * (float(np_["drive"]["base"]) + float(np_["drive"]["hunger"]) * hunger) * ef["drive"] * lmul
                    * (float(CARCASS_PULL["spill_drive"]) if spill else 1.0) / (1.0 + float(WARY["raid"]) * lw))
            knows = knows_here and 1 <= w.d - int(g["found"]) <= int(np_["memory_days"])
            if knows:
                p = max(p, float(np_["return_p"]) * attr)
            if rng.random() < p:
                if trow.get("pick") == "most":                             # a flock lands where the most of its crop stands (§3)
                    tg = sorted(tg, key=lambda x: -sum(float(c.get("left", 0.0)) for _, _, c in FM.standing(w.s["parcels"][x[1]])))
                pick = tg[0] if (g.get("target") in dict(tg) or rng.random() < 0.75) else tg[int(rng.random() * len(tg))]
                if g.get("target") in dict(tg) and knows:
                    pick = (g["target"], dict(tg)[g["target"]])
                g["target"], g["parcel"], g["what"], g["trow"] = pick[0], pick[1], trow.get("what", "crop"), {"what": "crop", **trow}
                if knows:
                    g["pos"], g["raid"] = "ready", w.d + 1                  # straight back; the damage was the sign
                else:
                    g["pos"], g["t"] = "edge", w.d
                    if rng.random() < float(np_["lead_sign_p"]):
                        _trace(traces, _edge_of(w, pick[1]), kind, "edge", w.d, g["n"])
    ranging = {}                                                          # kinds whose groups range over several areas (4c §7.2)
    for kind in m.names:
        np_, spec = WL._near(kind), m.kinds[kind]
        if np_ and spec.get("count") == "whole" and not np_.get("flock") and _range_km2(m, kind) > 0:
            geo = _range_geom(m, _range_km2(m, kind))
            if geo is not None:                                           # a hand-made land without positions: as before
                ranging[kind] = geo
    for node, ri in sorted(rings.items()):
        for kind in m.names:
            np_ = WL._near(kind)
            spec = m.kinds[kind]
            if not np_ or (spec.get("count") != "whole" and not np_.get("flock")):   # a flock of a counted-by-density kind (D2-207)
                continue
            if kind in ranging:
                continue
            gid = f"{kind}@{node}"
            ef = WL.effects(w, node, kind, m, st, ri)
            count = _count(m, st, kind, land, node, ri, np_.get("gather"))
            lo, hi = np_.get("flock") or (spec.get("group") or {}).get("size", [2, 10])
            lo = 1 if ef["lone"] else lo
            if count < lo:
                groups.pop(gid, None)
                continue
            new = gid not in groups
            g = groups.get(gid) or {"kind": kind, "node": node, "pos": "home", "t": -1, "raid": -1, "found": -99, "habit": {},
                                    "wary": -1, "rest": -1, "target": None, "what": None}
            lmul = _leader(w, g, gid, kind, count, new)
            g["n"] = int(np.clip(round((0.3 if np_.get("gather") != "far" else 0.6) * count), lo, hi))
            groups[gid] = g
            rng = w.rng("wild-group", w.d, gid)
            if np_["answer"]["type"] == "habituate":
                dec = float(np_["answer"]["decay"])
                g["habit"] = {k: max(0.0, v - dec) for k, v in g["habit"].items() if v > dec}
            rows = _rows_at(w, node, np_, ef)
            attr = max([t["attr"] for t in rows] or [0.0])
            hunger = 1.0 - float(np.asarray(st["cond"][kind])[ri])
            night_of(gid, g, node, ri, kind, np_, ef, rows, attr, hunger, lmul, rng)
    homes = {nd: ix[aid] for nd, aid in sorted((land.get("home") or {}).items()) if nd in rings and aid in ix
             and ranging and _raidable(w, nd)}                            # a village: a node with something to come for (4c §7.2)
    for kind in [k for k in m.names if k in ranging]:                     # groups that range (brief 4c §7.2)
        W, D, R = ranging[kind]
        np_, spec = WL._near(kind), m.kinds[kind]
        lo0, hi = (spec.get("group") or {}).get("size", [2, 10])
        adults = _adults(m, st, kind)
        efs = {}

        def ef_at(nd, kind=kind):
            if nd not in efs:
                efs[nd] = WL.effects(w, nd, kind, m, st, rings[nd])
            return efs[nd]

        hn = list(homes)
        hd = D[:, [homes[nd] for nd in hn]] if hn else np.zeros((m.n, 0))
        near_v = [sorted((nd for j, nd in enumerate(hn) if hd[c, j] <= R), key=lambda nd, c=c: (D[c, homes[nd]], nd)) for c in range(m.n)]
        lo_c = np.array([1 if near_v[c] and ef_at(near_v[c][0])["lone"] else lo0 for c in range(m.n)], dtype=float)
        avail = np.ones(m.n)
        packs = []
        for gid in sorted(k for k, g in groups.items() if g.get("kind") == kind):
            g = groups[gid]
            if g.get("range") in ix:
                c = ix[g["range"]]
            elif g.get("node") in rings:                                  # a group from before ranging: its ring is the centre
                c = rings[g["node"]]
                g.setdefault("found_at", g["node"])
            else:
                groups.pop(gid, None)
                continue
            share = np.minimum(avail, W[c])
            count = float((adults * share).sum())
            if count < lo_c[c]:                                           # (with nothing to come for in range, it waits)
                groups.pop(gid, None)
                continue
            avail = avail - share
            packs.append((gid, c, count, share, False))
        km2 = np.asarray(m.km2, float)
        while len(packs) < len(rings):                                    # new groups: over the range of the densest area left, with a
            dens = adults * avail / np.maximum(km2, 1e-12)                # village in it, that holds a group
            c = next((int(c) for c in np.argsort(-dens, kind="stable") if dens[c] > 0 and near_v[c]
                      and float((adults * np.minimum(avail, W[c])).sum()) >= lo_c[c]), None)
            if c is None:
                break
            nd = m.nodes[c] if m.nodes[c] in rings else near_v[c][0]
            gid = f"{kind}@{nd}" if f"{kind}@{nd}" not in groups else f"{kind}@{nd}~{m.ids[c]}"
            if gid in groups:
                break
            share = np.minimum(avail, W[c])
            avail = avail - share
            groups[gid] = {"kind": kind, "node": near_v[c][0], "pos": "home", "t": -1, "raid": -1, "found": -99, "habit": {},
                           "wary": -1, "rest": -1, "target": None, "what": None}
            packs.append((gid, c, float((adults * share).sum()), share, True))
        for gid, c, count, share, new in sorted(packs):
            g = groups[gid]
            lo = int(lo_c[c])
            g["range"], g["villages"] = m.ids[c], near_v[c]
            lmul = _leader(w, g, gid, kind, count, new)
            g["n"] = int(np.clip(round(count), lo, hi))
            rng = w.rng("wild-group", w.d, gid)
            if np_["answer"]["type"] == "habituate":
                dec = float(np_["answer"]["decay"])
                g["habit"] = {k: max(0.0, v - dec) for k, v in g["habit"].items() if v > dec}
            cw = adults * share                                           # the range's hunger: its adults' condition
            hunger = float((cw * (1.0 - np.asarray(st["cond"][kind], float))).sum() / max(cw.sum(), 1e-12))
            found = g["found"]
            if g["pos"] == "home":
                if w.d < g["rest"] or w.d < g["wary"]:
                    continue
                cands = []                                                # where it sets out for: by what draws it there, how far, and
                for v in near_v[c]:                                       # what it remembers
                    rows = [t for t in _rows_at(w, v, np_, ef_at(v)) if t["attr"] > 0 and _targets(w, v, t)]
                    if not rows:
                        continue
                    a = max(t["attr"] for t in rows)
                    sh = g.get("seen_herd") or {}
                    mem = (g.get("found_at") == v and 1 <= w.d - int(g["found"]) <= int(np_["memory_days"])) or (
                        sh and w.d - int(sh["day"]) <= int(np_["memory_days"]) and (w.s["herds"].get(sh["hid"]) or {}).get("node") == v)
                    cands.append((v, a * math.exp(-float(D[c, homes[v]]) / R) * (float(RANGE_PICK["memory"]) if mem else 1.0), rows, a))
                if not cands:
                    continue
                u, acc = rng.random() * sum(x[1] for x in cands), 0.0
                pick = cands[-1]
                for x in cands:
                    acc += x[1]
                    if u < acc:
                        pick = x
                        break
                v, _, rows, attr = pick
                g["node"] = v
            else:
                v = g["node"] if g.get("node") in rings else (near_v[c] or [None])[0]
                if v is None:
                    continue
                rows = _rows_at(w, v, np_, ef_at(v))
                attr = max([t["attr"] for t in rows] or [0.0])
            night_of(gid, g, v, rings[v], kind, np_, ef_at(v), rows, attr, hunger, lmul, rng, knows_here=g.get("found_at") == v)
            if g["found"] != found:
                g["found_at"] = g["node"]
    for pid, v in sorted(watch.items()):                                 # a watch nothing came to: a quiet night
        if not any(t["day"] == w.d and t["what"].split(":")[0] in ("turned", "raid", "tried") for t in traces.get(pid, [])):
            _trace(traces, pid, None, "watched", w.d, 0, v.get("scare"), v.get("by"))
    place = m.nodes[0]
    kept = {pid: v for pid, v in (wild.get("watch") or {}).items() if int(v.get("day", -9)) >= w.d}
    if kept != (wild.get("watch") or {}):
        w.apply("set_wild", place, path=["watch"], value=kept)
    shut = {b: v for b, v in (wild.get("shut") or {}).items() if int(v.get("day", -9)) >= w.d}
    if shut != (wild.get("shut") or {}):
        w.apply("set_wild", place, path=["shut"], value=shut)
    if groups != (wild.get("groups") or {}):
        w.apply("set_wild", place, path=["groups"], value=groups)
    if traces != (wild.get("traces") or {}):
        w.apply("set_wild", place, path=["traces"], value=traces)
    return out


def shut(here) -> str:
    """Shutting up one's house and store for the night (the doors wedged, the gaps stopped): whatever comes for what is inside, a fox
    for the hens or a sounder for the grain, finds it shut (a target row's `door`)."""
    homes = [b for b in here._w.homes(here.name) if here._w.s["buildings"][b].get("stock")]
    if not homes:
        return "You have no store to shut up."
    for b in homes:
        here.apply("set_wild", path=["shut", b], value={"day": here.day, "by": here.name})
    hens = any(float((here._w.s["containers"].get(here._w.s["buildings"][b]["stock"], {}).get("goods") or {}).get("hen", 0)) >= 1 for b in homes)
    return "You shut " + ("the hens and " if hens else "") + "the store up for the night, the doors wedged and the gaps stopped."


def pick_scare(here, y, a=None) -> dict:
    """A guard's scare (D2-204): the one named with `looking for`, else the first of the method's scares one has (wood for a fire, clappers
    or a horn to hand, a dog at home)."""
    from cybertron2.engine import knowledge as KN
    from cybertron2.engine.here import Refused
    want = str((a or {}).get("looking for") or "").strip().lower()
    scares = y.get("scares") or []
    named = [s for s in scares if want and (want in s["names"] or want == s["scare"])]

    def have(s):
        if s.get("home_fittings"):
            return any(any(here._w.s["buildings"][b]["fittings"].get(f) for f in s["home_fittings"]) for b in here._w.homes(here.name)
                       if here._w.s["buildings"][b]["node"] == here.node)
        return all(KN.available(here, i) + 1e-9 >= float(q) for i, q in (s.get("uses") or {}).items())
    if named:                                                             # the scare one named, or why not
        s = named[0]
        if have(s):
            return s
        if s.get("home_fittings"):
            raise Refused(f"a watch with {s['with']} needs a dog at home, and you keep no dog")
        raise Refused(f"a watch with {s['with']} needs " + ", ".join(f"{q:g} {i}" for i, q in s["uses"].items()) + " to hand")
    for s in scares:
        if have(s):
            return s
    raise Refused("you have nothing to scare them off with: wood for a fire, clappers, a horn, or a dog at home")


def watch(here, pid, y, place_name, a=None) -> str:
    """A night watch over a field with a scare (the method's scares, or an older row's own): read by the night's groups (D2-198)."""
    if y.get("scares"):
        y = {**y, **pick_scare(here, y, a)}
    if y.get("burns"):                                                    # a fire burns its wood (one-off 2 in 02zq)
        from cybertron2.engine import acting as AC
        AC.consume(here, y["burns"])
    here.apply("set_wild", path=["watch", pid], value={"day": here.day, "by": here.name, "scare": y["scare"]})
    here.today().setdefault("night_watch", {})[here.name] = pid           # D2-21: the night given up, more food, tired tomorrow
    return f"You set yourself to watch {place_name} tonight with {y.get('with', y['scare'])}, and will lose the night's sleep."
