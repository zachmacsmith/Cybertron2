"""Tests from tests/test_cybertron2_stage2_taking.py that reach inside wild (its own modules, tables or underscore rules), moved into its folder by function with the helpers they need (DA-25 item 5a)."""

import copy
import pytest
from cybertron2.engine import knowledge as KN
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.features.wild import runs as RU, water as WT
from test_cybertron2_water5_river import adults, do, fresh, morning, pulse, river, water   # noqa: F401
from cybertron2.engine.features.wild import riverside as WRS
from cybertron2.engine.features.wild import conditions as WCN


# ---------------------------------------------------------------------- the shallows (u1 §2; D2-316, D2-317)
def test_shallows_seeded_on_every_water_and_fen_parcel_by_water_type(river):
    w = fresh(river)
    for pid, p in w.s["parcels"].items():
        if p["cover"] in ("water", "fen"):
            t = WT.water_type(w, pid)
            assert p["res"]["shallows"]["K"] == pytest.approx(WT.SHALLOWS["K"][t] * p["size"]), (pid, t)
        else:
            assert "shallows" not in p["res"]


def test_shallows_renew_by_season_and_not_under_ice():
    r = {"S": 0.5, "K": 10.0}
    s = dict(r)
    for _ in range(20):
        s["S"] = WT.renew(s, "summer", False)
    assert s["S"] > 5.0                                                            # back above half in about 20 summer nights
    s = dict(r)
    for _ in range(15):
        s["S"] = WT.renew(s, "winter", False)
    assert s["S"] < 1.0
    assert WT.renew(r, "summer", True) == 0.5                                      # nothing under ice


def test_the_edge_draws_the_shallows_and_is_refused_only_when_stripped_with_no_run(river, monkeypatch):
    monkeypatch.setattr(WT, "iced", lambda *a, **k: False)
    monkeypatch.setattr(WT, "ice", lambda *a, **k: "open")
    w = fresh(river)
    node = "Saltwell"
    pid = water(w, node)
    who = adults(w, node)[0]
    S0 = w.s["parcels"][pid]["res"]["shallows"]["S"]
    r = do(w, who, {"do": "gather", "what": "fish by hand", "at": w.s["parcels"][pid]["name"]})
    assert "shallows" in r and w.s["parcels"][pid]["res"]["shallows"]["S"] <= S0, r
    w.s["parcels"][pid]["res"]["shallows"]["S"] = 0.0
    r = do(w, who, {"do": "gather", "what": "fish by hand", "at": w.s["parcels"][pid]["name"]})
    assert r.startswith("Refused") and "fished out for now, and nothing is running" in r and "no fish" not in r, r
    assert KN.resolve("fish", "gather", packs=w.packs) is None                                    # "fish" names no one way (u2 §4.6)


def test_the_pinch_by_water(river):
    w = fresh(river)
    pid = water(w, "Saltwell")
    assert WT.pinch(w, pid) in (0.3, 0.1)
    from test_cybertron2_water5_river import put_weir
    put_weir(w, "Saltwell", gap="shut")
    assert WT.pinch(w, pid) == 1.0                                                 # below a shut weir the fish crowd the gap


# ---------------------------------------------------------------------- the ice (u1 §4)
@pytest.mark.parametrize("run,river_ice,big_ice", [(0, "open", "open"), (1, "edges", "open"), (2, "edges", "edges"),
                                                   (4, "over", "edges"), (5, "over", "over")])
def test_ice_by_water_type(river, monkeypatch, run, river_ice, big_ice):
    w = fresh(river)
    monkeypatch.setattr(WCN, "frozen_run", lambda w_, node, day=None, most=6: run)
    pid = water(w, "Saltwell")
    monkeypatch.setattr(WT, "_big_stretch", lambda w_, node: False)
    assert WT.ice(w, pid) == river_ice
    monkeypatch.setattr(WT, "_big_stretch", lambda w_, node: True)
    assert WT.ice(w, pid) == big_ice


