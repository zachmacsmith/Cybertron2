"""Farming and cattle (spec/economy/production.md, livestock.md; D2-52 to D2-54, D2-59, D2-63, D4-38 to D4-45).

A field is counted in plots (D4-40, D2-59: about 16 seed a sowing). Its crop record holds the seed sown (in plot-equivalents of
seed: dibbled seed counts for more), the share of it on broken soil, the weeding done, what is left and how much ground is left to
reap; what is left is always recomputed from those. The soil's fertility multiplies the harvest; each crop takes from it and restores
it toward a level; fallow, grazing and dung restore it too (D4-39). A crop grows from the day sown for its share of the year; the
cold kills what is still growing unless it is hardy; the same crop twice is likelier to fail (D2-53).

Cattle are one kind with roles (D2-63): cows, oxen, bulls, and young counted with the herd. A herd grazes the parcel it is on, eats
fodder from its holder's stores where the grass runs short, breeds where a bull is with the cows and the herd is fed (D4-44), wears
its pasture down if too many (D4-45), drops dung where it stands, and strays into crops if nobody watches it.

The acts (sow, hoe, plough, weed, manure, reap, herd, milk, slaughter, drive) see only `Here` and `Mind` (D4-35); `night` is the
engine's.
"""
from __future__ import annotations
from cybertron2.engine.features.herding import api as HG
from cybertron2.engine.owners import parcels as PA
from cybertron2.engine.features.farming.state import (  # noqa: F401  the holdings' queries and operations
    REC, _parcels, became_field, broken_now, crop_ended, crop_now, dead_now, field, holdings, layout, plots_of, record, records, shares, soil_now, unclaimed, whole,
    seeded, works_now)

import math

from cybertron2.engine import knowledge as KN
from cybertron2.engine import packs as PK
from cybertron2.engine.data import CLEARING, CROP_OF, CROPS, FENCES, ITEMS, PHYSICS, SEASONS, SEED_CROP, TECHNIQUES, TURF
from cybertron2.engine.here import Refused, show
from cybertron2.engine.outcomes import Bern

from cybertron2.engine.features.herding.api import ROLE_WORD  # the herds' queries farm reads
from cybertron2.engine.features.weather import api as EV


# ---------------------------------------------------------------------- crops: shared arithmetic
def weed_gain(f, units_a_plot) -> float:
    return float(f["weed_max"]) * (1 - math.exp(-units_a_plot / float(f["weed_tau"])))


def crop_left(f, c) -> float:
    """What a crop will give if reaped now: its base, weeding, the ground still standing, and the rot."""
    if c.get("failed") and c.get("shown_failed"):
        return 0.0
    area = max(1e-9, c["area"])
    gain = weed_gain(f, c.get("weeded", 0.0) / area)
    return round(c["base"] * (1 + gain) * (c["area_left"] / area) * c.get("rot", 1.0), 4)


def normalise_crop(size, c, day, grow) -> dict:
    """A seeded crop ({kind, left, ripe_day}) in the full record, on `size` plots unless it says its area."""
    fam = CROP_OF.get(str(c.get("kind", "grain")).lower(), "grain")
    area = float(c.get("area", size))
    left = float(c.get("left", 0.0))
    out = {"kind": c.get("kind", fam), "crop": fam, "sown": int(c.get("sown", int(c.get("ripe_day", day)) - grow)),
           "ripe_day": int(c.get("ripe_day", day + grow)), "window": int(c.get("window", 2)),
           "seed": float(c.get("seed", area * float(_f_default()["plot_seed"]))),
           "area": area, "area_left": area, "broken": float(c.get("broken", 0.0)), "weeded": 0.0, "base": left, "rot": 1.0,
           "failed": bool(c.get("failed", False)), "hardy": CROPS[fam]["hardy"], "sower": c.get("sower")}
    out["left"] = crop_left(_f_default(), out)
    return out


def _f_default():
    from cybertron2.engine.data import PHYSICS
    return PHYSICS["farming"]


def grow_days(year, fam) -> int:
    return max(2, round(year * float(CROPS[fam]["share"])))


def crop_base(f, seed_eq, broken_share, fert, ground, skill_yield=1.0) -> float:
    """What a sowing will give before weeding (D4-38, D2-64, D2-66): seed x (ratio + break_gain on broken soil) x the soil x the
    ground x the sower's skill. Pure: the engine and the capacity model both use it."""
    return seed_eq * (float(f["ratio"]) + float(f["break_gain"]) * broken_share) * fert * ground * skill_yield


def fail_chance(f, last_crop, fam) -> float:
    """The chance a sowing fails (D2-53): higher after the same crop."""
    return float(f["fail"][1] if last_crop == fam else f["fail"][0])


# ---------------------------------------------------------------------- growth by the season (D4-106; proposals/crop_growth.md)
def rate(fam, season) -> float:
    """A crop's growth in a season, as a share of its full rate (CROPS growth)."""
    return float((CROPS[fam].get("growth") or {}).get(season, 1.0))


def started(c, day=None) -> dict:
    """A crop record with its growth fields: an older record (or a world file's {kind, left, ripe_day}) is read as growing at its
    full rate toward its ripe day, already up."""
    if c.get("progress") is not None:
        return c
    c = dict(c)
    g = max(1, int(c["ripe_day"]) - int(c.get("sown", c["ripe_day"])))
    d = int(c.get("sown", 0)) if day is None else day
    left = int(c["ripe_day"]) - d                                               # what it has still to grow, at the full rate
    if left > g:
        g, progress = left, 0.0
    else:
        progress = min(1.0, max(0.0, 1 - left / g))
    c.update({"g": g, "progress": round(progress, 4), "q": 0.0, "n": 0, "lying": False, "stand": 1.0, "wintered": False})
    return c


def grow_night(c, season, cold, f) -> tuple:
    """One night of a crop (pure: the engine's night and the capacity model both call it). Returns (crop, what happened): "lost"
    (seed lying in cold ground, a share lost), "up" (it came up), "frost" (a tender crop thinned by the cold), "killed", "ripe"."""
    c = dict(c)
    fam = c["crop"]
    r = rate(fam, season)
    if c.get("progress", 0.0) >= 1.0:
        return c, None
    if c.get("lying"):
        if r > 0 and not cold:
            c["lying"] = False
            happened = "up"
        else:
            k = 1 - float(f["lie_loss"])
            c["base"], c["stand"] = round(c["base"] * k, 4), round(c.get("stand", 1.0) * k, 4)
            return c, "lost"
    else:
        happened = None
    if not c.get("hardy") and (season == "winter" or cold):
        k = 1 - float(f["frost_loss"])
        c["area_left"], c["stand"] = round(c["area_left"] * k, 6), round(c.get("stand", 1.0) * k, 4)
        if c["area_left"] < 0.02 * max(1e-9, c["area"]):
            c["area_left"] = 0.0
            return c, "killed"
        happened = "frost"
    if season == "winter":
        c["winter_n"] = int(c.get("winter_n", 0)) + 1
        c["wintered"] = c["winter_n"] >= int(f["vernal"])
    c["progress"] = round(c.get("progress", 0.0) + r / max(1, int(c["g"])), 6)
    if CROPS[fam].get("needs_winter") is not None and not c.get("wintered") and c["progress"] >= 0.9:
        c["stalled"] = int(c.get("stalled", 0)) + 1                           # winter grain will not head without its winter
        if c["stalled"] < max(2, int(c["g"])):                               # a whole growing time without one: it heads, poorly
            c["progress"] = 0.9
        else:
            c["no_winter"] = True
    if not (season == "winter" and c.get("hardy")):                          # a hardy crop's winter rest is no harm to it
        c["q"], c["n"] = round(c.get("q", 0.0) + r, 4), int(c.get("n", 0)) + 1
    if c["progress"] >= 1.0 - 1e-9:
        qual = c["q"] / c["n"] if c["n"] else 1.0
        if CROPS[fam].get("needs_winter") is not None and (not c.get("wintered") or c.get("no_winter")):
            qual *= float(CROPS[fam]["needs_winter"])
        c["quality"] = round(qual, 4)
        c["base"] = round(c["base"] * qual, 4)
        c["progress"] = 1.0
        return c, "ripe"
    return c, happened


