"""The Opus-heads arms (W-216: each household head on Opus 5.5, everyone else on Haiku 5.5, the seat passing with the headship,
D5-26) beside the three 5.5 monoculture arms, in Fallowmere and the Scattering: people alive by day (ticks: births) and all the
food held in the world by day (carcasses left out). The series are mono_population.py's and mono_food.py's. The heads arms ran
on the engine of 29 Nov (D5-20 to D5-26, the plough fix among them); the 5.5 arms on 00c8cb9b (the Scattering) and 008566eb (Fallowmere),
as their journals' provenance records.

    python3 docs/review/39_monoculture/heads_vs_55.py [/home/user/mono1]
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mono_food as MF  # noqa: E402
import mono_population as MP  # noqa: E402

WORLDS = [("Fallowmere (3 homes, 12 founders)", "mono_m1_heads", "m1b"), ("The Scattering (4 homes, 16 founders)", "mono_m5_heads", "m5")]
ARMS = [("heads", "Opus heads, Haiku rest", "#222222", "-"), ("opus55", "Opus 5.5", "#1baf7a", "-"),
        ("sonnet55", "Sonnet 5.5", "#eb6834", "-"), ("haiku55", "Haiku 5.5", "#2a78d6", "-")]


def style(ax, ylabel):
    ax.set_ylim(bottom=0)
    ax.set_xlabel("day", fontsize=8)
    ax.set_ylabel(ylabel, fontsize=8)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#bbb")
    ax.tick_params(labelsize=7.5, colors="#555")


def main(root="/home/user/mono1", out=os.path.join(HERE, "heads_vs_55.png")):
    fig, axes = plt.subplots(2, 2, figsize=(14, 9.5))
    data = {}
    for row, (title, heads, prefix) in enumerate(WORLDS):
        ax_p, ax_f = axes[row]
        last = 0
        for key, label, col, ls in ARMS:
            run = os.path.join(root, heads if key == "heads" else f"{prefix}_{key}")
            if not os.path.exists(os.path.join(run, "days.jsonl")):
                continue
            xs, ys, born = MP.series(run)
            fx, fy = MF.series(run)
            data[f"{prefix}:{key}"] = {"label": label, "pop": (xs, ys), "born": born, "food": (fx, fy)}
            lw = 2.6 if key == "heads" else 1.8
            ax_p.plot(xs, ys, color=col, lw=lw, ls=ls, label=label, solid_capstyle="round")
            for bx, by in born:
                ax_p.plot([bx], [by], marker="|", color=col, ms=7, mew=1.5)
            ax_f.plot(fx, fy, color=col, lw=lw, ls=ls, label=label, solid_capstyle="round")
            last = max(last, xs[-1] if xs else 0)
        for ax in (ax_p, ax_f):
            ax.set_xlim(0, last + 2)
        style(ax_p, "people alive")
        style(ax_f, "food held (nights' meals, all stores and hands)")
        ax_p.set_title(f"{title}: people alive (ticks: births)", loc="left", fontsize=10)
        ax_f.set_title(f"{title}: food held in the world", loc="left", fontsize=10)
    h, lab = axes[0][0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper right", ncol=len(lab), frameon=False, fontsize=8.5)
    fig.suptitle("Opus 5.5 household heads over Haiku 5.5 households, against the three 5.5 monocultures", x=0.01, ha="left",
                 fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(out, dpi=150)
    json.dump(data, open(out.replace(".png", ".json"), "w"))
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:2])
