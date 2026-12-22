"""The all-one-model runs (the Scattering, or Fallowmere with `fallowmere`) to the furthest day every run has reached, against the model's Epoch Capabilities Index, with
the two 5.6 runs added (Zach, 22 Dec: "Looking at the furthest point where all models got in the scattering, what if you plot the new
5.6 person days lived and missed meals per 10 against the eci scores. Ignore the household head ones do just the all one model runs").

Day D is the last day of the shortest run still going (all Opus 5.6, paused at the five-hour window). A run that died out before D
counts 0 people after its end, and keeps the hunger rate it had when it died out.
Left: person-days lived over days 0 to D (people alive each day, summed). Right: missed meals so far per 10 person-days so far at D
(seed_hunger.py's form C; the older runs from all_hunger.json, the 5.6 runs from their days.jsonl).
Haiku 5.5 (six runs) and Sonnet 5.5 (three): the mean; for person-days a bar of ± one standard deviation of the runs (hunger keeps
only the mean). ECI and its 95% intervals: eci_measures.json (Epoch AI, as Zach copied it on 29 Nov). Epoch had published no ECI
for Opus 5.6 or Sonnet 5.6 on 22 Dec, so the 5.6 runs stand in a strip to the right, not on the ECI axis; a dotted line carries
each across, and the ECI where it meets the fitted line of the six older models is printed (an extrapolation, read as such).

    python3 docs/review/39_monoculture/eci_56.py
"""
import json
import os
import statistics as st
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from eci_missed import COLOUR, LABEL  # noqa: E402
from runs_56_vs_55_hunger import series_56  # noqa: E402

NEW = {"opus56": ("Opus 5.6", "#0d6e4c"), "sonnet56": ("Sonnet 5.6", "#a8431a")}
# The worlds (Zach, 22 Dec: "What if you do the same for fallowmere tho?"). Fallowmere had only the three 5.5 models run alone.
WORLDS = {"scattering": {"name": "The Scattering", "prefix": "m5", "hunger": "The Scattering (16 founders), days 0 to 49", "file": ""},
          "fallowmere": {"name": "Fallowmere", "prefix": "m1b", "hunger": "Fallowmere (12 founders), days 0 to 59", "file": "_fallowmere"}}
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"


def pdays(pop, D):
    p = dict(zip(*pop))
    return sum(p.get(t, 0) for t in range(D + 1))


def data(world="scattering"):
    """Day D, the ECI and its intervals (older models run alone in the world only), their measures at D (old) and the two 5.6
    runs' (nw, keyed opus56 and sonnet56)."""
    W = WORLDS[world]
    eci = json.load(open(os.path.join(HERE, "eci_measures.json")))
    E, CI = eci["eci"], eci["eci_ci"]
    if world == "scattering":
        sa = json.load(open(os.path.join(HERE, "scattering_all_models.json")))
        base = {m: sa[m]["pop"] for m in sa}
    else:
        rc = json.load(open(os.path.join(HERE, "runs_compare.json")))
        base = {m: rc[f"m1b_{m}"]["pop"] for m in E if f"m1b_{m}" in rc}
    E = {m: v for m, v in E.items() if m in base}
    seeds = json.load(open(os.path.join(HERE, "seed_series.json")))
    new = json.load(open(os.path.join(HERE, "runs_56.json")))
    hung = json.load(open(os.path.join(HERE, "all_hunger.json")))[W["hunger"]]
    D = min(new[f"{W['prefix']}_{r}"]["pop"][0][-1] for r in NEW)

    old = {}
    for m in E:
        runs = [base[m]] + [seeds[k]["pop"] for k in sorted(seeds) if k.startswith(f"{W['prefix']}_{m}_s")]
        vals = [pdays(p, D) for p in runs]
        c = [v for v in hung[LABEL[m]]["C"][: D + 1] if v == v]
        old[m] = {"pd": st.mean(vals), "sd": st.stdev(vals) if len(vals) > 1 else 0, "runs": vals, "missed": c[-1], "n": len(vals)}
    nw = {}
    for r in NEW:
        run = f"{W['prefix']}_{r}"
        days, _, c = series_56(run)
        nw[r] = {"pd": pdays(new[run]["pop"], D), "missed": c[min(D, len(c) - 1)]}
    return D, E, CI, old, nw


