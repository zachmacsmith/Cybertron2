"""Herding's signs (DA-24: herding carved whole; information/noticing.md): what a herd shows, a herd off its home ground, a home
pasture without its herd, a fence and its gate, a crop beasts have been in, a slaughter and its aftermath, beasts driven. The rows
and their contexts; the noticing rule and the rendering stay in engine/signs.py, which calls `facts` and `driven` where it emitted
these before, so every sign keeps its key and its place in the order.
"""
from __future__ import annotations

from types import SimpleNamespace

from cybertron2.engine.features.building import api as BL
from cybertron2.engine.features.farming import api as FM                     # a crop beasts have been in (item 2's pair)
from cybertron2.engine.features.herding import state as HG
from cybertron2.engine.owners import parcels as PA
from cybertron2.engine.signs import context
from cybertron2.engine.bundles import spot_rows
from cybertron2.engine.features.weather.api import event_context
from cybertron2.engine.amounts import num_word
from cybertron2.engine.features.herding import place as PL
from cybertron2.engine.features.weather import api as EV


def herd_signs(here, emit, add) -> None:
    """A herd as anyone at the place sees it (HERD, by signs.facts' emitter, table "herd"); herds off their home ground and empty
    home pastures, fences and gates, a crop beasts have been in; a slaughter and its aftermath. Where signs.facts emitted them."""
    for hid, h in PL.herds_here(here).items():
        if HG.head(h) > 0:
            emit(HERD, context(here, h["parcel"], h), [f"herd:{hid}", f"parcel:{h['parcel']}"], parcel=h["parcel"], table="herd")
    _herds_out(here, add)
    _slaughtered(here, add)


def driven_signs(here, add, people, rec_age) -> None:
    """Beasts driven from one parcel to another in the last two days (DRIVEN): where signs' aftermath emitted them."""
    for hid, h in PL.herds_here(here).items():
        rec = h.get("driven") or {}
        if rec_age(rec, 2) and rec.get("to") in here.parcels() and rec.get("from") in here.parcels() and HG.head(h) > 0:
            x = event_context(here, here.parcels()[rec["to"]]["name"], rec["day"], herd=h["name"], by=rec.get("by", "someone"),
                              frm=here.parcels()[rec["from"]]["name"], to=here.parcels()[rec["to"]]["name"])
            spot_rows(here, DRIVEN, x, [f"herd:{hid}", f"parcel:{rec['to']}"], here.node, rec["to"], add, name="driven",
                      who={"others": [m for m in people if m != rec.get("by")]})


