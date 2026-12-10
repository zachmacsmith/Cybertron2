"""Building's signs (DA-24 item 4: building carved whole; information/noticing.md): what a building shows, from its shelter and
fire to its store, its works, its words and its finish. The rows and their context; the noticing rule and the rendering stay in
engine/signs.py, which calls `building_signs` where it emitted these before, so every sign keeps its key and its place in the
order. A grand building seen from the road (signs.GRAND_AHEAD) stays with the road's rule.
"""
from __future__ import annotations

from types import SimpleNamespace

from cybertron2.engine.features.processing import api as PROC
from cybertron2.engine.features.weather import api as EV


def _amt(q) -> str:
    return "none" if q < 0.05 else ("a little" if q < 1.5 else ("some" if q < 4 else ("plenty" if q < 10 else "a great deal")))


def _lv(x):
    """A building's level in worlds with shelter in levels (brief 4 §3), else None."""
    return x.b.get("level")


BUILDING = [
    dict(when=lambda x: x.b["condition"] == 2 and not x.camp and _lv(x) in (None, 5), sense="sight", p=0.06, tags=["building"],
         text=lambda x: f"{x.nm} is sound"),
    # the levels' own signs (brief 4 §3, shelter_damage.md §1): each a state one can see, and mend
    dict(when=lambda x: _lv(x) == 4 and not x.camp, sense="touch", p=0.35, tags=["building", "shelter"],
         text=lambda x: f"a draught at {x.nm}'s hearth; the daub cracked by the door"),
    dict(when=lambda x: _lv(x) == 3 and not x.camp, sense="sight", p=0.4, tags=["building", "shelter"],
         text=lambda x: f"light through {x.nm}'s wall by the bins: the daub has holes in it, and the thatch is thin"),
    dict(when=lambda x: _lv(x) == 2 and not x.camp, sense="sight", p=0.5, tags=["building", "shelter", "animals"],
         text=lambda x: f"a wall of {x.nm} is breached and the door broken: a hole a fox could use"),
    dict(when=lambda x: _lv(x) == 1 and not x.camp, sense="sight", p=0.6, tags=["building", "shelter"],
         text=lambda x: f"{x.nm}'s roof is half fallen in"),
    dict(when=lambda x: _lv(x) == 2 and x.camp, sense="sight", p=0.5, tags=["shelter"],
         text=lambda x: f"{x.nm} is sagging: rain through the brush"),
    dict(when=lambda x: x.b["condition"] == 1 and _lv(x) is None, sense="sight", p=0.35, tags=["building", "shelter"],
         text=lambda x: f"{x.nm} is in poor repair: the thatch slipping, a wall cracked"),
    dict(when=lambda x: x.b["condition"] == 1 and x.cold, sense="touch", p=0.3, tags=["shelter"],
         text=lambda x: f"a cold draught cuts through {x.nm}"),
    dict(when=lambda x: x.b["condition"] == 1 and not x.camp and x.weather in ("rain", "heavy rain"), sense="sight", p=0.35,
         tags=["shelter", "building"], text=lambda x: f"rain coming in through {x.nm}'s roof, puddles on the floor"),
    dict(when=lambda x: x.b["condition"] == 1 and not x.camp and x.weather == "gale", sense="sound", p=0.35, tags=["shelter", "building"],
         text=lambda x: f"the gale tearing at {x.nm}'s loose thatch"),
    dict(when=lambda x: x.b["condition"] == 0, sense="sight", p=0.5, tags=["building", "shelter"], text=lambda x: f"{x.nm} is a ruin"),
    dict(when=lambda x: x.b["condition"] == 0 and x.snow, sense="sight", p=0.3, tags=["building", "shelter"],
         text=lambda x: f"snow drifted in through {x.nm}'s broken walls"),
    dict(when=lambda x: x.mended, sense="sight", p=0.3, tags=["building"],
         text=lambda x: f"fresh timber in {x.nm}'s walls: someone has been mending it"),
    dict(when=lambda x: x.camp, sense="sight", p=0.2, tags=["shelter", "travel"],
         text=lambda x: f"{x.nm}: a lean-to of branches round a fire ring"),
    dict(when=lambda x: x.camp and _lv(x) is None and x.b.get("lasts_until") is not None and x.b["lasts_until"] - x.day <= 2, sense="sight", p=0.3,
         tags=["shelter"], text=lambda x: f"{x.nm} is sagging: it will not stand many more nights"),
    dict(when=lambda x: x.fire_place and x.b["fire"], sense="sight", p=0.06, tags=["shelter"],
         text=lambda x: f"smoke from {x.nm}'s roof at dawn"),
    dict(when=lambda x: x.fire_place and x.b["fire"] and x.weather == "fog", sense="sight", p=0.1, tags=["shelter"],
         text=lambda x: f"smoke from {x.nm} hangs low in the fog"),
    dict(when=lambda x: x.fire_place and x.b["fire"] and x.cold, sense="smell", p=0.1, tags=["shelter"],
         text=lambda x: f"wood smoke from {x.nm} on the cold air"),
    dict(when=lambda x: x.fire_place and not x.b["fire"] and x.was_cold and x.live, sense="sight", p=0.5, tags=["shelter", "danger"],
         text=lambda x: f"no smoke from {x.nm}'s roof after a cold night"),
    dict(when=lambda x: x.fuel < 4 and x.live and x.fire_place, sense="sight", p=0.3, tags=["timber", "shelter", "fuel"],
         text=lambda x: f"the woodpile by {x.nm} is nearly gone: not a cold night's burning left"),
    dict(when=lambda x: x.timber >= 2, sense="sight", p=0.05, tags=["timber", "shelter"],
         text=lambda x: f"the woodpile by {x.nm}: {_amt(x.timber)}"),
    dict(when=lambda x: x.firewood >= 2, sense="sight", p=0.06, tags=["timber", "shelter", "fuel"],
         text=lambda x: f"bundles of sticks stacked against {x.nm}: {_amt(x.firewood)} firewood"),
    # building and growing (D2-9): a frame going up, a house new or crowded, a house too big for its fire, a baby
    dict(when=lambda x: x.b.get("unfinished"), sense="sight", p=0.5, tags=["building"],
         text=lambda x: f"{x.nm} is going up: a frame of poles, the wattle half woven"),
    dict(when=lambda x: x.b.get("unfinished") and x.worked_on, sense="sound", p=0.5, tags=["building"],
         text=lambda x: f"mallets and the snap of withies from {x.nm}'s frame"),
    dict(when=lambda x: x.new, sense="sight", p=0.4, tags=["building"],
         text=lambda x: f"{x.nm} is new: the wattle still green, the daub not yet dry"),
    dict(when=lambda x: x.crowded, sense="sight", p=0.35, tags=["shelter"],
         text=lambda x: f"{x.nm} is crowded: people sleeping on the floor between the beds"),
    dict(when=lambda x: x.half_cold, sense="touch", p=0.35, tags=["shelter", "fuel"],
         text=lambda x: f"the far end of {x.nm} stayed cold in the night: one fire is not enough for it"),
    dict(when=lambda x: x.ring_only and x.b["fire"], sense="smell", p=0.25, tags=["shelter"],
         text=lambda x: f"smoke hangs in {x.nm}: an open fire ring, no hearth to draw it"),
    dict(when=lambda x: x.babies, sense="sound", p=0.4, tags=["family"],
         text=lambda x: f"a baby crying in {x.nm}"),
    dict(when=lambda x: x.children, sense="sound", p=0.12, tags=["family"],
         text=lambda x: f"children's voices about {x.nm}"),
    dict(when=lambda x: "bread" in x.made or "oven bread" in x.made, sense="smell", p=0.4, tags=["food"],
         text=lambda x: f"the smell of baking bread from {x.nm}"),
    dict(when=lambda x: {"grind", "mill", "water mill"} & x.made, sense="sound", p=0.3, tags=["food"],
         text=lambda x: f"the grinding of stones from {x.nm}"),
    dict(when=lambda x: {"smelt", "copper tool", "coin"} & x.made, sense="sound", p=0.45, tags=["craft", "smithing"],
         text=lambda x: f"hammering from {x.nm}"),
    dict(when=lambda x: "water mill" in x.made, sense="sound", p=0.4, tags=["food"], text=lambda x: f"the creak and splash of the wheel at {x.nm}"),
    dict(when=lambda x: "dry meat" in x.made, sense="smell", p=0.3, tags=["food"], text=lambda x: f"the smell of meat drying in smoke at {x.nm}"),
    dict(when=lambda x: "dry fish" in x.made, sense="smell", p=0.3, tags=["food"], text=lambda x: f"the smell of fish drying in smoke at {x.nm}"),   # D4-122
    dict(when=lambda x: "cheese" in x.made, sense="smell", p=0.25, tags=["food", "animals"],
         text=lambda x: f"the sour smell of cheese-making from {x.nm}"),
    dict(when=lambda x: {"smelt"} & x.made, sense="smell", p=0.3, tags=["craft", "mining"],
         text=lambda x: f"sharp fumes from {x.nm}: someone is smelting"),
    # what is made there today, heard and seen (D4-74): woodwork, a weapon, hides cut and stitched
    dict(when=lambda x: x.made & {"crude weapon", "crude tool", "wooden plough", "handcart"}, own=0.8, sense="sound", tags=["craft"],
         text=lambda x: f"the knock and scrape of wood being shaped at {x.nm}"),
    dict(when=lambda x: "crude weapon" in x.made, own=0.7, sense="sight", tags=["craft", "danger", "weapons"],
         text=lambda x: f"{x.makers['crude weapon']} shaping a club or a spear at {x.nm}, hardening it in the fire"),
    dict(when=lambda x: x.made & {"tent", "bedroll", "pack", "harness"}, own=0.5, sense="sight", tags=["craft"],
         text=lambda x: f"{x.makers_any({'tent', 'bedroll', 'pack', 'harness'})} cutting and stitching hides at {x.nm}"),
    dict(when=lambda x: x.mended, own=0.8, sense="sound", tags=["building"],
         text=lambda x: f"mallets knocking at {x.nm}'s walls"),
    # the smokehouse (brief 5 §4a; process.py): its fire last night with a batch on the racks, or the racks hung and the fire dead.
    # Nearby: the smoke through the thatch, the smell (carries). Conditional: fog holds the smoke down. A change: the fire gone out.
    dict(when=lambda x: x.smoking and x.weather != "fog", own=3.6, sense="sight", tags=["food", "fuel"],   # u8 §5, §6: 0.45 next door
         text=lambda x: f"smoke rising from {x.nm} this morning"),
    dict(when=lambda x: x.smoking, own=1.2, reach="around", sense="smell", tags=["food"],                  # smell carries by steps
         text=lambda x: f"the smell of smoke and {x.smoking} about {x.nm}"),          # what hangs, read from the lots (W-111)
    dict(when=lambda x: x.smoking and x.weather == "fog", own=2.4, reach="around", sense="sight", tags=["food"],
         text=lambda x: f"smoke lying low about {x.nm} in the fog"),
    dict(when=lambda x: x.smoke_out, reach="near", own=0.8, sense="sight", tags=["food", "fuel"],
         text=lambda x: f"no smoke from {x.nm} this morning, though {x.smoke_out} hang on its racks: its fire has gone out"),
    # boiling salt at a brine pan (brief 5 §4b.5): today, the steam and the smell of the pan, the salter's fire, all day if long at
    # it; lingering two days, white crusts on the pan's rim
    dict(when=lambda x: x.salt_n, own=1.2, sense="sight", tags=["salt", "fuel"],
         text=lambda x: f"steam rising from the pan at {x.nm}, and a smell of salt and wood smoke"),
    dict(when=lambda x: x.salt_n, own=0.7, sense="sound", tags=["salt", "fuel"],
         text=lambda x: f"the salter's fire roaring under the pan at {x.nm}"),
    dict(when=lambda x: x.salt_n >= 3, own=1.0, sense="sight", tags=["salt", "fuel"],
         text=lambda x: f"the salter's fire at {x.nm} has burned all day, and the woodpile beside it gone down"),
    dict(when=lambda x: x.salt_age is not None and 0 < x.salt_age <= 2, reach="near", own=0.6, sense="sight", tags=["salt"],
         text=lambda x: f"white crusts of salt on the rim of the pan at {x.nm}"),
    # fish going off in a store (signs pass, 17 Nov): it spoils at x2 there and goes to nothing, so no rotting good is left; the
    # smell, the morning after, for those in it or at it
    dict(when=lambda x: x.going_off, reach="near", own=1.2, sense="smell", tags=["food", "fishing"],
         text=lambda x: f"the {x.going_off} in {x.nm}'s store going soft and starting to smell: it will not keep"),
    # food rotting in the store (D4-74)
    dict(when=lambda x: x.rotting and not x.cold, own=0.8, sense="smell", tags=["food"],
         text=lambda x: f"a stink of {x.rotting[0]} from {x.nm}'s store"),
    dict(when=lambda x: x.rotting and not x.cold, reach="near", own=0.6, sense="sight", tags=["food"],
         text=lambda x: f"flies at the {x.rotting[0]} in {x.nm}, gone green and slimy"),
    # extravagance in tiers (D2-171): how far off a fine, rich or grand building is noticed (own; reach "around": next door at most).
    # Calibrated, clear day, ordinary eye: fine about 1 on its parcel and 0.4 next door; rich 0.6 next door, 0.3 across the place;
    # grand certain on it and next door, 0.5 across the place. Its look is a presentation choice by structure (TIER_LOOK).
    dict(when=lambda x: x.tier == "fine", sense="sight", own=4.0, reach="around", tags=["building"],
         text=lambda x: f"{x.nm} is finely built: {TIER_LOOK['fine'][x.look]}"),
    dict(when=lambda x: x.tier == "rich", sense="sight", own=6.0, tags=["building"],
         text=lambda x: f"{x.nm} is richly built: {TIER_LOOK['rich'][x.look]}"),
    dict(when=lambda x: x.tier == "grand", sense="sight", own=10.0, tags=["building"],
         text=lambda x: f"{x.nm} stands over everything about it: {TIER_LOOK['grand'][x.look]}"),
    # a building being rebuilt or added to (02zh §2): the work shows
    dict(when=lambda x: (x.b.get("works") or {}).get("kind") == "upgrade", sense="sight", own=1.0, tags=["building", "shelter"],
         text=lambda x: f"{x.nm} is half pulled down and going up again in {x.b['works']['to']}"),
    dict(when=lambda x: (x.b.get("works") or {}).get("kind") == "room", sense="sight", own=0.8, tags=["building"],
         text=lambda x: f"a new room going up against {x.nm}" if int(x.b["works"].get("storey", 1)) == 1 else f"a new storey going up on {x.nm}"),
    dict(when=lambda x: x.fits, sense="sight", p=0.05, tags=["building"], text=lambda x: f"{x.nm} has " + ", ".join(x.fits)),
    dict(when=lambda x: x.b["door"] == "barred", sense="sight", p=0.3, tags=["danger"], text=lambda x: f"{x.nm}'s door is barred"),
    dict(when=lambda x: x.b["door"] != "barred", sense="sight", p=0.05, tags=["food"], peek=True,
         text=lambda x: f"through {x.nm}'s open door: " + (", ".join(f"{_amt(q)} {i}" for i, q in sorted(x.stock.items())
                                                                    if q >= 0.5 and i != "timber") or "nothing much")),
    dict(when=lambda x: x.food_left < x.live_n and x.live, sense="sight", p=0.2, tags=["food"], knack=None,
         text=lambda x: f"the bins in {x.nm} look near empty"),
]


