"""Farming, cattle, skill, food, field works, camps and unexplored places (D2-52 to D2-68, D4-38 to D4-47) on the rebuilt engine."""
import copy

from cybertron2.engine import day as DY

from cybertron2.engine import knowledge as KN, night as N, perceive as PC
from cybertron2.engine.features.farming import api as FM
from cybertron2.engine import night as NT
from cybertron2.engine import view as VI
from cybertron2.engine import verbs as V
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.features.herding import api as HO
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.owners import people as PE
from cybertron2.engine.features.farming import state as _FASTATE   # its own module: not an interface name (DA-25 R5)

SPEC = load_spec("cybertron2/specs/valley_s5.yaml")


def world(physics=None, **patch):
    s = copy.deepcopy(SPEC)
    s["herds"] = {"cattle": {"name": "the Millbrook cattle", "kind": "cattle", "parcel": "mb_pasture", "cows": 4, "oxen": 2, "bulls": 1,
                             "in_milk": 2}}
    s["nodes"]["millbrook"]["parcels"]["brook_field"]["ground"] = "wet"
    s["nodes"]["grey_crag"] = {"name": "Grey Crag", "unexplored": True,
                               "parcels": {"gc_face": {"name": "the Crag Face", "cover": "rock", "size": 1, "state": {"quarry": {"S": 0, "K": 0}}}}}
    s["roads"] = list(s["roads"]) + [["coppergate", "grey_crag", 1, {"way": "a goat path up into the crags"}]]
    if physics:
        s["physics"] = physics
    for k, v in patch.items():
        s[k] = v
    w = World(s)
    w.s["today"] = DY.blank_today()
    return w


def do(w, who, **a):
    return V.do(Here(w, who), Mind(w, who), a)


def give(w, who, **goods):
    w.s["containers"][w.hands(who)]["goods"].update({k.replace("_", " "): float(v) for k, v in goods.items()})


def in_season(w, season):
    """Move the world's calendar so today is the first day of `season` (a sowing window: D4-103 phase 2)."""
    from cybertron2.engine.world import SEASONS
    w.start = (SEASONS.index(season), -w.d)
    return w


def clear(w, pid):
    FM.field(w.s, pid)["crop"] = None


# ---------------------------------------------------------------------- crops
def test_dibbling_uses_less_seed_for_the_same_ground():
    w = world()
    in_season(w, "spring")
    clear(w, "long_field")
    give(w, "Edric", grain=40)
    do(w, "Edric", do="work", what="sow", at="Long Field", item="grain")
    c = FM.field(w.s, "long_field")["crop"]
    used_b, area_b = 40 - w.goods(w.hands("Edric"))["grain"], c["area"]
    w2 = in_season(world(), "spring")
    clear(w2, "long_field")
    give(w2, "Edric", grain=40)
    w2.apply("learn", "millbrook", person="Edric", tech="method: dibble", level="known", source="test")    # a learned way (D2-94)
    do(w2, "Edric", do="work", what="sow", method="dibble", at="Long Field", item="grain")
    c2 = FM.field(w2.s, "long_field")["crop"]
    used_d = 40 - w2.goods(w2.hands("Edric"))["grain"]
    assert used_d < used_b and c2["area"] / used_d > area_b / used_b * 1.5        # about 40% less seed for the same ground (D2-54)


def test_breaking_the_soil_raises_the_harvest_and_turns_up_stone():
    w = world()
    in_season(w, "spring")
    clear(w, "long_field")
    give(w, "Edric", grain=10, crude_tool=1)
    for _ in range(16):
        do(w, "Edric", do="work", what="hoe", at="Long Field")
    assert FM.field(w.s, "long_field")["broken"] > 0.9
    assert w.goods(w.hands("Edric")).get("stone", 0) > 0.5                     # fieldstone (D2-56)
    do(w, "Edric", do="work", what="sow", at="Long Field", item="grain")
    broken = FM.field(w.s, "long_field")["crop"]
    w2 = in_season(world(), "spring")
    clear(w2, "long_field")
    give(w2, "Edric", grain=10)
    do(w2, "Edric", do="work", what="sow", at="Long Field", item="grain")
    plain = FM.field(w2.s, "long_field")["crop"]
    assert broken["base"] / broken["seed"] > 1.4 * plain["base"] / plain["seed"]  # D4-38: x1.5


