"""Wealdmarch's all-Haiku controls against the Fable/Opus heads pair (W-228, W-229; Zach, 19 Dec: "Make charts comparing the types of
haiku runs and then placing them alongside the opus and fable head runs").

Six runs of the same world (seed 3984, engine v0.2.2), to day 100:
  arms 4, 5   Fable 5.2 heads against Opus 5.5 heads, swapped, everyone else Haiku 5.5 (W-227)
  runs 6, 6b  every seat Haiku 5.5, two peoples with the bicultural goal; 6b an identical copy (W-228, W-229)
  runs 7, 7b  every seat Haiku 5.5, no peoples and the monoculture goal (WORLD_GOAL); 7b an identical copy (W-229)

The per-people charts split every run by the households of the two peoples in runs 4 to 6 (a child by its mother). In runs 7
and 7b those households are not told they are a people; the split there is a presentation choice, to set the same households side
by side.

    python3 docs/review/40_bicultural/haiku_controls.py [/home/user/mono1]

Exports each run once to wealdmarch_runs/<run>.csv (by founding group and dawn); the charts draw from those. Writes
wealdmarch_ashfolk_by_setup.png and wealdmarch_reedfolk_by_setup.png (one people, each setup that played it),
wealdmarch_ashfolk_meals.png and wealdmarch_reedfolk_meals.png (person-days and missed meals),
wealdmarch_haiku_types.png and wealdmarch_haiku_vs_heads.png (whole world), wealdmarch_haiku_controls.json and wealdmarch_meals.json.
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
    "wealdmarch_8_ash-heads-sonnet55_reed-haiku55": ("run 8", "sonnet", ":", {"Ashfolk": "Sonnet heads", "Reedfolk": "Haiku, two peoples"}),
}
HEADS = ("Fable heads", "Opus heads", "Sonnet heads")
TYPE = {"heads": "Fable/Opus heads, rest Haiku", "two": "all Haiku, two peoples", "one": "all Haiku, one people",
        "sonnet": "Ashfolk Sonnet heads, Reedfolk all Haiku"}
TCOL = {"heads": "#7b61c9", "two": "#eb6834", "one": "#1a8f7e", "sonnet": "#5ea8e0"}
GCOL = {"Fable heads": "#b5338a", "Opus heads": "#7b61c9", "Sonnet heads": "#5ea8e0", "Haiku, two peoples": "#eb6834",
        "Haiku, one people": "#1a8f7e"}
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
    peoples = json.load(open(os.path.join(path, "run.json")))["spec"]["peoples"]   # the run's own founding groups (the same in every Wealdmarch run)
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
    """Direct labels at the line ends, pushed apart so they do not overlap (among the lines that end on the same day; a run still
    going ends earlier, and its label sits on a white ground over the other lines)."""
    lo, hi = ax.get_ylim()
    gap = (hi - lo) * 0.045
    for xe in sorted({x for _, x, _ in ends}):
        placed = []
        for y, x, text in sorted(e for e in ends if e[1] == xe):
            yy = max(y, placed[-1] + gap) if placed else y
            placed.append(yy)
            ax.annotate(text, (x, y), xytext=(x + 1.5, yy), textcoords="data", fontsize=7.5, color=INK, va="center",
                        bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.85) if xe < 99 else None)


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
    if any(RUNS[r][2] == ":" for r in runs):
        handles.append(Line2D([], [], color=INK2, lw=1.6, ls=":", label="run 8 (so far)"))
    fig.legend(handles=handles, loc="upper center", ncol=len(handles), frameon=False, fontsize=8, bbox_to_anchor=(0.5, 0.955))
    fig.suptitle(title, fontsize=10, color=INK, y=0.99)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(os.path.join(HERE, fname), dpi=130)
    plt.close(fig)


def people_chart(data, p):
    """One people, each setup that played it on its own line (Zach, 19 Dec: "you should only be showing each of the peoples together
    on one chart (comparing different models playing same people). Between peoples is not comparable directly")."""
    fig, axes = plt.subplots(2, 2, figsize=(13, 8.4), sharex=True)
    panels = (("alive", f"{p}: alive at dawn"), ("food", f"{p}: food held at dawn (person-day rations)"),
              ("births", f"{p}: births, running total"), ("deaths", f"{p}: deaths, running total"))
    for ax, (key, ptitle) in zip(axes.flat, panels):
        ends = []
        for run, (short, typ, ls, setups) in RUNS.items():
            d, g = data[run][p], setups[p]
            heads = g in HEADS
            ax.plot(d["day"], d[key], color=GCOL[g], lw=2.2 if heads else 1.6, ls="-" if heads else ls)
            name = {"Fable heads": "Fable", "Opus heads": "Opus", "Sonnet heads": "Sonnet", "Haiku, two peoples": "Haiku 2p",
                    "Haiku, one people": "Haiku 1p"}[g]
            ends.append((d[key][-1], d["day"][-1], f"{name} ({short}) {d[key][-1]:.0f}"))
        style(ax, ptitle, xlabel=key in ("births", "deaths"))
        if key == "food":
            ax.yaxis.set_major_locator(MaxNLocator())
        end_labels(ax, ends)
    arm = {g: RUNS[r][0] for r in RUNS if RUNS[r][1] == "heads" for g in [RUNS[r][3][p]]}
    handles = [Line2D([], [], color=GCOL["Fable heads"], lw=2.4, label=f"Fable heads, rest Haiku ({arm['Fable heads']})"),
               Line2D([], [], color=GCOL["Opus heads"], lw=2.4, label=f"Opus heads, rest Haiku ({arm['Opus heads']})"),
               *([Line2D([], [], color=GCOL["Sonnet heads"], lw=2.4, label="Sonnet heads, rest Haiku (run 8, so far)")]
                 if any(s[p] == "Sonnet heads" for *_, s in RUNS.values()) else []),
               Line2D([], [], color=GCOL["Haiku, two peoples"], lw=1.8,
                      label="all Haiku, two peoples (6 solid, 6b dashed" + (", 8 dotted)" if p == "Reedfolk" else ")")),
               Line2D([], [], color=GCOL["Haiku, one people"], lw=1.8,
                      label=f"all Haiku, one people: the {p} households (7 solid, 7b dashed)")]
    fig.legend(handles=handles, loc="upper center", ncol=2, frameon=False, fontsize=8, bbox_to_anchor=(0.5, 0.96))
    fig.suptitle(f"Wealdmarch, the {p} (the same 32 founders and households in every run) played by each setup; same seed, to day 100",
                 fontsize=10, color=INK, y=0.995)
    fig.tight_layout(rect=(0, 0, 1, 0.91))
    fig.savefig(os.path.join(HERE, f"wealdmarch_{p.lower()}_by_setup.png"), dpi=130)
    plt.close(fig)


def meals(run):
    """Missed meals and short meals each night by people, from days.jsonl (fast; cached as wealdmarch_runs/<run>.meals.csv). A person
    is of their mother's people when born in the run, else of the founding household their turns name. "missed": ate less than a
    ration (the night's hunger; three in a row risk death); "short": a ration but not the day's work share."""
    import csv
    out = os.path.join(CSV_DIR, run + ".meals.csv")
    path = os.path.join(ROOT, run)
    if not (os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(os.path.join(path, "days.jsonl"))):
        peoples = json.load(open(os.path.join(path, "run.json")))["spec"]["peoples"]   # the run's own founding groups (the same in every Wealdmarch run)
        people_of = {h: q for q, hs in peoples.items() for h in hs}
        hh = {}
        for line in open(os.path.join(path, "turns.jsonl")):
            try:
                t = json.loads(line)
            except ValueError:                                                 # a line cut off by a full disk
                continue
            hh.setdefault(t["agent"], t["household"])
        days = [json.loads(x) for x in open(os.path.join(path, "days.jsonl"))]
        mother = {b["child"]: b["mother"] for d in days for b in (d.get("life") or {}).get("births") or []}

        def people(n, seen=()):
            if n in mother and mother[n] not in seen:
                return people(mother[n], seen + (n,))
            return people_of.get(hh.get(n))
        with open(out + ".tmp", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(("day", "group", "missed", "short"))
            for d in days:
                c = {q: [0, 0] for q in ("Ashfolk", "Reedfolk")}
                for i, k in enumerate(("missed", "short")):
                    for n in d.get(k) or []:
                        if people(n) in c:
                            c[people(n)][i] += 1
                for q in c:
                    w.writerow((d["day"], q, *c[q]))
        os.replace(out + ".tmp", out)
    res = {q: {"day": [], "missed": [], "short": []} for q in ("Ashfolk", "Reedfolk")}
    for r in csv.DictReader(open(out)):
        for k in res[r["group"]]:
            res[r["group"]][k].append(int(r[k]))
    return res


LABEL = {"Fable heads": "Fable heads", "Opus heads": "Opus heads", "Haiku, two peoples": "Haiku, two peoples",
         "Haiku, one people": "Haiku, one people"}


def meals_chart(data, p, upto=100):
    """Person-days lived and missed meals per 10 person-days, one people (Zach, 19 Dec: "bar charts or scatter plots ... of person
    days lived and missed meals per 10 person days"), each setup that played it."""
    rows = []
    for run, (short, typ, ls, setups) in RUNS.items():
        d, m = data[run][p], meals(run)[p]
        if d["day"][-1] < upto - 1:                                      # a run not yet this far is left out
            continue
        alive = dict(zip(d["day"], d["alive"]))
        missed = dict(zip(m["day"], m["missed"]))
        days = sorted(x for x in set(alive) & set(missed) if x < upto)
        pd = sum(alive[x] for x in days)
        ms = sum(missed[x] for x in days)
        win = []
        for lo in range(0, upto, 10):
            w_pd = sum(alive[x] for x in days if lo <= x < lo + 10)
            w_ms = sum(missed[x] for x in days if lo <= x < lo + 10)
            win.append((lo + 5, 10 * w_ms / w_pd if w_pd else None))
        rows.append({"typ": typ, "run": short, "setup": setups[p], "ls": ls, "pd": pd, "missed": ms, "rate": 10 * ms / pd, "win": win})
    fig = plt.figure(figsize=(13, 8.6))
    gs = fig.add_gridspec(2, 2, height_ratios=(1, 1.1))
    names = [f"{r['setup']} ({r['run']})" for r in rows]
    for col, (key, title, fmt) in enumerate((("pd", f"Person-days lived, days 0 to {upto - 1}", "{:.0f}"),
                                             ("rate", f"Missed meals per 10 person-days, days 0 to {upto - 1}", "{:.2f}"))):
        ax = fig.add_subplot(gs[0, col])
        y = list(range(len(rows)))[::-1]
        ax.barh(y, [r[key] for r in rows], height=0.62, color=[GCOL[r["setup"]] for r in rows], edgecolor="white", linewidth=2)
        for yy, r in zip(y, rows):
            ax.annotate(fmt.format(r[key]) + (f"  ({r['missed']} missed)" if key == "rate" else ""), (r[key], yy), xytext=(4, 0),
                        textcoords="offset points", va="center", fontsize=8, color=INK)
        ax.set_yticks(y)
        ax.set_yticklabels(names if col == 0 else [""] * len(rows), fontsize=8, color=INK)
        ax.set_title(title, fontsize=10, color=INK, loc="left")
        ax.set_xlim(0, max(r[key] for r in rows) * 1.3)
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.tick_params(labelsize=7.5, colors=INK2)
    ax = fig.add_subplot(gs[1, 0])
    for r in rows:
        ax.scatter(r["rate"], r["pd"], s=70, color=GCOL[r["setup"]], edgecolor="white", linewidth=2, zorder=3,
                   marker="s" if r["run"].endswith("b") else "o")
        left = r["run"] == "run 7b"                                     # 6b and 7b sit close: 7b labelled on the left
        up = r["run"] == "run 8"                                        # 8 sits close to 6: labelled above
        ax.annotate(r["run"], (r["rate"], r["pd"]), xytext=(0, 9) if up else (-7, 0) if left else (7, 0), textcoords="offset points",
                    fontsize=8, color=INK, va="bottom" if up else "center", ha="center" if up else "right" if left else "left")
    ax.set_title("Person-days lived against missed meals per 10 person-days", fontsize=10, color=INK, loc="left")
    ax.set_xlabel("missed meals per 10 person-days", fontsize=8, color=INK2)
    ax.set_ylabel("person-days lived", fontsize=8, color=INK2)
    ax.set_xlim(0, max(r["rate"] for r in rows) * 1.2)
    ax.set_ylim(0, max(r["pd"] for r in rows) * 1.12)
    ax.grid(color=GRID, lw=0.8)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(labelsize=7.5, colors=INK2)
    ax = fig.add_subplot(gs[1, 1])
    for r in rows:
        heads = r["setup"] in HEADS
        xs = [x for x, v in r["win"] if v is not None]
        vs = [v for x, v in r["win"] if v is not None]
        ax.plot(xs, vs, color=GCOL[r["setup"]], lw=2.2 if heads else 1.6, ls="-" if heads else r["ls"],
                marker="s" if r["run"].endswith("b") else "o", ms=3.5)
    ax.set_title("Missed meals per 10 person-days, each 10 days", fontsize=10, color=INK, loc="left")
    ax.set_xlabel("day (middle of each 10-day window)", fontsize=8, color=INK2)
    ax.set_xlim(0, upto)
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", color=GRID, lw=0.8)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(labelsize=7.5, colors=INK2)
    handles = [Line2D([], [], color=c, lw=6, label=g) for g, c in GCOL.items() if any(r["setup"] == g for r in rows)]
    handles += [Line2D([], [], color=INK2, lw=1.6, ls="-", marker="o", label="first run (6, 7); circle"),
                Line2D([], [], color=INK2, lw=1.6, ls="--", marker="s", label="second run (6b, 7b); square")]
    if any(r["run"] == "run 8" for r in rows):
        handles.append(Line2D([], [], color=INK2, lw=1.6, ls=":", marker="o", label="run 8 (Haiku dotted)"))
    fig.legend(handles=handles, loc="upper center", ncol=6, frameon=False, fontsize=8, bbox_to_anchor=(0.5, 0.955))
    fig.suptitle(f"Wealdmarch, the {p} played by each setup: person-days lived and missed meals (a missed meal: less than a ration "
                 "eaten that night)" + ("" if upto == 100 else f"; every run cut at day {upto - 1}"), fontsize=10, color=INK, y=0.99)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(os.path.join(HERE, f"wealdmarch_{p.lower()}_meals" + ("" if upto == 100 else f"_to_day{upto - 1}") + ".png"), dpi=130)
    plt.close(fig)
    return rows


def sonnet_chart(data, run):
    """One Sonnet run on its own: the Sonnet-headed people against the people it played (Zach, 20 Dec: "charts that just have the
    sonnets and the models they were playing against")."""
    short, _, _, setups = RUNS[run]
    d, m = data[run], meals(run)
    fig, axes = plt.subplots(2, 3, figsize=(15, 8.4), sharex=True)
    last = d["Ashfolk"]["day"][-1]
    panels = (("alive", "Alive at dawn"), ("food", "Food held at dawn (person-day rations)"), ("births", "Births, running total"),
              ("deaths", "Deaths, running total"), ("hunger", "Deaths of hunger, running total"),
              ("rate", "Missed meals per 10 person-days, each 5 days"))
    for ax, (key, title) in zip(axes.flat, panels):
        ends = []
        for p in ("Ashfolk", "Reedfolk"):
            g = setups[p]
            name = f"{p} ({g.replace('Haiku, two peoples', 'all Haiku')})"
            if key == "rate":
                alive = dict(zip(d[p]["day"], d[p]["alive"]))
                missed = dict(zip(m[p]["day"], m[p]["missed"]))
                xs, ys = [], []
                for lo in range(0, last + 1, 5):
                    days = [x for x in range(lo, min(lo + 5, last + 1)) if x in alive and x in missed]
                    pd = sum(alive[x] for x in days)
                    if pd:
                        xs.append(lo + (len(days) - 1) / 2)
                        ys.append(10 * sum(missed[x] for x in days) / pd)
                ax.plot(xs, ys, color=GCOL[g], lw=2.2, marker="o", ms=4)
                if ys:
                    ends.append((ys[-1], xs[-1], f"{p} {ys[-1]:.2f}"))
            else:
                ax.plot(d[p]["day"], d[p][key], color=GCOL[g], lw=2.2)
                ends.append((d[p][key][-1], d[p]["day"][-1], f"{p} {d[p][key][-1]:.0f}"))
        style(ax, title, xlabel=key in ("deaths", "hunger", "rate"))
        ax.set_xlim(0, last + 12)
        if key in ("food", "rate"):
            ax.yaxis.set_major_locator(MaxNLocator())
        end_labels(ax, [(y, x, t) for y, x, t in ends])
    for txt in [t for a in axes.flat for t in a.texts]:
        txt.set_bbox(None)
    handles = [Line2D([], [], color=GCOL[setups[p]], lw=2.6,
                      label=f"{p}: {setups[p].replace('Haiku, two peoples', 'every seat Haiku').replace(' heads', ' heads, rest Haiku')}")
               for p in ("Ashfolk", "Reedfolk")]
    fig.legend(handles=handles, loc="upper center", ncol=2, frameon=False, fontsize=9, bbox_to_anchor=(0.5, 0.955))
    fig.suptitle(f"Wealdmarch {short}: the two peoples to day {last} (same world and seed as every Wealdmarch run; the peoples' "
                 "households differ, so the two lines are not a like-for-like contest)", fontsize=10, color=INK, y=0.99)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(os.path.join(HERE, f"wealdmarch_{short.replace(' ', '')}_sonnet.png"), dpi=130)
    plt.close(fig)


def divergence_chart(data):
    """Person-days lived and missed meals per 10 person-days, accumulated day by day, for each people and each setup that played it,
    and each setup's person-days as a share of the all-Haiku runs' average on the same day (Zach, 20 Dec: "chart person days lived
    and missed meals per 10 person days over time and see if they diverge more based on model over time")."""
    import numpy as np
    fig, axes = plt.subplots(2, 3, figsize=(16, 9.2), sharex=True)
    out = {}
    for row, p in enumerate(("Ashfolk", "Reedfolk")):
        cum = {}
        for run, (short, typ, ls, setups) in RUNS.items():
            d, m = data[run][p], meals(run)[p]
            missed = dict(zip(m["day"], m["missed"]))
            days = [x for x in d["day"] if x in missed]
            alive = dict(zip(d["day"], d["alive"]))
            pd = np.cumsum([alive[x] for x in days])
            ms = np.cumsum([missed[x] for x in days])
            cum[run] = (np.array(days), pd, 10 * ms / np.maximum(pd, 1))
        haiku = [r for r in RUNS if RUNS[r][3][p].startswith("Haiku") and RUNS[r][2] != ":"]   # the four all-Haiku runs
        n = min(len(cum[r][0]) for r in haiku)
        hmean = np.mean([cum[r][1][:n] for r in haiku], axis=0)
        hlo = np.min([cum[r][1][:n] for r in haiku], axis=0) / hmean
        hhi = np.max([cum[r][1][:n] for r in haiku], axis=0) / hmean
        axes[row, 2].fill_between(cum[haiku[0]][0][:n], hlo, hhi, color=GCOL["Haiku, two peoples"], alpha=0.12, lw=0,
                                  label="range of the four all-Haiku runs")
        e1, e2, e3 = [], [], []
        for run, (short, typ, ls, setups) in RUNS.items():
            g = setups[p]
            x, pd, rate = cum[run]
            heads = g in HEADS
            kw = dict(color=GCOL[g], lw=2.2 if heads else 1.4, ls="-" if heads else ls, alpha=1 if heads else 0.85)
            name = {"Fable heads": "Fable", "Opus heads": "Opus", "Sonnet heads": "Sonnet", "Haiku, two peoples": "Haiku 2p",
                    "Haiku, one people": "Haiku 1p"}[g] + f" ({short})"
            axes[row, 0].plot(x, pd, **kw)
            e1.append((pd[-1], x[-1], f"{name} {pd[-1]:.0f}"))
            k = x >= 5                                                   # the first days' rate is noise on a few person-days
            axes[row, 1].plot(x[k], rate[k], **kw)
            e2.append((rate[-1], x[-1], f"{name} {rate[-1]:.2f}"))
            if heads:
                share = pd[:n] / hmean[:len(pd[:n])]
                axes[row, 2].plot(x[:len(share)], share, **kw)
                e3.append((share[-1], x[len(share) - 1], f"{name} {share[-1]:.2f}"))
                out.setdefault(p, {})[short] = {int(dd): round(float(v), 3) for dd, v in zip(x[:len(share)], share) if dd % 10 == 9}
        out.setdefault(p, {})["haiku_range"] = {int(dd): [round(float(a), 3), round(float(b), 3)]
                                                for dd, a, b in zip(cum[haiku[0]][0][:n], hlo, hhi) if dd % 10 == 9}
        for col, (ax, title, ends) in enumerate(zip(axes[row], (f"{p}: person-days lived, running total",
                                                                f"{p}: missed meals per 10 person-days, running (from day 5)",
                                                                f"{p}: person-days as a share of the all-Haiku average"), (e1, e2, e3))):
            style(ax, title, xlabel=row == 1)
            if col > 0:
                ax.yaxis.set_major_locator(MaxNLocator())
            if col == 2:
                ax.axhline(1, color=INK2, lw=0.8)
                ax.set_ylim(0.6, max(e[0] for e in e3) * 1.08)
            end_labels(ax, ends)
    handles = [Line2D([], [], color=c, lw=2.6, label=g) for g, c in GCOL.items()]
    handles += [Line2D([], [], color=INK2, lw=1.4, ls="-", label="Haiku first run (6, 7)"),
                Line2D([], [], color=INK2, lw=1.4, ls="--", label="Haiku second run (6b, 7b)"),
                Line2D([], [], color=INK2, lw=1.4, ls=":", label="Haiku in run 8 (so far)"),
                plt.Rectangle((0, 0), 1, 1, color=GCOL["Haiku, two peoples"], alpha=0.12, label="range of the four all-Haiku runs")]
    fig.legend(handles=handles, loc="upper center", ncol=5, frameon=False, fontsize=8, bbox_to_anchor=(0.5, 0.965))
    fig.suptitle("Wealdmarch: do the setups pull apart over time? Each people played by each setup, accumulated day by day",
                 fontsize=10, color=INK, y=0.995)
    fig.tight_layout(rect=(0, 0, 1, 0.91))
    fig.savefig(os.path.join(HERE, "wealdmarch_divergence.png"), dpi=130)
    plt.close(fig)
    json.dump(out, open(os.path.join(HERE, "wealdmarch_divergence.json"), "w"), indent=1)
    return out


def hunger_sum_chart(data):
    """Missed meals accumulated over time (Zach, 20 Dec: "missed meals per 10 person days cumulative? Something like that"): each
    day's missed meals per 10 alive, added up day by day (a hunger score per head that does not grow with the population), and the
    plain running count of missed meals, for each people and each setup that played it."""
    import numpy as np
    fig, axes = plt.subplots(2, 2, figsize=(14, 9.2), sharex=True)
    out = {}
    for row, p in enumerate(("Ashfolk", "Reedfolk")):
        e1, e2 = [], []
        for run, (short, typ, ls, setups) in RUNS.items():
            g = setups[p]
            d, m = data[run][p], meals(run)[p]
            alive = dict(zip(d["day"], d["alive"]))
            missed = dict(zip(m["day"], m["missed"]))
            days = np.array([x for x in d["day"] if x in missed and alive[x]])
            daily = np.array([10 * missed[x] / alive[x] for x in days])
            score = np.cumsum(daily)
            count = np.cumsum([missed[x] for x in days])
            heads = g in HEADS
            kw = dict(color=GCOL[g], lw=2.2 if heads else 1.4, ls="-" if heads else ls, alpha=1 if heads else 0.85)
            name = {"Fable heads": "Fable", "Opus heads": "Opus", "Sonnet heads": "Sonnet", "Haiku, two peoples": "Haiku 2p",
                    "Haiku, one people": "Haiku 1p"}[g] + f" ({short})"
            axes[row, 0].plot(days, score, **kw)
            axes[row, 1].plot(days, count, **kw)
            e1.append((score[-1], days[-1], f"{name} {score[-1]:.0f}"))
            e2.append((count[-1], days[-1], f"{name} {count[-1]:.0f}"))
            out.setdefault(p, {})[f"{name}"] = {int(x): round(float(v), 1) for x, v in zip(days, score) if x % 10 == 9}
        for ax, title, ends in ((axes[row, 0], f"{p}: missed meals per 10 alive, each day's figure added up", e1),
                                (axes[row, 1], f"{p}: missed meals, running count", e2)):
            style(ax, title, xlabel=row == 1)
            end_labels(ax, ends)
    handles = [Line2D([], [], color=c, lw=2.6, label=g) for g, c in GCOL.items()]
    handles += [Line2D([], [], color=INK2, lw=1.4, ls="-", label="Haiku first run (6, 7)"),
                Line2D([], [], color=INK2, lw=1.4, ls="--", label="Haiku second run (6b, 7b)"),
                Line2D([], [], color=INK2, lw=1.4, ls=":", label="Haiku in run 8 (so far)")]
    fig.legend(handles=handles, loc="upper center", ncol=4, frameon=False, fontsize=8, bbox_to_anchor=(0.5, 0.965))
    fig.suptitle("Wealdmarch: hunger accumulated over time, each people played by each setup. Left: a hunger score per head (the slope "
                 "is that day's rate); right: the count, which also grows with the number alive", fontsize=9.5, color=INK, y=0.995)
    fig.tight_layout(rect=(0, 0, 1, 0.91))
    fig.savefig(os.path.join(HERE, "wealdmarch_hunger_accumulated.png"), dpi=130)
    plt.close(fig)
    json.dump(out, open(os.path.join(HERE, "wealdmarch_hunger_accumulated.json"), "w"), indent=1)
    return out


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
    haiku = [r for r in RUNS if RUNS[r][1] in ("two", "one")]
    world_chart(data, haiku, "wealdmarch_haiku_types.png",
                "Wealdmarch, all-Haiku runs: two peoples with the bicultural goal (6, 6b) against one people with the grow-the-world "
                "goal (7, 7b); each pair identical")
    world_chart(data, list(RUNS), "wealdmarch_haiku_vs_heads.png",
                "Wealdmarch, the all-Haiku runs alongside the heads runs (Fable/Opus arms 4, 5; Sonnet run 8): whole world, same seed")
    for p, v in hunger_sum_chart(data).items():
        print("hunger score", p, v)
    for p, v in divergence_chart(data).items():
        print("share of all-Haiku person-days", p, v)
    for run in RUNS:
        if "Sonnet heads" in RUNS[run][3].values():
            sonnet_chart(data, run)
    meal_rows = {}
    for p in ("Ashfolk", "Reedfolk"):
        people_chart(data, p)
        meal_rows[p] = meals_chart(data, p)
        for r in meal_rows[p]:
            print(p, r["setup"], r["run"], "person-days", r["pd"], "missed", r["missed"], "per 10", round(r["rate"], 2))
        short = min(data[run][p]["day"][-1] for run in RUNS) + 1          # a run still going: every run cut at its day
        if short < 100:
            for r in meals_chart(data, p, short):
                print(p, f"to day {short - 1}", r["setup"], r["run"], "person-days", r["pd"], "missed", r["missed"],
                      "per 10", round(r["rate"], 2))
    json.dump({p: [{k: v for k, v in r.items() if k != "ls"} for r in rs] for p, rs in meal_rows.items()},
              open(os.path.join(HERE, "wealdmarch_meals.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
