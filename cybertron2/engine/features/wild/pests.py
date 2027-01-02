"""The wild's crop loads as harm on fields: the loads, pest work, a guard against a load, and thinning (moved from layer.py).
"""
from __future__ import annotations

from cybertron2.engine.features.farming import api as FM
from cybertron2.engine.features.wild.kinds import LIGHT
from cybertron2.engine.features.wild.kinds import LOADS
from cybertron2.engine.features.wild.kinds import SITES
from cybertron2.engine.features.wild.methods import LOAD_NAMES
from cybertron2.engine.data import RESOURCES
from cybertron2.engine.features.wild import layer as WL
from cybertron2.engine.errors import Refused


def _loads(w, m, st) -> dict:
    """The loads' harm on each home's fields tonight (crops of a family at an age, a share for each unit of the level over its
    mark, cut by a guard on the field) and what a load feeds (a parcel resource, up to its cap). Hits kept for the signs."""
    lv = (st.get("loads") or {}).get("level") or {}
    guard = {pid: v for pid, v in ((w.s["wild"].get("guard")) or {}).items() if int(v.get("until", -9)) >= w.d}
    hits, fed = {}, {}
    for i, nd in enumerate(m.nodes):
        if not m.home[i]:
            continue
        for k, spec in sorted(LOADS.items()):
            L = float((lv.get(k) or [0.0] * m.n)[i])
            for pid, par in sorted(w.s["parcels"].items()):
                if par["node"] != nd:
                    continue
                rook = 1.0
                se = spec.get("site_eats")                                    # a colony that works the load off near it (brief 2 K1)
                if se:
                    for s_ in (w.s["wild"].get("sites") or {}).values():
                        d_ = WL.layout_steps(w, s_["parcel"], pid) if s_.get("kind") == se["site"] and s_.get("gone") is None else None
                        if d_ is not None and d_ <= int(se["reach"]):
                            rook *= 1 - float(se["share"]) * min(1.0, float(s_["size"]) / float(SITES[se["site"]]["cap"]))
                for h in spec.get("harm_res") or []:                          # a load on a parcel's stock (moles in the hay grass)
                    r = (par.get("res") or {}).get(h["res"])
                    if not r or par["cover"] not in h["covers"]:
                        continue
                    share = min(0.5, float(h["share"]) * max(0.0, L - float(h["over"])))
                    g = guard.get(pid)
                    if g and g.get("load") == k:
                        share *= 1 - float(g["cut"])
                    q = round(float(r["S"]) * share, 4)
                    if q > 1e-6:
                        w.apply("draw", nd, parcel=pid, key=h["res"], qty=q)
                        was = hits.setdefault(pid, {}).get(k, {}).get("lost", 0.0)
                        hits[pid][k] = {"day": w.d, "share": round(share, 4), "lost": round(q + was, 4)}
                for h in spec.get("harm") or []:
                    share = min(0.5, float(h["share"]) * max(0.0, L - float(h["over"]))) * rook
                    g = guard.get(pid)
                    if g and g.get("load") == k:
                        share *= 1 - float(g["cut"])
                    if share <= 1e-6:
                        continue
                    for hd, _, c in FM.standing(w, pid):
                        age = w.d - int(c.get("sown", w.d))
                        q = round(float(c.get("left", 0.0)) * share, 4)
                        if c.get("crop") in h["crops"] and h["age"][0] <= age <= h["age"][1] and c.get("area_left", 0) > 1e-6 and q > 1e-9:
                            w.apply("reap", nd, parcel=pid, qty=q, **({"holder": hd} if hd is not None else {}))
                            was = hits.setdefault(pid, {}).get(k, {}).get("lost", 0.0)
                            hits[pid][k] = {"day": w.d, "share": round(share, 4), "lost": round(q + was, 4)}
            fd = spec.get("feeds")
            if fd and L > float(fd["over"]):
                for pid, par in sorted(w.s["parcels"].items()):
                    r = (par.get("res") or {}).get(fd["res"])
                    if par["node"] == nd and par["cover"] in fd["covers"] and r:
                        q = round(min(float(r["K"]) - float(r["S"]), float(fd["share"]) * (L - float(fd["over"])) * float(r["K"])), 4)
                        if q > 1e-6:
                            w.apply("add_res", nd, parcel=pid, key=fd["res"], qty=q)
                            fed[pid] = round(q, 4)
    place = m.nodes[0]
    old = w.s["wild"].get("hits") or {}
    keep = {pid: {k: v for k, v in ks.items() if w.d - int(v["day"]) <= 1} for pid, ks in old.items()}
    for pid, ks in hits.items():
        keep.setdefault(pid, {}).update(ks)
    keep = {pid: ks for pid, ks in keep.items() if ks}
    if keep != old:
        w.apply("set_wild", place, path=["hits"], value=keep)
    if guard != (w.s["wild"].get("guard") or {}):
        w.apply("set_wild", place, path=["guard"], value=guard)
    return {"hits": hits, "fed": fed}


