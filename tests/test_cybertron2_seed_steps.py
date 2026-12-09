"""A world is seeded by named steps, in a fixed order (build plan 1.3)."""
from cybertron2.engine import world as WD
from cybertron2.engine.world import World, load_spec


def test_seed_steps_are_named_once_each():
    names = [name for name, _ in WD.seed_steps()]
    assert len(names) == len(set(names))
    assert all(callable(step) for _, step in WD.seed_steps())


def test_a_world_is_built_by_its_seed_steps_in_order(monkeypatch):
    ran = []
    steps = tuple((name, (lambda name, step: lambda w, spec: (ran.append(name), step(w, spec)))(name, step))
                  for name, step in WD.seed_steps())
    monkeypatch.setattr(WD, "seed_steps", lambda: steps)
    w = World(load_spec("tests/fixtures/world0b_sonnet55.yaml"))
    assert ran == [name for name, _ in steps]
    assert w.s["people"] and w.s["parcels"]
