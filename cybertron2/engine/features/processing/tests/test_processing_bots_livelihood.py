"""Tests from tests/test_bots_livelihood.py that reach inside processing (its own modules, tables or underscore rules), moved into its folder by function with the helpers they need (DA-25 item 5a)."""

import copy
import os
import pytest
from cybertron2.engine import body as BO
from cybertron2.engine import day as DY
from cybertron2.engine import book as BK, night as N, verbs as V
from cybertron2.engine.features.bots import livelihood as BLV
from cybertron2.engine.features.processing import api as PROC
from cybertron2.engine.features.processing import process as PRP, state as PST   # names the engine does not use (DA-25 R5): the modules
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.world import World, load_spec


DIR = os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..", "cybertron2", "specs", "nutrition")   # the repository root, five up


AUTUMN = 4                                  # the arms start on summer's 4th day: day 4 is autumn's first, the eels' window


def world(arm, policy="runs"):
    """An arm of the runs world as `--bots <policy>` plays it (run.run writes the setting into the run's spec)."""
    spec = load_spec(os.path.join(DIR, f"runs_{arm}.yaml"))
    if policy:
        spec["bot_livelihood"] = policy
    return World(spec)


@pytest.fixture(scope="module")
def arms():
    return {a: world(a) for a in ("low", "medium", "high")}


def at_day(w0, d):
    w = copy.deepcopy(w0)
    w.s["day"] = d
    w.s["today"] = DY.blank_today()
    w.s["events"] = []
    DY.dawn(w)
    return w


def plan(w, who):
    return DY.bot_plan(w, who)["actions"]


def play(w, names, chores=False):
    """The day's work as run.py plays it: everyone's first act, then everyone's second, ...; with `chores`, then the spare-units phase
    (u6 §5: the household's rules, W-99); the fallback not played."""
    plans = {n: plan(w, n) for n in names}
    used = {n: 0 for n in names}
    out = {n: [] for n in names}
    _play(w, names, plans, used, out)
    if chores:
        BK.spare_units(w, names, list(names), {n: BO.can(w, n).units for n in names}, used, res := {n: [] for n in names})
        out = {n: out[n] + [x.text for x in res[n]] for n in names}
    return out


def _play(w, names, plans, used, out):
    for i in range(max(len(p) for p in plans.values())):
        for n in names:
            if i < len(plans[n]):
                c = V.cost(Here(w, n), plans[n][i])
                if used[n] + c > BO.can(w, n).units:
                    continue
                r = V.do(Here(w, n), Mind(w, n), plans[n][i]).text
                if not r.startswith("Refused"):
                    used[n] += c
                out[n].append(r)


def put_fish(w, cid, q):
    w.apply("create", "Eelmouth", dst=cid, item="fish", qty=q, why="test")


def test_a_surplus_is_smoked_at_the_racks_and_the_fire_tended_after(arms):
    """The racks are in the household's smokehouse, apart from the houses (brief 5 §4a; W-69). Since u6 (W-99) the keeper sets the
    household's book and leaves units for its chores: fish that comes in is hung on the racks while they have room, firewood carried
    to the smokehouse when it runs low, the fire tended while anything is smoking, a done lot taken down."""
    w = at_day(arms["medium"], AUTUMN)
    head = w.head("Brook")
    home = w.dwellings(head)[0]
    sh = "brook_smokehouse"
    assert BLV.Day(w, head, BLV.setting(w)).smokehouse() == sh and not w.s["buildings"][home]["fittings"].get("smoke racks")
    put_fish(w, w.s["buildings"][home]["stock"], 30)
    w.s["containers"][w.s["buildings"][sh]["stock"]]["goods"]["firewood"] = 0.0
    acts = plan(w, head)
    assert sum(1 for a in acts if a.get("do") == "rule") == 5 and not any(a.get("what") == "smoke fish" for a in acts)
    out = play(w, [head], chores=True)[head]
    assert any(r.startswith("By the household's rule 1: You hung") for r in out), out
    assert any(r.startswith("By the household's rule 4: You moved") and "firewood" in r for r in out), out
    lots = PROC.lots(w.s["containers"], sh, done=False)
    assert lots and sum(PST.waiting_kg(c) for c in lots.values()) == pytest.approx(30, abs=0.5)
    assert PRP.fuel_have(w, sh) >= PRP.fuel_tonight(w.s["containers"], sh)
    w.s["buildings"][sh]["smoke"]["tended"] = -1                               # a day on: the fire wants tending again
    out = play(w, [head], chores=True)[head]
    assert any("By the household's rule 2: You tended the fire" in r for r in out), out


def test_a_smokehouse_fire_reaches_no_house_and_its_smoked_fish_is_brought_home(arms):
    w = at_day(arms["high"], AUTUMN)
    for hh in ("Brook", "Marsh", "Shepherd"):
        sh = f"{hh.lower()}_smokehouse"
        houses = {b["parcel"] for b in w.s["buildings"].values() if b["fittings"].get("beds")}
        assert w.s["buildings"][sh]["parcel"] not in houses
        for d in range(40):
            w.s["day"] = 100 + d
            burnt = PRP.catch(w, sh)["burnt"]
            assert all(w.s["buildings"][x]["fittings"].get("smoke racks") for x in burnt)   # only smokehouses: never a house
    w = at_day(arms["high"], AUTUMN)
    head = w.head("Marsh")
    sh = "marsh_smokehouse"
    w.s["containers"][w.s["buildings"][sh]["stock"]]["goods"]["firewood"] = 30.0
    w.s["containers"][w.hands(head)]["goods"]["fish"] = 24.0
    V.do(Here(w, head), Mind(w, head), {"do": "make", "what": "smoke fish"}).text
    N.night(w)                                                                # done: it stays on the racks (u4 B8)
    w = at_day(w, AUTUMN + 1)
    done = sum(PROC.done_kg(c) for c in PROC.lots(w.s["containers"], sh, done=True).values())
    assert done > 11.0
    out = play(w, [head], chores=True)[head]                                   # the book's rule 3 takes it down into the house
    assert any("rule 3: You took down" in r for r in out), out
    assert w.goods(w.s["buildings"][w.dwellings(head)[0]]["stock"]).get("smoked fish", 0.0) == pytest.approx(done)
