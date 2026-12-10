"""Tests from tests/test_cybertron2_stage2_taking.py that reach inside gear (its own modules, tables or underscore rules), moved into its folder by function with the helpers they need (DA-25 item 5a)."""

import copy
import pytest
from cybertron2.engine import day as DY
from cybertron2.engine import night as N, verbs as V
from cybertron2.engine.features.gear import api as GE
from cybertron2.engine.features.gear import gear as GEM   # gear's own module: names its interface does not give (DA-25 R5)
from cybertron2.engine.here import Here
from cybertron2.engine.features.wild import water as WT
from cybertron2.engine.features.wild.tests.test_cybertron2_water5_river import adults, do, fresh, morning, pulse, river, water   # noqa: F401


def _knows(w, who, tech, level="known"):
    w.s["know"].setdefault(who, {})[tech] = {"level": level, "skill": 1.0, "seen": 0, "wins": 0, "fails": 0, "source": "", "since": 0}


def _give(w, who, item, n):
    w.apply("create", w.s["people"][who]["at"], dst=w.s["people"][who]["hands"], item=item, qty=float(n), why="test")


def _setter(river_w, traps=6):
    w = fresh(river_w)
    node = "Saltwell"
    who = adults(w, node)[0]
    _knows(w, who, "trap in water")
    h = w.s["containers"][w.s["people"][who]["hands"]]                             # the world seeds six (Q-100): start from none
    h["goods"].pop("wicker trap", None)
    (h.get("pieces") or {}).pop("wicker trap", None)
    if traps:
        _give(w, who, "wicker trap", traps)
    return w, node, who, water(w, node), w.s["parcels"][water(w, node)]["name"]


def _sets(w, who):
    return [(k, c) for k, c in sorted(w.s["containers"].items()) if c.get("kind") == "set" and c.get("by") == who]


def _hands(w, who):
    return w.s["containers"][w.s["people"][who]["hands"]]


# ---------------------------------------------------------------------- set from the hands (u2 §3; fault 12)
def test_set_needs_gear_in_hand_and_lays_up_to_six_for_one_unit(river):
    w, node, who, pid, pn = _setter(river, traps=8)
    assert V.cost(Here(w, who), {"do": "set", "what": "wicker traps", "at": pn}) == 1
    r = do(w, who, {"do": "set", "what": "wicker traps", "at": pn})
    assert r.startswith("You set 6 wicker traps") and "You hold 2 more" in r, r
    (cid, c), = _sets(w, who)
    assert GE.laid(c) == {"wicker trap": 6} and len(GEM.laid_pieces(c, "wicker trap")) == 6
    assert c["household"] == w.household_of(who) and c["set"]["state"] == "fishing"
    assert _hands(w, who)["goods"]["wicker trap"] == pytest.approx(2.0)        # gear moved from the hands into the thing
    do(w, who, {"do": "set", "what": "wicker traps", "at": pn})
    r = do(w, who, {"do": "set", "what": "wicker traps", "at": pn})
    assert r.startswith("Refused") and "no wicker traps in hand" in r and "tend T" in r, r   # names the gear standing


# ---------------------------------------------------------------------- two lives and mending (u3 §3; D2-310, D2-329)
def test_lives_in_nights_at_the_calendar_and_in_acts_at_the_factor():
    assert GEM.full_uses("wicker trap") == 20 and GEM.full_uses("gill net") == 25 and GEM.full_uses("set line") == 6
    assert GEM.full_uses("fishing rod") == 14                                       # 210 real acts at 1/15
    assert GEM.life_of("crude tool") == 19 and GEM.life_of("copper tool") == 65 and GEM.life_of("bedroll") == 30
    assert GE.LIVES["gill net"]["rot"][0] == 0.5                                   # about 16 nights in the water (D2-329)


