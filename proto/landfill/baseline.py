"""The default-world baseline (W-114): today's generator with people, every configuration, seeds 1 to 3, no statement; what it refuses
and warns.

    python3 -m proto.landfill.baseline [jobs]      -> proto/landfill/results/baseline.json (about a minute a world)
"""
import contextlib
import io
import json
import os
import sys
import time
import traceback

from cybertron2.landgen import settle as ST, vocab as V, write as W

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = {"agents": {}, "days": 32, "calendar": {"season_days": 8}, "climate": {"era": "steady"}, "packs": ["wild"]}   # as the calibration suite


def one(cs):
    conf, seed = cs
    spec = {"generate": {"seed": seed, "configuration": conf}, **BASE}
    t = time.time()
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            world, cells, rep = W.generate(spec, "x.yaml", people=True, describe=False, out_path=None)
        r = {"conf": conf, "seed": seed, "refused": rep["refused"], "detail": {k: rep["checks"][k]["detail"] for k in rep["refused"]},
             "warn": [k for k, v in rep["checks"].items() if not v["ok"]]}
    except ST.Refused as e:
        r = {"conf": conf, "seed": seed, "refused": ["pin"], "detail": str(e)}
    except Exception:
        r = {"conf": conf, "seed": seed, "refused": ["crash"], "detail": traceback.format_exc()[-300:]}
    r["s"] = round(time.time() - t, 1)
    print(conf, seed, r["refused"], r["s"], flush=True)
    return r


if __name__ == "__main__":
    import multiprocessing as mp
    with mp.Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as pool:
        out = pool.map(one, [(c, s) for c in sorted(V.CONFIGS) for s in (1, 2, 3)], chunksize=1)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "results", "baseline.json"), "w"), indent=1)