# ---------------------------------------------------------------------- a herd
HERD = [
    dict(when=lambda x: True, own=0.95, sense="sight", tags=["animals"],                  # a herd: own 0.95 (noticing.md)
         text=lambda x: f"{x.h['name']} on {x.nm}: {HG.herd_words(x.h)}"),
    dict(when=lambda x: x.h.get("with") and x.h.get("pack"), sense="sight", p=0.5, tags=["animals", "travel"],
         text=lambda x: f"{x.h['name']} on a halter on {x.nm}, kept close by {x.h['with']}"),
    dict(when=lambda x: x.h.get("last_calf") is not None and x.day - x.h["last_calf"] <= 1, sense="sight", p=0.45, tags=["animals"],
         text=lambda x: f"a new calf on unsteady legs among {x.h['name']}"),
    dict(when=lambda x: x.h.get("last_calf") == x.day, own=0.8, sense="sound", tags=["animals"],
         text=lambda x: f"a cow among {x.h['name']} lowing low to her new calf"),
    dict(when=lambda x: x.h.get("last_calf") is not None and 0 <= x.day - x.h["last_calf"] <= 1, reach="near", own=0.8, sense="sight",
         tags=["animals"], text=lambda x: f"the afterbirth in the grass on {x.nm}, crows at it"),
    dict(when=lambda x: x.h.get("last_calf") == x.day and x.cold, reach="near", own=0.7, sense="sight", tags=["animals", "season"],
         text=lambda x: f"the new calf among {x.h['name']} steaming in the cold, its mother licking it dry"),
    dict(when=lambda x: (x.h["milked"] or {}).get("day") == x.day and (x.h["milked"] or {}).get("n", 0) > 0, own=0.5,
         sense="sound", tags=["animals", "food"], text=lambda x: f"the hiss of milk into a pail on {x.nm}"),
    dict(when=lambda x: x.h["watched"] == x.day, own=0.6, sense="sight", tags=["animals"],
         text=lambda x: f"someone is out minding {x.h['name']} on {x.nm}"),
    dict(when=lambda x: x.h["hungry"] >= 1, sense="sound", p=0.3, tags=["animals", "food"],
         text=lambda x: f"{x.h['name']} lowing and restless: they want feeding"),
    dict(when=lambda x: x.h["hungry"] >= 2, sense="sight", p=0.45, tags=["animals", "food"], knack="herd",
         text=lambda x: f"ribs showing on {x.h['name']}: they are not getting enough to eat"),
    dict(when=lambda x: x.h["hungry"] >= 3, sense="sight", p=0.5, tags=["animals", "food", "danger"], knack="herd",
         text=lambda x: f"{x.h['name']} are failing: one will die soon if they are not fed"),
    dict(when=lambda x: x.h["bulls"] > 0 and x.h["cows"] > 0 and float(x.h["births"]) >= 0.75, sense="sight",
         p=0.2, tags=["animals"], knack="herd", text=lambda x: f"one of the cows of {x.h['name']} is heavy in calf and near her time"),
    dict(when=lambda x: x.h["young"] > 0 and x.season in ("spring", "summer") and not x.h["hungry"], sense="sight", p=0.06,
         tags=["animals"], text=lambda x: f"calves kicking up their heels among {x.h['name']}"),
    dict(when=lambda x: x.weather in ("gale", "heavy rain", "snow"), sense="sight", p=0.1, tags=["animals", "season"],
         text=lambda x: f"{x.h['name']} stand bunched with their backs to the weather"),
    dict(when=lambda x: x.h["bulls"] > 0 and x.h["cows"] > 0, sense="sight", p=0.12, tags=["animals"], knack="herd",
         text=lambda x: f"the bull is running with the cows on {x.nm}"),
    dict(when=lambda x: x.h["bulls"] > 0 and x.h["cows"] == 0, sense="sight", p=0.15, tags=["animals"],
         text=lambda x: f"a bull kept on his own on {x.nm}"),
    dict(when=lambda x: x.h["in_milk"] >= 0.5, sense="sight", p=0.1, tags=["animals", "food"], knack="milk",
         text=lambda x: f"{max(1, round(x.h['in_milk']))} cow{'s' if round(x.h['in_milk']) > 1 else ''} of {x.h['name']} heavy with milk"),
    dict(when=lambda x: x.h["watched"] != x.day and x.adj_crop and not x.fenced, sense="sight", p=0.2, tags=["animals", "farming"],
         text=lambda x: f"nobody is watching {x.h['name']}, and only open ground lies between them and {x.adj_crop}"),
    dict(when=lambda x: x.h["watched"] != x.day and x.adj_crop and x.fenced == "gappy", sense="sight", p=0.25, tags=["animals", "farming"],
         text=lambda x: f"nobody is watching {x.h['name']}, and the fence between them and {x.adj_crop} has gaps in it"),
]


# A field beasts have been in (D2-123): it shows for some days, read by the noticing rule (`own`), so those who work or pass there see
# it and those elsewhere mostly do not. Context: signs.context (x.trampled_days, x.trampled_qty, x.trampled_from).
TRAMPLED = [
    dict(when=lambda x: x.c and x.trampled_days is not None and x.trampled_days <= 3, own=0.6, sense="sight", p=1.0,
         tags=["animals", "farming", "food"], text=lambda x: f"hoof-marks and flattened {x.c['kind']} in {x.nm}: beasts have been in it"),
    dict(when=lambda x: x.c and x.trampled_days is not None and x.trampled_days <= 1 and x.trampled_qty >= 5, own=0.8, sense="sight",
         p=0.7, tags=["animals", "farming", "food"], knack="reap",
         text=lambda x: f"a good swathe of {x.the} in {x.nm} is grazed off and trodden into the mud"),
    dict(when=lambda x: x.c and x.trampled_days is not None and x.trampled_days <= 2, own=0.5, sense="sight", p=0.6, tags=["animals"],
         knack="herd", text=lambda x: f"dung and the tracks of cattle in {x.nm}, leading back toward {x.trampled_from}"),
]


