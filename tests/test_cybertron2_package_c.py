"""Package C (37.2's brief 02s §3): the Q-20 changes (D2-120 to D2-122, D2-129), the parcel graph (D2-114 to D2-116), fences and gates
(D2-130, D2-132), herds wandering, lost on roads, driven and splitting (D2-117, D2-123, D2-124, D2-127, D2-128, D2-131), and hidden
ways (D2-90, D2-92, D2-98)."""
import copy

from cybertron2.engine import day as DY

from cybertron2.engine import night as N, settle as ST
from cybertron2.engine import view as VI
from cybertron2.engine import verbs as V
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.features.herding import api as HG
from cybertron2.engine.world import World, load_spec
from cybertron2.engine import parcel_graph as PG

SPEC = load_spec("cybertron2/specs/valley_s5.yaml")


def world(roads=None, **patch):
    s = copy.deepcopy(SPEC)
    if roads is not None:
        s["roads"] = roads
    s.update(patch)
    w = World(s)
    w.s["today"] = DY.blank_today()
    return w


def do(w, who, **a):
    return V.do(Here(w, who), Mind(w, who), a)


def next_day(w):
    w.s["day"] += 1
    w.s["events"] = []
    w.s["today"] = DY.blank_today()
    DY.dawn(w)


def depart(w, who, to, **choices):
    w.s["today"].setdefault("travel", {})[who] = to
    if choices:
        w.s["today"].setdefault("travel_choices", {})[who] = choices


def test_exactly_one_person_in_a_seeded_world_knows_dibbling_and_teaching_spreads_it():
    w = world()
    knows = [n for n in w.living() if (w.s["know"].get(n) or {}).get("method: dibble", {}).get("level") == "known"]
    assert len(knows) == 1                                                               # D2-129
    t = knows[0]
    other = next(n for n in w.present(w.at(t)) if n != t and w.s["people"][n]["stage"] == "adult")
    do(w, t, do="teach", to=other, what="dibble")
    do(w, other, do="learn", **{"from": t, "what": "dibble"})
    ST.settle_teaching(w, w.s["today"])
    assert w.s["know"][other]["method: dibble"]["level"] in ("capable", "known")


# ---------------------------------------------------------------------- C2: the parcel graph (D2-114 to D2-116)
BF = load_spec("cybertron2/specs/barleyfield_a.yaml")


def barleyfield(**patch):
    s = copy.deepcopy(BF)
    s.update(patch)
    w = World(s)
    w.s["today"] = DY.blank_today()
    return w


def test_a_farmer_working_a_far_field_passes_through_the_parcels_between_and_notices_from_next_door():
    from cybertron2.engine import layout as LY, noticing as NT
    w = barleyfield()
    name = next(n for n in w.living() if LY.slept_at(w, n) == "bf_green")
    assert PG.path(w, "bf_green", "south_field") == ["bf_green", "north_field", "east_field", "south_field"]
    w.s["today"]["worked"][name] = ["south_field"]
    assert {"north_field", "east_field"} <= LY.passed(w, name) and "south_field" not in LY.passed(w, name)
    assert NT.presence(w, name, "east_field", 0.4) == 0.3                                  # a pack on the way (D2-115)
    assert NT.presence(w, name, "brook_field", 0.95) == 0.3                                # a herd next door (D4-98)
    assert NT.presence(w, name, "brook_field", 0.4) == 0.0                                 # a pack next door: not seen from there
    assert NT.presence(w, name, "barley_wood", 0.4) == 0.0


def test_ties_between_shortest_ways_are_broken_by_a_keyed_draw():
    w = barleyfield()
    w.s["parcels"]["bf_green"]["adj"].append("east_field")                                # two ways of 2 steps to south_field? no:
    w.s["parcels"]["east_field"]["adj"].append("bf_green")                                # green-east-south is now the only shortest
    assert PG.path(w, "bf_green", "south_field") == ["bf_green", "east_field", "south_field"]
    w.s["parcels"]["north_field"]["adj"].append("south_field")
    w.s["parcels"]["south_field"]["adj"].append("north_field")
    ways = {tuple(PG.path(w, "bf_green", "south_field", (k,))) for k in range(40)}
    assert ways == {("bf_green", "east_field", "south_field"), ("bf_green", "north_field", "south_field")}
    assert PG.path(w, "bf_green", "south_field", ("x",)) == PG.path(w, "bf_green", "south_field", ("x",))


