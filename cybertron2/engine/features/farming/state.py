"""The field holdings' owner (D2-163, D2-172; with farming, DA-22): who holds which plots of a field, and each holding's record (its crop and soil),
kept in line with the claims. Farming keeps its own record of each parcel, s["farming"]["crops"][pid] (DA-24 item 3): its crop and
soil fields are the record of the ground held whole, or of its unclaimed plots (holder None); each holding of part of a field has
its own record in that record's `shares` list. A change to a holding goes
through here: the holdings following the claims (sync), a crop drawn from (reaped), a holding's fields set (set_share). A leaf: it
knows the store only (the claims through the world's view of them).

`at` is the parcel's place (its node).
"""
from __future__ import annotations


# A field's ground is held in whole plots by claims (a claim without `plots` covers all of them). Farming's record of a parcel
# (field(x, pid): every parcel has one, whatever its cover) holds the crop and soil fields (crop, fertility, broken, last_crop,
# last_kind, fallow_since) of the ground held whole (by those whose claims cover all of it, `held_whole`), or, where nobody holds
# it whole, of its unclaimed plots: holder None. Each holding of part of a field has its own record in the `shares` list:
# {holder, plots, crop, fertility, broken, last_crop, last_kind, fallow_since}. With them: the field's works, its strips
# (`strips`, `strip_dug`) and a dead crop standing (`dead`). The parcel itself holds none of these.
REC = ("crop", "fertility", "broken", "last_crop", "last_kind", "fallow_since")

# Farming's record of a parcel, its fields declared once (DA-24 rule C): {field: (types, unit)}. Every record has those in FIELDS
# from the world's seeding on; those in LATER it gains as the ground is worked (a part holding's record in `shares` has REC's and
# `holder`, `plots`). schema.NESTED lists them all for the world's shape (WORLD_SCHEMA 18).
_OR_NONE = lambda t: (t, type(None))                                            # noqa: E731
FIELDS = {
    "crop": (_OR_NONE(dict), "the standing crop: {kind, crop, sown, ripe, seed, area, area_left, left, ...}; None when bare"),
    "fertility": ((float,), "the soil's fertility, a multiplier on the yield (1.0 the land's base)"),
    "broken": ((float,), "plots of ground broken, ready to sow"),
    "last_crop": (_OR_NONE(str), "the family of the last crop it bore, or 'fallow'"),
    "last_kind": (_OR_NONE(str), "the kind of the last crop it bore"),
    "works": (_OR_NONE(dict), "the field's works (D2-66): {ground, done, kept, pending, units}"),
}
LATER = {
    "fallow_since": (_OR_NONE(int), "the day it was left to rest"),
    "shares": (_OR_NONE(list), "the part holdings' records: [{holder, plots, crop, fertility, ...}]"),
    "held_whole": ((list,), "those whose claims cover all of it"),
    "strips": ((list,), "its strips (strips.py)"),
    "strip_dug": ((float,), "plots dug toward the next strip"),
    "dead": (_OR_NONE(dict), "a dead crop standing until its ground is worked (D4-106): {kind, day, ...}"),
}


def check(pid, rec) -> None:
    """A parcel's farming record has each field in FIELDS, and any in LATER it holds, of its type: else refused, naming both."""
    for f, (types, unit) in FIELDS.items():
        if f not in rec:
            raise ValueError(f"parcel {pid!r}'s farming record: field {f!r} ({unit}) is missing")
    for f, v in rec.items():
        types, unit = FIELDS.get(f) or LATER.get(f) or (None, None)
        if types is None:
            raise ValueError(f"parcel {pid!r}'s farming record: field {f!r} is not declared (farming/state.py FIELDS, LATER)")
        if not isinstance(v, types) or isinstance(v, bool):
            raise ValueError(f"parcel {pid!r}'s farming record: field {f!r} ({unit}) must be {types}, not {v!r}")


def _crops(x) -> dict:
    """Farming's records of the parcels (s["farming"]["crops"]), from a World, a Here or a NodeView (its table), or a store itself
    (a saved world's)."""
    return (x["farming"] if isinstance(x, dict) else x.s["farming"] if hasattr(x, "s") else x.table("farming"))["crops"]


def _parcels(x) -> dict:
    """The parcels (s["parcels"]: their cover and size), as _crops reaches farming's records."""
    return x["parcels"] if isinstance(x, dict) else x.s["parcels"] if hasattr(x, "s") else x.table("parcels")


def field(x, pid) -> dict:
    """A parcel's farming record: its crop and soil (the ground held whole, or the unclaimed plots: holder None), its part
    holdings (`shares`), who holds it whole (`held_whole`), its works. Farming reads and writes its fields only through this."""
    return _crops(x)[pid]


