"""What a run's page is made from: the run's folder as published (here on disk, or fetched from the dataset), and its nights.

A night is the world as it stood when the day was over (the day's `memory` checkpoint). The checkpoints are gigabytes for a long run, so they
are read a few rows at a time and only what the page needs of each is kept, in the cache: a build that stops goes on where it was."""
from __future__ import annotations

import json
import pickle
import zlib
from pathlib import Path

from cybertron2.engine import journal as JN
from cybertron2.engine.tables import Published

JOURNAL = ("steps", "events", "changes", "responses", "requests", "blobs", "parts", "data")
TABLES = ("people", "nights", "goods", "acts", "happenings", "households", "trades", "diaries")


class Run:
    def __init__(self, local: Path, far: Published | None = None):
        """`local` holds the run's small files; `far` is where its checkpoints are, when not there too."""
        self.at, self.near, self.far = Path(local), Published(local), far or Published(local)
        self.name = self.near.name
        self.spec = json.loads((self.at / "run.json").read_text())["spec"]
        self.done = {(s["step"], s["attempt"]) for s in self.near.rows("journal/steps.parquet", ["step", "attempt", "status"]) if s["status"] == "committed"}

    def meals(self) -> dict:
        """{food: meals in one of it}, as the run was played (the engine's data is kept with each run)."""
        items = json.loads(self.near.rows("journal/data.parquet", filters=[("name", "=", "ITEMS")])[0]["content"])
        return {i: float(v["food"]) for i, v in items.items() if v.get("food")}

    def rows(self, name, columns=None, filters=None) -> list:
        """A table's rows; of the journal's, only those of steps that stood (a step begun again leaves its first try behind)."""
        part = "journal" if name in JOURNAL else "views" if name == "messages" else "tables"
        return self.near.rows(f"{part}/{name}.parquet", columns, filters)

    def changes(self, kinds) -> list:
        got = self.rows("changes", ["day", "step", "attempt", "primitive", "place", "arguments", "result"], [("primitive", "in", list(kinds))])
        return [x for x in got if (x["step"], x["attempt"]) in self.done]

    def day(self, d) -> dict:
        return json.loads((self.at / "viewer" / "day" / f"{d}.json").read_text())

    def days(self) -> int:
        return len(list((self.at / "viewer" / "day").glob("*.json")))

    def nights(self, take, last, jobs=4) -> tuple:
        """({day: take(world)}, last(the last night's world))."""
        import pyarrow.parquet as pq
        keep = self.at / "nights"
        keep.mkdir(exist_ok=True)
        with self.far.open("journal/checkpoints.parquet") as f:
            pf = pq.ParquetFile(f)
            keys = [(r["step"], r["attempt"]) for r in pf.read(columns=["step", "attempt"]).to_pylist()]
            sizes = [pf.metadata.row_group(g).num_rows for g in range(pf.metadata.num_row_groups)]
        want, k = [], 0
        for g, n in enumerate(sizes):
            want.append([(i, int(keys[k + i][0].split(".")[0][1:])) for i in range(n) if keys[k + i] in self.done and keys[k + i][0].endswith(".memory")])
            k += n
        end = max(d for w in want for _, d in w)
        todo = [(self.at, self.far.base, bool(self.far.fs), g, w, take, last, end) for g, w in enumerate(want) if w and not all((keep / f"{d}.pkl").exists() for _, d in w)]
        if len(todo) > 1 and jobs > 1:
            from concurrent.futures import ProcessPoolExecutor
            with ProcessPoolExecutor(jobs) as ex:
                list(ex.map(_group, todo))
        else:
            for t in todo:
                _group(t)
        load = lambda n: pickle.loads((keep / f"{n}.pkl").read_bytes())
        return {d: load(d) for w in want for _, d in w}, load("last")


def _group(job) -> None:
    """One group of checkpoints, in a process of its own."""
    import pyarrow.parquet as pq
    local, base, hub, g, want, take, last, end = job
    fs = None
    if hub:
        from huggingface_hub import HfFileSystem
        fs = HfFileSystem()
    keep, want = Path(local) / "nights", dict(want)
    parts = {r["sha"]: r["z"] for r in Published(local).rows("journal/parts.parquet")} if (Path(local) / "journal/parts.parquet").exists() else {}
    with Published(base, fs).open("journal/checkpoints.parquet") as f:
        k = 0
        for b in pq.ParquetFile(f).iter_batches(batch_size=2, row_groups=[g], columns=["z"]):
            for i in range(len(b)):
                d = want.get(k)
                k += 1
                if d is None or (keep / f"{d}.pkl").exists() and d != end:
                    continue
                w = json.loads(JN.unpack(zlib.decompress(b.column(0)[i].as_py()).decode(), lambda h: zlib.decompress(parts[h]).decode()))["world"]
                w = w.get("s", w)
                if d == end:
                    _save(keep / "last.pkl", last(w))
                _save(keep / f"{d}.pkl", take(w))


def _save(path, x) -> None:
    path.with_suffix(".tmp").write_bytes(pickle.dumps(x))
    path.with_suffix(".tmp").rename(path)


def fetch(name: str, cache: Path, repo: str, revision: str) -> Run:
    """A published run: its small files into the cache (from the dataset at one revision), its checkpoints left there to be read in parts. The days
    as the map draws them (viewer/day) are built here when the dataset has not all of them."""
    import shutil
    from concurrent.futures import ThreadPoolExecutor

    from huggingface_hub import HfFileSystem, hf_hub_download
    fs, base, at = HfFileSystem(), f"datasets/{repo}@{revision}/runs/{name}", Path(cache) / "runs" / name
    there = {p.split(f"/runs/{name}/", 1)[1] for p in fs.find(base)}
    small = ({"run.json", "manifest.json", "tables/index.json", "views/messages.parquet"} | {f"journal/{t}.parquet" for t in JOURNAL}
             | {f"tables/{t}.parquet" for t in TABLES}) & there
    get = lambda f: None if (at / f).exists() else hf_hub_download(repo_id=repo, filename=f"runs/{name}/{f}", repo_type="dataset", revision=revision, local_dir=cache)
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(get, small))
    run = Run(at, Published(base, fs))
    n = len({s for s, _ in run.done if s.endswith(".memory")})
    exported = json.loads((at / "manifest.json").read_text())["exported"]
    made = at / "tables" / "index.json"
    if not made.exists() or json.loads(made.read_text())["of"] != exported:      # published without tables, or again since they were made: made here
        from cybertron2.engine import tables as TB
        tmp = Path(cache) / "lean" / f"{name}.tables"
        TB.write(run.far, tmp, exported)
        shutil.rmtree(at / "tables", ignore_errors=True)
        shutil.move(tmp / "runs" / name / "tables", at / "tables")
        shutil.rmtree(tmp)
    days = [f for f in there if f.startswith("viewer/day/")]
    if run.days() < n:
        if len(days) >= n:
            with ThreadPoolExecutor(8) as ex:
                list(ex.map(get, [*days, "viewer/head.json"]))
        else:
            from c2viz.site import viewer_publish as VP
            tmp = Path(cache) / "lean" / name
            r = VP.about(name, run.spec) | {"revision": revision}
            VP.build_run(r, VP.lean_import(repo, "runs", name, revision, tmp / "run"), tmp / "cache", "runs", tmp / "out")
            shutil.rmtree(at / "viewer", ignore_errors=True)
            shutil.move(tmp / "out" / "runs" / name / "viewer", at / "viewer")
            shutil.rmtree(tmp, ignore_errors=True)
    return run
