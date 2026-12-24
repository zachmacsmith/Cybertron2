"""Person-days and what they cost, side by side (Zach, 24 Dec: "a version of the main bar chart (both for world 1 and the pooled) which
has both the person days lived and costs. Maybe cost should be average cost per person day lived to remove the confound of there just
being more people?"). Cost: each run's calls (Hugging Face runs/<run>/views/calls.parquet, cost_usd: the API-equivalent price
Claude Code reports per call) over the person-days that run lived (scattering_ceiling.runs). Wealdmarch is left out of the cost:
each of its runs mixes two models' heads with Haiku 5.5 households, so a run's cost is not one model's."""
import json, math, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import pandas as pd
import pooled_bar as P
import scattering_ceiling as SC
import social_pooled as S

HF = os.environ.get("C2_HF", "/tmp/claude-0/s/877522414548/scratchpad/hf/runs")
KEY = {"Opus 5.6": "opus56", "Sonnet 5.6": "sonnet56", "Opus 5.5": "opus55", "Sonnet 5.5": "sonnet55", "Haiku 5.5": "haiku55",
       "Sonnet 5": "sonnet5", "Sonnet 4.5": "sonnet45", "Haiku 4.5": "haiku45"}


def cents(prefix):
    """{model: cents per person-day lived} for one world"""
    out = {}
    for m, pd_, _, _ in SC.runs(prefix):
        c = pd.read_parquet(os.path.join(HF, f"{prefix}_{KEY[m]}", "views", "calls.parquet")).cost_usd.sum()
        out[m] = 100 * c / pd_
    return out


def frame(title, lead):
    fig = plt.figure(figsize=(S.W_IN, S.H_IN))
    S.logo(fig, 0.45, S.H_IN - 0.62, 0.17)
    fig.text(0.45 + 0.17 * 2 + 0.16, S.H_IN - 0.52, "Society Eval v0.1", transform=fig.dpi_scale_trans, fontsize=15, fontweight="bold",
             color=S.INK, va="center")
    fig.text(0.45 / S.W_IN, 1 - 0.88 / S.H_IN, title, fontsize=19.5, fontweight="bold", color=S.INK, va="top", linespacing=1.15)
    fig.text(0.45 / S.W_IN, 1 - 1.72 / S.H_IN, lead, fontsize=10.5, color=S.MUTED, va="top", linespacing=1.35)
    return fig


def panels(fig, rows, col, ph, top_share, top_cost, dots=None):
    """rows: [(model, share %, cents)] best first; two bar panels sharing the rows"""
    W, H = S.W_IN, S.H_IN
    a = fig.add_axes((1.45 / W, 1.25 / H, 2.55 / W, ph / H))
    b = fig.add_axes((4.45 / W, 1.25 / H, 2.3 / W, ph / H), sharey=a)
    for i, (m, v, c) in enumerate(rows):
        a.barh(-i, v, height=0.56, color=col[m], zorder=2)
        a.text(v + top_share / 60, -i, f"{v:.0f}%", va="center", ha="left", fontsize=13, color=S.INK)
        b.barh(-i, c, height=0.56, color=col[m], zorder=2)
        b.text(c + top_cost / 60, -i, f"{c:.1f}\u00a2" if c >= 1 else f"{c:.2f}\u00a2", va="center", ha="left", fontsize=13,
               color=S.INK)
        if dots:
            P.dots(a, dots[0][m], -i, top_share / 40, col[m])
            P.dots(b, dots[1][m], -i, top_cost / 40, col[m])
    a.set_yticks([-i for i in range(len(rows))], [r[0] for r in rows], fontsize=13)
    a.set_ylim(-len(rows) + 0.5, 0.75)
    for ax, top, lab, fmt in ((a, top_share, "share of maximum possible\nperson-days (higher is better)", "{:.0f}%"),
                              (b, top_cost, "cost per person-day lived\n(US cents, lower is cheaper)", "{:.0f}\u00a2")):
        ax.set_xlim(0, top * 1.22)
        ticks = [t for t in range(0, int(top) + 1, 10 if top > 25 else 5)]
        ax.set_xticks(ticks, [fmt.format(t) for t in ticks])
        ax.grid(axis="x", color=S.GRID, lw=0.6, zorder=0)
        for s_ in ("top", "right", "left"):
            ax.spines[s_].set_visible(False)
        ax.tick_params(colors=S.MUTED, labelsize=10.5)
        ax.tick_params(axis="y", colors=S.INK, length=0)
        ax.set_title(lab, fontsize=10.5, color=S.MUTED, loc="left", pad=10)
    b.tick_params(axis="y", labelleft=False)
    return a, b


