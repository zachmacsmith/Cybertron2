"""Shared test settings.

The gate at a run's start (run.start_gate, W-111 §4) is tested in test_cybertron2_start_gate.py. Elsewhere, runs started in tests
use small or old test worlds that the gate check would refuse, and test other things (the journal, branches, replay), so the gate
is replaced there by its "not checked" record; a test marked `gate` keeps the real one."""
import pytest


def pytest_configure(config):
    config.addinivalue_line("markers", "gate: keep the real gate at a run's start (run.start_gate)")


def _slow_listed() -> set:
    from pathlib import Path
    f = Path(__file__).with_name("slow_tests.txt")
    return {ln.split("#", 1)[0].strip() for ln in f.read_text().splitlines()} - {""} if f.exists() else set()


def pytest_collection_modifyitems(config, items):
    """The tests listed in slow_tests.txt are marked slow (WB-1): each change's CI leaves them out, the nightly run keeps them."""
    listed = _slow_listed()
    for it in items:
        if it.nodeid.split("[", 1)[0] in listed:
            it.add_marker(pytest.mark.slow)


@pytest.fixture(autouse=True)
def _no_start_gate(request, monkeypatch):
    if request.node.get_closest_marker("gate") or request.module.__name__.endswith("test_cybertron2_start_gate"):
        return
    from cybertron2.engine import run as R
    monkeypatch.setattr(R, "start_gate", lambda spec, ungated=False: {
        "line": "gate: not checked (tests)", "verdict": "not checked", "ungated": False, "refuse": [], "waived": []})


@pytest.fixture(autouse=True, scope="session")
def _world_store(tmp_path_factory):
    """Built worlds written by tests go to a scratch store, never the repository's `worlds/` (DV-5; cybertron2/world_format)."""
    import os
    before = os.environ.get("CYBERTRON2_WORLDS")
    os.environ["CYBERTRON2_WORLDS"] = str(tmp_path_factory.mktemp("worlds"))   # always: a store set on the machine is never written
    yield
    if before is None:
        os.environ.pop("CYBERTRON2_WORLDS", None)
    else:
        os.environ["CYBERTRON2_WORLDS"] = before
