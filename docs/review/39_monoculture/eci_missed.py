"""Missed meals per 10 person-days in the Scattering (each model's monoculture arm, whole run) against the model's Epoch Capabilities
Index: one panel from eci_measures.json (run eci_measures.py first). One run a model; ECI values (Epoch AI's, 29 Nov) and their 95% intervals as there.
Haiku 5.5 also has five repeat runs (seeds 2312 to 2316, W-220): its vertical bar is the range of the six runs, each run a tick, from
seed_spread.json (run seed_spread.py first); the point stays at the original run like the others, and r is also given with Haiku at
its six-run mean.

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


def haiku_seeds(key, scale=1.0):
    """The Scattering's six Haiku 5.5 runs (seed 2311 and the five repeats) on one measure of seed_spread.json, or [] if absent."""
    path = os.path.join(HERE, "seed_spread.json")
    if not os.path.exists(path):
        return []
    return [r[key] * scale for r in json.load(open(path))["The Scattering"]["haiku55"]]


def seed_bar(ax, x, vals, colour):
    """The range of the six Haiku runs as a vertical bar at the model's ECI, with a tick for each run."""
    if not vals:
        return
    ax.plot([x, x], [min(vals), max(vals)], color=colour, lw=2.4, alpha=0.8, zorder=2, solid_capstyle="butt")
    ax.plot([x] * len(vals), vals, "_", color=colour, ms=12, mew=1.8, zorder=2)
    ax.annotate(f"range of {len(vals)} runs", (x, (min(vals) + max(vals)) / 2), xytext=(-8, 0), textcoords="offset points",
                ha="right", va="center", fontsize=7.5, color="#333")


def pearson_r(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))


def main(out=os.path.join(HERE, "eci_missed.png")):
    d = json.load(open(os.path.join(HERE, "eci_measures.json")))
    t = next(r for r in d["table"] if r["measure"].startswith("missed meals"))
    models = list(d["eci"])
    x = [d["eci"][m] for m in models]
    y = [t["values full"][m] for m in models]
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
        ax.annotate(LABEL[m], (a, b), xytext=(7, 4), textcoords="offset points", fontsize=8.5, color="#333")
    seeds = haiku_seeds("missed10")
    seed_bar(ax, d["eci"]["haiku55"], seeds, COLOUR["haiku55"])
    note = f"Pearson r = {r:.2f}   (n = 6, one run each)"
    if seeds:
        y2 = [sum(seeds) / len(seeds) if m == "haiku55" else v for m, v in zip(models, y)]
        note += f"\nwith Haiku 5.5 at its six-run mean: r = {pearson_r(x, y2):.2f}"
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
    fig.text(0.01, 0.01, "ECI: Epoch AI, 29 Nov 2026; horizontal bars are its 95% intervals. Vertical bar: Haiku 5.5's range over six runs "
             "(seeds 2311 to 2316), a tick for each.", fontsize=6.5, color="#777")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(out, dpi=150)
    print(out, round(r, 3))


if __name__ == "__main__":
    main()
