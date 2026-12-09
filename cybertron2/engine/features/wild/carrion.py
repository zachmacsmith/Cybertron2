"""The dead lent to carrion eaters, and carcasses cached (moved from layer.py, DA-24).
"""
from __future__ import annotations

from cybertron2.engine.owners import dead as DE
from cybertron2.engine.features.wild import ecology as WEC
from cybertron2.engine.features.wild.kinds import CARCASS_PULL
from cybertron2.engine.features.wild import layer as WL


def cache_meet(here, pid):
    """Taking at or working the parcel of a carcass a beast has cached and lies up near (brief 3 §3): it is met by the hunters'
    danger rule (D2-193) with that kind's danger, the more for one alone. Returns the line for the one who met it, else None."""
    from cybertron2.engine.data import RESOURCES
    from cybertron2.engine import things as TH
    w = here._w
    if not pid:
        return None
    for cid, c in sorted(TH.at_node(w, here.node).items()):
        cc = c.get("cached") or {}
        if c.get("parcel") != pid or int(cc.get("until", -1)) < here.day:
            continue
        kind = cc["kind"]
        dg = ((RESOURCES.get(kind) or {}).get("taken") or {}).get("danger") or {}
        others = sum(1 for e in here.events() if e.get("day") == here.day and e.get("actor") not in (here.name, None)
                     and f"parcel:{pid}" in (e.get("about") or []))
        alone = 1.5 if others == 0 else 1.0 / (1 + others)
        rng = w.rng("wild-cache", here.day, here.name, cid)
        place = TH.parcel_name(w, c)
        if rng.random() < min(0.95, float(dg.get("wound", 0.3)) * alone):
            if rng.random() < min(0.5, float(dg.get("kill", 0.0)) * alone):
                here.apply("die", person=here.name, cause=f"killed by {WL._a(kind)} at its kill")
                return f"At {place}, {WL._a(kind)} rose from where it lay by its kill and was on you."
            here.apply("harm", person=here.name, wounded=True)
            return f"At {place}, {WL._a(kind)} rose from where it lay by its kill; it struck you before it went back to cover. You were hurt."
        return f"At {place}, {WL._a(kind)} rose from where it lay by its kill and stood over it; you backed away and did nothing there."
    return None


def _dead_to_pool(w, m, st) -> dict:
    """Lend the dead lying open at each village to its home area's carrion for the night (brief 3 §3): their flesh as kg a km2
    (THINGS carcass_kg a unit). Returns {area index: (kg a km2 lent, the pool before, [(thing id, flesh)])}."""
    from cybertron2.engine import things as TH
    from cybertron2.engine.data import THINGS
    land = w.s["wild"]["land"]
    ix = {a: i for i, a in enumerate(m.ids)}
    lent = {}
    for node, aid in sorted((land.get("home") or {}).items()):
        if aid not in ix or node not in w.s["nodes"]:
            continue
        i = ix[aid]
        dead = [(cid, TH.flesh(w, c)) for cid, c in sorted(TH.open_dead(w, node).items()) if c.get("depth") != "shallow"]
        kg = sum(f for _, f in dead) * float(THINGS["carcass_kg"]) / max(1e-9, float(m.km2[i]))
        if kg > 1e-9:
            before = float(st["carrion"][i])
            st["carrion"][i] = before + kg
            lent[i] = (kg, before, dead)
    return lent


def _dead_from_pool(w, m, st, eff, lent) -> None:
    """What the carrion eaters ate of an area's pool comes off the dead lent to it in proportion; birds were over those that lost
    enough to show (`birds`, for the ravens' sign); what is left of the loan is taken back out of the pool."""
    from cybertron2.engine import things as TH
    eaten = eff["eaten"].get("carrion")
    for i, (kg, before, dead) in sorted(lent.items()):
        pool = (kg + before) * float(m.km2[i])
        share = min(1.0, float(eaten[i]) / pool) if eaten is not None and pool > 1e-9 else 0.0
        for cid, f in dead:
            q = TH.eat_flesh(w, cid, f * share, "eaten by carrion birds and beasts")
            if q >= 0.05:                                                     # birds at it: their sign (a quarter kg and more)
                DE.birds(w, TH.where(w, w.s["containers"][cid]), cid, w.d)
        st["carrion"][i] = round(max(0.0, float(st["carrion"][i]) - kg * (1.0 - share) * WEC.carrion_keep()), 2)   # the step's own decay


def _dead_stage(w, c) -> str:
    """fresh, rotting or bones (brief 3 §2); a body fresh its first day, then rotting."""
    from cybertron2.engine import things as TH
    if c.get("body"):
        return "fresh" if w.d - int(c.get("died", w.d)) <= 1 else "rotting"
    return "bones" if TH.carcass_bones(w, c) else ("fresh" if TH.carcass_fresh(w, c) else "rotting")


def _dead_at(w, node, t) -> list:
    """The dead a carcass row can come to at a node (brief 3 §3): open or, for a kind that digs, shallow; in the row's stages."""
    from cybertron2.engine import things as TH
    out = []
    for cid, c in sorted(TH.open_dead(w, node).items()):
        if c.get("depth") == "shallow" and c.get("dug") is None and not t.get("digs"):
            continue
        if t.get("stages") and _dead_stage(w, c) not in t["stages"]:
            continue
        out.append((cid, c))
    return out


def _carcass_pull(w, node, t) -> float:
    """How strongly the dead at a node draw a carcass row (brief 3 §3): the most flesh there against kinds.CARCASS_PULL's ref, a
    shallow grave its `dig` share of that."""
    from cybertron2.engine import things as TH
    best = 0.0
    for cid, c in _dead_at(w, node, t):
        x = min(1.0, TH.flesh(w, c) / float(CARCASS_PULL["ref"]))
        if c.get("depth") == "shallow" and c.get("dug") is None:
            x *= float(CARCASS_PULL["dig"])
        best = max(best, x)
    return best
