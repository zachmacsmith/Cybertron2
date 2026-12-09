"""The wild's sites as places kinds live: a heronry, a rookery, a beaver lodge and its dam; placing them, their night and their stock (moved from layer.py).
"""
from __future__ import annotations

from cybertron2.engine.owners import parcels as PA
from cybertron2.engine.features.farming import api as FM
from cybertron2.engine.features.wild import switches as SW
from cybertron2.engine.features.waters import api as WA
from cybertron2.engine.features.wild.kinds import REGIMES
from cybertron2.engine.features.wild.kinds import SITES
from cybertron2.engine.features.wild import conditions as WCN


# ---------------------------------------------------------------------- wave 5: sites, individuals, rare regimes
def _site_candidates(w, node, where) -> list:
    out = []
    for pid, par in sorted(w.s["parcels"].items()):
        if par["node"] != node or par["cover"] not in where["covers"]:
            continue
        river = (par.get("land") or {}).get("river") not in (None, "none")
        beside = any((w.s["parcels"].get(q) or {}).get("cover") in (where.get("beside") or []) for q in par.get("adj") or [])
        if where.get("river") and not river:
            continue
        if where.get("beside") and not (beside or (where.get("or_river") and river)):
            continue
        out.append(pid)
    return out


def _seed_sites(w) -> None:
    """At world build: each village's sites where its land suits them (kinds.SITES), by a keyed draw; a beaver's dam is standing."""
    off = SW.sites_off(w.spec)                                            # sites a world switches off (W-69)
    sites = {}
    for node in sorted({p["node"] for p in w.s["parcels"].values()}):
        if node not in ((w.s["wild"].get("land") or {}).get("home") or {}):
            continue
        for kind, sp in sorted(SITES.items()):
            if kind in off:
                continue
            cand = _site_candidates(w, node, sp["where"])
            r = w.rng("wild-site", node, kind)
            if not cand or r.random() >= float(sp["p"]):
                continue
            pid = cand[int(r.random() * len(cand))]
            lo, hi = sp["size"]
            sites[f"{kind}@{pid}"] = {"kind": kind, "node": node, "parcel": pid, "size": float(lo + int(r.random() * (hi - lo + 1))),
                                      "last": None, "gone": None, "back": None, "dam": bool(sp.get("dam")), "k0": {}}
    w.s["wild"]["sites"] = sites
    for sid, site in sorted(sites.items()):
        if site["dam"]:
            _dam(w, sid, site, True, direct=True)


def _dam(w, sid, site, up, direct=False) -> None:
    """A beaver's dam up or down: the low ground beside it flooded (its grass's capacity cut), the water's fish raised, the drowned
    trees dead wood; down, all as it was."""
    d = SITES[site["kind"]]["dam"]
    par = w.s["parcels"][site["parcel"]]
    near = [q for q in [site["parcel"]] + list(par.get("adj") or []) if q in w.s["parcels"]]
    k0 = dict(site.get("k0") or {})
    seen = set()                                                            # a water body's stock raised once (D2-229)
    for q in near:
        p_ = w.s["parcels"][q]
        for key, mult, covers in ((d["floods"]["res"], d["floods"]["K"], d["floods"]["covers"]), ("fish", d["fish"], ["water"])):
            r = (p_.get("res") or {}).get(key)
            if not r or p_["cover"] not in covers or id(r) in seen:
                continue
            seen.add(id(r))
            base = float(k0.get(f"{q}|{key}", r["K"]))
            k0[f"{q}|{key}"] = base
            K = round(base * (float(mult) if up else 1.0), 4)
            fields = {"K": K, "S": round(min(float(r["S"]), K), 4)} if K < float(r["K"]) else {"K": K}
            if direct:
                PA.stock_seeded(w.s, q, key, **fields)
            else:
                PA.at_most(w, site["node"], q, key, fields["K"], fields.get("S"))
    if up and "dead" in (par.get("res") or {}):
        if direct:
            PA.stock_seeded(w.s, site["parcel"], "dead", S=round(float(par["res"]["dead"]["S"]) + float(d["dead"]), 4))
        else:
            w.apply("add_res", site["node"], parcel=site["parcel"], key="dead", qty=float(d["dead"]))
    site["k0"], site["dam"] = k0, bool(up)


