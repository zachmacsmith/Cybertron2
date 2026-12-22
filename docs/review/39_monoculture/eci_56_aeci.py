"""The all-one-model runs (the Scattering, or Fallowmere with `fallowmere`) to day D (eci_56.py's day) against the AECI, and the capability score each run's survival would
predict (Zach, 22 Dec: "What if you use the AECI scores. Look at this chart. Model 6 is opus 5.6. Also, draw a version of the charts
showing the eci scores the trend would predict based on each of the person days lived vs missed meals etc.").

AECI values read by eye from the "AECI Frontier" chart Zach sent on 22 Dec (reading error about ±0.5): Claude Sonnet 4.5 148, Claude
Opus 5.5 177.5, "Model 6" (Opus 5.6, Zach's word) 183.5. The chart shows only frontier models, so Haiku 4.5, Sonnet 5, Haiku 5.5,
Sonnet 5.5 and Sonnet 5.6 have no AECI there. The first four are put on the AECI scale through the straight line that joins the two
models both scales share (Sonnet 4.5: ECI 148, AECI 148; Opus 5.5: ECI 169, AECI 177.5), drawn hollow and marked "mapped"; Sonnet 5.6
stays in a strip to the right. The same line, run backwards, gives Opus 5.6 an ECI-scale estimate (hollow on the ECI rows).

eci_56_aeci.png: person-days lived and missed meals per 10 person-days at day D against AECI, the line fitted over the older models run alone in that world.
eci_56_predicted.png: for each model, its score (ECI, and AECI) beside the score each measure predicts: a least-squares line of score on
the measure over the older models (the 5.6 runs are not in the fit), read at the model's measure.

    python3 docs/review/39_monoculture/eci_56_aeci.py
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from eci_56 import GRID, INK, MUTED, NEW, WORLDS, data  # noqa: E402
from eci_missed import COLOUR, LABEL  # noqa: E402

AECI_READ = {"sonnet45": 148.0, "opus55": 177.5, "opus56": 183.5}
SLOPE = (AECI_READ["opus55"] - AECI_READ["sonnet45"]) / (169 - 148)  # AECI points per ECI point between the two shared models
to_aeci = lambda e: AECI_READ["sonnet45"] + (e - 148) * SLOPE
to_eci = lambda a: 148 + (a - AECI_READ["sonnet45"]) / SLOPE
MEASURES = [("pd", "person-days lived, days 0 to {D}"), ("missed", "missed meals per 10 person-days at day {D}")]
PRED = {"pd": "#2a78d6", "missed": "#e8a33d"}


def style(ax):
    ax.grid(color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=8.5)


def frontier(D, E, old, nw, W):
    A = {m: AECI_READ.get(m, to_aeci(E[m])) for m in E}
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.6))
    strip = 192
    for ax, (key, title) in zip(axes, MEASURES):
        xs = np.array([A[m] for m in E])
        ys = np.array([old[m][key] for m in E])
        k, b = np.polyfit(xs, ys, 1)
        gx = np.array([min(xs) - 2, 188])
        ax.plot(gx, k * gx + b, color=MUTED, lw=1, ls=(0, (5, 3)))
        for m in E:
            read = m in AECI_READ
            ax.plot(A[m], old[m][key], "o", ms=8, mfc=COLOUR[m] if read else "white", mec=COLOUR[m], mew=1.8, zorder=3)
            ax.annotate(LABEL[m] + ("" if read else " (mapped)"), (A[m], old[m][key]), textcoords="offset points",
                        xytext=(-7, 6) if key == "pd" and m == "sonnet55" else (7, -14) if key == "pd" and m == "opus55" else (7, 6),
                        ha="right" if key == "pd" and m == "sonnet55" else "left", fontsize=8.5, color=INK)
        o, (lab, col) = nw["opus56"][key], NEW["opus56"]
        ax.plot(AECI_READ["opus56"], o, "D", ms=9, color=col, mec="white", mew=1.5, zorder=4)
        ax.annotate(lab, (AECI_READ["opus56"], o), textcoords="offset points", xytext=(-10, -3), ha="right", fontsize=9, color=INK,
                    fontweight="bold")
        s, (lab, col) = nw["sonnet56"][key], NEW["sonnet56"]
        ax.plot(strip, s, "D", ms=9, color=col, mec="white", mew=1.5, zorder=4)
        ax.axhline(s, color=col, lw=1, ls=":", alpha=0.8)
        ax.annotate(lab, (strip, s), textcoords="offset points", xytext=(10, -3), fontsize=9, color=INK, fontweight="bold")
        ax.axvline(strip - 2.5, color=GRID, lw=1)
        ticks = list(range(145, 190, 5))
        ax.set_xticks(ticks + [strip], [str(t) for t in ticks] + ["Sonnet 5.6:\nno AECI"])
        ax.set_xlim(min(xs) - 4, strip + 8)
        r = np.corrcoef(xs, ys)[0, 1]
        ax.set_title(f"{title.format(D=D).capitalize()}\nline and r = {r:.2f} over the {len(E)} older models; on the line, "
                     f"Opus 5.6 would be {k * AECI_READ['opus56'] + b:.{0 if key == 'pd' else 2}f}", loc="left", fontsize=9.5, color=INK)
        ax.set_xlabel("AECI (filled: read from the chart; hollow: mapped from ECI through Sonnet 4.5 and Opus 5.5)", fontsize=8.5,
                      color=MUTED)
        style(ax)
    fig.suptitle(f"{W['name']}, all one model, to day {D}, against AECI", x=0.01, ha="left", fontsize=12, color=INK)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, f"eci_56_aeci{W['file']}.png"), dpi=150)


def predicted(D, E, old, nw, W):
    """Score on each scale against the score each measure predicts (least squares of score on measure, six older models)."""
    A = {m: AECI_READ.get(m, to_aeci(E[m])) for m in E}
    rows = list(E) + list(NEW)
    label = {**LABEL, **{r: NEW[r][0] for r in NEW}}
    meas = {**{m: old[m] for m in E}, **nw}
    scales = [("ECI", {**E, "opus56": to_eci(AECI_READ["opus56"])}, {"opus56"}),
              ("AECI", {**A, "opus56": AECI_READ["opus56"]}, set(E) - set(AECI_READ))]
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.4), sharey=True)
    out = {}
    for ax, (name, score, hollow) in zip(axes, scales):
        fits = {}
        for key, _ in MEASURES:
            x = np.array([old[m][key] for m in E])
            y = np.array([score[m] for m in E])
            fits[key] = np.polyfit(x, y, 1)
        for i, r in enumerate(reversed(rows)):
            preds = {key: np.polyval(fits[key], meas[r][key]) for key, _ in MEASURES}
            out.setdefault(name, {})[label[r]] = {"score": score.get(r), **{k: round(float(v), 1) for k, v in preds.items()}}
            xs_ = [v for v in preds.values()] + ([score[r]] if r in score else [])
            ax.plot([min(xs_), max(xs_)], [i, i], color=GRID, lw=2, zorder=1)
            for key, v in preds.items():
                ax.plot(v, i, "o", ms=8, color=PRED[key], mec="white", mew=1.2, zorder=3)
            if r in score:
                ax.plot(score[r], i, "|", ms=16, mew=2.6, color=INK, zorder=4, alpha=0.45 if r in hollow else 1)
        ax.set_yticks(range(len(rows)), [label[r] for r in reversed(rows)])
        ax.set_title(f"{name}: the model's score (black bar; faint: {'estimated from AECI' if name == 'ECI' else 'mapped from ECI'})"
                     f"\nand the score its survival predicts", loc="left", fontsize=9.5, color=INK)
        ax.set_xlabel(name, fontsize=9, color=MUTED)
        style(ax)
    from matplotlib.lines import Line2D
    axes[1].legend(handles=[Line2D([], [], marker="o", ls="", color=PRED["pd"], label=f"from person-days lived, days 0 to {D}"),
                            Line2D([], [], marker="o", ls="", color=PRED["missed"], label=f"from missed meals per 10 person-days, day {D}"),
                            Line2D([], [], marker="|", ls="", ms=12, mew=2.4, color=INK, label="the model's score")],
                   loc="upper left", fontsize=8.5, frameon=False)
    fig.suptitle(f"{W['name']}, all one model, to day {D}: score predicted by survival (fitted on the {len(E)} older models)",
                 x=0.01, ha="left", fontsize=12, color=INK)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, f"eci_56_predicted{W['file']}.png"), dpi=150)
    return out


def main(world="scattering"):
    D, E, CI, old, nw = data(world)
    frontier(D, E, old, nw, WORLDS[world])
    out = predicted(D, E, old, nw, WORLDS[world])
    print(f"Opus 5.6 on the ECI scale, from its AECI: {to_eci(AECI_READ['opus56']):.1f}")
    for name, rows in out.items():
        print(f"\n{name}: model | score | from person-days | from missed meals")
        for lab, v in rows.items():
            sc = "-" if v["score"] is None else f"{v['score']:.1f}"
            print(f"{lab} | {sc} | {v['pd']} | {v['missed']}")


if __name__ == "__main__":
    main(*sys.argv[1:])
