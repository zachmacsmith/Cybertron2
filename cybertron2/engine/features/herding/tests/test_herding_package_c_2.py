"""Tests from tests/test_cybertron2_package_c.py that reach inside herding (its own modules, tables or underscore rules), moved into its folder by function with the helpers they need (DA-25 item 5a)."""

import copy
from cybertron2.engine import day as DY
from cybertron2.engine import fuse as FUS, night as N
from cybertron2.engine.features.roads import roads as RD
from cybertron2.engine import verbs as V
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.features.herding import state as HOS
from cybertron2.engine.features.herding import api as HG
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.features.farming import state as FMA


SPEC = load_spec("cybertron2/specs/valley_s5.yaml")


def world(roads=None, **patch):
    s = copy.deepcopy(SPEC)
    if roads is not None:
        s["roads"] = roads
    s.update(patch)
    w = World(s)
    w.s["today"] = DY.blank_today()
    return w


def oxen(n):
    """The valley's cattle with n oxen among them, as the world is written (D2-63: herds by role)."""
    h = dict(SPEC["herds"]["cattle"])
    h.update(cows=h.pop("count"), oxen=n)
    return {**SPEC["herds"], "cattle": h}


def do(w, who, **a):
    return V.do(Here(w, who), Mind(w, who), a).text


def next_day(w):
    w.s["day"] += 1
    w.s["events"] = []
    w.s["today"] = DY.blank_today()
    DY.dawn(w)


def depart(w, who, to, **choices):
    w.s["today"].setdefault("travel", {})[who] = to
    if choices:
        w.s["today"].setdefault("travel_choices", {})[who] = choices


# ---------------------------------------------------------------------- C2: the parcel graph (D2-114 to D2-116)
BF = load_spec("cybertron2/specs/barleyfield_a.yaml")


def barleyfield(**patch):
    s = copy.deepcopy(BF)
    s.update(patch)
    w = World(s)
    w.s["today"] = DY.blank_today()
    return w


# ---------------------------------------------------------------------- C3 to C6: fences, wandering, roads, splitting
def _fence(w, pid, kind="wood", level=2, gate="shut"):
    w.s["parcels"][pid]["fence"] = {"kind": kind, "units": 99.0, "level": level, "built": True, "gate": gate, "mend": 0.0, "pending": {}}


def _escapes(w, hid, days, **h):
    """Over many days, how often the herd leaves its parcel (each day from the same state)."""
    from cybertron2.engine.features.herding import herds as HD
    start = dict(w.s["herds"][hid])
    out = 0
    for d in range(days):
        w.s["herds"][hid] = {**start, **h}
        w.s["day"] = 10 + d
        HD.wander(w, hid, {"herds": []})
        out += w.s["herds"][hid].get("parcel") != start["parcel"]
    w.s["herds"][hid] = start
    return out / days


def test_a_fenced_pasture_holds_its_herd_at_the_fences_odds_and_an_opened_gate_lets_it_out():
    w = barleyfield()
    w.s["parcels"]["bf_pasture"]["res"]["grass"]["S"] = 0.0                       # bare: they want to go
    _fence(w, "bf_pasture", "wood")
    assert 0.24 < _escapes(w, "cattle", 600, hungry=2) < 0.36                       # wood: 0.3 a day (D2-130)
    _fence(w, "bf_pasture", "stone")
    assert _escapes(w, "cattle", 600, hungry=2) < 0.09                              # stone: 0.05
    w.s["day"] = 3
    who = "Bennet"
    assert V.cost(Here(w, who), {"do": "work", "what": "open the gate", "at": "the Common"}) == 0
    r = do(w, who, do="work", what="open the gate", at="the Common")
    assert r.startswith("You opened the gate"), r
    assert any(e["kind"] == "gate" and e["actor"] == who for e in w.s["events"])     # seen by whoever is about (D2-132)
    assert _escapes(w, "cattle", 50, hungry=2) > 0.95


