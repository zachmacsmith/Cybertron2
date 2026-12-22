"""People alive in the Scattering, every model that has played it (Zach, 22 Dec: "Have a version of the scattering population charts
with every model that played it"), seed 2311, days 0 to 49. Left: each model alone (Haiku 4.5, Sonnet 4.5, Sonnet 5, Haiku 5.5, Sonnet
5.5, Opus 5.5, Sonnet 5.6, Opus 5.6); Haiku 5.5 and Sonnet 5.5 also have repeat runs (six and three seeds): the line is their mean,
the band their lowest to highest run. Right: a strong head over Haiku 5.5 households (Opus 5.5, Fable 5.2, Opus 5.6 heads), with
all Haiku 5.5's mean for reference. A run that died out counts 0 after its end and is marked with a cross where it died.
Sources: the published people_days of the older runs (/home/user/mono1/analysis/hf55), runs_56.json for the 5.6 runs.

    python3 docs/review/39_monoculture/scattering_every_model.py
"""
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
HF = "/home/user/mono1/analysis/hf55/runs"
LAST = 49
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
ALONE = [  # label, runs, colour, line width (the 5.6 models drawn heavier)
    ("Haiku 4.5", ["m5_haiku45"], "#7b61c9", 1.6),
    ("Sonnet 4.5", ["m5_sonnet45"], "#b04a1c", 1.6),
    ("Sonnet 5", ["m5_sonnet5"], "#e87ba4", 1.6),
    ("Haiku 5.5", ["m5_haiku55"] + [f"m5_haiku55_s{s}" for s in range(2312, 2317)], "#2a78d6", 1.6),
    ("Sonnet 5.5", ["m5_sonnet55", "m5_sonnet55_s2312", "m5_sonnet55_s2313"], "#eb6834", 1.6),
    ("Opus 5.5", ["m5_opus55"], "#1baf7a", 1.6),
    ("Sonnet 5.6", ["m5_sonnet56"], "#8a2f0c", 3.0),
    ("Opus 5.6", ["m5_opus56"], "#0d6e4c", 3.0),
]
HEADS = [
    ("Opus 5.5 heads", ["mono_m5_heads_orig"], "#1baf7a", 1.8),
    ("Fable 5.2 heads", ["mono_m5_heads_fable"], "#c9a227", 1.8),
    ("Opus 5.6 heads", ["mono_m5_heads_opus56"], "#0d6e4c", 3.0),
]


def pop(run):
    """People alive on days 0..LAST (0 after a run died out), and the day it died out or None."""
    new = json.load(open(os.path.join(HERE, "runs_56.json")))
    if run in new:
        s = dict(zip(*new[run]["pop"]))
    else:
        P = pd.read_parquet(f"{HF}/{run}/views/people_days.parquet")
        s = P[P.alive.astype(bool)].groupby("day").size().to_dict()
    last = max(s)
    ys = np.array([s.get(d, 0) if d <= last else 0 for d in range(LAST + 1)], float)
    dead = next((d for d in range(LAST + 1) if ys[d] == 0 and d > 0), None)
    return ys, dead


def draw(ax, group, title):
    ends = []
    for lab, runs, col, lw in group:
        series = [pop(r) for r in runs]
        Y = np.array([s[0] for s in series])
        m = Y.mean(axis=0)
        days = np.arange(LAST + 1)
        if len(runs) > 1:
            ax.fill_between(days, Y.min(axis=0), Y.max(axis=0), color=col, alpha=0.13, lw=0)
        stop = next((d for d in days if m[d] == 0 and d > 0), LAST)
        ax.plot(days[: stop + 1], m[: stop + 1], color=col, lw=lw, solid_capstyle="round", zorder=3 if lw > 2 else 2)
        if m[stop] == 0:
            ax.plot(stop, 0, marker="x", ms=7, mew=1.8, color=col, zorder=4)
        name = lab + (f" (mean of {len(runs)})" if len(runs) > 1 else "")
        end = f"{m[LAST]:.0f}" if m[LAST] > 0 else f"died out day {stop}"
        ends.append([m[min(stop, LAST)] if m[LAST] > 0 else 0, f"{name}: {end}", col, lw > 2])
        print(f"{title[:12]} | {name} | day 25 {m[25]:.1f} | peak {m.max():.0f} | day {LAST} {end}")
    ends.sort(key=lambda e: e[0])  # end labels, spread so they do not overlap (presentation only)
    y_prev = -0.4  # the lowest label sits just above the axis
    for e in ends:
        y = max(e[0], y_prev + 1.15)
        e.append(y)
        y_prev = y
    for v, txt, col, bold, y in ends:
        ax.annotate(txt, (LAST, v), xytext=(LAST + 1.2, y), fontsize=8.5, color=INK, va="center",
                    fontweight="bold" if bold else "normal", arrowprops=dict(arrowstyle="-", color=col, lw=0.8))
    ax.set_xlim(0, LAST + 17)
    ax.set_xticks(range(0, LAST + 1, 7))
    ax.set_ylim(0, None)
    ax.set_title(title, loc="left", fontsize=10.5, color=INK)
    ax.set_xlabel("day", fontsize=9, color=MUTED)
    ax.set_ylabel("people alive", fontsize=9, color=MUTED)
    ax.grid(color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=8.5)


def main():
    fig, axes = plt.subplots(1, 2, figsize=(16, 6.4), gridspec_kw={"width_ratios": [1.35, 1]})
    draw(axes[0], ALONE, "Each model alone (band: lowest to highest of a model's repeat runs)")
    draw(axes[1], HEADS + [ALONE[3]], "A strong head over Haiku 5.5 households (all Haiku 5.5 for reference)")
    fig.suptitle("The Scattering (16 founders, 4 households, seed 2311): people alive, every model that has played it",
                 x=0.01, ha="left", fontsize=12, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    out = os.path.join(HERE, "scattering_every_model.png")
    fig.savefig(out, dpi=150)
    print(out)


if __name__ == "__main__":
    main()
