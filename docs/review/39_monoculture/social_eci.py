"""World 1 person-days lived over 100 days against the model's Epoch Capabilities Index, in the social charts' frame (Zach, 24 Dec:
"Make a version of the line / scatter chart formatted well similarly to the prev ones"). The numbers, fit and choices are
eci_100.py's: raw person-days (Zach: "just do raw person days lived"), Haiku 5.5 the mean of its five runs +- 1 SD and every other
model its first run (Zach: "opus has just one extra run so don't do an error bar"), a straight line fitted without Opus 5.6 (Zach:
"Make linear fit without opus 5.6"), model names only (Zach: "Just remove the x alive at day or died out"). Frame: social_cost.frame.

    python3 docs/review/39_monoculture/social_eci.py      (writes social_eci_scattering.png)
"""
import json
import os
import statistics as st

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import social_pooled as S  # noqa: E402
import scattering_ceiling as SC  # noqa: E402
import eci_measures as EM  # noqa: E402
from social_cost import frame  # noqa: E402

HERE = S.HERE
KEY = {"Opus 5.5": "opus55", "Sonnet 5.5": "sonnet55", "Haiku 5.5": "haiku55", "Sonnet 5": "sonnet5", "Sonnet 4.5": "sonnet45",
       "Haiku 4.5": "haiku45"}
ECI = {"Opus 5.6": 175, "Sonnet 5.6": 169, "Opus 5": 164}      # Zach, 24 Dec
ECI.update({m: EM.ECI[k] for m, k in KEY.items()})
CI = {m: EM.ECI_CI[k] for m, k in KEY.items()}


def data():
    rows = {m: p for m, p, _, _ in SC.runs("m5")}
    rows["Opus 5"] = sum(json.load(open(os.path.join(HERE, "ext_opus5.json")))["alive"])
    seeds = json.load(open(os.path.join(HERE, "seeds_m5_100.json")))["runs"]
    runs = {m: [v] for m, v in rows.items()}
    runs["Haiku 5.5"] += [seeds[f"m5_haiku55_s{s}"]["pdays"] for s in (2313, 2314, 2315, 2316)]
    return {m: st.mean(v) for m, v in runs.items()}, runs