def test_attending_to_the_village_lists_neighbours_sides_and_road_ends_and_an_arrival_gets_an_overview():
    from cybertron2.engine import perceive as PC
    s = copy.deepcopy(SPEC)
    s["roads"] = [["millbrook", "ashwood", 1, {"ends": {"millbrook": {"side": "east"}}}]]
    w = World(s)
    w.s["today"] = DY.blank_today()
    name = next(n for n in w.living() if w.at(n) == "millbrook")
    pid = next(p for p in w.s["parcels"] if w.s["parcels"][p]["node"] == "millbrook" and w.s["parcels"][p]["adj"])
    w.s["parcels"][pid].update(side="north", height=2)
    here = Here(w, name)
    assert PC.resolve_target(here, "the village")[0] == "village"
    lines = here.layout()
    p = w.s["parcels"][pid]
    assert any(x.startswith(p["name"]) and "on the north side" in x and "on the slope" in x and "next to" in x for x in lines)
    assert any("leaves from" in x and "on the east side" in x for x in lines)
    PC.evening(w, {name: "the village"}, w.s["today"])
    att = w.s["mind"][name]["today"]["attended"]
    assert att["target"].startswith("how") and any("next to" in x for x in att["lines"])
    ov = here.overview()
    assert 3 <= len(ov) <= 5


# ---------------------------------------------------------------------- C3 to C6: fences, wandering, roads, splitting
def _fence(w, pid, kind="wood", level=2, gate="shut"):
    w.s["parcels"][pid]["fence"] = {"kind": kind, "units": 99.0, "level": level, "built": True, "gate": gate, "mend": 0.0, "pending": {}}


def test_a_household_that_notices_its_open_gate_shuts_it():
    from cybertron2.engine import perceive as PC
    w = barleyfield()
    _fence(w, "west_field", gate="open")                                            # the Barrows' field
    barrows = [n for n in w.living() if w.household_of(n) == "Barrow" and w.s["people"][n]["stage"] == "adult"]
    for d in range(6):                                                              # each day some notice it, by the rule
        w.s["today"] = DY.blank_today()
        for n in barrows:
            w.s["today"]["worked"][n] = ["west_field"]
        PC.evening(w, {}, w.s["today"])
        if w.s["parcels"]["west_field"]["fence"]["gate"] == "shut":
            break
        w.s["day"] += 1
    assert w.s["parcels"]["west_field"]["fence"]["gate"] == "shut"
    assert any("you shut the gate of West Field" in w.s["mind"][n]["today"]["notice"] for n in barrows)


