"""How the models pull apart over time, for a LinkedIn / X post (Zach, 24 Dec: "a chart showing how model outcomes diverge over time
but not with the full ones over all time as that is too noisy. Maybe sample like 25, 50, 75, 100 days, use the geometric mean person
days across the worlds at each of those points have a coloured dot at the vertical position for the percentage it is higher than
haiku (with haiku as a baseline clearly)"). The frame and mark are social_pooled.py's.

At day t (counted from 1) each model's person-days lived to day t in each world are divided by Haiku 5.5's in the same world; the
three worlds' ratios are pooled by geometric mean (Wealdmarch: the mean of the log ratios of its two peoples), as on the pooled
bar chart. The ceiling divides out, so this is the pooled bar's ratio to Haiku 5.5 at day t. Day 100 is pooled_bar.share_logs()
(night 99 counted); days 25, 50, 75 are mono_bi_2x2.series() at t - 1.

    python3 docs/review/39_monoculture/social_diverge.py      (writes social_diverge.png)
"""
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import mono_bi_2x2 as MB  # noqa: E402
import pooled_bar as P  # noqa: E402
import social_pooled as S  # noqa: E402
import social_time as T  # noqa: E402

DAYS = (25, 50, 75, 100)
BASE = "Haiku 5.5"


def above():
    """{model: [% above Haiku 5.5 at each of DAYS]}"""
    Sr, L100 = MB.series(), P.share_logs()
    out = {m: [] for m in P.MODELS}
    for t in DAYS:
        if t == 100:
            L = L100
        else:
            L = {}
            for m in P.MODELS:
                L[m] = {w: math.log(Sr[w][m][t - 1][1]) for w in ("Fallowmere", "the Scattering")}
                L[m]["Wealdmarch"] = sum(math.log(Sr[p][m][t - 1][1]) for p in ("Ashfolk", "Reedfolk")) / 2
        for m in P.MODELS:
            out[m].append(100 * (math.exp(sum(L[m][w] - L[BASE][w] for w in L[BASE]) / 3) - 1))
    return out


def main():
    A = above()
    W_IN, H_IN, INK, MUTED, GRID = S.W_IN, S.H_IN, S.INK, S.MUTED, S.GRID
    fig = plt.figure(figsize=(W_IN, H_IN))
    S.logo(fig, 0.45, H_IN - 0.62, 0.17)
    fig.text(0.45 + 0.17 * 2 + 0.16, H_IN - 0.52, "Society Eval v0.1", transform=fig.dpi_scale_trans, fontsize=15, fontweight="bold",
             color=INK, va="center")
    fig.text(0.45 / W_IN, 1 - 0.88 / H_IN, "The models pull apart over time:\ncumulative person-days lived compared\nwith Haiku 5.5",
             fontsize=19.5, fontweight="bold", color=INK, va="top", linespacing=1.15)
    fig.text(0.45 / W_IN, 1 - 2.16 / H_IN, "AI models run simulated villages for 100 days. Each dot is how many more\nperson-days a "
             "model's villages had lived by that day than Haiku 5.5's.\nGeometric mean of 3 worlds.",
             fontsize=10.5, color=MUTED, va="top", linespacing=1.35)
    ax = fig.add_axes((1.15 / W_IN, 1.25 / H_IN, (W_IN - 3.0) / W_IN, (H_IN - 4.55) / H_IN))
    ax.axhline(0, color=P.COL[BASE], lw=2.2, ls=(0, (5, 3)), zorder=2)
    shown = [m for m in T.ORDER if m != BASE]
    for k, m in enumerate(shown):                      # side by side at each day so none hides another (a presentation choice)
        xs = [t + 3.2 * (k - (len(shown) - 1) / 2) for t in DAYS]
        ax.plot(xs, A[m], color=P.COL[m], lw=1.4, alpha=0.45, zorder=2)
        ax.plot(xs, A[m], "o", color=P.COL[m], ms=11, mec="white", mew=1.5, zorder=3)
    ends = [(m, A[m][-1]) for m in T.ORDER if m != BASE]
    top = max(v for _, v in ends) * 1.08
    ax.set_ylim(-15, top)
    lab = T.spread([v for _, v in ends], (top + 15) * 0.06)
    for (m, v), ly in zip(ends, lab):
        ax.text(110.5, ly, f"{m}  +{v:.0f}%", va="center", ha="left", fontsize=12, color=INK, clip_on=False)
        ax.plot([107.5, 109.5], [v, ly], color=P.COL[m], lw=1, clip_on=False)
    ax.text(110.5, 0, f"{BASE}\n(baseline)", va="center", ha="left", fontsize=12, color=INK, clip_on=False, linespacing=1.1)
    ax.set_xlim(17, 107)
    ax.set_xticks(DAYS, [f"day {t}" for t in DAYS])
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"+{v:.0f}%" if v > 0 else f"{v:.0f}%"))
    ax.grid(axis="y", color=GRID, lw=0.6, zorder=0)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color("#9a9a9a")
    ax.tick_params(colors=MUTED, labelsize=11.5, length=0)
    ax.set_ylabel("person-days lived above Haiku 5.5", fontsize=11, color=MUTED)
    fig.text(0.45 / W_IN, 0.3 / H_IN, "One run each per world; at each day the models' dots sit side by side. Part of the widening is Haiku 5.5 dying out:\nits villages died out on day 42 in World 1 and day 99 in World 3, and its World 2a people on day 51;\nafter that its person-days stop growing.",
             fontsize=8.6, color=MUTED, va="bottom", linespacing=1.4)
    fig.savefig(os.path.join(S.HERE, "social_diverge.png"), dpi=S.DPI)
    plt.close(fig)
    print({m: [round(v) for v in A[m]] for m in A})


if __name__ == "__main__":
    main()
