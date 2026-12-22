"""Person-days lived and missed meals per 10 person-days over days 0 to 99 for the five models carried on to day 99 (W-232, O-244),
against each model's public release date (Zach, 22 Dec: "Can you chart these against the models release date on x axis").
One run each, seed 2311, numbers from ext100.json (as bars_56.py --ext100). Lines join a model family's 5.5 and 5.6.

Release dates (looked up 22 Dec 2026 from press reports; Anthropic's platform docs for Opus 5.6):
  Opus 5.5 2026-09-22, Sonnet 5.5 2026-09-28, Haiku 5.5 2026-10-07 (one source only), Opus 5.6 and Sonnet 5.6 2026-12-21.

    python3 docs/review/39_monoculture/release_dates_d99.py
"""
import datetime as dt
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from bars_56 import ext100  # noqa: E402
from eci_56 import GRID, INK, MUTED  # noqa: E402

RELEASE = {"Opus 5.5": dt.date(2026, 9, 22), "Sonnet 5.5": dt.date(2026, 9, 28), "Haiku 5.5": dt.date(2026, 10, 7),
           "Opus 5.6": dt.date(2026, 12, 21), "Sonnet 5.6": dt.date(2026, 12, 21)}
FAMILY = (("Opus 5.5", "Opus 5.6"), ("Sonnet 5.5", "Sonnet 5.6"))
NUDGE = {"Opus 5.6": -1.2, "Sonnet 5.6": 1.2}  # presentation only: the two 5.6 models share a date; set 1.2 days apart


def main():
    fig, axes = plt.subplots(2, 2, figsize=(13, 8.4))
    for row, world in enumerate(("fallowmere", "scattering")):
        D, runs = ext100(world)
        pts = {r[0]: r for r in runs}
        name = "Fallowmere" if world == "fallowmere" else "The Scattering"
        for ax, key, title, better in ((axes[row][0], 2, "person-days lived, days 0 to 99", "higher is better"),
                                       (axes[row][1], 4, "missed meals per 10 person-days, days 0 to 99", "lower is better")):
            x = lambda lab: RELEASE[lab] + dt.timedelta(days=NUDGE.get(lab, 0))
            for a, b in FAMILY:
                ax.plot([x(a), x(b)], [pts[a][key], pts[b][key]], color=pts[b][1], lw=1.2, ls=(0, (4, 3)), alpha=0.7, zorder=1)
            for lab, (_, col, pd_, _, missed, _, new) in pts.items():
                v = pd_ if key == 2 else missed
                ax.plot(x(lab), v, "D" if new else "o", ms=10 if new else 9, color=col, mec="white", mew=1.5, zorder=3)
                right = lab.endswith("5.6")
                txt = f"{lab}  {v:.0f}" if key == 2 else f"{lab}  {v:.2f}"
                ax.annotate(txt, (x(lab), v), textcoords="offset points", xytext=(-9 if right else 9, 0),
                            ha="right" if right else "left", va="center", fontsize=8.5, color=INK)
            ax.set_title(f"{name}: {title}\n({better})", loc="left", fontsize=10, color=INK)
            ax.set_xlim(dt.date(2026, 9, 8), dt.date(2027, 1, 4))
            ax.xaxis.set_major_locator(mdates.MonthLocator())
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
            ax.set_ylim(0, max(r[key] for r in runs) * 1.15)
            ax.grid(color=GRID, lw=0.6)
            ax.set_axisbelow(True)
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
            ax.tick_params(colors=MUTED, labelsize=8.5)
            if row == 1:
                ax.set_xlabel("model release date", fontsize=9, color=MUTED)
            print(f"{name} {'person-days' if key == 2 else 'missed per 10'}: "
                  + ", ".join(f"{lab} ({RELEASE[lab]}) {pts[lab][key]:.2f}" for lab in RELEASE))
    fig.suptitle("All-one-model runs to day 99 against model release date (seed 2311, one run each; dashed: a family's 5.5 to 5.6;"
                 " the 5.6 pair share 21 Dec, set apart)", x=0.01, ha="left", fontsize=10.5, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    out = os.path.join(HERE, "release_dates_d99.png")
    fig.savefig(out, dpi=150)
    print(out)


if __name__ == "__main__":
    main()