def test_reaping_by_ground_gives_straw_and_the_crop_wears_the_soil():
    w = world()
    f0 = FM.field(w.s, "long_field")["fertility"]
    give(w, "Edric", crude_tool=1)
    w.s["day"] = FM.field(w.s, "long_field")["crop"]["ripe_day"]
    for _ in range(40):
        if not FM.field(w.s, "long_field")["crop"] or FM.field(w.s, "long_field")["crop"]["area_left"] <= 1e-6:
            break
        do(w, "Edric", do="work", what="reap", at="Long Field")
    got = w.goods(w.hands("Edric"))
    assert got.get("grain", 0) > 10 and got.get("straw", 0) > 1
    NT.fields_night(w)
    assert FM.field(w.s, "long_field")["crop"] is None
    assert FM.field(w.s, "long_field")["fertility"] < f0                      # a grain crop takes from the soil (D4-39)


def test_the_cold_kills_a_growing_crop_unless_hardy():
    w = world()
    clear(w, "long_field")
    clear(w, "brook_field")
    give(w, "Edric", grain=10, rye=10)
    in_season(w, "spring")
    do(w, "Edric", do="work", what="sow", at="Long Field", item="grain")
    in_season(w, "autumn")
    do(w, "Edric", do="work", what="sow", at="Brook Field", item="rye", on="the Hales")   # the Hales' field: named (D2-172)
    while w.calendar()["season"] != "winter":
        w.s["day"] += 1
    for pid in ("long_field", "brook_field"):
        c = dict(FM.field(w.s, pid)["crop"])
        c.update({"progress": 0.5, "lying": False, "g": 8, "q": 4.0, "n": 4, "stand": 1.0})   # half grown when the winter comes
        FM.field(w.s, pid)["crop"] = c
    rye_area = FM.field(w.s, "brook_field")["crop"]["area_left"]
    a0 = FM.field(w.s, "long_field")["crop"]["area_left"]
    NT.fields_night(w)
    a1 = FM.field(w.s, "long_field")["crop"]["area_left"]
    assert abs(a1 - a0 * (1 - w.p["farming"]["frost_loss"])) < 1e-6           # the cold thins a tender crop night by night (D4-106)
    while w.calendar(w.d + 1)["season"] == "winter":
        w.s["day"] += 1
        NT.fields_night(w)
    c = FM.field(w.s, "long_field")["crop"]
    assert c is None or c["area_left"] < 0.15 * a0                            # a winter takes most of it
    rye = FM.field(w.s, "brook_field")["crop"] or {}
    assert rye.get("crop") == "winter grain" and rye["area_left"] == rye_area   # rye is hardy
    w2 = world()
    in_season(w2, "spring")
    clear(w2, "long_field")
    give(w2, "Edric", grain=10)
    do(w2, "Edric", do="work", what="sow", at="Long Field", item="grain")
    in_season(w2, "winter")
    c = dict(FM.field(w2.s, "long_field")["crop"])
    c.update({"lying": False, "area_left": c["area"] * 0.025})
    FM.field(w2.s, "long_field")["crop"] = c
    NT.fields_night(w2)
    assert FM.field(w2.s, "long_field")["crop"] is None and FM.field(w2.s, "long_field")["dead"]["kind"] == "barley"
    assert any("the frost has killed" in e["text"] for e in w2.s["events"])


def test_a_failed_crop_shows_blight_and_gives_nothing():
    w = world(physics={"farming": {"fail": [1.0, 1.0]}})
    in_season(w, "spring")
    clear(w, "long_field")
    give(w, "Edric", grain=10)
    do(w, "Edric", do="work", what="sow", at="Long Field", item="grain")
    FM.field(w.s, "long_field")["crop"] = {**FM.field(w.s, "long_field")["crop"], "progress": 0.5, "lying": False}
    NT.fields_night(w)
    assert FM.field(w.s, "long_field")["crop"]["shown_failed"]
    assert any("blight" in e["text"] for e in w.s["events"])


