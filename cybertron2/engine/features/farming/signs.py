"""Farming's signs (DA-24 item 3: farming carved whole; information/noticing.md): a crop in a field and the ground of a field with no
crop, its soil and its works. The rows and the crop's part of a parcel's sign context; the noticing rule, the context's other parts
and the rendering stay in engine/signs.py, which calls `field_signs` and `crop_context` where it emitted and built these before, so
every sign keeps its key and its place in the order.

A condition reads the context `x` (signs.context): x.c the crop, or None; x.p the parcel. On a field held in shares (D2-163, D2-172)
the context is one holding's: x.p is the field with that holding's crop and soil, x.the names its crop ("the Reeds' barley", or "the
barley" on a field held whole), x.part its ground ("the Reeds' part of Long Field"); x.adj_crop a neighbouring parcel with a crop
standing.
"""
from __future__ import annotations

from cybertron2.engine.data import CROPS as CROPS_
from cybertron2.engine.features.farming import farm as FA
from cybertron2.engine.signs import context
from cybertron2.engine.features.herding import api as HG

SEASONS = ("spring", "summer", "autumn", "winter")
HOLDING_ROWS = frozenset(range(3, 10))           # FIELD rows about a holding's own ground and soil (the rest: the whole parcel)


def _k(n) -> str:
    return f"{n} day{'s' if n != 1 else ''}"


def sign_view(here, pid, holder, main):
    """(holder, the parcel as its signs read it, with its farming record): on a field, one holding's view (`main`: the holding
    standing for the field, farm.main_rec); any other ground with its own (seed sown on turf, its soil)."""
    if here.parcels()[pid]["cover"] == "field":
        holder = FA.main_rec(here, pid)[0] if main else holder
        return holder, FA.view(here, pid, holder)
    return None, FA.view(here, pid, None)


def _worked_by(here, techs) -> set:
    """The parcels worked today with one of `techs`."""
    return {s.split(":", 1)[1] for e in here.events() if e.get("kind") == "work" and e.get("tech") in techs
            for s in e.get("about") or [] if s.startswith("parcel:")}


def crop_context(here, pid, p, holder, x) -> None:
    """The crop's and the field's part of a parcel's sign context `x` (signs.context): the field work today, the crop standing next
    door, whose crop it is, how it grows, the works on the ground."""
    c = p.get("crop")
    f = here.p["farming"]
    cal = here.calendar()
    x.ploughed, x.hoed, x.reaping = _worked_by(here, {"plough"}), _worked_by(here, {"hoe"}), _worked_by(here, {"reap"})
    par = here.parcels()[pid]
    if FA.named(here, pid):                                                    # a field in shares: the holding reaped (D2-172)
        x.reaping = {pid} if any(e.get("kind") == "work" and e.get("tech") == "reap" and f"parcel:{pid}" in (e.get("about") or [])
                                 and e.get("holding") == holder for e in here.events()) else set()
    standing = [here.parcels()[q]["name"] for q in p["adj"]
                if any(cq.get("area_left", 0) > 1e-6 for _, _, cq in FA.standing(here, q))]
    x.adj_crop = standing[0] if standing else None
    names = FA.names_of(here)
    x.holder = holder
    x.the = FA.the_crop(names, here, pid, holder, c) if c else ""
    x.part = FA.the_part(names, here, pid, holder) if par["cover"] == "field" else p["name"]
    plural = bool(c) and str(c.get("kind", "")).endswith("s")
    x.be, x.stands = ("are", "stand") if plural else ("is", "stands")
    x.sowing = _worked_by(here, {"sow"})
    x.green_cut = set((here.today().get("green_cut") or {}).keys()) if hasattr(here, "today") else set()
    x.turned = (here.today().get("turned") or {}) if hasattr(here, "today") else {}
    x.dead = p.get("dead") if p.get("dead") and here.day - int(p["dead"].get("day", 0)) <= 8 else None
    if c:
        c = FA.started(c, here.day)
        x.c = c
        x.growing = c.get("progress", 0.0) < 1.0 and c["area_left"] > 1e-6
        x.ripe = not x.growing and c["area_left"] > 1e-6 and here.day >= int(c["ripe_day"])
        x.lying = bool(c.get("lying")) and x.growing
        x.stand = float(c.get("stand", 1.0))
        x.rate = FA.rate(c["crop"], cal["season"])
        x.since = here.day - int(c.get("sown", here.day))
        x.frost_recent = c.get("frost_day") is not None and here.day - int(c["frost_day"]) <= 1
        x.never = bool(c.get("never")) and x.growing
        x.no_winter = CROPS_.get(c["crop"], {}).get("needs_winter") is not None and (c.get("no_winter") or int(c.get("stalled", 0)) > 0)
        x.poor = x.ripe and float(c.get("quality", 1.0)) * x.stand < 0.6
        x.rotting = bool(c.get("rotting")) and c["area_left"] > 1e-6
        x.failed = bool(c.get("failed") and c.get("shown_failed"))
        x.weeds = FA.weed_gain(f, c.get("weeded", 0.0) / max(1e-9, c["area"])) < 0.2
        x.window_left = int(c["ripe_day"]) + int(c.get("window", 2)) - 1 - here.day
        left_in_season = cal["left"]
        winter_next = SEASONS[(SEASONS.index(cal["season"]) + 1) % 4] == "winter"
        x.frost_first = x.never or (winter_next and int(c["ripe_day"]) - here.day > left_in_season and not c.get("hardy"))
        x.progress = float(c.get("progress", 0.0))                              # its own growth (D4-106)
        tr = c.get("trampled") or {}
        x.trampled_days = here.day - int(tr["day"]) if tr.get("day") is not None else None
        x.trampled_qty = float(tr.get("qty", 0.0))
        x.trampled_from = here.parcels().get(HG.herd_home(here, tr.get("by")), {}).get("name", "the pastures")
    else:
        x.trampled_days, x.trampled_qty, x.trampled_from = None, 0.0, ""
        x.growing = x.ripe = x.rotting = x.failed = x.weeds = x.frost_first = False
        x.window_left = 0
        x.progress = 0.0
    wk = p.get("works") or {}
    x.works_done = min(1.0, float(wk.get("done", 0.0)) / max(1.0, float(p["size"]))) if wk.get("ground") == p.get("ground") else 0.0
    x.works_unkept = bool(wk) and x.works_done > 0 and cal["left"] <= 1 and wk.get("kept", 0.0) < 1.0
    x.works_begun = bool(wk) and 0.0 < x.works_done < 1.0


