"""Fallowmere alone: people alive and food held by day for every 5.5-model arm on its original engine, drawn from runs_compare.json
(the series runs_compare.py saved; run that first). Quick: it reads no run journals. The lighter blue band is the range of six
Haiku 5.5 runs (seed 2311 drawn, plus seeds 2312 to 2316 from seed_series.json; see runs_compare.py).

    python3 docs/review/39_monoculture/runs_compare_fallowmere.py
"""
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from runs_compare import FABLE, HAIKU, HEADS, OPUS, SONNET, seed_band, style  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = [("m1b_opus55", "all Opus 5.5", OPUS), ("m1b_sonnet55", "all Sonnet 5.5", SONNET), ("m1b_haiku55", "all Haiku 5.5", HAIKU),
        ("mono_m1_heads_orig", "Opus 5.5 heads, Haiku 5.5 rest", HEADS), ("mono_m1_heads_fable", "Fable 5.2 heads, Haiku 5.5 rest", FABLE)]


def main(out=os.path.join(HERE, "runs_compare_fallowmere.png")):
    d = json.load(open(os.path.join(HERE, "runs_compare.json")))
    fig, (ax_p, ax_f) = plt.subplots(1, 2, figsize=(15, 5.6))
    nseeds, nband = 0, {}
    for run, label, col in RUNS:
        if run not in d:
            continue
        k, means = seed_band(ax_p, ax_f, run, d, 59, col)
        nband[col] = max(nband.get(col, 0), k)
        nseeds = max(nseeds, nband.get(HAIKU, 0))
        lw = 2.4 if col in (HEADS, FABLE) else 1.8
        if means:                                                            # a model with repeats: its mean (Zach, 12 Dec)
            ax_p.plot(*means["pop"], color=col, lw=2.2, solid_capstyle="round")
            ax_f.plot(*means["food"], color=col, lw=2.2, solid_capstyle="round")
            continue
        xs, ys = d[run]["pop"]
        ax_p.plot(xs, ys, color=col, lw=lw, solid_capstyle="round")
        for bx, by in d[run]["born"]:
            ax_p.plot([bx], [by], marker="|", color=col, ms=6, mew=1.3)
        fx, fy = d[run]["food"]
        ax_f.plot(fx, fy, color=col, lw=lw, solid_capstyle="round")
    for ax in (ax_p, ax_f):
        ax.set_xlim(0, 60)
    style(ax_p, "people alive")
    style(ax_f, "food held (nights' meals, all stores and hands)")
    ax_p.set_title("People alive (ticks: births)", loc="left", fontsize=10)
    ax_f.set_title("Food held in the world", loc="left", fontsize=10)
    fig.legend(handles=[Line2D([], [], color=c, lw=2.2, label=l + (f" (mean of {nband[c]} runs; band: range)" if nband.get(c) else ""))
                        for _, l, c in RUNS], loc="upper center", ncol=5, frameon=False,
               fontsize=8.5, bbox_to_anchor=(0.5, 0.93))
    fig.suptitle("Fallowmere (12 founders, 3 households): every 5.5-model arm on its original engine, one run each" + (f" except Haiku 5.5 ({nseeds} runs)" + (f" and Sonnet 5.5 ({nband[SONNET]})" if nband.get(SONNET) else "") + ", drawn as their mean" if nseeds else ""), x=0.01,
                 ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0, 1, 0.86))
    fig.savefig(out, dpi=150)
    print(out)


if __name__ == "__main__":
    main()