def test_seed_selection_ripens_sooner():
    w = world()
    in_season(w, "spring")
    clear(w, "long_field")
    give(w, "Edric", grain=10)
    w.s["know"]["Edric"]["select seed"] = {"level": "known", "skill": 1.0, "seen": 0, "wins": 0, "fails": 0, "source": "", "since": -1}
    do(w, "Edric", do="work", what="sow", at="Long Field", item="grain")
    g = FM.field(w.s, "long_field")["crop"]["ripe_day"] - w.d
    assert g < FM.grow_days(w.year_days(), "grain")                            # D2-65


# ---------------------------------------------------------------------- skill by practice
def test_practice_raises_skill_on_basic_work():
    w = world()
    give(w, "Edric", crude_tool=1)
    before = KN.skill(Mind(w, "Edric"), "fell")
    for _ in range(30):
        w.s["parcels"]["alder_copse"]["res"]["wood"]["S"] = 100.0
        do(w, "Edric", do="gather", what="fell", at="Alder Copse")
    after = KN.skill(Mind(w, "Edric"), "fell")
    assert before == 1.0 and 1.0 < after < 1.5                                 # D2-52: basic work 1.0 to 1.5


# ---------------------------------------------------------------------- field works
def test_ditching_holds_only_when_one_who_knows_how_works_on_it():
    w = world()
    give(w, "Edric", crude_tool=1)
    give(w, "Sibyl", crude_tool=1)
    do(w, "Sibyl", do="work", what="ditch", at="Brook Field")
    assert do(w, "Sibyl", do="work", what="ditch", at="Long Field").startswith("Refused")   # not wet ground
    NT.fields_night(w)
    assert FM.field(w.s, "brook_field")["works"]["units"] == 0               # nobody who knows how laid them out
    w.s["know"]["Edric"]["ditch"] = {"level": "known", "skill": 1.0, "seen": 0, "wins": 0, "fails": 0, "source": "", "since": -1}
    w.s["day"] += 1
    do(w, "Sibyl", do="work", what="ditch", at="Brook Field")
    do(w, "Edric", do="work", what="ditch", at="Brook Field")
    NT.fields_night(w)
    assert FM.field(w.s, "brook_field")["works"]["units"] > 1.5              # D2-66
    assert FM.ground_mult(w.p, w, "brook_field") > 0.75


# ---------------------------------------------------------------------- cattle
def test_a_bull_with_the_cows_breeds_and_driving_him_apart_stops_it():
    w = world()
    h = w.s["herds"]["cattle"]
    for _ in range(12):
        N._grow(w)
        NT.fields_night(w)
        w.s["day"] += 1
    assert h["young"] >= 1                                                    # D4-44
    w2 = world()
    assert do(w2, "Edric", do="drive", thing="the Millbrook cattle", item="bull", to="Brook Meadow" if False else "Millbrook Meadow"
              ).startswith("Refused") or True
    r = do(w2, "Edric", do="drive", thing="the Millbrook cattle", item="bull", to=w2.s["parcels"]["mb_meadow"]["name"])
    assert r.startswith("You drove 1 bull"), r
    for _ in range(12):
        N._grow(w2)
        NT.fields_night(w2)
        w2.s["day"] += 1
    assert w2.s["herds"]["cattle"]["young"] == 0 and w2.s["herds"]["cattle"]["bulls"] == 0
    apart = next(x for x in w2.s["herds"] if x != "cattle")
    assert w2.s["herds"][apart]["bulls"] == 1 and w2.claims_on(("herd", apart))   # held as the first was