# ---------------------------------------------------------------------- crops in a field
CROP = [
    # reaping today (D4-74): heard, seen; conditional: rain on the cut sheaves
    dict(when=lambda x: x.c is not None and x.pid in x.reaping, own=1.0, sense="sound", tags=["farming", "harvest"],
         text=lambda x: f"the swish of sickles in {x.the} in {x.nm}"),
    dict(when=lambda x: x.c is not None and x.pid in x.reaping, own=0.8, sense="sight", tags=["farming", "harvest"],
         text=lambda x: f"{x.the} in {x.nm} going down in swathes, sheaves laid in rows behind the sickles"),
    dict(when=lambda x: x.c is not None and x.pid in x.reaping and x.weather in ("rain", "heavy rain"), reach="near", own=0.8,
         sense="sight", tags=["farming", "harvest", "food"], text=lambda x: f"wet sheaves lying in {x.nm}: {x.the} cut in the rain"),
    # growing
    dict(when=lambda x: x.growing and not x.failed and not x.lying and x.stand >= 0.6, sense="sight", p=0.10, tags=["farming"],
         text=lambda x: f"{x.the} in {x.nm} {x.be} up in green rows"),
    dict(when=lambda x: x.growing and not x.failed and not x.lying and not x.never, sense="sight", p=0.12, tags=["farming", "harvest"],
         knack="reap", text=lambda x: f"you judge {x.the} in {x.nm} will be fit to reap in about {_k(x.c['ripe_day'] - x.day)}"),
    dict(when=lambda x: x.growing and not x.failed and x.weeds and x.day - x.c["sown"] >= 2, sense="sight", p=0.2,
         tags=["farming"], knack="weed", text=lambda x: f"thistle and dock are coming up among {x.the} in {x.nm}"),
    dict(when=lambda x: x.growing and not x.failed and not x.weeds, sense="sight", p=0.08, tags=["farming"],
         text=lambda x: f"{x.part} is clean of weeds"),
    dict(when=lambda x: x.growing and not x.failed and not x.lying and x.progress < 0.25, sense="sight", p=0.08, tags=["farming"],
         text=lambda x: f"{x.the} in {x.nm} {x.be} just through, a green haze on the soil"),
    dict(when=lambda x: x.growing and not x.failed and x.c.get("crop") == "legumes" and 0.35 <= x.progress < 0.75 and not x.cold,
         sense="sight", p=0.1, tags=["farming"], text=lambda x: f"{x.the} in {x.nm} {x.be} in flower, bees working along the rows"),
    dict(when=lambda x: x.growing and not x.failed and x.c.get("crop") != "legumes" and x.progress >= 0.6, sense="sight", p=0.1,
         tags=["farming"], text=lambda x: f"{x.the} in {x.nm} {x.stands} high, the ears filling"),
    dict(when=lambda x: x.growing and not x.failed and x.c.get("hardy") and x.cold, sense="sight", p=0.12, tags=["farming", "season"],
         text=lambda x: f"{x.the} in {x.nm} {x.stands} green through the frost"),
    dict(when=lambda x: x.growing and x.c.get("crop") == x.p.get("last_crop"), sense="sight", p=0.1, tags=["farming"], knack="sow",
         text=lambda x: f"{x.the} in {x.nm} follows the same crop last year: the ground tires of it, and it fails more often"),
    dict(when=lambda x: x.growing and not x.failed and x.c["broken"] >= 0.5 * x.c["area"], sense="sight", p=0.08,
         tags=["farming"], knack="sow", text=lambda x: f"{x.the} in {x.nm} {x.stands} thick and even"),
    dict(when=lambda x: x.growing and not x.failed and not x.c.get("hardy") and x.frost_first, sense="sight", p=0.3,
         tags=["farming", "season", "food"], knack="sow",
         text=lambda x: f"{x.the} in {x.nm} will not ripen before the frosts come"),
    dict(when=lambda x: x.growing and x.failed, sense="sight", p=0.6, tags=["farming", "food"],
         text=lambda x: f"{x.the} in {x.nm} {x.be} withering, the leaves spotted and brown"),
    dict(when=lambda x: x.growing and x.failed and not x.cold, sense="smell", p=0.2, tags=["farming"],
         text=lambda x: f"a sour smell off {x.nm}"),
    # growth by the season (D4-106; proposals/crop_growth.md §4): plain when bad, subtle when slight; the farmer's eye reads more
    dict(when=lambda x: x.c is not None and x.pid in x.sowing and x.since == 0, own=1.2, sense="sight", tags=["farming"],
         text=lambda x: f"seed being broadcast across {x.nm}, rooks following the sower"),
    dict(when=lambda x: x.lying and x.since >= 2, own=1.2, sense="sight", tags=["farming", "food"],
         text=lambda x: f"nothing has come up yet in {x.nm}, though {x.the} was sown {_k(x.since)} ago"),
    dict(when=lambda x: x.lying and x.stand < 0.85, own=1.2, sense="sight", tags=["farming", "food"],
         text=lambda x: f"pigeons working the sown ground in {x.nm}, pecking up the seed"),
    dict(when=lambda x: x.growing and not x.lying and x.stand < 0.6 and not x.frost_recent, own=2.0, sense="sight", tags=["farming", "food"],
         text=lambda x: f"only a scattering of {x.c['kind']} has come up in {x.nm}, bare soil between the plants"),
    dict(when=lambda x: x.growing and not x.lying and not x.failed and x.rate < 0.7 and not (x.c.get("hardy") and x.season == "winter"),
         own=0.8, sense="sight", tags=["farming"], knack="sow",
         text=lambda x: f"{x.the} in {x.nm} {x.be} short and pale for {'their' if x.be == 'are' else 'its'} age: slow to come on"),
    dict(when=lambda x: x.growing and x.frost_recent and x.stand >= 0.5, own=2.0, sense="sight", tags=["farming", "season", "food"],
         text=lambda x: f"the frost has blackened the tips of {x.the} in {x.nm}"),
    dict(when=lambda x: x.growing and x.frost_recent and x.stand < 0.5, own=2.0, sense="sight", tags=["farming", "season", "food"],
         text=lambda x: f"half {x.the} in {x.nm} lies dead after the frosts, the rest blackened"),
    dict(when=lambda x: x.growing and x.no_winter and x.progress >= 0.5, own=0.8, sense="sight", tags=["farming", "food"], knack="sow",
         text=lambda x: f"{x.the} in {x.nm} has run up thin and is setting few ears"),
    dict(when=lambda x: x.poor and not x.rotting, own=1.0, sense="sight", tags=["farming", "harvest", "food"],
         text=lambda x: f"{x.the} in {x.nm} {x.stands} sparse and short in the ear"),
    dict(when=lambda x: x.poor and not x.rotting, own=0.5, sense="touch", tags=["farming", "harvest", "food"], knack="reap",
         text=lambda x: f"the ears in {x.nm} are light and thin: there will be little in them"),
    dict(when=lambda x: x.pid in x.green_cut, own=1.2, sense="sight", tags=["farming", "harvest"],
         text=lambda x: f"{x.the} in {x.nm} being cut green, before {'their' if x.be == 'are' else 'its'} time"),
    # ripe
    dict(when=lambda x: x.ripe and not x.rotting, sense="sight", p=0.35, tags=["farming", "harvest", "food"],
         text=lambda x: f"{x.the} in {x.nm} {x.stands} ripe and ready for the sickle"),
    dict(when=lambda x: x.ripe and not x.rotting and x.pid not in x.worked, sense="sound", p=0.3, tags=["farming", "harvest"],
         text=lambda x: f"rooks and pigeons are at the ripe {x.c['kind']} in {x.nm}, with nobody there to drive them off"),
    dict(when=lambda x: x.ripe and not x.rotting, sense="touch", p=0.2, tags=["farming", "harvest"], knack="reap",
         text=lambda x: (f"the pods in {x.nm} rattle dry in the hand: {x.the} {x.be} ready" if x.c.get("crop") == "legumes"
                         else f"the ears in {x.nm} rub out hard in the hand: {x.the} {x.be} ready")),
    dict(when=lambda x: x.ripe and not x.rotting and x.weather in ("rain", "heavy rain", "gale"), sense="sound", p=0.25,
         tags=["farming", "harvest"], text=lambda x: f"{'wind' if x.weather == 'gale' else 'rain'} beating on the ripe {x.c['kind']} in {x.nm}: "
                                                      "it wants cutting"),
    dict(when=lambda x: x.ripe and not x.rotting and x.window_left <= 0, sense="sight", p=0.5, tags=["farming", "harvest", "food"],
         knack="reap", text=lambda x: f"{x.the} in {x.nm} cannot stand much longer: a day or two more and it will be lost"),
    dict(when=lambda x: x.c is not None and x.c.get("reaped") and x.c["area_left"] > 1e-6, sense="sight", p=0.25,
         tags=["farming", "harvest"], text=lambda x: f"sheaves stooked in {x.nm}, the rest of {x.the} still standing"),
    # rotting
    dict(when=lambda x: x.rotting, sense="sight", p=0.6, tags=["farming", "harvest", "food"],
         text=lambda x: f"{x.the} in {x.nm} {x.be} going over: "
                        + ("pods splitting" if x.c.get("crop") == "legumes" else "ears shedding") + " and rotting in the field"),
    dict(when=lambda x: x.rotting and not x.cold, sense="smell", p=0.3, tags=["farming", "food"],
         text=lambda x: f"a smell of wet rot from {x.nm}"),
    dict(when=lambda x: x.rotting, sense="sight", p=0.25, tags=["farming"],
         text=lambda x: f"half {x.the} in {x.nm} lies flat, beaten down"),
]

