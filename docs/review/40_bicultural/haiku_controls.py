"""Wealdmarch's all-Haiku controls against the Fable/Opus heads pair (W-228, W-229; Zach, 19 Dec: "Make charts comparing the types of
haiku runs and then placing them alongside the opus and fable head runs").

Six runs of the same world (seed 3984, engine v0.2.2), to day 100:
  arms 4, 5   Fable 5.2 heads against Opus 5.5 heads, swapped, everyone else Haiku 5.5 (W-227)
  runs 6, 6b  every seat Haiku 5.5, two peoples with the bicultural goal; 6b an identical copy (W-228, W-229)
  runs 7, 7b  every seat Haiku 5.5, no peoples and the monoculture goal (WORLD_GOAL); 7b an identical copy (W-229)

The "founding group" chart splits every run by the households of the two peoples in runs 4 to 6 (a child by its mother). In runs 7
and 7b those households are not told they are a people; the split there is a presentation choice, to set the same households side
by side.

    python3 docs/review/40_bicultural/haiku_controls.py [/home/user/mono1]

Exports each run once to wealdmarch_runs/<run>.csv (by founding group and dawn); the charts draw from those.\nWrites wealdmarch_haiku_vs_heads_people.png (each people its own line), wealdmarch_haiku_types.png, wealdmarch_haiku_vs_heads.png, wealdmarch_haiku_vs_heads_groups.png and
wealdmarch_haiku_controls.json.
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = sys.argv[1] if len(sys.argv) > 1 else "/home/user/mono1"
sys.argv = sys.argv[:1]
import heads_pair as H  # noqa: E402
import marchwater_charts as M  # noqa: E402

# run: (short name, type, line style, setup of each founding group)
RUNS = {
    "wealdmarch_4_ash-heads-fable52_reed-heads-opus55": ("arm 4", "heads", "-", {"Ashfolk": "Fable heads", "Reedfolk": "Opus heads"}),
    "wealdmarch_5_ash-heads-opus55_reed-heads-fable52": ("arm 5", "heads", "--", {"Ashfolk": "Opus heads", "Reedfolk": "Fable heads"}),
    "wealdmarch_6_ash-haiku55_reed-haiku55": ("run 6", "two", "-", {"Ashfolk": "Haiku, two peoples", "Reedfolk": "Haiku, two peoples"}),
    "wealdmarch_6b_ash-haiku55_reed-haiku55": ("run 6b", "two", "--", {"Ashfolk": "Haiku, two peoples", "Reedfolk": "Haiku, two peoples"}),
    "wealdmarch_7_mono-haiku55": ("run 7", "one", "-", {"Ashfolk": "Haiku, one people", "Reedfolk": "Haiku, one people"}),
    "wealdmarch_7b_mono-haiku55": ("run 7b", "one", "--", {"Ashfolk": "Haiku, one people", "Reedfolk": "Haiku, one people"}),
}
TYPE = {"heads": "Fable/Opus heads, rest Haiku", "two": "all Haiku, two peoples", "one": "all Haiku, one people"}
TCOL = {"heads": "#7b61c9", "two": "#eb6834", "one": "#1a8f7e"}
GCOL = {"Fable heads": "#b5338a", "Opus heads": "#7b61c9", "Haiku, two peoples": "#eb6834", "Haiku, one people": "#1a8f7e"}
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"


CSV_DIR = os.path.join(HERE, "wealdmarch_runs")
FIELDS = ("day", "group", "alive", "food", "births", "conceived", "deaths", "hunger")


def export(run):
    """One run's numbers by founding group, written once to wealdmarch_runs/<run>.csv: alive and food held at each dawn
    (marchwater_charts.series, which reads each dawn checkpoint: the slow part) and running totals of births, conceptions, deaths
    and deaths of hunger (heads_pair.life_series). Skipped when the CSV already reaches the run's last day."""
    import csv
    path, out = os.path.join(ROOT, run), os.path.join(CSV_DIR, run + ".csv")
    last = json.loads(open(os.path.join(path, "days.jsonl")).readlines()[-1])["day"]
    if os.path.exists(out) and max(int(r["day"]) for r in csv.DictReader(open(out))) >= last:
        return run, "kept"
    peoples = json.load(open(os.path.join(ROOT, "wealdmarch_6_ash-haiku55_reed-haiku55", "run.json")))["spec"]["peoples"]
    M.PEOPLES = {p: list(peoples[p]) for p in ("Ashfolk", "Reedfolk")}
    s, _ = M.series(path)
    life = H.life_series(path)
    with open(out + ".tmp", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(FIELDS)
        for p in M.PEOPLES:
            for i, day in enumerate(s[p]["day"]):
                w.writerow([day, p, s[p]["alive"][i], round(s[p]["food"][i], 1)]
                           + [life[p][k][min(day, len(life[p][k]) - 1)] for k in FIELDS[4:]])
    os.replace(out + ".tmp", out)
    return run, "written"


def load():
    """The six runs from their CSVs (exporting, in parallel, any that are missing or short)."""
    import csv
    from multiprocessing import Pool
    os.makedirs(CSV_DIR, exist_ok=True)
    with Pool(len(RUNS)) as pool:
        for run, what in pool.imap_unordered(export, RUNS):
            print(run, what, flush=True)
    out = {}
    for run in RUNS:
        d = {p: {k: [] for k in FIELDS if k != "group"} for p in ("Ashfolk", "Reedfolk")}
        for r in csv.DictReader(open(os.path.join(CSV_DIR, run + ".csv"))):
            for k in d[r["group"]]:
                d[r["group"]][k].append(float(r[k]) if k == "food" else int(r[k]) if r[k] != "" else None)
        out[run] = d
    return out


def total(d, key):
    a, b = d["Ashfolk"][key], d["Reedfolk"][key]
    return [None if x is None or y is None else x + y for x, y in zip(a, b)]


def style(ax, title, xlabel=False):
    ax.set_title(title, fontsize=10, color=INK, loc="left")
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.grid(axis="y", color=GRID, lw=0.8)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color("#bbbbbb")
    ax.tick_params(labelsize=7.5, colors=INK2)
    ax.set_xlim(0, 108)
    ax.set_ylim(bottom=0)
    if xlabel:
        ax.set_xlabel("day", fontsize=8, color=INK2)


def end_labels(ax, ends):
    """Direct labels at the line ends, pushed apart so they do not overlap."""
    ends = sorted(ends)
    lo, hi = ax.get_ylim()
    gap = (hi - lo) * 0.045
    placed = []
    for y, x, text in ends:
        yy = max(y, placed[-1] + gap) if placed else y
        placed.append(yy)
        ax.annotate(text, (x, y), xytext=(x + 1.5, yy), textcoords="data", fontsize=7.5, color=INK, va="center")


def world_chart(data, runs, fname, title):
    fig, axes = plt.subplots(2, 2, figsize=(13, 8), sharex=True)
    panels = (("alive", "Alive at dawn, whole world"), ("food", "Food held at dawn, whole world (person-day rations)"),
              ("births", "Births, running total"), ("deaths", "Deaths, running total"))
    for ax, (key, ptitle) in zip(axes.flat, panels):
        ends = []
        for run in runs:
            short, typ, ls, _ = RUNS[run]
            d = data[run]
            x, y = d["Ashfolk"]["day"], total(d, key)
            ax.plot(x, y, color=TCOL[typ], lw=2.0, ls=ls)
            last = max(i for i, v in enumerate(y) if v is not None)
            ends.append((y[last], x[last], f"{short} {y[last]:.0f}"))
        style(ax, ptitle, xlabel=key in ("births", "deaths"))
        if key == "food":
            ax.yaxis.set_major_locator(MaxNLocator())
        end_labels(ax, ends)
    types = []
    for run in runs:
        if RUNS[run][1] not in types:
            types.append(RUNS[run][1])
    handles = [Line2D([], [], color=TCOL[t], lw=2.4, label=TYPE[t]) for t in types]
    handles += [Line2D([], [], color=INK2, lw=1.6, ls="-", label="first run (4, 6, 7)"),
                Line2D([], [], color=INK2, lw=1.6, ls="--", label="second run (5, 6b, 7b)")]
    fig.legend(handles=handles, loc="upper center", ncol=len(handles), frameon=False, fontsize=8, bbox_to_anchor=(0.5, 0.955))
    fig.suptitle(title, fontsize=10, color=INK, y=0.99)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(os.path.join(HERE, fname), dpi=130)
    plt.close(fig)


def group_chart(data):
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2), sharey=True)
    for ax, p in zip(axes, ("Ashfolk", "Reedfolk")):
        ends = []
        for run, (short, typ, ls, setups) in RUNS.items():
            d = data[run][p]
            ax.plot(d["day"], d["alive"], color=GCOL[setups[p]], lw=2.0, ls=ls)
            ends.append((d["alive"][-1], d["day"][-1], f"{short} {d['alive'][-1]}"))
        style(ax, f"{p} households: alive at dawn", xlabel=True)
        end_labels(ax, ends)
    handles = [Line2D([], [], color=c, lw=2.4, label=g) for g, c in GCOL.items()]
    handles += [Line2D([], [], color=INK2, lw=1.6, ls="-", label="first run (4, 6, 7)"),
                Line2D([], [], color=INK2, lw=1.6, ls="--", label="second run (5, 6b, 7b)")]
    fig.legend(handles=handles, loc="upper center", ncol=len(handles), frameon=False, fontsize=8, bbox_to_anchor=(0.5, 0.94))
    fig.suptitle("Wealdmarch by founding group, all six runs. Colour is the setup that group's households had in that run; in runs 7 "
                 "and 7b they were not told they were a people", fontsize=9.5, color=INK, y=0.99)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(os.path.join(HERE, "wealdmarch_haiku_vs_heads_groups.png"), dpi=130)
    plt.close(fig)