def test_a_piece_wears_by_nights_set_breaks_and_is_brought_home_to_mend(river, monkeypatch):
    w, node, who, pid, pn = _setter(river)
    monkeypatch.setattr(WT, "iced", lambda *a, **k: False)
    do(w, who, {"do": "set", "what": "wicker traps", "at": pn})
    (cid, c), = _sets(w, who)
    for _ in range(3):
        GE.worn_night(w, cid)
    assert all(p["life"] == 17.0 for p in GEM.laid_pieces(w.s["containers"][cid], "wicker trap"))
    ps = [dict(p, life=0.0) if i < 2 else p for i, p in enumerate(GEM.laid_pieces(w.s["containers"][cid], "wicker trap"))]
    w.apply("gear_night", node, cid=cid, field="pieces", value={"wicker trap": ps})
    assert GE.fishing(w.s["containers"][cid]) == 4                                 # a broken piece fishes no more
    r = do(w, who, {"do": "tend", "what": "traps", "at": pn})
    assert "2 are worn past use and want mending: you took them home" in r, r
    assert GE.sound_here(Here(w, who), "wicker trap") == 0 and _hands(w, who)["goods"]["wicker trap"] == pytest.approx(2.0)
    _knows(w, who, "wicker trap")
    _give(w, who, "withies", 1)
    r = do(w, who, {"do": "make", "what": "mend"})
    assert r.startswith("You mended your 2 wicker traps") and "10 more nights set" in r, r
    ps = GEM.pieces(_hands(w, who), "wicker trap", w)
    assert [p["life"] for p in ps] == [10.0, 10.0]                                 # half the full uses back
    assert _hands(w, who)["goods"]["withies"] == pytest.approx(1 - 2 * 0.045)       # a tenth of the materials a piece


def test_gears_named_queries_answer_for_a_set_things_laid_gear_and_broken_pieces(river, monkeypatch):
    """Gear's named queries (DA-24 rule E.2): placed gear, its record before laying, its broken pieces laid and in hand."""
    w, node, who, pid, pn = _setter(river)
    monkeypatch.setattr(WT, "iced", lambda *a, **k: False)
    do(w, who, {"do": "set", "what": "wicker traps", "at": pn})
    (cid, c), = _sets(w, who)
    c = w.s["containers"][cid]
    assert GE.placed(c) and GE.broken_laid(c, "wicker trap") == 0
    assert not GE.placed({"set": {"method": "trap in water"}}) and not GE.placed({})        # an older world's set; no set at all
    assert GE.nothing_laid() == {"gear": {}, "pieces": {}}
    ps = [dict(p, life=0.0) if i < 2 else p for i, p in enumerate(GEM.laid_pieces(c, "wicker trap"))]
    w.apply("gear_night", node, cid=cid, field="pieces", value={"wicker trap": ps})
    assert GE.broken_laid(w.s["containers"][cid], "wicker trap") == 2
    do(w, who, {"do": "tend", "what": "traps", "at": pn})
    assert GE.broken(w, w.s["people"][who]["hands"], "wicker trap") == 2


def test_gears_records_are_checked_against_their_declared_fields(river, monkeypatch):
    """Gear's records' fields declared once (DA-24 rule C, gear/state.py) and checked when a world is loaded: a piece with a field
    missing or of the wrong type, pieces of a good that is not pieced, and laid pieces that are not as many as the laid gear are
    refused, naming the container."""
    from cybertron2.engine.features.gear import state as GST
    w, node, who, pid, pn = _setter(river)
    monkeypatch.setattr(WT, "iced", lambda *a, **k: False)
    do(w, who, {"do": "set", "what": "wicker traps", "at": pn})
    (cid, c), = _sets(w, who)
    GE.check(w.s)                                                                   # as play left it
    assert GE.check is GST.check and set(GST.PIECE) == {"life", "rot", "of", "barked", "torn"}

    def refused(change, says):
        s2 = copy.deepcopy(w.s)
        change(s2["containers"][cid])
        with pytest.raises(ValueError, match=says):
            GE.check(s2)
    refused(lambda c2: c2["set"]["pieces"]["wicker trap"][0].pop("rot"), "has no 'rot'")
    refused(lambda c2: c2["set"]["pieces"]["wicker trap"][0].update(torn=0), "'torn'.*must be bool")
    refused(lambda c2: c2["set"]["pieces"]["wicker trap"].pop(), "5 pieces of 'wicker trap' for 6 laid")
    refused(lambda c2: c2["set"]["pieces"].update(snare=[]), "'snare' has pieces but is not a pieced good")
    refused(lambda c2: c2["set"].update(gear=None), "field 'gear' of its set")