def season_run(fam, start, season_of, g, f, cold_of=None, horizon=None) -> tuple:
    """A sowing of `fam` on day `start`, run night by night by grow_night: (nights to ripe or None, what a unit of base gives then,
    its quality). `season_of(day)` and `cold_of(day)` read the calendar. The capacity model's crop year and the lore read this."""
    c = {"crop": fam, "base": 1.0, "area": 1.0, "area_left": 1.0, "hardy": bool(CROPS[fam]["hardy"]), "g": g, "progress": 0.0,
         "q": 0.0, "n": 0, "lying": True, "stand": 1.0, "wintered": False}
    for k in range(int(horizon or 4 * g + 64)):
        d = start + k
        c, what = grow_night(c, season_of(d), bool(cold_of(d)) if cold_of else season_of(d) == "winter", f)
        if what == "killed":
            return None, 0.0, 0.0
        if what == "ripe":
            return k + 1, c["base"] * c["area_left"], c.get("quality", 1.0)
    return None, 0.0, 0.0


def projected_ripe(c, season_of, cold_of, day, f, horizon=200):
    """The day a growing crop will be ripe, by its own nights from `day` on (None: the cold will take it first)."""
    for k in range(horizon):
        c, what = grow_night(c, season_of(day + k), cold_of(day + k), f)
        if what == "killed":
            return None
        if c.get("progress", 0.0) >= 1.0:
            return day + k + 1
    return None


def set_projection(c, w, at, day, f) -> dict:
    """ripe_day as the crop's own projection at its field's place (never sooner than the day after tomorrow while it is growing),
    and `never` where the cold there will take it first (D4-111)."""
    if c.get("progress", 0.0) >= 1.0:
        return c
    r = projected_ripe(c, lambda d: w.calendar(d)["season"], lambda d: EV.cold(w, at, d), day, f)
    c["never"] = r is None
    c["ripe_day"] = max(day + 2, r if r is not None else day + 2 * w.year_days())
    return c


def frost_kills(c, season) -> bool:
    """Whether the frost kills a crop still growing in this season (D2-53): winter, unless it is hardy."""
    return season == "winter" and not c.get("hardy")


def base(par) -> float:
    """The land's own fertility (D4-112): a parcel's `land.base_fertility`, 1.0 if the land does not say. Every level the soil
    comes back toward (rest, grazing, dung, a crop's restoring, a new clearing) is the table's level times this, so dung cannot
    make poor ground rich: it raises a soil by a share of what that ground can be."""
    return float((par.get("land") or {}).get("base_fertility", 1.0))


def fallow_gain(f, fert, slot, base=1.0) -> float:
    """A resting plot's night (D4-39): it comes back toward the land's base (D4-112) so that a grain crop's slot of rest restores
    the fallow share."""
    d = 1 - (1 - float(f["fallow"])) ** (1 / slot)
    return round(fert + d * max(0.0, float(base) - fert), 4)


def manure_gain(f, fert, plots=1.0, of=1.0, base=1.0) -> float:
    """Dung spread on `plots` of a holding's `of` plots (D4-39), toward the dung level times the land's base (D4-112)."""
    r, level = f["manure"]
    return round(fert + float(r) * max(0.0, float(level) * float(base) - fert) * plots / max(1.0, of), 4)


def soil_step(f, fert, fam_or_state, base=1.0) -> float:
    """One crop slot's effect on the soil (02l §2): a crop takes its share, then the soil comes back toward a level, times the
    land's base (D4-112)."""
    if fam_or_state in CROPS:
        c = CROPS[fam_or_state]
        fert *= 1 - float(c["takes"])
        r, level = c["restores"]
    elif fam_or_state == "grazed":
        r, level = f["grazed"]
    else:
        r, level = float(f["fallow"]), 1.0
    return round(fert + float(r) * max(0.0, float(level) * float(base) - fert), 4)


def soil_word(fert) -> str:
    return "worn out" if fert < 0.55 else "tired" if fert < 0.8 else "good" if fert < 1.05 else "rich"


LAND = ("field", "pasture", "meadow")                                      # covers whose claims may name plots


def _standing(fr) -> list:
    return [(h, r, r["crop"]) for h, r in records(fr) if r.get("crop")]


def standing(x, pid) -> list:
    """[(holder, record, crop)] for each crop on a parcel (`x`: the world, or a Here)."""
    return _standing(field(x, pid))


def main_rec(x, pid) -> tuple:
    """The holding that stands for the whole field where one is wanted (a view, the village's overview): the one with the most crop
    standing, else the one with the most plots."""
    fr = field(x, pid)
    st = [(h, r) for h, r, c in _standing(fr)]
    if st:
        return max(st, key=lambda hr: float(hr[1]["crop"].get("area_left", 0.0)))
    return max(records(fr), key=lambda hr: plots_of(x, pid, hr[0]))


def main_crop(x, pid):
    """The field's largest standing crop (D2-172); on other ground, the seed sown on it (D4-106)."""
    return main_rec(x, pid)[1].get("crop") if _par(x, pid).get("cover") == "field" else field(x, pid).get("crop")


def view(x, pid, holder) -> dict:
    """The parcel as one holding shows it (holder None: the field held whole, or its unclaimed plots; any other ground as it is):
    the parcel with its farming record, that holding's crop and soil over it. A copy, for reading."""
    fr = field(x, pid)
    out = {**_par(x, pid), **fr}
    if holder is not None:
        r = record(fr, holder) or {}
        out.update({k: r.get(k) for k in REC})
    return out


def field_fertility(x, pid) -> float:
    """The field's soil over all its plots (an export, a summary)."""
    fr = field(x, pid)
    parts = [(plots_of(x, pid, h), float(r["fertility"])) for h, r in records(fr) if plots_of(x, pid, h) > 0]
    tot = sum(n for n, _ in parts)
    return round(sum(n * f for n, f in parts) / tot, 4) if tot else float(fr.get("fertility", 1.0))


def fertility(x, pid) -> float:
    """A parcel's soil (the field held whole or its unclaimed plots; any other ground's own), for those outside farming who read
    it (wild plants, a clearing): every parcel has a farming record."""
    return float(field(x, pid).get("fertility", 1.0))


def named(x, pid) -> bool:
    """Whether a field's holdings are told apart in words: more than one crop on it, or a holding of only part of it. A field held
    whole, by one claim or several, reads as before."""
    if _par(x, pid).get("cover") != "field":
        return False
    fr = field(x, pid)
    if len(_standing(fr)) > 1:
        return True
    size = int(_par(x, pid)["size"])
    return any(0 < plots_of(x, pid, h) < size for h, _ in records(fr))


def _par(x, pid) -> dict:
    """The parcel itself (its cover, size, name, ground, land): the parcels owner's record."""
    return _parcels(x)[pid]


def who_words(names, x) -> str:
    """A holder in words: a household's name ("the Reeds"), else the person's."""
    return names.get(x, x) if x is not None else "nobody"


def short_words(names, x) -> str:
    return who_words(names, x).removeprefix("the ")


def possessive(names, x) -> str:
    w_ = who_words(names, x)
    return w_ + ("'" if w_.endswith("s") else "'s")


def owner(fr, holder):
    """Who a record is: a part holder, the first holder of the whole, or None (the unclaimed plots). `fr`: the field's record."""
    if holder is not None:
        return holder
    w_ = whole(fr)
    return w_[0] if w_ else None


def the_crop(names, x, pid, holder, c) -> str:
    """'the barley', or on a field held in shares 'the Reeds' barley' (the unclaimed plots' crop: 'the barley on the unclaimed plots')."""
    if not named(x, pid):
        return f"the {c['kind']}"
    o = owner(field(x, pid), holder)
    return f"the {c['kind']} on the unclaimed plots" if o is None else f"{possessive(names, o)} {c['kind']}"


def the_part(names, x, pid, holder) -> str:
    """The field, or on a field held in shares one holding's part of it."""
    nm = _par(x, pid)["name"]
    if not named(x, pid):
        return nm
    o = owner(field(x, pid), holder)
    return f"the unclaimed part of {nm}" if o is None else f"{possessive(names, o)} part of {nm}"


