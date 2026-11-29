"""Every arm so far of Fallowmere and the Scattering with the 5.5 models (W-204, W-216, W-217, W-218, W-219): people alive by day
(ticks: births) and all the food held in the world by day (carcasses left out). Colour is who plays (house colours; black, Opus 5.5
heads over Haiku 5.5 households; magenta, Fable 5.2 heads); line style is the engine: solid, the code the world's 5.5 arms ran on
(Fallowmere 008566eb, the Scattering 00c8cb9b; the heads reruns on those with seat_models carried back); dashed, the engine of 29 Nov
(52ffdb35). An arm still running ends at its last day, marked "running". Series from mono_population.py and mono_food.py.

    python3 docs/review/39_monoculture/runs_compare.py [/home/user/mono1]
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mono_food as MF  # noqa: E402
import mono_population as MP  # noqa: E402

OPUS, SONNET, HAIKU, HEADS, FABLE = "#1baf7a", "#eb6834", "#2a78d6", "#222222", "#b5338a"
ARMS = {  # world: [(run, label, colour, dashed, last day wanted)]
    "Fallowmere (12 founders, 3 households)": [
        ("m1b_opus55", "all Opus 5.5", OPUS, False, 59), ("m1b_sonnet55", "all Sonnet 5.5", SONNET, False, 59),
        ("m1b_haiku55", "all Haiku 5.5", HAIKU, False, 59), ("mono_m1_heads_orig", "Opus heads, Haiku rest", HEADS, False, 59),
        ("mono_m1_heads_fable", "Fable heads, Haiku rest", FABLE, False, 59),
        ("mono_m1_heads", "Opus heads, Haiku rest", HEADS, True, 59), ("mono_m1_haiku55_e29", "all Haiku 5.5", HAIKU, True, 59)],
    "The Scattering (16 founders, 4 households)": [
        ("m5_opus55", "all Opus 5.5", OPUS, False, 49), ("m5_sonnet55", "all Sonnet 5.5", SONNET, False, 49),
        ("m5_haiku55", "all Haiku 5.5", HAIKU, False, 49), ("mono_m5_heads_orig", "Opus heads, Haiku rest", HEADS, False, 49),
        ("mono_m5_heads", "Opus heads, Haiku rest", HEADS, True, 49), ("mono_m5_haiku55_e29", "all Haiku 5.5", HAIKU, True, 49)],
}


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


def main(root="/home/user/mono1", out=os.path.join(HERE, "runs_compare.png")):
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    data = {}
    for row, (title, arms) in enumerate(ARMS.items()):
        ax_p, ax_f = axes[row]
        last = 0
        for run, label, col, dashed, want in arms:
            path = os.path.join(root, run)
            if not os.path.exists(os.path.join(path, "days.jsonl")):
                continue
            xs, ys, born = MP.series(path)
            fx, fy = MF.series(path)
            n = sum(1 for _ in open(os.path.join(path, "days.jsonl")))
            dead = bool(ys) and ys[-1] == 0
            running = n - 1 < want and not dead and not os.path.exists(os.path.join(root, f"staging_{run}"))
            data[run] = {"label": label, "engine": "29 Nov" if dashed else "original", "pop": (xs, ys), "food": (fx, fy),
                         "born": born, "running": running}
            ls = (0, (5, 2.5)) if dashed else "-"
            lw = 2.4 if col in (HEADS, FABLE) else 1.8
            ax_p.plot(xs, ys, color=col, lw=lw, ls=ls, solid_capstyle="round")
            for bx, by in born:
                ax_p.plot([bx], [by], marker="|", color=col, ms=6, mew=1.3)
            ax_f.plot(fx, fy, color=col, lw=lw, ls=ls, solid_capstyle="round")
            if running and xs:
                ax_p.annotate("running", (xs[-1], ys[-1]), xytext=(4, 4), textcoords="offset points", fontsize=7, color=col)
                ax_f.annotate("running", (fx[-1], fy[-1]), xytext=(4, 4), textcoords="offset points", fontsize=7, color=col)
            last = max(last, want)
        for ax in (ax_p, ax_f):
            ax.set_xlim(0, last + 1)
        style(ax_p, "people alive")
        style(ax_f, "food held (nights' meals, all stores and hands)")
        ax_p.set_title(f"{title}: people alive (ticks: births)", loc="left", fontsize=10)
        ax_f.set_title(f"{title}: food held in the world", loc="left", fontsize=10)
    who = [Line2D([], [], color=c, lw=2.2, label=l) for c, l in ((OPUS, "all Opus 5.5"), (SONNET, "all Sonnet 5.5"),
                                                                  (HAIKU, "all Haiku 5.5"), (HEADS, "Opus 5.5 heads, Haiku 5.5 rest"),
                                                                  (FABLE, "Fable 5.2 heads, Haiku 5.5 rest" + ("" if "mono_m1_heads_fable" in data else " (queued)")))]
    eng = [Line2D([], [], color="#555", lw=2, ls="-", label="original engine (the 5.5 arms' code)"),
           Line2D([], [], color="#555", lw=2, ls=(0, (5, 2.5)), label="engine of 29 Nov (plough fix and later)")]
    fig.legend(handles=who + eng, loc="upper center", ncol=4, frameon=False, fontsize=8.5, bbox_to_anchor=(0.5, 0.965))
    fig.suptitle("Fallowmere and the Scattering: every 5.5-model arm so far, one run each", x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0, 1, 0.91))
    fig.savefig(out, dpi=150)
    json.dump(data, open(out.replace(".png", ".json"), "w"))
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:2])
