"""What the road shows (roads' own sign rows and contexts, moved from engine/signs.py: DA-24, the roads carve): the road underfoot
(ROAD), tracks left on it (TRACE), a party seen far off (TRAVELLER), a meeting that passes (PASSING), a grand building ahead from the
last stretch in (GRAND_AHEAD), and a party on the last stretch seen from the village (road_coming). Rolled by the engine's signs
(BN.roll, signs.bundle); roads.py rolls them each night on the road.
"""
from __future__ import annotations

from types import SimpleNamespace

from cybertron2.engine.features.weather import api as EV
from cybertron2.engine.data import ITEMS, LANDMARKS, WEATHER
from cybertron2.engine.features.herding import api as HG
from cybertron2.engine.features.roads import api as RD
from cybertron2.engine.bundles import age_words, folk, since, spot_rows
from cybertron2.engine.features.weather.api import event_context
from cybertron2.engine.amounts import num_word


# A grand building seen from the road's last stretch coming in (D2-171): sight, plain from far off (own 3: clear day certain, fog
# about 0.6 on open ground, less in woodland); read by the road's rule (terrain and weather visibility, the eye).
GRAND_AHEAD = [
    dict(when=lambda x: True, sense="sight", own=3.0, tags=["building", "travel"],
         text=lambda x: f"far ahead, above everything at {x.place}: {x.what}, {x.nm}"),
]


