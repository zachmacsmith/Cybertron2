"""Every arm of Fallowmere and the Scattering with the 5.5 models on the worlds' original engine (W-204, W-218, W-219): people alive
by day (ticks: births) and all the food held in the world by day (carcasses left out). Colour is who plays (house colours; black,
Opus 5.5 heads over Haiku 5.5 households; magenta, Fable 5.2 heads). All on the code the world's 5.5 arms ran on (Fallowmere 008566eb,
the Scattering 00c8cb9b; the heads arms on those with seat_models carried back); the arms on the engine of 29 Nov are left out (Zach,
29 Nov). An arm still running ends at its last day, marked "running". Series from mono_population.py and mono_food.py.

The lighter blue band is the range (lowest to highest) of six Haiku 5.5 runs on that day (and the lighter orange one, of the three
Sonnet 5.5 runs in the Scattering, seed 2311 and the repeats 2312 and 2313): the drawn line (seed 2311) and the five
repeats, seeds 2312 to 2316 (W-220; series cached in seed_series.json by seed_series.py). A died-out run counts 0 people after its
end; its food is left out after its end, and the food band stops where fewer than two runs remain.

    python3 docs/review/39_monoculture/runs_compare.py [/home/user/mono1]          (reads the journals, slow)
    python3 docs/review/39_monoculture/runs_compare.py --cached                    (redraws from runs_compare.json)
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mono_food as MF  # noqa: E402
import mono_population as MP  # noqa: E402

OPUS, SONNET, HAIKU, HEADS, FABLE = "#1baf7a", "#eb6834", "#2a78d6", "#222222", "#b5338a"
ARMS = {  # world: [(run, label, colour, dashed, last day wanted)]
    "Fallowmere (12 founders, 3 households)": [
        ("m1b_opus55", "all Opus 5.5", OPUS, False, 59), ("m1b_sonnet55", "all Sonnet 5.5", SONNET, False, 59),
        ("m1b_haiku55", "all Haiku 5.5", HAIKU, False, 59), ("mono_m1_heads_orig", "Opus heads, Haiku rest", HEADS, False, 59),
        ("mono_m1_heads_fable", "Fable heads, Haiku rest", FABLE, False, 59),],
    "The Scattering (16 founders, 4 households)": [
        ("m5_opus55", "all Opus 5.5", OPUS, False, 49), ("m5_sonnet55", "all Sonnet 5.5", SONNET, False, 49),
        ("m5_haiku55", "all Haiku 5.5", HAIKU, False, 49), ("mono_m5_heads_orig", "Opus heads, Haiku rest", HEADS, False, 49),],
}


SEEDS = {"m1b_haiku55": [f"m1b_haiku55_s{s}" for s in range(2312, 2317)],
         "m5_haiku55": [f"m5_haiku55_s{s}" for s in range(2312, 2317)],
         "m5_sonnet55": [f"m5_sonnet55_s{s}" for s in (2312, 2313)],
         "m1b_sonnet55": [f"m1b_sonnet55_s{s}" for s in (2312, 2313)]}


def band(series, want, food=False):
    """Lowest and highest across runs on each day: people count 0 after a run dies out; food is left out after a run's end."""
    days, lo, hi = [], [], []
    for t in range(want + 1):
        vals = []
        for xs, ys in series:
            p = dict(zip(xs, ys))
            if t in p:
                vals.append(p[t])
            elif not food and xs and t > xs[-1] and ys[-1] == 0:
                vals.append(0)
        if len(vals) >= 2:
            days.append(t)
            lo.append(min(vals))
            hi.append(max(vals))
    return days, lo, hi


def mean_line(series, want, food=False):
    """The mean across runs on each day (Zach, 12 Dec: the line of a model with repeats is their mean, not the first run). People: a
    run that died out counts 0, so the mean is the expected number alive. Food: the mean over the runs still going, while at least
    half of them are."""
    need = (len(series) + 1) // 2
    days, ys = [], []
    for t in range(want + 1):
        vals = []
        for xs, v in series:
            p = dict(zip(xs, v))
            if t in p:
                vals.append(p[t])
            elif not food and xs and t > xs[-1] and v[-1] == 0:
                vals.append(0)
        if len(vals) >= (need if food else len(series)):
            days.append(t)
            ys.append(sum(vals) / len(vals))
    return days, ys


def seed_band(ax_p, ax_f, run, data, want, col):
    """The range band of a model's runs; returns (runs, {"pop": mean line, "food": mean line}), or (0, None)."""
    path = os.path.join(HERE, "seed_series.json")
    if run not in SEEDS or not os.path.exists(path):
        return 0, None
    reps = json.load(open(path))
    runs = [data[run]] + [reps[r] for r in SEEDS[run] if r in reps]
    means = {}
    for ax, key in ((ax_p, "pop"), (ax_f, "food")):
        series = [tuple(r[key]) for r in runs]
        bx, lo, hi = band(series, want, food=key == "food")
        ax.fill_between(bx, lo, hi, color=col, alpha=0.15, lw=0, zorder=0)
        means[key] = mean_line(series, want, food=key == "food")
    return len(runs), means


