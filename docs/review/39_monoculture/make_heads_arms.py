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


def make(src, name, head=None):
    HEAD = head or globals()["HEAD"]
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


def control(src, name):
    """The all-Haiku arm run again on the current engine (O-220, Zach 29 Nov: "do the all haiku runs on the curent engine"), so the
    heads arms are read against a control without the plough-fix confound (D5-24): the spec unchanged but its name."""
    x = yaml.safe_load(open(os.path.join(OUT, src)))
    x["name"] = name
    path = os.path.join(OUT, f"{name}.yaml")
    with open(path, "w") as f:
        f.write(f"# {name}: {src[:-5]} unchanged, run on the engine of 29 Nov (D5-20 to D5-26) as the control for the heads arms "
                "(O-220); made by docs/review/39_monoculture/make_heads_arms.py. Do not edit.\n")
        yaml.safe_dump(x, f, sort_keys=False, allow_unicode=True, width=200)
    print(path)


def renamed(src, name, why):
    """A copy of an arm's spec under a new name, the world and its models unchanged."""
    x = yaml.safe_load(open(os.path.join(OUT, src)))
    x["name"] = name
    path = os.path.join(OUT, f"{name}.yaml")
    with open(path, "w") as f:
        f.write(f"# {name}: {src[:-5]} unchanged, {why}; made by docs/review/39_monoculture/make_heads_arms.py. Do not edit.\n")
        yaml.safe_dump(x, f, sort_keys=False, allow_unicode=True, width=200)
    print(path)


if __name__ == "__main__":
    make("mono_m1_opus55.yaml", "mono_m1_heads")
    make("mono_m5_opus55.yaml", "mono_m5_heads")
    control("mono_m1_haiku55.yaml", "mono_m1_haiku55_e29")
    control("mono_m5_haiku55.yaml", "mono_m5_haiku55_e29")
    renamed("mono_m1_heads.yaml", "mono_m1_heads_orig", "run on the code Fallowmere's 5.5 arms ran on (008566eb) with seat_models carried "
            "back (c42fb8ee, O-221)")
    renamed("mono_m5_heads.yaml", "mono_m5_heads_orig", "run on the code the Scattering's 5.5 arms ran on (00c8cb9b) with seat_models "
            "carried back (fcc3364d, O-221)")
    make("mono_m1_opus55.yaml", "mono_m1_heads_fable", head="claude-fable-5-2")   # Fable heads (Zach, 29 Nov), on c42fb8ee like _orig
