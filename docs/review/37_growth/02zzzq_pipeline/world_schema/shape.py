"""Build one world and print each layer's shape: key paths, types, sizes (two levels into records)."""
import sys, io, contextlib, copy, json, os
sys.path.insert(0, "/home/user/Cybertron2")
from cybertron2.landgen import write as W, layers as LY
spec = {"generate": {"seed": 12, "configuration": "basin in a ring of hills"}, "agents": {}, "days": 32,
        "calendar": {"season_days": 8}, "climate": {"era": "steady"}, "packs": ["wild", "water"]}
with contextlib.redirect_stdout(io.StringIO()):
    world, cells, rep = W.generate(copy.deepcopy(spec), None, people=True)
made = rep["_layers"]
def shape(x, depth=0, maxd=3):
    import numpy as np
    if isinstance(x, dict):
        if depth >= maxd: return f"dict[{len(x)}]"
        ks = list(x)
        if len(ks) > 12 and all(isinstance(v, dict) for v in x.values()):   # a table of records: show one
            k0 = ks[0]
            return {f"<{len(ks)} ids, e.g. {k0}>": shape(x[k0], depth+1, maxd)}
        return {k: shape(v, depth+1, maxd) for k, v in x.items()}
    if isinstance(x, list):
        return f"list[{len(x)}]" + (f" of {type(x[0]).__name__}" if x else "")
    if hasattr(x, "shape"): return f"array{tuple(x.shape)} {x.dtype}"
    return type(x).__name__
out = {}
for st in LY.STAGES:
    L = made.get(st)
    if L is None: continue
    doc, arrays = LY.to_files(L)
    out[st] = {"doc": shape(doc, 0, 4), "arrays": {k: f"{tuple(v.shape)} {v.dtype}" for k, v in arrays.items()},
               "json_bytes": len(json.dumps(doc, default=str))}
json.dump(out, open(sys.argv[1], "w"), indent=1, default=str)
print("ok", {k: v["json_bytes"] for k, v in out.items()})