def test_a_hungry_unherded_herd_crosses_several_parcels_and_tramples_a_field_while_a_fed_one_stays():
    from cybertron2.engine.features.herding import herds as HD
    w = barleyfield()
    w.s["day"] = 3                                                                  # the barley in North Field is ripe
    w.s["parcels"]["bf_pasture"]["res"]["grass"]["S"] = 0.0
    HOS.hunger(w, w.s["herds"]["cattle"]["node"], "cattle", 2)
    before = FMA.field(w.s, "north_field")["crop"]["left"]
    way = HD.wander(w, "cattle", {"herds": []})
    assert len(way) >= 2 and w.s["herds"]["cattle"]["parcel"] == "north_field"
    c = FMA.field(w.s, "north_field")["crop"]
    assert abs(before - c["left"] - before * 0.01 * 8) < 0.01 and c["trampled"]["by"] == "cattle"   # 1% a head (D2-123)
    w2 = barleyfield()
    FMA.field(w2.s, "north_field")["crop"]["ripe_day"] = 60
    assert _escapes(w2, "cattle", 100, hungry=0) < 0.25                             # fed on good pasture: mostly stays (D2-123)


def test_a_found_herd_taken_along_arrives_with_the_party_and_is_held_by_the_taker(monkeypatch):
    from cybertron2.engine.features.herding import herds as HD
    w = world(roads=[["millbrook", "ashwood", 1, {"terrain": "plain"}]])
    rid = "road:millbrook-ashwood"
    HD.onto_road(w, "cattle", rid, "millbrook", {"herds": []})
    monkeypatch.setattr(RD.TH, "eye", lambda w, n, on="things": 3.0)
    depart(w, "Simkin", "millbrook")                                                # from Ashwood
    N.departures(w, w.s["today"])
    RD.night(w, w.s["today"])
    woke = FUS.plan(w, w.s["today"])
    assert woke["Simkin"]["events"][0]["kind"] == "herd"
    FUS.answer(w, w.s["today"], "Simkin", woke["Simkin"], {"actions": [{"do": "accompany"}]})
    assert w.s["herds"]["cattle"]["with"] == "Simkin"
    assert any(c["claimant"] in ("Simkin", w.household_of("Simkin")) and c["grounds"] == "found" for c in w.claims_on(("herd", "cattle")))
    next_day(w)
    assert w.at("Simkin") == "millbrook" and w.s["herds"]["cattle"]["node"] == "millbrook" and w.s["herds"]["cattle"]["parcel"]


def test_twenty_head_split_about_a_tenth_a_day_with_one_drover_almost_never_with_two_and_shares_peak_near_a_quarter():
    import random
    from cybertron2.engine.features.herding import herds as HD
    assert abs(HD.split_chance(20, 10) - 0.1) < 1e-9 and HD.split_chance(20, 20) == 0.01           # D2-128
    rng = random.Random(7)
    xs = [HD.share(rng) for _ in range(20000)]
    bins = [sum(a < x <= b for x in xs) / len(xs) for a, b in ((0, 1 / 16), (1 / 16, 1 / 8), (1 / 8, 1 / 5), (1 / 5, 1 / 3), (1 / 3, 1 / 2))]
    assert max(xs) <= 0.5 and 0.40 < bins[3] < 0.50 and 0.20 < bins[2] < 0.28 and bins[0] < 0.05      # D2-131
    w = world()
    h = w.s["herds"]["cattle"]
    h.update(cows=20, oxen=0, bulls=0, young=0, count=20, with_=None)
    splits = 0
    for d in range(300):
        w.s["day"] = d
        w.s["herds"] = {"cattle": dict(h)}
        splits += bool(HD.split(w, "cattle", {"herds": []}, drove=1))
    assert 0.06 < splits / 300 < 0.15


def test_a_trampled_field_shows_it_after_the_beasts_have_gone_home():
    from cybertron2.engine import perceive as PC
    from cybertron2.engine.features.herding import herds as HD
    w = barleyfield()
    w.s["day"] = 3
    w.s["parcels"]["bf_pasture"]["res"]["grass"]["S"] = 0.0
    HOS.hunger(w, w.s["herds"]["cattle"]["node"], "cattle", 2)
    HD.wander(w, "cattle", {"herds": []})
    assert FMA.field(w.s, "north_field")["crop"]["trampled"]["day"] == 3
    texts = [f["text"] for f in PC.facts(Here(w, "Ancel"))]
    assert any("hoof-marks and flattened barley in North Field" in t for t in texts)