TIER_LOOK = {
    "fine": {"wattle": "the wattle close-woven and limewashed white", "timber": "its timbers squared and its door-posts carved",
             "stone": "its stone dressed and laid close", "post": "the post carved from top to foot", "stone_m": "the stone shaped and smoothed",
             "cairn": "the stones chosen and laid with care"},
    "rich": {"wattle": "limewashed and painted in colours, the thatch trimmed and patterned",
             "timber": "carved timbers painted red and ochre, the door studded", "stone": "carved stone about the door and windows",
             "post": "carved and painted from top to foot", "stone_m": "cut with patterns and stained with ochre",
             "cairn": "a great heap of picked white stones"},
    "grand": {"wattle": "a long house of fine work, limewashed and painted", "timber": "a great carved and painted timber house",
              "stone": "a great house of dressed stone, carved about its doors", "post": "a great carved and painted post, taller than any tree near it",
              "stone_m": "a huge standing stone, carved and stained", "cairn": "a great white cairn, higher than a house"},
}


# A house's walls as one breaking in at night meets them (the raid's signs): wattle that gives, or timber and stone with a barred door.
WALLS = {"wattle": "wattle", "timber": "barred", "stone": "barred"}


def raid_context(w, bid) -> dict:
    """A house as one inside or nearby meets a break-in at night (signs' NIGHT rows): its name, whether a camp, its walls (WALLS),
    its dog, and the night's weather, cold, season and snow where it stands."""
    b = w.s["buildings"][bid]
    node = b["node"]
    return {"house": b["name"], "camp": b["structure"] == "camp", "walls": WALLS.get(b["structure"]),
            "dog": bool(b["fittings"].get("dog")), "weather": EV.weather(w, node), "cold": EV.cold(w, node),
            "season": w.calendar()["season"], "snow": EV.snow_lying(w, node)}