def seeded(s, pid, rec) -> None:
    """A parcel's farming record as the world is made (its seeding writes the store directly, as the parcels' owner does)."""
    check(pid, rec)
    s.setdefault("farming", {"crops": {}})["crops"][pid] = rec


_field = field                     # for the primitive below, whose own argument is named `field`
SPLIT = ("seed", "area", "area_left", "broken", "weeded", "base", "left")  # a crop's quantities that go with its ground


def layout(claims, size) -> tuple:
    """(holders of the whole, {holder: plots} for those holding part), from the live claims on a parcel. One holder's part claims
    add up, to the parcel's plots at most; a holder with a claim of the whole holds the whole. Grants and claims for anyone hold no
    plots."""
    whole, part = [], {}
    for c in claims:
        if c.get("grounds") == "granted" or c["claimant"] == "anyone":
            continue
        if c.get("plots") is None:
            if c["claimant"] not in whole:
                whole.append(c["claimant"])
        else:
            part[c["claimant"]] = min(int(size), part.get(c["claimant"], 0) + int(c["plots"]))
    return whole, {h: n for h, n in part.items() if n > 0 and h not in whole}


def holdings(claims, size) -> dict:
    """{holder: plots} from the live claims on a parcel: a claim without plots covers all of them; one holder's claims add up, to
    the parcel's plots at most. Grants and claims for anyone hold no plots."""
    out = {}
    for c in claims:
        if c.get("grounds") == "granted" or c["claimant"] == "anyone":
            continue
        n = int(size) if c.get("plots") is None else int(c["plots"])
        out[c["claimant"]] = min(int(size), out.get(c["claimant"], 0) + n)
    return {h: n for h, n in out.items() if n > 0}


def shares(fr) -> list:
    return fr.get("shares") or []


def whole(fr) -> list:
    """Those whose claims cover all of a field (its own record is theirs)."""
    return list(fr.get("held_whole") or [])


def records(fr) -> list:
    """[(holder, record)]: the parcel's own record first (holder None: the ground held whole, or the unclaimed plots), then each
    part holding's record."""
    return [(None, fr)] + [(r["holder"], r) for r in shares(fr)]


def record(fr, holder):
    return fr if holder is None else next((r for r in shares(fr) if r["holder"] == holder), None)


def unclaimed(x, pid) -> int:
    """The plots no claim covers, at least 0 (claims may overlap: a dispute)."""
    fr = field(x, pid)
    if whole(fr):
        return 0
    return max(0, int(_parcels(x)[pid]["size"]) - sum(int(r["plots"]) for r in shares(fr)))


def plots_of(x, pid, holder) -> int:
    """The plots a holding holds (holder None: the field held whole, or its unclaimed plots)."""
    if holder is None:
        return int(_parcels(x)[pid]["size"]) if whole(field(x, pid)) else unclaimed(x, pid)
    r = record(field(x, pid), holder)
    return int(r["plots"]) if r else 0


def scale_crop(c, frac) -> dict:
    out = dict(c)
    for k in SPLIT:
        if k in out:
            out[k] = round(float(out[k]) * frac, 4)
    return out


def merge_crop(a, b) -> dict:
    out = dict(a)
    for k in SPLIT:
        if k in b:
            out[k] = round(float(out.get(k, 0.0)) + float(b[k]), 4)
    return out


