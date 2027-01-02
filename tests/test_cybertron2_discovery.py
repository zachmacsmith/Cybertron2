"""The trial of discovery (WD-6; engine/discovery.py): every craft can be reached, each trial world's thing can be made by working it out,
and nobody is told beforehand."""
import os
import re

import pytest
import yaml

from cybertron2.engine import discovery as D, knowledge as KN, packs as PK, prompt as P, verbs as V, view as VW
from cybertron2.engine.data import TECHNIQUES
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.world import World

SPECS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cybertron2", "specs", "discovery")
THINGS = {"withybank": ("wicker trap", ()), "highbyre": ("cheese", ("cellar",)),
          "greenscar": ("copper tool", ("mine", "anvil", "charcoal", "smelt"))}


def world(key, arm="none", dial=1.0):
    spec = yaml.safe_load(open(os.path.join(SPECS, f"{key}_{arm}.yaml")))
    spec["discovery"]["dial"] = dial
    return World(spec)


def told(w, n="Hob"):
    h, m = Here(w, n), Mind(w, n)
    return P.system_prompt(h, m) + "\n" + VW.turn(h, m)


def test_every_craft_has_its_row_and_can_be_reached():
    D.check()
    packs = World(yaml.safe_load(open(os.path.join(SPECS, "highbyre_none.yaml")))).packs
    plain = {t for t, d in TECHNIQUES.items() if PK.on(d, packs) and not d.get("modifies") and not KN.basic(t, packs)}
    assert not {t for t in plain if t not in D.CRAFTS and t not in D.USES}


@pytest.mark.parametrize("key", THINGS)
def test_nobody_is_told_of_what_nobody_has_found(key):
    w = world(key)
    text = told(w).lower()
    for x in ("wicker trap", "copper", "cheese", "cellar", "anvil", "charcoal", "oven", "millstone", "weir", "gill net", "smelt"):
        assert x not in text, (key, x, text[max(0, text.index(x) - 80):text.index(x) + 60])
    goal = told(world(key, "goal"))
    assert "## Ideas you are working on" in goal and "## Ideas you are working on" not in told(w)


def find(w, n, tech, seen=()):
    """A person works a craft out: each thing it needs by considering it, its knack by experiment; the matcher's answer is given."""
    c = D.CRAFTS[tech]
    for x in c.always + (c.one_of[0] if c.one_of else ()):
        if x.startswith("craft:"):
            if not D.holds(w, n, x):
                find(w, n, x[6:])
        else:
            for _ in range(60):
                if D.holds(w, n, x):
                    break
                D.consider(Here(w, n), Mind(w, n), {"do": "consider", "thing": "it", "_near": [(x, "exactly")]})
            assert D.holds(w, n, x), x
    for _ in range(60):
        D.consider(Here(w, n), Mind(w, n), {"do": "consider", "thing": "it", "_near": [(c.aim, "closely")]})
        if D.holds(w, n, c.aim):
            break
    assert D.holds(w, n, c.aim), c.aim
    if c.knack:
        kind, thing = next(o for t in D.FINDINGS[c.knack].triggers if t.kind == "try" for o in t.of).split(":")
        for _ in range(90):
            if D.holds(w, n, c.knack):
                break
            D.experiment(Here(w, n), Mind(w, n), {"do": "experiment", "kind": kind, "thing": "the thing", "_near": [(c.knack, "exactly")]})
    assert (w.s["know"][n].get(tech) or {}).get("level") in ("rough", "capable", "known"), tech


@pytest.mark.parametrize("key", THINGS)
def test_the_thing_can_be_worked_out_from_nothing(key):
    w = world(key)
    tech, rest = THINGS[key]
    assert PK.on(TECHNIQUES[tech], w.packs)
    for t in (*rest, tech):
        assert KN.level(Mind(w, "Hob"), t) is None
    for t in (*rest, tech):
        if KN.level(Mind(w, "Hob"), t) is None:
            find(w, "Hob", t)
    text = told(w)
    assert re.search(tech, text)
    assert KN.level(Mind(w, "Ysolt"), tech) is None


def test_all_the_pieces_thought_of_together_give_the_aim_at_once():
    w = world("withybank")
    for x in ("rods_weave", "funnel"):
        D.give(w, "Hob", x, "test")
    out = D.consider(Here(w, "Hob"), Mind(w, "Hob"), {"do": "consider", "thing": "rods", "_near": [("aim_wicker_trap", "closely")]})
    assert "a fish trap" in out


def test_a_piece_is_told_by_its_name_and_only_by_one_who_has_it():
    w = world("withybank")
    assert D.tell(w, "Hob", "Ysolt", D.FINDINGS["funnel"].name) == (None, None)
    D.give(w, "Hob", "funnel", "test")
    said, heard = D.tell(w, "Hob", "Ysolt", D.FINDINGS["funnel"].name)
    assert said and heard and D.holds(w, "Ysolt", "funnel")


def test_a_trial_needs_its_goods_and_spends_a_little():
    from cybertron2.engine.here import Refused
    w = world("withybank")
    with pytest.raises(Refused):
        D.experiment(Here(w, "Hob"), Mind(w, "Hob"), {"kind": "heat", "thing": "copper ore"})
    before = KN.available(Here(w, "Hob"), "withies")
    D.experiment(Here(w, "Hob"), Mind(w, "Hob"), {"kind": "shape", "thing": "withies bent round like a basket"})
    assert KN.available(Here(w, "Hob"), "withies") == pytest.approx(before - 0.5)


def test_the_acts_are_of_the_pack_alone():
    spec = yaml.safe_load(open(os.path.join(SPECS, "withybank_none.yaml")))
    spec["packs"] = ["wild", "water"]
    w = World(spec)
    assert '"consider"' not in told(w) and not V.verb_here(Here(w, "Hob"), "consider")


def test_who_can_make_a_thing_or_has_one_can_use_it():
    w = world("withybank")
    assert KN.level(Mind(w, "Hob"), "trap in water") is None
    find(w, "Hob", "wicker trap")
    assert KN.level(Mind(w, "Hob"), "trap in water") == "capable"
    w.s["people"]["Maud"].setdefault("holdings", {})["wicker trap"] = 1
    if Here(w, "Maud").carried().get("wicker trap"):
        D.uses(w, "Maud")
        assert KN.level(Mind(w, "Maud"), "trap in water") == "capable"


def test_what_one_worked_out_of_a_craft_is_told_by_the_crafts_name():
    w = world("withybank")
    assert D.tell(w, "Hob", "Ysolt", "wicker trap") == (None, None)
    find(w, "Hob", "wicker trap")
    said, heard = D.tell(w, "Hob", "Ysolt", "wicker trap")
    assert said and "can try it" in heard
    assert KN.level(Mind(w, "Ysolt"), "wicker trap") == "rough"
