"""The Fallowmere and Scattering monocultures carried on to day 100 (W-232, O-244; Zach, 22 Dec: "Show the updated pop charts and also
births and deaths charts etc where they are all moved to where they have now gotten"). Seed 2311; all Opus, all Sonnet, all Haiku;
5.6 solid, 5.5 dashed; each line to the day its run has reached (dot), a run that died out ends with a cross.

Everything is read the same way for every run, from its own journal (run.db, local: the 5.5 runs restored from the dataset):
  people alive on day d   the living at the next dawn's checkpoint (those who lived through night d), as mono_population.series
  missed meals on night d the people whose missed-meal count rose by one between dawn d and dawn d+1 (checked against days.jsonl's
                          "missed" on Sonnet 5.6 in Fallowmere, days 0-58: 59 of 59 days the same)
  food held on day d      mono_food's count at dawn d (all stores and hands, carcasses left out)
  births, deaths          the events table (a death is of hunger when its text says so)
Three charts: ext100_pop_food.png (people alive, food held), ext100_life.png (births, deaths, deaths of hunger; running totals),
ext100_hunger.png (person-days lived and missed meals per 10 person-days, both running). Numbers cached in ext100.json.

    python3 docs/review/39_monoculture/ext100_charts.py [--cached]
"""
import json
import os
import sqlite3
import sys
import time
import zlib
from multiprocessing import Pool

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mono_food import FOOD  # noqa: E402

ROOT = "/home/user/mono1"
COL = {"Opus": "#1baf7a", "Sonnet": "#eb6834", "Haiku": "#2a78d6"}
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
WORLDS = {  # title: [(run, model, version)]
    "Fallowmere (12 founders, 3 households)": [
        ("m1b_opus56", "Opus", "5.6"), ("m1b_sonnet56", "Sonnet", "5.6"),
        ("m1b_opus55", "Opus", "5.5"), ("m1b_sonnet55", "Sonnet", "5.5"), ("m1b_haiku55", "Haiku", "5.5")],
    "The Scattering (16 founders, 4 households)": [
        ("m5_opus56", "Opus", "5.6"), ("m5_sonnet56", "Sonnet", "5.6"),
        ("m5_opus55", "Opus", "5.5"), ("m5_sonnet55", "Sonnet", "5.5"), ("m5_haiku55", "Haiku", "5.5")],
}
LS = {"5.6": dict(lw=2.4), "5.5": dict(lw=1.4, ls=(0, (4, 2.5)), alpha=0.85)}


def read(run):
    """One run's series by day, from its run.db alone."""
    t = time.time()
    db = sqlite3.connect(f"file:{ROOT}/{run}/run.db?mode=ro", uri=True)
    best = {}
    for step, att in db.execute("select step, attempt from checkpoints where step like '%.dawn' order by rowid"):
        best[int(step[1:].split(".")[0])] = (step, att)
    dawn = {}
    for day in sorted(best):
        w = json.loads(zlib.decompress(db.execute("select z from checkpoints where step=? and attempt=?", best[day]).fetchone()[0]))["world"]
        food = sum(FOOD.get(i, 0.0) * float(q or 0) for c in (w.get("containers") or {}).values() if c.get("kind") != "carcass"
                   for i, q in (c.get("goods") or {}).items())
        dawn[day] = ({n: p.get("missed") or 0 for n, p in w["people"].items() if p.get("alive")}, food)
    days = sorted(dawn)
    out = {"day": [], "alive": [], "missed": [], "food": []}
    for d in days[:-1]:                                                  # night d is known once dawn d+1 is
        now, nxt = dawn[d][0], dawn[d + 1][0]
        out["day"].append(d)
        out["alive"].append(len(nxt))
        out["missed"].append(sum(1 for p, m in nxt.items() if m and m == now.get(p, 0) + 1))
        out["food"].append(round(dawn[d][1], 1))
    ended = db.execute("select value from meta where key='ended'").fetchone()
    if ended and json.loads(ended[0]).get("alive") == 0:                 # died out in the night after the last dawn: no next dawn
        d = days[-1]
        out["day"].append(d)
        out["alive"].append(0)
        out["missed"].append(0)
        out["food"].append(round(dawn[d][1], 1))
        out["died_out"] = d
    ev = db.execute("select day, kind, text from events where kind in ('birth', 'death')").fetchall()
    last = out["day"][-1] if out["day"] else 0
    for key, test in (("births", lambda k, x: k == "birth"), ("deaths", lambda k, x: k == "death" and "died" in (x or "")),
                      ("hunger", lambda k, x: k == "death" and "of hunger" in (x or ""))):
        per = [0] * (last + 1)
        for d, k, x in ev:
            if test(k, x) and d <= last:
                per[d] += 1
        tot, run_tot = 0, []
        for v in per:
            tot += v
            run_tot.append(tot)
        out[key] = run_tot
    out["secs"] = round(time.time() - t, 1)
    return run, out


def style(ax, title, ylabel, xlabel=True):
    ax.set_title(title, loc="left", fontsize=10, color=INK)
    ax.set_ylabel(ylabel, fontsize=9, color=MUTED)
    if xlabel:
        ax.set_xlabel("day", fontsize=9, color=MUTED)
    ax.set_xlim(0, 100)
    ax.set_xticks(range(0, 101, 10))
    ax.set_ylim(bottom=0)
    ax.grid(color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=8.5)


