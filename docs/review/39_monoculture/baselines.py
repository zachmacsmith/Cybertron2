"""Which run to measure person-days against (Zach, 23 Dec: "Is sonnet 5.5 the best baseline? Compare the different baselines. Chart
all of them as baselines Maybe opus 5.5 is better? Which have the [what] distortions").

One row a baseline, one column a world or people: Fallowmere and the Scattering (the monoculture runs to day 98, ext100.json) and
the Ashfolk and Reedfolk of Wealdmarch runs 10 to 13 (heads only; days to the last day every run has reached). Each line is a run's
running person-days above the baseline's, as a percentage of the baseline's. Baselines: Haiku 5.5 (Wealdmarch: the all-Haiku run
6), Sonnet 5.5, Opus 5.5, Opus 5.6, and the field: the mean of every run in the panel, day by day.

Prints, for each baseline and panel, the three distortions a baseline can bring:
- freeze: the day the baseline died out (after it, every line is just that run's own person-days over a fixed number);
- scale: the baseline's person-days at the end against the field mean (a small baseline inflates every percentage);
- shared shape: the mean correlation between the lines' day-to-day changes (a baseline's own ups and downs move every line together;
  near 1, the lines mostly show the baseline, not the runs).

    python3 docs/review/39_monoculture/baselines.py      (writes baselines.png)
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "40_bicultural"))
import weald56_paused as W  # noqa: E402

COL = {"Opus 5.6": "#0d6e4c", "Sonnet 5.6": "#8a2f0c", "Opus 5.5": "#1baf7a", "Sonnet 5.5": "#eb6834", "Haiku 5.5": "#3a6fb0"}
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
BASES = ("Haiku 5.5", "Sonnet 5.5", "Opus 5.5", "Opus 5.6", "field")
END = 98


def running(alive, days):
    out, tot = [], 0
    for d in days:
        tot += alive.get(d, 0)
        out.append(tot)
    return np.array(out, dtype=float)


def panels():
    """{panel: (days, {model: (running person-days, alive by day)})}"""
    E = json.load(open(os.path.join(HERE, "ext100.json")))
    keys = {"Opus 5.6": "opus56", "Sonnet 5.6": "sonnet56", "Opus 5.5": "opus55", "Sonnet 5.5": "sonnet55", "Haiku 5.5": "haiku55"}
    out = {}
    days = list(range(END + 1))
    for world, pre in (("Fallowmere", "m1b"), ("the Scattering", "m5")):
        out[world] = (days, {}, "monoculture")
        for m, k in keys.items():
            alive = dict(zip(E[f"{pre}_{k}"]["day"], E[f"{pre}_{k}"]["alive"]))
            out[world][1][m] = (running(alive, days), alive)
    data = {run: W.read(run) for run in list(W.RUNS) + [W.REF]}
    upto = min(max(data[r][p]) for r in W.RUNS for p in ("Ashfolk", "Reedfolk"))
    days = list(range(upto + 1))
    for p in ("Ashfolk", "Reedfolk"):
        out[f"Wealdmarch {p}"] = (days, {}, "heads")
        for run, (_, _, heads) in W.RUNS.items():
            alive = {d: v["alive"] for d, v in data[run][p].items()}
            out[f"Wealdmarch {p}"][1][heads[p]] = (running(alive, days), alive)
        alive = {d: v["alive"] for d, v in data[W.REF][p].items()}
        out[f"Wealdmarch {p}"][1]["Haiku 5.5"] = (running(alive, days), alive)
    return out


def died(alive, days):
    last = [d for d in days if alive.get(d, 0) > 0]
    return last[-1] + 1 if last and last[-1] < days[-1] else None


def main():
    P = panels()
    fig, axes = plt.subplots(len(BASES), len(P), figsize=(22, 4 * len(BASES)), squeeze=False)
    report = {}
    for c, (panel, (days, runs, kind)) in enumerate(P.items()):
        field = np.mean([v[0] for v in runs.values()], axis=0)
        start = 5
        for r, base in enumerate(BASES):
            ax = axes[r][c]
            b = field if base == "field" else runs[base][0]
            lines = []
            for m, (pd_, alive) in runs.items():
                if m == base:
                    continue
                y = 100 * (pd_ - b) / b
                xs = days[start:]
                ax.plot(xs, y[start:], color=COL[m], lw=2.2 if kind == "monoculture" or m != "Haiku 5.5" else 1.6,
                        ls=":" if (kind == "heads" and m == "Haiku 5.5") else "-",
                        label=(m + " heads" if kind == "heads" and m != "Haiku 5.5" else ("all Haiku 5.5" if kind == "heads" else m)))
                ax.annotate(f"{y[-1]:+.0f}%", (xs[-1], y[-1]), xytext=(4, 0), textcoords="offset points", va="center", fontsize=8,
                            color=INK)
                lines.append(np.diff(y[start:]))
            ax.axhline(0, color=COL.get(base, MUTED), lw=1.6)
            dd = None if base == "field" else died(runs[base][1], days)
            if dd:
                ax.axvline(dd, color=COL[base], lw=1, ls="--")
                ax.annotate(f"{base} dies out", (dd, ax.get_ylim()[1]), xytext=(3, -10), textcoords="offset points", fontsize=8,
                            color=MUTED)
            M = np.array(lines)
            corr = np.corrcoef(M)
            shared = float(np.mean(corr[np.triu_indices(len(M), 1)]))
            scale = float(b[-1] / field[-1])
            report.setdefault(base, {})[panel] = {"dies_out": dd, "scale": round(scale, 2), "shared_shape": round(shared, 2),
                                                 "end_pct": {m: round(float(100 * (runs[m][0][-1] - b[-1]) / b[-1]))
                                                             for m in runs if m != base}}
            name = {"field": "the field (mean of the runs)", "Haiku 5.5": "all Haiku 5.5" if kind == "heads" else "Haiku 5.5"}.get(
                base, base + (" heads" if kind == "heads" else ""))
            ax.set_title(f"{panel}: above {name}\nscale {scale:.2f} of the field, shared shape {shared:.2f}"
                         + (f", frozen from day {dd}" if dd else ""), loc="left", fontsize=9, color=INK)
            ax.set_xlim(0, days[-1] * 1.1)
            ax.grid(color=GRID, lw=0.6)
            ax.set_axisbelow(True)
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
            ax.tick_params(colors=MUTED, labelsize=8)
            if r == len(BASES) - 1:
                ax.set_xlabel("day", fontsize=9, color=MUTED)
            if c == 0:
                ax.set_ylabel("person-days above the baseline, %", fontsize=8.5, color=MUTED)
            if r in (0, 1):
                ax.legend(frameon=False, fontsize=7.5, loc="upper left")
    fig.suptitle("Person-days lived above each possible baseline, running. Columns: the monoculture runs to day 98, and Wealdmarch "
                 "runs 10 to 13 by people (heads only) to the last day all four reached. Rows: the baseline (its zero line in its own "
                 "colour)", x=0.01, ha="left", fontsize=12, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.975))
    out = os.path.join(HERE, "baselines.png")
    fig.savefig(out, dpi=110)
    json.dump(report, open(os.path.join(HERE, "baselines.json"), "w"), indent=1)
    for base, r in report.items():
        print(base)
        for panel, x in r.items():
            print(f"   {panel}: dies out {x['dies_out']}, scale {x['scale']}, shared shape {x['shared_shape']}, end {x['end_pct']}")
    print(out)


if __name__ == "__main__":
    main()
