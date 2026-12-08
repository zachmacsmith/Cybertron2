"""A built world: what the generator made, kept as a directory named by its content and never edited after it is written (DV-5;
proposals/world_as_built.md §2.2, §2.4, §2.6).

    <store>/<world id>/
        manifest.json     format, world id, hashes (statement, land, each layer, report, definitions), the code that made it,
                          layers a script changed after the generator, the attempt this world was
        statement.yaml    the statement as given, generate: block and all
        world.yaml        the world in the engine's format today, compiled from the layers; generated.world names its id
        land/cells.npz    the land whole, every cell field the generator made
        stages/           one layer a stage (land, places, holdings, people, work, minds: landgen/layers.py; DV-7, DV-13, DV-14): a build may
                          start at any stage from the layers before it (read_stages)
        report.json       the generator's report (checks, pins, targets, measures)
        creation.jsonl    how it came to be this world: the generator's events in order, then the attempt
        picture.png       optional

The store is `$CYBERTRON2_WORLDS`, else `worlds/` at the repository's root (kept out of git). The attempts log, one line per world
tried whether kept or not, is `attempts.py`.

The world id hashes the statement, the land and the layers, not the report, the creation record or the code: two builds that made
the same world are one world, whatever made them. Equality means the same statement, land and layers (the engine's day-0 input).
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import yaml

FORMAT = 3                     # 2: the stages' layers (DV-7); 3: the society's stages holdings, work and minds (DV-13, DV-14)
ROOT = Path(__file__).resolve().parents[2]
GENERATOR = ("cybertron2/landgen", "cybertron2/peoplegen", "cybertron2/wild", "cybertron2/world_format")
# Settings of a run, not of the world (world_as_built.md §2.1): how long, which models, what they see and remember, bot policies, a
# script of interventions. A first cut, from what the engine reads (run.py, core.py, prompt.py): what a world is stays in the world.
RUN_SETTINGS = {"days", "cast", "view", "llm", "memory", "prompt", "household_models", "bots", "bot_livelihood", "bot_travel",
                "bot_reap", "script", "describe"}


def world_part(x: dict) -> dict:
    """A statement or a world without its run settings."""
    return {k: v for k, v in x.items() if str(k) not in RUN_SETTINGS}


def statement_hash(statement: dict) -> str:
    """The statement as a world's manifest names it: its world part (run settings left out)."""
    return sha(world_part(plain(statement)))


def family_hash(statement: dict) -> str:
    """The statement without its seeds: every seed tried of one statement shares it (the attempts log groups by it)."""
    st = world_part(plain(statement))
    st.pop("seed", None)
    if isinstance(st.get("generate"), dict):
        st["generate"] = {k: v for k, v in st["generate"].items() if k != "seed"}
    return sha(st)


def run_part(x: dict) -> dict:
    return {k: v for k, v in x.items() if str(k) in RUN_SETTINGS}


def store() -> Path:
    return Path(os.environ.get("CYBERTRON2_WORLDS") or ROOT / "worlds")


def canon(x):
    """A value as plain JSON in a fixed order: keys as text and sorted (a YAML `on:` key loads as True), tuples as lists, numpy
    values as Python's, sets sorted."""
    if isinstance(x, dict):
        return {str(k): canon(v) for k, v in sorted(x.items(), key=lambda kv: str(kv[0]))}
    if isinstance(x, (list, tuple)):
        return [canon(v) for v in x]
    if isinstance(x, (set, frozenset)):
        return sorted((canon(v) for v in x), key=str)
    if isinstance(x, np.generic):
        return x.item()
    if isinstance(x, np.ndarray):
        return x.tolist()
    return x


