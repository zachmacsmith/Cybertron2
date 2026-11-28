"""Marchwater's land as the generator makes it from the design (B1 in cybertron2/specs/mono_design.py), drawn by the landgen picture:
a draft to look at before the build (no founders' households, livelihoods or goals yet).

    python3 docs/review/40_bicultural/draft_land.py [seed]
"""
import contextlib
import copy
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
from cybertron2.specs import make_mono_worlds as MM  # noqa: E402


def main(seed=2401):
    from cybertron2.landgen.settle import Refused
    s = MM.spec("B1", seed)
    eased = []
    for _ in range(40):
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                world, cells, report = MM.W.generate(copy.deepcopy(s), people=True)
            break
        except Refused as e:
            name = str(e).split(":", 1)[0]
            p = s["generate"]["places"].get(name)
            if p is None:
                raise
            if p.get("within", 3.0) < 9.0:
                p["within"] = p.get("within", 3.0) + 3.0
                eased.append(f"{name}: within {p['within']} km")
            elif p.get("has"):
                eased.append(f"{name}: {p.pop('has')} not required")
            elif p.get("resources"):
                eased.append(f"{name}: {p.pop('resources')} not required")
            else:
                raise
    out = os.path.join(HERE, "draft")
    os.makedirs(out, exist_ok=True)
    MM.W.write(world, cells, report, os.path.join(out, "b1_land.yaml"), picture=os.path.join(out, "b1_land.png"))
    print("eased:", eased or "none", "| refused:", report.get("refused"))
    print(os.path.join(out, "b1_land.png"))


if __name__ == "__main__":
    main(*(int(x) for x in sys.argv[1:2]))


def labelled(yaml_path=os.path.join(HERE, "draft", "b1_land.yaml"), png=os.path.join(HERE, "draft", "b1_land.png"),
             out=os.path.join(HERE, "draft", "b1_land_named.png")):
    """The landgen picture with each place's name and who lives there (a presentation layer over the generator's own picture)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.image as mpimg
    import yaml
    from cybertron2.specs import mono_design as D
    w = yaml.safe_load(open(yaml_path))
    img = mpimg.imread(png)
    size = float(D.WORLDS["B1"]["size_km"])
    h, wd = img.shape[:2]
    who = {"Highcairn": "Smiths (Ash) · Masons (Reed)", "Oakholt": "Woodmen (Reed)", "Upper Reach": "Reach fishers (Reed)",
           "Millbridge": "Millers (Ash) · Farmers (Reed)", "Kingsmead": "Herders (Ash)", "Saltmouth": "Mouth fishers (Ash)",
           "Brinewick": "brine spring, vacant"}
    fig, ax = plt.subplots(figsize=(10, 10 * h / wd))
    ax.imshow(img)
    for nid, n in w["nodes"].items():
        x, y = n["xy"]
        px, py = x / size * wd, (1 - y / size) * h
        ax.text(px + 9, py - 6, n["name"], fontsize=9, weight="bold", color="white",
                bbox=dict(boxstyle="round,pad=0.2", fc=(0, 0, 0, 0.55), ec="none"))
        if n["name"] in who:
            ax.text(px + 9, py + 14, who[n["name"]], fontsize=7, color="white",
                    bbox=dict(boxstyle="round,pad=0.15", fc=(0, 0, 0, 0.4), ec="none"))
    ax.axis("off")
    fig.savefig(out, dpi=110, bbox_inches="tight")
    print(out)
