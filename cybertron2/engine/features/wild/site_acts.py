"""The wild's acts at its sites: working a site, den work, and gathering the young (moved from layer.py).
"""
from __future__ import annotations

from cybertron2.engine.features.wild.kinds import SITES
from cybertron2.engine.features.wild import hunting as WHU
from cybertron2.engine.data import TECHNIQUES
from cybertron2.engine.features.wild import conditions as WCN
from cybertron2.engine.features.wild import sites as WSI


def site_work(here, key, y, place_name, mult) -> str:
    """Taking from a site (the young from a heronry or rookery, in their season), trapping at a lodge, or breaking a dam."""
    import copy
    w = here._w
    sid, site = next(((k, v) for k, v in sorted((w.s["wild"].get("sites") or {}).items()) if v["parcel"] == key and v["kind"] == y["site"]
                      and v.get("gone") is None), (None, None))
    if site is None:
        return f"There is no {y['site']} at {place_name}."
    site = copy.deepcopy(site)
    sp = SITES[site["kind"]]
    if y["do"] == "take":
        t = sp["take"]
        if not WCN._season_window(w, here.day, t["season"]):
            return f"There are no young in the nests at {place_name} now."
        k = int(min(float(t["most"]), max(1.0, round(float(site["size"]) * 0.15 * mult))))
        k = min(k, int(site["size"]))
        if k < 1:
            return f"You found nothing to take at {place_name}."
        site["size"] = round(float(site["size"]) - k, 2)
        here.apply("create", dst=here.hands, item=t["item"], qty=round(k * float(t["each"]), 2), why="taken from the nests")
        word = f"You took {k} {t['words']} at {place_name}: {round(k * float(t['each']), 2):g} {t['item']}."
    elif y["do"] == "trap":
        if float(site["size"]) < 1:
            return f"There are no beavers left at {place_name}."
        site["size"] = round(float(site["size"]) - 1, 2)
        tr = sp["trap"]
        here.apply("create", dst=here.hands, item=tr["item"], qty=1, why="trapped")
        for it, q in (tr.get("also") or {}).items():
            here.apply("create", dst=here.hands, item=it, qty=float(q), why="trapped")
        if float(site["size"]) < 1:
            site["gone"] = here.day
        word = f"You trapped a beaver at {place_name}: a pelt and the castoreum." + (" That was the last of them." if site.get("gone") is not None else "")
    else:
        if not site.get("dam"):
            return f"The dam at {place_name} is already down."
        WSI._dam(w, sid, site, False)
        site["broken"] = here.day
        word = f"You broke open the beaver dam at {place_name}; the water runs out of the meadow."
    here.apply("set_wild", path=["sites", sid], value=site)
    return word


def _site_at(w, key, homes) -> tuple:
    return next(((k, v) for k, v in sorted((w.s["wild"].get("sites") or {}).items()) if v["parcel"] == key and v.get("gone") is None
                 and SITES[v["kind"]].get("home") in homes), (None, None))


def den_work(here, mind, tech, key, place_name, out, m_skill, y, a) -> tuple:
    """Den work (D2-204): at a lodge, the site's trap; elsewhere a take of the den-dwellers (the fox and her cubs in spring)."""
    sid, site = _site_at(here._w, key, ("lodge",))
    if site is not None:
        from cybertron2.engine import knowledge as KN
        KN.tried(here, mind, tech, True, units=TECHNIQUES[tech]["units"])   # practised here; a take practises in the hunt (4c §3.3)
        return 0.0, site_work(here, key, {"site": site["kind"], "do": "trap"}, place_name, m_skill), ""
    return WHU.take(here, mind, tech, key, place_name, out, m_skill, y, a)


def young(here, key, place_name, mult) -> str:
    """Gathering young (D2-204): the young from whichever colony is at the parcel (a heronry or a rookery), in its season."""
    sid, site = _site_at(here._w, key, ("colony",))
    if site is None:
        return f"There is no heronry or rookery at {place_name}."
    return site_work(here, key, {"site": site["kind"], "do": "take"}, place_name, mult)
