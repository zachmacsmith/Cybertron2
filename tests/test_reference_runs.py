"""The reference bot runs (step 0.1 of the overhaul's build plan): every world state matches its reference.

A failure here means the engine's behaviour changed. If the change is meant (a redesign), bless the new reference and say what
changed in the commit (DR-1); if not, find why before any fix (DV-4). See tests/reference_runs.py."""
import pytest

import reference_runs as RR


@pytest.mark.slow
@pytest.mark.parametrize("name", list(RR.WORLDS))
def test_reference_run_matches(name, tmp_path):
    steps, final = RR.play(name, tmp_path / name)
    diff = RR.compare(name, steps, final)
    assert not diff, "\n".join(diff)


def test_a_changed_value_is_found_and_named():
    steps, final = RR.stored("wenbridge")
    assert steps, "no reference stored for wenbridge"
    changed = dict(steps)
    last = list(changed)[-1]
    changed[last] = "0" * 16
    import copy
    world = copy.deepcopy(final)
    world["today"] = dict(world.get("today") or {}, probe=1)
    diff = RR.compare("wenbridge", changed, world)
    assert any(f"after step {last}" in d for d in diff)
    assert any("/today/probe: added" in d for d in diff)