def pooled():
    L = P.share_logs()
    c1, c3 = cents("m5"), cents("m1b")
    rows = []
    for m in P.MODELS:
        rows.append((m, 100 * math.exp(sum(L[m].values()) / 3), math.exp((math.log(c1[m]) + math.log(c3[m])) / 2)))
    rows.sort(key=lambda r: -r[1])
    fig = frame("Person-days lived after 100 days,\nand what each one cost",
                "AI models run simulated villages for 100 days. Left: person-days lived as a share\nof the most possible (geometric "
                "mean of 3 worlds). Right: the model's API cost\nfor each person-day its villages lived (geometric mean of worlds 1 and 3).")
    dots = ({m: {w: 100 * math.exp(x) for w, x in L[m].items()} for m in P.MODELS},
            {m: {"the Scattering": c1[m], "Fallowmere": c3[m]} for m in P.MODELS})
    a, b = panels(fig, rows, P.COL, S.H_IN - 4.8, 40, 30, dots)
    fig.legend(handles=[Line2D([], [], marker=P.MK[w], ls="", color="#bbbbbb", mec=S.INK, label=lab) for w, lab in S.WORLD_NAMES],
               fontsize=9.5, frameon=False, loc="upper left", bbox_to_anchor=(0.45 / S.W_IN, 1 - 2.5 / S.H_IN), ncol=3,
               handletextpad=0.3, columnspacing=1.2)
    fig.text(0.45 / S.W_IN, 0.3 / S.H_IN, "One run each per world. Cost: the API price of all the model's calls in a run, over the person-days it "
             "lived.\nWorld 2 is left out of the cost (its runs mix two models' heads with Haiku 5.5 households). * World 2 is "
             "bicultural\n(two peoples of 32), and the model being tested plays only the household heads.", fontsize=8.5,
             color=S.MUTED, linespacing=1.35)
    fig.savefig(os.path.join(S.HERE, "social_cost_pooled.png"), dpi=S.DPI)
    print([(m, round(v, 1), round(c, 2)) for m, v, c in rows])


def scattering():
    C = json.load(open(os.path.join(S.HERE, "ceiling.json")))["the Scattering"]["pdays"]["median"][SC.H]
    c1 = cents("m5")
    rows = sorted(((m, 100 * pd_ / C, c1[m]) for m, pd_, _, _ in SC.runs("m5")), key=lambda r: -r[1])
    fig = frame("World 1: person-days lived after\n100 days, and what each one cost",
                "AI models run a simulated village of 16 founders for 100 days. Left: person-days\nlived as a share of the most "
                "possible. Right: the model's API cost for each\nperson-day its village lived.")
    import social_diverge as D
    col = dict(P.COL, **{m: SC.COL[m] for m in ("Sonnet 5", "Sonnet 4.5", "Haiku 4.5")})
    rows = [(m + ("\u2020" if m == "Sonnet 4.5" else ""), v, c) for m, v, c in rows]
    col["Sonnet 4.5\u2020"] = col["Sonnet 4.5"]
    panels(fig, rows, col, S.H_IN - 4.45, 40, 30)
    fig.text(0.45 / S.W_IN, 0.3 / S.H_IN, "One run each. Cost is the API price of every call the model made in the run, over the "
             "person-days that run\nlived; a village that died out stops costing too. \u2020 Sonnet 4.5 was stopped at day 50 (Anthropic "
             "retired the model\nbefore runs were extended to 100 days): its share and cost are for its 50 days.", fontsize=8.5,
             color=S.MUTED, linespacing=1.35)
    fig.savefig(os.path.join(S.HERE, "social_cost_scattering.png"), dpi=S.DPI)
    print([(m, round(v, 1), round(c, 2)) for m, v, c in rows])


