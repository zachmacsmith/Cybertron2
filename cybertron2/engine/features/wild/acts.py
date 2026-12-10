"""The wild layer's work (the `yields` slot and the `work` hook): each yield kind's handler takes a
work.Work and leaves on it what came of it; the verb closes the act."""
from __future__ import annotations

from cybertron2.engine.features.building import api as BL
from cybertron2.engine.features.wild import hunting as WHU
from cybertron2.engine.features.wild import groups as WGR
from cybertron2.engine.features.wild import carrion as WCA
from cybertron2.engine.features.wild import notices as WNO
from cybertron2.engine.features.wild import willow as WI
from cybertron2.engine.features.wild import riverside as WRS
from cybertron2.engine.features.wild import foraging as WFO
from cybertron2.engine.features.wild import site_acts as WSA
from cybertron2.engine.features.wild import pests as WPE
from cybertron2.engine.features.herding import api as HG
from cybertron2.engine.features.gear import api as GE


def take(w) -> None:
    """A hunt or a take (wild_layer.md, D2-199): placed gear laid or tended (u2 §3), a party's hunt recorded for after the day's acts
    (brief 4b §3.1), else one's own hunt; a hunt is practised by how it went (layer.practise, 4c §3.3), placed gear by having done it."""
    w.gives = None
    if w.t.get("set"):
        from cybertron2.engine.features.wild import placed as PLD
        w.word = PLD.lay(w.here, w.mind, w.tech, w.key, w.place_name, w.a.get("qty")) if w.a.get("_new_set") else \
            PLD.named_alone(w.here, w.mind, w.tech, w.key, w.place_name, w.a)
        w.success = True
        return
    w.self_practised = True
    if w.lead:
        from cybertron2.engine.features.wild import parties as HP
        w.word = HP.record(w.here, w.mind, w.tech, w.key, w.place_name, w.out, w.m, w.a)
        return
    _, w.word, w.after = WHU.take(w.here, w.mind, w.tech, w.key, w.place_name, w.out, w.m, w.y, w.a)


def den(w) -> None:
    """Den work: a den's take or a lodge's trap (D2-204)."""
    _, w.word, w.after = WSA.den_work(w.here, w.mind, w.tech, w.key, w.place_name, w.out, w.m, w.y, w.a)
    w.gives = None
    w.self_practised = not w.t.get("set")


def young(w) -> None:
    """A colony's young gathered (D2-204)."""
    w.word, w.success = WSA.young(w.here, w.key, w.place_name, w.m * w.tm), True


def pest(w) -> None:
    """Pest work: the pest named, else the worst (D2-204)."""
    w.word, w.success = WPE.pest(w.here, w.key, w.place_name, w.a), True


def forage(w) -> None:
    """Wild plants in season (D2-200, D2-201)."""
    w.got, w.word = WFO.forage(w.here, w.mind, w.tech, w.key, w.place_name, w.out, w.m * w.tm, w.y, w.a)
    w.gives, w.success = None, True


def site(w) -> None:
    """A heronry, rookery or lodge worked (wave 5)."""
    w.word, w.success = WSA.site_work(w.here, w.key, w.y, w.place_name, w.m * w.tm), True


def shut(w) -> None:
    """Hens shut in for the night (wild_layer.md, wave 2)."""
    w.word, w.success = WGR.shut(w.here), True


def guard(w) -> None:
    """A guard on a field against a load (wave 3)."""
    w.word, w.success = WPE.guard(w.here, w.key, w.y, w.place_name), True


def watch(w) -> None:
    """A night watch over a field (wild_layer.md, D2-199)."""
    w.word, w.success = WGR.watch(w.here, w.key, w.y, w.place_name, w.a), True


def meet(here, pid):
    """A beast lying up by its kill at the site (brief 3 §3): met before the work."""
    return WCA.cache_meet(here, pid)


def extra(w) -> None:
    """What the wild adds to any technique's work: a run in the water by the pinch (u1 §5), fished with the same work; a summer
    cut of willow harms its stools (u3 §1.1)."""
    here = w.here
    if w.y["kind"] == "stock" and w.t.get("run"):
        rx = here.wild.pinch(w.key) * max([float(v) for g, v in (w.t.get("run_gear") or {}).items() if GE.sound_here(here, g) > 0]
                                          or [1.0])
        _, words = WRS.run_take(here, w.mind, w.tech, w.key, int(w.t["units"]), x=rx)
        w.suffix += words
    if w.y["kind"] == "fixed" and w.dk == "willow" and w.got > 0:
        WI.harm(here, w.key, w.got)


def notices(here, mind, tech, key) -> str:
    return WNO.work_notices(here, mind, tech, key)


def lead(here, t, a):
    """Who leads one's hunt (`work.lead`): the party's leader, for a hunting act in a party (brief 4b §3.1)."""
    if a.get("_party") and (t.get("yield") or {}).get("kind") == "wild_take":
        from cybertron2.engine.features.wild import parties as HP
        return HP.member_of(here)
    return None


def check(here, tech, t, a, lead) -> dict:
    """A hunt's checks once its ways are known (`work.check`): a beast led to carry the kill needs an ox and a harness (brief 4b
    §3.2); crew work needs a party."""
    from cybertron2.engine.here import Refused
    from cybertron2.engine import knowledge as KN
    if (t.get("yield") or {}).get("kind") != "wild_take":
        return a
    if a["_mods"].get("lead"):
        ox = HG.pack_ox(here, a.get("lead"))
        if ox is None:
            raise Refused("to lead a pack ox on the hunt you need an ox here and a harness in your hands")
        a = {**a, "_mods": {**a["_mods"], "_ox": ox}}
    if t.get("crew") and not lead:
        raise Refused(f"{KN.label(tech)} needs others with you: hunt with someone (\"with\": who leads), or have others hunt with you")
    return a


def gap_here(here) -> bool:
    """A weir's or a mill's gap here (the shape condition "gap")."""
    return any(here.wild.has_gap(bid) for bid in BL.ids(here, built=True))


def ready(here, tech, t, key, p, d):
    """The wild's readiness of a parcel (`work.ready`): its edges iced (u1 §4; D2-265), a run passing today (Q-79 bug 1; u1 §5: ready
    whatever its stock), wild plants out of season (D2-200)."""
    if t.get("ice") and here.wild.ice(key) != "open":
        return (f"the edges of {p['name']} are ice" if t["ice"] == "edge" else
                f"{p['name']} is frozen at its edges: there is no open water to fish from the bank")
    if t.get("run") and here.wild.run_here(key) and here.wild.pinch(key) > 0:
        return ""
    if d == "wild plants" and not WFO.in_season(here, key):
        return f"there is nothing in season to gather at {p['name']}"
    return None