# The road: the day's weather on it, its terrain, its landmarks by their state, and one's own load. Each night's lines are kept as
# "On the way" (up to five on arrival), so the scenery rows are kept to a line or two a night.
ROAD = [
    # the day's weather on the road
    dict(when=lambda x: x.weather in ("rain", "heavy rain"), sense="sight", p=0.6, tags=["season"], text=lambda x: x.weather_words),
    dict(when=lambda x: x.weather in ("rain", "heavy rain") and x.terrain == "woodland", sense="sound", p=0.5, tags=["season"],
         text=lambda x: "rain dripping through the trees all day"),
    dict(when=lambda x: x.weather in ("rain", "heavy rain") and x.terrain in ("plain", "farmland", "marsh", "river valley"), sense="touch",
         p=0.5, tags=["season", "travel"], text=lambda x: "the road was mud under the rain, heavy on the feet"),
    dict(when=lambda x: x.weather == "heavy rain" and x.terrain in ("hills", "mountain"), sense="sight", p=0.5, tags=["season", "travel"],
         text=lambda x: "water ran down the road through the hills like a stream"),
    dict(when=lambda x: x.weather == "fog", sense="sight", p=0.7, tags=["season", "travel"],
         text=lambda x: "fog all day: you could see barely a stone's throw ahead"),
    dict(when=lambda x: x.weather == "gale" and x.terrain != "woodland", sense="touch", p=0.7, tags=["season", "travel"],
         text=lambda x: "a gale on the open road, hard to walk against"),
    dict(when=lambda x: x.weather == "gale" and x.terrain == "woodland", sense="sound", p=0.7, tags=["season", "travel", "danger"],
         text=lambda x: "a gale in the wood, branches cracking and coming down about the road"),
    dict(when=lambda x: x.weather == "snow", sense="sight", p=0.7, tags=["season", "travel"],
         text=lambda x: "snow falling all day, the road lost under it in places"),
    dict(when=lambda x: x.snow and x.weather != "snow", sense="sight", p=0.5, tags=["season", "travel"],
         text=lambda x: "snow lay along the road"),
    dict(when=lambda x: x.weather == "clear" and x.cold and not x.snow, sense="touch", p=0.25, tags=["season"],
         text=lambda x: "a clear, hard frost: the road rang underfoot"),
    dict(when=lambda x: x.weather == "clear" and x.season == "summer" and not x.cold, sense="touch", p=0.15, tags=["season"],
         text=lambda x: "a hot day on the road, dust underfoot"),
    # the terrain
    dict(when=lambda x: x.terrain == "woodland", sense="sight", p=0.15, tags=["travel"],
         text=lambda x: "the road ran under trees all day, little to see either side"),
    dict(when=lambda x: x.terrain == "marsh", sense="sight", p=0.15, tags=["travel"],
         text=lambda x: "the road wound through marsh, reeds and standing water on either side"),
    dict(when=lambda x: x.terrain == "hills", sense="sight", p=0.15, tags=["travel"], text=lambda x: "the road climbed and dropped through the hills"),
    dict(when=lambda x: x.terrain == "mountain", sense="touch", p=0.15, tags=["travel"], text=lambda x: "a hard climb, the road steep and stony"),
    dict(when=lambda x: x.terrain in ("mountain", "hills") and x.cold, sense="touch", p=0.25, tags=["travel", "season"],
         text=lambda x: "a bitter wind off the heights"),
    dict(when=lambda x: x.terrain == "river valley", sense="sight", p=0.15, tags=["travel"], text=lambda x: "the road kept by the river all day"),
    dict(when=lambda x: x.terrain == "farmland" and not x.snow, sense="sight", p=0.15, tags=["travel", "farming"],
         text=lambda x: "fields and hedges either side of the road"),
    dict(when=lambda x: x.terrain in ("farmland", "plain") and x.snow, sense="sight", p=0.15, tags=["travel"],
         text=lambda x: "the land either side lay white under snow"),
    dict(when=lambda x: x.terrain == "plain" and x.weather == "clear", sense="sight", p=0.15, tags=["travel"],
         text=lambda x: "open country, the road plain to see far ahead"),
    # one's own load
    dict(when=lambda x: x.cart and x.terrain in ("hills", "mountain"), sense="touch", p=0.25, tags=["travel"],
         text=lambda x: "hard work pushing the handcart up the hills"),
    dict(when=lambda x: x.cart and x.weather in ("rain", "heavy rain") and x.terrain not in ("hills", "mountain"), sense="touch", p=0.25,
         tags=["travel"], text=lambda x: "the handcart's wheels clogged with mud"),
    # a ford
    dict(when=lambda x: "ford" in x.lm and not x.state.get("ford"), sense="sight", p=1.0, tags=["travel"], text=lambda x: "you passed a ford"),
    dict(when=lambda x: "ford" in x.lm and not x.state.get("ford") and x.cold, sense="sight", p=0.4, tags=["travel", "season"],
         text=lambda x: "ice at the edges of the ford, the water black and cold"),
    dict(when=lambda x: "ford" in x.lm and not x.state.get("ford") and x.spell == "dry", sense="sight", p=0.4, tags=["travel"],
         text=lambda x: "the ford was low, the stones dry across it"),
    dict(when=lambda x: x.state.get("ford") == "high", sense="sound", p=0.8, tags=["travel", "danger"],
         text=lambda x: "the river at the ford ran brown and loud, over the stepping stones"),
    # a bridge
    dict(when=lambda x: "bridge" in x.lm and not x.state.get("bridge"), sense="sight", p=1.0, tags=["travel"],
         text=lambda x: "you crossed a bridge"),
    dict(when=lambda x: "bridge" in x.lm and not x.state.get("bridge") and x.since_heavy is not None and x.since_heavy < 2, sense="sound",
         p=0.5, tags=["travel"], text=lambda x: "the river ran high and loud under the bridge"),
    dict(when=lambda x: x.state.get("bridge") == "down", sense="sight", p=0.8, tags=["travel", "danger"],
         text=lambda x: "the bridge was down, its timbers in the river"),
    # a pass
    dict(when=lambda x: "pass" in x.lm and not x.state.get("pass"), sense="sight", p=1.0, tags=["travel"], text=lambda x: "you went over a pass"),
    dict(when=lambda x: "pass" in x.lm and not x.state.get("pass") and x.cold, sense="touch", p=0.5, tags=["travel", "season"],
         text=lambda x: "the wind on the pass cut to the bone"),
    dict(when=lambda x: "pass" in x.lm and not x.state.get("pass") and x.weather == "clear" and not x.cold, sense="sight", p=0.4,
         tags=["travel"], text=lambda x: "from the top of the pass you could see far down both sides"),
    dict(when=lambda x: x.state.get("pass") == "snowed", sense="sight", p=0.8, tags=["travel", "danger"],
         text=lambda x: "drifts deep across the pass, the track buried"),
    # a narrows: a tracker sees what it is good for
    dict(when=lambda x: "narrows" in x.lm, sense="sight", p=1.0, tags=["travel"], text=lambda x: "the road ran through a narrows"),
    dict(when=lambda x: "narrows" in x.lm, sense="sight", p=0.5, lay="hunt", tags=["travel"],
         text=lambda x: "at the narrows the road runs between steep sides, where it can be watched from above"),
    dict(when=lambda x: "narrows" in x.lm, sense="sight", p=0.8, knows="hunt", tags=["travel", "danger"],
         text=lambda x: "the narrows is a place to be caught in: a few above could stop a party there"),
    dict(when=lambda x: "narrows" in x.lm and x.weather == "fog", sense="sight", p=0.4, tags=["travel"],
         text=lambda x: "fog filled the narrows"),
    # a spring
    dict(when=lambda x: "spring" in x.lm, sense="sight", p=0.9, tags=["travel"], text=lambda x: "you drank at a spring by the road"),
    dict(when=lambda x: "spring" in x.lm and x.cold, sense="touch", p=0.4, tags=["travel", "season"],
         text=lambda x: "the spring by the road was rimmed with ice"),
    # good places out of their season (in season, roads._landmark says what one ate there); a forager knows when they give
    dict(when=lambda x: "fruit trees" in x.lm and x.season in ("winter", "spring"), sense="sight", p=0.5, lay="forage", tags=["travel", "food"],
         text=lambda x: "wild fruit trees by the road, bare now"),
    dict(when=lambda x: "fruit trees" in x.lm and x.season == "summer", sense="sight", p=0.5, lay="forage", tags=["travel", "food"],
         text=lambda x: "wild fruit trees by the road, the fruit still small and green"),
    dict(when=lambda x: "fruit trees" in x.lm and x.season != "autumn", sense="sight", p=0.8, knows="forage", tags=["travel", "food"],
         text=lambda x: "wild fruit trees by the road: there will be fruit to gather there in autumn"),
    dict(when=lambda x: "meadow" in x.lm and x.season in ("winter", "spring"), sense="sight", p=0.5, lay="forage", tags=["travel", "food"],
         text=lambda x: "a meadow by the road, " + ("the grass short and brown" if x.season == "winter" else "just greening")),
    dict(when=lambda x: "meadow" in x.lm and x.season in ("winter", "spring"), sense="sight", p=0.8, knows="forage", tags=["travel", "food"],
         text=lambda x: "a meadow by the road that will be good gathering in summer and autumn"),
    dict(when=lambda x: "hollow" in x.lm and (x.cold or x.weather in ("gale", "rain", "heavy rain", "snow")), sense="touch", p=0.5,
         tags=["travel", "shelter"], text=lambda x: "a sheltered hollow by the road, out of the wind and the wet"),
]

