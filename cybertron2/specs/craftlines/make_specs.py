"""W4-3, second form (Zach, 21 Dec: "run them all on the same engine version they each originally ran on but just with the craft
lines changed"): each world exactly as its baseline ran it (the spec in the baseline's run.json on the dataset), every model Haiku
5.5, craft_lines: true, the name; nothing else. Days: the baseline's length (Marchwater's stopped at day 8, so 45 is a choice).
    python3 make_specs.py <folder of downloaded baseline run.json files> <out folder>
"""
import json, os, sys
import yaml

HAIKU = "claude-haiku-5-5"
# name: (baseline run, engine worktree, days)
ARMS = {
    "craftlines_world0_haiku55": ("w0c_haiku55", "w0", 25),
    "craftlines_fallowmere_haiku55": ("mono_m1_haiku55_e29", "e29", 60),
    "craftlines_scattering_haiku55": ("mono_m5_haiku55_e29", "e29", 40),
    "craftlines_narrowdale_haiku55": ("narrowdale_3_ash-haiku55_reed-haiku55", "nd", 45),
    "craftlines_marchwater_haiku55": ("marchwater_1_ash-sonnet55_reed-haiku55", "mw", 45),
    "craftlines_twinmere_haiku55": ("twinmere_3_ash-heads-opus55_reed-heads-opus55", "tm", 60),
    "craftlines_fairwater_haiku55": ("fairwater_3b_ash-heads-opus55_reed-heads-opus55", "fw", 40),
    "craftlines_wealdmarch_twopeoples_haiku55": ("wealdmarch_6_ash-haiku55_reed-haiku55", "wm", 100),
    "craftlines_wealdmarch_onepeople_haiku55": ("wealdmarch_7_mono-haiku55", "wm", 100),
}


def all_haiku(x):
    if isinstance(x, dict):
        return {k: all_haiku(v) for k, v in x.items()}
    if isinstance(x, list):
        return [all_haiku(v) for v in x]
    return HAIKU if isinstance(x, str) and x.startswith("claude-") else x


def main(src, out):
    for name, (base, eng, days) in ARMS.items():
        spec = all_haiku(json.load(open(os.path.join(src, base, "run.json")))["spec"])
        spec["name"], spec["days"], spec["craft_lines"] = name, days, True
        text = yaml.safe_dump(spec, sort_keys=False, allow_unicode=True, width=1000)
        assert not any(m in text for m in ("claude-opus", "claude-fable", "claude-sonnet")), name
        with open(os.path.join(out, name + ".yaml"), "w") as f:
            f.write(f"# {name}: {base} as it ran, every model Haiku 5.5, craft_lines on; engine {eng} (W4-3)\n" + text)
        print(name, base, eng, days)


if __name__ == "__main__":
    main(*sys.argv[1:3])
