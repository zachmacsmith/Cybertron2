"""The checkpoint property (tools/checkpoint_property.py; the overhaul's wave 0.2, WA-8): a checkpoint plus the changes logged
after it gives the next checkpoint; a write outside `apply` fails it, named by its path; the known leaks are listed, not hidden."""
import contextlib
import io
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import checkpoint_property as C  # noqa: E402

from cybertron2.engine import day as DY

from cybertron2.engine import run as RUN  # noqa: E402

W0B = os.path.join(ROOT, "tests/fixtures/world0b_sonnet55.yaml")


def _run(out):
    with contextlib.redirect_stdout(io.StringIO()):
        RUN.run(W0B, out, days=2, bots=True)
    return out


@pytest.mark.slow
def test_a_bot_run_holds_the_property(tmp_path):
    r = C.check(_run(tmp_path / "plain"))
    assert r["steps"] > 10
    assert C.unexpected(r) == []
    assert {d["class"] for d in r["differences"].values()} <= {"designed", "known"}


@pytest.mark.slow
def test_a_write_outside_apply_is_named(tmp_path, monkeypatch):
    real = DY.dawn

    def dawn(w):
        real(w)
        cid = sorted(c for c in w.s["containers"] if c.startswith("stock:"))[0]
        w.s["containers"][cid]["goods"]["timber"] = w.s["containers"][cid]["goods"].get("timber", 0.0) + 1.0   # not through apply

    monkeypatch.setattr(DY, "dawn", dawn)
    r = C.check(_run(tmp_path / "leak"))
    assert any(x.startswith("/containers/*/goods") for x in C.unexpected(r))


def test_paths_are_classed():
    assert C.classify(C.pattern("/people/Alard/walked"))[0] == "known"
    assert C.classify(C.pattern("/mind/Alard/view_next"))[0] == "designed"
    assert C.classify(C.pattern("/events (length 0 vs 13)"))[0] == "designed"
    assert C.classify(C.pattern("/log[0]/admits"))[0] == "designed"
    assert C.classify(C.pattern("/containers/stock:x/goods/timber"))[0] == "unexpected"
    assert C.classify(C.pattern("/claims/C299"))[0] == "known"