def plain(x):
    """A value YAML can write and read back as the same thing: tuples as lists, numpy values as Python's; keys and their order
    kept (a statement from a script may hold either: yaml.safe_dump refuses both)."""
    if isinstance(x, dict):
        return {(k.item() if isinstance(k, np.generic) else k): plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    if isinstance(x, np.generic):
        return x.item()
    if isinstance(x, np.ndarray):
        return x.tolist()
    return x


def sha(x) -> str:
    """The hash of a value (canonical JSON) or of bytes."""
    b = x if isinstance(x, bytes) else json.dumps(canon(x), separators=(",", ":"), default=str).encode()
    return hashlib.sha256(b).hexdigest()


def land_hashes(cells: dict) -> dict:
    """Each cell field's hash: its dtype, shape and bytes."""
    out = {}
    for k in sorted(cells):
        a = np.asarray(cells[k])
        out[k] = sha(f"{a.dtype.str}{a.shape}".encode() + np.ascontiguousarray(a).tobytes())
    return out


def layer_hashes(world: dict) -> dict:
    """Each top-level part of the world (nodes, roads, buildings, herds, agents, ...), its own hash; `generated` without the id;
    run settings left out."""
    out = {}
    for k, v in world_part(world).items():
        if k == "generated":
            v = {kk: vv for kk, vv in (v or {}).items() if kk != "world"}
        out[str(k)] = sha(v)
    return out


def world_id(statement: dict, cells: dict, world: dict) -> str:
    return sha({"format": FORMAT, "statement": sha(world_part(statement)), "land": land_hashes(cells),
                "layers": layer_hashes(world)})[:16]


def code() -> dict:
    """The code that made the world: git commit and dirty flag, a hash over the generator's own modules, and one over all of
    cybertron2 (the generator reads the engine's tables, capacity and people code too)."""
    import subprocess
    git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True).stdout.strip()
    mods = {str(p.relative_to(ROOT)): sha(p.read_bytes())[:16] for p in sorted((ROOT / "cybertron2").rglob("*.py"))}
    gen = {k: v for k, v in mods.items() if k.startswith(GENERATOR)}
    return {"git": git("rev-parse", "HEAD") or None, "dirty": bool(git("status", "--porcelain", "--untracked-files=no")),
            "generator_sha": sha(gen)[:16], "code_sha": sha(mods)[:16], "python": sys.version.split()[0]}


def definitions() -> str:
    """The engine's data tables the generator and the engine share (items, techniques, covers, ...), as one hash."""
    from cybertron2.engine import journal as JN
    return sha(JN.frozen_tables())[:16]


def write(statement: dict, world: dict, cells: dict, report: dict, *, made: dict | None = None, attempt: dict | None = None,
          picture: str | None = None, root: Path | None = None) -> tuple[str, Path]:
    """Write a built world into the store; returns (its id, its directory). `made`: the layer hashes as the generator left them
    (report["_made"]), so layers a script changed afterwards are named in the manifest. `attempt`: the line of the attempts log
    this world was kept from. The same world written twice is one directory: the first is kept, unchanged."""
    root = Path(root or store())
    statement = plain(statement)
    wid = world_id(statement, cells, world)
    out = root / wid
    world = dict(world)
    world["generated"] = {**(world.get("generated") or {}), "world": wid}
    if out.exists():
        return wid, out
    root.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=f".{wid}.", dir=root))
    (tmp / "land").mkdir()
    np.savez_compressed(tmp / "land" / "cells.npz", **cells)
    with open(tmp / "statement.yaml", "w") as f:
        yaml.safe_dump(statement, f, sort_keys=False, allow_unicode=True, width=140)
    with open(tmp / "world.yaml", "w") as f:
        f.write(f"# A built world, {wid} (cybertron2/world_format; DV-5). The engine's format without the run's settings (those are in\n"
                f"# statement.yaml: manifest.run_settings); the manifest says what made it.\n")
        yaml.safe_dump(world_part(world), f, sort_keys=False, allow_unicode=True, width=140)
    rep = {k: v for k, v in report.items() if not str(k).startswith("_")}
    (tmp / "report.json").write_text(json.dumps(rep, indent=1, default=str))
    layers = layer_hashes(world)
    edited = sorted(k for k in set(layers) | set(made or {}) if made is not None and layers.get(k) != made.get(k))
    with open(tmp / "creation.jsonl", "w") as f:
        for ev in report.get("_creation") or []:
            f.write(json.dumps(canon(ev), default=str) + "\n")
        if edited:
            f.write(json.dumps({"event": "edited after the generator", "layers": edited, "by": Path(sys.argv[0]).name}) + "\n")
        if attempt:
            f.write(json.dumps({"event": "kept", **canon(attempt)}, default=str) + "\n")
    if picture and os.path.exists(picture):
        shutil.copy(picture, tmp / "picture.png")
    stages = write_stages(tmp / "stages", report.get("_layers") or {})
    manifest = {
        "format": FORMAT, "world": wid, "written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "statement": statement_hash(statement), "stages": stages, "run_settings": sorted(str(k) for k in run_part(statement)), "land": land_hashes(cells), "layers": layers, "report": sha(rep),
        "definitions": definitions(), "code": code(), "seed": report.get("seed"),
        "refused": report.get("refused") or [],
        "edited_after_generation": {"layers": edited, "by": Path(sys.argv[0]).name} if edited else None,
        "attempt": attempt}
    (tmp / "manifest.json").write_text(json.dumps(canon(manifest), indent=1, default=str))
    try:
        tmp.rename(out)
    except OSError:                                                         # written meanwhile by another process: the same world
        shutil.rmtree(tmp, ignore_errors=True)
    return wid, out