def line(ax, D, run, model, ver, ys, xs=None):
    xs = xs or D["day"][: len(ys)]
    ax.plot(xs, ys, color=COL[model], **LS[ver])
    if "died_out" in D:
        ax.plot(xs[-1], ys[-1], marker="x", ms=7, mew=1.8, color=COL[model])
    else:
        ax.plot(xs[-1], ys[-1], marker="o", ms=4.5 if ver == "5.6" else 3.5, color=COL[model])


def legend(fig, y=0.955):
    h = [Line2D([], [], color=COL[m], lw=2.4, label=f"all {m}") for m in ("Opus", "Sonnet", "Haiku")]
    h += [Line2D([], [], color=MUTED, lw=2.4, label="5.6"), Line2D([], [], color=MUTED, lw=1.4, ls=(0, (4, 2.5)), label="5.5"),
          Line2D([], [], color=MUTED, marker="o", lw=0, label="day reached so far"),
          Line2D([], [], color=MUTED, marker="x", lw=0, mew=1.8, label="died out")]
    fig.legend(handles=h, loc="upper center", ncol=len(h), frameon=False, fontsize=9, bbox_to_anchor=(0.5, y))


def main(cached=False):
    cpath = os.path.join(HERE, "ext100.json")
    if cached:
        data = json.load(open(cpath))
    else:
        runs = [r for arms in WORLDS.values() for r, *_ in arms]
        data = {}
        with Pool(len(runs)) as pool:
            for run, out in pool.imap_unordered(read, runs):
                data[run] = out
                print(f"read {run}: to day {out['day'][-1]}, {out['secs']} s", flush=True)
        json.dump(data, open(cpath, "w"))
    reached = {r: data[r]["day"][-1] for r in data}
    note = "days reached: " + ", ".join(f"{r} {reached[r]}" for r in data)
    print(note)

    fig, axes = plt.subplots(2, 2, figsize=(15, 10.4))
    for row, (title, arms) in enumerate(WORLDS.items()):
        for run, model, ver in arms:
            D = data[run]
            line(axes[row][0], D, run, model, ver, D["alive"])
            line(axes[row][1], D, run, model, ver, D["food"])
        style(axes[row][0], f"{title}: people alive", "people alive", row == 1)
        style(axes[row][1], f"{title}: food held in the world", "food held (nights' meals, all stores and hands)", row == 1)
        for ax in axes[row]:
            ax.axvline(59 if row == 0 else 49, color=MUTED, lw=0.8, ls=":")
    legend(fig)
    fig.suptitle("Fallowmere and the Scattering carried on to day 100, so far (seed 2311, one run each; dotted line: where the "
                 "runs stopped before)", x=0.01, ha="left", fontsize=11.5, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(os.path.join(HERE, "ext100_pop_food.png"), dpi=150)
    plt.close(fig)

    fig, axes = plt.subplots(2, 3, figsize=(16, 9.6))
    for row, (title, arms) in enumerate(WORLDS.items()):
        for col, (key, name) in enumerate((("births", "births"), ("deaths", "deaths, all causes"), ("hunger", "deaths of hunger"))):
            ax = axes[row][col]
            for run, model, ver in arms:
                D = data[run]
                line(ax, D, run, model, ver, D[key][: len(D["day"])])
            style(ax, f"{title.split(' (')[0]}: {name}, running total", name, row == 1)
            ax.axvline(59 if row == 0 else 49, color=MUTED, lw=0.8, ls=":")
    legend(fig)
    fig.suptitle("Births and deaths, carried on to day 100 so far (seed 2311, one run each)", x=0.01, ha="left", fontsize=11.5,
                 color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(os.path.join(HERE, "ext100_life.png"), dpi=150)
    plt.close(fig)

    fig, axes = plt.subplots(2, 2, figsize=(15, 9.6))
    rows = []
    for row, (title, arms) in enumerate(WORLDS.items()):
        for run, model, ver in arms:
            D = data[run]
            pd, ms, cum_pd, rate = 0, 0, [], []
            for a, m in zip(D["alive"], D["missed"]):
                pd += a
                ms += m
                cum_pd.append(pd)
                rate.append(10 * ms / pd if pd else 0)
            line(axes[row][0], D, run, model, ver, cum_pd)
            k = next((i for i, v in enumerate(cum_pd) if v >= 50), 0)       # the first days' rate is a few people's noise
            line(axes[row][1], D, run, model, ver, rate[k:], D["day"][k:])
            rows.append((title.split(" (")[0], f"{model} {ver}", D["day"][-1], D["alive"][-1], pd, round(10 * ms / pd, 2),
                         D["births"][-1], D["deaths"][-1], D["hunger"][-1], D["food"][-1], D.get("died_out")))
        style(axes[row][0], f"{title.split(' (')[0]}: person-days lived, running total", "person-days", row == 1)
        style(axes[row][1], f"{title.split(' (')[0]}: missed meals per 10 person-days, running", "per 10 person-days", row == 1)
        for ax in axes[row]:
            ax.axvline(59 if row == 0 else 49, color=MUTED, lw=0.8, ls=":")
    legend(fig)
    fig.suptitle("Person-days lived and hunger, carried on to day 100 so far (seed 2311, one run each)", x=0.01, ha="left",
                 fontsize=11.5, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(os.path.join(HERE, "ext100_hunger.png"), dpi=150)
    plt.close(fig)
    print("world | run | day | alive | person-days | missed per 10 | births | deaths | of hunger | food | died out")
    for r in rows:
        print(" | ".join(str(x) for x in r))


if __name__ == "__main__":
    main(cached="--cached" in sys.argv)