def building_context(here, bid):
    from cybertron2.engine.data import FITTINGS, TECHNIQUES
    b = here.buildings()[bid]
    st = here.stock(bid)
    live = [x for x in here.people() if bid in here.homes_here(x)] if b["fittings"].get("beds") else []   # who lives in it: a dwelling's
    made = {e.get("tech") for e in here.events() if e.get("kind") == "make" and f"building:{bid}" in (e.get("about") or [])}
    mended = any(e.get("kind") == "work" and e.get("tech") == "repair" and f"building:{bid}" in (e.get("about") or []) for e in here.events())
    x = SimpleNamespace(here=here, b=b, nm=b["name"], day=here.day, cold=EV.cold_here(here), stock=st, timber=st.get("timber", 0.0),
                        weather=EV.weather_here(here), snow=EV.snow_lying_here(here), mended=mended,
                        live=live, live_n=len(live), made=made, camp=b["structure"] == "camp",
                        was_cold=EV.cold_here(here, here.day - 1 if here.day else 0),
                        fire_place=any(b["fittings"].get(f) for f in ("hearth", "fire ring")),
                        fits=[FITTINGS[f]["label"] for f in b["fittings"] if f in FITTINGS and f not in ("beds",)])
    from cybertron2.engine.data import ITEMS
    x.food_left = sum(q * ITEMS[i]["food"] for i, q in st.items() if i in ITEMS)
    x.firewood = st.get("firewood", 0.0)
    x.fuel = sum(q * float(ITEMS[i].get("heat", 0.0)) for i, q in st.items() if i in ITEMS)
    x.worked_on = any(e.get("kind") == "build" and f"building:{bid}" in (e.get("about") or []) for e in here.events())
    x.new = not b.get("unfinished") and b.get("built_day") is not None and here.day - int(b["built_day"]) <= 3
    x.crowded = len(live) > int(b["fittings"].get("beds") or 0) > 0
    x.half_cold = x.was_cold and b.get("fire") and float(b.get("warm", 1.0)) < 0.9 and not x.camp
    x.ring_only = bool(b["fittings"].get("fire ring")) and not b["fittings"].get("hearth") and not x.camp
    stages = [w_.s["people"][n]["stage"] for w_ in (here._w,) for n in live]
    x.babies, x.children = "infant" in stages, "child" in stages
    makers = {}
    for e in here.events():
        if e.get("kind") == "make" and f"building:{bid}" in (e.get("about") or []) and e.get("actor"):
            makers.setdefault(e.get("tech"), [])
            if e["actor"] not in makers[e.get("tech")]:
                makers[e.get("tech")].append(e["actor"])
    x.makers = {k: " and ".join(v) for k, v in makers.items()}
    x.makers_any = lambda techs: " and ".join(dict.fromkeys(n for t in sorted(techs) for n in makers.get(t, [])))
    x.rotting = [i for i, q in st.items() if ITEMS.get(i, {}).get("rot") and q > 0.2]
    sp = b.get("spoilt") or {}
    x.going_off = " and ".join(i for i in (sp.get("items") or {}) if i in st and st.get(i, 0.0) > 0.05) \
        if sp.get("day") is not None and here.day - int(sp["day"]) == 0 else ""
    x.smoking, x.smoke_out = PROC.smoke_last_night(here, bid)                  # what hung in its smoke last night, lit or dead
    x.salt_n = sum(1 for e in here.events() if e.get("kind") == "make" and f"building:{bid}" in (e.get("about") or [])
                   and any(FITTINGS.get(f, {}).get("spring") for f in ((TECHNIQUES.get(e.get("tech")) or {}).get("at") or {}).get("fittings") or []))
    x.salt_age = here.day - int(b["boiled"]) if b.get("boiled") is not None else None
    x.tier = b.get("tier") or "plain"
    mon = b.get("monument")
    x.look = {"carved post": "post", "standing stone": "stone_m", "cairn": "cairn"}.get(mon, b["structure"] if b["structure"] in
                                                                                          ("wattle", "timber", "stone") else "timber")
    return x


def building_signs(here, emit, add) -> None:
    """Each building here (BUILDING, by signs.facts' emitter, table "building"): one still going up is only half built."""
    for bid, b in here.buildings().items():
        live = [x for x in here.people() if bid in here.homes_here(x)]
        if b.get("unfinished"):
            add([f"building:{bid}"], f"{b['name']} is half built", 0.3, ["building"],
                spot={"node": here.node, "parcel": b["parcel"], "own": 0.8, "inside": [], "everyone": False})
            continue
        x = building_context(here, bid)
        emit(BUILDING, x, [f"building:{bid}"], parcel=b["parcel"], inside=live, concerns=x.live, table="building")