def held_words(names, par, claims) -> str:
    """'Reeds 3, Webbs 2, Coles 1; 1 unclaimed' and the disputes ('the Wynns claim 2 of the Reeds' plots'), for a parcel whose claims
    name plots; '' for one held whole."""
    if not any(c.get("plots") is not None for c in claims):
        return ""
    size = int(par["size"])
    hold = holdings(claims, size)
    bits = [f"{short_words(names, h)} {n}" for h, n in hold.items()]
    free = max(0, size - sum(hold.values()))
    out = "held: " + ", ".join(bits) + (f"; {free} unclaimed" if free else "")
    for c in claims:
        if c.get("of") and c.get("over"):
            out += f"; {who_words(names, c['claimant'])} claim{'s' if c['claimant'] not in names else ''} {c['over']} of {possessive(names, c['of'])} plots"
    if sum(hold.values()) > size and not any(c.get("of") for c in claims):
        out += f" (disputed: {sum(hold.values())} claimed of {size})"
    return out


def crop_words(names, x, pid) -> str:
    """'barley on 4 (Reeds 3, Webbs 1), beans on 1 (Coles), 1 fallow': what stands on a field, by holding where it is held in shares."""
    size = float(_par(x, pid)["size"])
    fr = field(x, pid)
    kinds = {}
    for h, r, c in _standing(fr):
        if c.get("area_left", 0.0) <= 1e-6:
            continue
        kinds.setdefault(c["kind"], []).append((h, float(c["area"])))
    bits, used = [], 0.0
    for kind, parts in kinds.items():
        tot = sum(a for _, a in parts)
        used += tot
        who = ""
        if named(x, pid):
            who = " (" + ", ".join((short_words(names, owner(fr, h)) if owner(fr, h) is not None else "unclaimed")
                                   + (f" {round(a, 1):g}" if len(parts) > 1 else "")
                                   for h, a in parts) + ")"
        bits.append(f"{kind} on {round(tot, 1):g}{who}")
    rest = size - used
    if bits and rest > 0.05:
        bits.append(f"{round(rest, 1):g} fallow")
    return ", ".join(bits)


def seed_record(w, pid, par, p, st) -> None:
    """A parcel's farming record from its world-file entry, whatever its cover (D2-114): its soil (fertility, broken ground, the
    last crop); with farming switched on (W-69), its seeded field works (D2-66: `works: {done: plots}`) and standing crop."""
    rec = {"crop": None, "fertility": float(p.get("fertility", (p.get("land") or {}).get("base_fertility", 1.0))),
           "broken": float(st.get("broken", 0.0)), "last_crop": st.get("last_crop"), "last_kind": st.get("last_kind"), "works": None}
    if PK.on({"pack": "farming"}, PK.of(w)):
        if st.get("works"):
            gw = st["works"]
            tech_y = 40.0 if par.get("ground") == "wet" else 60.0
            rec["works"] = {"ground": par.get("ground"), "done": float(gw.get("done", par["size"])), "kept": 0.0, "pending": {},
                            "units": float(gw.get("done", par["size"])) * tech_y}
        if st.get("crop"):
            fam = CROP_OF.get(str(st["crop"].get("kind", "grain")).lower(), "grain")
            rec["crop"] = normalise_crop(par["size"], st["crop"], 0, grow_days(w.year_days(), fam))
    seeded(w.s, pid, rec)


def seed_crops(w, pid, rows) -> None:
    """A world file's crops by holding (`state: {crops: [{holder, kind, left, ripe_day, plots?}]}`), after the claims are in."""
    fr = field(w, pid)
    for row in rows:
        h = row.get("holder")
        h = None if h in whole(fr) else h
        rec = record(fr, h)
        if rec is None:
            raise ValueError(f"{pid}: a crop for {h!r}, who holds no plots of it")
        fam = CROP_OF.get(str(row.get("kind", "grain")).lower(), "grain")
        area = float(row.get("plots", plots_of(w, pid, h)))
        rec["crop"] = normalise_crop(area, {**row, "area": area}, 0, grow_days(w.year_days(), fam))
        rec["crop"]["sower"] = row.get("sower", h)


def claim_plots(here, key, claimant, plots) -> str:
    """A claim of n plots of a field, pasture or meadow (D2-163): of the unclaimed plots first; any more overlaps what others hold,
    which is recorded as a dispute, never refused (D4-23). The overlap is counted against the holder with the most plots there.
    Farming's act (DA-25 3a), where verbs assembled it from LAND, holdings, names_of and possessive."""
    par = here.parcels()[key]
    if par["cover"] not in LAND:
        raise Refused(f"{par['name']} is not held in plots; claim it whole")
    try:
        n = int(float(plots))
    except (TypeError, ValueError):
        raise Refused("plots must be a whole number")
    size = int(par["size"])
    if n < 1:
        raise Refused("claim at least one plot")
    n = min(n, size)
    hold = holdings(here.claims(("parcel", key)), size)
    free = max(0, size - sum(hold.values()))
    over = max(0, n - free)
    mine = {claimant, here.household(), here.name}
    others = sorted(((h, k) for h, k in hold.items() if h not in mine), key=lambda hk: -hk[1])
    of = others[0][0] if over and others else None
    over = min(over, hold.get(of, 0)) if of else 0
    here.apply("claim", thing=("parcel", key), claimant=claimant, rights="all", grounds="claimed", plots=n,
               **({"of": of, "over": over} if of else {}))
    names = names_of(here)
    who = names.get(claimant, claimant)
    what = f"{n} plot{'s' if n != 1 else ''} of {par['name']}"
    clash = f", {over} of them {possessive(names, of)}" if of else ""
    here.event("claim", f"{here.name} claimed {what}" + ("" if claimant == here.name else f" for {who}") + clash, actor=here.name,
               about=[f"parcel:{key}"], salience=0.7 if of else 0.5, tags=["land"], concerns=here.holders_people(("parcel", key)))
    return (f"You claimed {what}" + ("" if claimant == here.name else f" for {who}") + "."
            + (f" {over} of them {'is' if over == 1 else 'are'} {possessive(names, of)}: a dispute." if of else ""))


def field_from_clearing(here, pid) -> None:
    """A parcel whose clearing is done becomes a field, fallow, its soil as the clearing leaves it, from the ground it was (DA-25 3a:
    farming's act, where verbs assembled it from fertility, base and became_field)."""
    p = here.parcels()[pid]
    fert = fertility(here, pid)
    fert = fert if fert != base(p) else float(CLEARING["fertility"][p["cover"]]) * base(p)
    here.do(PA.cleared_to_field, pid)
    here.do(became_field, pid, fert)


def names_of(here_or_w) -> dict:
    """{household id: its name}, from a Here or the world."""
    if hasattr(here_or_w, "households"):
        return {iid: h["name"] for iid, h in here_or_w.households().items()}
    return {iid: h["name"] for iid, h in here_or_w.s["institutions"].items() if h.get("kind") == "household"}


def _mine(here, a, key=None) -> list:
    """Whose holdings are one's own: the party one acts for, else oneself and one's household, and any share held jointly with one."""
    if a.get("for"):
        from cybertron2.engine import acting as AC
        return [AC.party_of(here, a["for"])]
    out = [x for x in (here.name, here.household()) if x]
    if key is not None:
        out += [c["claimant"] for c in here.claims(("parcel", key)) if here.name in (c.get("joint") or []) and c["claimant"] not in out]
    return out


def own_records(here, key, a) -> list:
    """The holders' keys of one's own records on a field, in order: one's part holdings, and the field's own record (None) where it
    is held whole by one's own."""
    fr = field(here, key)
    mine = _mine(here, a, key)
    out = [h for h in mine if record(fr, h) is not None]
    if any(x in mine for x in whole(fr)):
        out.append(None)
    return out


def on_holder(here, key, x):
    """The holding named by `on`: a household or a person holding plots of this field (or "unclaimed")."""
    par, fr = here.parcels()[key], field(here, key)
    low = str(x or "").strip().lower().removeprefix("the ").removesuffix("'s").removesuffix("'").removesuffix(" plots")
    if low in ("unclaimed", "unclaimed plots", "nobody", "no one"):
        return None
    names = names_of(here)
    for h in [r["holder"] for r in shares(fr)] + whole(fr):
        nm = names.get(h, h).lower()
        if low in {h.lower(), h.lower() + "s", nm, nm.removeprefix("the ")}:
            return None if h in whole(fr) else h
    held = ", ".join(who_words(names, h) for h in whole(fr) + [r["holder"] for r in shares(fr)])
    raise Refused(f"nobody called {x!r} holds plots of {par['name']}" + (f" (it is held by {held})" if held else " (nobody holds any of it)"))