# Traces others left on the road (D2-88). Anyone reads the way they go and roughly how old they are; one who hunts reads how many,
# and how long ago, from the edges of a print or the warmth of ashes.
TRACE = [
    # a fight on the road (signs pass, 17 Nov; as the FIGHT bundle): the scuffed ground, read by a hunter for who and which way;
    # in snow, the blood. That day and the next.
    dict(when=lambda x: x.kind == "fight" and x.age <= 1 and not x.snow, sense="sight", p=1.0, tags=["travel", "danger"],
         text=lambda x: "the ground by the road trampled and scuffed, dark spots of blood on it"),
    dict(when=lambda x: x.kind == "fight" and x.age <= 1, sense="sight", p=1.0, knows="hunt", tags=["travel", "danger"],
         text=lambda x: f"{folk(x.n)} fought here, a day or two since: one went on toward {x.toward}, one back"),
    dict(when=lambda x: x.kind == "fight" and x.age <= 1 and x.snow, sense="sight", p=1.0, tags=["travel", "danger"],
         text=lambda x: "blood trodden into the snow by the road"),
    # tracks
    dict(when=lambda x: x.kind == "tracks" and not x.snow and not x.heavy and x.terrain != "marsh", sense="sight", p=1.0, tags=["travel"],
         text=lambda x: f"{x.many} tracks going toward {x.toward}, {x.when}"),
    dict(when=lambda x: x.kind == "tracks" and not x.snow and not x.heavy and x.terrain == "marsh", sense="sight", p=1.0, tags=["travel"],
         text=lambda x: f"{x.many} tracks sunk deep in the mud, going toward {x.toward}, {x.when}"),   # the marsh holds them
    dict(when=lambda x: x.kind == "tracks" and x.snow and not x.snowed_over, sense="sight", p=1.0, tags=["travel"],
         text=lambda x: f"{x.many} tracks plain in the snow, going toward {x.toward}, {x.when}"),
    dict(when=lambda x: x.kind == "tracks" and x.snowed_over, sense="sight", p=0.6, tags=["travel"],
         text=lambda x: f"a line of dents in the new snow going toward {x.toward}: tracks, snowed over"),
    dict(when=lambda x: x.kind == "tracks" and x.heavy and not x.snow, sense="sight", p=0.6, tags=["travel"],
         text=lambda x: f"tracks going toward {x.toward}, half washed out by the rain"),
    dict(when=lambda x: x.kind == "tracks" and not x.snowed_over, sense="sight", p=1.0, knows="hunt", tags=["travel"],
         text=lambda x: f"the tracks of {folk(x.n)} going toward {x.toward}, " + ("made yesterday, the edges still sharp" if x.age <= 1 and not x.rained else x.when)),
    dict(when=lambda x: x.kind == "tracks" and x.rained and not x.heavy and not x.snow and x.n >= 2, sense="sight", p=0.5, lay="hunt",
         tags=["travel"], text=lambda x: "trampled mud on the road, as if several had passed"),
    dict(when=lambda x: x.kind == "tracks" and x.terrain == "woodland" and not x.snow, sense="sight", p=0.3, tags=["travel"],
         text=lambda x: f"broken twigs and trodden leaves along the road toward {x.toward}"),
    # cart ruts: they last a season; one who hunts can tell their age
    dict(when=lambda x: x.kind == "ruts" and x.age <= 3 and not x.snowed_over, sense="sight", p=1.0, tags=["travel"],
         text=lambda x: f"cart ruts going toward {x.toward}, {x.when}"),
    dict(when=lambda x: x.kind == "ruts" and x.age > 3 and not x.snowed_over, sense="sight", p=1.0, lay="hunt", tags=["travel"],
         text=lambda x: (f"cart ruts going toward {x.toward}, some days old" if x.age <= 10
                         else "old cart ruts in the road" + (", grassed at the edges" if x.season in ("spring", "summer") else ""))),
    dict(when=lambda x: x.kind == "ruts" and x.age > 3 and not x.snowed_over, sense="sight", p=1.0, knows="hunt", tags=["travel"],
         text=lambda x: f"cart ruts going toward {x.toward}, {x.when}"),
    dict(when=lambda x: x.kind == "ruts" and x.snow, sense="sight", p=0.5, tags=["travel"],
         text=lambda x: "cart ruts showing as long lines under the snow"),
    dict(when=lambda x: x.kind == "ruts" and x.wet, sense="sight", p=0.5, tags=["travel"],
         text=lambda x: f"cart ruts going toward {x.toward}, full of rainwater"),
    # a fire's ashes
    dict(when=lambda x: x.kind == "ashes" and x.age < 3 and not x.rained and not x.snowed_over, sense="sight", p=1.0, tags=["travel"],
         text=lambda x: f"the ashes of a fire by the road, {x.when}"),
    dict(when=lambda x: x.kind == "ashes" and x.age >= 3 and not x.rained and not x.snowed_over, sense="sight", p=1.0, tags=["travel"],
         text=lambda x: "the cold ashes of a fire by the road"),
    dict(when=lambda x: x.kind == "ashes" and x.rained and not x.snowed_over, sense="sight", p=1.0, tags=["travel"],
         text=lambda x: "the ashes of a fire by the road, beaten to a grey paste by the rain"),
    dict(when=lambda x: x.kind == "ashes" and x.snowed_over, sense="sight", p=0.6, tags=["travel"],
         text=lambda x: "a ring of fire-stones under the snow by the road"),
    dict(when=lambda x: x.kind == "ashes" and x.age <= 1 and not x.rained, sense="touch", p=0.8, knows="hunt", tags=["travel"],
         text=lambda x: "the ashes by the road are still a little warm underneath: the fire was lit last night"),
    dict(when=lambda x: x.kind == "ashes" and x.n > 2 and not x.snowed_over, sense="sight", p=0.8, knows="hunt", tags=["travel"],
         text=lambda x: f"a big fire by the road, the ground flattened round it where a party slept, {x.when}"),
    dict(when=lambda x: x.kind == "ashes" and x.n <= 2 and not x.snowed_over, sense="sight", p=0.8, knows="hunt", tags=["travel"],
         text=lambda x: f"a small fire by the road, room round it for one or two to sleep, {x.when}"),
]