# ---------------------------------------------------------------------- herds that are out, fences and gates (livestock.md)
# Read by the noticing rule (information/noticing.md; D2-117, D2-130, D2-132): a row's `own` is its own conspicuousness; the chance is
# p x own x the parcel's visibility for the sense x where one was (worked, passed through 0.3, next door 0.1) x attention x the eye.
# `holders` rows are read only by those who hold the herd (their pasture empty: nobody tells them) or the parcel (a gate left open:
# they shut it). Context: herd_context / fence_context below.
ASTRAY = [
    dict(when=lambda x: x.in_crop and x.ripe, own=0.95, sense="sight", p=1.0, tags=["animals", "farming", "food", "harvest"],
         text=lambda x: f"{x.name} are in {x.nm}, eating and trampling the ripe {x.crop}"),
    dict(when=lambda x: x.in_crop and not x.ripe, own=0.95, sense="sight", p=1.0, tags=["animals", "farming", "food"],
         text=lambda x: f"{x.name} are in {x.nm}, trampling the young {x.crop}"),
    dict(when=lambda x: x.in_crop and x.trampled >= 1.0, own=0.8, sense="sight", p=0.6, tags=["animals", "farming"], knack="reap",
         text=lambda x: f"a swathe of {x.crop} flattened and grazed off in {x.nm}, hoof-marks deep in the soil"),
    dict(when=lambda x: not x.in_crop and x.nm_cover in ("pasture", "meadow"), own=0.95, sense="sight", p=1.0, tags=["animals"],
         text=lambda x: f"{x.name} have strayed onto {x.nm}, away from {x.home}"),
    dict(when=lambda x: not x.in_crop and x.nm_cover not in ("pasture", "meadow"), own=0.95, sense="sight", p=1.0, tags=["animals"],
         text=lambda x: f"{x.name} are wandering loose on {x.nm}"),
    dict(when=lambda x: True, own=0.6, sense="sound", p=0.5, tags=["animals"],
         text=lambda x: f"lowing and the crack of hedges from {x.nm}: beasts loose where they should not be"),
    dict(when=lambda x: x.hungry, own=0.6, sense="sound", p=0.5, tags=["animals", "food"], knack="herd",
         text=lambda x: f"{x.name} bawling and roaming on {x.nm}: hungry beasts looking for grazing"),
    dict(when=lambda x: x.whose, own=0.7, sense="sight", p=0.5, tags=["animals"], knack="herd",
         text=lambda x: f"you know those beasts on {x.nm}: {x.whose}"),
    dict(when=lambda x: x.strays, own=0.8, sense="sight", p=0.6, tags=["animals"],
         text=lambda x: f"a few head broken off from {x.base} are on {x.nm} on their own" + (f" ({x.h['tag']})" if x.h["tag"] else "")),
    dict(when=lambda x: x.from_road, own=0.9, sense="sight", p=1.0, tags=["animals"],
         text=lambda x: f"beasts nobody here knows are on {x.nm}: {x.words}, come in off the road"),
]


EMPTY = [
    dict(when=lambda x: True, own=0.9, sense="sight", p=1.0, tags=["animals", "danger"], holders="herd",
         text=lambda x: f"{x.home} is empty: {x.name} are not there"),
    dict(when=lambda x: x.gap, own=0.6, sense="sight", p=0.6, tags=["animals"], holders="herd",
         text=lambda x: f"hoof-marks lead out through the gap in the fence round {x.home}"),
    dict(when=lambda x: x.gate_open, own=0.6, sense="sight", p=0.6, tags=["animals"], holders="herd",
         text=lambda x: f"the gate of {x.home} stands open and the beasts are gone"),
]