def _why(here, key, holder, y, f) -> str:
    """'' if this field work can be done on this holding's plots now, else why not."""
    rec = record(field(here, key), holder) or {}
    c = rec.get("crop")
    names = names_of(here)
    part = the_part(names, here, key, holder)
    n = plots_of(here, key, holder)
    if y == "break":
        if c and c.get("area_left", 0.0) > 1e-6:
            return ""                                                          # it is turned under (D4-106)
        if float(rec.get("broken") or 0.0) + (c["area"] if c else 0.0) >= n - 1e-6:
            return f"{part} is broken and ready for sowing" if not c else f"the rest of {part} is broken and ready for sowing"
        return ""
    if y == "manure":
        return "" if n > 0 else f"there is no ground of {part} to manure"
    if not c or c["area_left"] <= 1e-6:
        return f"there is no ripe crop in {part} to choose seed from" if y == "select" else f"there is no crop in {part}"
    the = the_crop(names, here, key, holder, c)
    if y == "select":
        if here.day < int(c["ripe_day"]):
            return f"there is no ripe crop in {part} to choose seed from"
        if c.get("selected_by") == here.name:
            return f"you have chosen the seed from {part} already"
        return ""
    if c.get("failed") and c.get("shown_failed"):
        return f"{the} in {here.parcels()[key]['name']} has failed"
    return ""                                                                  # green, ripe, clean: all done, and work by what is there


def target(here, key, y, a, f):
    """Whose holding a field work falls on (D2-172): the one named by `on`; else one's own (the party's, one's own, one's
    household's) where one has one with something to work; else the unclaimed plots; else, where only one holding has work of
    this kind to do, that one (a field held whole by others, as before); else one must say whose."""
    par, fr = here.parcels()[key], field(here, key)
    if a.get("on"):
        h = on_holder(here, key, a["on"])
        why = _why(here, key, h, y, f)
        if why:
            raise Refused(why)
        return h
    crop_work = y in ("crop", "tend", "select")
    relevant = (lambda h, r: bool(r.get("crop"))) if crop_work else (lambda h, r: plots_of(here, key, h) > 0)
    mine = own_records(here, key, a)
    recs = records(fr)
    own = [(h, record(fr, h)) for h in mine if relevant(h, record(fr, h))]
    if own:
        for h, _ in own:
            if not _why(here, key, h, y, f):
                return h
        raise Refused(_why(here, key, own[0][0], y, f))
    rest = [(h, r) for h, r in recs if relevant(h, r) and h not in mine]
    ok = [h for h, _ in rest if not _why(here, key, h, y, f)]
    if None in ok:
        return None
    if len(ok) == 1:
        return ok[0]
    if not ok:
        if rest:
            raise Refused(_why(here, key, rest[0][0], y, f))
        raise Refused(f"there is no crop in {par['name']}" if crop_work else f"there is no ground of {par['name']} to work")
    names = names_of(here)
    raise Refused(f"more than one holding in {par['name']} could be worked so: say whose with \"on\" ("
                  + ", ".join(who_words(names, h) for h in ok) + ")")


def against(here, key, holder) -> str:
    """Working another's holding is allowed and seen (D2-172): the words for it ('' for one's own or the unclaimed plots)."""
    o = owner(field(here, key), holder)
    if o is None or holder in own_records(here, key, {}):
        return ""
    return f" on {possessive(names_of(here), o)} plots"


# ---------------------------------------------------------------------- working beasts (a plough team: item 2's pair)


def beasts_note(here, t) -> str:
    """Working beasts others hold (D4-114): allowed and seen, as using their land is (D4-23). The words for the result, and an
    event at the place that those who hold the beasts are concerned in."""
    used = [HG.working(here, role, n)[0] for role, n in (t.get("animals") or {}).items() if HG.working(here, role, n)]
    hh = here.households()
    notes = []
    for hid in dict.fromkeys(used):
        if HG.own_or_free(here, hid):
            continue
        holders = [c["claimant"] for c in here.claims(("herd", hid)) if c["claimant"] not in (here.name, here.household(), "anyone")]
        names = " and ".join(hh[x]["name"] if x in hh else x for x in holders)
        people = sorted({m for x in holders for m in (hh[x]["members"] if x in hh else [x])})
        herd = HG.herd_names(here)[hid]
        here.event("use", f"{here.name} worked {herd}'s beasts, which {names} hold", actor=here.name, about=[f"herd:{hid}"],
                   salience=0.45, tags=["animals"], concerns=people)
        notes.append(f"with {herd}'s beasts, which {names} hold{'s' if len(holders) == 1 else ''}")
    return (" (" + "; ".join(notes) + ")") if notes else ""


def team_shortfall(here, t) -> str:
    """What is missing for work that needs animals or equipment at hand (the plough: a yoked pair, a plough, harness)."""
    for role, n in (t.get("animals") or {}).items():
        if not HG.working(here, role, n):
            return f"it needs {n} {ROLE_WORD[role][0 if n == 1 else 1]} you may use, here"
    for item, n in (t.get("uses") or {}).items():
        have = KN.available(here, item)
        if have + 1e-9 < n:
            return f"it needs {n} {item} to hand (you have {show(have)})"
    return ""


# ---------------------------------------------------------------------- the acts (Here and Mind only)
def act(here, mind, tech, key, place_name, out, m, tm, a) -> tuple:
    """The farming and cattle yields. Returns (got, gives, word, thing)."""
    t = TECHNIQUES[tech]
    y = t["yield"]
    k = y["kind"]
    f = here.p["farming"]
    if k == "sow":
        return _sow(here, mind, tech, key, place_name, out, m, a, f)
    if k == "works":
        return _works(here, mind, tech, key, place_name, out, m * tm, a, y)
    if k == "fence":
        return _fence(here, mind, tech, key, place_name, out, m * tm, a, y)
    if k == "gate":
        return _gate(here, key, place_name, y["gate"])
    if k in ("pull", "dig_strip"):                                              # the strip (u3 §1.3; farming/strips.py)
        from cybertron2.engine.features.farming import strips as STR
        return STR.pull(here, mind, tech, key, place_name, out, m * tm, a, f) if k == "pull" else STR.dig(here, mind, tech, key, place_name, m * tm, a, f)
    if k in ("select", "break", "tend", "manure", "crop"):                      # on whose holding (D2-172)
        h = target(here, key, k, a, f)
        a["_on"] = h
        par, fr = here.parcels()[key], field(here, key)
        names = names_of(here)
    if k == "select":
        c = dict(record(fr, h)["crop"])
        c["selected_by"] = here.name
        here.do(crop_now, key, h, c)
        return 0.0, None, f"You went through {the_crop(names, here, key, h, c)} in {place_name}, marking the best ears to keep for seed.", ("parcel", key)
    if k == "break":
        got, g, word, thing = _break(here, tech, key, place_name, out, m * tm, f, h)
        note = beasts_note(here, TECHNIQUES[tech]) if TECHNIQUES[tech].get("animals") else ""   # others' oxen: seen (D4-114)
        return got, g, (word[:-1] + note + "." if note and word.endswith(".") else word + note), thing
    if k == "tend":
        c = started(dict(record(fr, h)["crop"]), here.day)
        the = the_crop(names, here, key, h, c)
        if c.get("progress", 0.0) >= 1.0:                                      # done, and to no purpose (D4-106)
            return 0.0, None, f"You weeded {the} in {place_name}, but it is ripe: weeding now does it no good.", ("parcel", key)
        clean = weed_gain(f, c.get("weeded", 0.0) / max(1e-9, c["area"])) >= float(f["weed_max"]) * 0.95
        c["weeded"] = round(c.get("weeded", 0.0) + m, 4)
        c["left"] = crop_left(f, c)
        here.do(crop_now, key, h, c)
        if clean:
            return 0.0, None, f"You weeded {the} in {place_name}, but it was as clean as weeding makes it: your work gained nothing.", ("parcel", key)
        return 0.0, None, f"You weeded {the} in {place_name}: it will bear more.", ("parcel", key)
    if k == "manure":
        rec = record(fr, h)
        n = float(plots_of(here, key, h))
        plots = min(n, float(y["plots"]) * m)
        new = manure_gain(f, rec["fertility"], plots, n, base(par))
        here.do(soil_now, key, h, new)
        return 0.0, None, f"You spread dung on {the_part(names, here, key, h)}: the soil will be the better for it.", ("parcel", key)
    if k == "crop":
        return _reap(here, tech, key, place_name, out, m * tm, f, y, h)
    raise Refused(f"{tech} cannot be done that way")


