"""Gear as goods with two lives (u3_making.md §2, §3; u2_taking.md §2; basis.md §6 "A piece of gear"; D2-276, D2-288, D2-309,
D2-310, D2-312, D2-329): the feature unit of made gear (D2-244), its data, its acts' helpers, its night and its words together.

- **data:** `ITEMS` (the wave's made things and materials in real kilograms, basis §2), `RECIPES` (each piece's inputs in the handling
  units, its real hours and clock, its class; u3 §2.2), `LIVES` (each thing's count of use, its real uses, its rot wet and dry in
  world years; u3 §3.3). Their rows (rows/layers/gear.py) are joined into the engine's ITEMS and TECHNIQUES by data.py.
- **the record:** a container keeps `pieces` = {item: [piece]} for every pieced item it holds, one piece a whole unit of the good;
  a piece is {"life": uses left, "rot": share of its rot life used, "of": what it was made of, "barked": None, "torn": False}
  (one record for made gear (u3) and placed gear (u2): basis §6). The primitives that move goods move pieces with them
  (`on_create`, `on_transfer`, `on_destroy`), the most worn first out; a container that holds a pieced good with no pieces
  (a seeded world) holds it at full life. A set thing (u2 §2) keeps its laid gear apart from its catch, in `set.gear` and
  `set.pieces`, moved by the `lay` and `unlay` primitives.
- **lives (D2-310):** a life counted in nights (set gear) at the calendar's 32/365; in acts (tools, rods, lines) at the world's
  capital factor; things used up (snares) at their real rate; rot by time and condition, real years as world years (D2-276), wet in
  the water and dry elsewhere. At 0 uses a piece is broken: it stays, unusable, until mended or rotten; at rot 1 it is gone.
  Nets: about 16 nights in the water until barking returns with tanning (D2-329).
- **mending (u3 §3.4):** half the full uses back, never above full, never any rot; a tenth of the piece's materials each; a fifth of
  the making's units for the lot, at the floor of 1.
- **process:** `rot_night(w)`, once a night after the wild (night.py).
- **words:** `held_words` (one's own gear and its state), `life_words` (what a made piece is good for).

The tools of the older engine (crude and copper tools, the crude weapon, the plough, the harness, bedrolls, tents) keep their wear
map (D2-46) with their lives converted by `life_of` (D2-310); they are not pieced in this stage.
"""
from __future__ import annotations
from cybertron2.engine import clocks as CK
from cybertron2.engine.errors import Refused
from cybertron2.engine.rows.layers.gear import LIVES, MEND, PIECED, TOOL_LIVES, plural
from cybertron2.engine.owners import sets as SE



def craft_of(item) -> str | None:
    """The making craft of a pieced good (the mending craft too, u3 §3.4)."""
    from cybertron2.engine.data import TECHNIQUES
    return item if item in TECHNIQUES and TECHNIQUES[item].get("gives") == {item: 1} else \
        next((t for t, d in TECHNIQUES.items() if d.get("verb") == "make" and isinstance(d.get("gives"), dict)
              and item in d["gives"]), None)


# ---------------------------------------------------------------------------------------------------------------------- lives
def full_uses(item, w=None) -> float | None:
    """A new piece's uses in the engine (D2-310): nights at the calendar's 32/365, acts at the world's capital factor."""
    lv = LIVES.get(item) or {}
    if lv.get("count") == "nights":
        return float(CK.night_life(lv["uses"]))
    if lv.get("count") == "acts":
        return float(CK.capital_life(lv["uses"], w))
    return None


def life_of(item, w=None) -> float:
    """The wear-map life of an older tool (D2-46), converted (D2-310); the item's own `life` where it has no row here."""
    from cybertron2.engine.data import ITEMS as _I
    kind, n = TOOL_LIVES.get(item, (None, None))
    if kind == "acts":
        return float(CK.capital_life(n, w))
    if kind == "nights":
        return float(CK.night_life(n))
    if kind == "fixed":
        return float(n)
    return float(_I[item]["life"])


def pieced(item) -> bool:
    return item in PIECED


def new_piece(item, w=None, of=None) -> dict:
    u = full_uses(item, w)
    return {"life": u, "rot": 0.0, "of": of, "barked": None, "torn": False}


def _wear_key(p) -> tuple:
    """Most worn first: least life left, then most rot (deterministic)."""
    life = p.get("life")
    return (float(life) if life is not None else 1e9, -float(p.get("rot", 0.0)))


def count(c, item) -> int:
    return int(float((c.get("goods") or {}).get(item, 0.0)) + 1e-6)