# Travellers seen far off on the same stretch, coming the other way (roads._notices: n, cart, armed, toward, weather).
TRAVELLER = [
    dict(when=lambda x: x.n == 1 and x.weather != "fog", sense="sight", p=1.0, tags=["travel"],
         text=lambda x: f"a lone traveller far off on the road, going toward {x.toward}" + (" with a cart" if x.cart else "")),
    dict(when=lambda x: x.n > 1 and x.weather != "fog", sense="sight", p=1.0, tags=["travel"],
         text=lambda x: f"{num_word(x.n)} travellers far off on the road, going toward {x.toward}" + (" with a cart" if x.cart else "")),
    dict(when=lambda x: x.cart, sense="sound", p=0.3, tags=["travel"],
         text=lambda x: "a cart's creak somewhere along the road"),
    dict(when=lambda x: x.weather == "fog", sense="sound", p=0.5, tags=["travel"],
         text=lambda x: "voices on the road somewhere in the fog, and footsteps going by"),
    dict(when=lambda x: x.armed and x.weather != "fog", sense="sight", p=0.5, tags=["travel", "danger"],
         text=lambda x: "one of the travellers far off carries a club or a spear"),
    dict(when=lambda x: x.n >= 4 and x.weather != "fog", sense="sight", p=0.6, tags=["travel", "danger"],
         text=lambda x: "a big party on the road, strung out in a line"),
    dict(when=lambda x: x.weather in ("rain", "heavy rain"), sense="sight", p=0.4, tags=["travel"],
         text=lambda x: "figures far off on the road, hunched against the rain"),
    dict(when=lambda x: x.weather == "snow", sense="sight", p=0.5, tags=["travel"],
         text=lambda x: "dark figures far off against the snow"),
    dict(when=lambda x: x.ox and x.weather != "fog", sense="sight", p=0.6, tags=["travel", "animals"],
         text=lambda x: "an ox among the travellers far off, loaded with packs"),
    dict(when=lambda x: x.baby and x.weather != "fog", sense="sight", p=0.3, tags=["travel", "family"],
         text=lambda x: "one of the travellers far off carries a baby"),
]


