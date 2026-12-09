"""The wild package unplugged (WA-11; feature_packages.md §9): with no package installed and any import of cybertron2.wild refused,
worlds without the wild's own things run, and a world that seeds one (a weir, wild goods) is refused at it, by name."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
PROBE = '''
import builtins, sys
from cybertron2.engine import packages as PK
PK.INSTALLED = tuple(m for m in PK.INSTALLED if m != "cybertron2.wild")
real = builtins.__import__
def guard(name, globals=None, locals=None, fromlist=(), level=0):
    if name.startswith("cybertron2.wild") or (name == "cybertron2" and fromlist and "wild" in fromlist):
        raise ImportError(f"the core imported {name} with no package installed")
    return real(name, globals, locals, fromlist, level)
builtins.__import__ = guard
from cybertron2.engine.run import main
sys.argv = ["run", "run", *sys.argv[1:]]
main()
'''


def _run(spec, out, days=2):
    env = {**os.environ, "PYTHONPATH": str(ROOT), "PYTHONHASHSEED": "0"}
    spec = spec if Path(spec).is_absolute() else ROOT / "cybertron2/specs" / spec
    return subprocess.run([sys.executable, "-c", PROBE, str(spec), "--out", str(out), "--days", str(days),
                           "--bots"], capture_output=True, text=True, env=env, cwd=ROOT, timeout=600)


@pytest.mark.parametrize("spec", ["combe.yaml", "wild_bands.yaml", "water/river.yaml"])
def test_a_world_runs_with_no_package(spec, tmp_path):
    r = _run(spec, tmp_path / "out")
    assert r.returncode == 0, r.stderr[-3000:]
    assert "day 2: alive" in r.stdout


def test_a_world_with_a_weir_is_refused_without_the_wild(tmp_path):
    w = yaml.safe_load((ROOT / "cybertron2/specs/combe.yaml").read_text())
    w["buildings"]["a_weir"] = {"name": "the weir", "parcel": "cb_green", "structure": "timber", "monument": "weir"}
    (tmp_path / "weir.yaml").write_text(yaml.safe_dump(w))
    r = _run(str(tmp_path / "weir.yaml"), tmp_path / "out", days=1)
    assert r.returncode != 0
    assert "no monument 'weir' (its package is not installed" in r.stderr


def test_a_world_with_wild_goods_is_refused_without_the_wild(tmp_path):
    r = _run("water/runs.yaml", tmp_path / "out", days=1)
    assert r.returncode != 0
    assert "no item 'acorns', 'berries', 'roots' (its package is not installed" in r.stderr
