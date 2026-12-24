"""What charting growth rates looks like (Zach, 24 Dec: "What would charting growth rates look like?"), World 1 (the Scattering), the
five 5.5 and 5.6 models. Left: people alive at each dawn on a log scale, so a line's slope is its growth rate; the ceiling's median
(ceiling.py, its 10-90% band shaded). Right: the growth rate over the last 20 days, ln(N_t / N_t-20) / 20, in % a day, against the
ceiling's. A village that died out ends at its last living dawn (a grave marker). Alive at dawn t: the founders at t = 0, then
ext100.json's alive (after night t-1), with night 99 from ext100_day99.json for dawn 100. Writes growth_rates.png.
"""
import json
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from pooled_bar import COL, GRID, INK, MUTED  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
KEYS = {"Opus 5.6": "opus56", "Sonnet 5.6": "sonnet56", "Opus 5.5": "opus55", "Sonnet 5.5": "sonnet55", "Haiku 5.5": "haiku55"}
WIN = 20


def series(prefix="m5"):
    E, X = (json.load(open(os.path.join(HERE, f))) for f in ("ext100.json", "ext100_day99.json"))
    out = {}
    for m, k in KEYS.items():
        e = E[f"{prefix}_{k}"]
        n = [16 if prefix == "m5" else 12] + e["alive"]
        if "died_out" not in e:
            n.append(X[f"{prefix}_{k}"]["alive99"])
        while n and n[-1] == 0:
            n.pop()
        out[m] = n
    return out


def rate(n, w=WIN):
    return [(t, 100 * math.log(n[t] / n[t - w]) / w) for t in range(w, len(n)) if n[t] > 0 and n[t - w] > 0]


def main():
    C = json.load(open(os.path.join(HERE, "ceiling.json")))["the Scattering"]["alive"]
    S = series()
    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 5.6))
    t = range(len(C["median"]))
    for ax in (a, b):
        ax.grid(color=GRID, lw=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=MUTED, labelsize=10)
        ax.set_xlim(0, 100)
        ax.set_xlabel("day", color=MUTED, fontsize=10.5)
    a.fill_between(t, C["lo"], C["hi"], color="#bbbbbb", alpha=0.35, lw=0)
    a.plot(t, C["median"], color="#777777", lw=2, ls="--", label="ceiling (median)")
    for m, n in S.items():
        a.plot(range(len(n)), n, color=COL[m], lw=2.2, label=m)
        if len(n) < 101:
            a.plot(len(n) - 1, n[-1], marker="v", color=COL[m], ms=8)
    a.set_yscale("log")
    a.set_yticks([1, 2, 4, 8, 16, 32, 64, 128], ["1", "2", "4", "8", "16", "32", "64", "128"])
    a.set_ylim(0.8, 200)
    a.set_title("People alive (log scale: slope = growth rate)", loc="left", fontsize=12.5, color=INK)
    cr = rate(C["median"])
    b.plot(*zip(*cr), color="#777777", lw=2, ls="--")
    b.axhline(0, color=INK, lw=0.8)
    for m, n in S.items():
        r = rate(n)
        if r:
            b.plot(*zip(*r), color=COL[m], lw=2.2)
    b.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:+.0f}%"))
    b.set_title(f"Growth rate over the last {WIN} days (% a day)", loc="left", fontsize=12.5, color=INK)
    h, l = a.get_legend_handles_labels()
    b.legend(h, l, frameon=False, fontsize=10, loc="lower left")
    fig.suptitle("World 1 (the Scattering): population growth against the ceiling, one run each", x=0.01, ha="left",
                 fontsize=15, fontweight="bold", color=INK)
    fig.text(0.01, 0.01, "Triangle: the last dawn with anyone alive. The growth rate is undefined once a village dies out, and with "
             "1 to 5 people a single death moves it by several points.", fontsize=9, color=MUTED)
    fig.subplots_adjust(left=0.05, right=0.98, top=0.86, bottom=0.14, wspace=0.18)
    out = os.path.join(HERE, "growth_rates.png")
    fig.savefig(out, dpi=150)
    for m, n in S.items():
        print(m, "alive by 25 days:", n[::25], "overall rate %/day:",
              round(100 * math.log(n[-1] / n[0]) / (len(n) - 1), 2) if len(n) == 101 else "died out")
    print("ceiling", C["median"][::25], round(100 * math.log(C["median"][-1] / 16) / 99, 2))
    print(out)


if __name__ == "__main__":
    main()