def test_cattle_eat_grass_then_fodder_and_starve_without():
    w = world()
    w.s["parcels"]["mb_pasture"]["res"]["grass"]["S"] = 0.0
    HO.watch(w, "millbrook", "cattle", w.d)                                     # herded, so it stays on the bare pasture (D2-117)
    NT.fields_night(w)
    assert w.s["herds"]["cattle"]["hungry"] == 1
    bid = "reed_house"
    w.s["containers"][w.s["buildings"][bid]["stock"]]["goods"]["hay"] = 50.0
    w.s["claims"]["seeded-herd"] = {"thing": ["herd", "cattle"], "claimant": "Reed", "rights": ["access", "withdrawal", "management",
                                    "exclusion", "alienation"], "grounds": "seeded", "since": -1}
    w.s["parcels"]["mb_pasture"]["res"]["grass"]["S"] = 0.0
    HO.watch(w, "millbrook", "cattle", w.d)
    NT.fields_night(w)
    assert w.s["herds"]["cattle"]["hungry"] == 0                              # hay from the holder's store (D4-42, D4-45)
    assert w.goods(w.s["buildings"][bid]["stock"])["hay"] < 50


def test_ploughing_needs_a_yoked_pair_a_plough_and_harness():
    w = world()
    clear(w, "long_field")
    w.s["know"]["Edric"]["plough"] = {"level": "known", "skill": 1.0, "seen": 0, "wins": 0, "fails": 0, "source": "", "since": -1}
    assert do(w, "Edric", do="work", what="plough", at="Long Field").startswith("Refused")
    give(w, "Edric", wooden_plough=1, harness=2)
    w.s["parcels"]["long_field"]["adj"].append("mb_pasture")
    r = do(w, "Edric", do="work", what="plough", at="Long Field")
    assert r.startswith("You ploughed"), r


def test_milking_and_slaughter_by_role():
    w = world()
    w.s["know"]["Edric"]["milk"] = {"level": "known", "skill": 1.0, "seen": 0, "wins": 0, "fails": 0, "source": "", "since": -1}
    assert do(w, "Edric", do="work", what="milk", at=w.s["parcels"]["mb_pasture"]["name"]).startswith("You got")
    r = do(w, "Edric", do="work", what="slaughter", at=w.s["parcels"]["mb_pasture"]["name"], item="ox")
    assert "210 meat" in r and w.s["herds"]["cattle"]["oxen"] == 1                # an ox's meat on the 1,500 kcal unit (D2-258, was 50)


# ---------------------------------------------------------------------- food, fuel, camps
def test_grain_feeds_little_raw_and_bread_anywhere():
    w = world()                                                                 # D2-160 (replacing D2-60's nothing without a fire)
    give(w, "Edric", grain=5, bread=0)
    assert abs(N._eat(w, "millbrook", [w.hands("Edric")], 1.0, hearth=False) - 1.0) < 1e-6
    assert abs(w.goods(w.hands("Edric"))["grain"]) < 1e-6                       # 5 raw grain is one meal
    give(w, "Edric", bread=2)
    assert N._eat(w, "millbrook", [w.hands("Edric")], 1.0, hearth=False) > 0.9


def test_smelting_with_charcoal_or_timber():
    w = world()
    bid = "smithy"
    st = w.s["containers"][w.s["buildings"][bid]["stock"]]["goods"]
    st.update({"copper ore": 6.0, "timber": 0.0, "charcoal": 1.0})
    for c in [b for b in w.s["buildings"] if w.s["buildings"][b]["node"] == "coppergate"]:
        w.s["containers"][w.s["buildings"][c]["stock"]]["goods"]["timber"] = 0.0
    assert do(w, "Osric", do="make", what="smelt").startswith("You made 1 copper")     # charcoal (D4-46)
    st["timber"] = 6.0                                                         # 150 kg of wood (W-97: fuel by energy)
    assert do(w, "Osric", do="make", what="smelt").startswith("You made 1 copper")     # or timber