def sync(w, pid, carry=False) -> None:
    """The holdings' records follow the claims (engine side: inside the claim primitives and the night). Plots lost go into a pool
    with their soil; plots gained are drawn from that pool first, then from the unclaimed ground, so fertility and broken ground
    follow the plots (D2-163). With `carry` (seeding, inheritance), a holding that lost all its plots hands its standing crop on to
    those who took them, split by plots; otherwise a crop stays with its sower's holding until reaped (the away-going crop), save
    that a holder of the whole who comes to hold only part keeps the crop it had on the whole."""
    if w.s["parcels"][pid].get("cover") != "field":
        return
    size = int(w.s["parcels"][pid]["size"])
    fr = field(w, pid)                                                         # the field's own record (holder None)
    w_new, new = layout(w.claims_on(("parcel", pid)), size)
    w_old = whole(fr)
    recs = [dict(r) for r in shares(fr)]
    old = {r["holder"]: int(r["plots"]) for r in recs}
    if w_new == w_old and {h: n for h, n in old.items() if n > 0} == new and all(int(r["plots"]) > 0 or r.get("crop") for r in recs):
        return
    by = {r["holder"]: r for r in recs}
    u0 = size if w_old else max(0, size - sum(old.values()))                    # the parcel's own record's plots before
    pool = []                                                                  # [holder, plots, fertility, broken, last_crop, last_kind]
    for r in recs:
        lost = int(r["plots"]) - new.get(r["holder"], 0)
        if lost > 0:
            b = round(float(r.get("broken") or 0.0) * lost / int(r["plots"]), 4)
            pool.append([r["holder"], lost, float(r["fertility"]), b, r.get("last_crop"), r.get("last_kind")])
            r["broken"] = round(float(r.get("broken") or 0.0) - b, 4)
            r["plots"] = new.get(r["holder"], 0)
    unc = [None, 0 if w_new else u0, float(fr["fertility"]), float(fr.get("broken") or 0.0), fr.get("last_crop"), fr.get("last_kind")]
    took = {}
    for h, n in new.items():
        gain = n - old.get(h, 0)
        if gain <= 0:
            continue
        r = by.get(h)
        if r is None:
            r = by[h] = {"holder": h, "plots": 0, "crop": None, "fertility": float(fr["fertility"]), "broken": 0.0,
                         "last_crop": None, "last_kind": None, "fallow_since": fr.get("fallow_since")}
            recs.append(r)
        got = []
        for src in pool + [unc]:
            k = min(gain, src[1])
            if k <= 0:
                continue
            b = src[3] * k / src[1]
            src[1] -= k
            src[3] -= b
            gain -= k
            got.append((k, src[2], b, src[4], src[5], src[0]))
            if gain <= 0:
                break
        if gain > 0:                                                           # plots others already hold (a dispute)
            got.append((gain, float(fr["fertility"]), 0.0, fr.get("last_crop"), fr.get("last_kind"), "_held"))
        had = int(r["plots"])
        tot = had + sum(g[0] for g in got)
        r["fertility"] = round((had * float(r["fertility"]) + sum(g[0] * g[1] for g in got)) / tot, 4)
        r["broken"] = round(float(r.get("broken") or 0.0) + sum(g[2] for g in got), 4)
        if had == 0 and not r.get("last_crop"):
            r["last_crop"], r["last_kind"] = got[0][3], got[0][4]
        r["plots"] = n
        took[h] = got
    left = [s_ for s_ in pool if s_[1] > 0]                                    # what nobody took goes back to the parcel's own record
    if left:
        keep = size if w_new else unc[1]
        tot = keep + sum(s_[1] for s_ in left)
        fr["fertility"] = round((keep * unc[2] + sum(s_[1] * s_[2] for s_ in left)) / tot, 4)
        if keep == 0:
            fr["last_crop"], fr["last_kind"] = left[0][4], left[0][5]
    if not w_new:
        fr["broken"] = round(unc[3] + sum(s_[3] for s_ in left), 4)
    lost_own = u0 > 0 and not w_new and unc[1] == 0                             # the parcel's own record gave up all its plots
    if carry:                                                                  # crops carried with the plots (seeding, inheritance)
        srcs = [(r["holder"], r) for r in recs if int(r["plots"]) == 0 and old.get(r["holder"], 0) > 0] + ([(None, fr)] if lost_own else [])
        for sh, sr in srcs:
            c = sr.get("crop")
            parts = [(h, g[0]) for h, gs in took.items() for g in gs if g[5] == sh]
            total = sum(k for _, k in parts)
            if not c or total <= 0:
                continue
            back = None
            for h, k in parts:
                piece = scale_crop(c, k / total)
                dst = by[h]
                if not dst.get("crop"):
                    dst["crop"] = piece
                elif dst["crop"].get("kind") == piece.get("kind"):
                    dst["crop"] = merge_crop(dst["crop"], piece)
                else:
                    back = piece if back is None else merge_crop(back, piece)
            sr["crop"] = back
    elif w_old and not w_new and fr.get("crop"):                              # the whole's holder now holds part: its crop with it
        h = next((x for x in w_old if x in by), None)
        if h is not None and not by[h].get("crop"):
            by[h]["crop"], fr["crop"] = fr["crop"], None
    fr["held_whole"] = list(w_new)
    fr["shares"] = [by[h] for h in new] + [r for r in recs if r["holder"] not in new and r.get("crop")]


# ---------------------------------------------------------------------------------------------------------------------- primitives
def p_set_share(w, parcel, holder, field, value):
    """A field holding's record (D2-172): its crop, soil, broken ground; holder None is the unclaimed plots (the parcel's own)."""
    record(_field(w, parcel), holder)[field] = value
    return value