def main(world="scattering"):
    D, E, CI, old, nw = data(world)
    W = WORLDS[world]
    xs = np.array([E[m] for m in E], float)
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.6))
    fig.patch.set_facecolor("white")
    strip = max(xs) + 6
    print(f"day {D}\nmodel | ECI | person-days 0-{D} | missed per 10 person-days at {D}")
    for ax, key, title in ((axes[0], "pd", f"Person-days lived, days 0 to {D}"),
                           (axes[1], "missed", f"Missed meals so far per 10 person-days so far, at day {D}  (lower is better)")):
        ys = np.array([old[m][key] for m in E], float)
        k, b = np.polyfit(xs, ys, 1)
        r = np.corrcoef(xs, ys)[0, 1]
        gx = np.array([min(xs) - 2, strip - 2])
        ax.plot(gx, k * gx + b, color=MUTED, lw=1, ls=(0, (5, 3)), zorder=1)
        for m in E:
            o = old[m]
            ax.errorbar(E[m], o[key], xerr=[[E[m] - CI[m][0]], [CI[m][1] - E[m]]],
                        yerr=o["sd"] if key == "pd" and o["n"] > 1 else None, fmt="o", ms=8, color=COLOUR[m], ecolor=COLOUR[m],
                        elinewidth=1.2, capsize=3, mec="white", mew=1.5, zorder=3)
            below = key == "pd" and m == "opus55"  # keeps clear of Sonnet 5.5, a point beside it
            ax.annotate(LABEL[m] + (f" (mean of {o['n']})" if o["n"] > 1 else ""), (E[m], o[key]), textcoords="offset points",
                        xytext=(-7 if key == "pd" and m == "sonnet55" else 7, -14 if below else 6),
                        ha="right" if key == "pd" and m == "sonnet55" else "left", fontsize=8.5, color=INK)
        for i, (run, (lab, col)) in enumerate(NEW.items()):
            y = nw[run][key]
            ax.axhline(y, color=col, lw=1, ls=":", alpha=0.8, zorder=1)
            ax.plot(strip, y, "D", ms=9, color=col, mec="white", mew=1.5, zorder=4)
            ax.annotate(lab, (strip, y), textcoords="offset points", xytext=(10, -3), ha="left", fontsize=9, color=INK,
                        fontweight="bold")
            implied = (y - b) / k
            print(f"  {lab} | not published | {nw[run]['pd'] if key == 'pd' else '':} {'' if key == 'pd' else round(y, 2)}"
                  f" | on the older models' line: ECI {implied:.0f}")
        ax.axvline(strip - 3, color=GRID, lw=1)
        ax.set_xlim(min(xs) - 4, strip + 9)
        ticks = [t for t in range(140, int(strip) - 2, 5)]
        ax.set_xticks(ticks + [strip], [str(t) for t in ticks] + ["5.6:\nno ECI yet"])
        ax.set_title(f"{title}\nr = {r:.2f} over the {len(E)} older models", loc="left", fontsize=10, color=INK)
        ax.set_xlabel("Epoch Capabilities Index (95% interval)", fontsize=9, color=MUTED)
        ax.grid(color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=MUTED, labelsize=8.5)
    for m in E:
        print(f"{LABEL[m]} | {E[m]} | {old[m]['pd']:.0f}" + (f" ± {old[m]['sd']:.0f} ({old[m]['n']} runs)" if old[m]["n"] > 1 else "")
              + f" | {old[m]['missed']:.2f}")
    for r, (lab, _) in NEW.items():
        print(f"{lab} | - | {nw[r]['pd']} | {nw[r]['missed']:.2f}")
    fig.suptitle(f"{W['name']}, all one model, to day {D} (the furthest day every run has reached)", x=0.01, ha="left",
                 fontsize=12, color=INK)
    fig.tight_layout()
    out = os.path.join(HERE, f"eci_56{W['file']}.png")
    fig.savefig(out, dpi=150)
    print(out)


