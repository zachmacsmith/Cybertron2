"""World 1 (the Scattering) after 100 days: raw person-days lived (no ceiling) against the model's Epoch Capabilities Index
(Zach, 24 Dec: "Does opus 5 fit the eci trends as well? Can you make that chart again of eci against person days lived. Sonnet 5.6
is 169 and opus 5.6 is 175"). eci_survival.py's chart (days 0 to 49), now to day 100 with the 5.6 models placed on the ECI axis.

ECI: eci_measures.ECI (Epoch AI, as Zach copied it on 29 Nov) and the three values Zach gave on 24 Dec (Opus 5.6 175, Sonnet 5.6
169, Opus 5 164; no intervals).
Share: scattering_ceiling.runs (seed 2311, night 99 counted), Opus 5 ext_opus5.json. Repeat runs (Haiku 5.5 seeds 2313-2316; Opus 5.6
seed 2312): seeds_m5_100.json (each run.db, read as ext100_charts.read); those models stand at the mean of their runs, ± 1 SD.
Fit: a straight line, least squares of person-days on ECI, over the seven models run to day 100 other than Opus 5.6 (Zach, 24 Dec:
"Make linear fit without opus 5.6"; linear and exponential tie on those seven, the quadratic overfits), drawn solid over their ECI
and dashed on to 175, with Opus 5.6's distance from it marked. Not fitted: Opus 5.6, and Sonnet 4.5 (stopped at day 50: drawn, not
fitted).

    python3 docs/review/39_monoculture/eci_100.py
"""
import json, math, os, re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import scattering_ceiling as SC
import eci_measures as EM
import statistics as st
from eci_missed import seed_bar

HERE = os.path.dirname(os.path.abspath(__file__))
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
LIVE = "/home/user/mono1"
KEY = {"Opus 5.6": "opus56", "Sonnet 5.6": "sonnet56", "Opus 5.5": "opus55", "Sonnet 5.5": "sonnet55", "Haiku 5.5": "haiku55",
       "Sonnet 5": "sonnet5", "Sonnet 4.5": "sonnet45", "Haiku 4.5": "haiku45"}
ECI = {"Opus 5.6": 175, "Sonnet 5.6": 169, "Opus 5": 164}      # Zach, 24 Dec ("Sonnet 5.6 is 169 and opus 5.6 is 175"; "Opus 5 is 164")
ECI.update({m: EM.ECI[k] for m, k in KEY.items() if k in EM.ECI})
CI = {m: EM.ECI_CI[k] for m, k in KEY.items() if k in EM.ECI_CI}
COL = dict(SC.COL)


