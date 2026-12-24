"""World 1: the runs in progress (Opus 5; the Opus 5.6 repeat on seed 2312) against the original Opus 5.6 and 5.5 runs, day by day
(Zach, 24 Dec: "chart them against the original opus 5.6 and 5.5 runs"). Alive after each night: the run log's 'day N:' line is
printed after day N's night (run.py), the same indexing as ext100.json's alive list. Share as on the share charts: person-days so far
over the ceiling's median at that day."""
import json, os, re, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import social_pooled as S
import social_diverge as D

LIVE = "/home/user/mono1"


def log_alive(run):
    a = []
    for line in open(os.path.join(LIVE, run + ".log")):
        m = re.match(r"day (\d+): alive (\d+),.*cost \$([0-9.]+)", line)
        if m and int(m.group(1)) == len(a) + 1:
            a.append(int(m.group(2)))
            cost = float(m.group(3))
    return a, cost


def main():
    after, _ = D.alive_after()
    C = json.load(open(os.path.join(S.HERE, "ceiling.json")))["the Scattering"]["pdays"]["median"]
    o5, c5 = log_alive("m5_opus5")
    r56, c56 = log_alive("m5_opus56_s2312")
    runs = [("Opus 5.6 (original)", after["Opus 5.6"], "#0d6e4c", "-"),
            ("Opus 5.6 (repeat, in progress)", r56, "#0d6e4c", (0, (4, 2))),
            ("Opus 5.5 (original)", after["Opus 5.5"], "#1baf7a", "-"),
            ("Opus 5 (in progress)", o5, "#7a3e9d", "-")]
    W, H = S.W_IN, S.H_IN
    fig = plt.figure(figsize=(W, H))
    S.logo(fig, 0.45, H - 0.62, 0.17)
    fig.text(0.45 + 0.17 * 2 + 0.16, H - 0.52, "Society Eval v0.1", transform=fig.dpi_scale_trans, fontsize=15, fontweight="bold",
             color=S.INK, va="center")
    fig.text(0.45 / W, 1 - 0.88 / H, "World 1: Opus 5 and an Opus 5.6\nrepeat so far, against the original runs", fontsize=19.5,
             fontweight="bold", color=S.INK, va="top", linespacing=1.15)
    fig.text(0.45 / W, 1 - 1.72 / H, f"A simulated village of 16 founders, every person run by one model. Opus 5 is at\nday {len(o5)} and the "
             f"Opus 5.6 repeat (same world, another seed) at day {len(r56)}; both are still running.", fontsize=10.5, color=S.MUTED,
             va="top", linespacing=1.35)
    axes = [fig.add_axes((1.2 / W, y / H, (W - 1.6) / W, h / H)) for y, h in ((3.6, 2.2), (1.15, 1.95))]
    for name, a, c, ls in runs:
        x = list(range(1, len(a) + 1))
        axes[0].plot(x, a, color=c, ls=ls, lw=2)
        pd = [100 * sum(a[:t]) / C[t - 1] for t in x]
        axes[1].plot(x, pd, color=c, ls=ls, lw=2)
        live = "progress" in name
        for ax, v in ((axes[0], a[-1]), (axes[1], pd[-1])):
            ax.plot(x[-1], v, "o", color=c, ms=7, mec="white", mew=1.3, zorder=4)
    for ax, lab in zip(axes, ("people alive", "share of maximum possible\nperson-days lived so far")):
        ax.set_xlim(0, 102)
        ax.set_ylabel(lab, fontsize=10.5, color=S.MUTED)
        ax.grid(axis="y", color=S.GRID, lw=0.6, zorder=0)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        for sp in ("left", "bottom"):
            ax.spines[sp].set_color("#9a9a9a")
        ax.tick_params(colors=S.MUTED, labelsize=10.5, length=0)
        ax.set_xticks([1, 25, 50, 75, 100], ["day 1", "25", "50", "75", "100"])
    axes[0].set_ylim(0, None)
    axes[1].set_ylim(0, 100)
    axes[1].yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    from matplotlib.lines import Line2D
    h = [Line2D([], [], color=c, ls=ls, lw=2) for _, _, c, ls in runs]
    fig.legend(h, [r[0] for r in runs], loc="upper left", bbox_to_anchor=(0.45 / W, 1 - 2.42 / H), ncol=2, frameon=False,
               fontsize=10.5, handlelength=2.6, columnspacing=1.6)
    fig.text(0.45 / W, 0.3 / H, f"One run each. A dot is the last day so far: the originals ran to day 100.\nCost so far: Opus 5 \\${c5:.0f}, "
             f"the Opus 5.6 repeat \\${c56:.0f}.", fontsize=8.6, color=S.MUTED, va="bottom", linespacing=1.4)
    fig.savefig(os.path.join(S.HERE, "social_opus_live.png"), dpi=S.DPI)
    for name, a, _, _ in runs:
        print(name, len(a), a[-1], round(100 * sum(a) / C[len(a) - 1], 1), "| at day 36:", a[35] if len(a) > 35 else None,
              round(100 * sum(a[:36]) / C[35], 1))


main()
