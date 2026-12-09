"""The wild layer's work (the `yields`, `work_meet`, `work_extra` and `work_notices` slots): each yield kind's handler takes a
work.Work and leaves on it what came of it; the verb closes the act."""
from __future__ import annotations

from cybertron2.wild import layer as WL


def take(w) -> None:
    """A hunt or a take (wild_layer.md, D2-199): placed gear laid or tended (u2 §3), a party's hunt recorded for after the day's acts
    (brief 4b §3.1), else one's own hunt; a hunt is practised by how it went (layer.practise, 4c §3.3), placed gear by having done it."""
    w.gives = None
    if w.t.get("set"):
        from cybertron2.engine import placed as PL
        w.word = PL.lay(w.here, w.mind, w.tech, w.key, w.place_name, w.a.get("qty")) if w.a.get("_new_set") else \
            PL.named_alone(w.here, w.mind, w.tech, w.key, w.place_name, w.a)
        w.success = True
        return
    w.self_practised = True
    if w.lead:
        from cybertron2.engine import parties as HP
        w.word = HP.record(w.here, w.mind, w.tech, w.key, w.place_name, w.out, w.m, w.a)
        return
    _, w.word, w.after = WL.take(w.here, w.mind, w.tech, w.key, w.place_name, w.out, w.m, w.y, w.a)


def den(w) -> None:
    """Den work: a den's take or a lodge's trap (D2-204)."""
    _, w.word, w.after = WL.den_work(w.here, w.mind, w.tech, w.key, w.place_name, w.out, w.m, w.y, w.a)
    w.gives = None
    w.self_practised = not w.t.get("set")


def young(w) -> None:
    """A colony's young gathered (D2-204)."""
    w.word, w.success = WL.young(w.here, w.key, w.place_name, w.m * w.tm), True


def pest(w) -> None:
    """Pest work: the pest named, else the worst (D2-204)."""
    w.word, w.success = WL.pest(w.here, w.key, w.place_name, w.a), True


def forage(w) -> None:
    """Wild plants in season (D2-200, D2-201)."""
    w.got, w.word = WL.forage(w.here, w.mind, w.tech, w.key, w.place_name, w.out, w.m * w.tm, w.y, w.a)
    w.gives, w.success = None, True


def site(w) -> None:
    """A heronry, rookery or lodge worked (wave 5)."""
    w.word, w.success = WL.site_work(w.here, w.key, w.y, w.place_name, w.m * w.tm), True


def shut(w) -> None:
    """Hens shut in for the night (wild_layer.md, wave 2)."""
    w.word, w.success = WL.shut(w.here), True


def guard(w) -> None:
    """A guard on a field against a load (wave 3)."""
    w.word, w.success = WL.guard(w.here, w.key, w.y, w.place_name), True


def watch(w) -> None:
    """A night watch over a field (wild_layer.md, D2-199)."""
    w.word, w.success = WL.watch(w.here, w.key, w.y, w.place_name, w.a), True


def meet(here, pid):
    """A beast lying up by its kill at the site (brief 3 §3): met before the work."""
    return WL.cache_meet(here, pid)


def extra(w) -> None:
    """What the wild adds to any technique's work: a run in the water by the pinch (u1 §5), fished with the same work; a summer
    cut of willow harms its stools (u3 §1.1)."""
    here = w.here
    if w.y["kind"] == "stock" and w.t.get("run"):
        rx = here.wild.pinch(w.key) * max([float(v) for g, v in (w.t.get("run_gear") or {}).items() if here.sound_held(g) > 0]
                                          or [1.0])
        _, words = WL.run_take(here, w.mind, w.tech, w.key, int(w.t["units"]), x=rx)
        w.suffix += words
    if w.y["kind"] == "fixed" and w.dk == "willow" and w.got > 0:
        from cybertron2.wild import willow as WI
        WI.harm(here, w.key, w.got)


def notices(here, mind, tech, key) -> str:
    return WL.work_notices(here, mind, tech, key)