FENCE = [
    dict(when=lambda x: x.building, own=0.6, sense="sight", p=0.5, tags=["animals", "farming"],
         text=lambda x: f"stakes and {'stone' if x.kind == 'stone' else 'woven hazel'} going up round {x.nm}: {x.done}"),
    dict(when=lambda x: x.gate_open, own=0.6, sense="sight", p=1.0, tags=["animals"], gate=True,
         text=lambda x: f"the gate of {x.nm} is standing open"),
    dict(when=lambda x: x.gate_open and x.opened_by, own=0.3, sense="sight", p=0.3, tags=["animals"],
         text=lambda x: f"the gate of {x.nm} is propped open with a stone, as if on purpose"),
    dict(when=lambda x: x.whole and x.kind == "wood", own=0.3, sense="sight", p=0.08, tags=["animals"],
         text=lambda x: f"a sound wattle fence round {x.nm}"),
    dict(when=lambda x: x.whole and x.kind == "stone", own=0.4, sense="sight", p=0.08, tags=["animals", "building"],
         text=lambda x: f"a dry-stone wall round {x.nm}, its coping stones even"),
    dict(when=lambda x: x.gappy, own=0.5, sense="sight", p=0.5, tags=["animals"], knack="fence",
         text=lambda x: f"the {x.word} round {x.nm} has gaps in it: it wants mending"),
    dict(when=lambda x: x.gappy and x.kind == "wood", own=0.4, sense="sight", p=0.3, tags=["animals"],
         text=lambda x: f"the wattles round {x.nm} are sagging and the stakes rotting at the foot"),
    dict(when=lambda x: x.down, own=0.5, sense="sight", p=0.4, tags=["animals"],
         text=lambda x: f"the old {x.word} round {x.nm} is down in places: beasts could walk through it"),
    dict(when=lambda x: x.whole and x.herd_in and not x.gate_open, own=0.4, sense="sight", p=0.1, tags=["animals"],
         text=lambda x: f"{x.herd_in} safe behind the {x.word} round {x.nm}"),
]


# A beast slaughtered on a parcel (D4-71, D4-74): the kill itself that day, and what it leaves on the ground that day and the next. Read
# from the parcel's record of the day's kills (which beast, of which herd, by whom: farm._slaughter); blood, guts and crows are how
# such a record shows, a presentation choice. Every row is read by the one noticing rule (D4-75): a row sets how plain the sign is
# (`own`), its sense, its conditions and its scope, never a chance. Calibrated so that, in clear daylight with an ordinary eye: the
# kill is certain for one who worked on the parcel; the bellow is about 0.9 next door and 0.4 two steps off; the doer's own felt
# line is certain. Fog lowers the sight rows, a gale or rain the bellow, distance the bellow and the smell.
# Kinds (guides/senses.md): to the doer (the felt line); nearby as it happens (the kill, the butchering, the smell, the bellow, the
# herd, the dogs); lingering (the crows, the blood patch and smell the next day); conditional (snow, frost, a herd still there, dogs).
# `who`: "others" rows are not read by those who did the killing (their own result line tells them), "doer" rows only by them.
SLAUGHTER = [
    # the kill, today
    dict(when=lambda x: x.today, who="others", reach="near", own=1.0, sense="sight", tags=["animals", "food"],
         text=lambda x: f"{x.by} killed {x.of} on {x.nm} today: {x.it} went down kicking, and the blood ran out on the ground"),
    dict(when=lambda x: x.today, who="others", reach="near", own=0.8, sense="sight", tags=["animals", "food"],
         text=lambda x: f"{x.it} {x.was} butchered where {x.they} fell on {x.nm}: the hide stripped off, the guts heaped steaming on {x.ground}, "
                        "the meat cut from the bone"),
    dict(when=lambda x: x.today, reach="around", own=1.8, sense="smell", tags=["animals", "food"],
         text=lambda x: f"the hot, iron smell of blood and opened guts on {x.nm}"),
    dict(when=lambda x: x.today, who="others", own=2.0, sense="sound", tags=["animals"],
         text=lambda x: f"{x.bellow} on {x.nm}, a heavy fall, then quiet: a beast killed there"),
    dict(when=lambda x: x.today, who="doer", own=2.0, sense="touch", tags=["animals", "food"],
         text=lambda x: f"{x.it} kicked as {x.they} went down, and {x.its} blood ran hot over your hands: you are red to the elbows "
                        "and stink of it"),
    dict(when=lambda x: x.today and x.herd_here, own=0.38, sense="sight", tags=["animals"], knack="herd",
         text=lambda x: f"{x.herd_here} are uneasy on {x.nm}, bunched and snorting at the smell of blood"),
    # what is left on the ground, today and tomorrow
    dict(when=lambda x: True, own=0.9, sense="sight", tags=["animals"],
         text=lambda x: f"crows and kites dropping onto {x.nm}, after the leavings of a slaughter"),
    dict(when=lambda x: x.snow, reach="near", own=0.9, sense="sight", tags=["animals"],
         text=lambda x: f"blood in the snow on {x.nm}, trodden pink where a beast was killed"),
    dict(when=lambda x: x.yesterday and not x.snow, reach="near", own=0.8, sense="sight", tags=["animals"],
         text=lambda x: f"a dark patch soaked into the ground on {x.nm}" + (", flies on it" if x.warm else "")
                        + ": the blood of the beast killed there yesterday"),
    dict(when=lambda x: x.yesterday and x.warm, reach="near", own=0.6, sense="smell", tags=["animals"],
         text=lambda x: f"a smell of old blood and offal hangs over {x.nm}"),
]