def implied(world="scattering"):
    """The same chart with each 5.6 run placed at the ECI its own measure implies (Zach, 22 Dec: "the normal chart but their x
    position is determined by their predicted scores"): the x where the older models' fitted line reaches the run's value, so the
    run sits on the line, one x for each measure. Writes eci_56_implied[_fallowmere].png."""
    D, E, CI, old, nw = data(world)
    W = WORLDS[world]
    xs = np.array([E[m] for m in E], float)
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.6))
    fig.patch.set_facecolor("white")
    for ax, key, title in ((axes[0], "pd", f"Person-days lived, days 0 to {D}"),
                           (axes[1], "missed", f"Missed meals so far per 10 person-days so far, at day {D}  (lower is better)")):
        ys = np.array([old[m][key] for m in E], float)
        k, b = np.polyfit(xs, ys, 1)
        r = np.corrcoef(xs, ys)[0, 1]
        at = {run: (nw[run][key] - b) / k for run in NEW}
        lo, hi = min(min(xs), *at.values()) - 2, max(max(xs), *at.values()) + 2
        gx = np.array([lo, hi])
        ax.plot(gx, k * gx + b, color=MUTED, lw=1, ls=(0, (5, 3)), zorder=1)
        for m in E:
            o = old[m]
            ax.errorbar(E[m], o[key], xerr=[[E[m] - CI[m][0]], [CI[m][1] - E[m]]],
                        yerr=o["sd"] if key == "pd" and o["n"] > 1 else None, fmt="o", ms=8, color=COLOUR[m], ecolor=COLOUR[m],
                        elinewidth=1.2, capsize=3, mec="white", mew=1.5, zorder=3)
            left = m == "sonnet55" and (key == "pd" or world == "fallowmere")
            ax.annotate(LABEL[m] + (f" (mean of {o['n']})" if o["n"] > 1 else ""), (E[m], o[key]), textcoords="offset points",
                        xytext=(-7 if left else 7, -14 if key == "pd" and m == "opus55" else 6), ha="right" if left else "left",
                        fontsize=8.5, color=INK)
        for run, (lab, col) in NEW.items():
            ax.plot(at[run], nw[run][key], "D", ms=9, color=col, mec="white", mew=1.5, zorder=4)
            ax.annotate(f"{lab}: ECI {at[run]:.0f} implied", (at[run], nw[run][key]), textcoords="offset points", xytext=(9, -3),
                        fontsize=9, color=INK, fontweight="bold")
        ax.set_xlim(lo - 1, hi + 9)
        ax.set_title(f"{title}\nline and r = {r:.2f} over the {len(E)} older models; 5.6 runs (diamonds) placed on the line "
                     f"at their value", loc="left", fontsize=9.5, color=INK)
        ax.set_xlabel("Epoch Capabilities Index (older models: published, 95% interval; 5.6: implied by the line)", fontsize=9,
                      color=MUTED)
        ax.grid(color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=MUTED, labelsize=8.5)
        print(f"{W['name']} {key}: " + ", ".join(f"{NEW[r][0]} {nw[r][key]:.2f} -> ECI {at[r]:.1f}" for r in NEW))
    fig.suptitle(f"{W['name']}, all one model, to day {D}: the 5.6 runs at the ECI their result implies", x=0.01, ha="left",
                 fontsize=12, color=INK)
    fig.tight_layout()
    out = os.path.join(HERE, f"eci_56_implied{W['file']}.png")
    fig.savefig(out, dpi=150)
    print(out)


if __name__ == "__main__":
    if sys.argv[1:2] == ["implied"]:
        implied(*sys.argv[2:])
    else:
        main(*sys.argv[1:])
