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
            out[m].append((t, 100 * (math.exp(sum(L[m][w] - L[BASE][w] for w in L[BASE]) / 3) - 1), "o", None))
    return out


def scattering(windows=False, base=BASE):
    """{model: [% above Haiku 5.5 at each of DAYS the run reached]}, World 1 (the Scattering) only, all eight models; person-days
    to day t as scattering_ceiling.runs counts them to day 100"""
    after, died = alive_after()
    stopped = {"Sonnet 4.5": 50}
    out = {}
    for m, a in after.items():
        out[m], pad = [], a + [0] * 100
        for t in DAYS:
            if t > stopped.get(m, 100):
                break
            d = died[m]
            if windows:                                 # person-days lived in each 25-day stretch (not a running total)
                v = sum(pad[t - 25:t])
                if d and d <= t:
                    out[m].append((t, v, "x", d))
                    break
            else:
                if d and d <= t:
                    out[m].append((d, 100 * (sum(a[:d]) / sum(after[base][:d]) - 1), "x", d))
                    break
                v = 100 * (sum(a[:t]) / sum(after[base][:t]) - 1)
            out[m].append((t, v, "o", None))
    return out, died


def alive_after():
    """World 1's eight runs: alive after each night (night 0 first), and the day each village died out (from 1)"""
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
            k = "Sonnet 4.5" if x["folder"] == "m5_sonnet45" else "Haiku 4.5"
            after[k] = a["the Scattering"][1:] + ([0] if k == "Haiku 4.5" else [])   # its series ends before the night it died out
    died = {m: next((k + 1 for k, v in enumerate(a) if v == 0), None) for m, a in after.items()}
    return after, died


def marks(ax, pts, m, c, ms, nudge=None):
    """one model's line: dots at the sampled days; a cross where its village died out and nothing after (Zach, 24 Dec: "Add an x when
    a population dies out and stop it there don't continue the lines"); a run stopped early named at its last dot"""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    ax.plot(xs, ys, color=c, lw=1.4, alpha=0.45, zorder=2)
    o = [p for p in pts if p[2] == "o"]
    ax.plot([p[0] for p in o], [p[1] for p in o], "o", color=c, ms=ms, mec="white", mew=1.5, zorder=3)
    x, y, mark, d = pts[-1]
    if mark == "x":
        ax.plot(x, y, "x", color=c, ms=ms + 1, mew=2.6, zorder=4)
        dx, dy, ha = (nudge or {}).get(m, (9, 0, "left"))      # the cross and the day (Zach, 24 Dec: "the x is enough and the day")
        ax.annotate(f"day {d}", (x, y), xytext=(dx, dy), textcoords="offset points", fontsize=10, color=c, fontweight="bold",
                    va="center", ha=ha, zorder=5, bbox=dict(fc="white", ec="none", alpha=0.85, pad=0.8))
    elif x < DAYS[-1]:                                  # stopped, not died out: a diamond, explained in the footnote (Zach, 24 Dec)
        ax.plot(x, y, "D", color=c, ms=ms - 1, mec="white", mew=1.5, zorder=4)


def key(fig, models, col, y):
    """the colour key below the subtitle, y in inches from the top: the crosses carry only a day, so the colour names the model"""
    from matplotlib.lines import Line2D
    hs = [Line2D([], [], color=col[m], marker="o", ms=7, lw=1.6, mec="white") for m in models]
    fig.legend(hs, models, loc="upper left", bbox_to_anchor=(0.36 / S.W_IN, 1 - y / S.H_IN), ncol=4, frameon=False, fontsize=10.5,
               handlelength=1.6, columnspacing=1.0, handletextpad=0.5, labelcolor=S.INK)


