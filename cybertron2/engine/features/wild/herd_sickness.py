"""Disease in kept herds and its signs (the wild layer's herd sickness; moved from layer.py, DA-24).
"""
from __future__ import annotations

from cybertron2.engine.features.herding import api as HG
import math
from cybertron2.engine.features.wild.kinds import DISEASES


def _herds_sick(w, m, st) -> dict:
    """Disease in kept herds (kinds.DISEASES with `kept`): each night a herd's healthy beasts are infected from the sick share of
    the herds on its parcel, beside it and in its village, from the wild hosts' prevalence on its village's land, and now and then
    from beyond; after its course a sick beast dies (a carcass that reads as the disease's) or recovers, immune. A herd carries its
    sickness where it is driven, so it travels between villages with the beasts. All through `set` and the engine's carcasses."""
    from cybertron2.engine import things as TH
    from cybertron2.engine.data import TECHNIQUES
    land = w.s["wild"]["land"]
    dis = st.get("dis") or {}
    out = {}
    herds = {hid: h for hid, h in sorted(w.s["herds"].items()) if HG.head(h) > 0 and h.get("node") in w.s["nodes"]}
    for name, d in sorted(DISEASES.items()):
        if not d.get("kept"):
            continue
        hosts = {hid: h for hid, h in herds.items() if h.get("kind") in d["kept"]}
        sick = {hid: sum(int(c["n"]) for c in ((h.get("ill") or {}).get(name) or {}).get("sick", [])) for hid, h in hosts.items()}
        share = lambda pick: (sum(sick[x] for x in pick) / max(1, sum(HG.head(hosts[x]) for x in pick))) if pick else 0.0
        for hid, h in hosts.items():
            node, par = h["node"], h.get("parcel")
            rec = dict(((h.get("ill") or {}).get(name)) or {"sick": [], "immune": 0})
            rng = w.rng("wild-sick", w.d, hid, name)
            same = [x for x, o in hosts.items() if o["node"] == node and o.get("parcel") == par]
            near = [x for x, o in hosts.items() if o["node"] == node and o.get("parcel") in (w.s["parcels"].get(par) or {}).get("adj", [])]
            town = [x for x, o in hosts.items() if o["node"] == node]
            ai = land.get("home", {}).get(node)
            wild_i = float((dis.get(name) or [0.0] * m.n)[m.ids.index(ai)]) if ai in m.ids else 0.0
            press = float(d["beta"]) * share(same) + float(d["near"]) * share(near) + float(d["node"]) * share(town) + float(d["wild_beta"]) * wild_i
            n = HG.head(h)
            healthy = max(0, n - sick[hid] - int(rec["immune"]))
            new = sum(1 for _ in range(healthy) if rng.random() < 1 - math.exp(-press))
            if not any(sick[x] for x in town) and not new and hid == town[0] and rng.random() < float(d["arrive"]) / w.year_days():
                new = 1 if healthy else 0                                      # from beyond: a beast bought, a drove passing
            cohorts, died = [], 0
            for c in rec["sick"]:
                if w.d - int(c["day"]) >= int(d["course"]):
                    k = sum(1 for _ in range(int(c["n"])) if rng.random() < float(d["mortality"]))
                    died += k
                    rec["immune"] = int(rec["immune"]) + int(c["n"]) - k
                else:
                    cohorts.append(c)
            if new:
                cohorts.append({"day": w.d, "n": new})
            for _ in range(died):
                h = w.s["herds"][hid]
                roles = [r for r in ("young", "cows", "oxen", "bulls") if int(h.get(r, 0)) > 0]
                if not roles:
                    break
                role = roles[int(rng.random() * len(roles))]
                HG.lose(w, node, hid, role)
                TH.leave_carcass(w, node, HG.ROLE_WORD[role][0], h["name"], [c["claimant"] for c in w.claims_on(("herd", hid))], "sick",
                                 TECHNIQUES["slaughter"]["yield"]["gives"][role], parcel=h.get("parcel"), by=name)
            rec["immune"] = min(int(rec["immune"]), HG.head(w.s["herds"][hid]))
            rec["sick"] = cohorts
            if new:
                rec["new"] = w.d
            ill = dict(w.s["herds"][hid].get("ill") or {})
            if rec["sick"] or rec["immune"] or name in ill:
                ill[name] = rec
                if ill != (w.s["herds"][hid].get("ill") or {}):
                    HG.sicken(w, node, hid, ill)
            if new or died:
                out[hid] = {"disease": name, "new": new, "died": died}
                if died:
                    w.event(node, "herd", f"{died} of {h['name']} died of a sickness in the night", about=[f"herd:{hid}"], salience=0.6,
                            tags=["animals", "danger"])
    return out
