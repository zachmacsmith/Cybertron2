"""Missed meals per 10 person-days in the Scattering (each model's monoculture arm, whole run) against the model's Epoch Capabilities
Index: one panel from eci_measures.json (run eci_measures.py first). One run a model; ECI values (Epoch AI's, 29 Nov) and their 95% intervals as there.
Haiku 5.5 also has five repeat runs (seeds 2312 to 2316, W-220; seed_spread.json, run seed_spread.py first): its point is the mean of
the runs and its vertical bar the mean ± one standard deviation, each run a faint tick; the line and r use that mean (Sonnet 5.5 the
same with its three runs). First drawn with the 95% CI of the mean (Zach, 11 Dec: "Surely it should be the mean and then 95% CI for
the mean?"), then ± 1 SD (Zach, 11 Dec: "with just 3 the CI is far too large").

    python3 docs/review/39_monoculture/eci_missed.py
"""
import json
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
LABEL = {"opus55": "Opus 5.5", "sonnet55": "Sonnet 5.5", "haiku55": "Haiku 5.5", "sonnet5": "Sonnet 5", "sonnet45": "Sonnet 4.5",
         "haiku45": "Haiku 4.5"}
COLOUR = {"opus55": "#1baf7a", "sonnet55": "#eb6834", "haiku55": "#2a78d6", "sonnet5": "#e87ba4", "sonnet45": "#b04a1c",
          "haiku45": "#7b61c9"}


def haiku_seeds(key, scale=1.0, model="haiku55"):
    """The Scattering's runs of a model with repeats (Haiku 5.5: seed 2311 and five more; Sonnet 5.5: 2311 and two more) on one measure
    of seed_spread.json, or [] if absent."""
    path = os.path.join(HERE, "seed_spread.json")
    if not os.path.exists(path):
        return []
    return [r[key] * scale for r in json.load(open(path))["The Scattering"].get(model, [])]


REPEATED = ("haiku55", "sonnet55")


T975 = {2: 12.706, 3: 4.303, 4: 3.182, 5: 2.776, 6: 2.571, 7: 2.447, 8: 2.365, 9: 2.306, 10: 2.262}   # t, 95% two-sided, by n


def mean_ci(vals):
    """The mean and its 95% confidence interval (t, n - 1 degrees of freedom)."""
    n = len(vals)
    m = sum(vals) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in vals) / (n - 1))
    h = T975[n] * sd / math.sqrt(n)
    return m, m - h, m + h


def mean_sd(vals):
    """The mean and the mean ± one standard deviation of the runs (n - 1)."""
    n = len(vals)
    m = sum(vals) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in vals) / (n - 1))
    return m, m - sd, m + sd


def seed_bar(ax, x, vals, colour):
    """A model's runs as a vertical bar at its ECI: the mean ± one standard deviation (Zach, 11 Dec: "use mean ± SD for the eci bars
    bc with just 3 the CI is far too large"), each run a faint tick."""
    if not vals:
        return
    m, lo, hi = mean_sd(vals)
    ax.plot([x] * len(vals), vals, "_", color=colour, ms=8, mew=1.2, alpha=0.35, zorder=2)
    ax.errorbar([x], [m], yerr=[[m - lo], [hi - m]], fmt="none", ecolor=colour, elinewidth=2.2, capsize=5, capthick=2, zorder=2)


def pearson_r(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))


def main(out=os.path.join(HERE, "eci_missed.png")):
    d = json.load(open(os.path.join(HERE, "eci_measures.json")))
    t = next(r for r in d["table"] if r["measure"].startswith("missed meals"))
    models = list(d["eci"])
    x = [d["eci"][m] for m in models]
    y = [t["values full"][m] for m in models]
    reps = {m: haiku_seeds("missed10", model=m) for m in REPEATED}
    for m, v in reps.items():
        if len(v) > 1:
            y[models.index(m)] = mean_ci(v)[0]
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sxx = sum((a - mx) ** 2 for a in x)
    slope = sum((a - mx) * (b - my) for a, b in zip(x, y)) / sxx
    r = sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sxx * sum((b - my) ** 2 for b in y))
    fig, ax = plt.subplots(figsize=(7.5, 5))
    xs = [min(x) - 2, max(x) + 2]
    ax.plot(xs, [my + slope * (v - mx) for v in xs], color="#bbb", lw=1.2, zorder=1)
    for m, a, b in zip(models, x, y):
        lo, hi = d["eci_ci"][m]
        ax.plot([lo, hi], [b, b], color=COLOUR[m], lw=1.6, alpha=0.5, zorder=2)              # ECI's 95% interval
        ax.plot([a], [b], "o", ms=10, color=COLOUR[m], mec="white", mew=1.5, zorder=3)
        ax.annotate(LABEL[m] + (f"\nmean of {len(reps[m])} runs, ± 1 SD" if len(reps.get(m, [])) > 1 else ""), (a, b), xytext=(7, 4), textcoords="offset points", fontsize=8.5, color="#333")
    for m, v in reps.items():
        if len(v) > 1:
            seed_bar(ax, d["eci"][m], v, COLOUR[m])
    note = (f"Pearson r = {r:.2f}   (n = 6 models; one run each, Haiku 5.5 the mean of {len(reps['haiku55'])}, Sonnet 5.5 of "
            f"{max(1, len(reps['sonnet55']))})")
    ax.text(0.98, 0.95, note, transform=ax.transAxes, ha="right", va="top", fontsize=8.5, color="#333")
    ax.set_xlabel("Epoch Capabilities Index", fontsize=9)
    ax.set_ylabel("missed meals per 10 person-days", fontsize=9)
    ax.set_xlim(min(x) - 3, max(x) + 6)
    ax.set_ylim(0, max(y) * 1.15)
    ax.grid(color="#eee", lw=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#bbb")
    ax.tick_params(labelsize=8, colors="#555")
    ax.set_title("The Scattering: hunger against model capability, whole run", loc="left", fontsize=11)
    fig.text(0.01, 0.01, "ECI: Epoch AI, 29 Nov 2026; horizontal bars are its 95% intervals.\nHaiku 5.5 (six runs) and Sonnet 5.5 (three): the "
             "mean of the runs ± 1 standard deviation; faint ticks are the runs.", fontsize=6.5, color="#777")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(out, dpi=150)
    print(out, round(r, 3))


if __name__ == "__main__":
    main()