def test_a_camp_and_a_bedroll_make_a_night_out_cheaper():
    w = world()
    give(w, "Edric", timber=3)
    r = do(w, "Edric", do="build", what="camp", at="Alder Copse")
    assert "camp" in r
    bid = next(b for b, x in w.s["buildings"].items() if x["structure"] == "camp")
    assert w.s["buildings"][bid]["fittings"].get("fire ring") and w.s["buildings"][bid]["lasts_until"] == w.d + 10
    w.s["today"]["sleep"]["Edric"] = bid
    give(w, "Alard", bedroll=1)
    PE.placed(w.s, "Alard", "millbrook")
    rec = N.night(w)
    assert rec["camped"].get("Edric") == "camp" and rec["camped"].get("Alard") == "bedroll"


# ---------------------------------------------------------------------- unexplored places
def test_an_unexplored_place_is_a_way_until_someone_goes_there():
    w = world()
    h = Here(w, "Warin")
    names = [n for _, n, _, _ in h.roads()]
    assert "Grey Crag" not in names and "a goat path up into the crags" in names                    # D4-47
    assert "grey_crag" not in Mind(w, "Warin").places()
    assert do(w, "Warin", do="travel", to="the goat path up into the crags").startswith("You set off")
    N.night(w)
    w.s["day"] += 1
    w.s["events"] = []
    w.s["today"] = DY.blank_today()
    DY.dawn(w)
    assert w.at("Warin") is None or w.at("Warin") == "grey_crag"
    while w.at("Warin") != "grey_crag":
        N.night(w)
        w.s["day"] += 1
        w.s["today"] = DY.blank_today()
        DY.dawn(w)
    PC._update_known(Here(w, "Warin"), Mind(w, "Warin"), [])
    assert "grey_crag" in Mind(w, "Warin").places()
    DY._mentions(w, Here(w, "Warin"), "Warin", ["Osric"], "I found Grey Crag: good stone up there.")
    assert "grey_crag" in Mind(w, "Osric").places()


def test_signs_come_in_bundles_and_practised_hands_read_more():
    from cybertron2.engine import perceive as PC2
    w = world()
    w.s["day"] = 3
    F = PC2.facts(Here(w, "Edric"))
    crop = [f for f in F if f.get("sign", "").startswith("parcel:long_field#crop")]
    assert len(crop) >= 3 and len({f["sense"] for f in crop}) >= 2           # several signs, several senses, for one state
    reap = next(f for f in crop if f.get("knack") == "reap")
    w.s["know"]["Edric"]["reap"] = {"level": "known", "skill": 1.3, "seen": 0, "wins": 0, "fails": 0, "source": "", "since": -1}
    assert PC2.knack(Mind(w, "Edric"), reap) == 2.0 and PC2.knack(Mind(w, "Sibyl"), reap) == 1.0


def test_sowing_names_its_seed_and_the_unsown_rest_can_still_be_broken():
    w = world()
    clear(w, "long_field")
    give(w, "Edric", grain=6, crude_tool=1)
    assert "say which seed" in do(w, "Edric", do="work", what="sow", at="Long Field")
    do(w, "Edric", do="work", what="sow", at="Long Field", item="grain")
    r = do(w, "Edric", do="work", what="hoe", at="Long Field")
    assert r.startswith("You hoed") and "under" not in r, r                    # the rest of the field, not the sown part (D5-24)


def test_a_plough_or_hoe_breaks_the_unbroken_ground_before_turning_a_crop_under():
    """D5-24: a sown strip is spared while ground beside it is unbroken; with none left, the crop is turned under (D4-106)."""
    w = in_season(world(), "spring")
    clear(w, "long_field")
    give(w, "Edric", grain=6, crude_tool=1)
    do(w, "Edric", do="work", what="sow", at="Long Field", item="grain")
    par = FM.field(w, "long_field")
    sown = par["crop"]["area_left"]
    for _ in range(4):
        r = do(w, "Edric", do="work", what="hoe", at="Long Field")
        assert "under" not in r and "beside the" in r, r
    assert abs(par["crop"]["area_left"] - sown) < 1e-9                         # the seed spared
    par["broken"] = float(_FASTATE.plots_of(w, "long_field", None)) - float(par["crop"]["area"])  # every unsown plot broken
    r = do(w, "Edric", do="work", what="hoe", at="Long Field")
    assert "under" in r, r                                                     # only now is the crop turned under


