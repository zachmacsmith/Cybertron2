"""Brief 5 §4 (proposals/river_and_water.md, D2-209): the wildfowl pushed by cold onto open water, the beaver's dam and the heronry's
take, on 37.2's lake world (cybertron2/specs/water/lake.yaml: Meresby on its mere, Meresby Water), with the frost, the sites
and the stocks set by hand where a test needs them; and the generated fixture (no water at s1) for worlds the push leaves as before."""
import copy

import pytest
import yaml

from cybertron2.engine import day as DY

from cybertron2.engine import night as N
from cybertron2.engine.features.wild import layer as WL
from cybertron2.engine.data import TECHNIQUES
from cybertron2.engine.world import World
from cybertron2.engine.features.wild.kinds import OPEN_WATER, PUSHED, SITES
from tests.test_cybertron2_wild import _do, build, generated  # noqa: F401
from cybertron2.engine.features.wild import conditions as WCN
from cybertron2.engine.features.wild import sites as WSI

NODE = "Meresby"
WINTER = 14                                                     # the lake world starts on summer's 4th day of 8: day 14 is winter


@pytest.fixture(scope="module")
def lake():
    return yaml.safe_load(open("cybertron2/specs/water/lake.yaml"))


def _world(lake, netters=0, skill=5.0, keep=1):
    s = copy.deepcopy(lake)
    hh = next(a["household"] for a in s["agents"].values())
    s["agents"] = dict(list(sorted(s["agents"].items()))[:keep])
    s["agents"].update({f"N{i}": {"household": hh, "stage": "adult", "sex": "m", "at": NODE,
                                  "knows": {"net": {"level": "known", "skill": skill}}} for i in range(netters)})
    return World(s)


def _places(w):
    """The places a test needs, found in the world: the village's fish water (the mere's first parcel; its stock is the mere's,
    D2-229) and a wood off the water."""
    P = w.s["parcels"]
    ours = sorted(pid for pid, p in P.items() if p["node"] == NODE)
    water = next(pid for pid in ours if P[pid]["cover"] == "water" and "fish" in P[pid]["res"])   # the mere's water parcel
    wood = next(pid for pid in ours if P[pid]["cover"] == "forest" and WCN.at_water(w, pid) is None)
    return {"water": water, "wood": wood, "name": P[water]["name"]}


def _lodge(w, pl):
    """A lodge's parcel beside the water (of the lodge's covers) and the meadow and pasture its dam would flood. The remade lake
    world (floodplains, D2-226) has only fen beside the mere, so the first land beside it is set by hand as a meadow if need be."""
    P = w.s["parcels"]
    grassy = lambda q: P[q]["cover"] in SITES["lodge"]["dam"]["floods"]["covers"] and "grass" in P[q]["res"]
    side = [q for q in sorted(P[pl["water"]]["adj"]) if q in P and P[q]["node"] == NODE and P[q]["cover"] != "water"]
    lodge = next((q for q in side if P[q]["cover"] in SITES["lodge"]["where"]["covers"] and any(grassy(x) for x in [q] + list(P[q]["adj"]))),
                 None)
    if lodge is None:
        lodge = side[0]
        P[lodge]["cover"] = "meadow"
        P[lodge]["res"].setdefault("grass", {"S": 10.0, "K": 10.0, "r": 0.3})
    flooded = sorted(x for x in [lodge] + list(P[lodge]["adj"]) if x in P and grassy(x))
    return {**pl, "lodge": lodge, "flooded": flooded}


def _no_frost(monkeypatch):
    """The real weather pinned mild: no hard night anywhere (no hard winter, no great freeze)."""
    monkeypatch.setattr(WCN, "_frozen_day", lambda w, node, d: False)


def _frost(monkeypatch, day, n):
    """The last n days up to `day` frozen hard at every node, and no others."""
    monkeypatch.setattr(WCN, "_frozen_day", lambda w, node, d: day - n < d <= day)


def _areas(w):
    m = WL.model(w)
    land = w.s["wild"]["land"]
    hi = WCN._home_i(w, m, NODE)
    ri = next(i for i, a in enumerate(m.ids) if land["areas"][a].get("node") == NODE and land["areas"][a]["kind"] == "ring")
    return m, hi, ri


def _fowl(w, density=60.0):
    m = WL.model(w)
    for i, a in enumerate(m.ids):
        if w.s["wild"]["land"]["areas"][a].get("node") == NODE:
            w.s["wild"]["state"]["pop"]["wildfowl"][i] = density


