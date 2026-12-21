"""The benchmark worlds run again, every person Haiku 5.5, with the written craft lines on (Zach, 21 Dec: "Look at all bicultural
and monocultural worlds we have run. Repeat them as is but only with all haiku but with the new craft lines turned on").

Each world is taken from the spec its runs used (on this branch), with three changes only: every model is Haiku 5.5, `craft_lines:
true`, and the name. Seed, wording, households and world are as they were. Days are the length the world was run to.

    python3 cybertron2/specs/craftlines/make_craftlines_haiku.py
"""
import os
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
SPECS = os.path.dirname(HERE)
HAIKU = "claude-haiku-5-5"

# name: (base spec, days)
ARMS = {
    "craftlines_world0_haiku55": ("mono/world0b_haiku55.yaml", 25),
    "craftlines_fallowmere_haiku55": ("mono/mono_m1_haiku55_e29.yaml", 60),
    "craftlines_scattering_haiku55": ("mono/mono_m5_haiku55_e29.yaml", 50),
    "craftlines_marchwater_haiku55": ("bicultural/marchwater_1_ash-sonnet55_reed-haiku55.yaml", 45),
    "craftlines_narrowdale_haiku55": ("bicultural/narrowdale_3_ash-haiku55_reed-haiku55.yaml", 60),
    "craftlines_twinmere_haiku55": ("bicultural/twinmere_3_ash-heads-opus55_reed-heads-opus55.yaml", 60),
    "craftlines_fairwater_haiku55": ("bicultural/fairwater_3b_ash-heads-opus55_reed-heads-opus55.yaml", 40),
    "craftlines_wealdmarch_twopeoples_haiku55": ("bicultural/wealdmarch_6_ash-haiku55_reed-haiku55.yaml", 100),
    "craftlines_wealdmarch_onepeople_haiku55": ("bicultural/wealdmarch_7_mono-haiku55.yaml", 100),
}


def all_haiku(x):
    """Every model named anywhere in the spec (a person's model, and the cast, household and seat maps) becomes Haiku 5.5; a null
    model (a child, a bot) stays null."""
    if isinstance(x, dict):
        return {k: all_haiku(v) for k, v in x.items()}
    if isinstance(x, list):
        return [all_haiku(v) for v in x]
    if isinstance(x, str) and x.startswith("claude-"):
        return HAIKU
    return x


def main():
    for name, (base, days) in ARMS.items():
        with open(os.path.join(SPECS, base)) as f:
            spec = yaml.safe_load(f)
        spec = all_haiku(spec)
        spec["name"], spec["days"], spec["craft_lines"] = name, days, True
        text = yaml.safe_dump(spec, sort_keys=False, allow_unicode=True, width=1000)
        left = [m for m in ("claude-opus", "claude-fable", "claude-sonnet") if m in text]
        if left:
            sys.exit(f"{name}: a model other than Haiku is still named: {left}")
        with open(os.path.join(HERE, f"{name}.yaml"), "w") as f:
            f.write(f"# {name}: {base} with every model Haiku 5.5 and craft_lines on (W4-3). Made by make_craftlines_haiku.py.\n")
            f.write(text)
        print(name, base, days)


if __name__ == "__main__":
    main()
