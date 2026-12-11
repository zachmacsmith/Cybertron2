"""The Scattering's six monoculture arms: survival against the model's Epoch Capabilities Index (Zach, 30 Nov: "what if you chart
survival order? Does that match?"). Left: person-days lived over days 0 to 49 (each day's people alive, summed; a died-out arm adds 0),
a survival measure without the cutoff of the end count. Right: alive at the end of the run. ECI and its 95% intervals from
eci_measures.json (Epoch AI, 29 Nov 2026). One run a model, except Haiku 5.5 and Sonnet 5.5: the mean of their six and three runs (seeds 2311 up,
seed_spread.json) with ± 1 standard deviation of the runs, as in eci_missed.py; the line and r use that mean.

    python3 docs/review/39_monoculture/eci_survival.py [/home/user/mono1]   (also writes eci_person_days.png, the left panel alone)
"""
import json
import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mono_population as MP  # noqa: E402
from eci_missed import COLOUR, LABEL, haiku_seeds, mean_ci, seed_bar  # noqa: E402


def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))


def main(root="/home/user/mono1", out=os.path.join(HERE, "eci_survival.png"), end_panel=True):
    d = json.load(open(os.path.join(HERE, "eci_measures.json")))
    models = list(d["eci"])
    pdays, end, note = {}, {}, {}
    for m in models:
        xs, ys, _ = MP.series(os.path.join(root, f"m5_{m}"))
        p = dict(zip(xs, ys))
        pdays[m] = sum(p.get(t, 0) for t in range(50))
        end[m] = ys[-1]
        note[m] = f"{ys[-1]:.0f} alive at day {xs[-1]}" if ys[-1] else f"died out, day {xs[-1]}"
    fig, axes = plt.subplots(1, 2, figsize=(13, 5)) if end_panel else plt.subplots(1, 1, figsize=(7.5, 5))
    axes = list(axes) if end_panel else [axes]
    x = [d["eci"][m] for m in models]
    reps = lambda key, scale=1.0: {m: haiku_seeds(key, scale, m) for m in ("haiku55", "sonnet55")}  # noqa: E731
    panels = [(axes[0], pdays, "person-days lived, days 0 to 49", "Person-days lived (no cutoff)", reps("person_days", 16 * 50))]
    if end_panel:
        panels.append((axes[1], end, "people alive at the end of the run", "Alive at the end", reps("alive")))
    for ax, vals, ylabel, title, rep in panels:
        rep = {m: v for m, v in rep.items() if len(v) > 1}
        seeds = [x for v in rep.values() for x in v]
        y = [vals[m] for m in models]
        for m, v in rep.items():
            y[models.index(m)] = mean_ci(v)[0]
        mx, my = sum(x) / len(x), sum(y) / len(y)
        slope = sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x)
        ax.plot([min(x) - 2, max(x) + 2], [my + slope * (v - mx) for v in (min(x) - 2, max(x) + 2)], color="#bbb", lw=1.2, zorder=1)
        for m, a, b in zip(models, x, y):
            lo, hi = d["eci_ci"][m]
            ax.plot([lo, hi], [b, b], color=COLOUR[m], lw=1.6, alpha=0.5, zorder=2)
            ax.plot([a], [b], "o", ms=10, color=COLOUR[m], mec="white", mew=1.5, zorder=3)
            ax.annotate(f"{LABEL[m]}\n" + (f"mean of {len(rep[m])} runs, ± 1 SD" if m in rep else note[m]), (a, b), xytext=(7, 4), textcoords="offset points", fontsize=7.5, color="#333")
        for m, v in rep.items():
            seed_bar(ax, d["eci"][m], v, COLOUR[m])
        txt = f"Pearson r = {pearson(x, y):+.2f}   (n = 6 models; one run each, Haiku 5.5 the mean of six, Sonnet 5.5 of three)"
        ax.text(0.02, 0.97, txt, transform=ax.transAxes, va="top", fontsize=8.5, color="#333")
        ax.set_title(title, loc="left", fontsize=10)
        ax.set_xlabel("Epoch Capabilities Index", fontsize=9)
        ax.set_ylabel(ylabel, fontsize=9)
        ax.set_xlim(min(x) - 3, max(x) + 8)
        ax.set_ylim(0, max(y + seeds) * 1.2 + 0.5)
        ax.grid(color="#eee", lw=0.8)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color("#bbb")
        ax.tick_params(labelsize=8, colors="#555")
    if end_panel:
        fig.suptitle("The Scattering: survival against model capability", x=0.01, ha="left", fontsize=11)
    else:
        axes[0].set_title("The Scattering: person-days lived against model capability (days 0 to 49)", loc="left", fontsize=11)
    fig.text(0.01, 0.01, "ECI: Epoch AI, 29 Nov 2026; horizontal bars are its 95% intervals.\nHaiku 5.5 (six runs) and Sonnet 5.5 (three): the mean "
             "± 1 standard deviation of the runs; faint ticks are the runs.", fontsize=6.5, color="#777")
    fig.tight_layout(rect=(0, 0.05, 1, 0.95 if end_panel else 1))
    fig.savefig(out, dpi=150)
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:2])
    main(*sys.argv[1:2], out=os.path.join(HERE, "eci_person_days.png"), end_panel=False)   # the person-days panel alone (Zach)