def ground_mult(p, x, pid) -> float:
    """A plot's yield from its ground (D2-66): wet or hill ground yields less until field works bring it to 1.0."""
    par = _par(x, pid)
    pen = float(p["ground"].get(par.get("ground") or "", 1.0))
    wk = field(x, pid).get("works") or {}
    done = min(1.0, float(wk.get("done", 0.0)) / max(1.0, float(par["size"]))) if wk.get("ground") == par.get("ground") else 0.0
    return round(pen + (1 - pen) * done, 4)


def master_share(here, mind, tech) -> float:
    lo, hi = KN.curve(tech, mind.packs)
    return max(0.0, min(1.0, (KN.skill(mind, tech) - lo) / (hi - lo)))


def _works(here, mind, tech, key, place_name, out, mult, a, y):
    """A field work as a project on the plot (D2-66): work by anyone counts on a day one who knows the technique works on it."""
    par = here.parcels()[key]
    wk = dict(field(here, key).get("works") or {"ground": y["ground"], "units": 0.0, "done": 0.0, "kept": 0.0, "pending": {}})
    size = float(par["size"])
    leads = KN.level(mind, tech) in ("capable", "known")
    stone = float(y.get("stone", 0.0)) / float(y["units"]) * mult
    if stone > 0:
        from cybertron2.engine import acting as AC
        AC.consume(here, {"stone": round(stone, 3)}, extra=AC.source(here, a.get("for") and here.household(), out))
    if wk["done"] >= size - 1e-6:                                              # finished: this is upkeep (mending)
        wk["kept"] = round(wk.get("kept", 0.0) + mult, 3)
        here.do(works_now, key, wk)
        return 0.0, None, f"You mended the {_works_word(y)} of {place_name}.", ("parcel", key)
    day = str(here.day)
    pend = dict(wk.get("pending") or {})
    p = pend.get(day, {"units": 0.0, "led": False})
    p = {"units": round(p["units"] + mult, 3), "led": p["led"] or leads}
    pend = {day: p}                                                          # only today's work waits for a leader
    wk["pending"] = pend
    here.do(works_now, key, wk)
    how = "" if leads else " (it holds only if someone who knows how to lay them out works on them today)"
    return 0.0, None, f"You worked on the {_works_word(y)} of {place_name}{how}.", ("parcel", key)


def _fence(here, mind, tech, key, place_name, out, mult, a, y):
    """Fencing as a field work (D2-130): materials go in with the work, in proportion; a wall's work counts on a day one who knows
    walling works on it. Work on a whole fence is mending (a quarter of the build a year keeps it: D4-114); on a gappy one it restores it."""
    par = here.parcels()[key]
    kind = y["fence"]
    fc = dict(par.get("fence") or {})
    need = PA.fence_need(par, kind)
    if not fc or fc.get("kind") != kind:
        fc = {"kind": kind, "units": 0.0, "level": 0, "built": False, "gate": "shut", "mend": 0.0, "pending": {}}
    elif fc.get("level", 0) <= 0 and fc.get("built"):                          # fallen: repaired from what stands (D4-114)
        fc = {"kind": kind, "units": round(float(FENCES[kind].get("kept", 0.0)) * need["units"], 3), "level": 0, "built": False,
              "gate": "shut", "mend": 0.0, "pending": {}}
    from cybertron2.engine import acting as AC
    AC.consume(here, {i: round(q / need["units"] * mult, 3) for i, q in need["inputs"].items()}, extra=AC.source(here, a.get("for") and here.household(), out))
    word = PA.fence_word(kind)
    led = FENCES[kind].get("led")
    leads = not led or KN.level(mind, led) in ("capable", "known")
    if fc["built"]:
        fc["mend"] = round(float(fc.get("mend", 0.0)) + mult, 3)
        here.do(PA.fence, key, fc)
        return 0.0, None, f"You mended the {word} round {place_name}.", ("parcel", key)
    day = str(here.day)
    p = (fc.get("pending") or {}).get(day, {"units": 0.0, "led": False})
    fc["pending"] = {day: {"units": round(p["units"] + mult, 3), "led": p["led"] or leads}}
    here.do(PA.fence, key, fc)
    done = min(1.0, (fc["units"] + fc["pending"][day]["units"]) / need["units"])
    how = "" if leads else f" (it holds only if someone who knows {KN.label(led)} works on it today)"
    return 0.0, None, f"You worked on a {word} round {place_name}: about {round(done * 100):d} parts in a hundred done{how}.", ("parcel", key)


def _gate(here, key, place_name, to):
    """Opening a gate and leaving it, or shutting one: no units; seen by whoever is about (D2-132)."""
    par = here.parcels()[key]
    fc = dict(par["fence"])
    fc["gate"] = to
    if to == "open":
        fc["opened"] = {"day": here.day, "by": here.name}
    here.do(PA.fence, key, fc)
    holders = [c["claimant"] for c in here.claims(("parcel", key))]
    people = sorted({m for x in holders for m in ([x] if x in here.people() else (here.households().get(x) or {}).get("members", []))})
    here.event("gate", f"{here.name} {'opened the gate of ' + place_name + ' and left it open' if to == 'open' else 'shut the gate of ' + place_name}",
               actor=here.name, about=[f"parcel:{key}"], salience=0.45 if to == "open" else 0.25, tags=["animals"], concerns=people)
    return 0.0, None, (f"You opened the gate of {place_name} and left it standing open." if to == "open"
                       else f"You shut the gate of {place_name}."), ("parcel", key)


def _works_word(y) -> str:
    return "ditches and banks" if y["ground"] == "wet" else "terraces"