# ---------------------------------------------------------------------- C7: hidden ways (D2-90, D2-92, D2-98)
def test_a_hidden_way_in_a_wood_is_found_by_hunters_over_weeks_and_felling_the_wood_exposes_it():
    from cybertron2.engine import layout as LY
    roads = [["millbrook", "ashwood", 1, {"ends": {"millbrook": {"parcels": ["alder_copse"], "side": "north", "hidden": True}}}]]
    w = world(roads=roads, weather={d: "clear" for d in range(1, 400)})
    rid = "road:millbrook-ashwood"
    hunters = ["Edric", "Hamo", "Odo"]
    assert all(not any(r[0] == "ashwood" for r in Here(w, n).roads()) for n in hunters)   # not in "Roads from here" (D2-90)
    first = None
    for d in range(1, 300):
        w.s["day"] = d
        w.s["events"] = [{"actor": n, "kind": "work", "day": d, "about": ["parcel:alder_copse"], "tech": "hunt"} for n in hunters]
        found = [n for n in hunters if LY.find_ways(w, n, w.rng("test-way", d, n))]
        if found:
            first = d
            break
    assert first is not None and first > 5                                         # weeks, not days (own 0.03 x the wood's sight)
    assert any(r[0] == "ashwood" for r in Here(w, found[0]).roads())
    assert not any(r[0] == "ashwood" for r in Here(w, "Sibyl").roads())             # the others do not know it
    w2 = world(roads=roads, weather={d: "clear" for d in range(1, 400)})
    w2.s["parcels"]["alder_copse"]["res"]["wood"]["S"] = 0.1 * w2.s["parcels"]["alder_copse"]["res"]["wood"]["K"]
    assert LY.way_own(w2, rid, "millbrook") == 0.8 and LY.opened(w2, "alder_copse")
    days = []
    for n in hunters:
        for d in range(1, 30):
            w2.s["day"] = d
            w2.s["events"] = [{"actor": n, "kind": "work", "day": d, "about": ["parcel:alder_copse"], "tech": "fell"}]
            if LY.find_ways(w2, n, w2.rng("test-way2", d, n)):
                days.append(d)
                break
    assert days and max(days) <= 6                                                 # felled, it shows to anyone working there


def test_a_hidden_way_is_worn_by_use_and_told():
    from cybertron2.engine import layout as LY
    roads = [["millbrook", "ashwood", 1, {"ends": {"millbrook": {"parcels": ["alder_copse"], "hidden": True}}}]]
    w = world(roads=roads)
    rid = "road:millbrook-ashwood"
    base = LY.way_own(w, rid, "millbrook")
    LY.wear_way(w, rid, "millbrook")
    assert abs(LY.way_own(w, rid, "millbrook") - base - 0.05) < 1e-9
    LY.learn_way(w, "Edric", rid, "millbrook", "found")
    DY._mentions(w, Here(w, "Edric"), "Edric", ["Sibyl"], "There is a path out through Alder Copse, north.")
    assert LY.way_known(w, "Sibyl", rid, "millbrook")


def test_an_arriving_traveller_gets_an_overview_in_its_turn():
    w = world(roads=[["millbrook", "ashwood", 1, {"terrain": "plain"}]])
    depart(w, "Edric", "ashwood")
    N.departures(w, w.s["today"])
    next_day(w)
    assert w.at("Edric") == "ashwood"
    text = VI.turn(Here(w, "Edric"), Mind(w, "Edric"))
    line = next(x for x in text.splitlines() if "Arriving, what you see first" in x or "Arriving, what you see first" in x)
    assert 3 <= line.count(";") + 1 <= 5                                          # D2-116


def test_a_finder_knows_its_own_beasts_and_its_neighbours_but_not_strangers():
    w = world()
    hid = "cattle"
    holder = w.claims_on(("herd", hid))[0]["claimant"]
    own = next(n for n in w.living() if holder in (n, w.household_of(n)))
    assert "your own" in HG.whose_herd(w, own, hid)
    neighbour = next(n for n in w.living() if w.at(n) == w.at(own) and holder not in (n, w.household_of(n)))
    assert "You know them" in HG.whose_herd(w, neighbour, hid)
    stranger = next(n for n in w.living() if w.at(n) != w.at(own))
    assert "cannot tell" in HG.whose_herd(w, stranger, hid)


# ---------------------------------------------------------------------- dead beasts (D4-52)
def test_a_beast_that_starves_leaves_a_carcass_fit_to_eat_for_a_day_then_gone_off():
    from cybertron2.engine import things as TH
    from cybertron2.engine import night as NT
    w = world()
    h = w.s["herds"]["cattle"]
    h.update(hungry=9, watched=w.d)                                                # herded on a bare pasture: it starves there
    w.s["parcels"][h["parcel"]]["res"]["grass"]["S"] = 0.0
    NT.fields_night(w)
    cs = [c for c in w.s["containers"].values() if c["kind"] == "carcass"]
    assert len(cs) == 1 and cs[0]["parcel"] == h["parcel"] and cs[0]["beast"] == "cow"
    assert abs(cs[0]["goods"]["meat"] - 150 * 0.25) < 1e-9                        # starved: a quarter of slaughter's meat (calibrate);
                                                                                   # a cow's 150 meat (D2-258, was 40)
    assert cs[0]["kind"] in TH.KINDS and TH.carcass_fresh(w, cs[0])
    w.s["day"] += 1
    assert TH.carcass_fresh(w, cs[0])                                               # the next day: still good
    w.s["day"] += 1                                                                 # a cow is large: fresh two days (brief 3 §2)
    assert TH.carcass_fresh(w, cs[0])
    N.night(w)
    assert cs[0]["goods"].get("meat", 0) == 0 and cs[0]["goods"].get("rotting meat", 0) > 0 and not TH.carcass_fresh(w, cs[0])