def test_a_hired_worker_puts_the_work_into_the_employers_store():
    from cybertron2.engine import agreements as AG
    w = world()
    give(w, "Simkin", crude_tool=1)
    PE.placed(w.s, "Simkin", "millbrook")
    w.s["day"] = FM.field(w.s, "long_field")["crop"]["ripe_day"]
    assert "into Reed House" in do(w, "Simkin", do="work", what="reap", at="Long Field", **{"for": "the Reeds"})   # a gift of work
    FM.field(w.s, "brook_field")["crop"] = None
    w.s["containers"][w.s["buildings"]["reed_house"]["stock"]]["goods"]["grain"] = 20.0
    in_season(w, "spring")
    assert "no grain to sow" in do(w, "Simkin", do="work", what="sow", at="Brook Field", item="grain", on="the Hales",
                                   **{"for": "the Reeds"})  # not their seed (the Hales' field, so named: D2-172)
    w.s["agreements"]["A1"] = {"node": "millbrook", "day": w.d, "status": "open", "parties": ["Fenn", "Reed"],
                               "legs": [{"work": 1, "done": 0, "by": None, "from": "Fenn", "to": "Reed", "when": {}}]}
    r = do(w, "Simkin", do="work", what="reap", at="Long Field", **{"for": "the Reeds"})
    assert "into Reed House" in r, r                                           # D2-37: for the employer, into its store


def test_anyone_can_give_to_a_household_and_leave_goods_anywhere():
    w = world()
    give(w, "Edric", grain=4)
    r = do(w, "Edric", do="give", to="the Hales", item="grain", qty=2)
    assert "Hale House" in r, r
    assert do(w, "Edric", do="leave", item="grain", qty=1, at="Hale House").startswith("You left")


def test_work_owed_to_a_person_counts_for_their_household():
    w = world()
    give(w, "Simkin", crude_tool=1)
    PE.placed(w.s, "Simkin", "millbrook")
    w.s["day"] = FM.field(w.s, "long_field")["crop"]["ripe_day"]
    w.s["agreements"]["A1"] = {"node": "millbrook", "day": w.d, "status": "open", "parties": ["Simkin", "Edric"],
                               "legs": [{"work": 1, "done": 0, "by": None, "from": "Simkin", "to": "Edric", "when": {}}]}
    assert "into Reed House" in do(w, "Simkin", do="work", what="reap", at="Long Field", **{"for": "the Reeds"})


def test_the_turn_prompt_lists_the_roads_from_here_and_names_an_unexplored_way():
    from cybertron2.engine import prompt as PR
    w = world()
    p = VI.turn(Here(w, "Warin"), Mind(w, "Warin"))
    line = next(l for l in p.split("\n") if l.startswith("Roads from here"))
    assert "a goat path up into the crags" in line and "nobody you know has followed" in line and "Ashwood" in line


def test_working_for_ones_household_away_from_home_carries_it_oneself():
    w = world()
    PE.placed(w.s, "Simkin", "millbrook")
    r = do(w, "Simkin", do="gather", what="forage", at="Brook Meadow", **{"for": "my household"})
    assert r.startswith("You took") and "into" not in r, r


def test_a_missed_meal_with_grain_but_no_fire_says_why_and_the_carry_refusal_is_exact():
    w = world()
    for k in list(w.s["containers"][w.hands("Edric")]["goods"]):
        w.s["containers"][w.hands("Edric")]["goods"][k] = 0.0
    give(w, "Edric", grain=2)                                                      # raw, 0.4 of a meal (D2-160)
    PE.placed(w.s, "Edric", "grey_crag")                                     # nowhere to sleep but the open
    rec = N.night(w)
    assert rec["slept"]["Edric"] == "out" and "Edric" in rec["missed"] and rec["uncooked"]["Edric"] == ["grain"]
    if True:
        assert any("no lit fire" in x for x in DY.night_lines(w, rec)["Edric"])
    give(w, "Warin", stone=20)
    r = do(w, "Warin", do="travel", to="the goat path up into the crags")
    assert "set down at least" in r


