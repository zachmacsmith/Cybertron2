"""The monoculture runs' population change split into its two flows (Zach, 12 Dec: "split the change in populations over time for
models into births (/ tries) over time and deaths over time. Does they differ between models?"). For each world and model (the 5.5
models; a model with repeats drawn as the mean of its runs with their range), running totals by day of: tries for a child (a
person's day with a try in their plan, turns.jsonl), conceptions and births (days.jsonl life), deaths from starvation and deaths of
every other cause (the last checkpoint's people: day and cause). Founders + births - deaths = the living, checked for every run.
Rates per 100 person-days go to births_deaths.md.

    python3 docs/review/39_monoculture/births_deaths.py [/home/user/mono1]
"""
import json
import os
import sqlite3
import sys
import zlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from runs_compare import HAIKU, OPUS, SEEDS, SONNET  # noqa: E402

WORLDS = [("Fallowmere", "m1b", 59), ("The Scattering", "m5", 49)]
MODELS = [("opus55", "Opus 5.5", OPUS), ("sonnet55", "Sonnet 5.5", SONNET), ("haiku55", "Haiku 5.5", HAIKU)]
KEYS = [("tries", "Tries for a child (a person's day with a try)"), ("conceived", "Conceptions"), ("births", "Births"),
        ("starved", "Deaths from starvation"), ("other", "Deaths of other causes (illness, fever, old age, beasts)")]


def run_series(run, last):
    turns = os.path.join(run, "turns.jsonl")
    daysf = [json.loads(l) for l in open(os.path.join(run, "days.jsonl"))]
    end = min(last, daysf[-1]["day"])
    s = {k: np.zeros(last + 1) for k, _ in KEYS}
    s["alive"] = np.zeros(last + 1)
    seen = set()
    for line in open(turns):
        t = json.loads(line)
        if t["day"] <= end and (t["agent"], t["day"]) not in seen and \
                any(isinstance(a, dict) and a.get("do") == "try" for a in t.get("plan") or []):
            seen.add((t["agent"], t["day"]))
            s["tries"][t["day"]] += 1
    for d in daysf:
        if d["day"] <= end:
            life = d.get("life") or {}
            s["conceived"][d["day"]] += len(life.get("conceived") or [])
            s["births"][d["day"]] += len(life.get("births") or [])
    db = sqlite3.connect(os.path.join(run, "run.db"))
    z = db.execute("select z from checkpoints order by rowid desc limit 1").fetchone()[0]
    P = json.loads(zlib.decompress(z))["world"]["people"]
    founders = sum(1 for p in P.values() if not p.get("parents") and (p.get("born") or 0) <= 0)
    for p in P.values():
        b = p.get("born") or 0
        died = p.get("died") if not p.get("alive", True) else None
        if died is not None and died <= end:
            s["starved" if p.get("cause") == "starvation" else "other"][died] += 1
        for t in range(max(0, b), (died if died is not None else end + 1)):
            if t <= end:
                s["alive"][t] += 1
    alive_end = sum(1 for p in P.values() if p.get("alive", True))
    n_born, n_dead = len([p for p in P.values() if p.get("parents")]), len([p for p in P.values() if not p.get("alive", True)])
    assert founders + n_born - n_dead == alive_end, (run, founders, n_born, n_dead, alive_end)
    out = {k: np.cumsum(s[k]) for k, _ in KEYS}
    for k in out:
        out[k][end + 1:] = np.nan if alive_end else out[k][end]               # a died-out run holds its totals; a stopped one ends
    out["pdays"] = float(s["alive"][:end + 1].sum())
    out["end"] = end
    out["founders"] = founders
    return out


def runs_for(w, m):
    base = f"{w}_{m}"
    return [base] + SEEDS.get(base, [])


def main(root="/home/user/mono1"):
    fig, axes = plt.subplots(len(WORLDS), len(KEYS), figsize=(20, 8.6), sharex="row")
    table = []
    for row, (wname, w, last) in enumerate(WORLDS):
        for m, lab, col in MODELS:
            series = [run_series(os.path.join(root, r), last) for r in runs_for(w, m) if os.path.exists(os.path.join(root, r, "run.db"))]
            if not series:
                continue
            x = np.arange(last + 1)
            for c, (key, title) in enumerate(KEYS):
                ax = axes[row][c]
                Y = np.vstack([s[key] for s in series])
                mean = np.nanmean(Y, axis=0)
                ax.plot(x, mean, color=col, lw=2, label=f"{lab} ({len(series)} run{'s' if len(series) > 1 else ''})")
                if len(series) > 1:
                    ax.fill_between(x, np.nanmin(Y, axis=0), np.nanmax(Y, axis=0), color=col, alpha=0.13, lw=0)
                ok = ~np.isnan(mean)
                ax.annotate(f"{mean[ok][-1]:.1f}".replace(".0", ""), (x[ok][-1], mean[ok][-1]), xytext=(3, 0), textcoords="offset points", fontsize=7.5,
                            va="center", color="#333")
                if row == 0:
                    ax.set_title(title, loc="left", fontsize=9)
            pd = [s["pdays"] for s in series]
            rate = lambda k: [100 * s[k][s["end"]] / s["pdays"] for s in series]
            table.append((wname, lab, len(series), np.mean(pd) / series[0]["founders"] / (last + 1),
                          *[(np.mean(rate(k)), np.std(rate(k), ddof=1) if len(series) > 1 else float("nan")) for k, _ in KEYS],
                          np.mean([s["conceived"][s["end"]] / max(1, s["tries"][s["end"]]) for s in series])))
        axes[row][0].set_ylabel(f"{wname}\nrunning total", fontsize=9)
        for ax in axes[row]:
            ax.set_xlim(0, last + 4)
            ax.set_ylim(bottom=0)
            ax.grid(axis="y", color="#e6e6e6", lw=0.8)
            for sp in ("top", "right"):
                ax.spines[sp].set_visible(False)
            ax.tick_params(labelsize=7.5, colors="#555")
        axes[row][0].legend(frameon=False, fontsize=8, loc="upper left")
    for ax in axes[-1]:
        ax.set_xlabel("day", fontsize=8)
    fig.suptitle("The monocultures' population change split into births and deaths, by model (line: mean of the runs; band: their range; "
                 "a run that died out keeps its totals)", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    out = os.path.join(HERE, "births_deaths.png")
    fig.savefig(out, dpi=150)
    with open(os.path.join(HERE, "births_deaths.md"), "w") as f:
        f.write("# Births and deaths by model, the monocultures\n\nWritten by births_deaths.py. Rates per 100 person-days over each "
                "run's window, mean (SD across runs) for a model with repeats. pd/fd: person-days per founder-day.\n\n")
        f.write("| World | Model | Runs | pd/fd | Tries | Conceptions | Births | Starvation deaths | Other deaths | Conceptions per try |\n")
        f.write("|---|---|---|---|---|---|---|---|---|---|\n")
        for r in table:
            cells = [f"{m:.2f}" + (f" ({s:.2f})" if s == s else "") for m, s in r[4:9]]
            f.write(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]:.2f} | " + " | ".join(cells) + f" | {r[9]:.2f} |\n")
    print(out)
    print(open(os.path.join(HERE, "births_deaths.md")).read())


if __name__ == "__main__":
    main(*sys.argv[1:2])