def main():
    C = json.load(open(os.path.join(HERE, "ceiling.json")))["the Scattering"]["pdays"]["median"][SC.H]
    rows = {m: (p, how) for m, p, how, _ in SC.runs("m5")}       # raw person-days (Zach, 24 Dec: "don't do it as percentage, just
                                                                      # do raw person days lived")
    o5 = json.load(open(os.path.join(HERE, "ext_opus5.json")))
    rows["Opus 5"] = (sum(o5["alive"]), ("died", o5["died_out"]))
    SEEDS = json.load(open(os.path.join(HERE, "seeds_m5_100.json")))["runs"]
    # the repeat runs (Zach, 24 Dec: "have the error bar on it like we did in the past"): a model with more than one run to day 100
    # stands at the mean of its runs with a bar of +- one standard deviation and a faint tick a run (eci_missed.seed_bar)
    REP = {"Haiku 5.5": [f"m5_haiku55_s{s}" for s in (2313, 2314, 2315, 2316)]}   # Opus 5.6 has one repeat: its first run only (Zach,
                                                                                   # 24 Dec: "opus has just one extra run so don't do an error bar")
    runs = {m: [rows[m][0]] + [SEEDS[r]["pdays"] for r in REP.get(m, [])] for m in rows}
    val = {m: st.mean(v) for m, v in runs.items()}
    fit = [m for m in ECI if m not in ("Sonnet 4.5", "Opus 5.6")]
    x = np.array([ECI[m] for m in fit]); y = np.array([val[m] for m in fit])
    a, b = np.polyfit(x, y, 1)
    r = np.corrcoef(x, y)[0, 1]
    sd = float(np.std(y - (a * x + b), ddof=2))

    fig, ax = plt.subplots(figsize=(10.5, 6.6))
    lo_, hi_ = min(x) - 2, max(x)
    ax.plot([lo_, hi_], [a * lo_ + b, a * hi_ + b], color="#bbbbbb", lw=1.6, zorder=1)
    ax.plot([hi_, 177], [a * hi_ + b, a * 177 + b], color="#bbbbbb", lw=1.6, ls=(0, (4, 3)), zorder=1)
    o6, p6 = val["Opus 5.6"], a * ECI["Opus 5.6"] + b
    ax.annotate("", (ECI["Opus 5.6"], o6 - 25), (ECI["Opus 5.6"], p6), arrowprops=dict(arrowstyle="->", color=MUTED, lw=1.2), zorder=2)
    ax.text(ECI["Opus 5.6"] + 0.5, (o6 + p6) / 2, f"+{o6 - p6:,.0f} above\nthe line", fontsize=9.5, color=MUTED, va="center")
    ax.plot(ECI["Opus 5.6"], p6, "_", color=MUTED, ms=12, mew=1.5, zorder=2)
    for m in ECI:
        v, how = val[m], rows[m][1]
        c = COL[m]
        if m in CI:
            ax.plot(CI[m], [v, v], color=c, lw=2, alpha=0.5, zorder=2)
        hollow = m == "Sonnet 4.5"
        ax.plot(ECI[m], v, "o", ms=12, color=c, mfc="white" if hollow else c, mec=c if hollow else "white", mew=2 if hollow else 1.5,
                zorder=4)
        if len(runs[m]) > 1:
            seed_bar(ax, ECI[m], runs[m], c)
        end = ""                     # no end state on this chart (Zach, 24 Dec: "Just remove the x alive at day or died out")
        if len(runs[m]) > 1:
            end = f"\nmean of {len(runs[m])} runs, ± 1 SD"
        dx, dy, ha = {"Opus 5.5": (12, -10, "left"), "Sonnet 5.6": (12, 6, "left"), "Opus 5.6": (-16, 0, "right"),
                      "Haiku 5.5": (14, -10, "left"), "Sonnet 5": (0, 18, "center"), "Opus 5": (-12, 8, "right")}.get(m, (8, 15, "left"))
        ax.annotate(f"{m}{end}", (ECI[m], v), xytext=(dx, dy), textcoords="offset points", ha=ha, va="center", fontsize=10,
                    color=INK, zorder=5)
    ax.set_xlim(140, 178)
    ax.set_ylim(0, 1800)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.grid(color=GRID, lw=0.6, zorder=0)
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    for s_ in ("left", "bottom"):
        ax.spines[s_].set_color("#9a9a9a")
    ax.tick_params(colors=MUTED, labelsize=10.5, length=0)
    ax.set_xlabel("Epoch Capabilities Index", fontsize=11.5, color=INK)
    ax.set_ylabel("person-days lived, days 0 to 99", fontsize=11.5, color=INK)
    ax.set_title("World 1 (16 founders): person-days lived after 100 days against model capability", loc="left", fontsize=13.5,
                 color=INK)
    ax.text(0.02, 0.97, f"straight-line fit without Opus 5.6: +{a:.0f} person-days per ECI point (r = {r:+.2f}, {len(fit)} models)\n"
            f"typical distance from the line: {sd:.0f} person-days; one run each, Haiku 5.5 the mean of 5", transform=ax.transAxes, fontsize=10.5, color=INK, va="top", linespacing=1.4)
    fig.text(0.01, 0.012, "ECI: Epoch AI as copied on 29 Nov 2026 (horizontal bars: its 95% intervals); Opus 5.6 175, Sonnet 5.6 169 "
             "and Opus 5 164 as given on 24 Dec (no intervals).\nSonnet 4.5 (hollow) was stopped at day 50, so it is drawn but not fitted. The grey "
             "line is the fit (dashed past the models it was fitted to); it is not a forecast.\nHaiku 5.5 (five runs): the mean ± 1 standard deviation of the runs; faint ticks are the runs.", fontsize=8.5, color=MUTED)
    fig.subplots_adjust(left=0.1, right=0.97, top=0.92, bottom=0.19)
    fig.savefig(os.path.join(HERE, "eci_100.png"), dpi=150)
    print("a", a, "b", b, "r", r, "sd", sd, "Opus 5.6", o6, "line", p6,
          "residuals", {m: round(val[m] - (a * ECI[m] + b)) for m in fit})


main()