# ---------------------------------------------------------------------------------------------------------- the fowl and the freeze
def test_the_lake_world_sits_its_village_on_the_mere(lake):
    w = _world(lake)
    m, hi, ri = _areas(w)
    home, ring = WCN._water_parts(m, hi), WCN._water_parts(m, ri)
    assert home["lake"] > 0 and ring["lake"] > 0                                    # the mere on the village's own land
    assert ring["small"] > 0                                                         # and small waters beside it
    pl = _places(w)
    assert WCN.at_water(w, pl["water"]) == "water" and WCN.at_water(w, pl["wood"]) is None


def test_frost_freezes_the_small_waters_first_and_the_lake_last(lake, monkeypatch):
    w = _world(lake)
    w.s["day"] = WINTER
    m, hi, ri = _areas(w)
    h = OPEN_WATER["hold"]
    most = PUSHED["wildfowl"]["most"]

    def at(n, cap=None):
        _frost(monkeypatch, WINTER, n)
        if cap is not None:
            monkeypatch.setitem(PUSHED, "wildfowl", {**PUSHED["wildfowl"], "most": cap})
        out = tuple(WCN.open_water(w, m, i, NODE, kind="wildfowl") for i in (hi, ri))
        monkeypatch.setitem(PUSHED, "wildfowl", {**PUSHED["wildfowl"], "most": most})
        return out
    assert at(0) == (1.0, 1.0)                                                      # no frost: as before
    for n in range(1, h["lake"] + 1):                                               # the mere open: crowded on it
        assert all(1.0 < x <= most for x in at(n)), (n, at(n))
    assert at(h["lake"] + 1) == (0.0, 0.0)                                          # a long freeze: all of it frozen over
    free = [at(n, cap=1e9)[1] for n in range(1, h["lake"] + 1)]                     # uncapped: the open water shrinks as the
    assert free[h["small"]] > free[h["small"] - 1]                                  # small waters freeze first,
    if WCN._water_parts(m, ri)["big river"] > 0:                                     # then the big river, where the ring has
        assert free[h["big river"]] > free[h["big river"] - 1]                      # one (the remade mere has none, D2-226),
    assert free[h["lake"] - 1] == free[max(h["small"], h["big river"])]              # and the mere holds longest


def test_only_a_pushed_kind_at_the_water_is_crowded(lake, monkeypatch):
    w = _world(lake)
    w.s["day"] = WINTER
    m, hi, ri = _areas(w)
    _frost(monkeypatch, WINTER, 1)
    pl = _places(w)
    assert WCN.pushed(w, m, NODE, pl["water"], "wildfowl", hi) > 1.0
    assert WCN.pushed(w, m, NODE, pl["wood"], "wildfowl", hi) == 1.0                 # off the water: as before
    assert WCN.pushed(w, m, NODE, pl["water"], "eel", hi) == 1.0                     # not a kind the cold pushes


def test_worlds_without_water_are_as_before(generated, monkeypatch):  # noqa: F811
    w = build(generated, history=1)
    m = WL.model(w)
    land = w.s["wild"]["land"]
    dry = [i for i, a in enumerate(m.ids) if land["areas"][a].get("node") == "s1" and float(m.f["water"][i]) <= 1e-9]
    assert dry
    for n in (1, 3, 7):
        _frost(monkeypatch, w.d, n)
        assert all(WCN.open_water(w, m, i, "s1", kind="wildfowl") == 1.0 for i in dry)
        assert all(WCN.pushed(w, m, "s1", pid, "wildfowl", i) == 1.0 for i in dry for pid, p in w.s["parcels"].items() if p["node"] == "s1")
    # s1 now has a floodplain meadow by water (D2-226): its parcels may be at water, but in s1's dry areas nothing is pushed (above)


def _nets(lake, monkeypatch, n, rng_word=None, netters=20):
    """Meat taken by 20 practised fowlers netting at the mere on a winter day after n hard nights."""
    w = _world(lake, netters=netters)
    w.s["day"] = WINTER
    _fowl(w)
    _frost(monkeypatch, WINTER, n)
    meat, lines = 0.0, []
    at = _places(w)["name"]
    for i in range(netters):
        w.s["today"] = DY.blank_today()
        lines.append(_do(w, f"N{i}", {"do": "gather", "what": "net", "at": at, **({"range": rng_word} if rng_word else {})}))
        meat += w.goods(w.s["people"][f"N{i}"]["hands"]).get("meat", 0.0)
    return meat, lines


