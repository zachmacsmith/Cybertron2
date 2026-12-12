"""People alive and food held by day for the Haiku 5.5 repeat runs (seeds 2312 to 2316, W-220), saved to seed_series.json so the
over-time charts can draw the six-seed band without reading the journals again. Series from mono_population.py and mono_food.py.

    python3 docs/review/39_monoculture/seed_series.py [/home/user/mono1]
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mono_food as MF  # noqa: E402
import mono_population as MP  # noqa: E402

RUNS = [f"{w}_haiku55_s{s}" for w in ("m1b", "m5") for s in range(2312, 2317)] + [f"{w}_sonnet55_s{s}" for w in ("m1b", "m5") for s in (2312, 2313)]


def one(path):
    xs, ys, born = MP.series(path)
    fx, fy = MF.series(path)
    return {"pop": (xs, ys), "food": (fx, fy), "born": born}


def main(root="/home/user/mono1"):
    with ProcessPoolExecutor(12) as ex:
        out = dict(zip(RUNS, ex.map(one, [os.path.join(root, r) for r in RUNS])))
    json.dump(out, open(os.path.join(HERE, "seed_series.json"), "w"))
    print(len(out), "runs")


if __name__ == "__main__":
    main(*sys.argv[1:])