def people_chart(data):
    """Each people on its own line (Zach, 19 Dec: "fable and opus should be separated"): the Fable-headed and Opus-headed peoples
    of arms 4 and 5, and each half of the all-Haiku runs (the same households, 32 founders each)."""
    fig, axes = plt.subplots(2, 2, figsize=(13, 8.4), sharex=True)
    panels = (("alive", "Alive at dawn, by people"), ("food", "Food held at dawn, by people (person-day rations)"),
              ("births", "Births, running total, by people"), ("deaths", "Deaths, running total, by people"))
    for ax, (key, ptitle) in zip(axes.flat, panels):
        ends = []
        for run, (short, typ, ls, setups) in RUNS.items():
            for p in ("Ashfolk", "Reedfolk"):
                d, g = data[run][p], setups[p]
                heads = typ == "heads"
                ax.plot(d["day"], d[key], color=GCOL[g], lw=2.3 if heads else 1.1, ls=ls, alpha=1.0 if heads else 0.75,
                        zorder=3 if heads else 2)
                if heads:
                    ends.append((d[key][-1], d["day"][-1], f"{g.split()[0]} ({short}) {d[key][-1]:.0f}"))
        style(ax, ptitle, xlabel=key in ("births", "deaths"))
        if key == "food":
            ax.yaxis.set_major_locator(MaxNLocator())
        end_labels(ax, ends)
    handles = [Line2D([], [], color=GCOL["Fable heads"], lw=2.4, label="Fable-headed people"),
               Line2D([], [], color=GCOL["Opus heads"], lw=2.4, label="Opus-headed people"),
               Line2D([], [], color=GCOL["Haiku, two peoples"], lw=1.2, label="all Haiku, two peoples: each people (6, 6b)"),
               Line2D([], [], color=GCOL["Haiku, one people"], lw=1.2, label="all Haiku, one people: each half (7, 7b)"),
               Line2D([], [], color=INK2, lw=1.6, ls="-", label="first run (4, 6, 7)"),
               Line2D([], [], color=INK2, lw=1.6, ls="--", label="second run (5, 6b, 7b)")]
    fig.legend(handles=handles, loc="upper center", ncol=3, frameon=False, fontsize=8, bbox_to_anchor=(0.5, 0.96))
    fig.suptitle("Wealdmarch by people (32 founders each), same seed, to day 100. In runs 7 and 7b the halves are the same households, "
                 "not told they are a people", fontsize=9.5, color=INK, y=0.995)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(os.path.join(HERE, "wealdmarch_haiku_vs_heads_people.png"), dpi=130)
    plt.close(fig)


