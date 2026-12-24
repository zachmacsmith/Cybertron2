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


def scattering(windows=False, base=BASE):
    """{model: [% above Haiku 5.5 at each of DAYS the run reached]}, World 1 (the Scattering) only, all eight models; person-days
    to day t as scattering_ceiling.runs counts them to day 100"""
    import ast
    import json
    E = json.load(open(os.path.join(S.HERE, "ext100.json")))
    X99 = json.load(open(os.path.join(S.HERE, "ext100_day99.json")))
    after = {}                                          # alive after each night, night 0 first
    for m in P.MODELS:
        e = E[f"m5_{MB.KEY[m]}"]
        after[m] = list(e["alive"]) + ([] if "died_out" in e else [X99[f"m5_{MB.KEY[m]}"]["alive99"]])
    after["Sonnet 5"] = json.load(open(os.path.join(S.HERE, "ext_sonnet5.json")))["alive"]
    D = json.load(open(os.path.join(S.HERE, "..", "40_bicultural", "overnight_14dec", "demography.json")))
    for x in D["runs"]:
        if x["folder"] in ("m5_sonnet45", "m5_haiku45"):
            a = ast.literal_eval(x["alive_series"]) if isinstance(x["alive_series"], str) else x["alive_series"]
            after["Sonnet 4.5" if x["folder"] == "m5_sonnet45" else "Haiku 4.5"] = a["the Scattering"][1:]
    stopped = {"Sonnet 4.5": 50}
    if windows:                                         # average alive in each 25-day stretch (not cumulative)
        return {m: [sum((a + [0] * 100)[t - 25:t]) / 25 for t in DAYS if t <= stopped.get(m, 100)] for m, a in after.items()}
    out = {}
    for m, a in after.items():
        out[m] = []
        for t in DAYS:
            if t > stopped.get(m, 100):
                break
            out[m].append(100 * (sum(a[:t]) / sum(after[base][:t]) - 1))
    return out


def draw(A, shown, col, title, lead, foot, out, ms=11, base=BASE):
    W_IN, H_IN, INK, MUTED, GRID = S.W_IN, S.H_IN, S.INK, S.MUTED, S.GRID
    fig = plt.figure(figsize=(W_IN, H_IN))
    S.logo(fig, 0.45, H_IN - 0.62, 0.17)
    fig.text(0.45 + 0.17 * 2 + 0.16, H_IN - 0.52, "Society Eval v0.1", transform=fig.dpi_scale_trans, fontsize=15, fontweight="bold",
             color=INK, va="center")
    fig.text(0.45 / W_IN, 1 - 0.88 / H_IN, title, fontsize=19.5, fontweight="bold", color=INK, va="top", linespacing=1.15)
    fig.text(0.45 / W_IN, 1 - 2.16 / H_IN, lead, fontsize=10.5, color=MUTED, va="top", linespacing=1.35)
    ax = fig.add_axes((1.15 / W_IN, 1.25 / H_IN, (W_IN - 3.2) / W_IN, (H_IN - 4.55) / H_IN))
    ax.axhline(0, color=col[base], lw=2.2, ls=(0, (5, 3)), zorder=2)
    for m in shown:                                    # lined up at each day: overlapping early is the point (Zach, 24 Dec)
        xs = list(DAYS[:len(A[m])])
        ax.plot(xs, A[m], color=col[m], lw=1.4, alpha=0.45, zorder=2)
        ax.plot(xs, A[m], "o", color=col[m], ms=ms, mec="white", mew=1.5, zorder=3)
        if len(A[m]) < len(DAYS):                       # a run that stopped early: named at its last dot
            ax.annotate(f"{m} (stopped at day {DAYS[len(A[m]) - 1]})", (xs[-1], A[m][-1]), xytext=(9, 0), textcoords="offset points",
                        fontsize=9.5, color=MUTED, va="center")
    ends = [(m, A[m][-1]) for m in shown if len(A[m]) == len(DAYS)]
    lo = min(0, min(min(A[m]) for m in shown))
    top = max(v for _, v in ends) * 1.08
    ax.set_ylim(lo - 15, top)
    lab = T.spread([v for _, v in ends], (top - lo + 15) * 0.06)
    for (m, v), ly in zip(ends, lab):
        ax.text(110.5, ly, f"{m}  {v:+.0f}%", va="center", ha="left", fontsize=12, color=INK, clip_on=False)
        ax.plot([104, 109.5], [v, ly], color=col[m], lw=1, clip_on=False)
    ax.text(110.5, 0, f"{base} (baseline)", va="center", ha="left", fontsize=11, color=INK, clip_on=False)
    ax.set_xlim(19, 104)
    ax.set_xticks(DAYS, [f"day {t}" for t in DAYS])
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"+{v:.0f}%" if v > 0 else f"{v:.0f}%"))
    ax.grid(axis="y", color=GRID, lw=0.6, zorder=0)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color("#9a9a9a")
    ax.tick_params(colors=MUTED, labelsize=11.5, length=0)
    ax.set_ylabel(f"person-days lived above {base}", fontsize=11, color=MUTED)
    fig.text(0.45 / W_IN, 0.3 / H_IN, foot, fontsize=8.6, color=MUTED, va="bottom", linespacing=1.4)
    fig.savefig(os.path.join(S.HERE, out), dpi=S.DPI)
    plt.close(fig)
    print(out, {m: [round(v) for v in A[m]] for m in A})


