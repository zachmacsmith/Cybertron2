"""The reference bot runs (step 0.1 of the overhaul's build plan): every world state matches its reference.

A failure here means the engine's behaviour changed. If the change is meant (a redesign), bless the new reference and say what
changed in the commit (DR-1); if not, find why before any fix (DV-4). See tests/reference_runs.py."""
import pytest

import reference_runs as RR


@pytest.mark.slow
@pytest.mark.parametrize("name", list(RR.WORLDS))
def test_reference_run_matches(name, tmp_path):
    steps, final, snap, counts = RR.play(name, tmp_path / name)
    diff = RR.compare(name, steps, final) + RR.compare_outcomes(name, counts) + RR.compare_prompts(name, snap)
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


def test_a_changed_prompt_line_shows_as_its_diff():
    snap = RR.stored_prompts("wenbridge")
    assert snap, "no prompt snapshots stored for wenbridge"
    f = next(f for f in snap if f.endswith(".system.txt"))
    changed = dict(snap, **{f: snap[f].replace("\n", "\nA LINE ADDED\n", 1)})
    diff = RR.compare_prompts("wenbridge", changed)
    assert any(f"{f} changed" in d for d in diff)
    assert any("+A LINE ADDED" in d for d in diff)


def test_an_outcome_that_stops_is_named():
    counts = RR.stored_outcomes("wenbridge")
    assert counts, "no outcome counts stored for wenbridge"
    kind = next(k for k, n in counts.items() if k.startswith("event ") and n > 0)
    diff = RR.compare_outcomes("wenbridge", dict(counts, **{kind: 0}))
    assert any(f"NO LONGER HAPPENS: {kind}" in d for d in diff)