def test_a_freeze_crowds_the_open_water_and_makes_nets_pay(lake, monkeypatch):
    h = OPEN_WATER["hold"]
    thaw, _ = _nets(lake, monkeypatch, 0)
    frost, _ = _nets(lake, monkeypatch, 1)
    assert frost > 1.5 * thaw > 0, (thaw, frost)                                     # the first hard night: crowded on the mere
    hard, _ = _nets(lake, monkeypatch, h["small"] + 1)                               # the small waters frozen, the mere open
    assert hard > 1.5 * thaw, (thaw, hard)
    shut, lines = _nets(lake, monkeypatch, h["lake"] + 1)                             # the mere frozen over: no fowl on it
    assert not any("wildfowl" in r for r in lines), shut


def test_a_long_freeze_empties_the_water_and_the_survivors_return(lake, monkeypatch):
    def winter(n_frost):
        w = _world(lake, keep=0)
        w.s["day"] = WINTER - 8
        _fowl(w)
        days = set(range(WINTER - 8, WINTER - 8 + n_frost))
        monkeypatch.setattr(WCN, "_frozen_day", lambda w_, node, d: d in days)
        m, hi, ri = _areas(w)
        for _ in range(8):
            N.night(w)
            w.s["day"] += 1
        w.s["day"] -= 1                                                              # the last frozen day
        empty = WCN.open_water(w, m, ri, NODE, kind="wildfowl")
        w.s["day"] += 1
        return w, m, ri, empty
    cold, m, ri, empty = winter(8)
    mild, _, _, _ = winter(0)
    assert empty == 0.0                                                              # the mere frozen over: none on the water
    left = float(cold.s["wild"]["state"]["pop"]["wildfowl"][ri])
    assert 0 < left < 0.7 * float(mild.s["wild"]["state"]["pop"]["wildfowl"][ri])     # the great freeze took many
    assert WCN.open_water(cold, m, ri, NODE, kind="wildfowl") == 1.0                  # the thaw: the survivors back on the water


def test_the_push_shows_at_the_water_the_day_it_begins(lake, monkeypatch):
    w = _world(lake)
    who = next(iter(w.s["people"]))
    _fowl(w)
    from cybertron2.engine.here import Here

    def seen(n):
        w.s["day"] = WINTER
        _frost(monkeypatch, WINTER, n)
        out = []
        from cybertron2.engine.features.wild import signs as WS
        WS.when(Here(w, who), lambda about, text, *a, **k: out.append((text, k["spot"]["parcel"])))
        return out
    pl = _places(w)
    crowd = seen(1)
    assert any(f"packed thick on the open water at {pl['name']}" in t and pid == pl["water"] for t, pid in crowd)
    assert any("nets at the water's edge" in t for t, _ in crowd)
    h = OPEN_WATER["hold"]
    held = seen(h["small"] + 1)                                                      # still crowded: no news, and not frozen over
    assert not any("packed thick" in t or "frozen over" in t for t, _ in held)
    froze = seen(h["lake"] + 1)
    assert any(f"the water at {pl['name']} frozen over" in t and pid == pl["water"] for t, pid in froze)
    assert not any("packed thick" in t for t, _ in froze)


# ---------------------------------------------------------------------------------------------------------- the beaver's dam
def _site(w, kind, pid, size):
    sid = f"{kind}@{pid}"
    w.s["wild"].setdefault("sites", {})[sid] = {"kind": kind, "node": NODE, "parcel": pid, "size": float(size), "last": None, "gone": None,
                                                "back": None, "dam": False, "k0": {}}
    return sid