def _sow(here, mind, tech, key, place_name, out, m, a, f):
    par, fr = here.parcels()[key], field(here, key)
    if not a.get("item"):
        raise Refused(f"say which seed to sow (item: {', '.join(sorted(SEED_CROP))})")
    seed_good = str(a.get("item")).lower()
    fam = SEED_CROP.get(seed_good) or CROP_OF.get(seed_good)
    if fam is None:
        raise Refused(f"{seed_good!r} is not seed; one sows {', '.join(sorted(SEED_CROP))}")
    seed_good = CROPS[fam]["seed"]
    if CROPS[fam].get("strip"):                                                # a strip's worth or less: a strip (u3 §1.3; farming/strips.py)
        from cybertron2.engine.features.farming import strips as STR
        from cybertron2.engine import acting as AC
        amount = float(a["qty"]) if a.get("qty") not in (None, "") else KN.available(here, seed_good, extra=AC.source(here, AC.party_of(here, a["for"]) if a.get("for") else None, out))
        if STR.is_strip(fam, amount):
            return STR.sow(here, mind, tech, key, place_name, out, fam, a, f)
    mods = a.get("_mods") or {}
    y = {**TECHNIQUES[tech]["yield"], **(mods.get("yield") or {})}           # the sowing method (a modifier: D2-94)
    ps = float(f["plot_seed"])
    worth = float(y["worth"]) * (ps / float(CROPS[fam]["seed_kg"]) if CROPS[fam].get("seed_kg") else 1.0)   # flax by its kg a plot
    targets = sow_targets(here, key, a)
    phys = float(par["size"]) * ps - sum(float(c["seed"]) for _, _, c in _standing(fr))   # the field's ground, all holdings
    cap = float(a["plots"]) * ps if a.get("plots") not in (None, "") else float("inf")
    from cybertron2.engine import acting as AC
    extra = AC.source(here, AC.party_of(here, a["for"]) if a.get("for") else None, out)
    have = KN.available(here, seed_good, extra=extra)
    want = min(float(y["seed"]) * m, have)
    names = names_of(here)
    parts, why = [], ""
    for h in targets:                                                          # one's own unsown plots, then the unclaimed (D2-172)
        rec = record(fr, h)
        c = rec.get("crop")
        if c and (c["crop"] != fam or here.day >= c["ripe_day"]):
            why = why or (f"{the_part(names, here, key, h)} has {c['kind']} in it: reap it, or turn it under with a hoe or plough, "
                          f"before sowing {seed_good}")
            continue
        if plots_of(here, key, h) <= 0 and not c:
            continue
        room = min(plots_of(here, key, h) * ps - (c["seed"] if c else 0.0), phys, cap)   # in plot-seed equivalents
        seed = round(min(want, room / worth), 2)
        if seed <= 1e-9:
            why = why or (f"you have no {seed_good} to sow" if room > 1e-9 else f"{the_part(names, here, key, h)} is sown as thick as it will take")
            continue
        parts.append((h, seed))
        want -= seed
        phys -= seed * worth
        cap -= seed * worth
        if want <= 1e-9:
            break
    if not parts:
        raise Refused(why or _sow_why(here, key, a) or f"{par['name']} is sown as thick as it will take")
    from cybertron2.engine import acting as AC
    AC.consume(here, {seed_good: round(sum(s for _, s in parts), 2)}, extra=extra)
    year = here.year_days()
    words = []
    for h, seed in parts:
        rec = record(fr, h)
        c = rec.get("crop")
        if c is None:
            fail = fail_chance(f, rec.get("last_crop"), fam)
            salt = () if h is None or plots_of(here, key, h) >= int(par["size"]) else (h,)   # a field held whole draws as before
            failed = Bern(fail).sample(here.rng("blight", here.day, key, *salt)) == 1         # blight as an outcome (D4-103)
            g = grow_days(year, fam)
            if KN.level(mind, "select seed") == "known":                      # seed selection (D2-65)
                g = max(2, round(g * float(here.p["seed_selection"])))
            name = next((n for n in CROPS[fam]["names"] if n == str(rec.get("last_kind", "")).lower()), CROPS[fam]["names"][0])
            c = {"kind": name, "crop": fam, "sown": here.day, "ripe_day": here.day + g, "window": int(f["window"]), "seed": 0.0, "area": 0.0,
                 "area_left": 0.0, "broken": 0.0, "weeded": 0.0, "base": 0.0, "rot": 1.0, "failed": failed, "hardy": CROPS[fam]["hardy"],
                 "sower": a.get("for") or here.name,
                 "g": g, "progress": 0.0, "q": 0.0, "n": 0, "lying": True, "stand": 1.0, "wintered": False}   # D4-106: by the season
            if rec.get("dead"):
                here.do(dead_now, key, h, None)
        c = dict(c)
        eq = seed * worth
        area = eq / ps
        broken_here = min(float(rec.get("broken") or 0.0), area)
        if broken_here > 0:
            here.do(broken_now, key, h, round(float(rec.get("broken") or 0.0) - broken_here, 4))
        c["seed"] = round(c["seed"] + eq, 4)
        c["area"] = round(c["area"] + area, 4)
        c["area_left"] = round(c["area_left"] + area, 4)
        c["broken"] = round(c["broken"] + broken_here, 4)
        skill_yield = 1 + float(here.p["master_yield"]) * master_share(here, mind, tech)       # D2-64
        turf = float(f["turf"]) if par["cover"] != "field" else 1.0              # seed thrown on uncleared turf (D4-106)
        c["base"] = round(c["base"] + crop_base(f, eq, broken_here / area, float(rec.get("fertility", 1.0)), ground_mult(here.p, here, key), skill_yield)
                          * float(CROPS[fam].get("yield", 1.0)) * turf, 4)
        c = set_projection(c, here._w, par["node"], here.day, f)
        c["left"] = crop_left(f, c)
        here.do(crop_now, key, h, c)
        words.append((h, seed, area, broken_here, c))
    if a.get("on"):
        a["_on"] = parts[0][0]
    how = mods.get("word") or "sowed"
    seed = round(sum(s for _, s in parts), 2)
    area = sum(x[2] for x in words)
    c = words[0][4]
    soil = " on broken ground" if any(x[3] > 0 for x in words) else ""
    where = ""
    if named(here, key):
        own = set(own_records(here, key, a))
        where = " (" + ", ".join(f"{show(x[2])} on " + ("your plots" if x[0] in own else "the unclaimed plots" if owner(fr, x[0]) is None
                                                         else f"{possessive(names, owner(fr, x[0]))} plots") for x in words) + ")"
    word = f"You {how} {show(seed)} {seed_good} in {place_name}{soil} (about {show(area)} of a plot){where}."
    if par["cover"] != "field":
        word += " The seed lies on the turf among the grass."
    if EV.cold_here(here, at=par["node"]):                                          # felt by the sower (D4-106): told, not why
        word += " The soil is cold and hard under your feet: nothing will sprout in this yet."
    return 0.0, None, word, ("parcel", key)


def sow_targets(here, key, a) -> list:
    """Whose plots a sowing falls on (D2-172): those named by `on` (another's: allowed, and seen); else one's own (the party's, or
    one's own and one's household's) that are unsown, then the unclaimed plots."""
    if a.get("on"):
        return [on_holder(here, key, a["on"])]
    mine = [h for h in own_records(here, key, a) if plots_of(here, key, h) > 0]
    return mine + ([None] if None not in mine and not whole(field(here, key)) else [])


def _sow_why(here, key, a) -> str:
    """'' if there is ground this sowing could take (any seed), else why not."""
    par, fr = here.parcels()[key], field(here, key)
    f = here.p["farming"]
    names = names_of(here)
    ps = float(f["plot_seed"])
    phys = float(par["size"]) * ps - sum(float(c["seed"]) for _, _, c in _standing(fr))
    try:
        targets = sow_targets(here, key, a)
    except Refused as e:
        return str(e)
    why = ""
    fam = SEED_CROP.get(str(a.get("item") or "").lower())
    if fam and CROPS[fam].get("strip") and a.get("qty") not in (None, ""):      # a strip beside the main crop (u3 §1.3)
        from cybertron2.engine.features.farming import strips as STR
        if STR.is_strip(fam, float(a["qty"])) and any(plots_of(here, key, h) > 0 for h in targets):
            return ""
    for h in targets:
        c = record(fr, h).get("crop")
        n = plots_of(here, key, h)
        if c and ((fam and c["crop"] != fam) or here.day >= c["ripe_day"]):
            why = why or (f"{the_part(names, here, key, h)} has {c['kind']} in it: reap it, or turn it under with a hoe or plough, "
                          f"before sowing {a.get('item')}" if fam else f"{the_part(names, here, key, h)} has {c['kind']} standing in it")
            continue
        if n <= 0 and not c:
            continue
        if c and c["seed"] >= n * ps - 1e-6 or phys <= 1e-6:
            why = why or f"{the_part(names, here, key, h)} is sown as thick as it will take"
            continue
        return ""
    if why:
        return why
    held = whole(fr) + [h for h, _ in records(fr) if h is not None and plots_of(here, key, h) > 0]
    return (f"{par['name']} is all held by {', '.join(who_words(names, h) for h in held)}: to sow their plots, say whose with \"on\""
            if held else f"{par['name']} is sown as thick as it will take")


def _turn_under(here, tech, key, place_name, mult, f, h, y):
    """A hoe or plough over a standing crop turns it under (D4-106): the crop is gone from the ground worked, the soil gains a
    little by how far it had grown, and that ground is broken and free for seed."""
    rec = record(field(here, key), h)
    c = started(dict(rec["crop"]), here.day)
    t = round(min(c["area_left"], float(y["plots"]) * mult), 4)
    share = t / max(1e-9, c["area_left"])
    n = max(1.0, float(plots_of(here, key, h)))
    fert = round(float(rec.get("fertility", 1.0)) + float(f["turned_under"]) * min(1.0, c.get("progress", 0.0)) * t / n, 4)
    here.do(soil_now, key, h, fert)
    here.do(broken_now, key, h, round(float(rec.get("broken") or 0.0) + t, 4))
    kind = c["kind"]
    for fld in ("seed", "area", "base"):
        c[fld] = round(c[fld] * (1 - share) if fld != "area" else c["area"] - t, 4)
    c["area_left"] = round(c["area_left"] - t, 6)
    c["broken"] = round(min(c.get("broken", 0.0), c["area"]), 4)
    if c["area_left"] <= 1e-6 or c["area"] <= 1e-6:
        here.do(crop_now, key, h, None)
        rest = " It is all turned under: the ground is broken and ready for seed."
    else:
        c["left"] = crop_left(f, c)
        here.do(crop_now, key, h, c)
        rest = f" {show(c['area_left'])} of a plot of it still stands."
    here.today().setdefault("turned", {})[key] = kind
    how = "ploughed" if tech == "plough" else "hoed"
    return 0.0, None, f"You {how} {t:.2g} of a plot of the {kind} in {place_name} under.{rest}", ("parcel", key)


