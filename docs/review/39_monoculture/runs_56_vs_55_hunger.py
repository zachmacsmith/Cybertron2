"""Person-days lived and hunger in the 5.6-model monoculture runs so far against their 5.5 counterparts (W-232): running total of
person-days lived (people alive each night, summed), and missed meals so far per 10 person-days so far (seed_hunger.py's form C),
in Fallowmere and the Scattering. Colours and line styles as runs_56_vs_55.py (solid 5.6, dashed 5.5).

Sources. The 5.6 runs: their days.jsonl, counted by seed_hunger.daily (people who ate or slept that night; meals missed). The 5.5
runs' local journals were removed after they were verified on the dataset, and days.jsonl is not published, so: person-days are
the people alive by day saved in runs_compare.json plus that night's deaths (the published events table, as in
runs_56_vs_55_life.py), which is seed_hunger.daily's count; missed meals per 10 person-days are all_hunger.json's form C. For
all Opus and Opus heads that is the seed 2311 run itself; for all Sonnet 5.5 all_hunger.json holds only the mean of its three
runs (seeds 2311 to 2313), so that line is the mean, and is labelled so.

    python3 docs/review/39_monoculture/runs_56_vs_55_hunger.py
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import seed_hunger as H  # noqa: E402
from runs_56_vs_55 import HEADS, OPUS, SONNET, WORLDS  # noqa: E402
from runs_56_vs_55_life import events_55  # noqa: E402
from runs_compare import style  # noqa: E402

ROOT = "/home/user/mono1"
HUNGER_KEY = {"m1b_opus55": "Opus 5.5", "m1b_sonnet55": "Sonnet 5.5", "mono_m1_heads_orig": "Opus heads, Haiku rest",
              "m5_opus55": "Opus 5.5", "m5_sonnet55": "Sonnet 5.5", "mono_m5_heads_orig": "Opus heads, Haiku rest"}


def series_56(run):
    H.LAST = 10 ** 6
    rows = H.daily(ROOT, run)
    p = np.array([a for a, _ in rows], float)
    m = np.array([b for _, b in rows], float)
    days = list(range(len(rows)))
    return days, np.cumsum(p).tolist(), (10 * np.cumsum(m) / np.cumsum(p)).tolist()


def series_55(base, hunger_world):
    old = json.load(open(os.path.join(HERE, "runs_compare.json")))[base]
    xs, ys = old["pop"]
    ev, _ = events_55(base)
    deaths = ev[ev.kind == "death"].groupby("day").size().to_dict()
    p = np.array([y + deaths.get(x, 0) for x, y in zip(xs, ys)], float)
    c = [v for v in hunger_world[HUNGER_KEY[base]]["C"] if v == v]
    runs = hunger_world[HUNGER_KEY[base]]["runs"]
    return xs, np.cumsum(p).tolist(), (list(range(len(c))), c), len(runs)


def main():
    hunger = json.load(open(os.path.join(HERE, "all_hunger.json")))
    fig, axes = plt.subplots(len(WORLDS), 2, figsize=(15, 10.4), squeeze=False)
    print("world | setup | 5.6 day | person-days 5.6 / 5.5 | missed per 10 person-days 5.6 / 5.5   (5.5 at the same day)")
    for row, (title, arms) in enumerate(WORLDS.items()):
        hw = next(v for k, v in hunger.items() if k.startswith(title.split(" (")[0]))
        ax_p, ax_h = axes[row]
        xmax, notes = 0, []
        for run, base, setup, col in arms:
            nd, npd, nh = series_56(run)
            od, opd, (hx, hy), k = series_55(base, hw)
            xmax = max(xmax, od[-1] + 1)
            ax_p.plot(od, opd, color=col, lw=1.3, ls=(0, (4, 2.5)), alpha=0.75)
            ax_h.plot(hx, hy, color=col, lw=1.3, ls=(0, (4, 2.5)), alpha=0.75)
            for ax, ys in ((ax_p, npd), (ax_h, nh)):
                ax.plot(nd, ys, color=col, lw=2.4, solid_capstyle="round")
                ax.plot([nd[-1]], [ys[-1]], marker="o", ms=4.5, color=col)
            if k > 1:
                notes.append(f"dashed {setup}: mean of {k} 5.5 runs")
            d = min(nd[-1], od[-1])
            print(f"{title.split(' (')[0]} | {setup} | {nd[-1]} | {npd[-1]:.0f} / {opd[d]:.0f} | {nh[-1]:.2f} / {hy[min(d, len(hy) - 1)]:.2f}"
                  + (f"  (5.5: mean of {k} runs)" if k > 1 else ""))
        for ax in (ax_p, ax_h):
            ax.set_xlim(0, xmax)
        style(ax_p, "person-days lived, running total")
        ax_h.set_ylim(bottom=0)
        style(ax_h, "missed meals per 10 person-days, so far")
        ax_h.yaxis.set_major_locator(plt.MaxNLocator(6))
        name = title.split(" (")[0]
        ax_p.set_title(f"{name}: person-days lived (cumulative)", loc="left", fontsize=10)
        ax_h.set_title(f"{name}: missed meals so far per 10 person-days so far" + (f"  ({'; '.join(notes)})" if notes else ""),
                       loc="left", fontsize=10)
    who = [Line2D([], [], color=c, lw=2.2, label=l) for c, l in ((OPUS, "all Opus"), (SONNET, "all Sonnet"),
                                                                  (HEADS, "Opus heads, Haiku 5.5 rest"))]
    who += [Line2D([], [], color="#666", lw=2.4, label="5.6 (running; dot: latest day)"),
            Line2D([], [], color="#666", lw=1.3, ls=(0, (4, 2.5)), label="5.5, same seed and engine")]
    fig.legend(handles=who, loc="upper center", ncol=5, frameon=False, fontsize=8.5, bbox_to_anchor=(0.5, 0.955))
    fig.suptitle("Fallowmere and the Scattering: person-days lived and hunger, the 5.6 runs so far against the 5.5 runs (seed 2311)",
                 x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    out = os.path.join(HERE, "runs_56_vs_55_hunger.png")
    fig.savefig(out, dpi=150)
    print(out)


if __name__ == "__main__":
    main()