def write_stages(d: Path, layers: dict) -> dict:
    """Each stage's layer as stages/<stage>.json and, where it holds arrays, stages/<stage>.npz; {stage: its hash}."""
    from cybertron2.landgen import layers as LY
    out = {}
    if not layers:
        return out
    d.mkdir()
    for name in LY.STAGES:
        if name not in layers:
            continue
        doc, arrays = LY.to_files(layers[name])
        text = LY.dump(doc)
        (d / f"{name}.json").write_text(text)
        if arrays:
            np.savez_compressed(d / f"{name}.npz", **arrays)
        out[name] = sha({"doc": sha(text.encode()), "arrays": land_hashes(arrays)})
    return out


def read_stages(path, upto: str | None = None) -> dict:
    """A built world's layers, checked against its manifest: {stage: layer}, those before `upto` when it is given (a build from
    `upto` reads only these: landgen.write.generate(..., start=upto, before=...))."""
    from cybertron2.landgen import layers as LY
    path = Path(path)
    m = json.loads((path / "manifest.json").read_text())
    if m.get("format") != FORMAT:
        raise ValueError(f"{path}: world format {m.get('format')}, this code reads {FORMAT}")
    names = LY.STAGES[: LY.STAGES.index(upto)] if upto else [n for n in LY.STAGES if n in (m.get("stages") or {})]
    out = {}
    for name in names:
        f = path / "stages" / f"{name}.json"
        if not f.exists():
            raise ValueError(f"{path}: no {name} layer")
        text = f.read_text()
        arrays = {}
        if (path / "stages" / f"{name}.npz").exists():
            with np.load(path / "stages" / f"{name}.npz", allow_pickle=False) as z:
                arrays = {k: z[k] for k in z.files}
        if sha({"doc": sha(text.encode()), "arrays": land_hashes(arrays)}) != (m.get("stages") or {}).get(name):
            raise ValueError(f"{path}: the {name} layer is not as built")
        out[name] = LY.from_files(LY.load(text), arrays)
    return out


def find(wid: str, root: Path | None = None) -> Path | None:
    p = Path(root or store()) / wid
    return p if (p / "manifest.json").exists() else None


def read(path) -> dict:
    """A built world read back and checked: its manifest, statement, world, cells and report. A layer or a cell field whose hash
    is not the manifest's is refused, and so is a format this code does not know."""
    path = Path(path)
    m = json.loads((path / "manifest.json").read_text())
    if m.get("format") != FORMAT:
        raise ValueError(f"{path}: world format {m.get('format')}, this code reads {FORMAT}")
    with open(path / "world.yaml") as f:
        world = yaml.safe_load(f)
    with open(path / "statement.yaml") as f:
        statement = yaml.safe_load(f)
    with np.load(path / "land" / "cells.npz", allow_pickle=False) as z:
        cells = {k: z[k] for k in z.files}
    lh, ch = layer_hashes(world), land_hashes(cells)                       # both ways: a layer or a field gone is caught too
    bad = [k for k in sorted(set(m["layers"]) | set(lh)) if m["layers"].get(k) != lh.get(k)]
    bad += [f"land.{k}" for k in sorted(set(m["land"]) | set(ch)) if m["land"].get(k) != ch.get(k)]
    if statement_hash(statement) != m["statement"]:
        bad.append("statement")
    if bad:
        raise ValueError(f"{path}: not as built ({', '.join(bad)})")
    return {"manifest": m, "statement": statement, "world": world, "cells": cells,
            "report": json.loads((path / "report.json").read_text())}
