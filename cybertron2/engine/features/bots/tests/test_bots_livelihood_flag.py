"""The bots' flag selecting a run's policy, asked of the bots' own module (DA-25 R5: setting is no engine code's)."""

import os
import pytest
from cybertron2.engine import day as DY
from cybertron2.engine.features.bots import api as BLV, livelihood as BLL
from cybertron2.engine.world import World, load_spec


DIR = os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..", "cybertron2", "specs", "nutrition")


def world(arm, policy="runs"):
    """An arm of the runs world as `--bots <policy>` plays it (run.run writes the setting into the run's spec)."""
    spec = load_spec(os.path.join(DIR, f"runs_{arm}.yaml"))
    if policy:
        spec["bot_livelihood"] = policy
    return World(spec)


@pytest.fixture(scope="module")
def arms():
    return {a: world(a) for a in ("low", "medium", "high")}


def test_the_flag_selects_the_policy_and_a_run_without_it_keeps_the_smoke_test_bot(arms):
    w = arms["low"]
    assert BLL.setting(w)["policy"] == "runs"
    old = world("low", None)
    assert not BLV.on(old) and "bot_livelihood" not in old.spec                         # the world file carries nothing
    with pytest.raises(SystemExit):
        BLV.check("farming")
    assert DY.bot_plan(old, "Oliver")["why"] == "bot" and "fallback" not in DY.bot_plan(old, "Oliver")
    assert DY.bot_plan(w, "Oliver", kind="evening")["actions"] == []                     # nothing at the hearth