def scatter(rows, col, title, lead, foot, out, top, nudge=None):
    """one dot per model: cost per person-day across (log: Haiku 5.5 to Opus 5.6 is 50 times), share of the maximum up (Zach, 24 Dec:
    "Surely this is two axes and so should be dots or soemthing?")"""
    W, H = S.W_IN, S.H_IN
    fig = frame(title, lead)
    ax = fig.add_axes((1.05 / W, 1.6 / H, (W - 1.55) / W, (H - 4.25) / H))
    for m, v, c in rows:
        ax.plot(c, v, "o", color=col[m], ms=15, mec="white", mew=1.8, zorder=3)
        dx, dy, ha = (nudge or {}).get(m, (12, 0, "left"))
        ax.annotate(f"{m}", (c, v), xytext=(dx, dy), textcoords="offset points", fontsize=12.5, color=S.INK, va="center", ha=ha,
                    zorder=4)
    ax.set_xscale("log")
    ax.set_xlim(0.3, 60)
    ax.set_xticks([0.5, 1, 2, 5, 10, 20, 50], ["0.5\u00a2", "1\u00a2", "2\u00a2", "5\u00a2", "10\u00a2", "20\u00a2", "50\u00a2"])
    ax.xaxis.set_minor_locator(plt.NullLocator())
    ax.set_ylim(0, top)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax.grid(color=S.GRID, lw=0.6, zorder=0)
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    for s_ in ("left", "bottom"):
        ax.spines[s_].set_color("#9a9a9a")
    ax.tick_params(colors=S.MUTED, labelsize=11, length=0)
    ax.set_xlabel("cost per person-day lived (US cents, log scale)", fontsize=11, color=S.MUTED)
    ax.set_ylabel("share of maximum possible person-days", fontsize=11, color=S.MUTED)
    ax.text(0.98, 0.97, "lives more \u2191\ncosts less \u2190", transform=ax.transAxes, ha="right", va="top", fontsize=10,
            color=S.MUTED, linespacing=1.4)
    fig.text(0.45 / W, 0.3 / H, foot, fontsize=8.5, color=S.MUTED, linespacing=1.35)
    fig.savefig(os.path.join(S.HERE, out), dpi=S.DPI)
    plt.close(fig)


def scatters():
    L = P.share_logs()
    c1, c3 = cents("m5"), cents("m1b")
    rows = [(m, 100 * math.exp(sum(L[m].values()) / 3), math.exp((math.log(c1[m]) + math.log(c3[m])) / 2)) for m in P.MODELS]
    scatter(rows, P.COL, "Person-days lived after 100 days\nagainst what each one cost",
            "AI models run simulated villages for 100 days. Up: person-days lived as a share\nof the most possible (geometric mean "
            "of 3 worlds). Across: the model's API cost\nfor each person-day its villages lived (geometric mean of worlds 1 and 3).",
            "One run each per world. Cost: the API price of all the model's calls in a run, over the person-days it lived. World 2\n"
            "is left out of the cost: its runs mix two models' household heads with Haiku 5.5 households, so a run's cost\nis not "
            "one model's.", "social_cost_scatter.png", 35,
            nudge={"Sonnet 5.6": (-12, 0, "right"), "Opus 5.5": (12, 0, "left")})
    C = json.load(open(os.path.join(S.HERE, "ceiling.json")))["the Scattering"]["pdays"]["median"][SC.H]
    col = dict(P.COL, **{m: SC.COL[m] for m in ("Sonnet 5", "Sonnet 4.5", "Haiku 4.5")})
    rows = [(m + ("\u2020" if m == "Sonnet 4.5" else ""), 100 * pd_ / C, c1[m]) for m, pd_, _, _ in SC.runs("m5")]
    col["Sonnet 4.5\u2020"] = col["Sonnet 4.5"]
    scatter(rows, col, "World 1: person-days lived after 100\ndays against what each one cost",
            "AI models run a simulated village of 16 founders for 100 days. Up: person-days\nlived as a share of the most possible. "
            "Across: the model's API cost for each\nperson-day its village lived.",
            "One run each. Cost: the API price of all the model's calls in the run, over the person-days it lived; a village that\n"
            "died out stops costing too. \u2020 Sonnet 4.5 was stopped at day 50 (Anthropic retired the model before runs were\n"
            "extended to 100 days): its share and cost are for its 50 days.", "social_cost_scatter_scattering.png", 30,
            nudge={"Sonnet 5": (12, 6, "left"), "Sonnet 4.5\u2020": (12, -6, "left"), "Sonnet 5.6": (-12, 0, "right")})


if __name__ == "__main__":
    pooled()
    scattering()
    scatters()
