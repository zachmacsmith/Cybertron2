"""D5-26: a world's `seat_models` play each household's head with one model and every other grown member with another, set each
dawn, so the head's model passes with the headship."""
from cybertron2.engine import life as LF, perceive as PC, run as R
from cybertron2.engine.world import World, load_spec

HEAD, REST = "claude-opus-5-5", "claude-haiku-5-5"


def _world():
    spec = load_spec("cybertron2/specs/mono/mono_m1_opus55.yaml")
    spec["seat_models"] = {"head": HEAD, "rest": REST}
    w = World(spec)
    w.s["day"] = 0
    w.s["events"] = []
    w.s["today"] = R.blank_today()
    R.dawn(w)
    PC.dawn(w)
    LF.dawn(w)
    return w


def _heads(w):
    return {iid: h["offices"]["head"] for iid, h in w.s["institutions"].items() if h.get("kind") == "household"}


def test_heads_are_played_by_the_head_model_and_the_rest_by_the_rest():
    w = _world()
    heads = set(_heads(w).values())
    for n, a in w.s["people"].items():
        if a["alive"] and a["stage"] not in LF.MINOR:
            assert a["model"] == (HEAD if n in heads else REST), (n, a["model"])


def test_the_seat_passes_with_the_headship():
    w = _world()
    iid, head = next((i, h) for i, h in _heads(w).items() if len([m for m in w.members(i) if w.s["people"][m]["stage"] not in LF.MINOR]) > 1)
    w.s["people"][head]["alive"] = False
    LF.on_death(w, head)
    heir = w.s["institutions"][iid]["offices"]["head"]
    assert heir and heir != head and w.s["people"][heir]["model"] == REST
    LF.dawn(w)
    assert w.s["people"][heir]["model"] == HEAD


def test_named_households_only_take_the_seat_models():
    """D5-30: `households` limits the seat models to those households; the rest keep their own models."""
    spec = load_spec("cybertron2/specs/mono/mono_m1_opus55.yaml")
    hh = sorted(i for i, h in World(spec).s["institutions"].items() if h.get("kind") == "household")
    spec["seat_models"] = {"head": HEAD, "rest": REST, "households": [hh[0]]}
    w = World(spec)
    w.s["day"] = 0
    w.s["events"] = []
    w.s["today"] = R.blank_today()
    R.dawn(w)
    PC.dawn(w)
    LF.dawn(w)
    heads = set(_heads(w).values())
    for n, a in w.s["people"].items():
        if a["alive"] and a["stage"] not in LF.MINOR:
            want = (HEAD if n in heads else REST) if w.household_of(n) == hh[0] else "claude-opus-5-5"
            assert a["model"] == want, (n, a["model"], w.household_of(n))


def test_a_block_a_people():
    """D5-31: a list of blocks, one a set of households: each person takes the block naming their household."""
    spec = load_spec("cybertron2/specs/mono/mono_m1_opus55.yaml")
    hh = sorted(i for i, h in World(spec).s["institutions"].items() if h.get("kind") == "household")
    other = "claude-fable-5-2"
    spec["seat_models"] = [{"head": HEAD, "rest": REST, "households": hh[:1]}, {"head": other, "rest": REST, "households": hh[1:]}]
    w = World(spec)
    w.s["day"] = 0
    w.s["events"] = []
    w.s["today"] = R.blank_today()
    R.dawn(w)
    PC.dawn(w)
    LF.dawn(w)
    heads = set(_heads(w).values())
    for n, a in w.s["people"].items():
        if a["alive"] and a["stage"] not in LF.MINOR:
            head = HEAD if w.household_of(n) == hh[0] else other
            assert a["model"] == (head if n in heads else REST), (n, a["model"], w.household_of(n))