# ---------------------------------------------------------------------- the ground of a field with no crop, its soil and its works
FIELD = [
    # ploughing and hoeing today (D4-74): heard, the birds after the share; conditional: frozen clods
    dict(when=lambda x: x.pid in x.ploughed, own=1.0, sense="sound", tags=["farming", "animals"],
         text=lambda x: f"the creak of the plough and the ox-team blowing in {x.nm}" + (", the share grating on frozen clods" if x.cold else "")),
    dict(when=lambda x: x.pid in x.ploughed and not x.snow, own=0.9, sense="sight", tags=["farming"],
         text=lambda x: f"rooks and gulls following the plough down {x.nm}"),
    dict(when=lambda x: x.pid in x.hoed, own=0.6, sense="sound", tags=["farming"],
         text=lambda x: f"the chop of hoes in {x.nm}"),
    dict(when=lambda x: x.c is None and x.dead is not None, own=2.0, sense="sight", tags=["farming", "food", "season"],
         text=lambda x: f"the {x.dead['kind']} in {x.nm} is dead and black, nothing left standing"),           # D4-106
    dict(when=lambda x: x.pid in x.turned, own=1.2, sense="sight", tags=["farming"],
         text=lambda x: f"{x.nm} being turned over, the green {x.turned[x.pid]} going under"),                  # D4-106
    dict(when=lambda x: x.c is None and x.p.get("broken", 0) > 0.1, sense="sight", p=0.15, tags=["farming"],
         text=lambda x: f"{x.nm} is dug over, the soil turned dark and ready for seed"),
    dict(when=lambda x: x.c is None and x.p.get("broken", 0) <= 0.1 and x.p.get("last_crop"), sense="sight", p=0.06, tags=["farming"],
         text=lambda x: f"stubble in {x.nm}"),
    dict(when=lambda x: x.c is None and x.herds_on(x.pid), sense="sight", p=0.12, tags=["farming", "animals"],
         text=lambda x: f"the beasts are grazing the stubble in {x.nm}"),
    dict(when=lambda x: x.c is None and not x.p.get("last_crop") and x.p.get("broken", 0) <= 0.1, sense="sight", p=0.06,
         tags=["farming"], text=lambda x: f"{x.nm} lies fallow, rough with grass and weeds"),
    dict(when=lambda x: x.p["fertility"] >= 1.05, sense="touch", p=0.15, tags=["farming"], knack="sow",
         text=lambda x: f"the soil of {x.nm} crumbles dark and rich"),
    dict(when=lambda x: 0.55 <= x.p["fertility"] < 0.8, sense="sight", p=0.18, tags=["farming"], knack="sow",
         text=lambda x: f"the soil of {x.nm} is pale and thin: it has been cropped hard"),
    dict(when=lambda x: x.p["fertility"] < 0.55, sense="sight", p=0.3, tags=["farming", "food"], knack="sow",
         text=lambda x: f"the soil of {x.nm} is worn out: last year's crop came up sparse and yellow"),
    dict(when=lambda x: x.p.get("ground") == "wet" and x.works_done < 0.5, sense="sight", p=0.25, tags=["farming"],
         text=lambda x: f"water stands in the low corners of {x.nm}"),
    dict(when=lambda x: x.p.get("ground") == "wet" and x.works_done < 0.5 and x.weather == "heavy rain", sense="sight", p=0.35,
         tags=["farming"], text=lambda x: f"{x.nm} is flooded in its low parts after the rain"),
    dict(when=lambda x: x.p.get("ground") == "hill" and x.works_done < 0.5 and x.weather == "heavy rain", sense="sight", p=0.3,
         tags=["farming"], text=lambda x: f"the rain is carrying the soil of {x.nm} down the slope in brown runnels"),
    dict(when=lambda x: x.p.get("ground") == "wet" and x.works_done < 0.5 and x.season in ("autumn", "spring"), sense="touch",
         p=0.3, tags=["farming"], knack="sow", text=lambda x: f"the ground of {x.nm} is sodden underfoot: it wants draining"),
    dict(when=lambda x: x.p.get("ground") == "wet" and x.works_done >= 0.5, sense="sight", p=0.1, tags=["farming"],
         text=lambda x: f"{x.nm}'s ditches run full and the ground between them is firm"),
    dict(when=lambda x: x.p.get("ground") == "hill" and x.works_done < 0.5, sense="sight", p=0.2, tags=["farming"],
         text=lambda x: f"the soil of {x.nm} has washed down the slope, stones showing at the top"),
    dict(when=lambda x: x.p.get("ground") == "hill" and x.works_done >= 0.5, sense="sight", p=0.12, tags=["farming"],
         text=lambda x: f"stone terraces step up {x.nm}"),
    dict(when=lambda x: x.works_unkept, sense="sight", p=0.3, tags=["farming"], knack="sow",
         text=lambda x: f"the {'banks round' if x.p.get('ground') == 'wet' else 'terrace walls of'} {x.nm} are slumping: they want mending"),
    dict(when=lambda x: x.works_begun, sense="sight", p=0.25, tags=["farming"],
         text=lambda x: f"{'ditches' if x.p.get('ground') == 'wet' else 'terraces'} half made in {x.nm}"),
]


def field_signs(here, emit, x, pid, par) -> None:
    """A crop (CROP, table "crop") and a field's ground (FIELD, table "field"), by signs.facts' emitter, where it emitted them: seed
    sown on turf (D4-106); on a field a crop for each holding (D2-172), and the ground and soil of each holding in its own words."""
    about = [f"parcel:{pid}"]
    if par["cover"] != "field" and FA.field(here, pid).get("crop"):
        emit(CROP, x, about, parcel=pid, table="crop")
    if par["cover"] != "field":
        return
    for hd, _, _ in FA.standing(here, pid):
        emit(CROP, context(here, pid, holder=hd), about, parcel=pid, table="crop")
    if not FA.named(here, pid):
        emit(FIELD, x, about, parcel=pid, table="field")
        return
    emit(FIELD, x, about, parcel=pid, only=set(range(len(FIELD))) - HOLDING_ROWS, table="field")
    for hd, _ in FA.records(FA.field(here, pid)):
        if FA.plots_of(here, pid, hd) > 0:
            xh = context(here, pid, holder=hd)
            xh.nm = xh.part
            emit(FIELD, xh, about, parcel=pid, only=HOLDING_ROWS, table="field")