def road_coming(here, add) -> None:
    """A party on a road's last stretch toward this village, seen far off (signs pass, 17 Nov): by day and not in rain or snow, the
    rule lowering sight in fog and the dark. Where it is seen from, the village's built parcel, is a presentation choice: the engine
    does not place a road's end within the village; the built ground is where people stand and look out (deterministic: the first
    built parcel)."""
    w = here._w
    if EV.wet_here(here) or EV.weather_here(here) in ("snow", "heavy rain"):
        return
    built = next((pid for pid, p in sorted(here.parcels().items()) if p["cover"] == "built"), None)
    if built is None:
        return
    parties = {}
    for n in w.living():
        t = w.s["people"][n].get("transit")
        if not t or t.get("to") != here.node or t.get("road") not in w.s["roads"]:
            continue
        if RD.stretch_of(w, t) < int(w.s["roads"][t["road"]]["days"]):
            continue                                                           # not yet on the last stretch in
        parties.setdefault((t["road"], int(t["arrive"])), []).append(n)
    for (rid, _), members in sorted(parties.items()):
        r = w.s["roads"][rid]
        frm = r["a"] if r["b"] == here.node else r["b"]
        nm = here.place_name(frm) if frm in w.s["nodes"] else "the road"
        armed = any(w.weapon(m) for m in members)
        text = f"figures on the road from {nm}, still far off, coming this way" + ("; one of them carries a club or a spear" if armed else "")
        x = event_context(here, here.parcels()[built]["name"], here.day)
        spot_rows(here, [dict(when=lambda x: True, own=0.8, sense="sight", tags=["travel"], text=lambda x, t=text: t)],
                  x, [f"parcel:{built}"], here.node, built, add, name=f"coming{rid}", only=[p for p in here.people() if p not in members])


