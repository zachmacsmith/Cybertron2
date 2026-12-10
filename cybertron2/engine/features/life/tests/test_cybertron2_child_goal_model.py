"""A child born in a run is given its mother's goal (D5-22), and in a world of peoples is played by its mother's model, whatever
household raised it (D5-23)."""
from cybertron2.engine import day as DY
from cybertron2.engine import memory as MEM, perceive as PC
from cybertron2.engine.features.life import life as LF
from cybertron2.engine.world import World, load_spec

ARM = "cybertron2/specs/bicultural/marchwater_1_ash-sonnet55_reed-haiku55.yaml"   # Ash Sonnet 5.5, Reed Haiku 5.5


def _world(child_model=None):
    spec = load_spec(ARM)
    if child_model:
        spec["child_model"] = child_model
    else:
        spec.pop("child_model", None)
    w = World(spec)
    w.s["day"] = 0
    w.s["events"] = []
    w.s["today"] = DY.blank_today()
    DY.dawn(w)
    PC.dawn(w)
    return w


def _born_in_the_other_house(w):
    """Agnes of the Masons (Reed) taken into the Smiths (Ash), and a child born to her there by Ralph."""
    node = w.place_of(("person", "Agnes"))
    w.apply("admit", node, person="Agnes", inst="Smith")
    assert w.household_of("Agnes") == "Smith"
    return w.apply("born", node, mother="Agnes", father="Ralph")


def test_a_child_born_in_the_run_holds_its_mothers_goal():
    w = _world("mother")
    child = _born_in_the_other_house(w)
    mine = [x for x in MEM.kept(w, child)["lines"] if MEM.is_goal(x)]
    hers = [x for x in MEM.kept(w, "Agnes")["lines"] if MEM.is_goal(x)]
    assert hers and [x["text"] for x in mine] == [x["text"] for x in hers]
    assert "You are of the Reedfolk" in mine[0]["text"] and mine[0]["fixed"]
    assert MEM.kept(w, child)["lines"][0] is mine[0]                          # first, as the founders' goal is


def test_a_child_is_played_by_its_mothers_model_where_the_world_says_so():
    w = _world("mother")
    child = _born_in_the_other_house(w)
    assert w.household_of(child) == "Smith"
    LF.come_of_age(w, child)
    assert w.s["people"][child]["model"] == w.s["people"]["Agnes"]["model"] == "claude-haiku-5-5"


def test_without_the_setting_the_household_model_plays_it():
    w = _world()
    child = _born_in_the_other_house(w)
    LF.come_of_age(w, child)
    assert w.s["people"][child]["model"] == "claude-sonnet-5-5"