# The dogs, heard where they are kept (a building with a dog at the place): read at that building's parcel.
SLAUGHTER_DOGS = [
    dict(when=lambda x: x.today, own=1.0, sense="sound", tags=["animals"],
         text=lambda x: f"the dogs are wild at the smell of blood from {x.nm}, barking and straining to get at it"),
]


# Beasts driven from one parcel to another (farm.drive: on the herd). Nearby: the hooves and lowing (carries), the drover seen.
# Lingering: the track between, two days. Conditional: wet ground (churned to mud).
DRIVEN = [
    dict(when=lambda x: x.age == 0, who="others", own=1.4, sense="sound", tags=["animals"],
         text=lambda x: f"the thud of hooves and lowing as {x.herd} are driven from {x.frm} to {x.to}"),
    dict(when=lambda x: x.age == 0, who="others", own=0.8, sense="sight", tags=["animals"],
         text=lambda x: f"{x.by} driving {x.herd} from {x.frm} to {x.to}"),
    dict(when=lambda x: x.age <= 2 and not x.wet, reach="around", own=0.6, sense="sight", tags=["animals"],
         text=lambda x: f"a trodden line of hoof-marks between {x.frm} and {x.to}"),
    dict(when=lambda x: x.age <= 2 and x.wet, reach="around", own=0.8, sense="sight", tags=["animals"],
         text=lambda x: f"the way from {x.frm} to {x.to} is churned to mud by hooves"),
]


def _herds_out(here, add) -> None:
    """Herds off their home ground and empty home pastures, fences and gates: by the noticing rule (D2-117, D2-130, D2-132)."""
    w = here._w
    for hid, h in PL.herds_here(here).items():
        if HG.head(h) <= 0 or h["parcel"] is None:
            continue
        if h["parcel"] != h["home"]:
            x = herd_context(w, hid)
            spot_rows(here, ASTRAY, x, [f"herd:{hid}", f"parcel:{h['parcel']}"], here.node, h["parcel"], add)
    for hid, h in w.s["herds"].items():                                         # home pastures of herds that are away (or lost)
        if HG.head(h) <= 0 or h["home"] not in here.parcels() or h["parcel"] == h["home"]:
            continue
        holders = [cl["claimant"] for cl in w.claims_on(("herd", hid))]
        people = sorted({m for x in holders for m in ([x] if x in w.s["people"] else w.members(x) if x in w.s["institutions"] else [])})
        spot_rows(here, EMPTY, herd_context(w, hid), [f"parcel:{h['home']}"], here.node, h["home"], add, only=people, missing=hid)
    for pid, p in here.parcels().items():
        if p.get("fence"):
            spot_rows(here, FENCE, fence_context(w, pid), [f"parcel:{pid}"], here.node, pid, add)
        for hd, _, c in FM.standing(here, pid):
            if c.get("trampled"):
                spot_rows(here, TRAMPLED, context(here, pid, holder=hd), [f"parcel:{pid}"], here.node, pid, add)


def herd_context(w, hid):
    """A herd off its home ground (ASTRAY), or its home pasture without it (EMPTY)."""
    h = w.s["herds"][hid]
    par = w.s["parcels"][h["parcel"]] if h["parcel"] in w.s["parcels"] else None
    home = w.s["parcels"].get(h["home"]) or {}
    c = (FM.main_crop(w, h["parcel"]) if par else None) or {}
    in_crop = bool(c) and c.get("area_left", 0) > 1e-6
    holders = [cl["claimant"] for cl in w.claims_on(("herd", hid))]
    hh = {iid: x["name"] for iid, x in w.s["institutions"].items()}
    whose = " and ".join(sorted({hh.get(x, x) for x in holders}))
    hfc = home.get("fence") or {}
    return SimpleNamespace(h=h, name=h["name"], base=h["base_name"] or h["name"], words=HG.herd_words(h),
                           nm=(par or {}).get("name", ""), nm_cover=(par or {}).get("cover", ""), home=home.get("name", "their pasture"),
                           in_crop=in_crop, crop=c.get("kind", "crop"), ripe=in_crop and w.d >= int(c.get("ripe_day", 10 ** 9)),
                           trampled=sum(float((cq.get("trampled") or {}).get("qty", 0.0)) for _, _, cq in (FM.standing(w, h["parcel"]) if par else [])
                                        if (cq.get("trampled") or {}).get("by") == hid),
                           hungry=int(h["hungry"]) > 0, whose=(f"they are {whose}'s" if whose else ""),
                           strays=bool(h.get("split_of")), from_road=bool(h.get("strayed_in")),
                           gap=bool(hfc.get("built")) and 0 < int(hfc.get("level", 0)) < 2, gate_open=hfc.get("gate") == "open")