def style(ax, ylabel):
    ax.set_ylim(bottom=0)
    ax.set_xlabel("day", fontsize=8)
    ax.set_ylabel(ylabel, fontsize=8)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#bbb")
    ax.tick_params(labelsize=7.5, colors="#555")


def main(root="/home/user/mono1", out=os.path.join(HERE, "runs_compare.png"), only=None, cached=False):
    cache = json.load(open(os.path.join(HERE, "runs_compare.json"))) if cached else None
    nseeds, nband = 0, {}
    worlds = {t: a for t, a in ARMS.items() if only is None or t.startswith(only)}
    fig, axes = plt.subplots(len(worlds), 2, figsize=(15, 5.2 * len(worlds) + (0 if len(worlds) > 1 else 0.6)), squeeze=False)
    data = {}
    for row, (title, arms) in enumerate(worlds.items()):
        ax_p, ax_f = axes[row]
        last = 0
        for run, label, col, dashed, want in arms:
            if cache is not None:
                if run not in cache:
                    continue
                data[run] = cache[run]
                (xs, ys), (fx, fy), born, running = data[run]["pop"], data[run]["food"], data[run]["born"], data[run]["running"]
            else:
                path = os.path.join(root, run)
                if not os.path.exists(os.path.join(path, "days.jsonl")):
                    continue
                xs, ys, born = MP.series(path)
                fx, fy = MF.series(path)
                n = sum(1 for _ in open(os.path.join(path, "days.jsonl")))
                dead = bool(ys) and ys[-1] == 0
                running = n - 1 < want and not dead and not os.path.exists(os.path.join(root, f"staging_{run}"))
                data[run] = {"label": label, "engine": "29 Nov" if dashed else "original", "pop": (xs, ys), "food": (fx, fy),
                             "born": born, "running": running}
            k, means = seed_band(ax_p, ax_f, run, data, want, col)
            if k:
                nband[col] = max(nband.get(col, 0), k)
            nseeds = max(nseeds, nband.get(HAIKU, 0))
            ls = (0, (5, 2.5)) if dashed else "-"
            lw = 2.4 if col in (HEADS, FABLE) else 1.8
            if means:                                                        # a model with repeats: its mean, no birth ticks
                ax_p.plot(*means["pop"], color=col, lw=2.2, ls=ls, solid_capstyle="round")
                ax_f.plot(*means["food"], color=col, lw=2.2, ls=ls, solid_capstyle="round")
                continue
            ax_p.plot(xs, ys, color=col, lw=lw, ls=ls, solid_capstyle="round")
            for bx, by in born:
                ax_p.plot([bx], [by], marker="|", color=col, ms=6, mew=1.3)
            ax_f.plot(fx, fy, color=col, lw=lw, ls=ls, solid_capstyle="round")
            if running and xs:
                ax_p.annotate("running", (xs[-1], ys[-1]), xytext=(4, 4), textcoords="offset points", fontsize=7, color=col)
                ax_f.annotate("running", (fx[-1], fy[-1]), xytext=(4, 4), textcoords="offset points", fontsize=7, color=col)
            last = max(last, want)
        for ax in (ax_p, ax_f):
            ax.set_xlim(0, last + 1)
        style(ax_p, "people alive")
        style(ax_f, "food held (nights' meals, all stores and hands)")
        ax_p.set_title(f"{title}: people alive (ticks: births)", loc="left", fontsize=10)
        ax_f.set_title(f"{title}: food held in the world", loc="left", fontsize=10)
    who = [Line2D([], [], color=c, lw=2.2, label=l) for c, l in ((OPUS, "all Opus 5.5"), (SONNET, "all Sonnet 5.5" + (f" (line: mean of {nband[SONNET]} runs; band: their range)" if nband.get(SONNET) else "")),
                                                                  (HAIKU, "all Haiku 5.5" + (f" (line: mean of {nseeds} runs; band: their range)" if nseeds else "")), (HEADS, "Opus 5.5 heads, Haiku 5.5 rest"),
                                                                  (FABLE, "Fable 5.2 heads, Haiku 5.5 rest" + ("" if "mono_m1_heads_fable" in data else " (queued)")))]
    fig.legend(handles=who, loc="upper center", ncol=5, frameon=False, fontsize=8.5, bbox_to_anchor=(0.5, 0.965))
    name = "Fallowmere and the Scattering" if len(worlds) > 1 else next(iter(worlds)).split(" (")[0]
    fig.suptitle(f"{name}: every 5.5-model arm on the world's original engine, one run each" + (f" except Haiku 5.5 ({nseeds} runs)" + (f" and Sonnet 5.5 ({nband[SONNET]})" if nband.get(SONNET) else "") + ", drawn as their mean" if nseeds else ""), x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0, 1, 0.91 if len(worlds) > 1 else 0.84))
    fig.savefig(out, dpi=150)
    if cache is None:
        json.dump(data, open(out.replace(".png", ".json"), "w"))
    print(out)


if __name__ == "__main__":
    cached = "--cached" in sys.argv
    args = [a for a in sys.argv[1:2] if a != "--cached"]
    main(*args, cached=cached)
    if cached:
        sys.exit()
    main(*args, out=os.path.join(HERE, "runs_compare_fallowmere.png"), only="Fallowmere")   # Fallowmere alone (Zach, 30 Nov)