def _break(here, tech, key, place_name, out, mult, f, h=None):
    rec = record(field(here, key), h)
    y = TECHNIQUES[tech]["yield"]
    crop = rec.get("crop") or {}
    sown = float(crop.get("area", 0.0))                                         # break only the ground not yet sown
    room = float(plots_of(here, key, h)) - float(rec.get("broken") or 0.0) - sown
    if crop.get("area_left", 0.0) > 1e-6 and room < 0.01:                      # a standing crop and no ground unbroken beside it (a
                                                                                # sowing's rounding leaves a ten-thousandth unsown):
        return _turn_under(here, tech, key, place_name, mult, f, h, y)           # turned under (D4-106); the unbroken ground first,
                                                                                # so a plough after a sowing spares the seed (D5-24)
    if rec.get("dead"):
        here.do(dead_now, key, h, None)
    plots = round(min(room, float(y["plots"]) * mult), 4)
    if plots <= 1e-9:
        raise Refused(f"{the_part(names_of(here), here, key, h)} is already broken and ready for sowing")
    here.do(broken_now, key, h, round(float(rec.get("broken") or 0.0) + plots, 4))
    stone = round(float(y.get("stone", 0.0)) * plots, 2)
    if stone > 0:
        here.apply("create", dst=out, item="stone", qty=stone, why="fieldstone")          # D2-56
    for item, n in (TECHNIQUES[tech].get("uses") or {}).items():
        if ITEMS[item].get("life"):
            src = next((cid for cid in here.takeable() if here.contents(cid).get(item, 0) >= 1), None)
            if src:
                here.apply("wear", container=src, item=item, uses=plots if item == "wooden plough" else 1.0 / n)
    how = "ploughed" if tech == "plough" else "hoed"
    left = float(plots_of(here, key, h)) - float(rec.get("broken") or 0.0) - sown - plots   # the holding's ground (D2-172)
    where = the_part(names_of(here), here, key, h) if named(here, key) else place_name
    word = f"You {how} {show(plots)} of a plot of {where}" + (f", turning up {show(stone)} stone" if stone >= 0.05 else "")
    word += "; the field is ready for sowing" if left <= 1e-6 else f"; {show(left)} plots still unbroken"
    word += (f", beside the {crop['kind']} sown there." if crop.get("area_left", 0.0) > 1e-6 and crop.get("kind") else ".")
    return 0.0, None, word, ("parcel", key)


def _reap(here, tech, key, place_name, out, mult, f, y, h=None):
    """Reaping a holding's crop: the grain goes to the reaper, whoever's plots it stood on (production.md: a crop is nobody's until
    reaped; D2-172)."""
    names = names_of(here)
    c = dict(record(field(here, key), h)["crop"])
    if c.get("failed") and c.get("shown_failed"):
        raise Refused(f"{the_crop(names, here, key, h, c)} in {place_name} has failed: there is nothing to reap")
    c = started(c, here.day)
    plots = min(c["area_left"], float(y["plots"]) * mult)
    left = crop_left(f, c)
    got = round(left * plots / max(1e-9, c["area_left"]), 2)
    if c.get("progress", 1.0) < 1.0:                                            # reaped green (D4-106): fodder, little food
        here.do(crop_now, key, h, c)
        here.apply("reap", parcel=key, qty=got, **({"holder": h} if h is not None else {}))
        g0, g1 = (float(x) for x in f["green"])
        green = round(got * (g0 + g1 * c["progress"]), 2)
        c = dict(record(field(here, key), h)["crop"])
        c["left"] = crop_left(f, c)
        here.do(crop_now, key, h, c)
        here.today().setdefault("green_cut", {})[key] = c["kind"]
        word = " The ears are soft and milky: it was not ready."
        if c["area_left"] <= 1e-6:
            word += f" {the_part(names, here, key, h)} is cut." if named(here, key) else f" {place_name} is cut."
        return green, CROPS[c["crop"]]["green"], word, ("parcel", key)
    here.apply("reap", parcel=key, qty=got, **({"holder": h} if h is not None else {}))
    c = dict(record(field(here, key), h)["crop"])                              # the reaping took its ground with it (state.reaped)
    c["left"] = crop_left(f, c)
    here.do(crop_now, key, h, c)
    gives = CROPS[c["crop"]]["gives"]
    straw = round(float(y.get("straw", 0.0)) * plots, 2) if CROPS[c["crop"]]["straw"] else 0.0
    if straw > 0:
        here.apply("create", dst=out, item="straw", qty=straw, why="reap")
    word = ""
    if c.get("quality", 1.0) * c.get("stand", 1.0) < 0.6:                       # felt in the hand (D4-106)
        word += " The ears are light in your hand and thin in the grain."
    if c["area_left"] <= 1e-6:
        word += f" {the_part(names, here, key, h)} is reaped." if named(here, key) else f" {place_name} is reaped."
    return got, gives, word, ("parcel", key)


def ready(here, tech, key, a=None) -> str:
    """'' if this farming or cattle work can be done on this parcel now (on the holding it would fall on: D2-172), else why not."""
    t = TECHNIQUES[tech]
    y = t["yield"]["kind"]
    p = here.parcels()[key]
    f = here.p["farming"]
    a = a or {}
    if t.get("seasons") and here.calendar()["season"] not in t["seasons"]:
        return f"{KN.label(tech)} is done in {' and '.join(t['seasons'])}"
    if y in ("pull", "dig_strip"):                                              # the strip (u3 §1.3)
        from cybertron2.engine.features.farming import strips as STR
        return STR.ready(here, tech, key, a)
    if y == "sow" and (p["cover"] == "field" or p["cover"] in TURF):
        return _sow_why(here, key, a)
    if y in ("break", "crop", "tend", "manure") and (p["cover"] == "field" or (p["cover"] in TURF and y in ("crop", "tend"))):
        try:
            target(here, key, y, a, f)
        except Refused as e:
            return str(e)
    if y == "break":
        why = team_shortfall(here, t)
        if why:
            return why
    if y == "fence":
        fc = p.get("fence") or {}
        kind = t["yield"]["fence"]
        if fc.get("built") and fc.get("level", 0) > 0 and fc.get("kind") != kind:
            return f"there is already a {PA.fence_word(fc['kind'])} round {p['name']}"
        if fc.get("built") and fc.get("level", 0) >= 2 and float(fc.get("mend", 0.0)) >= float(FENCES[kind]["mend"]) * PA.fence_need(p, kind)["units"] - 1e-6:
            return f"the {PA.fence_word(kind)} round {p['name']} is whole and mended this year"
    if y == "gate":
        fc = p.get("fence") or {}
        if not fc.get("built") or fc.get("level", 0) <= 0:
            return f"there is no fence round {p['name']}, so no gate"
        if fc.get("gate") == t["yield"]["gate"]:
            return f"the gate of {p['name']} is {'open' if fc['gate'] == 'open' else 'shut'} already"
    if y == "works":
        yy = t["yield"]
        if p.get("ground") != yy["ground"]:
            return f"{p['name']} is not {'wet' if yy['ground'] == 'wet' else 'hill'} ground"
        wk = field(here, key).get("works") or {}
        if wk.get("done", 0) >= float(p["size"]) - 1e-6 and wk.get("kept", 0) >= float(yy["upkeep"]) * float(p["size"]) - 1e-6:
            return f"the {_works_word(yy)} of {p['name']} are whole and kept this season"
    if y == "select":
        try:
            target(here, key, y, a, f)
        except Refused as e:
            return str(e)
    if y in ("herd", "milk", "slaughter"):
        return HG.not_ready(here, y, key, p)
    return ""