def pieces(c, item, w=None) -> list:
    """The pieces a container holds of a pieced good, as many as its whole units: those it keeps, the rest at full life (a seeded
    world's gear). A read: nothing is written."""
    have = list(((c.get("pieces") or {}).get(item)) or [])
    n = count(c, item)
    if len(have) < n:
        have += [new_piece(item, w) for _ in range(n - len(have))]
    return sorted(have, key=_wear_key)[len(have) - n:] if len(have) > n else have


def sound(p) -> bool:
    return p.get("life") is None or float(p["life"]) > 1e-9


def sound_count(c, item, w=None) -> int:
    """Whole pieces of a good fit to use (a good with no pieces: its count)."""
    if not pieced(item):
        return count(c, item)
    return sum(1 for p in pieces(c, item, w) if sound(p))


def _store(c, item, ps) -> None:
    pc = c.setdefault("pieces", {})
    if ps:
        pc[item] = sorted(ps, key=_wear_key)
    else:
        pc.pop(item, None)
    if not pc:
        c.pop("pieces", None)


# ---------------------------------------------------------------------------------------------------------------------- primitives
def on_create(w, c, item, before, after, given=None) -> None:
    """Goods created in a container (made, or taken up into it): new pieces at full life, or the pieces `given`."""
    if not pieced(item):
        return
    ps = pieces(dict(c, goods={item: before}), item, w)
    add = int(after + 1e-6) - int(before + 1e-6)
    new = list(given or [])[:max(0, add)]
    new += [new_piece(item, w) for _ in range(max(0, add - len(new)))]
    _store(c, item, ps + new)


def on_destroy(w, c, item, before, after) -> list:
    """Goods gone from a container: the most worn pieces go first. Returns the pieces gone."""
    if not pieced(item):
        return []
    ps = sorted(pieces(dict(c, goods={item: before}), item, w), key=_wear_key)
    k = max(0, int(before + 1e-6) - int(after + 1e-6))
    _store(c, item, ps[k:])
    return ps[:k]


def on_transfer(w, src, dst, item, before_src, before_dst, qty, sound_first=False) -> None:
    """Goods moved between containers: their pieces with them, the most worn first (sound ones first when laying gear)."""
    if not pieced(item):
        return
    ps = sorted(pieces(dict(src, goods={item: before_src}), item, w), key=_wear_key)
    k = max(0, int(before_src + 1e-6) - int(before_src - qty + 1e-6))
    if sound_first:
        ps = [p for p in ps if sound(p)] + [p for p in ps if not sound(p)]
    gone, keep = ps[:k], ps[k:]
    _store(src, item, keep)
    on_create(w, dst, item, before_dst, before_dst + qty, given=gone)


def wear(w, c, item, uses) -> bool:
    """A use's wear on a pieced good (the piece in use: the most worn sound one). Returns True if it broke."""
    ps = sorted(pieces(c, item, w), key=_wear_key)
    use = next((p for p in ps if sound(p)), None)
    if use is None or use.get("life") is None:
        return False
    use["life"] = round(max(0.0, float(use["life"]) - float(uses)), 4)
    _store(c, item, ps)
    return use["life"] <= 1e-9


# the goods' owner's hook for wear (package.py); its others are on_create, on_destroy and on_transfer, each given the owner's
# own container records inside its primitives
def goods_wear(w, c, item, uses):
    """A use's wear on a pieced good; None for a good with no pieces (the goods' owner wears it by its life)."""
    return wear(w, c, item, uses) if pieced(item) else None


def p_lay(w, src, dst, item, qty):
    """Gear laid from hands into a set thing (u2 §3, fault 12): `qty` sound pieces of `item` (snares a count) leave `src`'s goods for
    the set's `gear` and `pieces`. Returns the number laid."""
    s, d = w.s["containers"][src], w.s["containers"][dst]
    n = int(qty)
    if sound_count(s, item, w) < n:
        raise Refused(f"there are only {sound_count(s, item, w)} sound {item} there")
    sp = dict(d.get("set") or {})
    gear = dict(sp.get("gear") or {})
    pcs = {k: list(v) for k, v in (sp.get("pieces") or {}).items()}
    if pieced(item):
        ps = sorted(pieces(s, item, w), key=_wear_key)
        good = [p for p in ps if sound(p)]
        laid, rest = good[:n], [p for p in ps if p not in good[:n]]
        g = s["goods"]
        g[item] = round(g.get(item, 0.0) - n, 6)
        _store(s, item, rest)
        pcs[item] = pcs.get(item, []) + [dict(p, torn=False) for p in laid]
    else:
        s["goods"][item] = round(s["goods"].get(item, 0.0) - n, 6)
    gear[item] = int(gear.get(item, 0)) + n
    SE.laid_now(w, dst, gear, pcs)
    return n