def main():
    val, runs = data()
    fit = [m for m in ECI if m not in ("Sonnet 4.5", "Opus 5.6")]
    x = np.array([ECI[m] for m in fit]); y = np.array([val[m] for m in fit])
    a, b = np.polyfit(x, y, 1)
    r = np.corrcoef(x, y)[0, 1]
    sd = float(np.std(y - (a * x + b), ddof=2))
    W, H = S.W_IN, S.H_IN
    fig = frame("World 1: person-days lived after\n100 days against model capability",
                "AI models run a simulated village of 16 founders for 100 days. Up: person-days\nlived (people alive each day, summed). "
                "Across: the model's Epoch Capabilities\nIndex (ECI), a general score of model capability.")
    ax = fig.add_axes((1.15 / W, 1.95 / H, (W - 1.6) / W, (H - 4.65) / H))
    lo, hi = 141, max(x)
    ax.plot([lo, hi], [a * lo + b, a * hi + b], color="#b5b5b5", lw=2, zorder=1, solid_capstyle="round")
    ax.plot([hi, 176.5], [a * hi + b, a * 176.5 + b], color="#b5b5b5", lw=2, ls=(0, (4, 3)), zorder=1)
    o6, p6 = val["Opus 5.6"], a * ECI["Opus 5.6"] + b
    ax.annotate("", (ECI["Opus 5.6"], o6 - 40), (ECI["Opus 5.6"], p6 + 10),
                arrowprops=dict(arrowstyle="-|>", color=S.MUTED, lw=1.4, mutation_scale=14), zorder=2)
    ax.text(ECI["Opus 5.6"] - 0.6, (o6 + p6) / 2, f"{o6 - p6:,.0f} more\nthan the\ntrend line", fontsize=11, color=S.MUTED,
            va="center", ha="right", linespacing=1.3)
    ax.text(146, a * 146 + b - 70, "trend line\n(fitted without Opus 5.6)", fontsize=10, color=S.MUTED, va="top", ha="left",
            linespacing=1.3)
    col = dict(SC.COL)
    nudge = {"Opus 5.6": (-14, 0, "right"), "Sonnet 5.6": (-13, 6, "right"), "Opus 5.5": (10, -20, "left"), "Opus 5": (-13, 6, "right"),
             "Sonnet 5": (-4, 20, "right"), "Sonnet 5.5": (0, -22, "center"), "Haiku 5.5": (12, -42, "left"), "Sonnet 4.5": (0, 19, "center"),
             "Haiku 4.5": (0, 19, "center")}
    for m in ECI:
        v, c = val[m], col[m]
        if m in CI:
            ax.plot(CI[m], [v, v], color=c, lw=2.4, alpha=0.45, zorder=2, solid_capstyle="round")
        if len(runs[m]) > 1:
            m_, s_ = st.mean(runs[m]), st.stdev(runs[m])
            ax.plot([ECI[m]] * len(runs[m]), runs[m], "_", color=c, ms=11, mew=1.6, alpha=0.4, zorder=2)
            ax.errorbar([ECI[m]], [m_], yerr=[[s_], [s_]], fmt="none", ecolor=c, elinewidth=2.4, capsize=6, capthick=2.2, zorder=2)
        hollow = m == "Sonnet 4.5"
        ax.plot(ECI[m], v, "o", ms=15, color=c, mfc="white" if hollow else c, mec=c if hollow else "white", mew=2.4 if hollow else 1.8,
                zorder=4)
        dx, dy, ha = nudge.get(m, (13, 0, "left"))
        name = m + ("\u2020" if hollow else "") + ("\nmean of 5 runs" if len(runs[m]) > 1 else "")
        ax.annotate(name, (ECI[m], v), xytext=(dx, dy), textcoords="offset points", fontsize=12.5, color=S.INK, va="center", ha=ha,
                    zorder=5, linespacing=1.2)
    ax.set_xlim(140, 178)
    ax.set_ylim(0, 1800)
    ax.set_xticks(range(140, 180, 5))
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.grid(color=S.GRID, lw=0.6, zorder=0)
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    for s_ in ("left", "bottom"):
        ax.spines[s_].set_color("#9a9a9a")
    ax.tick_params(colors=S.MUTED, labelsize=11, length=0)
    ax.set_xlabel("Epoch Capabilities Index (ECI)", fontsize=11, color=S.MUTED)
    ax.set_ylabel("person-days lived in 100 days", fontsize=11, color=S.MUTED)
    per = json.load(open(os.path.join(HERE, "ceiling.json")))["the Scattering"]["pdays"]["median"][SC.H] / 100
    fig.text(0.45 / W, 0.3 / H,
             "One run each, except Haiku 5.5: the mean of five runs, the bar \u00b1 1 standard deviation, faint ticks the runs.\n"
             "Faint horizontal bars: Epoch AI's 95% intervals for ECI (none for Opus 5.6, Sonnet 5.6 or Opus 5). Trend line: a\n"
             f"straight line through the other seven models (r = {r:+.2f}), dashed past them. \u2020 Sonnet 4.5 was stopped at day 50\n"
             "(the model was retired before runs went to 100 days): its person-days are for 50 days; it is not in the trend line.\n"
             f"1% of the maximum possible person-days (the bar charts' scale) is about {per:.0f} person-days.",
             fontsize=8.5, color=S.MUTED, linespacing=1.35)
    fig.savefig(os.path.join(HERE, "social_eci_scattering.png"), dpi=S.DPI)
    plt.close(fig)
    print("slope", a, "r", r, "sd", sd, "Opus 5.6 gap", o6 - p6)


if __name__ == "__main__":
    main()