# ---------------------------------------------------------------------- the night (engine side)
def grazed_stubble(w) -> None:
    """Grazed stubble and fallow (D4-39), holding by holding: a field beasts grazed tonight (its parcel's "grazed" head, written by
    herding) comes back toward the grazed level, once a night whatever the number of herds on it; a dead crop standing there
    (D4-106) is eaten and trodden down (QA-88)."""
    r, level = w.p["farming"]["grazed"]
    dd = 1 - (1 - float(r)) ** (1 / grow_days(w.year_days(), "grain"))
    for pid, par in sorted(w.s["parcels"].items()):
        g = par.get("grazed") or {}
        if par["cover"] != "field" or g.get("day") != w.d or int(g.get("head", 0)) <= 0:
            continue
        for hd, rc in records(field(w, pid)):
            if not rc.get("crop") and plots_of(w, pid, hd) > 0:
                soil_now(w, par["node"], pid, hd, round(rc["fertility"] + dd * max(0.0, float(level) * base(par) - rc["fertility"]), 4))
                if rc.get("dead"):
                    dead_now(w, par["node"], pid, hd, None)


def night(w, rec=None) -> dict:
    """Crops grow, fail, die of the cold, ripen and rot; fields rest; strips below a plot. The fields' night in full, with the
    herds' after it, is night.fields_night."""
    rec = {"crops": []} if rec is None else rec
    _crops(w, rec)
    from cybertron2.engine.features.farming import strips as STR                              # strips below a plot (u3 §1.3)
    STR.night(w, rec)
    return rec


def _works_night(w, rec):
    """Field works (D2-66): today's work holds if one who knew how worked on it; each season's upkeep, or the works decay a level."""
    new_season = w.calendar(w.d + 1)["season"] != w.calendar()["season"]
    for pid, par in w.s["parcels"].items():
        wk = field(w, pid).get("works")
        if not wk:
            continue
        wk = dict(wk)
        tech = "ditch" if wk["ground"] == "wet" else "terrace"
        y = TECHNIQUES[tech]["yield"]
        p = (wk.get("pending") or {}).get(str(w.d))
        if p and p["led"]:
            wk["units"] = round(wk["units"] + p["units"], 3)
            wk["done"] = round(min(float(par["size"]), wk["units"] / float(y["units"])), 4)
            rec["crops"].append((pid, "works", wk["done"]))
        wk["pending"] = {}
        if new_season and wk["done"] > 0:
            if wk.get("kept", 0.0) + 1e-6 < float(y["upkeep"]) * wk["done"] and wk.get("finished_season") != w.calendar()["season"]:
                wk["done"] = round(wk["done"] * 0.75, 4)                         # unkept, they decay a level
                wk["units"] = round(wk["done"] * float(y["units"]), 3)
                w.event(par["node"], "works", f"the {_works_word(y)} of {par['name']} are falling in for want of mending",
                        about=[f"parcel:{pid}"], salience=0.4, tags=["farming"])
            wk["kept"] = 0.0
        if wk["done"] >= float(par["size"]) - 1e-6 and not wk.get("finished_season"):
            wk["finished_season"] = w.calendar()["season"]
        works_now(w, par["node"], pid, wk)


def _crops(w, rec_):
    _works_night(w, rec_)
    f = w.p["farming"]
    year = w.year_days()
    slot = grow_days(year, "grain")
    names = names_of(w)
    for pid, par in w.s["parcels"].items():
        fr = field(w, pid)
        turf = par["cover"] != "field"                                          # seed sown on uncleared ground (D4-106)
        if turf and not fr.get("crop"):
            continue
        node = par["node"]
        if not turf and layout(w.claims_on(("parcel", pid)), par["size"]) != (whole(fr), {r["holder"]: int(r["plots"]) for r in shares(fr) if int(r["plots"]) > 0}):
            w.apply("shares", node, parcel=pid)                                # a claim ran out: the holdings follow (D2-163)
        grazed = bool(HG.names_at(w, node, living=True, parcel=pid))          # beasts on it now (herding's query)
        gone = False
        for hd, rec in records(fr):                                            # a crop for each holding (D2-172)
            c = rec.get("crop")
            if c:
                c = started(dict(c), w.d)
                the = the_crop(names, w, pid, hd, c)
                growing = c.get("progress", 0.0) < 1.0 and c["area_left"] > 1e-6
                if growing and c.get("failed") and not c.get("shown_failed") and c.get("progress", 0.0) >= 0.5:
                    c["shown_failed"] = True
                    w.event(node, "crop", f"{the} in {par['name']} has blight: it is withering and will bear nothing",
                            about=[f"parcel:{pid}"], salience=0.6, tags=["farming", "food"])
                    rec_["crops"].append((pid, "failed"))
                what = None
                if growing:                                                     # a night's growth by the season (D4-106)
                    c, what = grow_night(c, w.calendar()["season"], EV.cold(w, node), f)   # the field's own night (D4-109)
                    if what == "up":
                        c["up_day"] = w.d
                    elif what == "frost":
                        c["frost_day"] = w.d
                    elif what == "ripe":
                        c["ripe_day"] = w.d + 1
                    if what != "ripe":
                        c = set_projection(c, w, node, w.d + 1, f)
                if what == "killed":
                    c["killed"] = True
                    c["frost_day"] = w.d
                    w.event(node, "crop", f"the frost has killed {the} growing in {par['name']}", about=[f"parcel:{pid}"],
                            salience=0.7, tags=["farming", "food", "season"])
                    rec_["crops"].append((pid, "frost"))
                elif not growing and w.d >= int(c["ripe_day"]) + int(c.get("window", f["window"])):
                    c["rot"] = round(c.get("rot", 1.0) * (1 - float(f["rot"])), 4)
                    c["rotting"] = True
                c["left"] = crop_left(f, c)
                withering = c.get("failed") and growing and what != "ripe"     # a blighted crop stands until its day
                if (c["area_left"] <= 1e-6 or (c["left"] <= 0.05 and not withering)) and turf:
                    crop_now(w, node, pid, hd, None)
                elif c["area_left"] <= 1e-6 or (c["left"] <= 0.05 and not withering):
                    dead = bool(c.get("killed") or c.get("frost_day") == w.d)   # it stands dead until the ground is worked (D4-106)
                    crop_ended(w, node, pid, hd, c, soil_step(f, rec["fertility"], c["crop"], base(par)), dead)   # its slot ends (D4-39)
                    gone = gone or (hd is not None and int(rec["plots"]) <= 0)
                else:
                    crop_now(w, node, pid, hd, c)
            elif not turf and not grazed and plots_of(w, pid, hd) > 0:            # resting: fallow restores (grazed: in _herds)
                fert = fallow_gain(f, rec["fertility"], slot, base(par))
                soil_now(w, node, pid, hd, fert)
        if gone:
            w.apply("shares", node, parcel=pid)                                # a holding with no plots left and its crop gone


# ---------------------------------------------------------------------- the families' sowing lore (D4-114), from the farm's own nights
HALVES = [(h, s) for s in SEASONS for h in ("early", "late")]


def sowing_times(season_days=8, well=0.75) -> dict:
    """Each crop's best and good times to sow, by halves of the seasons (D4-114): what a sowing then gives by the engine's own nights
    over a year of `season_days` seasons (farm.season_run). Best: within 5% of its best half; well: at least `well` of a full crop.
    A family knows more than one window: barley in spring, and well early in summer; beans best early in summer. The lore is the
    engine, as a family has learnt it."""
    year = 4 * season_days
    season_of = lambda d: SEASONS[(d // season_days) % 4]                # noqa: E731
    out = {}
    for fam in [f for f in CROPS if not CROPS[f].get("strip")]:          # the field crops; flax's own lore with its growers (u3 §5)
        g = grow_days(year, fam)
        mean = {}
        for i, s in enumerate(SEASONS):
            for h, ks in (("early", range(0, season_days // 2)), ("late", range(season_days // 2, season_days))):
                mean[(h, s)] = sum(season_run(fam, i * season_days + k, season_of, g, PHYSICS["farming"],
                                                 cold_of=lambda d: season_of(d) == "winter")[1] for k in ks) / len(ks)
        top = max(mean.values())
        best = [x for x in HALVES if mean[x] >= 0.95 * top]
        out[fam] = (best, [x for x in HALVES if x not in best and mean[x] >= well])
    return out
