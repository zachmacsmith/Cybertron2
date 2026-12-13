"""Narrowdale, runs 9 and 10 (Fable heads against Opus heads): food held and people alive by household, each dawn; and food taken in
by source for runs 7 to 10 (from narrowdale_links.json). Zach, 13 Dec: "Also make the food distribution into a chart not a table".

    python3 docs/review/40_bicultural/household_food.py [/home/user/mono1]

Writes narrowdale_household_food.png and narrowdale_food_by_source.png.
"""
import collections
import json
import os
import sqlite3
import sys
import zlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import food_sources as F  # noqa: E402
import links as L  # noqa: E402
import marchwater_charts as M  # noqa: E402

ROOT = sys.argv[1] if len(sys.argv) > 1 else "/home/user/mono1"
HUES = ["#2a78d6", "#c9a227", "#c62828"]          # one per household within a people, in PEOPLES order


def by_household(run):
    """Each dawn: food held (as marchwater_charts.series: goods in members' hands and in the buildings a household holds) and members
    alive, by household (institution membership that dawn)."""
    db = sqlite3.connect(f"file:{run}/run.db?mode=ro", uri=True)
    dawns = {}
    for step, att in db.execute("select step, attempt from checkpoints where step like '%.dawn' order by rowid"):
        dawns[int(step[1:].split(".")[0])] = (step, att)
    out = collections.defaultdict(lambda: {"day": [], "food": [], "alive": []})
    for day in sorted(dawns):
        w = json.loads(zlib.decompress(db.execute("select z from checkpoints where step=? and attempt=?", dawns[day]).fetchone()[0]))["world"]
        hh_of = {m: iid for iid, i in w["institutions"].items() if i.get("kind") == "household" for m in i.get("members") or []}
        bhh = {}
        for c in (w.get("claims") or {}).values():
            t = c.get("thing") or []
            if len(t) == 2 and t[0] == "building" and c.get("grounds") not in ("granted", "disputed") and c.get("claimant") in w["institutions"]:
                if c.get("until") is None or c["until"] >= w.get("day", 0):
                    bhh.setdefault(t[1], c["claimant"])
        food, alive = collections.Counter(), collections.Counter()
        for c in w["containers"].values():
            if c.get("kind") == "carcass":
                continue
            h = hh_of.get(c.get("of")) if c.get("kind") == "hands" else bhh.get(c.get("of"))
            if h:
                food[h] += sum(M.FOOD.get(i, 0.0) * float(q or 0) for i, q in (c.get("goods") or {}).items())
        for n, x in w["people"].items():
            if x.get("alive") and hh_of.get(n):
                alive[hh_of[n]] += 1
        for h in L.PEOPLE_OF:
            out[h]["day"].append(day)
            out[h]["food"].append(round(food[h], 1))
            out[h]["alive"].append(alive[h])
    return out


def style(ax, xmax):
    ax.yaxis.set_major_locator(MaxNLocator(integer=True, nbins=5))
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(labelsize=7.5, colors="#555")
    ax.set_xlim(0, xmax)
    ax.set_ylim(bottom=0)


def household_chart():
    pair = ["run 9", "run 10"]
    data = {k: by_household(os.path.join(ROOT, L.RUNS[k][0])) for k in pair}
    xmax = max(data[k]["Smith"]["day"][-1] for k in pair) + 9
    fig, axes = plt.subplots(4, 2, figsize=(13, 12), sharex=True)
    for r, k in enumerate(pair):
        for col, (p, hhs) in enumerate(L.PEOPLES.items()):
            for row, key in ((2 * r, "food"), (2 * r + 1, "alive")):
                ax = axes[row][col]
                used = collections.Counter()
                for hue, h in zip(HUES, hhs):
                    s = data[k][h]
                    ax.plot(s["day"], s[key], color=hue, lw=2, label=f"{h}s")
                    v = s[key][-1]
                    if v > 0:                                                  # an empty household is read from its line at 0
                        near = sum(n for u, n in used.items() if abs(u - v) < (2 if key == "food" else 0.5))
                        ax.annotate(f"{h}s {v:.0f}", (s["day"][-1], v), xytext=(4, 9 * near), textcoords="offset points",
                                    fontsize=7.5, color="#333", va="center")
                        used[v] += 1
                ax.set_title(f"{k}, {p} ({L.RUNS[k][1][p]}): " + ("food held at dawn (person-day rations)" if key == "food"
                                                                    else "members alive"), fontsize=9.5, loc="left")
                style(ax, xmax)
                ax.legend(fontsize=7, frameon=False, loc="upper right", ncol=3)
                if key == "food":
                    ax.set_ylim(0, ax.get_ylim()[1] * 1.2)
    for ax in axes[-1]:
        ax.set_xlabel("day", fontsize=8)
    fig.suptitle("Narrowdale, Fable heads against Opus heads (runs 9 and 10): food held and members alive, by household", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "narrowdale_household_food.png"), dpi=130)


def source_chart():
    d = json.load(open(os.path.join(HERE, "narrowdale_links.json")))
    end = 8 * ((d["end"] + 1) // 8) - 1
    rows = []
    for k in ("run 9", "run 10", "run 7", "run 8"):
        for p in L.PEOPLES:
            rows.append((f"{k}, {p}: {L.RUNS[k][1][p]}", d["runs"][k]["food"][p]))
    fig, ax = plt.subplots(figsize=(12.5, 5.2))
    y = list(range(len(rows)))[::-1]
    for yi, (lab, f) in zip(y, rows):
        n = max(1, f["person_nights"])
        left = 0.0
        for src in F.SOURCES:
            v = f["by_source"].get(src, 0) / n
            if v > 0:
                ax.barh(yi, v, left=left, color=F.COL[src], height=0.68, edgecolor="white", lw=1.5,
                        label=src if yi == y[0] or src not in ax.get_legend_handles_labels()[1] else None)
            left += v
        ax.annotate(f"{left:.2f}", (left, yi), xytext=(4, 0), textcoords="offset points", fontsize=8, color="#333", va="center")
    handles, labels = ax.get_legend_handles_labels()
    seen = {}
    for h, lab in zip(handles, labels):
        seen.setdefault(lab, h)
    ax.legend([seen[s] for s in F.SOURCES if s in seen], [s for s in F.SOURCES if s in seen], fontsize=7.5, frameon=False,
              loc="center left", bbox_to_anchor=(1.01, 0.5))
    ax.axvline(1.0, color="#999", lw=0.8, ls=":")
    ax.set_yticks(y)
    ax.set_yticklabels([r[0] for r in rows], fontsize=8)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(labelsize=7.5, colors="#555")
    ax.set_xlabel("food taken in a person-night (nights' meals; 1.0, dotted, is what a person eats)", fontsize=8)
    ax.set_title(f"Narrowdale: where each people's food came from, days 0-{end}, by source", fontsize=10, loc="left")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "narrowdale_food_by_source.png"), dpi=130)


if __name__ == "__main__":
    source_chart()
    household_chart()