# ---------------------------------------------------------------------- the pack ox (D2-135, D2-136)
def test_a_pack_ox_carries_100_goes_with_its_leader_grazes_or_eats_hay_and_comes_in_with_it():
    from cybertron2.engine.features.herding import herds as HD
    w = world(roads=[["millbrook", "ashwood", 2, {"terrain": "woodland", "stretches": {2: {"terrain": "farmland"}}}]], herds=oxen(2))
    holder = w.claims_on(("herd", "cattle"))[0]["claimant"]
    lead = next(n for n in w.living() if w.at(n) == "millbrook" and holder in (n, w.household_of(n)) and w.s["people"][n]["stage"] == "adult")
    g = w.s["containers"][w.hands(lead)]["goods"]
    g.update(harness=1.0, hay=2.0, grain=40.0)
    assert do(w, lead, do="travel", to="ashwood").startswith("Refused")               # 40 grain is too heavy on foot
    oxen_before = w.s["herds"]["cattle"]["oxen"]
    r = do(w, lead, do="travel", to="ashwood", lead="the cattle")
    assert r.startswith("You set off"), r
    N.departures(w, w.s["today"])
    ox = next(hid for hid, h in w.s["herds"].items() if h.get("pack"))
    assert w.s["herds"]["cattle"]["oxen"] == oxen_before - 1 and w.s["herds"][ox]["with"] == lead
    assert HG.capacity(w, lead) == 100                                         # a pack ox about 100 kg (basis §5, W-97)
    RD.night(w, w.s["today"])                                                       # woodland: no grass, so 1 hay
    assert abs(w.goods(w.hands(lead))["hay"] - 1.0) < 1e-9
    next_day(w)
    w.s["today"] = DY.blank_today()
    RD.night(w, w.s["today"])                                                       # farmland: it grazes
    assert abs(w.goods(w.hands(lead))["hay"] - 1.0) < 1e-9
    next_day(w)
    assert w.at(lead) == "ashwood" and w.s["herds"][ox]["node"] == "ashwood" and w.s["herds"][ox]["with"] == lead   # still led
    assert HG.capacity(w, lead) == 100                                         # a pack ox about 100 kg (basis §5, W-97) and any("Leading:" in x for x in VI.turn(Here(w, lead), Mind(w, lead)).split("\n"))
    rec = {}
    HD.night(w, rec)                                                                # held: it does not wander off
    assert w.s["herds"][ox]["with"] == lead
    assert do(w, lead, do="travel", to="millbrook", lead="the cattle").startswith("You set off")   # it goes on with its leader
    N.departures(w, w.s["today"])
    assert w.s["herds"][ox]["node"] in w.s["roads"] and sum(1 for h in w.s["herds"].values() if h.get("pack")) == 1


def test_a_led_ox_is_let_go_when_turned_out_or_left_behind():
    from cybertron2.engine.features.herding import herds as HD
    w = world(roads=[["millbrook", "ashwood", 1, {"terrain": "farmland"}]], herds=oxen(2))
    holder = w.claims_on(("herd", "cattle"))[0]["claimant"]
    lead = next(n for n in w.living() if w.at(n) == "millbrook" and holder in (n, w.household_of(n)) and w.s["people"][n]["stage"] == "adult")
    w.s["containers"][w.hands(lead)]["goods"]["harness"] = 1.0
    do(w, lead, do="travel", to="ashwood", lead="the cattle")
    N.departures(w, w.s["today"])
    ox = next(hid for hid, h in w.s["herds"].items() if h.get("pack"))
    next_day(w)
    pasture = next(p["name"] for p in w.s["parcels"].values() if p["node"] == "ashwood" and p["cover"] in ("meadow", "pasture"))
    assert do(w, lead, do="drive", thing=w.s["herds"][ox]["name"], to=pasture).startswith("You drove")
    assert not w.s["herds"][ox].get("with") and HG.capacity(w, lead) < 60                 # turned out: an ordinary herd now
    w2 = world(roads=[["millbrook", "ashwood", 1, {"terrain": "farmland"}]], herds=oxen(2))
    w2.s["containers"][w2.hands(lead)]["goods"]["harness"] = 1.0
    do(w2, lead, do="travel", to="ashwood", lead="the cattle")
    N.departures(w2, w2.s["today"])
    ox2 = next(hid for hid, h in w2.s["herds"].items() if h.get("pack"))
    next_day(w2)
    w2.s["today"] = DY.blank_today()
    depart(w2, lead, "millbrook")                                                     # sets off without it
    N.departures(w2, w2.s["today"])
    HD.night(w2, {})
    assert not w2.s["herds"][ox2].get("with") and w2.s["herds"][ox2]["node"] == "ashwood"   # left there