def p_shares(w, parcel, carry=False):
    """A field's holdings brought in line with its claims (sync)."""
    sync(w, parcel, carry)
    return len(shares(field(w, parcel)))


def p_reap(w, parcel, qty, holder=None) -> float:
    """The `reap` primitive: taken from a holding's standing crop (holder None: the unclaimed plots', or the field held whole)."""
    return reaped(w, parcel, holder, qty)


def reaped(w, parcel, holder, qty) -> float:
    """Taken from a holding's standing crop (D2-172; none: the unclaimed plots'), its ground with it: what was there to take."""
    c = record(field(w, parcel), holder)["crop"]
    q = min(qty, c["left"])
    if c["left"] > 1e-9 and "area_left" in c:
        c["area_left"] = round(c["area_left"] * (1 - q / c["left"]), 6)
    c["left"] = round(c["left"] - q, 4)
    c["reaped"] = True
    return q


def _on_parcel(kw):
    return [("parcel", kw["parcel"])] if kw.get("parcel") is not None else []


PRIMITIVES = {"reap": (p_reap, _on_parcel), "set_share": (p_set_share, _on_parcel), "shares": (p_shares, _on_parcel)}
"""Farming's primitives (world.PRIMITIVES): a crop reaped, a holding's field set, the holdings following the claims."""


# ---------------------------------------------------------------------------------------------------------------------- a holding
def _share(w, at, pid, holder, field, value):
    w.apply("set_share", at, parcel=pid, holder=holder, field=field, value=value)


def trampled(w, at, pid, holder, qty, by, holders) -> None:
    """A herd ate and trampled qty of a holding's standing crop (D2-123): reaped from it, and the crop marks who did it and how
    much it has lost so far (`trampled`: day, by, the herd's holders, qty)."""
    w.apply("reap", at, parcel=pid, qty=qty, **({"holder": holder} if holder is not None else {}))
    c = dict(record(field(w, pid), holder)["crop"])
    c["trampled"] = {"day": w.d, "by": by, "holders": holders, "qty": round(float((c.get("trampled") or {}).get("qty", 0.0)) + qty, 4)}
    crop_now(w, at, pid, holder, c)


def crop_now(w, at, pid, holder, c) -> None:
    """A holding's crop as it stands now (sown, tended, marked, reaped, trampled), or none."""
    _share(w, at, pid, holder, "crop", c)


def soil_now(w, at, pid, holder, fert) -> None:
    """A holding's soil (its fertility, D4-39): dunged, rested, grazed, turned under."""
    _share(w, at, pid, holder, "fertility", fert)


def broken_now(w, at, pid, holder, broken) -> None:
    """A holding's broken ground, its plots ready to sow."""
    _share(w, at, pid, holder, "broken", broken)


def dead_now(w, at, pid, holder, dead) -> None:
    """A dead crop standing on a holding until its ground is worked (D4-106), or none."""
    _share(w, at, pid, holder, "dead", dead)


def crop_ended(w, at, pid, holder, c, fert, dead=False) -> None:
    """A crop's slot ended (D4-39): standing dead if killed (D4-106), the soil after it, what it was, the ground fallow from today."""
    if dead:
        dead_now(w, at, pid, holder, {"kind": c["kind"], "day": w.d})
    soil_now(w, at, pid, holder, fert)
    _share(w, at, pid, holder, "last_crop", c["crop"])
    _share(w, at, pid, holder, "last_kind", c["kind"])
    crop_now(w, at, pid, holder, None)
    _share(w, at, pid, holder, "fallow_since", w.d)


def strip_dug_now(w, at, pid, holder, units) -> None:
    """The digging done towards a holding's next strip (u3 §1.3)."""
    _share(w, at, pid, holder, "strip_dug", units)


def strips_now(w, at, pid, holder, strips) -> None:
    """A holding's strips (u3 §1.3), or none."""
    _share(w, at, pid, holder, "strips", strips)


def works_now(w, at, pid, wk) -> None:
    """A field's works (D2-66: ditches and banks, terraces): the work done, kept, waiting on a leader."""
    _share(w, at, pid, None, "works", wk)


def became_field(w, at, pid, fertility) -> None:
    """Ground cleared to a field (Zach, 24 Oct): fallow, unbroken, its soil as the clearing leaves it."""
    crop_now(w, at, pid, None, None)
    _share(w, at, pid, None, "last_crop", "fallow")
    broken_now(w, at, pid, None, 0.0)
    soil_now(w, at, pid, None, fertility)


def built_over(w, at, pid) -> None:
    """Ground cleared for building (02zh §8): no crop, no holdings."""
    crop_now(w, at, pid, None, None)
    _share(w, at, pid, None, "shares", None)
