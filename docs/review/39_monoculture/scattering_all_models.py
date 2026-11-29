"""The Scattering's monoculture arms, all six models (W-204): people alive by day (ticks: births) beside all the food held in the
world by day (every edible good in every container, carcasses left out), one line a model in the house colours. The series are
mono_population.py's and mono_food.py's.

    python3 docs/review/39_monoculture/scattering_all_models.py [/home/user/mono1]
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

TITLE = "The Scattering (4 homes, 16 founders)"


def ends_apart(ends, gap):
    """End labels moved apart where lines finish close together: [(y, label y)]."""
    out, last = [], None
    for y in sorted(ends):
        ly = y if last is None or y - last >= gap else last + gap
        out.append((y, ly))
        last = ly
    return dict(out)


def main(root="/home/user/mono1", out=os.path.join(HERE, "scattering_all_models.png")):
    fig, (ax_p, ax_f) = plt.subplots(1, 2, figsize=(14, 5.4))
    data, last = {}, 0
    for m, label, col in MP.MODELS:
        run = os.path.join(root, f"m5_{m}")
        if not os.path.exists(os.path.join(run, "days.jsonl")):
            continue
        xs, ys, born = MP.series(run)
        fx, fy = MF.series(run)
        data[m] = {"label": label, "colour": col, "pop": (xs, ys), "born": born, "food": (fx, fy)}
        last = max(last, xs[-1] if xs else 0, fx[-1] if fx else 0)
    for ax, key, ylabel, gap in ((ax_p, "pop", "people alive", 0.9), (ax_f, "food", "food held (nights' meals, all stores and hands)", 14)):
        ends = {}
        for m, d in data.items():
            xs, ys = d[key]
            ax.plot(xs, ys, color=d["colour"], lw=2, label=d["label"], solid_capstyle="round")
            if key == "pop":
                for bx, by in d["born"]:
                    ax.plot([bx], [by], marker="|", color=d["colour"], ms=7, mew=1.5)
            if xs:
                ends.setdefault(round(ys[-1], 3), []).append((xs[-1], d))
        placed = ends_apart([y for y in ends], gap)
        for y, items in ends.items():
            for i, (x, d) in enumerate(items):
                ax.annotate(f"{d['label']} {y:.0f}", (x, y), xytext=(x + 0.5, placed[y] + i * gap), textcoords="data",
                            fontsize=7.5, color="#333", va="center")
        ax.set_xlim(0, last + 9)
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
    ax_p.set_title("People alive (ticks: births)", loc="left", fontsize=10)
    ax_f.set_title("Food held in the world (carcasses left out)", loc="left", fontsize=10)
    h, lab = ax_p.get_legend_handles_labels()
    fig.legend(h, lab, loc="upper right", ncol=len(lab), frameon=False, fontsize=8)
    fig.suptitle(f"{TITLE}: every model's monoculture arm", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(out, dpi=150)
    json.dump({m: {k: v for k, v in d.items() if k != "colour"} for m, d in data.items()}, open(out.replace(".png", ".json"), "w"))
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:2])
