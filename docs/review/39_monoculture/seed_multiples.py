"""Small multiples of the Scattering's six Haiku 5.5 runs (Zach, 11 Dec: "make the small multiples chart for the scattering haiku
runs"): one column per run (seed 2311, the original arm, and the repeats 2312 to 2316, W-220), people alive above and food held below
on shared axes, and a last column with every run faint and the mean bold. People: a run that died out counts 0 after its end, so the
mean is the expected number alive on that day. Food: the mean is over the runs still going, drawn while at least three are.
Series from runs_compare.json (seed 2311) and seed_series.json (run seed_series.py first); per-run outcomes from seed_spread.json.

    python3 docs/review/39_monoculture/seed_multiples.py
"""
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BLUE, PALE, INK, MUTED = "#2a78d6", "#9ec3ee", "#333333", "#777777"
LAST = 49


def runs():
    base = json.load(open(os.path.join(HERE, "runs_compare.json")))["m5_haiku55"]
    reps = json.load(open(os.path.join(HERE, "seed_series.json")))
    out = [(2311, base)] + [(s, reps[f"m5_haiku55_s{s}"]) for s in range(2312, 2317)]
    outcome = {r["seed"]: r for r in json.load(open(os.path.join(HERE, "seed_spread.json")))["The Scattering"]["haiku55"]}
    return out, outcome


def daily(xs, ys, food=False):
    p = dict(zip(xs, ys))
    dead = xs and ys[-1] == 0
    return [p.get(t, 0 if (not food and dead and t > xs[-1]) else None) for t in range(LAST + 1)]


def style(ax, top, ylabel=None):
    ax.set_xlim(0, LAST + 1)
    ax.set_ylim(0, top)
    ax.grid(axis="y", color="#ececec", lw=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#bbb")
    ax.tick_params(labelsize=7, colors="#555")
    ax.set_xticks([0, 10, 20, 30, 40])
    ax.yaxis.set_major_locator(MaxNLocator(integer=True, nbins=5))
    if not ylabel:
        ax.tick_params(axis="y", labelleft=False)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=8, color=INK)


def main(out=os.path.join(HERE, "seed_multiples_scattering.png")):
    rs, outcome = runs()
    n = len(rs)
    fig, axes = plt.subplots(2, n + 1, figsize=(17, 6.2), sharex=True, sharey="row")
    ptop = max(max(r["pop"][1]) for _, r in rs) + 2
    ftop = max(max(r["food"][1]) for _, r in rs) * 1.08
    pops, foods = [], []
    for i, (seed, r) in enumerate(rs):
        ap, af = axes[0][i], axes[1][i]
        xs, ys = r["pop"]
        fx, fy = r["food"]
        pops.append(daily(xs, ys))
        foods.append(daily(fx, fy, food=True))
        ap.plot(xs, ys, color=BLUE, lw=1.8, solid_capstyle="round")
        for bx, by in r.get("born") or []:
            ap.plot([bx], [by], marker="|", color=BLUE, ms=6, mew=1.2)
        af.plot(fx, fy, color=BLUE, lw=1.8, solid_capstyle="round")
        o = outcome[seed]
        end = f"died out, day {o['died_out']}" if not o["alive"] else f"{o['alive']} alive at day {LAST}"
        if not o["alive"]:
            ap.plot([xs[-1]], [0], marker="x", color=INK, ms=6, mew=1.4, clip_on=False, zorder=4)
        ap.set_title(f"seed {seed}{' (original)' if seed == 2311 else ''}\n{end}", fontsize=8.5, color=INK, loc="left")
        af.set_title(f"person-days/founder-day {o['person_days']:.2f}\nmissed meals/10 pd {o['missed10']:.2f}", fontsize=7.5,
                     color=MUTED, loc="left")
        style(ap, ptop, "people alive" if i == 0 else None)
        style(af, ftop, "food held (nights' meals)" if i == 0 else None)
    ap, af = axes[0][n], axes[1][n]
    for p, f in zip(pops, foods):
        ap.plot(range(LAST + 1), p, color=PALE, lw=1.1)
        af.plot(range(LAST + 1), [v if v is not None else float("nan") for v in f], color=PALE, lw=1.1)
    mp = [sum(p[t] for p in pops) / n for t in range(LAST + 1)]
    ap.plot(range(LAST + 1), mp, color=BLUE, lw=2.6, solid_capstyle="round")
    mf = []
    for t in range(LAST + 1):
        v = [f[t] for f in foods if f[t] is not None]
        mf.append(sum(v) / len(v) if len(v) >= 3 else float("nan"))
    af.plot(range(LAST + 1), mf, color=BLUE, lw=2.6, solid_capstyle="round")
    ap.set_title("all six runs (pale)\nmean, bold: expected people alive", fontsize=8.5, color=INK, loc="left")
    af.set_title("mean over the runs still going\n(drawn while at least 3 are)", fontsize=7.5, color=MUTED, loc="left")
    style(ap, ptop)
    style(af, ftop)
    for ax in axes[1]:
        ax.set_xlabel("day", fontsize=8, color=INK)
    fig.suptitle("The Scattering (16 founders, 4 households): all Haiku 5.5, six runs on the original engine (00c8cb9b), days 0 to 49",
                 x=0.01, ha="left", fontsize=11.5, color=INK)
    fig.text(0.01, 0.01, "Ticks: births. x: the day the last person died. Seeds vary frailty, weather, blight, wild food, births, work "
             "and road chances and act order; the map, founders, lore and stores are the same in every run.", fontsize=7,
             color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    fig.savefig(out, dpi=150)
    print(out)


if __name__ == "__main__":
    main()
