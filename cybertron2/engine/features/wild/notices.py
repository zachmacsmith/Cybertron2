"""What one notices of the wild while working a parcel (moved from layer.py, DA-24).
"""
from __future__ import annotations

from cybertron2.engine.features.wild.kinds import MAST
from cybertron2.engine.features.wild.kinds import WORK_NOTICES
from cybertron2.engine.features.wild.plants import EXPERT as PEX
from cybertron2.engine.features.wild import layer as WL
from cybertron2.engine.features.wild import conditions as WCN
from cybertron2.engine.features.weather import api as EV
from cybertron2.engine import bundles as BN


WATER_COVERS = ("water", "fen", "saltmarsh")


def work_notices(here, mind, tech, key) -> str:
    """What one notices while working a parcel (kinds.WORK_NOTICES): by the technique (any wild hunt reads "hunt"), for a kind about
    the village (in its ring), under a condition; each row by the one rule (D4-75: own x visibility x the eye), read by the practised,
    the expert or anyone; a find picked up. A process of its own, as the road's notices and the hunt's."""
    from cybertron2.engine import knowledge as KN, things as TH
    from cybertron2.engine.data import NOTICING, TECHNIQUES
    from types import SimpleNamespace
    w = here._w
    if not WL.on(w) or not (w.s.get("wild") or {}).get("state"):
        return ""
    y = (TECHNIQUES[tech].get("yield") or {}).get("kind")
    par = here.parcels()[key]
    group = tech if tech in WORK_NOTICES else ("hunt" if y == "wild_take" else None)
    if group == "hunt" and par.get("cover") in WATER_COVERS:               # set gear in water and the edge: the water's own rows,
        group = "water"                                                    # never the wood's finds (u2 §6 fault 15)
    if group is None or not WORK_NOTICES.get(group):
        return ""
    st, land = w.s["wild"]["state"], w.s["wild"]["land"]
    m = WL.model(w)
    ri = next((i for i, a in enumerate(m.ids) if land["areas"][a]["kind"] == "ring" and land["areas"][a]["node"] == here.node), None)
    rng = here.rng("wild-work-notice", here.day, here.name, tech)
    eye = TH.eye(w, here.name)
    know = KN.practised(mind)
    rows = []
    for n_ in WORK_NOTICES[group]:
        k = n_.get("kind")
        if k is not None and (ri is None or k not in st["pop"] or float(st["pop"][k][ri]) * float(m.km2[ri]) < 1.0
                              or float(st["pop"][k][ri]) < float(n_.get("least", 0.0))):
            continue
        if not WCN.cond(w, here.node, n_.get("if"), k, m, st, ri):
            continue
        if n_.get("cover") and par["cover"] not in n_["cover"]:
            continue
        if n_.get("mast_coming"):
            M = st.get("mast") or {}
            prev = (M.get("years") or {}).get(str(WL.eco_day(w) // w.year_days() - 1))
            if prev == MAST["levels"]["heavy"] or int(M.get("budget", 0)) + 1 < int(M.get("th", 3)) or any(st.get("flower_frost") or []):
                continue
        if n_.get("berries_heavy") and float(((par.get("res") or {}).get("berries") or {}).get("f", 1.0)) < 1.25 \
                and float(((par.get("res") or {}).get("hedge fruit") or {}).get("f", 1.0)) < 1.25:
            continue
        for r in n_["rows"]:
            row = dict(when=lambda x: True, own=float(r["own"]), sense=r["sense"], text=lambda x, t=r["text"]: t)
            if r["read"] in ("lay", "knows"):
                row[r["read"]] = "hunt" if group == "hunt" else tech
            elif r["read"] == "expert":
                row["knows"] = f"familiar:{k}" if k is not None else f"expert:{'hunt' if group == 'hunt' else tech}"
            rows.append((row, n_.get("find")))

    if tech == "gather wild food":                                         # an expert gatherer reads each kind's year here
        season = here.calendar()["season"]
        for k, r in sorted(par["res"].items()):
            ex = PEX.get(k)
            if not ex or float((r.get("seasons") or {}).get(season, 0.0)) <= 0:
                continue
            f = float(r.get("f", 1.0))
            txt = ex["heavy"] if f >= 1.3 else (ex["light"] if f <= 0.6 else None)
            if txt:
                rows.append((dict(when=lambda x: True, own=0.7, sense="sight", text=lambda x, t=txt: t, knows=f"expert:{tech}"), None))

    def rule(row):
        sense = row.get("sense", "sight")
        return float(row["own"]) * EV.visibility(w, here.node, parcel=key, sense=sense, cover=par.get("cover")) * (eye if sense in NOTICING["eye_senses"] else 1.0)
    seen = []
    for row, find in rows:
        got = BN.roll([row], SimpleNamespace(), rng, know=know, rule=rule)
        if got:
            seen += got
            if find and rng.random() < float(find["p"]):
                here.apply("create", dst=here.hands, item=find["item"], qty=1, why="found")
                seen[-1] += (f"; {find['took']}" if find.get("took") else "") + f" (you picked up the {find['item']})"
            elif find and find.get("left"):                                     # the find did not come: said as what happened
                seen[-1] += f"; {find['left']}"
    return (" You noticed " + "; and ".join(seen[:2]) + ".") if seen else ""
