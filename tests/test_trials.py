"""The trials (checks/trials, W4-7): with the right acts written out every mechanic works, and with nothing written it does not pass by
itself; a failure is placed at the first level that fails. No model is called."""
import pytest

from checks.trials import LEVELS, world
from checks.trials import run as T
from checks.trials.chains import weir_steps

TRIALS = T.every()


@pytest.fixture(scope="module")
def rows(tmp_path_factory):
    return T.main([], ["script"], ["bot"], 1, str(tmp_path_factory.mktemp("trials")))


@pytest.mark.slow
def test_every_mechanic_works_when_the_acts_are_written_out(rows):
    assert {r["trial"]: r["done"] for r in rows} == {t.name: True for t in TRIALS}, [r.get("error") for r in rows]


@pytest.mark.parametrize("name", ["lesson", "guest"])
def test_a_trial_nobody_acts_in_does_not_pass(name, tmp_path):
    assert T.one(name, "need", "bot", str(tmp_path))["done"] is False


def test_each_level_takes_one_thing_away():
    t = next(t for t in TRIALS if t.name == "lesson")
    worlds = {lv: world(t, lv) for lv in LEVELS}
    kept = {lv: str(w["agents"]["Katherine"].get("kept")) for lv, w in worlds.items()}
    assert worlds["script"]["script"] and not worlds["told"].get("script")
    assert '"teach"' in kept["told"] and '"teach"' not in kept["wants"] and t.wants["Katherine"] in kept["wants"]
    assert t.wants["Katherine"] not in kept["need"]


def test_the_first_level_that_fails_is_named():
    def r(level, *done):
        return [{"trial": "x", "level": level, "model": "script" if level == "script" else "m", "done": d} for d in done]
    v = T.verdict(r("script", True) + r("told", True, True) + r("wants", False, True) + r("need", False, False))[0]
    assert v["fails_at"] == "wants" and v["levels"]["told"] == (2, 2)
    assert T.verdict(r("script", True) + r("told", None, True))[0]["fails_at"] is None      # one that could not run is not a failure


def test_a_chain_says_how_far_it_got():
    from tests.test_journal_rules import Made, row
    j = Made([row("create", dst="hands:Peter", item="timber", qty=30), row("create", day=1, dst="stock:marsh_house", item="timber", qty=25)],
             spec={"agents": {}, "buildings": {}})
    assert weir_steps(j) == [("timber", 2), ("withies", None), ("begun", None), ("finished", None)]
