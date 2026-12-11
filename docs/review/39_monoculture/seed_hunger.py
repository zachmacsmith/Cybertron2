"""Missed meals over time in the Scattering, Haiku 5.5 (six runs) against Sonnet 5.5 (three), every run faint and each model's mean
bold (Zach, 11 Dec: "a chart that shows missed meals over time ... a sliding window or ... cumulative missed meals per person-days ...
play around with different charts and compare"). Four ways of drawing it, side by side (seed_hunger_compare.png):

  A. each day's missed meals per 10 people alive (raw);
  B. a trailing 7-day window: missed meals in the window per 10 person-days in it;
  C. cumulative: missed meals so far per 10 person-days so far;
  D. cumulative count of missed meals (not per person).

Each run's line ends on its last day, with a ring on the day its population died out. A run's daily and 7-day rates are undefined
once it has died out, so it leaves those means then; in the cumulative means it keeps its final value (so the mean is not biased
toward the survivors); a mean is drawn while at least half its runs are going,
and only to the last day every run has reached. Missed meals and people alive are read from each run's days.jsonl (missed, ate, slept,
deaths), as intermediate_measures.py does. --pooled draws the means as the runs pooled (seed_hunger_compare_pooled.png). The forms
kept: B and C side by side (seed_hunger_scattering.png); A is too jagged to read, D is not per person, so a model with more people
misses more meals for that alone; in A and B the mean leaves out a run on days it has fewer than MIN_PEOPLE alive.

    python3 docs/review/39_monoculture/seed_hunger.py [/home/user/mono1]
"""
import json
import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
LAST = 49
WINDOW = 7
INK, MUTED = "#333333", "#777777"
MODELS = {"haiku55": ("Haiku 5.5", "#2a78d6", "#9ec3ee", ["m5_haiku55"] + [f"m5_haiku55_s{s}" for s in range(2312, 2317)]),
          "sonnet55": ("Sonnet 5.5", "#eb6834", "#f6b99d", ["m5_sonnet55", "m5_sonnet55_s2312", "m5_sonnet55_s2313"])}


def daily(root, run):
    """Per day up to LAST: (people alive that night, meals missed). Stops at the run's last day."""
    out = []
    for line in open(os.path.join(root, run, "days.jsonl")):
        d = json.loads(line)
        if d["day"] > LAST:
            break
        alive = len(set(d.get("ate") or {}) | set(d.get("slept") or {}))
        if alive == 0:
            break
        out.append((alive, len(d.get("missed") or [])))
    return out


def died_out(root, run):
    """The day the run's last person died, within days 0 to LAST, or None."""
    last = None
    for line in open(os.path.join(root, run, "days.jsonl")):
        d = json.loads(line)
        if d["day"] > LAST:
            break
        last = d
    if last and not (set(last.get("ate") or {}) | set(last.get("slept") or {})) - set(last.get("deaths") or []):
        return last["day"]
    return None


def forms(rows, dead=None):
    nan = float("nan")
    a = [10 * m / p for p, m in rows]
    b = []
    for t in range(len(rows)):
        w = rows[max(0, t - WINDOW + 1):t + 1]
        b.append(10 * sum(m for _, m in w) / sum(p for p, _ in w))
    c, sp, sm = [], 0, 0
    for p, m in rows:
        sp += p
        sm += m
        c.append(10 * sm / sp)
    d, sm = [], 0
    for _, m in rows:
        sm += m
        d.append(sm)
    pad = lambda s: s + [nan] * (LAST + 1 - len(s))  # noqa: E731
    hold = lambda s: s + [s[-1] if s else nan] * (LAST + 1 - len(s))  # noqa: E731
    # C and D are over a run's whole life, so a run that has died out keeps its final value (leaving the mean would bias it toward
    # the survivors); A and B are rates of the day, undefined once no one is alive.
    # Drawn, every line ends where the run does ("C_", "D_"), with a ring on the day a population died out (`dead`; Zach, 11 Dec:
    # "add a little circle on that day and end the line there ... extending it really is misleading").
    return {"A": pad(a), "B": pad(b), "C": hold(c), "D": hold(d), "C_": pad(c), "D_": pad(d), "P": pad([p for p, _ in rows]),
            "dead": len(rows) - 1 if dead is not None else None}


def run_line(ax, f, key, col, lw=1.0, alpha=0.85, ring=26):
    """One run's line, ended where the run ends, with a ring on the day its population died out."""
    y = f[key + "_"] if key in "CD" else f[key]
    ax.plot(range(LAST + 1), y, color=col, lw=lw, alpha=alpha)
    if f["dead"] is not None and not math.isnan(y[f["dead"]]):
        ax.scatter([f["dead"]], [y[f["dead"]]], s=ring, facecolor="white", edgecolor=col, linewidth=1.3, zorder=5,
                   alpha=min(1, alpha + 0.15))


def ring_handle(col="#555555"):
    from matplotlib.lines import Line2D  # noqa: E402
    return Line2D([], [], ls="none", marker="o", ms=6, mfc="white", mec=col, mew=1.3, label="the day a population died out")


MIN_PEOPLE = 4


def mean(series, need, reach, people=None, alive=None):
    """The mean over runs with a value on day t, while at least `need` have one; with `people`, a run counts only on days it has at
    least MIN_PEOPLE alive (a rate over one or two people swings from 0 to 10 on one meal)."""
    out = []
    for t in range(reach + 1):
        v = [s[t] for i, s in enumerate(series) if not math.isnan(s[t]) and (people is None or people[i][t] >= MIN_PEOPLE)]
        going = len(v) if alive is None else sum(1 for a in alive if not math.isnan(a[t]))   # cumulative: count the runs still alive
        out.append(sum(v) / len(v) if v and going >= need else float("nan"))
    return out


