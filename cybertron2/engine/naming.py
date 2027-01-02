"""What a run is called, and which run it is (DE-3).

A name is made by the engine when a run starts, never typed: `20261224-131104_fallowmere_opus56`, its start (UTC), its world (`world` in the
world file, else its `name`) and who plays. One model: `opus56`. Household heads on another model than the rest: `opus56-haiku55`, heads
first. Peoples: `ash-fable52-haiku55_reed-opus55-haiku55`. More than two models in a place of one: `mixed`. The seed, the engine and the
settings are in the record, not the name; what a run was for is in the experiments table (experiments.py).

A name says what a run is to a reader; its `run_id`, made at its start and kept through every resume, says which run it is to the engine.
Publishing refuses a name that is on the Hub under another id."""
from __future__ import annotations

import collections
import json
import re
import time
import uuid
from pathlib import Path

from cybertron2.engine import journal as JN

RUNS = "runs"                                  # where runs go unless --dir says


def slug(text) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")


def short(model) -> str:
    """claude-opus-5-6 -> opus56; claude-haiku-4-5-20251001 -> haiku45; bot -> bot."""
    m = re.match(r"(?:claude-)?([a-z]+)((?:-\d{1,2})*)(?:-\d{6,})?$", str(model))
    return m.group(1) + m.group(2).replace("-", "") if m else slug(model)


def players(w) -> str:
    """Who plays, for a name: by people, heads before the rest."""
    from cybertron2.engine import tables as TB
    from cybertron2.engine.owners import people as PE
    kin = TB.peoples_of(w.spec, w.s)
    heads = {(h.get("offices") or {}).get("head") for h in w.s["institutions"].values() if h.get("kind") == "household"}
    seats = {} if w.spec.get("bots") else w.spec.get("seat_models") or {}
    who = collections.defaultdict(lambda: {"head": set(), "rest": set()})
    for n, a in w.s["people"].items():
        if not a.get("model") or PE.minor(w, n):
            continue
        seat, model = "head" if n in heads else "rest", str(a["model"])
        if model != "bot" and not model.startswith("human"):
            model = seats.get(seat) or model                                # (seated at the first dawn: life.seat_models)
        who[kin.get(n)][seat].add(short(model))

    def group(x):
        h, r = ("mixed" if len(s) > 1 else next(iter(s), None) for s in (x["head"], x["rest"]))
        if len(x["head"] | x["rest"]) > 2:
            return "mixed"
        return h if h == r or not r else r if not h else f"{h}-{r}"
    said = {p: group(x) for p, x in who.items()}
    if len(said) < 2 or len(set(said.values())) == 1:                       # everyone alike: no need to say it by people
        return next(iter(said.values()), "nobody")
    return "_".join(f"{slug(re.sub('folk$', '', p or 'others'))}-{m}" for p, m in sorted(said.items(), key=lambda x: x[0] or "~"))


def new_dir(w, under=RUNS, now=None) -> Path:
    """The folder of a new run, made: two started in one second get `-2`, `-3` on the later."""
    name = "_".join((time.strftime("%Y%m%d-%H%M%S", time.gmtime(now)), slug(w.spec.get("world") or w.spec.get("name") or "world"), players(w)))
    Path(under).mkdir(parents=True, exist_ok=True)
    i = 1
    while True:
        out = Path(under) / (name if i == 1 else f"{name}-{i}")
        try:
            out.mkdir()
            return out
        except FileExistsError:
            i += 1


def branch_dir(run, responders=None, under=None) -> Path:
    """The folder of a run branched from `run`: beside it, unless told where; its players as they are at the branch."""
    from cybertron2.engine.world import World
    spec = json.loads(dict(JN.read(Path(run) / "run.db", "SELECT key, value FROM meta"))["spec"])
    for name, who in (responders or {}).items():
        spec["agents"][name]["model"] = who.split(":", 1)[1] if who.startswith("model:") else who
    return new_dir(World(spec), under or Path(run).parent)


# ---------------------------------------------------------------------- which run it is
def new_id() -> str:
    return uuid.uuid4().hex


def _identity(meta: dict, started) -> str | None:
    """A run's id; one from before ids is known by the moment its first step began, which no two runs share and a resume keeps."""
    return json.loads(meta["run_id"]) if meta.get("run_id") else f"started:{started}" if started else None


def identity(run) -> str | None:
    db = Path(run) / "run.db"
    return _identity(dict(JN.read(db, "SELECT key, value FROM meta WHERE key = 'run_id'")), JN.read(db, "SELECT MIN(started) FROM steps")[0][0])


def published_identity(repo, name, fs=None) -> str | None:
    """The id of the run on the Hub under this name; None when the name is free; "unknown" for one that has no journal."""
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    from huggingface_hub import HfFileSystem
    fs, base = fs or HfFileSystem(), f"datasets/{repo}/runs/{name}"
    if not fs.exists(base):
        return None
    if not fs.exists(f"{base}/journal/steps.parquet"):
        return "unknown"
    with fs.open(f"{base}/journal/meta.parquet") as f:
        meta = {r["key"]: r["value"] for r in pq.read_table(f, columns=["key", "value"], filters=[("key", "=", "run_id")]).to_pylist()}
    with fs.open(f"{base}/journal/steps.parquet") as f:
        return _identity(meta, pc.min(pq.read_table(f, columns=["started"])["started"]).as_py())


def refuse_taken(runs, repo, fs=None) -> None:
    """Stop before anything goes up if a name is on the Hub as another run."""
    for r in map(Path, runs):
        there = published_identity(repo, r.name, fs)
        if there is not None and there != (identity(r) if (r / "run.db").exists() else "unknown"):
            raise SystemExit(f"{r.name}: this name is on the Hub already, as another run ({there}): nothing uploaded")