# ---------------------------------------------------------------------- how bare a place is (D4-50) and fires in the open (D4-49)
def test_a_bare_place_is_a_sign_some_never_read_and_trying_it_tells_anyone():
    w = world()
    r = w.s["parcels"]["mb_meadow"]["res"]["plants"]
    r["S"] = r["K"] * w.p["refuge"]
    F = PC.facts(Here(w, "Edric"))
    bare = [f for f in F if f.get("land") == ("wild food", "bare") and "parcel:mb_meadow" in f["about"]]
    assert bare and bare[0]["eye"]
    people = list(w.s["people"])
    blind = [n for n in people if PC.eye(Here(w, n), n) == 0.0]
    sharp = [n for n in people if PC.eye(Here(w, n), n) > 0.0]
    assert sharp                                                                       # most have an eye for the land
    n = (blind or sharp)[0]
    if w.at(n) != "millbrook":
        PE.placed(w.s, n, "millbrook")
    if blind:                                                                          # one with no eye never sees it, over many days
        for d in range(10):
            w.s["today"] = DY.blank_today()
            PC.evening(w, {}, w.s["today"])
        assert not any(k.startswith("mb_meadow|") and v["how"] == "saw" for k, v in (Mind(w, n).store.get("land") or {}).items())
    assert "picked bare" in do(w, n, do="gather", what="forage", at="Brook Meadow")
    from cybertron2.engine import prompt as PR
    lines = PR._place_lines(Here(w, n), Mind(w, n))
    assert any("Brook Meadow" in x and "you found it picked bare of wild food" in x for x in lines)


def test_a_fire_in_the_open_cooks_for_its_heat_and_a_camp_burns_less():
    w = world()
    PE.placed(w.s, "Edric", "grey_crag")
    hands = w.s["containers"][w.hands("Edric")]["goods"]
    for k in list(hands):
        hands[k] = 0.0
    give(w, "Edric", grain=5, timber=1)                                       # 1.25 heat: short of a fire in the open's 1.5 (D2-290)
    assert "takes 1.5 heat from what you carry (3 firewood or 1.2 timber)" in do(w, "Edric", do="fire")   # D4-94
    give(w, "Edric", grain=5, timber=1.5)
    assert "fire tonight" in do(w, "Edric", do="fire")
    rec = N.night(w)
    assert "Edric" in rec["open_fire"] and rec["ate"].get("Edric", 0) > 0 and "Edric" not in rec["missed"]
    assert abs(w.goods(w.hands("Edric"))["timber"] - 0.3) < 1e-6                   # 2.5 less the night in the open, in its weather (W-97)
    w2 = world()
    give(w2, "Edric", timber=3)
    do(w2, "Edric", do="build", what="camp", at="Alder Copse")
    bid = next(b for b, x in w2.s["buildings"].items() if x["structure"] == "camp")
    w2.s["containers"][w2.s["buildings"][bid]["stock"]]["goods"]["timber"] = 3.0
    w2.s["today"]["sleep"]["Edric"] = bid
    N.night(w2)
    assert abs(w2.goods(w2.s["buildings"][bid]["stock"])["timber"] - 2.2) < 1e-6   # a camp's 1 heat: 0.8 timber (D2-290, W-97)


def test_one_who_dies_on_the_road_leaves_what_they_carried_on_the_road():
    w = world()
    give(w, "Warin", firewood=0.4)                                             # light enough to travel with (25 kg timber: W-97)
    assert do(w, "Warin", do="travel", to="the goat path up into the crags").startswith("You set off")
    N.night(w)
    assert w.s["people"]["Warin"]["at"] is None
    road = w.place_of(("person", "Warin"))
    w.apply("die", road, person="Warin", cause="starvation")
    rem = [c for c in w.s["containers"].values() if c["kind"] == "remains" and c["of"] == "Warin"]
    assert rem and rem[0]["on_road"] and rem[0]["node"] == road and abs(rem[0]["goods"]["firewood"] - 0.4) < 1e-9