def fence_context(w, pid):
    from cybertron2.engine.data import FENCES
    par = w.s["parcels"][pid]
    fc = par.get("fence") or {}
    kind = fc.get("kind", "wood")
    need = PA.fence_need(par, kind)["units"]
    built = bool(fc.get("built"))
    lvl = int(fc.get("level", 0))
    frac = min(1.0, float(fc.get("units", 0.0)) / need) if need else 0.0
    herd_in = next((h["name"] for h in w.s["herds"].values() if h["parcel"] == pid and HG.head(h) > 0), "")
    return SimpleNamespace(nm=par["name"], kind=kind, word=FENCES[kind]["words"][0], building=not built and frac > 0,
                           done=("barely begun" if frac < 0.25 else "half done" if frac < 0.75 else "nearly done"),
                           whole=built and lvl >= 2, gappy=built and lvl == 1, down=built and lvl <= 0,
                           gate_open=built and lvl > 0 and fc.get("gate") == "open", opened_by=(fc.get("opened") or {}).get("by"),
                           herd_in=herd_in)


def slaughter_context(here, pid):
    """A parcel where beasts were slaughtered today or yesterday (D4-71): which beasts, of which herd, by whom; a herd still on it;
    the houses here that keep a dog; the weather on it."""
    p = here.parcels()[pid]
    rec = p.get("slaughter") or {}
    kills = list(rec.get("kills") or [])
    age = here.day - int(rec.get("day", -10))
    n = len(kills)
    beast = kills[-1]["beast"] if kills else "beast"
    herds = list(dict.fromkeys(k["herd"] for k in kills))
    of = (f"a {beast}" if n == 1 else f"{num_word(n)} beasts") + (f" of {herds[0]}" if len(herds) == 1 else "")
    herd_here = next((h["name"] for h in PL.herds_here(here).values() if h["parcel"] == pid and HG.head(h) > 0), "")
    return SimpleNamespace(nm=p["name"], n=n, beast=beast, of=of, by=" and ".join(dict.fromkeys(k["by"] for k in kills)),
                           doers=sorted({k["by"] for k in kills}), today=age == 0, yesterday=age == 1,
                           it=f"the {beast}" if n == 1 else "the beasts", they="it" if n == 1 else "they", its="its" if n == 1 else "their",
                           was="was" if n == 1 else "were",
                           bellow=("a calf bawling" if beast == "calf" else f"a {beast} bellowing") if n == 1 else "beasts bellowing",
                           ground="the grass" if p["cover"] in ("pasture", "meadow") else "the ground",
                           herd_here=herd_here, weather=EV.weather_here(here), snow=EV.snow_lying_here(here), warm=not EV.cold_here(here),
                           dog_houses=sorted(BL.ids(here, fitting="dog")))


def _slaughtered(here, add) -> None:
    """The signs of a slaughter on each parcel here, today and the day after (D4-71): by the noticing rule, each row by its reach."""
    for pid, p in here.parcels().items():
        rec = p.get("slaughter") or {}
        if rec.get("kills") and 0 <= here.day - int(rec.get("day", -10)) <= 1:
            x = slaughter_context(here, pid)
            others = [m for m in here.people() if m not in x.doers]
            spot_rows(here, SLAUGHTER, x, [f"parcel:{pid}"], here.node, pid, add, who={"others": others, "doer": x.doers},
                      name="slaughter")
            for bid in x.dog_houses:
                spot_rows(here, SLAUGHTER_DOGS, x, [f"parcel:{pid}", f"building:{bid}"], here.node, BL.parcel_of(here, bid), add,
                          name="slaughter_dogs")
