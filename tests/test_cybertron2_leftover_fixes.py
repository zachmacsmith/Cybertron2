"""Leftovers 13 to 18 (docs/review/41_architecture/leftovers.md; WA-9): a road pick-up counts a carried infant; a gift's top-up
leaves what the household's book holds back; a rule's list of acts it may not do names only verbs; the evening's acts
are the free acts and trying; one grain list."""
import contextlib
import io

import pytest

from cybertron2.engine import day as DY

from cybertron2.engine import book as BK, evening as EVN, things as TH, verbs as V
from cybertron2.engine.features.stores import api as SR
from cybertron2.engine.features.roads import roads as RD
from cybertron2.engine.features.life import life as LFM   # life's own module: its load reads its carried_weight
from cybertron2.engine.data import EDIBLE, ITEMS
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.owners import people as PE
from cybertron2.engine.features.herding import api as HG


@pytest.fixture()
def eel():
    with contextlib.redirect_stdout(io.StringIO()):
        w = World(load_spec("cybertron2/specs/nutrition/eelmouth.yaml"))
    w.s["today"] = DY.blank_today()
    return w


def test_a_road_pick_up_counts_a_carried_infant(eel, monkeypatch):
    road = sorted(eel.s["roads"])[0]
    n = next(n for n, a in sorted(eel.s["people"].items()) if a.get("sex") == "f" and a.get("alive"))
    eel.s["containers"][eel.hands(n)]["goods"] = {}
    PE.placed(eel.s, n, road)                                              # on the road, where the thing lies
    eel.s["containers"]["thing:test"] = {"kind": TH.KINDS[0], "node": road, "stretch": 1, "goods": {"timber": 50.0}, "wear": {}}
    e = {"thing": "thing:test", "road": road}
    cap = HG.capacity(eel, n, eel.s["roads"][road].get("track", False))
    monkeypatch.setattr(LFM, "carried_weight", lambda w, name: cap if name == n else 0.0)  # an infant that fills her carrying (life's load reads it)
    assert RD._ch_take(eel, eel.s["today"], n, e, {}) == "You could carry nothing more."
    monkeypatch.setattr(LFM, "carried_weight", lambda w, name: 0.0)
    assert RD._ch_take(eel, eel.s["today"], n, e, {}).startswith("You took")


def test_a_gift_topped_up_from_the_stores_leaves_what_the_book_holds_back(eel):
    for m in eel.members("Marsh"):
        eel.s["containers"][eel.hands(m)]["goods"] = {k: v for k, v in eel.goods(eel.hands(m)).items() if k not in EDIBLE}
    home = Here(eel, "Peter").homes_here()[0]
    eel.s["containers"][eel.s["buildings"][home]["stock"]]["goods"]["grain"] = 40.0
    BK.act(Here(eel, "Peter"), {"rule": "keep", "goods": "grain", "at least": 50, "words": "keep the seed grain"})
    r = V.do(Here(eel, "Peter"), Mind(eel, "Peter"), {"do": "give", "to": "Nichola", "item": "grain", "qty": 5})
    assert r.startswith("Refused") and "only 0 grain to give" in r, r
    assert eel.goods(eel.s["buildings"][home]["stock"])["grain"] == 40.0


def test_a_rules_list_of_acts_it_may_not_do_names_only_verbs():
    """'offer' was listed and is no verb; move, fire and set stay off it: verbs.cost charges for what they carry or tend."""
    assert all(v in V.VERB for v in BK.FREE_OR_TRAVEL)
    assert not {"move", "fire", "set"} & set(BK.FREE_OR_TRAVEL)


def test_the_evenings_acts_are_the_free_acts_and_trying():
    assert set(EVN.NIGHT_VERBS) == set(V.FREE) | {"try"}


def test_one_grain_list_of_real_goods():
    assert all(g in ITEMS for g in SR.GRAINS)
    assert BK.KIND_GOODS["grain"] == SR.GRAINS == SR.SPACES["granary"]["suits"]
    assert all(g in ITEMS for g in SR.DRY)
