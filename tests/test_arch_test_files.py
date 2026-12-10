"""Every test file is run (DA-25 item 5a): the four CI shards together list each test file the repository holds once, and pytest's
own paths (pyproject testpaths, read by the nightly run) reach each of them. A test file put where neither looks would never run."""
from __future__ import annotations

import pathlib
import subprocess
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parents[1]
NOT_RUN = {"c2viz/tests/test_c2viz.py",                                    # c2viz's own test, outside the suite before DA-25 (its area, V)
           "docs/review/37_growth/02zp_ecosystem_models/test_niche.py"}    # a session note's model, not engine code


def _held() -> set:
    return {str(p.relative_to(ROOT)) for p in ROOT.rglob("test_*.py")
            if ".git" not in p.parts and "fixtures" not in p.parts and "__pycache__" not in p.parts} - NOT_RUN


def test_the_shards_list_every_test_file_once():
    listed = []
    for i in range(4):
        out = subprocess.run([sys.executable, str(ROOT / "tools/arch_checks.py"), "shard", "--index", str(i), "--of", "4"],
                             capture_output=True, text=True, check=True, cwd=ROOT).stdout.split()
        listed += out
    assert len(listed) == len(set(listed)), "a test file is in two shards"
    assert set(listed) == _held(), {"in no shard": sorted(_held() - set(listed)), "not a test file": sorted(set(listed) - _held())}


def test_pytest_paths_reach_every_test_file():
    paths = tomllib.loads((ROOT / "pyproject.toml").read_text())["tool"]["pytest"]["ini_options"]["testpaths"]
    missed = sorted(f for f in _held() if not any(f.startswith(p.rstrip("/") + "/") for p in paths))
    assert not missed, f"test files outside pyproject's testpaths: {missed}"