def road_context(w, name, t, pos):
    st = RD.stretch(w, t["road"], pos)
    lm = [l["kind"] for l in st["landmarks"]]
    state = {l["kind"]: RD.challenge(w, t["road"], pos, l) for l in st["landmarks"]}
    at = t["road"]                                                             # the road's own weather (D4-111)
    wx = EV.weather(w, at)
    return SimpleNamespace(name=name, terrain=st["terrain"] or "plain", lm=lm, state=state, weather=wx, weather_words=WEATHER[wx]["words"],
                           snow=EV.snow_lying(w, at), season=w.calendar()["season"], cold=EV.cold(w, at), day=w.d, toward=w.s["nodes"][t["to"]]["name"],
                           first_night=w.d == t["left"], cart=w.goods(w.hands(name)).get("handcart", 0) >= 1,
                           spell=EV.spell(w), since_heavy=EV.since_heavy_rain(w, at))


def traveller_context(w, others, o, pos):
    """A party seen far off on one's stretch (roads._notices): how many, a cart, arms, beasts' loads, where bound, and the land."""
    st = RD.stretch(w, o["road"], pos)
    load = sum(q * ITEMS[i]["weight"] for m in others for i, q in w.goods(w.hands(m)).items() if q > 1e-9)
    return SimpleNamespace(n=len(others), cart=any(w.goods(w.hands(m)).get("handcart", 0) >= 1 for m in others),
                           armed=any(w.weapon(m) for m in others), toward=w.s["nodes"][o["to"]]["name"], weather=EV.weather(w, o["road"]),
                           terrain=st["terrain"] or "plain", snow=EV.snow_lying(w, o["road"]), laden=load >= 8 * len(others), season=w.calendar()["season"],
                           ox=any(HG.pack_oxen(w, m) for m in others),   # a living pack ox led (D2-136)
                           baby=any(w.s["people"][m]["stage"] == "infant" for m in others))