def draw(A, shown, col, title, lead, foot, out, ms=11, base=BASE, base_died=None, nudge=None, keyed=None):
    W_IN, H_IN, INK, MUTED, GRID = S.W_IN, S.H_IN, S.INK, S.MUTED, S.GRID
    fig = plt.figure(figsize=(W_IN, H_IN))
    S.logo(fig, 0.45, H_IN - 0.62, 0.17)
    fig.text(0.45 + 0.17 * 2 + 0.16, H_IN - 0.52, "Society Eval v0.1", transform=fig.dpi_scale_trans, fontsize=15, fontweight="bold",
             color=INK, va="center")
    fig.text(0.45 / W_IN, 1 - 0.88 / H_IN, title, fontsize=19.5, fontweight="bold", color=INK, va="top", linespacing=1.15)
    fig.text(0.45 / W_IN, 1 - 2.16 / H_IN, lead, fontsize=10.5, color=MUTED, va="top", linespacing=1.35)
    if keyed:
        key(fig, keyed, col, 2.68)
    ax = fig.add_axes((1.15 / W_IN, 1.25 / H_IN, (W_IN - 3.2) / W_IN, (H_IN - (4.95 if keyed else 4.55)) / H_IN))
    ax.axhline(0, color=col[base], lw=2.2, ls=(0, (5, 3)), zorder=2)
    for m in shown:                                    # lined up at each day: overlapping early is the point (Zach, 24 Dec)
        marks(ax, A[m], m, col[m], ms, nudge)
    if base_died:                                      # the baseline's own village died out (Zach, 24 Dec: "Add an x when a population dies out")
        ax.plot(base_died, 0, "x", color=col[base], ms=ms + 1, mew=2.6, zorder=4)
        ax.annotate(f"day {base_died}", (base_died, 0), xytext=(0, -15), textcoords="offset points", fontsize=10,
                    color=col[base], fontweight="bold", va="center", ha="center")
    ends = [(m, A[m][-1][1]) for m in shown if A[m][-1][0] == DAYS[-1] and A[m][-1][2] == "o"]
    lo = min(0, min(min(p[1] for p in A[m]) for m in shown)) - (25 if base_died else 0)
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
    print(out, {m: [(p[0], round(p[1]), p[2]) for p in A[m]] for m in A})