def p_unlay(w, src, dst, item, qty, broken=False):
    """Gear taken up from a set thing into a container (u2 §3: `up`; broken pieces brought home to mend). `broken`: the broken
    pieces only; else sound ones first. Returns the number taken up."""
    s, d = w.s["containers"][src], w.s["containers"][dst]
    sp = dict(s.get("set") or {})
    gear = dict(sp.get("gear") or {})
    pcs = {k: list(v) for k, v in (sp.get("pieces") or {}).items()}
    n = min(int(qty), int(gear.get(item, 0)))
    if n <= 0:
        return 0
    before = float(d["goods"].get(item, 0.0))
    if pieced(item):
        ps = sorted(pcs.get(item, []), key=_wear_key)
        pick = [p for p in ps if not sound(p)] if broken else [p for p in ps if sound(p)] + [p for p in ps if not sound(p)]
        took = pick[:n]
        n = len(took)
        left = list(ps)
        for p in took:
            left.remove(p)
        pcs[item] = left
        if not left:
            pcs.pop(item, None)
        d["goods"][item] = round(before + n, 6)
        on_create(w, d, item, before, before + n, given=[{k: v for k, v in p.items() if k != "torn"} | {"torn": False} for p in took])
    else:
        d["goods"][item] = round(before + n, 6)
    gear[item] = int(gear.get(item, 0)) - n
    if gear[item] <= 0:
        gear.pop(item)
    SE.laid_now(w, src, gear, pcs)
    return n


# ---------------------------------------------------------------------------------------------------------------------- set gear
def laid(c) -> dict:
    """{item: n} of gear laid in a set thing."""
    return dict(((c.get("set") or {}).get("gear")) or {})


def laid_pieces(c, item) -> list:
    return list((((c.get("set") or {}).get("pieces")) or {}).get(item) or [])


# Named queries (DA-24 rule E.2): what code outside gear asks of a set thing's laid gear and of pieces, answered with counts.
def placed(c) -> bool:
    """Whether a set thing is placed gear (u2 §3): its `set` holds a laid-gear record, even an empty one. An older world's set, and
    a weir's traps, hold none: they stand as they were set."""
    return "gear" in (c.get("set") or {})


def nothing_laid() -> dict:
    """A new set thing's laid-gear record before its gear is laid into it (the `lay` primitive fills it)."""
    return {"gear": {}, "pieces": {}}


def broken(w, cid, item) -> int:
    """The broken pieces of a pieced good a container holds (wanting mending)."""
    return sum(1 for p in pieces(w.s["containers"][cid], item, w) if not sound(p))


def sound_held(w, cid, item) -> int:
    """Whole pieces of a good a container holds fit to use (DA-25 R1: by the container's id)."""
    return sound_count(w.s["containers"][cid], item, w)


def held_pieces(w, cid, item) -> list:
    """The pieces of a pieced good a container holds, the most worn first (a read, by the container's id)."""
    return pieces(w.s["containers"][cid], item, w)


def broken_laid(c, item) -> int:
    """The broken pieces of a good laid in a set thing."""
    return sum(1 for p in laid_pieces(c, item) if not sound(p))


def fishing(c) -> int:
    """The sound pieces of a set thing still at work (its `line`): sound pieces of its gear; a set with no gear record (an older
    world's, or a weir's traps) its own line."""
    sp = c.get("set") or {}
    if "gear" not in sp:
        return int(sp.get("line", 1))
    out = 0
    for item, n in sp["gear"].items():
        out += sum(1 for p in laid_pieces(c, item) if sound(p)) if pieced(item) else int(n)
    return out


def worn_night(w, cid) -> dict:
    """A night set (u3 §3.2): each sound piece of a set thing's gear takes a use; a used-up thing (snares) is torn at its rate.
    Returns {"broken": n, "torn": n}."""
    c = w.s["containers"][cid]
    sp = c.get("set") or {}
    out = {"broken": 0, "torn": 0}
    node = c["node"]
    for item, n in sorted((sp.get("gear") or {}).items()):
        lv = LIVES.get(item) or {}
        if pieced(item) and lv.get("count") == "nights":
            ps = []
            for p in laid_pieces(c, item):
                if sound(p) and p.get("life") is not None:
                    p = dict(p, life=round(max(0.0, float(p["life"]) - 1.0), 4))
                    out["broken"] += 1 if float(p["life"]) <= 1e-9 else 0
                ps.append(p)
            SE.worn(w, node, cid, item, ps)
            sp = w.s["containers"][cid]["set"]
        elif lv.get("count") == "used":
            rng = w.rng("gear-torn", w.d, cid, item)
            k = sum(1 for _ in range(int(n)) if rng.random() < float(lv["torn"]))
            if k:
                gear = dict(sp.get("gear") or {})
                gear[item] = int(gear[item]) - k
                if gear[item] <= 0:
                    gear.pop(item)
                SE.gear_left(w, node, cid, gear)
                sp = w.s["containers"][cid]["set"]
                out["torn"] += k
    return out