def test_an_offer_to_a_child_goes_to_the_childs_parent():
    from cybertron2.engine.world import World, load_spec
    w = World(load_spec("cybertron2/specs/region_c1.yaml"))
    w.s["today"] = DY.blank_today()
    child = "Walter"
    kin = w.s["mind"][child]["kin"]
    parent = next(m for rel in ("your mother", "your father") for m, k in kin.items() if k["rel"] == rel and w.at(m) == w.at(child))
    offerer = next(n for n in w.living() if w.at(n) == w.at(child) and w.s["people"][n]["stage"] == "adult" and w.household_of(n) != w.household_of(child))
    w.s["containers"][w.hands(offerer)]["goods"]["grain"] = 5.0
    names = [n for n in w.living() if w.s["people"][n]["stage"] != "child"]
    replies = {n: {} for n in names}
    replies[offerer] = {"offers": [{"to": child, "give": "2 grain", "get": "1 timber"}]}
    results = {n: [] for n in names}
    box = DY.talk(w, names, replies, results)
    assert any("goes to" in x and child in x for x in results[offerer])
    assert box[parent]["offers"] and any(o["to"] in (parent,) for o in w.s["offers"].values() if o["by"] == offerer)


def test_a_day_is_a_chain_of_parcels_in_the_order_of_ones_acts():
    """D4-62: from where one slept, to each worked parcel in act order, to where one ends the day; kept in the day's record."""
    import copy as _copy
    from cybertron2.engine import day as _DY, layout as _LY
    from cybertron2.engine.world import World as _World, load_spec as _load
    w = _World(_copy.deepcopy(_load("cybertron2/specs/wide_s7.yaml")))
    w.s["today"] = t = _DY.blank_today()
    name = "Warin"                                                          # at Wynford, sleeps on the Green
    t["worked"][name] = ["wy_copse", "wy_meadow", "wy_copse"]               # the copse, the meadow, back to the copse
    r = _LY.route(w, name)
    stops = [p for p in r if p in ("wy_copse", "wy_meadow")]
    assert r[0] == r[-1] == "wy_green" and stops[0] == "wy_copse" and "wy_meadow" in stops and stops[-1] == "wy_copse"
    assert all(b in w.s["parcels"][a]["adj"] for a, b in zip(r, r[1:]))    # every step to a neighbour
    t["travel"][name] = "stannick"                                          # setting off tonight: the day ends at the road's end
    r2 = _LY.route(w, name)
    end = next(e for _, other, e in PG.road_ends(w, "wynford") if other == "stannick")["parcels"][0]
    assert r2[-1] == end
    _LY.routes(w, t)
    assert t["route"][name] == r2 and _LY.passed(w, name) == set(r2) - {"wy_copse", "wy_meadow"}


def test_the_day_registers_the_fuse_kinds_of_herds_on_the_road_as_it_loads():
    """Herds on the road live in herding (road.py); the day loads them, so a fresh process has their fuse kinds before any night."""
    import subprocess
    import sys
    code = ("import cybertron2.engine.day, cybertron2.engine.fuse as F; "
            "assert {'herd', 'split'} <= set(F.SOURCES) & set(F.DETECT); "
            "assert {('herd', 'drive on'), ('herd', 'accompany'), ('split', 'let them go')} <= set(F.CHOICES)")
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-2000:]