def guard(here, pid, y, place_name) -> str:
    """A guard on a field against a load (picking slugs by lantern, topping the beans): cuts its harm there for some days."""
    lit = bool(y.get("night")) and here.carried().get(LIGHT["item"], 0.0) >= 1          # work at night by a tallow light (brief 3
    if lit:                                                                               # §5): it does more, and the light is used
        here.apply("destroy", src=here.hands, item=LIGHT["item"], qty=1, why="burned down")
    cut = min(0.95, float(y["cut"]) * (float(LIGHT["night_work"]) if lit else 1.0))
    here.apply("set_wild", path=["guard", pid], value={"load": y["load"], "cut": cut, "until": here.day + int(y["days"]) - 1,
                                                        "by": here.name})
    for k, share in sorted((y.get("thin") or {}).items()):              # it kills some outright: the load on the land falls
        _thin(here, pid, k, float(share))
    return y.get("done", "You worked over {place}.").format(place=place_name) + (" You worked on into the dark by a tallow light." if lit else "")


def _thin(here, pid, load, share) -> None:
    """A load cut on one field: its village's level falls by the share times the field's part of the village's fields."""
    w = here._w
    land = w.s["wild"]["land"]
    m = WL.model(w)
    aid = land.get("home", {}).get(here.node)
    L = (w.s["wild"].get("state") or {}).get("loads") or {}
    if aid not in m.ids or load not in (L.get("level") or {}):
        return
    i = m.ids.index(aid)
    cover = here.parcels()[pid]["cover"]                                 # its part of the village's ground of its kind
    fields = [p for p in here.parcels().values() if p["cover"] == cover]
    part = min(1.0, float(here.parcels()[pid]["size"]) / max(1.0, sum(float(p["size"]) for p in fields)))
    lv = list(L["level"][load])
    lv[i] = round(float(lv[i]) * (1 - share * part), 4)
    here.apply("set_wild", path=["state", "loads", "level", load], value=lv)


def pest(here, key, place_name, a) -> str:
    """Pest work (D2-204): the pest named with `looking for`, else the worst on this field's village's land: its guard row (on the
    load: cut, days, what it kills) as the old rows had it."""
    w = here._w
    crop = [k for k, r in LOADS.items() if r.get("on_crop") and r.get("guard")]
    want = str(a.get("looking for") or "").strip().lower()
    if want:
        named = [k for k in crop if want == k or want in LOAD_NAMES.get(k, ())]
        if not named:
            raider = next((k for k, r in sorted(RESOURCES.items()) if r.get("near_people") and (want.rstrip("s") in k
                           or want in (r.get("taken") or {}).get("family", []))), None)
            if raider:
                raise Refused(f"{a.get('looking for')} are not worked off a crop like a pest: a watch on the field (guard the field) "
                              "or something to scare them keeps them off", code="not_able")
            raise Refused(f"you know of no pest called {a.get('looking for')!r} on a crop", code="unknown")
        load = named[0]
    else:
        m = WL.model(w) if (w.s.get("wild") or {}).get("state") else None
        aid = (w.s["wild"].get("land") or {}).get("home", {}).get(here.node) if m else None
        L = ((w.s["wild"].get("state") or {}).get("loads") or {}).get("level") or {}
        i = m.ids.index(aid) if m and aid in m.ids else None
        par = w.s["parcels"].get(key) or {}
        kinds = {c.get("crop") for _, _, c in (FM.standing(w, key) if key in w.s["parcels"] else [])}

        def fits(k):                                                       # a pest of this ground: of its standing crop, or of
            r = LOADS[k]                                                   # its grass (moles on a meadow)
            return any(set(h.get("crops") or []) & kinds for h in r.get("harm") or []) \
                or any(par.get("cover") in (h.get("covers") or []) for h in r.get("harm_res") or [])
        harm = [k for k in crop if LOADS[k].get("harm") or LOADS[k].get("harm_res")]   # never the ladybirds unasked
        harm = [k for k in harm if fits(k)] or harm                        # the worst of those that harm here
        load = max(harm, key=lambda k: float(L.get(k, [0.0])[i]) if i is not None and k in L else 0.0) if harm else crop[0]
    return guard(here, key, {"load": load, **LOADS[load]["guard"]}, place_name)
