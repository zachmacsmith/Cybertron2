"""Wealdmarch runs 10 to 13 where they stood when paused on 22 Dec (Zach: "pause wealdmarch ... After kicking these off, I want charts of
how Wealdmarch [was] going before paused"): the newer heads against the older, each pair swapped (D5-36, W-233). Each people's line
is coloured by the head model that played it (everyone else Haiku 5.5); runs 10 and 11 solid, their swaps 12 and 13 dashed; the
all-Haiku run 6 (grey, dotted) for reference over the same days. Rows: Ashfolk, Reedfolk; columns: people alive at dawn (Zach, 22 Dec: "Chart population for each people
over time too"), person-days lived (running total), food held at dawn, conceptions
(running total), deaths (running total; Zach, 23 Dec: "what about deaths cumulative?"), missed meals per 10 person-days (running, from the first 100 person-days). Numbers from haiku_controls.export (wealdmarch_runs/<run>.csv) and haiku_controls.meals.

    python3 docs/review/40_bicultural/weald56_paused.py      (writes weald56_progress.png; weald56_paused.png is the drawing at the pause)
"""
import csv
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.argv = sys.argv[:1]
import haiku_controls as H  # noqa: E402

RUNS = {  # run: (short, line style, head model of each people)
    "wealdmarch_10_ash-heads-opus55_reed-heads-opus56": ("run 10", "-", {"Ashfolk": "Opus 5.5", "Reedfolk": "Opus 5.6"}),
    "wealdmarch_12_ash-heads-opus56_reed-heads-opus55": ("run 12", "--", {"Ashfolk": "Opus 5.6", "Reedfolk": "Opus 5.5"}),
    "wealdmarch_11_ash-heads-sonnet56_reed-heads-sonnet55": ("run 11", "-", {"Ashfolk": "Sonnet 5.6", "Reedfolk": "Sonnet 5.5"}),
    "wealdmarch_13_ash-heads-sonnet55_reed-heads-sonnet56": ("run 13", "--", {"Ashfolk": "Sonnet 5.5", "Reedfolk": "Sonnet 5.6"}),
}
REF = "wealdmarch_6_ash-haiku55_reed-haiku55"
COL = {"Opus 5.6": "#0d6e4c", "Opus 5.5": "#1baf7a", "Sonnet 5.6": "#8a2f0c", "Sonnet 5.5": "#eb6834", "all Haiku": "#9a9a9a"}
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"


def read(run):
    d = {p: {} for p in ("Ashfolk", "Reedfolk")}
    for r in csv.DictReader(open(os.path.join(H.CSV_DIR, run + ".csv"))):
        d[r["group"]][int(r["day"])] = {k: float(r[k]) for k in ("alive", "food", "conceived", "births", "deaths", "hunger")}
    for p in d:  # person-days lived, running total (Zach, 23 Dec: "What about the cumulative person days over times")
        tot = 0
        for day in sorted(d[p]):
            tot += d[p][day]["alive"]
            d[p][day]["pdays"] = tot
    return d


def main():
    for run in RUNS:
        print(H.export(run))
    data = {run: read(run) for run in list(RUNS) + [REF]}
    meals = {run: H.meals(run) for run in RUNS}
    last = max(max(d["Ashfolk"]) for r, d in data.items() if r != REF)
    fig, axes = plt.subplots(2, 6, figsize=(28, 8))
    for row, p in enumerate(("Ashfolk", "Reedfolk")):
        for col, (key, title) in enumerate((("alive", "people alive at dawn"), ("pdays", "person-days lived, running total"), ("food", "food held at dawn"), ("conceived", "conceptions, running total"),
                                            ("deaths", "deaths, running total"), ("missed", "missed meals per 10 person-days, running"))):
            ax = axes[row][col]
            if key != "missed":
                ref = data[REF][p]
                xs = [x for x in sorted(ref) if x <= last]
                ax.plot(xs, [ref[x][key] for x in xs], color=COL["all Haiku"], lw=1.4, ls=":")
                if key == "pdays":
                    print(f"{p} all Haiku run 6: pdays {ref[xs[-1]]['pdays']:.0f} at day {xs[-1]}")
            for run, (short, ls, heads) in RUNS.items():
                if key == "missed":  # per 10 person-days, running (Zach, 23 Dec: "Is the far right chart showing missed meals per 10 person days?")
                    m, alive = meals[run][p], data[run][p]
                    xs, tot, pd_, ys, keep = [], 0, 0, [], []
                    for d, v in zip(m["day"], m["missed"]):
                        tot += v
                        pd_ += alive.get(d, {}).get("alive", 0)
                        if pd_ >= 100:  # the first days' rate is a few people's noise
                            xs.append(d)
                            ys.append(10 * tot / pd_)
                else:
                    xs = sorted(data[run][p])
                    ys = [data[run][p][x][key] for x in xs]
                ax.plot(xs, ys, color=COL[heads[p]], lw=2.4, ls=ls)
                ax.plot(xs[-1], ys[-1], "o", color=COL[heads[p]], ms=4)
                extra = f" (of hunger {data[run][p][xs[-1]]['hunger']:.0f})" if key == "deaths" else ""
                print(f"{p} {short} {heads[p]} heads: {key} {ys[-1]:.1f}{extra} at day {xs[-1]}")
            ax.set_title(f"{p}: {title}", loc="left", fontsize=10, color=INK)
            ax.set_xlim(0, last + 0.3)
            ax.set_xticks(range(0, last + 1, max(1, (last + 9) // 10)))
            ax.grid(color=GRID, lw=0.6)
            ax.set_axisbelow(True)
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
            ax.tick_params(colors=MUTED, labelsize=8.5)
            if row == 1:
                ax.set_xlabel("day", fontsize=9, color=MUTED)
    handles = [Line2D([], [], color=COL[m], lw=2.4, label=f"{m} heads") for m in ("Opus 5.6", "Opus 5.5", "Sonnet 5.6", "Sonnet 5.5")]
    handles += [Line2D([], [], color=INK, lw=2.4, ls="-", label="runs 10, 11"), Line2D([], [], color=INK, lw=2.4, ls="--",
                label="runs 12, 13 (swapped)"), Line2D([], [], color=COL["all Haiku"], lw=1.4, ls=":", label="all Haiku (run 6)")]
    fig.legend(handles=handles, loc="upper center", ncol=7, frameon=False, fontsize=9, bbox_to_anchor=(0.5, 0.95))
    fig.suptitle(f"Wealdmarch runs 10 to 13 so far (newer against older heads, everyone else Haiku 5.5): days 0 to {last}",
                 x=0.01, ha="left", fontsize=12, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    out = os.path.join(HERE, "weald56_progress.png")  # people alive added 22 Dec (Zach: "Chart population for each people over time too")
    fig.savefig(out, dpi=150)
    print(out)


if __name__ == "__main__":
    main()
