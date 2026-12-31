"""Which numbered version of the engine a run was played on (DE-6; docs/cybertron2/engine_versions/README.md).

A run records a hash of each of its engine's files. The run catalogue keeps them as one mark, `engine.files`, and the version, `engine.version`,
is worked out from it each time the catalogue is written: a version added later reaches the runs already played on it. What a run says of
itself is not used: some say a number of the old log's.
"""
from __future__ import annotations

import hashlib
import io
import itertools
import json
import re
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

HOME = Path(__file__).resolve().parents[2] / "docs/cybertron2/engine_versions"
NAME = re.compile(r"\d+\.\d+\.\d+")
FILES = re.compile(r"cybertron2/(engine|wild)/[^/]+\.py")


def order(v):
    return tuple(map(int, v.split(".")))


def versions(home=None) -> dict:
    """{version: its file}, oldest first."""
    got = {f.stem: yaml.safe_load(f.read_text()) for f in (home or HOME).glob("*.yaml") if NAME.fullmatch(f.stem)}
    return {v: {**got[v], "version": v} for v in sorted(got, key=order)}


def mark(modules) -> str | None:
    """One mark for a run's engine files (their names and hashes), whatever else it recorded."""
    mine = sorted((k, h) for k, h in (modules or {}).items() if FILES.fullmatch(k))
    return hashlib.sha256(json.dumps(mine).encode()).hexdigest()[:16] if mine else None


def marks(known=None) -> dict:
    """{mark: version}: each version as its file gives it, and with each other form of a file it lists under `also`."""
    out = {}
    for v, me in (versions() if known is None else known).items():
        also = me.get("also") or {}
        for pick in itertools.product(*([me["files"][k], *(x["hash"] for x in forms)] for k, forms in also.items())):
            out.setdefault(mark({**me["files"], **dict(zip(also, pick, strict=True))}), v)
    return out


def match(modules, known=None) -> str | None:
    return marks(known).get(mark(modules))


def number(rows, known=None) -> None:
    """Each catalogue line's `engine.version`, from its mark; None is an engine with no number. A line with no mark yet is left as it is, and
    so is every line where the versions are not at hand (the package without its repository)."""
    of = marks(known)
    for r in rows:
        e = r.get("engine") or {}
        if of and e.get("files"):
            e["version"] = of.get(e["files"])


def fill(rows, base, keep=None) -> list:
    """The mark for lines from before it was kept, read from each run's own record at `base` (the dataset's address). The names filled."""
    todo = [r for r in rows if not (r.get("engine") or {}).get("files")]
    if not todo:
        return []
    import pyarrow.parquet as pq

    def get(run, tries=5):
        try:
            return urllib.request.urlopen(f"{base}/runs/{run}/journal/meta.parquet", timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503) or not tries:
                raise
            time.sleep(min(60, int(e.headers.get("Retry-After") or 0) or 3 * (6 - tries)))
            return get(run, tries - 1)

    def one(r):
        at = keep and Path(keep) / f"{r['name']}-{r.get('of')}.json"        # `of`: the export it was read from; published again, read again
        if not (at and at.exists()):
            t = pq.read_table(io.BytesIO(get(r["name"])))
            prov = dict(zip(t.column(0).to_pylist(), t.column(1).to_pylist(), strict=True)).get("provenance") or "{}"
            if not at:
                return mark(json.loads(prov).get("modules"))
            at.parent.mkdir(parents=True, exist_ok=True)
            at.write_text(prov)
        return mark(json.loads(at.read_text()).get("modules"))

    with ThreadPoolExecutor(6) as pool:
        for r, m in zip(todo, pool.map(one, todo), strict=True):
            r.setdefault("engine", {})["files"] = m
    return [r["name"] for r in todo]
