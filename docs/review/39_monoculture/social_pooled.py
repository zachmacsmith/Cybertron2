"""(Subtitles: Zach's wording, 24 Dec.) The pooled ceiling-share chart for a LinkedIn / X post (Zach, 24 Dec: "Make the format version that fits. Add the cybertron 2 logo
but change the name to society eval v0.1"). 4:5 portrait, 1080 x 1350 px (LinkedIn's best feed size; X shows 4:5 whole on mobile).
The mark is the Cybertron 2 one (c2viz/site/web/favicon.svg: harvest #d9a25e over field #7cb444 and river #4e94a8), the name beside
it "Society Eval v0.1". Values: pooled_bar.share_logs() (day 100, counted from 1).

    python3 docs/review/39_monoculture/social_pooled.py      (writes social_pooled.png and social_scattering, _wealdmarch, _fallowmere.png)
"""
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

import pooled_bar as P  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
W_IN, H_IN, DPI = 7.2, 9.0, 150
# the worlds named by number for the post (Zach, 24 Dec: "change the names just to world 1, world 2 and world 3, with the starting
# populations in brackets"; the Scattering first, then Wealdmarch, then Fallowmere); founders from ext100.json and mono_bi_2x2
WORLD_NAMES = (("the Scattering", "World 1 (16 people)"), ("Wealdmarch", "World 2* (64 people)"), ("Fallowmere", "World 3 (12 people)"))


def logo(fig, x, y, s):
    """the mark at (x, y) bottom-left in figure inches, s = one square's side in inches (favicon.svg's 20 x 18 grid)"""
    u = s / 10
    for (gx, gy, c) in ((5, 8, "#d9a25e"), (0, 0, "#7cb444"), (10, 0, "#4e94a8")):
        fig.patches.append(Rectangle(((x + gx * u) / W_IN, (y + gy * u) / H_IN), s / W_IN, s / H_IN, transform=fig.transFigure,
                                     color=c, lw=0))


def main():
    L = P.share_logs()
    rows = sorted(((m, sum(L[m].values()) / 3, L[m]) for m in P.MODELS), key=lambda r: -r[1])
    fig = plt.figure(figsize=(W_IN, H_IN))
    logo(fig, 0.45, H_IN - 0.62, 0.17)
    fig.text(0.45 + 0.17 * 2 + 0.16, H_IN - 0.52, "Society Eval v0.1", transform=fig.dpi_scale_trans, fontsize=15, fontweight="bold",
             color=INK, va="center")
    fig.text(0.45 / W_IN, 1 - 0.88 / H_IN, "Cumulative person-days lived after 100\ndays as percentage of maximum possible\nunconstrained "
             "population growth", fontsize=19.5, fontweight="bold", color=INK, va="top", linespacing=1.15)
    fig.text(0.45 / W_IN, 1 - 2.16 / H_IN, "AI models run simulated villages for 100 days. 100% indicates\nunrealistically perfect population growth "
             "with no deaths or\nchallenges pairing couples. Geometric mean of 3 worlds.",
             fontsize=10.5, color=MUTED, va="top", linespacing=1.35)
    ax = fig.add_axes((1.55 / W_IN, 1.3 / H_IN, (W_IN - 2.0) / W_IN, (H_IN - 4.45) / H_IN))
    for i, (m, v, worlds) in enumerate(rows):
        y = -i
        ax.barh(y, 100 * math.exp(v), height=0.56, color=P.COL[m], zorder=2)
        P.dots(ax, {w: 100 * math.exp(x) for w, x in worlds.items()}, y, 1.0, P.COL[m])
        ax.text(100 * math.exp(v) + 0.8, y, f"{100 * math.exp(v):.0f}%", va="center", ha="left", fontsize=15, color=INK)
    ax.set_yticks([-i for i in range(len(rows))], [r[0] for r in rows], fontsize=14)
    ax.set_xlim(0, 40)
    ax.set_xticks(range(0, 41, 10), [f"{t}%" for t in range(0, 41, 10)])
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=11.5)
    ax.tick_params(axis="y", colors=INK, length=0)
    ax.legend(handles=[Line2D([], [], marker=P.MK[w], ls="", color="#bbbbbb", mec=INK, label=lab) for w, lab in WORLD_NAMES],
              fontsize=10.5, frameon=False, loc="lower right", title="3 distinct worlds (each run once)", title_fontsize=10.5,
              alignment="left")
    fig.text(0.45 / W_IN, 0.32 / H_IN, "* World 2 had additional setup: it is bicultural (two peoples of 32), and the model being "
             "tested\nplays only the household heads (everyone else is Haiku 5.5). See the write-up for more.", fontsize=9,
             color=MUTED, linespacing=1.35)
    out = os.path.join(HERE, "social_pooled.png")
    fig.savefig(out, dpi=DPI)
    print(out, fig.get_size_inches() * DPI)