def pooled(allrows, reach):
    """The model's runs taken together: each day's (people alive, meals missed) summed over the runs still going, then the same four
    forms. Small runs weigh by their people, so a lone survivor's missed meal does not swing the line."""
    tot = []
    for t in range(reach + 1):
        live = [r[t] for r in allrows if t < len(r)]
        if not live:
            break
        tot.append((sum(p for p, _ in live), sum(m for _, m in live)))
    return forms(tot)


def load(root):
    data = {}
    for model, (name, col, pale, runs) in MODELS.items():
        rows = {r: daily(root, r) for r in runs if os.path.exists(os.path.join(root, r, "days.jsonl"))}
        last = {r: len(v) - 1 for r, v in rows.items()}
        going = []
        for r in rows:                                                     # a run still going: its journal ends before LAST, people alive
            days = [json.loads(x) for x in open(os.path.join(root, r, "days.jsonl"))]
            end = days[-1]
            if end["day"] < LAST and (set(end.get("ate") or {}) | set(end.get("slept") or {})) - set(end.get("deaths") or []):
                going.append(r)
        reach = min([last[r] for r in going] or [LAST])
        data[model] = {"forms": {r: forms(v, died_out(root, r)) for r, v in rows.items()}, "reach": reach, "going": going, "n": len(rows),
                       "pooled": pooled(list(rows.values()), reach)}
    return data


TITLES = {"A": "A. Each day: missed meals per 10 people alive", "B": f"B. Trailing {WINDOW}-day window: missed meals per 10 person-days",
          "C": "C. Cumulative: missed meals so far per 10 person-days so far", "D": "D. Cumulative count of missed meals (not per person)"}


POOL = False


def panel(ax, data, key):
    for model, (name, col, pale, _) in MODELS.items():
        m = data[model]
        series = [f[key] for f in m["forms"].values()]
        for f in m["forms"].values():
            run_line(ax, f, key, pale)
        people = [f["P"] for f in m["forms"].values()] if key in "AB" else None
        alive = [f["P"] for f in m["forms"].values()] if key in "CD" else None
        line = m["pooled"][key][:m["reach"] + 1] if POOL else mean(series, (m["n"] + 1) // 2, m["reach"], people, alive)
        ax.plot(range(len(line)), line, color=col, lw=2.6, solid_capstyle="round")
    ax.set_xlim(0, LAST + 1)
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", color="#ececec", lw=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#bbb")
    ax.tick_params(labelsize=7.5, colors="#555")
    ax.set_xlabel("day", fontsize=8, color=INK)
    ax.set_title(TITLES[key], loc="left", fontsize=9.5, color=INK)


def legend(fig, data, y):
    h = []
    for model, (name, col, pale, _) in MODELS.items():
        m = data[model]
        extra = f" ({len(m['going'])} still running, mean to day {m['reach']})" if m["going"] else ""
        h += [Line2D([], [], color=col, lw=2.6, label=f"{name}: mean of {m['n']} runs{extra}"),
              Line2D([], [], color=pale, lw=1.2, label=f"{name}: each run")]
    h.append(ring_handle())
    fig.legend(handles=h, loc="upper center", ncol=2, frameon=False, fontsize=8.5, bbox_to_anchor=(0.5, y))


def main(root="/home/user/mono1"):
    data = load(root)
    fig, axes = plt.subplots(2, 2, figsize=(14, 9))
    for ax, key in zip(axes.flat, "ABCD"):
        panel(ax, data, key)
    legend(fig, data, 0.955)
    fig.suptitle("The Scattering: missed meals over time, Haiku 5.5 against Sonnet 5.5, four ways of drawing it"
                 + (" (bold: the runs pooled)" if POOL else " (bold: the mean of the runs)"), x=0.01, ha="left",
                 fontsize=11.5, color=INK)
    fig.text(0.01, 0.01, "A run leaves the mean once it has died out; a mean is drawn while at least half its runs are going.",
             fontsize=7, color=MUTED)
    fig.tight_layout(rect=(0, 0.02, 1, 0.9))
    fig.savefig(os.path.join(HERE, "seed_hunger_compare_pooled.png" if POOL else "seed_hunger_compare.png"), dpi=150)
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.4))
    for ax, key in zip(axes, ("B", "C")):
        panel(ax, data, key)
    axes[0].set_title(f"When: missed meals per 10 person-days over the last {WINDOW} days", loc="left", fontsize=10, color=INK)
    axes[1].set_title("How much so far: missed meals per 10 person-days since day 0", loc="left", fontsize=10, color=INK)
    legend(fig, data, 0.93)
    fig.suptitle("The Scattering: hunger over time, Haiku 5.5 against Sonnet 5.5, every run faint, means bold", x=0.01, ha="left",
                 fontsize=11.5, color=INK)
    fig.text(0.01, 0.01, f"A run leaves the mean once it has died out; a mean is drawn while at least half its runs are going (left: "
             f"and have at least {MIN_PEOPLE} people alive). The right panel's last value is the run's whole-run missed-meals figure.",
             fontsize=7, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 0.84))
    fig.savefig(os.path.join(HERE, "seed_hunger_scattering.png"), dpi=150)
    print("drawn")


if __name__ == "__main__":
    POOL = "--pooled" in sys.argv
    main(*[a for a in sys.argv[1:] if a != "--pooled"])
