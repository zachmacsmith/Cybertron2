"""A world's land (its generator's cells) found, remade and checked, so the visuals draw the land a world was made from (D2-208;
c2viz/ENGINE.md §12). Cells are not committed (`.gitignore`: about 7 MB a world): a run keeps them (`land.npz`, engine/run.py
keep_land) when they are beside its world file at its start, and this remakes them for a world that has none.

    python -m c2viz.land check WORLD.yaml [--cells X.cells.npz]
    python -m c2viz.land remake WORLD.yaml --maker SCRIPT [--args "..."] [--pick NAME] [--at COMMIT]

`remake` runs the generating script (`--maker`, with `--args` and `--out <a scratch folder>`) at the commit that last wrote the
world file (or `--at`), in a scratch git worktree, so the generator is the one that made the world; then copies the cells named
`--pick` (default: the world's own name) beside the world as `<world>.cells.npz`, with its report, and checks them. A world edited
after it was generated (a parcel resized, added or recovered) does not match its cells exactly: `check` prints each parcel the
visuals fit (ground.fit), so the difference is seen, never hidden.
"""
from __future__ import annotations

import argparse
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import yaml

from c2viz import ground as GR

ROOT = Path(__file__).resolve().parents[1]


def check(world: Path, cells: Path | None = None) -> dict:
    spec = yaml.safe_load(world.read_text())
    p = cells or GR.find(world.parent, spec) or world.with_name(world.stem + ".cells.npz")
    if not p or not Path(p).exists():
        print(f"{world.name}: no cells found (looked beside it and under cybertron2/specs by its name)")
        return {}
    z = dict(np.load(p, allow_pickle=False))
    ours = {pid for n in spec["nodes"].values() for pid in (n.get("parcels") or {})}
    theirs = set(np.unique(z["place"])) - {""}
    owned, fitted = GR.fit(z, spec)
    bad = {k: v for k, v in fitted.items() if not v.get("ok")}
    print(f"{world.name}: cells {Path(p).name}; {len(ours & theirs)} of {len(ours)} parcels in the cells"
          + (f", {len(theirs - ours)} parcels of the cells not in the world" if theirs - ours else ""))
    for pid, v in sorted(bad.items()):
        name = next((n["parcels"][pid].get("name") for n in spec["nodes"].values() if pid in (n.get("parcels") or {})), pid)
        print(f"  fitted {pid} ({name}): size {v['size']}, {v['cells']} cells in the land"
              + (f", {v['added']} added beside it" if v.get("added") else "") + (f", {v['dropped']} left out" if v.get("dropped") else ""))
    if not bad:
        print("  every parcel is its own cells")
    return bad


def remake(world: Path, maker: str, args: str = "", pick: str | None = None, at: str | None = None) -> Path:
    at = at or subprocess.run(["git", "log", "-1", "--format=%H", "--", str(world)], cwd=ROOT, capture_output=True, text=True,
                              check=True).stdout.strip()
    if not at:
        raise SystemExit(f"{world}: not in git; give --at")
    tmp = Path(tempfile.mkdtemp(prefix="c2viz_land_"))
    wt, out = tmp / "tree", tmp / "out"
    subprocess.run(["git", "worktree", "add", "--detach", str(wt), at], cwd=ROOT, check=True, capture_output=True)
    try:
        cmd = [sys.executable, maker, *shlex.split(args), "--out", str(out)]
        print(f"remaking at {at[:10]}: {' '.join(cmd[1:])}", flush=True)
        subprocess.run(cmd, cwd=wt, check=True, env={**os.environ, "CYB_ROOT": str(wt), "PYTHONPATH": str(wt)})
        name = pick or yaml.safe_load(world.read_text()).get("name")
        src = next((p for p in sorted(out.rglob("*.cells.npz")) if p.name in (f"{name}.cells.npz", f"{pick}.cells.npz")), None)
        if src is None:
            raise SystemExit(f"the maker wrote no {name}.cells.npz (it wrote: {[p.name for p in out.rglob('*.cells.npz')]})")
        dst = world.with_name(world.stem + ".cells.npz")
        shutil.copy(src, dst)
        rep = src.with_name(src.name.replace(".cells.npz", ".report.json"))
        if rep.exists():                                                     # the generator's report, beside its cells
            shutil.copy(rep, world.with_name(world.stem + ".cells.report.json"))
        print(f"written {dst.relative_to(ROOT) if dst.is_relative_to(ROOT) else dst}")
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", str(wt)], cwd=ROOT, capture_output=True)
        shutil.rmtree(tmp, ignore_errors=True)
    check(world, dst)
    return dst


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m c2viz.land")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("world")
    c.add_argument("--cells")
    r = sub.add_parser("remake")
    r.add_argument("world")
    r.add_argument("--maker", required=True)
    r.add_argument("--args", default="")
    r.add_argument("--pick")
    r.add_argument("--at")
    a = ap.parse_args(argv)
    if a.cmd == "check":
        check(Path(a.world), Path(a.cells) if a.cells else None)
    else:
        remake(Path(a.world).resolve(), a.maker, a.args, a.pick, a.at)


if __name__ == "__main__":
    main()