def world(n, rows, C, lead, foot, out, top=None):
    """One world in the 4:5 frame, scattering_ceiling.py's values and end column (Zach, 24 Dec: "Do a version for the scattering";
    "Can you make versions for worlds 2 and 3?")."""
    import scattering_ceiling as SC
    rows = sorted(rows, key=lambda r: -r[1])
    fig = plt.figure(figsize=(W_IN, H_IN))
    logo(fig, 0.45, H_IN - 0.62, 0.17)
    fig.text(0.45 + 0.17 * 2 + 0.16, H_IN - 0.52, "Society Eval v0.1", transform=fig.dpi_scale_trans, fontsize=15, fontweight="bold",
             color=INK, va="center")
    fig.text(0.45 / W_IN, 1 - 0.88 / H_IN, f"World {n}: cumulative person-days lived after\n100 days as percentage of maximum possible\n"
             "unconstrained population growth", fontsize=18.5, fontweight="bold", color=INK, va="top", linespacing=1.15)
    fig.text(0.45 / W_IN, 1 - 2.1 / H_IN, lead + "\n100% indicates unrealistically perfect population growth with no\ndeaths or "
             "challenges pairing couples.", fontsize=10.5, color=MUTED, va="top", linespacing=1.35)
    ph = H_IN - 4.0 - 0.3 * lead.count("\n")      # a longer lead takes room from the plot's top
    ax = fig.add_axes((1.45 / W_IN, 1.05 / H_IN, (W_IN - 2.75) / W_IN, ph / H_IN))
    col = fig.add_axes(((W_IN - 1.25) / W_IN, 1.05 / H_IN, 1.05 / W_IN, ph / H_IN), sharey=ax)
    hi = max(100 * (r[1] + r[3]) / C for r in rows)
    step = 5 if (top or hi) < 30 else 10
    top = top or step * (int(hi / step) + 1)
    for i, (m, pd_, how, extra) in enumerate(rows):
        y = -i
        v = 100 * pd_ / C
        ax.barh(y, v, height=0.62, color=SC.COL[m], zorder=2)
        end = v
        if extra:
            ax.barh(y, 100 * extra / C, left=v, height=0.62, color="white", edgecolor=SC.COL[m], hatch="///", lw=0.8, zorder=2)
            end = v + 100 * extra / C
        ax.text(end + top / 90, y, f"{v:.0f}\u2013{end:.0f}%\u2020" if extra else f"{v:.0f}%", va="center", ha="left", fontsize=14,
                color=INK)
        alive = how[0] in ("alive", "stopped")
        col.plot(0.2, y, marker=SC.PERSON if alive else SC.GRAVE, ms=19 if alive else 15, color=SC.GREEN if alive else SC.GREY,
                 mew=0, zorder=3)
        col.text(0.42, y, str(how[1] + (1 if how[0] == "died" else 0)) + ("\u2020" if how[0] == "stopped" else ""), va="center",
                 ha="left", fontsize=14, color=SC.GREEN if alive else SC.GREY, fontweight="bold" if alive else "normal")
    ax.set_yticks([-i for i in range(len(rows))], [r[0] for r in rows], fontsize=13.5)
    ax.set_ylim(-len(rows) + 0.5, 0.55)
    ax.set_xlim(0, top * 1.12)
    ax.set_xticks(range(0, top + 1, step), [f"{t}%" for t in range(0, top + 1, step)])
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=11.5)
    ax.tick_params(axis="y", colors=INK, length=0)
    col.set_xlim(0, 1)
    col.axis("off")
    unit = ph / (len(rows) + 0.05)                # inches per row
    k_step = 0.42 / unit                          # the key's spacing, 0.42 in whatever the number of rows
    for k, (mk, ms, c, lab) in enumerate(((SC.PERSON, 13, SC.GREEN, "alive at\nday 100"), (SC.GRAVE, 11, SC.GREY, "day it\ndied out"))):
        yy = 0.55 + 0.28 / unit + k_step * (1 - k)                   # above the plot, in the column (clip_on off)
        col.plot(0.2, yy, marker=mk, ms=ms, color=c, mew=0, clip_on=False)
        col.text(0.42, yy, lab, va="center", ha="left", fontsize=9.5, color=c, clip_on=False, linespacing=1.1)
    fig.text(0.45 / W_IN, 0.3 / H_IN, foot, fontsize=8.5, color=MUTED, linespacing=1.35)
    out = os.path.join(HERE, out)
    fig.savefig(out, dpi=DPI)
    print(out, fig.get_size_inches() * DPI)


SHARED = 40      # one axis for the three world charts, as the pooled one (Zach, 24 Dec: "Redraw the charts with a shared axis")


def scattering():
    import json
    import scattering_ceiling as SC
    C = json.load(open(os.path.join(HERE, "ceiling.json")))["the Scattering"]["pdays"]["median"][SC.H]
    rows = SC.runs("m5")
    o5 = json.load(open(os.path.join(HERE, "ext_opus5.json")))       # run 24 Dec (Zach, 24 Dec: "update ... the world 1 one ... to add opus 5")
    rows.append(("Opus 5", sum(o5["alive"]), ("died", o5["died_out"]), 0))
    world(1, rows, C, "AI models run a simulated village of 16 founders for 100 days.",
          "One run each. \u2020 Sonnet 4.5 was stopped at day 50 with 2 alive (Anthropic retired the model before runs\nwere extended "
          "to 100 days); hatched indicates extrapolation if both survived to day 100.", "social_scattering.png", top=SHARED)


def wealdmarch():
    import scattering_ceiling as SC
    rows, C, notes = SC.wealdmarch()
    world(2, rows, C, "AI models lead two simulated peoples of 32 founders each for 100 days; the\nmodel plays only the household "
          "heads, and everyone else is Haiku 5.5.",
          "Each model's two peoples come from two runs, the other people led by another model's heads (peoples\nswapped between "
          "the runs); Haiku 5.5 is the all-Haiku run. " + " ".join(notes), "social_wealdmarch.png", top=SHARED)


def fallowmere():
    import json
    import scattering_ceiling as SC
    C = json.load(open(os.path.join(HERE, "ceiling.json")))["Fallowmere"]["pdays"]["median"][SC.H]
    world(3, SC.runs("m1b"), C, "AI models run a simulated village of 12 founders for 100 days.", "One run each.",
          "social_fallowmere.png", top=SHARED)


if __name__ == "__main__":
    main()
    scattering()
    wealdmarch()
    fallowmere()
