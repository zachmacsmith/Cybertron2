"""The Scattering's all-one-model runs to the furthest day every run has reached, against the model's Epoch Capabilities Index, with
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

NEW = {"m5_opus56": ("Opus 5.6", "#0d6e4c"), "m5_sonnet56": ("Sonnet 5.6", "#a8431a")}
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"


def pdays(pop, D):
    p = dict(zip(*pop))
    return sum(p.get(t, 0) for t in range(D + 1))


def data():
    """Day D, the ECI and its intervals, the six older models' measures at D (old) and the two 5.6 runs' (nw)."""
    eci = json.load(open(os.path.join(HERE, "eci_measures.json")))
    E, CI = eci["eci"], eci["eci_ci"]
    sa = json.load(open(os.path.join(HERE, "scattering_all_models.json")))
    seeds = json.load(open(os.path.join(HERE, "seed_series.json")))
    new = json.load(open(os.path.join(HERE, "runs_56.json")))
    hung = json.load(open(os.path.join(HERE, "all_hunger.json")))["The Scattering (16 founders), days 0 to 49"]
    D = min(new[r]["pop"][0][-1] for r in NEW)

    old = {}
    for m in E:
        runs = [sa[m]["pop"]] + [seeds[k]["pop"] for k in sorted(seeds) if k.startswith(f"m5_{m}_s")]
        vals = [pdays(p, D) for p in runs]
        c = [v for v in hung[LABEL[m]]["C"][: D + 1] if v == v]
        old[m] = {"pd": st.mean(vals), "sd": st.stdev(vals) if len(vals) > 1 else 0, "runs": vals, "missed": c[-1], "n": len(vals)}
    nw = {}
    for r in NEW:
        days, _, c = series_56(r)
        nw[r] = {"pd": pdays(new[r]["pop"], D), "missed": c[min(D, len(c) - 1)]}
    return D, E, CI, old, nw


def main():
    D, E, CI, old, nw = data()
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
        ax.set_title(f"{title}\nr = {r:.2f} over the six older models", loc="left", fontsize=10, color=INK)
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
    fig.suptitle(f"The Scattering, all one model, to day {D} (the furthest day every run has reached)", x=0.01, ha="left",
                 fontsize=12, color=INK)
    fig.tight_layout()
    out = os.path.join(HERE, "eci_56.png")
    fig.savefig(out, dpi=150)
    print(out)


if __name__ == "__main__":
    main()