def windows_chart():
    """World 1, all eight models: average people alive in each 25-day stretch, so a village that dies falls to 0 (Zach, 24 Dec:
    "it doesn't quite show that they diverge fully?": the running total keeps every day already lived)"""
    import scattering_ceiling as SC
    A = scattering(windows=True)
    col = dict(P.COL, **{m: SC.COL[m] for m in ("Sonnet 5", "Sonnet 4.5", "Haiku 4.5")})
    shown = list(T.ORDER) + ["Sonnet 5", "Sonnet 4.5", "Haiku 4.5"]
    W_IN, H_IN, INK, MUTED, GRID = S.W_IN, S.H_IN, S.INK, S.MUTED, S.GRID
    fig = plt.figure(figsize=(W_IN, H_IN))
    S.logo(fig, 0.45, H_IN - 0.62, 0.17)
    fig.text(0.45 + 0.17 * 2 + 0.16, H_IN - 0.52, "Society Eval v0.1", transform=fig.dpi_scale_trans, fontsize=15, fontweight="bold",
             color=INK, va="center")
    fig.text(0.45 / W_IN, 1 - 0.88 / H_IN, "World 1: average people alive in\neach 25-day stretch",
             fontsize=19.5, fontweight="bold", color=INK, va="top", linespacing=1.15)
    fig.text(0.45 / W_IN, 1 - 1.82 / H_IN, "AI models run a simulated village of 16 founders for 100 days. Each dot is\nhow many people "
             "were alive on an average day of that stretch.", fontsize=10.5, color=MUTED, va="top", linespacing=1.35)
    ax = fig.add_axes((1.0 / W_IN, 1.25 / H_IN, (W_IN - 2.85) / W_IN, (H_IN - 4.0) / H_IN))
    ax.axhline(16, color="#9a9a9a", lw=1, ls=(0, (3, 3)), zorder=1)
    ax.text(103.5, 16.3, "16 founders", fontsize=9.5, color=MUTED, va="bottom", ha="right")
    for m in reversed(shown):
        xs = list(DAYS[:len(A[m])])
        ax.plot(xs, A[m], color=col[m], lw=1.4, alpha=0.45, zorder=2)
        ax.plot(xs, A[m], "o", color=col[m], ms=10, mec="white", mew=1.5, zorder=3)
        if len(A[m]) < len(DAYS):
            ax.annotate(f"{m} (stopped at day {DAYS[len(A[m]) - 1]})", (xs[-1], A[m][-1]), xytext=(9, 0), textcoords="offset points",
                        fontsize=9.5, color=MUTED, va="center")
    ends = [(m, A[m][-1]) for m in shown if len(A[m]) == len(DAYS)]
    ax.set_ylim(-0.8, 21.5)
    lab = T.spread([v for _, v in ends], 22.3 * 0.058)
    for (m, v), ly in zip(ends, lab):
        ax.text(110.5, ly, f"{m}  {v:.1f}" if 0 < v < 2 else f"{m}  {v:.0f}", va="center", ha="left", fontsize=11.5, color=INK,
                clip_on=False)
        ax.plot([104, 109.5], [v, ly], color=col[m], lw=1, clip_on=False)
    ax.set_xlim(19, 104)
    ax.set_xticks(DAYS, ["days 1-25", "days 26-50", "days 51-75", "days 76-100"])
    ax.grid(axis="y", color=GRID, lw=0.6, zorder=0)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color("#9a9a9a")
    ax.tick_params(colors=MUTED, labelsize=11, length=0)
    ax.set_ylabel("average people alive", fontsize=11, color=MUTED)
    fig.text(0.45 / W_IN, 0.3 / H_IN, "One run each. Each dot is the person-days lived in that stretch divided by 25; a village that has died "
             "out is at 0.\nSonnet 4.5 was stopped at day 50 (Anthropic retired the model before runs were extended to 100 days).",
             fontsize=8.6, color=MUTED, va="bottom", linespacing=1.4)
    fig.savefig(os.path.join(S.HERE, "social_diverge_window_scattering.png"), dpi=S.DPI)
    plt.close(fig)


def main():
    draw(above(), [m for m in T.ORDER if m != BASE], P.COL, "The models pull apart over time:\ncumulative person-days lived compared\nwith Haiku 5.5",
         "AI models run simulated villages for 100 days. Each dot is how many more\nperson-days a model's villages had lived by that day than Haiku 5.5's.\nGeometric mean of 3 worlds.",
         "One run each per world. Part of the widening is Haiku 5.5 dying out: its villages died out on day 42 in World 1\nand day 99 in World 3, "
         "and its World 2a people on day 51; after that its person-days stop growing.",
         "social_diverge.png")
    import scattering_ceiling as SC
    col = dict(P.COL, **{m: SC.COL[m] for m in ("Sonnet 5", "Sonnet 4.5", "Haiku 4.5")})
    b = "Haiku 4.5"                                     # World 1's baseline (Zach, 24 Dec: "for the scattering use haiku 4.5 as the baseline")
    shown = list(T.ORDER) + ["Sonnet 5", "Sonnet 4.5"]
    draw(scattering(base=b), shown, col, f"World 1: the models pull apart over\ntime: cumulative person-days lived\ncompared with {b}",
         "AI models run a simulated village of 16 founders for 100 days. Each dot is how\nmany more person-days a model's village had lived "
         f"by that day than {b}'s.",
         "One run each. Sonnet 4.5 was stopped at day 50 (Anthropic retired the model before runs were extended to\n100 days). "
         f"Part of the widening is {b} dying out: its village died out on day 37, after which its person-days\nstop growing.",
         "social_diverge_scattering.png", ms=10, base=b)
    windows_chart()


if __name__ == "__main__":
    main()
