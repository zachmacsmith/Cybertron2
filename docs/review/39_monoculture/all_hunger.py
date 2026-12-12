"""Hunger over time for every monoculture and mixed-household arm of Fallowmere and the Scattering on each world's original engine
(Zach, 11 Dec: "this is more how much food strain is FELT, so probably best measure of general welfare ... the 7-day rolling and
cumulative per 10 person-days for all the models (including mixed households) and both worlds"). One row a world: left, missed meals
per 10 person-days over the trailing 7 days; right, missed meals so far per 10 person-days so far. A model with repeat runs (Haiku 5.5
in both worlds, Sonnet 5.5 in the Scattering) is drawn as the mean of its runs, its runs faint; the others are one run each. The forms,
the rules for a run that has died out and the floor of MIN_PEOPLE alive on the left are seed_hunger.py's.

    python3 docs/review/39_monoculture/all_hunger.py [/home/user/mono1]
    python3 docs/review/39_monoculture/all_hunger.py --cumulative     (the right-hand panels only, the worlds side by side:
                                                                     all_hunger_cumulative.png; Zach, 12 Dec)
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import seed_hunger as H  # noqa: E402

INK, MUTED = "#333333", "#777777"
WORLDS = [
    ("Fallowmere (12 founders), days 0 to 59", 59, [
        ("Opus 5.5", "#1baf7a", ["m1b_opus55"]), ("Fable heads, Haiku rest", "#b5338a", ["mono_m1_heads_fable"]),
        ("Opus heads, Haiku rest", "#222222", ["mono_m1_heads_orig"]), ("Sonnet 5.5", "#eb6834", ["m1b_sonnet55", "m1b_sonnet55_s2312", "m1b_sonnet55_s2313"]),
        ("Haiku 5.5", "#2a78d6", ["m1b_haiku55"] + [f"m1b_haiku55_s{s}" for s in range(2312, 2317)])]),
    ("The Scattering (16 founders), days 0 to 49", 49, [
        ("Opus 5.5", "#1baf7a", ["m5_opus55"]), ("Opus heads, Haiku rest", "#222222", ["mono_m5_heads_orig"]),
        ("Sonnet 5.5", "#eb6834", ["m5_sonnet55", "m5_sonnet55_s2312", "m5_sonnet55_s2313"]),
        ("Haiku 5.5", "#2a78d6", ["m5_haiku55"] + [f"m5_haiku55_s{s}" for s in range(2312, 2317)]),
        ("Sonnet 5", "#e87ba4", ["m5_sonnet5"]), ("Sonnet 4.5", "#b04a1c", ["m5_sonnet45"]), ("Haiku 4.5", "#7b61c9", ["m5_haiku45"])]),
]


def style(ax, last):
    ax.set_xlim(0, last + 1)
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", color="#ececec", lw=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#bbb")
    ax.tick_params(labelsize=7.5, colors="#555")
    ax.set_xlabel("day", fontsize=8, color=INK)


def main(root="/home/user/mono1", cumulative=False):
    if cumulative:
        fig, axs = plt.subplots(1, 2, figsize=(15, 5.8))
        axes = [(None, a) for a in axs]
    else:
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    out = {}
    for row, (title, last, arms) in enumerate(WORLDS):
        H.LAST = last
        aw, ac = axes[row]
        handles = []
        out[title] = {}
        for name, col, runs in arms:
            runs = [r for r in runs if os.path.exists(os.path.join(root, r, "days.jsonl"))]
            fs = [H.forms(H.daily(root, r), H.died_out(root, r)) for r in runs]
            n = len(fs)
            ends = {}
            for key, ax in (("B", aw), ("C", ac)):
                if ax is None:
                    continue
                if n == 1:                                                  # one run: its own line, ended (and ringed) where it ends
                    H.run_line(ax, fs[0], key, col, lw=2.2 if "heads" in name else 1.8, alpha=1, ring=40)
                    line = fs[0][key + "_"] if key == "C" else fs[0][key]
                else:
                    for f in fs:
                        H.run_line(ax, f, key, col, lw=0.8, alpha=0.2, ring=18)
                    people = [f["P"] for f in fs] if key == "B" else None
                    alive = [f["P"] for f in fs] if key == "C" else None
                    line = H.mean([f[key] for f in fs], (n + 1) // 2, last, people, alive)
                    ax.plot(range(last + 1), line, color=col, lw=2.2, solid_capstyle="round")
                ends[key] = [round(v, 3) for v in line]
            out[title][name] = {"runs": runs, **ends}
            handles.append(Line2D([], [], color=col, lw=2.2, label=name + (f" (mean of {n} runs)" if n > 1 else "")))
        for ax in (aw, ac):
            if ax is not None:
                style(ax, last)
        if aw is not None:
            aw.set_title(f"{title}\nwhen: missed meals per 10 person-days, trailing {H.WINDOW} days", loc="left", fontsize=9.5, color=INK)
        ac.set_title(f"{title}\nhow much so far: missed meals per 10 person-days since day 0", loc="left", fontsize=9.5, color=INK)
        ac.legend(handles=handles + [H.ring_handle()], loc="upper left", frameon=False, fontsize=8)
    fig.suptitle("Hunger over time, every arm on each world's original engine: how much food strain people felt"
                 + (" (cumulative)" if cumulative else ""), x=0.01, ha="left", fontsize=12, color=INK)
    if cumulative:
        fig.text(0.01, 0.01, "Every run's line ends on its last day; a ring marks the day its population died out. Faint lines: the runs "
                 "of a model with repeats; its bold mean is drawn while at least half its runs are going, a died-out run held at its "
                 "final value.", fontsize=7, color=MUTED)
        fig.tight_layout(rect=(0, 0.03, 1, 0.94))
        fig.savefig(os.path.join(HERE, "all_hunger_cumulative.png"), dpi=150)
        return
    fig.text(0.01, 0.008, f"Every run's line ends on its last day; a ring marks the day its population died out. Faint lines: the runs of a "
             f"model with repeats; its bold mean is drawn while at least half its runs are going (on the left, counting a run only on days "
             f"it has at least {H.MIN_PEOPLE} alive; on the right, a died-out run at its final value).", fontsize=7, color=MUTED)
    fig.tight_layout(rect=(0, 0.02, 1, 0.96))
    fig.savefig(os.path.join(HERE, "all_hunger.png"), dpi=150)
    json.dump(out, open(os.path.join(HERE, "all_hunger.json"), "w"))
    for title, arms in out.items():
        print(title)
        for name, d in arms.items():
            c = [v for v in d["C"] if v == v]   # a single run's line ends with the run: its last value is its whole-run figure
            print(f"  {name:<26} cumulative at end {c[-1]:.2f}" if c else f"  {name}: no values")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--cumulative"]
    main(*args, cumulative="--cumulative" in sys.argv)