def tear(w, cid, share_or_rng, why) -> int:
    """Pieces of a set thing torn away (a spate, a flood, the thaw's ice): each piece at the given chance, drawn by its own key;
    `share_or_rng` is (chance, rng). Returns the pieces lost."""
    chance, rng = share_or_rng
    c = w.s["containers"][cid]
    sp = c.get("set") or {}
    node = c["node"]
    lost = 0
    gear = dict(sp.get("gear") or {})
    pcs = {k: list(v) for k, v in (sp.get("pieces") or {}).items()}
    for item in sorted(gear):
        if pieced(item):
            keep = []
            for p in pcs.get(item, []):
                if rng.random() < chance:
                    lost += 1
                else:
                    keep.append(p)
            pcs[item] = keep
            gear[item] = len(keep)
        else:
            k = sum(1 for _ in range(int(gear[item])) if rng.random() < chance)
            gear[item] = int(gear[item]) - k
            lost += k
        if gear[item] <= 0:
            gear.pop(item)
            pcs.pop(item, None)
    if lost:
        SE.pieces_now(w, node, cid, pcs)
        SE.gear_left(w, node, cid, gear)
        SE.lost(w, node, cid, {why: lost})
    return lost


# ---------------------------------------------------------------------------------------------------------------------- the night
def rot_night(w) -> dict:
    """Rot, the second life (u3 §3.2; D2-276: real years as world years): each piece's `rot` rises by 1 / (its rot years x the year's
    days), at the wet rate while it is set in water and the dry rate elsewhere; at 1 it is gone. Returns {cid: {item: n gone}}."""
    from cybertron2.engine.data import (
        COVERS,  # noqa: F401  (the covers a set thing lies in)
    )
    Y = float(w.year_days())
    out = {}
    for cid in sorted(w.s["containers"]):
        c = w.s["containers"][cid]
        place = None
        if c.get("kind") == "set" and (c.get("set") or {}).get("gear"):
            wet = (w.s["parcels"].get(c.get("parcel")) or {}).get("cover") in ("water", "fen", "saltmarsh")
            pcs = {k: list(v) for k, v in ((c["set"].get("pieces")) or {}).items()}
            gone_any = False
            gear = dict(c["set"]["gear"])
            for item in sorted(pcs):
                rate = _rot_rate(item, wet)
                if rate <= 0:
                    continue
                keep = []
                for p in pcs[item]:
                    p = dict(p, rot=round(float(p.get("rot", 0.0)) + rate / Y, 6))
                    if p["rot"] >= 1.0 - 1e-9:
                        gone_any = True
                        out.setdefault(cid, {})[item] = out.get(cid, {}).get(item, 0) + 1
                    else:
                        keep.append(p)
                pcs[item] = keep
                gear[item] = len(keep)
                if not keep:
                    gear.pop(item, None)
                    pcs.pop(item, None)
            place = c["node"]
            SE.pieces_now(w, place, cid, pcs)
            if gone_any:
                SE.gear_left(w, place, cid, gear)
                SE.lost(w, place, cid, {"rotted": sum(out[cid].values())})
            continue
        held = [i for i in sorted(c.get("goods") or {}) if pieced(i) and count(c, i) > 0]
        if not held:
            continue
        place = w.place_of(("container", cid))
        if place is None:
            continue
        w.apply("rot", place, container=cid, nights=1.0)
        for item, n in (getattr(w, "_rot_gone", {}) or {}).items():
            out.setdefault(cid, {})[item] = n
    return out


def _rot_rate(item, wet) -> float:
    r = (LIVES.get(item) or {}).get("rot")
    if not r:
        return 0.0
    yrs = r[0] if wet else r[1]
    if yrs is None:
        yrs = r[1]
    return 1.0 / float(yrs) if yrs else 0.0


