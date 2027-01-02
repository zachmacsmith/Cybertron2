"""One fish stock a water body (D2-229; cybertron2/engine/features/waters/): a lake's resident fish held once, fished from every water parcel
on it, renewed once a night, counted once by the capacity model; a world without a waters list unchanged."""
import copy
import json

import pytest
import yaml

from cybertron2.engine.features.weather import api as EV
from cybertron2.capacity import model as CM
from cybertron2.engine import day as DY
from cybertron2.engine import night as N, renewal as RN, verbs as V
from cybertron2.engine.features.waters import api as WA
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.features.waters import bodies as _WABODIES   # its own module: not an interface name (DA-25 R5)

LAKE = "cybertron2/specs/water/lake.yaml"


@pytest.fixture(scope="module")
def lake():
    return yaml.safe_load(open(LAKE))


def _world(spec):
    w = World(copy.deepcopy(spec))
    w.s["today"] = DY.blank_today()
    return w


def _mere(w):
    bid, b = next((k, v) for k, v in w.s["waters"].items() if v["kind"] == "lake" and "fish" in v)
    return bid, b, b["parcels"]


def test_two_parcels_on_one_lake_share_one_stock(lake):
    w = _world(lake)
    bid, b, pids = _mere(w)
    assert len(pids) >= 2
    own = [lake["nodes"][w.s["parcels"][p]["node"]]["parcels"][p]["state"]["fish"] for p in pids]
    assert b["fish"]["K"] == pytest.approx(sum(float(x["K"]) for x in own))            # sized by the whole lake's parcels
    assert all(w.s["parcels"][p]["res"]["fish"] is b["fish"] for p in pids)            # one record, not copies
    assert [p for p in pids if WA.lead(w, p, "fish")] == [pids[0]]


def test_fishing_at_either_parcel_lowers_the_one_stock(lake):
    w = _world(lake)
    bid, b, pids = _mere(w)
    who = next(n for n in sorted(w.living()) if w.s["people"][n]["stage"] == "adult" and w.s["people"][n]["at"] == w.s["parcels"][pids[0]]["node"])
    before = b["fish"]["S"]
    w.apply("create", w.s["people"][who]["at"], dst=w.s["people"][who]["hands"], item="hand line", qty=1.0, why="test")
    for p in pids:                                             # a line reaches the body's fish; the edge, the parcel's shallows (u1)
        r = V.do(Here(w, who), Mind(w, who), {"do": "gather", "what": "angle", "at": w.s["parcels"][p]["name"]}).text
        assert "fish" in r, r
    assert b["fish"]["S"] < before
    assert all(w.s["parcels"][p]["res"]["fish"]["S"] == b["fish"]["S"] for p in pids)


def test_the_body_regrows_once_a_night(lake):
    w = _world(lake)
    bid, b, pids = _mere(w)
    b["fish"]["S"] = round(b["fish"]["K"] * 0.5, 4)
    par = w.s["parcels"][pids[0]]
    ctx = EV.stock_context(w, par, winter=RN.slow_season(w.calendar()["season"]), season=w.calendar()["season"])
    once = RN.RULES[RN.of("fish", b["fish"])](w.p, dict(b["fish"]), ctx)
    N._grow(w) if hasattr(N, "_grow") else N.night(w)
    assert b["fish"]["S"] == pytest.approx(once)                                        # one step, not one per parcel


def test_the_capacity_model_counts_a_body_once(lake):
    w = _world(lake)
    bid, b, pids = _mere(w)
    ctx = CM.context(w, "standing")
    fish = [f for f in CM.flows(ctx) if f.where in pids and f.note.startswith("fish")]
    assert len({f.where for f in fish}) == 1 and fish[0].where == pids[0]


def test_a_restored_world_holds_one_record_again(lake):
    w = _world(lake)
    bid, b, pids = _mere(w)
    w.s = json.loads(json.dumps(w.s))                                                   # as a checkpoint gives it back
    assert w.s["parcels"][pids[0]]["res"]["fish"] is not w.s["parcels"][pids[1]]["res"]["fish"]
    WA.link(w)
    assert all(w.s["parcels"][p]["res"]["fish"] is w.s["waters"][bid]["fish"] for p in pids)


def test_a_world_without_waters_is_unchanged():
    spec = load_spec("cybertron2/specs/fishing/water.yaml")
    assert not ((spec.get("wild") or {}).get("land") or {}).get("waters")
    w = World(copy.deepcopy(spec))
    assert "waters" not in w.s
    fishy = [p for p, x in w.s["parcels"].items() if "fish" in x["res"]]
    assert fishy and len({id(w.s["parcels"][p]["res"]["fish"]) for p in fishy}) == len(fishy)
    assert all(WA.lead(w, p, "fish") for p in fishy)


def test_the_wild_fish_on_a_body_follow_its_stock(lake):
    """The default taken (OPEN L-116): before the night's food web, each area on the body holds fish at its cap x the body's
    fullness, so people's fishing thins the fish the wild kinds find there."""
    from cybertron2.engine.features.wild import api as WL
    w = _world(lake)
    bid, b, pids = _mere(w)
    m = WL.model(w)
    st = copy.deepcopy(w.s["wild"]["state"])
    b["fish"]["S"] = round(b["fish"]["K"] * 0.25, 4)
    WA.to_wild(w, m, st)
    cap = m.cap("fish")
    for a in b["areas"]:
        i = m.ids.index(a)
        assert st["stock"]["fish"][i] == pytest.approx(float(cap[i]) * 0.25, abs=0.01)


def test_a_water_body_record_is_checked_when_seeded():
    """Rule C (DA-24): a body's fields are declared once (waters' FIELDS) and a wrong one is refused, naming the body and the field."""
    import pytest
    from cybertron2.engine.features.waters import api as WAI
    good = {"kind": "lake", "parcels": ["p1"], "areas": {}, "fish": {"S": 10.0, "K": 20.0, "r": 0.1}}
    _WABODIES.check("mere", good)
    for bad, field in ((dict(good, kind=None), "kind"), (dict(good, parcels=[]), "parcels"), (dict(good, areas=[]), "areas"),
                       (dict(good, fish={"S": "ten", "K": 20.0}), "'S'")):
        with pytest.raises(ValueError, match=field):
            _WABODIES.check("mere", bad)


def test_a_body_grows_at_its_parcels_rates_weighted_by_size(lake):
    """Waters' rule E.4 (QA-95): a body's parcels under one renewal rule grow at their rates weighted by K, not the largest parcel's
    alone; a parcel under another rule (the mere's edge, fast, beside its threshold water) lends no rate, its r meaning another thing."""
    spec = copy.deepcopy(lake)
    w0 = _world(spec)
    bid, b, pids = _mere(w0)
    own = {p: spec["nodes"][w0.s["parcels"][p]["node"]]["parcels"][p]["state"]["fish"] for p in pids}
    top = max(pids, key=lambda p: float(own[p]["K"]))
    assert b["fish"]["r"] == own[top]["r"]                                             # other rules: the largest's rate
    for p in pids:
        own[p]["renewal"] = own[top].get("renewal")
    own[pids[0]]["r"], own[pids[1]]["r"] = 0.1, 0.5
    w = _world(spec)
    _, b2, _ = _mere(w)
    ks = {p: float(own[p]["K"]) for p in pids}
    want = sum(float(own[p]["r"]) * ks[p] for p in pids) / sum(ks.values())
    assert b2["fish"]["r"] == pytest.approx(want, abs=1e-6)
