"""The monoculture runs to day 99 (ext100.json): each 5.6 model's lead in person-days lived over the 5.5 model of its family, as a
percentage of the 5.5 run's running total, day by day; Fallowmere and the Scattering side by side (Zach, 23 Dec, after the same chart
for Wealdmarch runs 10 to 13: "And for mono runs as well"). A run that died out adds no person-days after its last day.

Also each model's person-days above Sonnet 5.5's, as a percentage of Sonnet 5.5's running total (Zach, 23 Dec: "Make them all the
person days above sonnet 5.5 over time").

    python3 docs/review/39_monoculture/pdays_gap_56.py      (writes pdays_gap_56.png and pdays_vs_sonnet55.png)
"""
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
COL = {"Opus": "#0d6e4c", "Sonnet": "#8a2f0c"}
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
WORLDS = {"Fallowmere": "m1b", "the Scattering": "m5"}
END = 98


def pdays(e):
    alive = dict(zip(e["day"], e["alive"]))
    out, tot = [], 0
    for d in range(END + 1):
        tot += alive.get(d, 0)
        out.append(tot)
    return out


def main():
    E = json.load(open(os.path.join(HERE, "ext100.json")))
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.2), sharey=True)
    for ax, (world, pre) in zip(axes, WORLDS.items()):
        for fam in ("Opus", "Sonnet"):
            new, old = pdays(E[f"{pre}_{fam.lower()}56"]), pdays(E[f"{pre}_{fam.lower()}55"])
            xs = list(range(3, END + 1))
            ys = [100 * (new[x] - old[x]) / old[x] for x in xs]
            ax.plot(xs, ys, color=COL[fam], lw=2.4, label=f"{fam} 5.6 against {fam} 5.5")
            ax.plot(xs[-1], ys[-1], "o", color=COL[fam], ms=4.5)
            ax.annotate(f"{ys[-1]:+.0f}%", (xs[-1], ys[-1]), xytext=(5, 0), textcoords="offset points", va="center", fontsize=9,
                        color=INK)
            print(f"{world} {fam}: {ys[-1]:+.1f}% at day {END} ({new[END]} against {old[END]}); peak {max(ys):+.1f}% at day "
                  f"{xs[ys.index(max(ys))]}")
        ax.axhline(0, color=MUTED, lw=1)
        ax.set_xlim(0, END + 9)
        ax.set_title(world, loc="left", fontsize=10.5, color=INK)
        ax.set_xlabel("day", fontsize=9, color=MUTED)
        ax.grid(color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=MUTED, labelsize=8.5)
        ax.legend(frameon=False, fontsize=9, loc="upper left")
    axes[0].set_ylabel("5.6 lead over 5.5 in person-days, %", fontsize=9, color=MUTED)
    fig.suptitle("Monoculture runs, all one model, to day 98: person-days lived, 5.6 against 5.5 of the same family, running",
                 x=0.01, ha="left", fontsize=11.5, color=INK)
    fig.tight_layout()
    out = os.path.join(HERE, "pdays_gap_56.png")
    fig.savefig(out, dpi=150)
    print(out)


MODELS = {"Opus 5.6": ("opus56", "#0d6e4c"), "Sonnet 5.6": ("sonnet56", "#8a2f0c"), "Opus 5.5": ("opus55", "#1baf7a"),
          "Haiku 5.5": ("haiku55", "#3a6fb0")}


def vs_sonnet55():
    E = json.load(open(os.path.join(HERE, "ext100.json")))
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.6), sharey=True)
    for ax, (world, pre) in zip(axes, WORLDS.items()):
        base = pdays(E[f"{pre}_sonnet55"])
        xs = list(range(3, END + 1))
        for name, (key, col) in MODELS.items():
            e = E[f"{pre}_{key}"]
            mine = pdays(e)
            ys = [100 * (mine[x] - base[x]) / base[x] for x in xs]
            out = f" (died out day {e['day'][-1]})" if e.get("died_out") or (e["alive"][-1] == 0) else ""
            ax.plot(xs, ys, color=col, lw=2.4, label=name + out)
            ax.plot(xs[-1], ys[-1], "o", color=col, ms=4.5)
            ax.annotate(f"{ys[-1]:+.0f}%", (xs[-1], ys[-1]), xytext=(5, 0), textcoords="offset points", va="center", fontsize=9,
                        color=INK)
            print(f"{world} {name}: {ys[-1]:+.1f}% at day {END} ({mine[END]} against Sonnet 5.5 {base[END]})")
        e = E[f"{pre}_sonnet55"]
        died = f", died out day {e['day'][-1]}" if e["alive"][-1] == 0 else ""
        ax.axhline(0, color="#eb6834", lw=1.6, label=f"Sonnet 5.5 (the zero line{died})")
        ax.set_xlim(0, END + 9)
        ax.set_title(world, loc="left", fontsize=10.5, color=INK)
        ax.set_xlabel("day", fontsize=9, color=MUTED)
        ax.grid(color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=MUTED, labelsize=8.5)
        ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    axes[0].set_ylabel("person-days above Sonnet 5.5, % of Sonnet 5.5's", fontsize=9, color=MUTED)
    fig.suptitle("Monoculture runs, all one model, to day 98: person-days lived above Sonnet 5.5, running",
                 x=0.01, ha="left", fontsize=11.5, color=INK)
    fig.tight_layout()
    out = os.path.join(HERE, "pdays_vs_sonnet55.png")
    fig.savefig(out, dpi=150)
    print(out)


if __name__ == "__main__":
    main()
    vs_sonnet55()
