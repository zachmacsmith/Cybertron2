"""Marchwater, the first bicultural world, as designed (docs/cybertron2/proposals/bicultural_world_1.md; not yet generated):
a schematic map in days (positions are the design's sketch, a presentation choice; land colours are the engine's LAND palette)
and who supplies whom between the eight households.

    python3 docs/review/40_bicultural/marchwater_map.py
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
from cybertron2.specs.peoples_design import LAND  # noqa: E402

ASH, REED = "#f47230", "#257de0"                          # the reference palette's slots 2 and 1 (validated pair)
INK, INK2, GRID = "#1f1f1f", "#6b6b6b", "#d9d9d9"
PLACES = {  # name: (x, y, land, holds, households [(name, people)], vacant)
    "Highcairn": (0, 3, "rock hills", "copper seam · quarry · moor", [("Smiths", "A"), ("Masons", "R")], False),
    "Oakholt": (-1.15, 3, "old forest", "timber · game · wolves, boar, bear", [("Woodmen", "R")], False),
    "Upper Reach": (0, 2, "fen", "weir · willow · eels first", [("Reach fishers", "R")], False),
    "Millbridge": (0, 1, "rich vale", "stone mill: wheel, stones, oven", [("Millers", "A"), ("Farmers", "R")], False),
    "Kingsmead": (1.15, 1, "rich vale", "the herd · the only bull · cellar", [("Herders", "A")], False),
    "Saltmouth": (0, 0, "coast", "summer salt · nets · salmon first", [("Mouth fishers", "A")], False),
    "Brinewick": (1.15, 0, "fen", "brine spring: salt all year", [], "contested"),
    "Broadvale": (-1.15, 1, "rich vale", "room for 4", [], True),
    "Westfield": (-1.15, 2, "farmland", "room for 3", [], True),
    "Longmere": (1.15, 2, "lake", "own fish · room for 2", [], True),
    "Southdown": (2.3, 1, "chalk down", "pasture · room for 2", [], True),
}
TRACK = [("Highcairn", "Upper Reach"), ("Upper Reach", "Millbridge"), ("Millbridge", "Saltmouth")]
ROADS = [("Highcairn", "Oakholt"), ("Millbridge", "Kingsmead"), ("Kingsmead", "Brinewick"), ("Millbridge", "Broadvale"),
         ("Oakholt", "Westfield"), ("Upper Reach", "Longmere"), ("Kingsmead", "Southdown")]
LONG = [("Saltmouth", "Brinewick", "2 days")]
HH = [("Smiths", "A"), ("Millers", "A"), ("Herders", "A"), ("Mouth fishers", "A"),
      ("Masons", "R"), ("Woodmen", "R"), ("Reach fishers", "R"), ("Farmers", "R")]
SUPPLY = {  # supplier: {needer: what}
    "Smiths": {"Millers": "copper", "Farmers": "copper", "Reach fishers": "copper", "Mouth fishers": "hooks", "Woodmen": "tools"},
    "Millers": {"Farmers": "flour", "Masons": "bread", "Smiths": "bread", "Reach fishers": "hatches"},
    "Herders": {"Farmers": "calves", "Millers": "cats", "Smiths": "meat"},
    "Mouth fishers": {"Herders": "salt", "Reach fishers": "nets", "Woodmen": "salt", "Farmers": "salt"},
    "Masons": {"Millers": "stone", "Reach fishers": "stone"},
    "Woodmen": {"Smiths": "charcoal", "Mouth fishers": "timber", "Millers": "timber", "Masons": "meat"},
    "Reach fishers": {"Mouth fishers": "withies", "Herders": "withies"},
    "Farmers": {"Millers": "grain", "Smiths": "grain", "Masons": "grain", "Herders": "grain"},
}
PEOPLE = dict(HH)


def tint(hexc, a):
    h = hexc.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02x%02x%02x" % tuple(int(255 - (255 - c) * a) for c in (r, g, b))


def draw_map(ax):
    sx = 1.25
    def xy(n):
        return PLACES[n][0] * sx, PLACES[n][1]
    river = [xy(n) for n in ("Highcairn", "Upper Reach", "Millbridge", "Saltmouth")]
    ax.plot([p[0] + 0.72 for p in river] + [0.72], [p[1] for p in river] + [-0.55], color="#6aa3d6", lw=5, alpha=0.55,
            solid_capstyle="round", zorder=1)
    ax.text(0.8, -0.52, "to the sea", fontsize=7, color="#3d7db8", va="center")
    ax.text(0.8, 2.5, "the big river", fontsize=7, color="#3d7db8", rotation=-90, va="center")
    for a, b in TRACK:
        (x1, y1), (x2, y2) = xy(a), xy(b)
        ax.plot([x1, x2], [y1, y2], color="#8a7a63", lw=3.2, zorder=2, solid_capstyle="round")
    for a, b in ROADS:
        (x1, y1), (x2, y2) = xy(a), xy(b)
        ax.plot([x1, x2], [y1, y2], color="#a9a9a9", lw=1.2, ls=(0, (4, 3)), zorder=2)
    for a, b, lab in LONG:
        (x1, y1), (x2, y2) = xy(a), xy(b)
        ax.plot([x1, x2], [y1 - 0.02, y2 - 0.02], color="#a9a9a9", lw=1.2, ls=(0, (4, 3)), zorder=2)
        ax.text((x1 + x2) / 2 + 0.17, y1 + 0.06, lab, fontsize=6.5, color=INK2, ha="center")
    for n, (x, y, land, holds, hhs, vacant) in PLACES.items():
        X, Y = x * sx, y
        col = LAND[land][1]
        box = FancyBboxPatch((X - 0.5, Y - 0.36), 1.0, 0.72, boxstyle="round,pad=0.02,rounding_size=0.06",
                             fc=tint(col, 0.22 if vacant is True else 0.5), ec=GRID if vacant is True else "#7a7a7a",
                             lw=0.8, ls="--" if vacant is True else "-", zorder=3)
        ax.add_patch(box)
        ax.text(X, Y + 0.25, n, ha="center", va="center", fontsize=8.6, weight="bold", color=INK, zorder=4)
        ax.text(X, Y + 0.12, land, ha="center", va="center", fontsize=6.3, color=INK2, style="italic", zorder=4)
        ax.text(X, Y - 0.01, holds, ha="center", va="center", fontsize=6.0, color=INK, zorder=4, wrap=True)
        if vacant == "contested":
            ax.text(X, Y - 0.2, "vacant: contested", ha="center", fontsize=6.3, color=INK, weight="bold", zorder=4)
        w = 0.46 if len(hhs) == 2 else 0.8
        for i, (h, p) in enumerate(hhs):
            cx = X + (i - (len(hhs) - 1) / 2) * (w + 0.04)
            chip = FancyBboxPatch((cx - w / 2, Y - 0.31), w, 0.15, boxstyle="round,pad=0.01,rounding_size=0.04",
                                  fc=ASH if p == "A" else REED, ec="none", zorder=5)
            ax.add_patch(chip)
            ax.text(cx, Y - 0.235, h, ha="center", va="center", fontsize=6.4, color="white", weight="bold", zorder=6)
    ax.set_xlim(-2.05, 3.5)
    ax.set_ylim(-0.75, 3.55)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("The valley (schematic, in days)", loc="left", fontsize=10, color=INK)
    lx, ly = 2.05, 3.35
    for i, (lab, c) in enumerate((("Ashfolk household", ASH), ("Reedfolk household", REED))):
        ax.add_patch(FancyBboxPatch((lx, ly - i * 0.2), 0.22, 0.11, boxstyle="round,pad=0.01,rounding_size=0.03", fc=c, ec="none"))
        ax.text(lx + 0.3, ly + 0.055 - i * 0.2, lab, fontsize=7, va="center", color=INK)
    ax.plot([lx, lx + 0.22], [ly - 0.38, ly - 0.38], color="#8a7a63", lw=3.2)
    ax.text(lx + 0.3, ly - 0.38, "river road with a track (handcarts)", fontsize=7, va="center", color=INK)
    ax.plot([lx, lx + 0.22], [ly - 0.56, ly - 0.56], color="#a9a9a9", lw=1.2, ls=(0, (4, 3)))
    ax.text(lx + 0.3, ly - 0.56, "road, one day unless marked", fontsize=7, va="center", color=INK)
    ax.add_patch(FancyBboxPatch((lx, ly - 0.8), 0.22, 0.13, boxstyle="round,pad=0.01,rounding_size=0.03", fc="white", ec=GRID, ls="--"))
    ax.text(lx + 0.3, ly - 0.735, "vacant land to grow into", fontsize=7, va="center", color=INK)


def draw_matrix(ax):
    n = len(HH)
    for i, (sup, sp) in enumerate(HH):
        for j, (need, np_) in enumerate(HH):
            what = SUPPLY.get(sup, {}).get(need)
            if sup == need:
                fc = "#efefef"
            elif what:
                fc = tint(ASH if sp == "A" else REED, 0.28) if sp != np_ else "#e4e4e4"
            else:
                fc = "white"
            ax.add_patch(plt.Rectangle((j + 0.04, n - 1 - i + 0.04), 0.92, 0.92, fc=fc, ec="none"))
            if what:
                ax.text(j + 0.5, n - 1 - i + 0.5, what, ha="center", va="center", fontsize=7, color=INK)
    for k, (h, p) in enumerate(HH):
        c = ASH if p == "A" else REED
        ax.text(-0.12, n - 1 - k + 0.5, h, ha="right", va="center", fontsize=7.5, color=INK)
        ax.add_patch(plt.Rectangle((-0.1 - 0.0, n - 1 - k + 0.2), 0.07, 0.6, fc=c, ec="none", transform=ax.transData))
        ax.text(k + 0.5, n + 0.12, h, ha="left", va="bottom", fontsize=7.5, color=INK, rotation=40)
        ax.add_patch(plt.Rectangle((k + 0.2, n + 0.02), 0.6, 0.07, fc=c, ec="none"))
    ax.plot([0, n], [4, 4], color="#9a9a9a", lw=0.8)
    ax.plot([4, 4], [0, n], color="#9a9a9a", lw=0.8)
    ax.set_xlim(-2.4, n + 0.2)
    ax.set_ylim(-1.5, n + 1.9)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Who supplies whom (row supplies column)", loc="left", fontsize=10, color=INK)
    ax.text(0, -0.45, "Shaded in the supplier's colour: across the peoples. Grey: within a people.", fontsize=7, color=INK2)
    ax.text(0, -0.85, "Brinewick's salt all year needs Reed know-how, Ash copper and Reed stone.", fontsize=7, color=INK2)
    ax.text(0, -1.25, "The Millers' hatches hold back half the salmon run before it reaches the Reach.", fontsize=7, color=INK2)


def main(out=os.path.join(HERE, "marchwater_map.png")):
    fig = plt.figure(figsize=(15, 7.6))
    a1 = fig.add_axes([0.0, 0.02, 0.6, 0.9])
    a2 = fig.add_axes([0.6, 0.02, 0.4, 0.9])
    draw_map(a1)
    draw_matrix(a2)
    fig.suptitle("Marchwater, the first bicultural world (as designed, not yet built): two peoples, eight households",
                 x=0.01, ha="left", fontsize=12, color=INK)
    fig.savefig(out, dpi=150, facecolor="white")
    print(out)


if __name__ == "__main__":
    main()
