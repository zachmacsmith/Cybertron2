"""A package unplugged (WA-11; feature_packages.md §9): with the package not installed and any import of it refused, worlds without
its own things run, and a world that seeds one (the wild's weir or wild goods, the woods' trees) is refused at it, by name."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
PROBE = '''
import builtins, os, sys
from cybertron2.engine import packages as PK
OFF = os.environ["C2_OFF"]
MOD = next(m for m in PK.INSTALLED if m.rsplit(".", 1)[-1] == OFF)          # the package by its name, wherever its folder is
if __import__(MOD + ".package", fromlist=["PACKAGE"]).PACKAGE.required:
    raise SystemExit(f"{OFF} is required (its manifest): every world needs it, so it is not switched off")
PK.INSTALLED = tuple(m for m in PK.INSTALLED if m != MOD)
real = builtins.__import__
def guard(name, globals=None, locals=None, fromlist=(), level=0):
    if name == MOD or name.startswith(MOD + ".") or (name == MOD.rsplit(".", 1)[0] and fromlist and OFF in fromlist):
        raise ImportError(f"the core imported {name} with its package not installed")
    return real(name, globals, locals, fromlist, level)
builtins.__import__ = guard
from cybertron2.engine.run import main
sys.argv = ["run", "run", *sys.argv[1:]]
main()
'''


def _run(spec, out, days=2, off="wild"):
    env = {**os.environ, "PYTHONPATH": str(ROOT), "PYTHONHASHSEED": "0", "C2_OFF": off}
    spec = spec if Path(spec).is_absolute() else ROOT / "cybertron2/specs" / spec
    return subprocess.run([sys.executable, "-c", PROBE, str(spec), "--out", str(out), "--days", str(days),
                           "--bots"], capture_output=True, text=True, env=env, cwd=ROOT, timeout=600)


@pytest.mark.parametrize("spec", ["combe.yaml", "wild_bands.yaml", "water/river.yaml"])
def test_a_world_runs_without_the_wild(spec, tmp_path):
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


def _woodless(tmp_path):
    """Combe with its parcels' woods taken out of the world file."""
    w = yaml.safe_load((ROOT / "cybertron2/specs/combe.yaml").read_text())
    for n in w["nodes"].values():
        for p in (n.get("parcels") or {}).values():
            for k in ("wood", "young", "dead"):
                (p.get("state") or {}).pop(k, None)
    (tmp_path / "woodless.yaml").write_text(yaml.safe_dump(w))
    return str(tmp_path / "woodless.yaml")


@pytest.mark.parametrize("spec", ["barleyfield_s1.yaml", "woodless"])
def test_a_world_runs_without_the_woods(spec, tmp_path):
    r = _run(_woodless(tmp_path) if spec == "woodless" else spec, tmp_path / "out", off="woods")
    assert r.returncode == 0, r.stderr[-3000:]
    assert "day 2: alive" in r.stdout


def test_a_world_with_woods_is_refused_without_the_woods(tmp_path):
    r = _run("combe.yaml", tmp_path / "out", days=1, off="woods")
    assert r.returncode != 0
    assert "no stock 'wood' (its package is not installed" in r.stderr


def test_a_required_feature_is_not_switched_off(tmp_path):
    """Life's manifest marks it required (DA-23): the probe refuses to take it out rather than run a world without it."""
    r = _run("combe.yaml", tmp_path / "out", days=1, off="life")
    assert r.returncode != 0
    assert "life is required" in r.stderr
