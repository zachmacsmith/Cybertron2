"""The 5.6-model monoculture runs so far against their 5.5 counterparts (W-232): Fallowmere and the Scattering, same seed (2311),
same engine copies (Fallowmere 008566eb, the Scattering 00c8cb9b). People alive by day (ticks: births) and all the food held in the
world by day. Colour is the setup (green all Opus, orange all Sonnet, black Opus heads over Haiku 5.5 households); solid is 5.6,
dashed is 5.5. The 5.5 series come from runs_compare.json (their local journals were removed after they were verified on the
dataset); the 5.6 series are read from the running runs' journals and cached in runs_56.json.

    python3 docs/review/39_monoculture/runs_56_vs_55.py [/home/user/mono1]     (reads the 5.6 journals, about 10 s a run)
    python3 docs/review/39_monoculture/runs_56_vs_55.py --cached               (redraws from runs_56.json)
    python3 docs/review/39_monoculture/runs_56_vs_55.py --cached --no-heads    (all Opus and all Sonnet only: runs_56_vs_55_noheads.png)
    python3 docs/review/39_monoculture/runs_56_vs_55.py --ext100               (the runs carried on to day 99, W-232, O-244: every series
        from ext100.json, which ext100_charts.py reads the same way for all ten runs; runs_56_vs_55_noheads_d99.png)
"""
import json
import os
import sys
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mono_food as MF  # noqa: E402
import mono_population as MP  # noqa: E402
from runs_compare import style  # noqa: E402

OPUS, SONNET, HEADS = "#1baf7a", "#eb6834", "#222222"
HAIKU = "#2a78d6"
# --no-heads also draws all Haiku 5.5 (seed 2311; there is no Haiku 5.6) for reference (Zach, 22 Dec: "Include the all haiku tho")
HAIKU_55 = {"Fallowmere": "m1b_haiku55", "The Scattering": "m5_haiku55"}
NUDGE = {OPUS: 0.12, SONNET: 0.0, HEADS: -0.12}
WORLDS = {  # world: [(5.6 run, 5.5 run, setup, colour)]
    "Fallowmere (12 founders, 3 households)": [
        ("m1b_opus56", "m1b_opus55", "all Opus", OPUS), ("m1b_sonnet56", "m1b_sonnet55", "all Sonnet", SONNET),
        ("mono_m1_heads_opus56", "mono_m1_heads_orig", "Opus heads, Haiku 5.5 rest", HEADS)],
    "The Scattering (16 founders, 4 households)": [
        ("m5_opus56", "m5_opus55", "all Opus", OPUS), ("m5_sonnet56", "m5_sonnet55", "all Sonnet", SONNET),
        ("mono_m5_heads_opus56", "mono_m5_heads_orig", "Opus heads, Haiku 5.5 rest", HEADS)],
}


def at(series, day):
    p = dict(zip(*series))
    return p.get(day)


def from_ext100():
    """Every run's people, food and birth ticks from ext100.json (one reading for the 5.6 and the 5.5 runs alike)."""
    E = json.load(open(os.path.join(HERE, "ext100.json")))
    out = {}
    for run, e in E.items():
        b = e["births"]
        out[run] = {"pop": (e["day"], e["alive"]), "food": (e["day"], e["food"]),
                    "born": [(t, a) for i, (t, a) in enumerate(zip(e["day"], e["alive"])) if i and b[i] > b[i - 1]]}
    return out