def windows_chart():
    """World 1, all eight models: average people alive in each 25-day stretch, so a village that dies falls to 0 (Zach, 24 Dec:
    "it doesn't quite show that they diverge fully?": the running total keeps every day already lived)"""
    import scattering_ceiling as SC
    A, _ = scattering(windows=True)
    col = dict(P.COL, **{m: SC.COL[m] for m in ("Sonnet 5", "Sonnet 4.5", "Haiku 4.5")})
    shown = list(T.ORDER) + ["Sonnet 5", "Sonnet 4.5", "Haiku 4.5"]
    W_IN, H_IN, INK, MUTED, GRID = S.W_IN, S.H_IN, S.INK, S.MUTED, S.GRID
    fig = plt.figure(figsize=(W_IN, H_IN))
    S.logo(fig, 0.45, H_IN - 0.62, 0.17)
    fig.text(0.45 + 0.17 * 2 + 0.16, H_IN - 0.52, "Society Eval v0.1", transform=fig.dpi_scale_trans, fontsize=15, fontweight="bold",
             color=INK, va="center")
    fig.text(0.45 / W_IN, 1 - 0.88 / H_IN, "World 1: person-days lived in each\n25-day stretch",
             fontsize=19.5, fontweight="bold", color=INK, va="top", linespacing=1.15)
    fig.text(0.45 / W_IN, 1 - 1.82 / H_IN, "AI models run a simulated village of 16 founders for 100 days. Each dot is\nthe person-days lived in that stretch: everyone alive, counted each day.", fontsize=10.5, color=MUTED, va="top", linespacing=1.35)
    key(fig, shown, col, 2.36)
    ax = fig.add_axes((1.0 / W_IN, 1.25 / H_IN, (W_IN - 2.85) / W_IN, (H_IN - 4.4) / H_IN))
    ax.axhline(400, color="#9a9a9a", lw=1, ls=(0, (3, 3)), zorder=1)
    ax.text(103.5, 405, "16 founders for 25 days", fontsize=9.5, color=MUTED, va="bottom", ha="right")
    for m in reversed(shown):
        marks(ax, A[m], m, col[m], 10, None)
    ends = [(m, A[m][-1][1]) for m in shown if A[m][-1][0] == DAYS[-1] and A[m][-1][2] == "o"]
    ax.set_ylim(-20, 540)
    lab = T.spread([v for _, v in ends], 560 * 0.058)
    for (m, v), ly in zip(ends, lab):
        ax.text(110.5, ly, f"{m}  {v:.0f}", va="center", ha="left", fontsize=11.5, color=INK,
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
    ax.set_ylabel("person-days lived in the stretch", fontsize=11, color=MUTED)
    fig.text(0.45 / W_IN, 0.3 / H_IN, "One run each. A cross is a village dying out, on the day shown, at the stretch it died in (person-days up to then).\n\u25c6 Sonnet 4.5 was stopped at day 50 (Anthropic retired the model before runs were extended to 100 days).",
             fontsize=8.6, color=MUTED, va="bottom", linespacing=1.4)
    fig.savefig(os.path.join(S.HERE, "social_diverge_window_scattering.png"), dpi=S.DPI)
    plt.close(fig)


def ceiling_shares(world1=False):
    """{model: [(day, % of the ceiling's median person-days, mark, died)]} at DAYS (Zach, 24 Dec: "a flipped version now where it is
    share of the optimal so they should all be moving down over time at different speeds"). Pooled: geometric mean of the 3 worlds as
    on the bar chart (day 100 is pooled_bar.share_logs()). World 1: all eight models, a cross at the day a village died out and
    nothing after."""
    import json
    CJ = json.load(open(os.path.join(S.HERE, "ceiling.json")))
    if world1:
        after, died = alive_after()
        C = CJ["the Scattering"]["pdays"]["median"]
        out = {}
        for m, a in after.items():
            out[m] = []
            for t in DAYS:
                if t > {"Sonnet 4.5": 50}.get(m, 100):
                    break
                d = died[m]
                if d and d <= t:
                    out[m].append((d, 100 * sum(a[:d]) / C[d - 1], "x", d))
                    break
                out[m].append((t, 100 * sum(a[:t]) / C[t - 1], "o", None))
        return out
    Sr, L100 = MB.series(), P.share_logs()
    out = {m: [] for m in P.MODELS}
    for t in DAYS:
        for m in P.MODELS:
            if t == 100:
                v = sum(L100[m].values()) / 3
            else:
                lw = [math.log(Sr[w][m][t - 1][1] / CJ[w]["pdays"]["median"][t - 1]) for w in ("Fallowmere", "the Scattering")]
                lw.append(sum(math.log(Sr[p][m][t - 1][1] / CJ[p]["pdays"]["median"][t - 1]) for p in ("Ashfolk", "Reedfolk")) / 2)
                v = sum(lw) / 3
            out[m].append((t, 100 * math.exp(v), "o", None))
    return out


def draw_share(A, shown, col, title, lead, foot, out, keyed=None, nudge=None, log=False):
    W_IN, H_IN, INK, MUTED, GRID = S.W_IN, S.H_IN, S.INK, S.MUTED, S.GRID
    fig = plt.figure(figsize=(W_IN, H_IN))
    S.logo(fig, 0.45, H_IN - 0.62, 0.17)
    fig.text(0.45 + 0.17 * 2 + 0.16, H_IN - 0.52, "Society Eval v0.1", transform=fig.dpi_scale_trans, fontsize=15, fontweight="bold",
             color=INK, va="center")
    fig.text(0.45 / W_IN, 1 - 0.88 / H_IN, title, fontsize=19.5, fontweight="bold", color=INK, va="top", linespacing=1.15)
    fig.text(0.45 / W_IN, 1 - 2.16 / H_IN, lead, fontsize=10.5, color=MUTED, va="top", linespacing=1.35)
    if keyed:
        key(fig, keyed, col, 2.86)
    ax = fig.add_axes((1.0 / W_IN, 1.25 / H_IN, (W_IN - 3.0) / W_IN, (H_IN - (5.15 if keyed else 4.75)) / H_IN))
    for m in shown:
        marks(ax, A[m], m, col[m], 10.5, nudge)
    ends = [(m, A[m][-1][1]) for m in shown if A[m][-1][0] == DAYS[-1] and A[m][-1][2] == "o"]
    top = max(p[1] for m in shown for p in A[m]) * 1.08
    if log:                                            # a ratio is a fixed distance (Zach, 24 Dec: "Try log")
        ax.set_yscale("log")
        lo = 5 if min(p[1] for m in shown for p in A[m]) < 10 else 10
        ax.set_ylim(lo, 100)
        lab = [10 ** v for v in T.spread([math.log10(v) for _, v in ends], math.log10(100 / lo) * 0.06)]
    else:
        ax.set_ylim(0, top)
        lab = T.spread([v for _, v in ends], top * 0.06)
    for (m, v), ly in zip(ends, lab):
        ax.text(110.5, ly, f"{m}  {v:.0f}%", va="center", ha="left", fontsize=12, color=INK, clip_on=False)
        ax.plot([104, 109.5], [v, ly], color=col[m], lw=1, clip_on=False)
    ax.set_xlim(19, 104)
    ax.set_xticks(DAYS, [f"day {t}" for t in DAYS])
    if log:
        ax.yaxis.set_major_locator(plt.FixedLocator([5, 10, 20, 40, 80]))
        ax.yaxis.set_minor_locator(plt.NullLocator())
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax.grid(axis="y", color=GRID, lw=0.6, zorder=0)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color("#9a9a9a")
    ax.tick_params(colors=MUTED, labelsize=11.5, length=0)
    ax.set_ylabel("share of maximum possible person-days" + (" (log scale)" if log else ""), fontsize=11, color=MUTED)
    fig.text(0.45 / W_IN, 0.3 / H_IN, foot, fontsize=8.6, color=MUTED, va="bottom", linespacing=1.4)
    fig.savefig(os.path.join(S.HERE, out), dpi=S.DPI)
    plt.close(fig)
    print(out, {m: [(p[0], round(p[1], 1), p[2]) for p in A[m]] for m in A})


def share_charts():
    import scattering_ceiling as SC
    lead = ("{who} for 100 days. Each dot is the person-days\nlived by that day as a percentage of the most possible: unrealistically "
            "perfect\npopulation growth with no deaths or challenges pairing couples.")
    draw_share(ceiling_shares(), list(T.ORDER), P.COL, "Share of maximum possible person-days\nlived so far, falling over time\n(geometric mean of 3 worlds)",
               lead.format(who="AI models run simulated villages"),
               "One run each per world. The maximum grows with the population it could have had, so every share falls over time;\n"
               "the best models fall slowest.", "social_share_time.png")
    col = dict(P.COL, **{m: SC.COL[m] for m in ("Sonnet 5", "Sonnet 4.5", "Haiku 4.5")})
    shown = list(T.ORDER) + ["Sonnet 5", "Sonnet 4.5", "Haiku 4.5"]
    draw_share(ceiling_shares(world1=True), shown, col, "World 1: share of maximum possible\nperson-days lived so far, falling\nover time",
               lead.format(who="AI models run a simulated village of 16 founders"),
               "One run each. A cross is the day a village died out. \u25c6 Sonnet 4.5 was stopped at day 50 (Anthropic retired the\nmodel "
               "before runs were extended to 100 days).", "social_share_time_scattering.png", keyed=shown,
               nudge={"Haiku 4.5": (-9, 0, "right")})


def share_charts_log():
    import scattering_ceiling as SC
    lead = ("{who} for 100 days. Each dot is the person-days\nlived by that day as a percentage of the most possible: unrealistically "
            "perfect\npopulation growth with no deaths or challenges pairing couples.")
    draw_share(ceiling_shares(), list(T.ORDER), P.COL, "Share of maximum possible person-days\nlived so far, falling over time\n(geometric mean of 3 worlds)",
               lead.format(who="AI models run simulated villages"),
               "One run each per world. Log scale: the same gap anywhere on the chart is the same ratio between two models.\n"
               "The maximum grows with the population it could have had, so every share falls over time.", "social_share_time_log.png", log=True)
    col = dict(P.COL, **{m: SC.COL[m] for m in ("Sonnet 5", "Sonnet 4.5", "Haiku 4.5")})
    shown = list(T.ORDER) + ["Sonnet 5", "Sonnet 4.5", "Haiku 4.5"]
    draw_share(ceiling_shares(world1=True), shown, col, "World 1: share of maximum possible\nperson-days lived so far, falling\nover time",
               lead.format(who="AI models run a simulated village of 16 founders"),
               "One run each. Log scale: the same gap anywhere is the same ratio. A cross is the day a village died out.\n\u25c6 Sonnet 4.5 was stopped at day 50 (Anthropic retired the model before runs were extended to 100 days).", "social_share_time_scattering_log.png", keyed=shown, log=True,
               nudge={"Haiku 4.5": (-9, 0, "right")})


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
    A, died = scattering(base=b)
    draw(A, shown, col, f"World 1: the models pull apart over\ntime: cumulative person-days lived\ncompared with {b}",
         "AI models run a simulated village of 16 founders for 100 days. Each dot is how\nmany more person-days a model's village had lived "
         f"by that day than {b}'s.",
         "One run each. A cross is the day a village died out. \u25c6 Sonnet 4.5 was stopped at day 50 (Anthropic retired the\nmodel before "
         f"runs were extended to 100 days). Part of the widening is {b} dying out on day 37, after which\nits person-days stop growing.",
         "social_diverge_scattering.png", ms=10, base=b, base_died=died[b], keyed=list(T.ORDER) + ["Sonnet 5", "Sonnet 4.5", "Haiku 4.5"])
    windows_chart()
    share_charts()
    share_charts_log()


if __name__ == "__main__":
    main()
