"""Tests from tests/test_cybertron2_package_c.py that reach inside roads (its own modules, tables or underscore rules), moved into its folder by function with the helpers they need (DA-25 item 5a)."""

import copy
from cybertron2.engine import day as DY
from cybertron2.engine import agreements as AG, fuse as FUS, night as N
from cybertron2.engine.features.roads import roads as RD
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.owners import people as PE


SPEC = load_spec("cybertron2/specs/valley_s5.yaml")


def world(roads=None, **patch):
    s = copy.deepcopy(SPEC)
    if roads is not None:
        s["roads"] = roads
    s.update(patch)
    w = World(s)
    w.s["today"] = DY.blank_today()
    return w


def next_day(w):
    w.s["day"] += 1
    w.s["events"] = []
    w.s["today"] = DY.blank_today()
    DY.dawn(w)


def depart(w, who, to, **choices):
    w.s["today"].setdefault("travel", {})[who] = to
    if choices:
        w.s["today"].setdefault("travel_choices", {})[who] = choices


# ---------------------------------------------------------------------- C1: the Q-20 changes
def test_a_road_with_no_terrain_gets_one_and_parties_meet_on_it_but_a_bare_road_holds_nothing(monkeypatch):
    monkeypatch.setitem(RD.TERRAIN["farmland"], "meet", 1.0)
    w = world(roads=[["millbrook", "ashwood", 1]])
    r = w.s["roads"]["road:millbrook-ashwood"]
    assert r["terrain"] == "farmland" and RD.active(r)                                  # D2-122
    depart(w, "Edric", "ashwood")
    depart(w, "Simkin", "millbrook")
    N.departures(w, w.s["today"])
    RD.night(w, w.s["today"])
    assert len(w.s["today"]["road"]["meetings"]) == 1
    w2 = world(roads=[["millbrook", "ashwood", 1, {"bare": True}]])
    assert not RD.active(w2.s["roads"]["road:millbrook-ashwood"])
    depart(w2, "Edric", "ashwood")
    depart(w2, "Simkin", "millbrook")
    N.departures(w2, w2.s["today"])
    RD.night(w2, w2.s["today"])
    assert w2.s["today"]["road"]["meetings"] == [] and not w2.s["people"]["Edric"]["transit"].get("notices")


def test_crossing_parties_meet_on_either_stretch_three_times_as_often_at_the_ford():
    w = world(roads=[["millbrook", "ashwood", 2, {"terrain": "plain", "stretches": {2: {"landmarks": ["ford"]}}}]])
    n = {1: 0, 2: 0}
    for i in range(3000):
        n[RD.meeting_stretch(w, "road:millbrook-ashwood", 1, 2, f"a{i}", "b")] += 1
    assert 2.5 < n[2] / n[1] < 3.6                                                       # D2-121


def test_a_promise_made_in_a_meeting_is_an_open_agreement_settled_later_at_a_node(monkeypatch):
    monkeypatch.setitem(RD.TERRAIN["woodland"], "meet", 1.0)
    w = world(roads=[["millbrook", "ashwood", 1, {"terrain": "woodland"}]])
    w.s["containers"][w.hands("Edric")]["goods"].update({"timber": 3.0})
    w.s["containers"][w.hands("Simkin")]["goods"]["coin"] = 0.0
    depart(w, "Edric", "ashwood")
    depart(w, "Simkin", "millbrook")
    N.departures(w, w.s["today"])
    RD.night(w, w.s["today"])
    woke = FUS.plan(w, w.s["today"])
    e = woke["Edric"]["events"][0]
    _, offers = AG.meeting_talk(w, e, {"Edric": {"offers": [{"to": "Simkin", "give": "1 timber", "get": "2 coin by day 6"}]}})
    oid = offers[0].split(":")[0]
    assert w.s["offers"][oid]["node"] == "road:millbrook-ashwood"                         # the road is the place (D2-120)
    FUS.answer(w, w.s["today"], "Simkin", woke["Simkin"], {"actions": [{"do": "accept", "offer": oid}, {"do": "go on"}]})
    assert w.goods(w.hands("Simkin"))["timber"] == 1.0
    ag = next(a for a in w.s["agreements"].values() if a.get("offer") == oid)
    assert ag["status"] == "open" and ag["node"] == "road:millbrook-ashwood"
    assert any("2 coin to Edric, by day 6" in x for x in AG.lines(Here(w, "Simkin", transit=True), Mind(w, "Simkin")))
    N.night(w)
    assert not w.s["offers"][oid]["open"]                                                # offers on the road close when the meeting ends
    for d in range(2, 7):                                                                # Simkin at Millbrook, Edric at Ashwood: no path
        next_day(w)
        AG.settle(w)
    leg = next(l for l in ag["legs"] if l.get("item") == "coin")
    assert leg["arrears"] == 2.0                                                          # due on day 6, nobody to pay: in arrears
    PE.placed(w.s, "Edric", w.at("Simkin"))                                         # Edric comes to Millbrook
    w.s["containers"][w.hands("Simkin")]["goods"]["coin"] = 5.0
    next_day(w)
    AG.settle(w)
    assert ag["status"] == "done" and w.goods(w.hands("Edric")).get("coin", 0) >= 2.0
