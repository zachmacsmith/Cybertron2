"""Gear's act (DA-24 rule B: gear carved whole; u3 §3.4): mending the worn gear in one's hands, one kind an act. Moved from
verbs.py, whose make verb hands a `mend_gear` technique to it through gear's interface. It reads acting and knowledge, which import
the engine, so the interface loads it on first use (`LAZY`)."""
from __future__ import annotations

from cybertron2.engine import acting as AC
from cybertron2.engine import knowledge as KN
from cybertron2.engine import tags as TG
from cybertron2.engine.data import TRY
from cybertron2.engine.errors import Refused
from cybertron2.engine.features.gear.gear import craft_of, full_uses, mend_cost, pieced
from cybertron2.engine.rows.layers.gear import LIVES, plural
from cybertron2.engine.features.gear import place as PL


def mend_gear(here, mind, a, item=None):
    """Mending (u3 §3.4): the thing named (an item, or a set of one's own by its tag), else every piece of one's own gear in hand that
    wants it, one kind an act: half its full uses back, never above full, never any rot; a tenth of its materials a piece; the making's
    craft is the mending's (known and capable mend at no risk; rough at the class's odds, a failure spoiling only the materials).
    `item`: the good named, as the verbs read it (verbs.item_of), else None."""
    ref = a.get("thing") or ""
    if ref and TG.tag_in(str(ref)):
        cid = here.find_thing(ref)
        c = here.thing(cid) if cid else None
        if not c or c.get("kind") != "set" or not here.owns_set(c):
            raise Refused(f"you know of no gear of yours called {ref} here", code="unknown")
        raise Refused("set gear is mended in hand: tend it (up) to bring it home first", code="not_able")
    hands = here.hands
    worn = {}
    for it in sorted(here.carried()):
        if not pieced(it) or not (LIVES.get(it) or {}).get("mends") or (item and it != item):
            continue
        full = full_uses(it, here) or 0.0
        k = sum(1 for p in PL.pieces_here(here, hands, it) if p.get("life") is not None and float(p["life"]) < full - 1e-9)
        if k:
            worn[it] = k
    if item and item not in worn:
        if not pieced(item) or not (LIVES.get(item) or {}).get("mends"):
            raise Refused(f"{item} is not mended: it is made again", code="not_here")
        raise Refused(f"you hold no {plural(item)} that want mending", code="short")
    if not worn:
        raise Refused("you hold no gear that wants mending (traps, nets, lines and the like, in your hands)", code="short")
    it = sorted(worn, key=lambda x: (-worn[x], x))[0]
    n = worn[it]
    craft = craft_of(it)
    lvl = AC.need_craft(mind, craft) if craft and not KN.basic(craft, mind.packs) else "known"
    need = mend_cost(it)
    extra = AC.source(here, None, here.hands)
    AC.consume(here, need, float(n), extra)                                     # all or nothing, refused naming what is short
    ok = lvl in ("known", "capable") or here.rng("mend", here.day, here.name, it).random() < TRY[lvl]["chance"]
    rose = KN.tried(here, mind, craft, ok, units=1) if craft else ""
    mats = ", ".join(f"{round(float(q) * n, 3):g} {i}" if not isinstance(q, dict) else
                     " or ".join(f"{round(float(v) * n, 3):g} {k}" for k, v in q.items()) for i, q in need.items())
    if not ok:
        return (f"Your mending of the {plural(it)} went wrong and the {mats} are spoilt; they are as they were."
                + (f" (You are now {rose} at it.)" if rose else ""))
    lives = here.apply("mend", container=hands, item=it, n=n)
    unit = "nights set" if (LIVES[it].get("count") == "nights") else "days' use"
    here.event("make", f"{here.name} was mending {plural(it)}", actor=here.name, salience=0.15, tags=["craft"], tech=craft or "mend gear")
    here.record("make", "mend gear", None)
    mine = it if n == 1 else f"{n} {plural(it)}"                            # "your hand line", never "your a hand line" (W-104)
    return (f"You mended your {mine} with {mats} (1 unit): {'it is' if n == 1 else 'each is'} good for about {int(min(lives))} more {unit}."
            + (f" (You are now {rose} at it.)" if rose else ""))
