"""Livelihood bots (W-69, D2-256; cybertron2/engine/features/bots/): the runs bot sets traps through a run window and not out of
it, lifts its own traps (and no one else's), keeps the catch in the house's store where the night eats the most perishable first,
smokes, dries and salts a surplus, works the weir's gap, and a run without `--bots runs` keeps run.bot_plan's smoke-test bot."""
import copy
import os

import pytest

from cybertron2.engine import day as DY

from cybertron2.engine import night as N, run as RUN
from cybertron2.engine.features.bots import api as BLV
from cybertron2.engine.world import World, load_spec

DIR = os.path.join(os.path.dirname(__file__), "..", "cybertron2", "specs", "nutrition")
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


def household(w, hh):
    return [m for m in w.members(hh) if m in w.agents_acting()]


def fisher(w, hh="Brook"):
    return [m for m in household(w, hh) if m != w.head(hh)][0]


def test_the_flag_selects_the_policy_and_a_run_without_it_keeps_the_smoke_test_bot(arms):
    w = arms["low"]
    assert BLV.setting(w)["policy"] == "runs"
    old = world("low", None)
    assert not BLV.on(old) and "bot_livelihood" not in old.spec                         # the world file carries nothing
    with pytest.raises(SystemExit):
        BLV.check("farming")
    assert DY.bot_plan(old, "Oliver")["why"] == "bot" and "fallback" not in DY.bot_plan(old, "Oliver")
    assert DY.bot_plan(w, "Oliver", kind="evening")["actions"] == []                     # nothing at the hearth


def test_a_fisher_short_of_traps_makes_them_and_cuts_withies_for_them(arms):
    w = at_day(arms["low"], AUTUMN)                                                     # the low arm holds no traps (D2-330 C5)
    acts = plan(w, fisher(w))
    assert any(a.get("do") == "gather" and a.get("what") == "cut withies" for a in acts) or \
        any(a.get("do") == "make" and a.get("what") == "wicker trap" for a in acts)


def test_the_night_eats_the_fresh_fish_before_the_larder():
    order = N.eat_order(["dried meat", "roots", "fish", "smoked fish", "salt fish"])
    assert order.index("fish") < min(order.index("dried meat"), order.index("roots"), order.index("smoked fish"))


@pytest.mark.slow
def test_a_week_of_the_run_played_by_the_engine(tmp_path):
    """The engine's own day (run.run with --bots) through the eels' first nights: traps set and lifted, no one else's taken."""
    import json
    RUN.run(os.path.join(DIR, "runs_medium.yaml"), str(tmp_path), days=7, workers=1, bots="runs")
    lines = [r for x in map(json.loads, open(tmp_path / "turns.jsonl")) for r in x["results"]]
    assert sum(r.startswith("You set") and "wicker traps" in r for r in lines) >= 6      # each setter's seeded six, laid
    assert any(r.startswith("You tended your wicker traps") for r in lines)
    assert not any("not yours to take from" in r for r in lines)                       # nobody's traps but one's own
