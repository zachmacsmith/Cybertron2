"""The lake runs' faults (38.75; WORK W-57) and fish on the hearth rack (D4-122)."""
import copy

from cybertron2.engine import day as DY

from cybertron2.engine import verbs as V, signs as SG
from cybertron2.engine.data import TECHNIQUES
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.world import World, load_spec

LAKE = load_spec("cybertron2/specs/water/lake.yaml")


def world():
    w = World(copy.deepcopy(LAKE))
    w.s["today"] = DY.blank_today()
    return w


def do(w, who, **a):
    return V.do(Here(w, who), Mind(w, who), a).text


def house(w, hh):
    """The household's dwelling (claims, not a field: D4-36)."""
    return next(b for b in w.homes(w.members(hh)[0]) if (w.s["buildings"][b].get("fittings") or {}).get("beds"))


# ---------------------------------------------------------------------- 2. travel to a place in the village; ways of one name
def test_travel_to_a_parcel_here_says_it_is_here_and_how_to_work_there():
    w = world()
    r = do(w, "Ralf", do="travel", to="the Mere")
    assert "is here at" in r and '"at": "the Mere"' in r and "open road" not in r


def test_ways_of_the_same_name_are_told_apart_by_where_they_lead():
    w = world()
    rid = next(iter(w.s["roads"]))
    r0 = w.s["roads"][rid]
    w.s["nodes"]["Meresby"]["xy"] = [10.0, 10.0]                               # positions as the generator writes them (y north)
    w.s["nodes"][r0["b"]]["xy"] = [10.0, 20.0]
    w.s["nodes"]["w9"] = dict(copy.deepcopy(w.s["nodes"][r0["b"]]), name="Far Moor", xy=[19.0, 10.0])
    w.s["roads"]["R_test"] = dict(copy.deepcopy(r0), a="Meresby", b="w9")
    names = [nm for _, nm, _, _ in Here(w, "Ralf").roads()]
    assert len(names) == len(set(names)), names
    assert any(nm.endswith("to the east") for nm in names)
    assert Here(w, "Ralf").road_to(next(nm for nm in names if nm.endswith("to the east"))) == ("w9", r0["days"], r0.get("track", False))


# ---------------------------------------------------------------------- 5, 6. drying: rounded, and not a batch of nothing
def _hearth_meat(w, who, qty):
    b = house(w, w.household_of(who))
    w.s["containers"][w.hands(who)]["goods"]["meat"] = qty
    return b


def test_a_drying_batch_of_almost_nothing_is_refused_and_a_part_batch_is_rounded():
    w = world()
    _hearth_meat(w, "Ralf", 0.03)
    r = do(w, "Ralf", do="make", what="dry meat")
    assert "too little to make a batch" in r and "at least 0.1" in r
    w = world()
    _hearth_meat(w, "Ralf", 2.9525)
    r = do(w, "Ralf", do="make", what="dry meat")
    assert "2.9525" not in r and ("You hung 3 kg of meat" in r or "failed" in r), r            # u4's words, rounded (W-99)


# ---------------------------------------------------------------------- 7. the killing frost names no ice
def test_the_killing_frost_sign_does_not_say_the_water_froze():
    texts = [row["text"](None) for row in SG.WEATHER if "killing frost" in str(row.get("text", lambda x: "")(None))] \
        if hasattr(SG, "WEATHER") else []
    src = open("cybertron2/engine/signs.py").read() + open("cybertron2/engine/features/roads/signs.py").read()
    assert "frozen through" not in src
    assert all("frozen" not in t for t in texts)


# ---------------------------------------------------------------------- D4-122: fish on the hearth rack
def test_fish_go_on_the_hearth_rack_as_a_batch_and_dry_to_half():
    t = TECHNIQUES["dry fish"]
    assert t["at"]["fittings"] == ["hearth", "fire ring"] and t["inputs"] == {"fish": 8} and t["batch"]
    from cybertron2.engine.features.processing import api as PROC                              # the hearth rack's row (u4 §2, W-99)
    assert t["process"] == "hearth rack" and PROC.PROCESSES["hearth rack"]["in"]["fish"] == ("drying fish", "dried fish", 0.5)
    w = world()
    b = house(w, "Marsh")
    w.s["containers"][w.hands("Ralf")]["goods"]["fish"] = 5.0
    r = do(w, "Ralf", do="make", what="dry fish")
    assert "kg of fish on the rack" in r or "failed" in r, r
    if "kg of fish on the rack" in r:                                          # one rack of 8 at the hearth, fish and meat
        assert "5 kg of fish" in r and "hearth" in r                           # alike: the meat takes only the room left
        w.s["containers"][w.hands("Ralf")]["goods"]["meat"] = 4.0
        r2 = do(w, "Ralf", do="make", what="dry meat")
        assert "3 kg of meat" in r2 or "failed" in r2, r2
        w.s["containers"][w.hands("Ralf")]["goods"]["meat"] = 4.0
        r3 = do(w, "Ralf", do="make", what="dry meat")
        assert "full" in r3 or f"inside {w.s['buildings'][b]['name']}" not in r3   # Marsh House's rack is full: not there