def test_mending_never_gives_back_rot_and_a_rough_failure_spoils_only_the_materials(river):
    w, node, who, pid, pn = _setter(river, traps=1)
    h = _hands(w, who)
    GEM.wear(w, h, "wicker trap", 20)
    h["pieces"]["wicker trap"][0]["rot"] = 0.4
    _knows(w, who, "wicker trap")
    _give(w, who, "withies", 1)
    do(w, who, {"do": "make", "what": "mend"})
    assert h["pieces"]["wicker trap"][0]["rot"] == 0.4 and h["pieces"]["wicker trap"][0]["life"] == 10.0
    GEM.wear(w, h, "wicker trap", 10)
    _knows(w, who, "wicker trap", "rough")
    outs = set()
    for d in range(12):                                                            # at rough, the class's odds
        w.s["day"] = 100 + d
        w.s["today"] = DY.blank_today()
        r = do(w, who, {"do": "make", "what": "mend"})
        outs.add("went wrong" in r)
        if "went wrong" in r:
            assert h["pieces"]["wicker trap"][0]["life"] == 0.0                     # the thing as it was
            break
    assert True in outs


def test_gear_rots_wet_in_the_water_and_a_rotten_piece_is_gone(river):
    w, node, who, pid, pn = _setter(river)
    do(w, who, {"do": "set", "what": "wicker traps", "at": pn})
    (cid, c), = _sets(w, who)
    for _ in range(3):
        GE.rot_night(w)
    rot = GEM.laid_pieces(w.s["containers"][cid], "wicker trap")[0]["rot"]
    assert rot == pytest.approx(3 / (2.0 * w.year_days()), rel=1e-3)               # the wet rate: 2 world years
    ps = [dict(p, rot=0.999) for p in GEM.laid_pieces(w.s["containers"][cid], "wicker trap")]
    w.apply("gear_night", node, cid=cid, field="pieces", value={"wicker trap": ps})
    GE.rot_night(w)
    assert GE.laid(w.s["containers"][cid]) == {} and w.s["containers"][cid]["set"]["lost"]["rotted"] == 6


def test_pieces_move_with_the_goods_most_worn_first(river):
    w, node, who, pid, pn = _setter(river, traps=3)
    h = _hands(w, who)
    GEM.wear(w, h, "wicker trap", 5)
    other = adults(w, node)[1]
    w.apply("transfer", node, src=h and w.s["people"][who]["hands"], dst=w.s["people"][other]["hands"], item="wicker trap", qty=1)
    assert GEM.pieces(_hands(w, other), "wicker trap", w)[0]["life"] == 15.0         # the most worn left first
    assert [p["life"] for p in GEM.pieces(h, "wicker trap", w)] == [20.0, 20.0]


def test_set_gear_is_idle_under_ice_and_setting_is_refused(river, monkeypatch):
    w, node, who, pid, pn = _setter(river, traps=12)
    do(w, who, {"do": "set", "what": "wicker traps", "at": pn})
    monkeypatch.setattr(WT, "iced", lambda w_, p, day=None: True)
    monkeypatch.setattr(WT, "ice", lambda w_, p, day=None: "edges")
    r = do(w, who, {"do": "set", "what": "wicker traps", "at": pn})
    assert r.startswith("Refused") and "are ice" in r, r
    (cid, c), = _sets(w, who)
    pulse(w, node, kind="eel", n=800.0)
    N.night(w)
    c = w.s["containers"][cid]
    assert c["set"]["state"] == "idle" and not any(q > 0 for q in c["goods"].values())
    assert all(p["life"] == 19.0 for p in GEM.laid_pieces(c, "wicker trap"))       # its nights still run
