"""World 1 person-days lived over 100 days against each model's public release date, in the social charts' frame: social_eci.py
with release date on the x axis (Zach, 24 Dec: "What if you did the same like with release date rather than eci as x axis?").
Same numbers and choices (raw person-days; Haiku 5.5 the mean of five runs +- 1 SD; a straight line fitted without Opus 5.6).

Release dates: release_dates_d99.RELEASE (22 Dec: press reports, Anthropic's docs for the 5.6 models); Sonnet 5 2026-06-30 and
Opus 5 2026-07-24 (press reports, looked up 24 Dec); Sonnet 4.5 2025-09-29 and Haiku 4.5 2025-10-15 (Anthropic's announcements).

    python3 docs/review/39_monoculture/social_release.py      (writes social_release_scattering.png)
"""
import datetime as dt
import json
import os
import statistics as st

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import social_pooled as S  # noqa: E402
import scattering_ceiling as SC  # noqa: E402
from social_cost import frame  # noqa: E402
from social_eci import data  # noqa: E402
from release_dates_d99 import RELEASE as R0  # noqa: E402

HERE = S.HERE
RELEASE = dict(R0, **{"Sonnet 5": dt.date(2026, 6, 30), "Opus 5": dt.date(2026, 7, 24), "Sonnet 4.5": dt.date(2025, 9, 29),
                      "Haiku 4.5": dt.date(2025, 10, 15)})


def main():
    val, runs = data()
    num = {m: mdates.date2num(d) for m, d in RELEASE.items()}
    fit = [m for m in RELEASE if m not in ("Sonnet 4.5", "Opus 5.6")]
    x = np.array([num[m] for m in fit]); y = np.array([val[m] for m in fit])
    a, b = np.polyfit(x, y, 1)
    r = np.corrcoef(x, y)[0, 1]
    sd = float(np.std(y - (a * x + b), ddof=2))
    W, H = S.W_IN, S.H_IN
    fig = frame("World 1: person-days lived after\n100 days against model release date",
                "AI models run a simulated village of 16 founders for 100 days. Up: person-days\nlived (people alive each day, summed). "
                "Across: the date Anthropic released\nthe model.")
    ax = fig.add_axes((1.15 / W, 1.95 / H, (W - 1.6) / W, (H - 4.65) / H))
    lo, hi, end = mdates.date2num(dt.date(2025, 9, 1)), max(x), mdates.date2num(dt.date(2027, 1, 10))
    ax.plot([lo, hi], [a * lo + b, a * hi + b], color="#b5b5b5", lw=2, zorder=1, solid_capstyle="round")
    ax.plot([hi, end], [a * hi + b, a * end + b], color="#b5b5b5", lw=2, ls=(0, (4, 3)), zorder=1)
    x6, o6 = num["Opus 5.6"], val["Opus 5.6"]
    p6 = a * x6 + b
    ax.annotate("", (x6, o6 - 40), (x6, p6 + 10), arrowprops=dict(arrowstyle="-|>", color=S.MUTED, lw=1.4, mutation_scale=14), zorder=2)
    ax.text(x6 - 8, (o6 + p6) / 2 + 60, f"{o6 - p6:,.0f} more\nthan the\ntrend line", fontsize=11, color=S.MUTED, va="center", ha="right",
            linespacing=1.3)
    t = mdates.date2num(dt.date(2026, 1, 20))
    ax.text(t, a * t + b - 150, "trend line\n(fitted without Opus 5.6)", fontsize=10, color=S.MUTED, va="top", ha="left",
            linespacing=1.3)
    col = dict(SC.COL)
    nudge = {"Opus 5.6": (-14, 0, "right"), "Sonnet 5.6": (-12, 16, "right"), "Opus 5.5": (-14, 0, "right"), "Opus 5": (-14, 0, "right"),
             "Sonnet 5": (-14, 0, "right"), "Sonnet 5.5": (-14, -12, "right"), "Haiku 5.5": (-14, -42, "right"), "Sonnet 4.5": (14, 0, "left"),
             "Haiku 4.5": (14, 0, "left")}
    for m in RELEASE:
        v, c = val[m], col[m]
        if len(runs[m]) > 1:
            m_, s_ = st.mean(runs[m]), st.stdev(runs[m])
            ax.plot([num[m]] * len(runs[m]), runs[m], "_", color=c, ms=11, mew=1.6, alpha=0.4, zorder=2)
            ax.errorbar([num[m]], [m_], yerr=[[s_], [s_]], fmt="none", ecolor=c, elinewidth=2.4, capsize=6, capthick=2.2, zorder=2)
        hollow = m == "Sonnet 4.5"
        ax.plot(num[m], v, "o", ms=15, color=c, mfc="white" if hollow else c, mec=c if hollow else "white", mew=2.4 if hollow else 1.8,
                zorder=4)
        dx, dy, ha = nudge.get(m, (13, 0, "left"))
        name = m + ("\u2020" if hollow else "") + ("\nmean of 5 runs" if len(runs[m]) > 1 else "")
        ax.annotate(name, (num[m], v), xytext=(dx, dy), textcoords="offset points", fontsize=12.5, color=S.INK, va="center", ha=ha,
                    zorder=5, linespacing=1.2)
    ax.set_xlim(lo, end)
    ax.set_ylim(0, 1800)
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 4, 7, 10)))
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: mdates.num2date(v).strftime("%b\n%Y")))
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.grid(color=S.GRID, lw=0.6, zorder=0)
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    for s_ in ("left", "bottom"):
        ax.spines[s_].set_color("#9a9a9a")
    ax.tick_params(colors=S.MUTED, labelsize=11, length=0)
    ax.set_xlabel("release date", fontsize=11, color=S.MUTED)
    ax.set_ylabel("person-days lived in 100 days", fontsize=11, color=S.MUTED)
    per = json.load(open(os.path.join(HERE, "ceiling.json")))["the Scattering"]["pdays"]["median"][SC.H] / 100
    fig.text(0.45 / W, 0.3 / H,
             "One run each, except Haiku 5.5: the mean of five runs, the bar \u00b1 1 standard deviation, faint ticks the runs.\n"
             f"Trend line: a straight line through the other seven models (r = {r:+.2f}), dashed past them. Opus 5.6 and Sonnet 5.6\n"
             "were released the same day. \u2020 Sonnet 4.5 was stopped at day 50 (the model was retired before runs went to 100\n"
             "days): its person-days are for 50 days; it is not in the trend line. Release dates: Anthropic and press reports.\n"
             f"1% of the maximum possible person-days (the bar charts' scale) is about {per:.0f} person-days.",
             fontsize=8.5, color=S.MUTED, linespacing=1.35)
    fig.savefig(os.path.join(HERE, "social_release_scattering.png"), dpi=S.DPI)
    plt.close(fig)
    print("per month", a * 30.4, "r", r, "sd", sd, "Opus 5.6 gap", o6 - p6)


if __name__ == "__main__":
    main()
