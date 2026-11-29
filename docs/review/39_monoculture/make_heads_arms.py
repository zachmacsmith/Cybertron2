"""Fallowmere and the Scattering with each household's head on Opus 5.5 and everyone else on Haiku 5.5, the head's model passing with
the headship (D5-26, W-216): the worlds the 5.5 monoculture arms ran (mono_m1_opus55, mono_m5_opus55), the models only changed.

    python3 docs/review/39_monoculture/make_heads_arms.py
"""
import copy
import os
import sys

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from cybertron2.engine.world import World  # noqa: E402

HEAD, REST = "claude-opus-5-5", "claude-haiku-5-5"
OUT = os.path.join(ROOT, "cybertron2/specs/mono")


def make(src, name):
    w = yaml.safe_load(open(os.path.join(OUT, src)))
    heads = {h["offices"]["head"] for h in World(copy.deepcopy(w)).s["institutions"].values() if h.get("kind") == "household"}
    x = copy.deepcopy(w)
    x["name"] = name
    x.pop("household_models", None)                                        # the seat decides, not the household
    x["seat_models"] = {"head": HEAD, "rest": REST}
    x["cast"] = {"head": HEAD, "middle": REST, "rest": REST, "youth": REST}
    for n, a in x["agents"].items():
        if a.get("stage") in ("youth", "adult", "elder"):
            a["model"] = HEAD if n in heads else REST
    path = os.path.join(OUT, f"{name}.yaml")
    with open(path, "w") as f:
        f.write(f"# {name}: {src[:-5]} with each household's head on {HEAD} and everyone else on {REST}, the seat passing with the "
                "headship (D5-26, W-216); made by docs/review/39_monoculture/make_heads_arms.py. Do not edit.\n")
        yaml.safe_dump(x, f, sort_keys=False, allow_unicode=True, width=200)
    print(path, "heads:", sorted(heads), {n: a["model"][7:] for n, a in x["agents"].items() if a.get("model")})


if __name__ == "__main__":
    make("mono_m1_opus55.yaml", "mono_m1_heads")
    make("mono_m5_opus55.yaml", "mono_m5_heads")