# ---------------------------------------------------------------------- the signs pass (17 Nov): 1, 2, 4 to 8, 10 to 13
from cybertron2.engine import perceive as PC


def texts(w, who="Ralf"):
    return [f["text"] for f in PC.facts(Here(w, who))]


def test_wear_on_a_weir_reads_as_a_weir_not_a_roof():
    w = world()
    bid = "marsh_house"
    b = w.s["buildings"][bid]
    b["monument"], b["name"] = "weir", "the Mere Weir"
    b["broke"] = {"day": w.d, "level": 1, "by": ["spate"], "sections": [1]}
    t = " | ".join(texts(w))
    assert "stakes torn out of the Mere Weir, a stretch of wattle gone: the river runs through the hole" in t
    assert "roof has come in" not in t
    b["broke"]["by"] = ["spate", "ice"]
    assert "ice piled against the Mere Weir, the stakes leaning" in " | ".join(texts(w))


def test_fish_going_off_in_a_store_is_smelt_the_morning_after():
    from cybertron2.engine import night as N
    w = world()
    bid = house(w, "Marsh")
    st = w.s["buildings"][bid]["stock"]
    w.s["containers"][st]["goods"]["fish"] = 20.0
    N.night(w)
    sp = w.s["buildings"][bid].get("spoilt")
    assert sp and sp["day"] == w.d and sp["items"].get("fish", 0) > 0
    assert any("the fish in Marsh House's store going soft and starting to smell" in x for x in texts(w))


def test_an_otter_robbed_trap_shows_on_a_close_look_and_a_spate_smashes_it():
    from cybertron2.engine import things as TH
    w = world()
    cid = w.apply("new_thing", "Meresby", node="Meresby", parcel="Meresby_10", kind="set", by="Ralf",
                  set={"method": "trap in water", "set_day": w.d - 1})
    c = w.s["containers"][cid]
    c["robbed_by"] = {"day": w.d, "n": 2, "kind": "otter"}
    assert "torn at the neck, scales and a fish head on the withies" in TH.look_text(w, c)
    c.pop("robbed_by")
    c["set"] = dict(c["set"], sprung=w.d, wrecked="spate")
    assert "smashed against the bank in the spate" in TH.look_text(w, c)


def test_rain_on_meat_drying_outdoors_is_seen_at_its_parcel():
    from cybertron2.engine import signs as SG2
    w = world()
    cid = w.apply("new_thing", "Meresby", node="Meresby", parcel="Meresby_0", kind="pile", by="Ralf", door=house(w, "Marsh"),
                  lot={"process": "hearth rack", "item": "meat", "wait": "drying meat", "into": "dried meat", "ratio": 0.5, "by": "Ralf",
                       "household": None, "day": w.d, "kg": 6.0, "nights": 1, "had": 0, "out": None, "done": None, "got": None})
    w.s["containers"][cid]["goods"]["drying meat"] = 6.0
    x = SG2.thing_context(w, w.s["containers"][cid])
    assert x.drying_out == "meat"


def test_game_grown_wary_is_read_by_a_hunter_on_that_ground():
    w = world()
    w.s["wild"]["wary_seen"] = {"Meresby_6": {"day": w.d, "kinds": ["roe deer"]}}
    f = [f for f in PC.facts(Here(w, "Ralf")) if "break and run long before you are near" in f["text"]]
    assert f and f[0].get("knows") == "hunt" and "the deer break and run" in f[0]["text"]


def test_a_party_on_the_last_stretch_in_is_seen_from_the_village():
    w = world()
    rid = next(iter(w.s["roads"]))
    r = w.s["roads"][rid]
    other = r["b"] if r["a"] == "Meresby" else r["a"]
    w.s["people"]["Baldwin"]["transit"] = {"road": rid, "to": "Meresby", "left": w.d, "arrive": w.d}
    w.s["containers"][w.hands("Baldwin")]["goods"]["crude weapon"] = 1.0
    from cybertron2.engine.features.roads import api as RDA                # a party on the last stretch in (roads' signs)
    out = []
    RDA.road_coming(Here(w, "Ralf"), lambda about, text, sal, *a, **k: out.append((text, k)))
    from cybertron2.engine.features.weather import api as EVA
    if not EVA.wet_here(Here(w, "Ralf")):
        assert out and "coming this way" in out[0][0] and "club or a spear" in out[0][0]