def test_the_dam_cuts_the_meadows_hay_and_raises_the_fish_and_breaking_it_reverses_both(lake, monkeypatch):
    _no_frost(monkeypatch)
    w = _world(lake)
    pl = _lodge(w, _places(w))
    BROOK, LODGE, LEAZE = pl["water"], pl["lodge"], pl["flooded"][0]
    _small_water(w, BROOK)                                                  # the dam's pond on a small water's stock
    sid = _site(w, "lodge", LODGE, 3)
    hay0, fish0 = (dict(w.s["parcels"][LEAZE]["res"]["grass"]), dict(w.s["parcels"][BROOK]["res"]["fish"]))
    WSI._dam(w, sid, w.s["wild"]["sites"][sid], True, direct=True)
    d = SITES["lodge"]["dam"]
    assert TECHNIQUES["hay"]["draws"] == "grass"                                     # hay is cut from the grass the flood drowns
    g, f = w.s["parcels"][LEAZE]["res"]["grass"], w.s["parcels"][BROOK]["res"]["fish"]
    assert abs(g["K"] - hay0["K"] * d["floods"]["K"]) < 1e-6 and g["S"] <= g["K"]
    assert abs(f["K"] - fish0["K"] * d["fish"]) < 1e-6
    out = []
    from cybertron2.engine.here import Here
    from cybertron2.engine.features.wild import signs as WS
    WS.sites(Here(w, next(iter(w.s["people"]))), lambda about, text, *a, **k: out.append((text, k["spot"]["parcel"])))
    assert any("lies drowned behind the beavers' dam" in t and pid in pl["flooded"] for t, pid in out)
    assert any("backed up the water" in t and pid == BROOK for t, pid in out)
    for _ in range(6):                                                               # the pond fills with fish
        N.night(w)
        w.s["day"] += 1
    assert w.s["parcels"][BROOK]["res"]["fish"]["S"] > fish0["K"] * 1.1
    w.s["today"] = DY.blank_today()
    who = next(iter(w.s["people"]))
    w.s["know"].setdefault(who, {})["break a dam"] = {"level": "known", "skill": 1.0}     # a village with a lodge knows it (methods)
    r = _do(w, who, {"do": "work", "what": "break a dam", "at": w.s["parcels"][LODGE]["name"]})
    assert "broke open" in r, r
    g, f = w.s["parcels"][LEAZE]["res"]["grass"], w.s["parcels"][BROOK]["res"]["fish"]
    assert abs(g["K"] - hay0["K"]) < 1e-6 and abs(f["K"] - fish0["K"]) < 1e-6 and f["S"] <= fish0["K"] + 1e-6
    for _ in range(w.season_len - 1):                                                # down for a season
        N.night(w)
        w.s["day"] += 1
        assert not w.s["wild"]["sites"][sid]["dam"]
        assert abs(w.s["parcels"][LEAZE]["res"]["grass"]["K"] - hay0["K"]) < 1e-6


# ---------------------------------------------------------------------------------------------------------- the heronry
def _small_water(w, pid, k=16.0):
    """The water as a small one (the mere's own stock is sized by its area, make_water_worlds.water_stocks): K k, a fast stock."""
    w.s["parcels"][pid]["res"]["fish"] = {"K": float(k), "S": float(k), "r": 0.3}


def _herons(lake, nests, fish_k=16.0, nights=8):
    w = _world(lake, keep=0)
    pl = _places(w)
    BROOK = pl["water"]
    _site(w, "heronry", pl["wood"], nests)
    _small_water(w, BROOK, fish_k)
    for _ in range(nights):
        N.night(w)
        w.s["day"] += 1
    f = w.s["parcels"][BROOK]["res"]["fish"]
    return f["S"] / f["K"], w


def test_a_big_heronry_lowers_a_small_waters_fish(lake, monkeypatch):
    _no_frost(monkeypatch)
    small_big, _ = _herons(lake, 24)
    small_few, _ = _herons(lake, 2)
    big_big, _ = _herons(lake, 24, fish_k=160)
    assert small_big < 0.92 and small_few > 0.98 and big_big > 0.98, (small_big, small_few, big_big)


def test_the_heronry_follows_the_fish(lake, monkeypatch):
    _no_frost(monkeypatch)                                                           # a mild winter before: no crash

    def spring(fish_k):
        w = _world(lake, keep=0)
        pl = _places(w)
        sid = _site(w, "heronry", pl["wood"], 20)
        w.s["parcels"][pl["water"]]["res"]["fish"].update(K=float(fish_k), S=float(fish_k))
        w.s["day"] = next(d for d in range(1, 40) if w.calendar(d)["season"] == "spring" and w.calendar(d)["day"] == 1)
        WSI._sites_night(w, WL.model(w), w.s["wild"]["state"])
        return w.s["wild"]["sites"][sid]
    few, many = spring(8), spring(200)
    assert few["size"] < 20 and few["why"] == "few"                                  # 8 fish keep 8 nests: it falls toward them
    assert many["size"] > 20 and many["why"] == "grew"