def test_eels_are_held_at_an_iced_stretch_and_salmon_pass_under_edge_ice(river):
    w = fresh(river)
    from cybertron2.engine.features.wild import api as WL, layer as WLY   # the wild's day from its layer (not on its interface)
    m = WL.model(w)
    st = copy.deepcopy(w.s["wild"]["state"])
    d = WLY.eco_day(w)
    g = "v:Saltwell"
    st["runs"]["pulses"] = [{"k": "eel", "g": g, "d": d, "n": 50.0, "dir": "down"},
                            {"k": "salmon", "g": g, "d": d, "n": 20.0, "dir": "up", "to": g}]
    RU.advance(m, st, d, {}, None, iced={g: "edges"})
    held = [p for p in st["runs"]["pulses"] if p["g"] == g and p["d"] == d + 1]
    assert any(p["k"] == "eel" and p["n"] == 50.0 for p in held)                   # the eels wait for an open night
    assert not any(p["k"] == "salmon" and p["d"] == d + 1 and p["g"] == g for p in held)   # the salmon go on under the edges


# ---------------------------------------------------------------------- the fen (u1 §6)
def test_a_fen_beside_the_river_meets_half_the_run_and_one_away_none(river):
    w = fresh(river)
    fens = [p for p, x in w.s["parcels"].items() if x["cover"] == "fen" and x["node"] == "Saltwell"]
    reach = {p: WT.run_reach(w, p) for p in fens}
    beside = [p for p in fens if any(WRS._river_parcel(w, q) for q in w.s["parcels"][p]["adj"])]
    for p in fens:
        assert reach[p] == (0.5 if p in beside else 0.0)
    assert WT.run_reach(w, water(w, "Saltwell")) == 1.0
    assert WT.fen_wreck("flood") == 0.05 and WT.fen_wreck("spate") == 0.02


# ---------------------------------------------------------------------- the willow (u3 §1.1)
def test_willow_on_the_fen_and_the_banks_and_cut_withies_draws_it(river):
    w = fresh(river)
    fen = next(p for p, x in w.s["parcels"].items() if x["cover"] == "fen" and x["node"] == "Saltwell")
    assert w.s["parcels"][fen]["res"]["willow"]["K"] == 60.0 * w.s["parcels"][fen]["size"]
    who = adults(w, "Saltwell")[0]
    S0 = w.s["parcels"][fen]["res"]["willow"]["S"]
    r = do(w, who, {"do": "gather", "what": "cut withies", "at": w.s["parcels"][fen]["name"]})
    assert "withies" in r and w.s["parcels"][fen]["res"]["willow"]["S"] < S0, r
    from cybertron2.engine.features.wild import willow as WI
    res = {"S": 2.0, "K": 50.0, "K0": 60.0}
    assert WI.renew(res, {"first_spring": False}) == 2.0
    assert WI.renew(res, {"first_spring": True}) == pytest.approx(51.0)            # back to K in spring, K mending a tenth


# ---------------------------------------------------------------------- the water-only runs world (D2-316; D2-330 C5)
def test_the_runs_world_is_water_only_with_small_resident_fish_shallows_and_seeded_traps():
    w = World(load_spec("cybertron2/specs/nutrition/runs_high.yaml"))
    isel = next(p for p, x in w.s["parcels"].items() if x["name"] == "the Isel")
    assert 0 < w.s["parcels"][isel]["res"]["fish"]["K"] <= 10.0 and w.s["parcels"][isel]["res"]["shallows"]["K"] > 0
    fen = next(p for p, x in w.s["parcels"].items() if x["cover"] == "fen")
    assert w.s["parcels"][fen]["res"]["shallows"]["K"] == WT.SHALLOWS["K"]["fen"] * w.s["parcels"][fen]["size"]
    setters = [n for n, k in w.s["know"].items() if (k.get("trap in water") or {}).get("level") in ("capable", "known")
               and w.s["people"][n]["stage"] == "adult"]
    assert setters and all(w.goods(w.hands(n)).get("wicker trap") == 6 for n in setters)
    assert all("wicker trap" in w.s["know"][n] for n in setters)
    assert any(w.goods(w.hands(n)).get("gill net") == 1 for n in setters)          # the weir's expert's net