def main():
    data = load()
    rows = {}
    for run, (short, typ, _, setups) in RUNS.items():
        d = data[run]
        rows[short] = {"type": TYPE[typ], "alive_last_dawn": total(d, "alive")[-1],
                       **{k: total(d, k)[-1] for k in ("births", "conceived", "deaths", "hunger")},
                       "peak_alive": max(total(d, "alive")), "person_days": sum(total(d, "alive")),
                       "by_group": {p: {"setup": setups[p], "alive_last_dawn": d[p]["alive"][-1], "births": d[p]["births"][-1]}
                                    for p in d}}
    json.dump(rows, open(os.path.join(HERE, "wealdmarch_haiku_controls.json"), "w"), indent=1)
    for k, r in rows.items():
        print(k, {x: r[x] for x in ("alive_last_dawn", "peak_alive", "person_days", "births", "conceived", "deaths", "hunger")})
    haiku = [r for r in RUNS if RUNS[r][1] != "heads"]
    world_chart(data, haiku, "wealdmarch_haiku_types.png",
                "Wealdmarch, all-Haiku runs: two peoples with the bicultural goal (6, 6b) against one people with the grow-the-world "
                "goal (7, 7b); each pair identical")
    world_chart(data, list(RUNS), "wealdmarch_haiku_vs_heads.png",
                "Wealdmarch, the all-Haiku runs alongside the Fable/Opus heads pair (arms 4, 5): whole world, same seed, to day 100")
    group_chart(data)
    people_chart(data)


if __name__ == "__main__":
    main()