def main(root="/home/user/mono1", cached=False, heads=True, ext=False):
    if ext:  # the extensions to day 99 (Zach, 22 Dec: "extend the monocultural to 100 days")
        old = new = from_ext100()
        cached, heads = True, False
    else:
        old = json.load(open(os.path.join(HERE, "runs_compare.json")))
    cpath = os.path.join(HERE, "runs_56.json")
    if not ext:
        new = json.load(open(cpath)) if cached else {}
    if not cached:
        for arms in WORLDS.values():
            for run, *_ in arms:
                t = time.time()
                path = os.path.join(root, run)
                xs, ys, born = MP.series(path)
                fx, fy = MF.series(path)
                new[run] = {"pop": (xs, ys), "food": (fx, fy), "born": born}
                print(f"read {run}: to day {xs[-1]}, {time.time() - t:.0f} s", flush=True)
        json.dump(new, open(cpath, "w"))
    fig, axes = plt.subplots(len(WORLDS), 2, figsize=(15, 10.8), squeeze=False)
    rows = []
    for row, (title, arms) in enumerate(WORLDS.items()):
        arms = [a for a in arms if heads or a[3] != HEADS]  # --no-heads: all Opus and all Sonnet only (Zach, 22 Dec: "too cluttered")
        ax_p, ax_f = axes[row]
        last = max(new[r]["pop"][0][-1] for r, *_ in arms)
        xmax = max(old[b]["pop"][0][-1] for _, b, *_ in arms) + 1  # the 5.5 runs in full (Zach, 21 Dec)
        for run, base, setup, col in arms:
            n, o = new[run], old[base]
            for ax, key in ((ax_p, "pop"), (ax_f, "food")):
                ox, oy = o[key]
                k = sum(1 for x in ox if x <= xmax)
                ax.plot(ox[:k], oy[:k], color=col, lw=1.3, ls=(0, (4, 2.5)), alpha=0.75)
                xs, ys = n[key]
                if key == "pop":  # presentation only: nudge the 5.6 people lines apart where they overlap
                    ys = [y + NUDGE[col] for y in ys]
                ax.plot(xs, ys, color=col, lw=2.4, solid_capstyle="round")
                ax.plot([xs[-1]], [ys[-1]], marker="o", ms=4.5, color=col)
            for bx, by in n["born"]:
                ax_p.plot([bx], [by + NUDGE[col]], marker="|", color=col, ms=7, mew=1.4)
            d = n["pop"][0][-1]
            fd = min(d, n["food"][0][-1])
            rows.append((title.split(" (")[0], setup, d, n["pop"][1][-1], at(o["pop"], d), len(n["born"]),
                         at(n["food"], fd), at(o["food"], fd), fd))
        if not heads:
            hk = old[HAIKU_55[title.split(" (")[0]]]
            for ax, key in ((ax_p, "pop"), (ax_f, "food")):
                hx, hy = hk[key]
                k = sum(1 for x in hx if x <= xmax)
                ax.plot(hx[:k], hy[:k], color=HAIKU, lw=1.3, ls=(0, (4, 2.5)), alpha=0.75)
        for ax in (ax_p, ax_f):
            ax.set_xlim(0, xmax)
        style(ax_p, "people alive")
        style(ax_f, "food held (nights' meals, all stores and hands)")
        ax_p.set_title(f"{title}: people alive (ticks: 5.6 births; 5.6 lines nudged 0.12 apart)", loc="left", fontsize=10)
        ax_f.set_title(f"{title}: food held in the world", loc="left", fontsize=10)
    who = [Line2D([], [], color=c, lw=2.2, label=l) for c, l in ((OPUS, "all Opus"), (SONNET, "all Sonnet"),
                                                                  (HEADS, "Opus heads, Haiku 5.5 rest"))
           if heads or c != HEADS]
    if not heads:
        who.append(Line2D([], [], color=HAIKU, lw=1.3, ls=(0, (4, 2.5)), label="all Haiku 5.5 (no Haiku 5.6)"))
    who += [Line2D([], [], color="#666", lw=2.4, label="5.6 (dot: last day)"),
            Line2D([], [], color="#666", lw=1.3, ls=(0, (4, 2.5)), label="5.5, same seed and engine")]
    fig.legend(handles=who, loc="upper center", ncol=len(who), frameon=False, fontsize=8.5, bbox_to_anchor=(0.5, 0.955))
    fig.suptitle("Fallowmere and the Scattering: the 5.6 runs against the 5.5 runs (seed 2311, one run each"
                 + (", carried on to day 99)" if ext else ")"),
                 x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    out = os.path.join(HERE, "runs_56_vs_55.png" if heads else "runs_56_vs_55_noheads_d99.png" if ext else "runs_56_vs_55_noheads.png")
    fig.savefig(out, dpi=150)
    print(out)
    print("world | setup | 5.6 day | alive 5.6 | alive 5.5 same day | 5.6 births | food 5.6 | food 5.5 (day)")
    for w, s, d, a6, a5, b, f6, f5, fd in rows:
        fmt = lambda v: "-" if v is None else f"{v:.0f}"  # a 5.5 run that died out has no food after its end
        print(f"{w} | {s} | {d} | {a6} | {a5} | {b} | {fmt(f6)} | {fmt(f5)} ({fd})")


if __name__ == "__main__":
    cached = "--cached" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(*args, cached=cached, heads="--no-heads" not in sys.argv, ext="--ext100" in sys.argv)