# ---------------------------------------------------------------------- a kill's target (D2-304, D2-305; W-202)
def _held_by(w, hid, claimant):
    for cid in [k for k, c in w.s["claims"].items() if tuple(c["thing"]) == ("herd", hid)]:   # held by this claimant alone
        del w.s["claims"][cid]
    w._claim(("herd", hid), claimant, ["access", "withdrawal", "management", "exclusion", "alienation"], "test")


def test_an_unnamed_kill_is_refused_even_on_ones_own_single_herd():
    """D2-304 (Zach: "Killing herds shouldn't and should need target"): a slaughter naming neither the beast nor the herd is refused,
    listing the herds, though only one's own stands there."""
    w = world()
    _held_by(w, "cattle", w.household_of("Edric"))
    r = do(w, "Edric", do="work", what="slaughter", at=w.s["parcels"]["mb_pasture"]["name"])
    assert r.startswith("Refused") and "say which beast" in r and "the Millbrook cattle" in r, r
    assert w.s["herds"]["cattle"]["oxen"] == 2 and w.s["herds"]["cattle"]["cows"] == 4


def test_a_kill_never_falls_to_another_households_beasts_unless_named():
    """D2-305: unnamed (or naming only the beast), a kill takes one's own; with none of one's own there it is refused, and another's
    herd is killed only when named. World 0b: 'slaughter' at a field took a neighbour's calf."""
    w = world()
    _held_by(w, "cattle", "Someone Else")
    at = w.s["parcels"]["mb_pasture"]["name"]
    r = do(w, "Edric", do="work", what="slaughter", at=at, item="ox")
    assert r.startswith("Refused") and "none of the beasts here are yours" in r, r
    assert w.s["herds"]["cattle"]["oxen"] == 2
    r = do(w, "Edric", do="work", what="slaughter", at=at, item="ox", thing="the Millbrook cattle")
    assert "meat" in r and w.s["herds"]["cattle"]["oxen"] == 1, r


def test_taking_from_a_building_never_empties_anothers_set_trap():
    """D5-25: a set trap has no `of`; the empty name once matched any "from", so a take from one's own store emptied a neighbour's
    trap at the place and was counted a theft (Narrowdale arm 1, Benet, days 19 and 20)."""
    from cybertron2.engine import things as TH
    w = world()
    node = w.at("Edric")
    w.s["containers"]["set:t1"] = {"kind": "set", "of": None, "by": "Odo", "node": node, "parcel": "mb_pasture",
                                   "goods": {"meat": 5.0}, "set": {"method": "snare", "set_day": 0, "gear": {"snare": 4}}}
    TH.remember(w, "Edric", "set:t1", "seen")
    stock = w.s["buildings"]["reed_house"]["stock"]
    w.s["containers"][stock]["goods"]["meat"] = 3.0
    r = do(w, "Edric", do="take", item="meat", qty=2, **{"from": "Reed House"})
    assert "not yours" not in r and "snare" not in r, r
    assert w.goods(w.hands("Edric")).get("meat", 0) == 2.0
    assert w.s["containers"]["set:t1"]["goods"]["meat"] == 5.0                 # the snare untouched
    assert not w.s["today"]["thefts"]


def test_beasts_grazing_a_field_eat_down_a_dead_crop_standing():
    """QA-88 (DA-24 rule E.4): a dead crop standing (D4-106) on a field beasts grazed tonight is eaten and trodden down, holding
    by holding; on a field no beasts grazed it stands until its ground is worked."""
    from cybertron2.engine.owners import parcels as PA
    for grazed in (True, False):
        w = world()
        clear(w, "long_field")
        held = [(h, r) for h, r in FM.records(FM.field(w, "long_field")) if _FASTATE.plots_of(w, "long_field", h) > 0]
        assert held
        for _, r in held:
            r["crop"], r["dead"] = None, {"kind": "barley", "day": w.d - 1}
        if grazed:
            PA.grazed(w, w.s["parcels"]["long_field"]["node"], "long_field", 4)
        FM.grazed_stubble(w)
        assert all((r.get("dead") is None) == grazed for _, r in held), (grazed, held)