def _sites_night(w, m, st) -> dict:
    """Each site's night (kinds.SITES): at the start of its season it comes back grown toward its cap, or crashed after a hard winter
    (or a great freeze); worked or hunted on in its season it may leave for good; it eats or harms the land about it; a broken dam
    is rebuilt in days while the family lives."""
    import copy
    sites = copy.deepcopy(w.s["wild"].get("sites") or {})
    if not sites:
        return {}
    watch = {pid for pid, v in (w.s["wild"].get("watch") or {}).items() if int(v.get("day", -9)) == w.d}
    worked = {}
    for e in w.s.get("events") or []:
        if e.get("kind") == "work":
            for ab in e.get("about") or []:
                if str(ab).startswith("parcel:"):
                    worked.setdefault(ab[7:], set()).add(e.get("tech"))
    out = {}
    for sid, site in sorted(sites.items()):
        sp = SITES[site["kind"]]
        if site.get("gone") is not None:
            continue
        node, pid = site["node"], site["parcel"]
        si, sd = WCN._season_of(w, w.d)
        win = sp["season"]
        if si in win and sd == win[si][0]:                                # its season begins: back, grown or crashed
            site["last"] = site["size"]
            hw = sp.get("hard_winter")
            if hw and WCN.cond(w, node, {"hard_winter": int(hw["frozen"])}):
                site["size"] = round(float(site["size"]) * (1 - float(hw["crash"])), 2)
                site["why"] = "crash"
            else:
                cap = float(sp["cap"])
                fol = (sp.get("eats") or {}).get("follows")
                if fol:                                                    # the heads the village's stock can keep (brief 5 §4)
                    have = _site_stock(w, node, sp["eats"])
                    if have:
                        cap = min(cap, sum(have.values()) / float(fol))
                size0 = float(site["size"])
                site["size"] = round(size0 + float(sp["grow"]) * (cap - size0), 2)
                site["why"] = "grew" if site["size"] >= size0 or cap >= float(sp["cap"]) else "few"
            site["back"] = w.d
        for name, rg in REGIMES.items():                                   # a great freeze takes the herons
            if site["kind"] in (rg.get("site_crash") or {}) and name in WCN.REGIMES_ON(w, node) and site.get("froze") != w.d - 1:
                site["size"] = round(float(site["size"]) * (1 - float(rg["site_crash"][site["kind"]])), 2)
                site["froze"], site["why"] = w.d, "freeze"
        trouble = (worked.get(pid) or set()) & set(sp.get("troubled_by") or []) if sp.get("troubled_by") else worked.get(pid)
        if float(sp.get("leaves", 0)) > 0 and WCN._season_window(w, w.d, win) and trouble:
            if w.rng("wild-site-leave", w.d, sid).random() < float(sp["leaves"]):
                site["gone"] = w.d                                          # troubled at the nests: gone for years (D2-198)
                out[sid] = {"gone": True}
                continue
        if sp.get("eats"):                                                 # its need, shared over the village's stock (brief 5 §4)
            e_ = sp["eats"]
            have = _site_stock(w, node, e_)
            tot = sum(have.values())
            need = float(e_["each"]) * float(site["size"])
            for q, S_ in sorted(have.items()):
                qty = round(min(float(e_["most"]) * S_, need * S_ / tot), 4) if tot > 1e-9 else 0.0
                if qty > 1e-6:
                    w.apply("draw", node, parcel=q, key=e_["res"], qty=qty)
        if sp.get("harm") and WCN._season_window(w, w.d, win):
            h = sp["harm"]
            near = set(w.s["parcels"][pid].get("adj") or []) if h.get("beside") else {q for q, p_ in w.s["parcels"].items() if p_["node"] == node}
            for q in sorted(near):
                par = w.s["parcels"].get(q) or {}
                if par.get("node") != node or par.get("cover") != "field" or (h.get("watch_stops") and q in watch):
                    continue
                for hd, _, c in FM.standing(w, q):
                    age = w.d - int(c.get("sown", w.d))
                    qty = round(float(c.get("left", 0.0)) * min(0.2, float(h["share"]) * float(site["size"])), 4)
                    if c.get("crop") in h["crops"] and h["age"][0] <= age <= h["age"][1] and qty > 1e-9 and c.get("area_left", 0) > 1e-6:
                        w.apply("reap", node, parcel=q, qty=qty, **({"holder": hd} if hd is not None else {}))
                        site["harm_day"], site["harm_at"] = w.d, q
                        out.setdefault(sid, {})["harm"] = round(out.get(sid, {}).get("harm", 0.0) + qty, 4)
        if sp.get("dam") and not site.get("dam") and float(site["size"]) >= 1 and \
                w.d - int(site.get("broken", w.d)) >= int(round(float(sp["dam"]["rebuild_seasons"]) * w.season_len)):   # down a season (brief 5 §4)
            _dam(w, sid, site, True)
            site["rebuilt"] = w.d
    if sites != (w.s["wild"].get("sites") or {}):
        w.apply("set_wild", m.nodes[0], path=["sites"], value=sites)
    return out


def _site_stock(w, node, e_) -> dict:
    """{parcel: stock standing} of a site's `eats` stock on the village's parcels of its covers."""
    out = {}
    for q, par in sorted(w.s["parcels"].items()):
        r = (par.get("res") or {}).get(e_["res"])
        if par["node"] == node and par["cover"] in e_["covers"] and r and float(r["S"]) > 0 and WA.lead(w, q, e_["res"]):
            out[q] = float(r["S"])                                             # a water body's stock once (D2-229)
    return out
