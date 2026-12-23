"""Wealdmarch runs 10 to 13: the 5.6-headed people's lead in person-days lived over the 5.5-headed people of the same run, as a
percentage of the 5.5-headed people's running total, day by day (Zach, 23 Dec: "What if you chart just the percentage difference in
person days lived over time"). One line a run: Opus pairs green, Sonnet pairs brown; runs 10 and 11 solid, their swaps 12 and 13
dashed. Above zero, the 5.6-headed people has lived more person-days so far. Reads wealdmarch_runs/<run>.csv through
weald56_paused.read (run weald56_paused.py first to bring the CSVs up to date).

Also each head model's people against the same people under Sonnet 5.5 heads (run 13's Ashfolk, run 11's Reedfolk), with the
all-Haiku run 6, as a percentage of the Sonnet 5.5-headed people's running total (Zach, 23 Dec: "Make them all the person days above
sonnet 5.5 over time"). Only a people against the same people: the two peoples' lands differ.

    python3 docs/review/40_bicultural/weald56_pdays_gap.py      (writes weald56_pdays_gap.png and weald56_pdays_vs_sonnet55.png)
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import weald56_paused as W  # noqa: E402

COL = {"Opus": "#0d6e4c", "Sonnet": "#8a2f0c"}
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"


def main():
    fig, ax = plt.subplots(figsize=(10, 5.2))
    last = 0
    for run, (short, ls, heads) in W.RUNS.items():
        d = W.read(run)
        new = next(p for p in heads if "5.6" in heads[p])
        old = next(p for p in heads if p != new)
        family = heads[new].split()[0]
        xs = [x for x in sorted(d[new]) if x in d[old] and x >= 7]
        ys = [100 * (d[new][x]["pdays"] - d[old][x]["pdays"]) / d[old][x]["pdays"] for x in xs]
        last = max(last, xs[-1])
        label = f"{short}: {family} 5.6 heads ({new}) against {family} 5.5 heads ({old})"
        ax.plot(xs, ys, color=COL[family], lw=2.4, ls=ls, label=label)
        ax.plot(xs[-1], ys[-1], "o", color=COL[family], ms=4.5)
        ax.annotate(f"{ys[-1]:+.0f}%", (xs[-1], ys[-1]), xytext=(5, 0), textcoords="offset points", va="center", fontsize=9, color=INK)
        print(f"{short} {family}: {ys[-1]:+.1f}% at day {xs[-1]}  ({d[new][xs[-1]]['pdays']:.0f} against {d[old][xs[-1]]['pdays']:.0f})")
    ax.axhline(0, color=MUTED, lw=1)
    ax.set_xlim(0, last + 5)
    ax.set_xlabel("day", fontsize=9, color=MUTED)
    ax.set_ylabel("5.6 lead over 5.5 in person-days, %", fontsize=9, color=MUTED)
    ax.grid(color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=8.5)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    ax.set_title(f"Wealdmarch runs 10 to 13: person-days lived, 5.6-headed people against 5.5-headed, running (days 7 to {last})",
                 loc="left", fontsize=11, color=INK)
    fig.tight_layout()
    out = os.path.join(HERE, "weald56_pdays_gap.png")
    fig.savefig(out, dpi=150)
    print(out)


HEADCOL = {"Opus 5.6": "#0d6e4c", "Sonnet 5.6": "#8a2f0c", "Opus 5.5": "#1baf7a", "all Haiku 5.5": "#3a6fb0"}


def vs_sonnet55():
    data = {run: W.read(run) for run in list(W.RUNS) + [W.REF]}
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.6), sharey=True)
    last = 0
    for ax, p in zip(axes, ("Ashfolk", "Reedfolk")):
        brun = next(r for r, (_, _, h) in W.RUNS.items() if h[p] == "Sonnet 5.5")
        base = data[brun][p]
        lines = {h[p]: (r, ls) for r, (_, ls, h) in W.RUNS.items() if h[p] != "Sonnet 5.5"}
        lines["all Haiku 5.5"] = (W.REF, ":")
        for name in HEADCOL:
            run, ls = lines[name]
            mine = data[run][p]
            xs = [x for x in sorted(mine) if x in base and x >= 3]
            if run == W.REF:
                xs = [x for x in xs if x <= max(max(data[r][p]) for r in W.RUNS)]
            ys = [100 * (mine[x]["pdays"] - base[x]["pdays"]) / base[x]["pdays"] for x in xs]
            last = max(last, xs[-1])
            label = f"{name} heads ({W.RUNS[run][0]})" if run != W.REF else "all Haiku 5.5 (run 6)"
            ax.plot(xs, ys, color=HEADCOL[name], lw=2.4 if run != W.REF else 1.8, ls="-" if run != W.REF else ":", label=label)
            ax.plot(xs[-1], ys[-1], "o", color=HEADCOL[name], ms=4.5)
            ax.annotate(f"{ys[-1]:+.0f}%", (xs[-1], ys[-1]), xytext=(5, 0), textcoords="offset points", va="center", fontsize=9,
                        color=INK)
            print(f"{p} {label}: {ys[-1]:+.1f}% at day {xs[-1]}")
        ax.axhline(0, color="#eb6834", lw=1.6, label=f"Sonnet 5.5 heads ({W.RUNS[brun][0]}, the zero line)")
        ax.set_title(p, loc="left", fontsize=10.5, color=INK)
        ax.set_xlabel("day", fontsize=9, color=MUTED)
        ax.grid(color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        for s_ in ("top", "right"):
            ax.spines[s_].set_visible(False)
        ax.tick_params(colors=MUTED, labelsize=8.5)
        ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    for ax in axes:
        ax.set_xlim(0, last + 6)
    axes[0].set_ylabel("person-days above the Sonnet 5.5-headed people, %", fontsize=9, color=MUTED)
    fig.suptitle(f"Wealdmarch runs 10 to 13 so far: each people's person-days above the same people under Sonnet 5.5 heads, running "
                 f"(everyone but the heads Haiku 5.5)", x=0.01, ha="left", fontsize=11, color=INK)
    fig.tight_layout()
    out = os.path.join(HERE, "weald56_pdays_vs_sonnet55.png")
    fig.savefig(out, dpi=150)
    print(out)


if __name__ == "__main__":
    main()
    vs_sonnet55()