def p_rot(w, container, nights=1.0):
    """A night's dry rot on the pieced goods a container holds (hands, a store, a pile); a piece rotted through is gone."""
    c = w.s["containers"][container]
    Y = float(w.year_days())
    gone = {}
    for item in sorted(c.get("goods") or {}):
        if not pieced(item) or count(c, item) <= 0:
            continue
        rate = _rot_rate(item, False)
        if rate <= 0:
            continue
        ps = pieces(c, item, w)
        keep = []
        for p in ps:
            p = dict(p, rot=round(float(p.get("rot", 0.0)) + rate * float(nights) / Y, 6))
            if p["rot"] >= 1.0 - 1e-9:
                gone[item] = gone.get(item, 0) + 1
            else:
                keep.append(p)
        if gone.get(item):
            c["goods"][item] = round(float(c["goods"][item]) - gone[item], 6)
        _store(c, item, keep)
    w._rot_gone = gone
    return gone


# ---------------------------------------------------------------------------------------------------------------------- mending
def mend_cost(item) -> dict:
    """The mending's materials a piece: the row's own `mend`, else a tenth of the making's inputs (u3 §3.4)."""
    from cybertron2.engine.data import TECHNIQUES
    lv = LIVES.get(item) or {}
    if lv.get("mend"):
        return dict(lv["mend"])
    t = TECHNIQUES.get(craft_of(item) or "") or {}
    out = {}
    for i, q in (t.get("inputs") or {}).items():
        out[i] = {a: round(float(b) * MEND["share"], 4) for a, b in q.items()} if isinstance(q, dict) else round(float(q) * MEND["share"], 4)
    return out


def mended(p, item, w=None) -> dict:
    """A piece mended: half its full uses back, never above full, never any rot back."""
    full = full_uses(item, w)
    if full is None or p.get("life") is None:
        return dict(p)
    return dict(p, life=round(min(full, float(p["life"]) + full * MEND["uses"]), 4))


def p_mend(w, container, item, n):
    """`n` pieces of `item` in a container mended, the most worn first (u3 §3.4). Returns their lives after."""
    c = w.s["containers"][container]
    ps = sorted(pieces(c, item, w), key=_wear_key)
    full = full_uses(item, w) or 0.0
    out = []
    k = 0
    for i, p in enumerate(ps):
        if k < int(n) and p.get("life") is not None and float(p["life"]) < full - 1e-9:
            ps[i] = mended(p, item, w)
            out.append(ps[i]["life"])
            k += 1
    _store(c, item, ps)
    return out


# ---------------------------------------------------------------------------------------------------------------------- words
def life_words(item, w=None) -> str:
    """What a new piece is good for (u3 §3.5): 'good for about 20 nights set before it wants mending'."""
    lv = LIVES.get(item) or {}
    u = full_uses(item, w)
    if lv.get("count") == "nights":
        return f"good for about {int(u)} nights set before it wants mending" if lv.get("mends") else f"good for about {int(u)} nights set"
    if lv.get("count") == "acts":
        return f"good for about {int(u)} days' use" + (" before it wants mending" if lv.get("mends") else "")
    return ""


def state_words(ps, item, w=None) -> str:
    """'2 broken, wanting mending; the rest good for about 8 more nights set' (u3 §3.5), '' for a good with no uses."""
    lv = LIVES.get(item) or {}
    if lv.get("count") not in ("nights", "acts") or not ps:
        return ""
    broken = sum(1 for p in ps if not sound(p))
    good = [float(p["life"]) for p in ps if sound(p) and p.get("life") is not None]
    unit = "nights set" if lv["count"] == "nights" else "days' use"
    bits = []
    if broken:
        bits.append(f"{broken} broken, wanting mending")
    if good:
        least = int(min(good))
        bits.append(("the rest " if broken else "") + f"good for about {least} more {unit}" if least < (full_uses(item, w) or 0) - 1e-9
                    else ("the rest " if broken else "") + "new")
    rot = max((float(p.get("rot", 0.0)) for p in ps), default=0.0)
    if rot >= 0.75:
        bits.append("rotting" if item in ("gill net", "set line") else "old and rotting")
    return "; ".join(bits)


def held_words(w, cid) -> list:
    """One's pieced gear and its state, for one's own things: ['6 wicker traps: 2 broken, wanting mending; ...']."""
    c = w.s["containers"][cid]
    out = []
    for item in sorted(c.get("goods") or {}):
        if pieced(item) and count(c, item) > 0:
            sw = state_words(pieces(c, item, w), item, w)
            if sw and ("broken" in sw or "more" in sw or "rotting" in sw):
                out.append(f"{count(c, item)} {item if count(c, item) == 1 else plural(item)}: {sw}")
    return out




def named(item, n) -> str:
    return f"{'a' if n == 1 else n} {item if n == 1 else plural(item)}" if n == 1 else f"{n} {plural(item)}"
