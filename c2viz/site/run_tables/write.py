"""The files themselves: rows sorted by day (or by person), a group of rows for each part a page asks for, and an index of where each lies."""
from __future__ import annotations

import io
import json
import os
import shutil
from pathlib import Path

TEN = 10                                       # days together in the tables a transcript reads (the page's own step)
VERSION = 1


def said(x) -> str:
    return json.dumps(x, separators=(",", ":"), ensure_ascii=False)


def table(cols: list, rows: list, group) -> tuple:
    """(a Parquet file, its index): `rows` sorted by their first column, those with the same group(first) in one row group."""
    import pyarrow as pa
    import pyarrow.parquet as pq
    kinds = {"s": pa.string(), "i": pa.int32(), "b": pa.bool_(), "si": pa.list_(pa.int32()), "ss": pa.list_(pa.string())}
    names, shape = [c for c, _ in cols], pa.schema([pa.field(c, kinds[k]) for c, k in cols])
    rows, b, at, i = sorted(rows, key=lambda r: r[0]), io.BytesIO(), [], 0
    few = [c for c, k in cols if k == "s" and c in ("name", "from", "to", "where", "kind")]
    w = pq.ParquetWriter(b, shape, compression="zstd", compression_level=12, use_dictionary=few, write_statistics=False)
    while i < len(rows):
        g, j = group(rows[i][0]), i
        while j < len(rows) and group(rows[j][0]) == g:
            j += 1
        w.write_table(pa.Table.from_pylist([dict(zip(names, r, strict=True)) for r in rows[i:j]], shape), row_group_size=1 << 30)
        at.append([g, i, j])
        i = j
    w.close()
    b = b.getvalue()
    return b, {"size": len(b), "foot": int.from_bytes(b[-8:-4], "little") + 8, "at": at}


def head(run) -> dict:
    """The map's world, with its ground as the map lays it out (layout.js), which takes a browser most of a minute for the largest. Runs of one
    world share it. Without node here, the page works it out itself."""
    import hashlib
    import subprocess

    from c2viz.build import bundle
    H = json.loads((run.at / "viewer" / "head.json").read_text())
    H["meta"]["source"] = run.name                                              # (older builds wrote the folder it was read from, on whose machine)
    if not shutil.which("node"):
        return H
    js = bundle()
    kept = run.at.parent.parent / "layouts" / f"{hashlib.sha256((said(H['static']) + js).encode()).hexdigest()[:20]}.json"
    if not kept.exists():
        kept.parent.mkdir(exist_ok=True)
        code = kept.with_suffix(f".{os.getpid()}.js")                            # (two runs of one world may be built at once)
        code.write_text(js)
        r = subprocess.run(["node", str(Path(__file__).with_name("layout.js")), str(code)], input=said({"head": H, "day": run.day(0)}), capture_output=True, text=True, check=True)
        code.write_text(r.stdout)
        code.rename(kept)
    return H | {"layout": json.loads(kept.read_text())}


def write(run, out, core, more, M, R, thought, sensed, held, mind) -> dict:
    """{file: its size}"""
    from .minds import slug
    dest = Path(out) / "runs" / run.name / "site"
    shutil.rmtree(dest, ignore_errors=True)
    dest.mkdir(parents=True)
    js = lambda x: None if x is None else said(x)
    tens, same = (lambda d: d // TEN), (lambda x: x)
    T = {"replies": ([("day", "i"), ("name", "s"), ("why", "s"), ("acts", "s"), ("thought", "b"), ("talk", "s"), ("evening", "s"), ("did", "s"), ("heard", "si"), ("memory", "s")],
                     [[d, n, o.get("w"), js(o.get("a")), bool(o.get("th")), js(o.get("tk")), o.get("ev"), js(o.get("did")), o.get("he"), o.get("mem")] for (n, d), o in R.items()], tens),
         "thinking": ([("day", "i"), ("name", "s"), ("text", "s")], [[d, n, t] for (n, d), t in thought.items()], tens),
         "messages": ([("day", "i"), ("n", "i"), ("time", "i"), ("from", "s"), ("to", "s"), ("text", "s"), ("kind", "i"), ("where", "s")], [[m[0], i, *m[1:]] for i, m in enumerate(M)], tens),
         "senses": ([("day", "i"), ("name", "s"), ("kind", "s"), ("words", "ss"), ("of", "s")],
                    [[d, n, g[0], g[1], g[2] if len(g) > 2 else None] for n, v in sensed.items() for d, gs in v.items() for g in gs if g[0] not in "xpw"], tens),
         "holdings": ([("day", "i"), ("kind", "s"), ("name", "s"), ("what", "s")], [[d, k, n, said(x)] for d, k, n, x in held], tens),
         "minds": ([("name", "s"), ("part", "i"), ("what", "s")], [[slug(n), p, said(x)] for n, p, x in mind], same),
         "map": ([("day", "i"), ("what", "s")], [[d, (run.at / "viewer" / "day" / f"{d}.json").read_text()] for d in range(run.days())], same)}
    index, feet = {}, b""
    for k, (cols, rows, group) in T.items():
        b, index[k] = table(cols, rows, group)
        index[k]["at0"] = len(feet)
        feet += b[-index[k]["foot"]:]
        (dest / f"{k}.parquet").write_bytes(b)
    (dest / "feet.bin").write_bytes(feet)
    (dest / "index.json").write_text(said({"version": VERSION, "ten": TEN, "tables": index}))
    (dest / "core.json").write_text(said(core))
    (dest / "more.json").write_text(said(more))
    (dest / "head.json").write_text(said(head(run)))
    return {f.name: f.stat().st_size for f in sorted(dest.iterdir())}