def trace_context(w, x):
    age = w.d - x["day"]
    many = "a party's" if x["n"] > 2 else "a traveller's" if x["n"] == 1 else "two travellers'"
    try:
        terrain = RD.stretch(w, x["road"], x["pos"])["terrain"] or "plain"
    except (KeyError, IndexError):
        terrain = "plain"
    after = int(x["day"]) + 1                                                  # the weather since it was left
    at = x["road"]                                                             # on its road (D4-111)
    return SimpleNamespace(kind=x["kind"], age=age, n=x["n"], toward=x["toward"], many=many, snow=EV.snow_lying(w, at), weather=EV.weather(w, at),
                           when=age_words(age), terrain=terrain, season=w.calendar()["season"], wet=EV.wet(w, at),
                           rained=since(w, after, lambda d: EV.weather(w, at, d) in ("rain", "heavy rain")),
                           heavy=since(w, after, lambda d: EV.weather(w, at, d) == "heavy rain"),
                           snowed_over=since(w, after, lambda d: EV.weather(w, at, d) == "snow") and EV.snow_lying(w, at))


# ---------------------------------------------------------------------- a meeting that passes (D4-51): one side chose not to stop
PASSING = [
    # we went by
    dict(when=lambda x: x.we_passed and not x.fog, sense="sight", p=1.0, tags=["travel"],
         text=lambda x: f"you passed {x.names} at {x.where}, going the other way, and did not stop"),
    dict(when=lambda x: x.we_passed and not x.fog and not x.they_passed, sense="sound", p=0.5, tags=["travel"],
         text=lambda x: f"{x.names} called a greeting at {x.where}; you kept walking"),
    dict(when=lambda x: x.we_passed and x.armed, sense="sight", p=0.6, tags=["travel", "danger"],
         text=lambda x: f"{x.names} watched you go by at {x.where}, with weapons to hand"),
    dict(when=lambda x: x.we_passed and x.cart, sense="sound", p=0.5, tags=["travel"],
         text=lambda x: f"you stood aside at {x.where} to let {x.names} and their cart go by, then went on"),
    dict(when=lambda x: x.we_passed and x.fog, sense="sight", p=1.0, tags=["travel"],
         text=lambda x: f"shapes in the fog at {x.where}: {x.n_words} going the other way; you kept on"),
    # they went by
    dict(when=lambda x: x.they_passed and not x.we_passed and not x.fog, sense="sight", p=1.0, tags=["travel"],
         text=lambda x: f"{x.names} passed you at {x.where} without stopping"),
    dict(when=lambda x: x.they_passed and not x.we_passed and not x.fog, sense="sight", p=0.5, tags=["travel"],
         text=lambda x: f"{x.names} kept to the far side of the road at {x.where} and would not be drawn into talk"),
    dict(when=lambda x: x.they_passed and not x.we_passed, sense="sound", p=0.4, tags=["travel"],
         text=lambda x: f"you called out to {x.names} at {x.where}, but they did not stop"),
    dict(when=lambda x: x.they_passed and not x.we_passed and x.laden, sense="sight", p=0.5, tags=["travel"],
         text=lambda x: f"{x.names} went by at {x.where} bent under heavy loads"),
    dict(when=lambda x: x.they_passed and not x.we_passed and x.fog, sense="sound", p=1.0, tags=["travel"],
         text=lambda x: f"footsteps went past you in the fog at {x.where}; whoever it was did not stop"),
]


def passing_context(w, party, other, m, we_passed, they_passed):
    st = RD.stretch(w, m["road"], m["pos"])
    where = LANDMARKS[st["landmarks"][0]["kind"]]["words"] if st["landmarks"] else f"the {st['terrain'] or 'road'}"
    load = sum(q * ITEMS[i]["weight"] for n in other for i, q in w.goods(w.hands(n)).items() if q > 1e-9)
    names = ", ".join(other) if len(other) <= 3 else f"{len(other)} travellers"
    return SimpleNamespace(names=names, n=len(other), n_words=f"{len(other)} traveller{'s' if len(other) > 1 else ''}", where=where,
                           we_passed=we_passed, they_passed=they_passed, fog=EV.weather(w, m["road"]) == "fog",
                           armed=any(w.weapon(n) for n in other), cart=any(w.goods(w.hands(n)).get("handcart", 0) >= 1 for n in other),
                           laden=load >= 8 * len(other), weather=EV.weather(w, m["road"]), terrain=st["terrain"] or "plain")
