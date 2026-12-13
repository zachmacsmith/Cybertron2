"""The mixed arms on the ECI charts (Zach, 30 Nov): each heads arm placed at a weighted ECI, the share of its decisions (turns) each
model made times that model's ECI, against the line fitted to the monoculture arms alone; the two measures whose rank correlation
with ECI was perfect in the Scattering (missed meals, refused acts); Fallowmere's refusals, flat across its three models, are left out. Whole runs on each world's original engine. The Scattering's line
is its six monocultures; Fallowmere's only three (Opus, Sonnet and Haiku 5.5), so its line is weak. ECI from eci_measures.py (Epoch
AI, 29 Nov 2026); Fable 5.2's 173.

    python3 docs/review/39_monoculture/eci_mixed.py [/home/user/mono1]
"""
import collections
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import intermediate_measures as IM  # noqa: E402
import mono_population as MP  # noqa: E402
from eci_measures import ECI  # noqa: E402
from eci_missed import COLOUR, LABEL  # noqa: E402

ECI_OF = {"claude-opus-5-5": ECI["opus55"], "claude-sonnet-5-5": ECI["sonnet55"], "claude-haiku-5-5": ECI["haiku55"],
          "claude-fable-5-2": 173}
WORLDS = [("The Scattering", "m5", ["opus55", "sonnet55", "haiku55", "sonnet5", "sonnet45", "haiku45"],
           [("mono_m5", "heads_orig", "Opus heads, Haiku rest", "#222222"),
            ("mono_m5", "heads_fable", "Fable heads, Haiku rest", "#b5338a")]),          # W-225 (Zach, 13 Dec)
          ("Fallowmere", "m1b", ["opus55", "sonnet55", "haiku55"],
           [("mono_m1", "heads_orig", "Opus heads, Haiku rest", "#222222"),
            ("mono_m1", "heads_fable", "Fable heads, Haiku rest", "#b5338a")])]
MEASURES = [("outcome: missed meals / person-day", "missed meals per 10 person-days", 10),
            ("refused / acts", "actions refused by the engine (%)", 100)]
PD_MEASURES = [("outcome: missed meals / person-day", "missed meals per 10 person-days", 10),
               ("person-days", "person-days lived per founder-day", 1)]
DAYS = {"m5": 50, "mono_m5": 50, "m1b": 60, "mono_m1": 60}


def person_days(root, prefix, model):
    """People alive summed over the world's window (a died-out arm adds 0 after), over founders x days."""
    xs, ys, _ = MP.series(os.path.join(root, f"{prefix}_{model}"))
    p = dict(zip(xs, ys))
    n = DAYS[prefix]
    return sum(p.get(t, 0) if t <= max(xs) else 0 for t in range(n)) / (ys[0] * n)


def weighted_eci(run):
    c = collections.Counter(json.loads(x).get("model") for x in open(os.path.join(run, "turns.jsonl")))
    t = sum(c.values())
    return sum(ECI_OF[m] * n for m, n in c.items()) / t, {m: round(n / t, 3) for m, n in c.items()}


def main(root="/home/user/mono1", out=os.path.join(HERE, "eci_mixed.png"), measures=None):
    measures = measures or MEASURES
    IM.WINDOW = 60
    fig, axes = plt.subplots(2, 2, figsize=(13, 9.5))
    report = []
    for row, (wname, prefix, monos, mixed) in enumerate(WORLDS):
        mono = {m: dict(IM.measures(root, prefix, m), **{"person-days": person_days(root, prefix, m)}) for m in monos}
        mix = [(dict(IM.measures(root, wp, wm), **{"person-days": person_days(root, wp, wm)}),
                *weighted_eci(os.path.join(root, f"{wp}_{wm}")), label, col) for wp, wm, label, col in mixed]
        for c, (key, ylabel, scale) in enumerate(measures):
            ax = axes[row][c]
            if prefix == "m1b" and key == "refused / acts":           # no correlation among Fallowmere's monocultures: left out (Zach)
                ax.axis("off")
                continue
            x = [ECI[m] for m in monos]
            y = [float(mono[m][key]) * scale for m in monos]
            mx, my = sum(x) / len(x), sum(y) / len(y)
            slope = sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x)
            xs = [min(x) - 2, max(x) + 6]
            ax.plot(xs, [my + slope * (v - mx) for v in xs], color="#bbb", lw=1.2, zorder=1)
            for m, a, b in zip(monos, x, y):
                ax.plot([a], [b], "o", ms=9, color=COLOUR[m], mec="white", mew=1.4, zorder=3)
                ax.annotate(LABEL[m], (a, b), xytext=(6, 3), textcoords="offset points", fontsize=7.5, color="#444")
            for r, we, share, label, col in mix:
                yv = float(r[key]) * scale
                pred = my + slope * (we - mx)
                ax.plot([we], [yv], "D", ms=9, color="white", mec=col, mew=2.2, zorder=4)
                ax.plot([we, we], [pred, yv], color=col, lw=1, ls=":", zorder=2)
                ax.annotate(f"{label}\n(weighted ECI {we:.1f})", (we, yv), xytext=(6, -14), textcoords="offset points", fontsize=7.5,
                            color=col)
                report.append({"world": wname, "measure": ylabel, "arm": label, "weighted_eci": round(we, 1), "shares": share,
                               "actual": round(yv, 2), "line_predicts": round(pred, 2)})
            ax.set_title(f"{wname}: {ylabel}", loc="left", fontsize=9.5)
            ax.set_xlabel("Epoch Capabilities Index (mixed arms: weighted by their share of decisions)", fontsize=7.5)
            ax.set_ylim(bottom=0)
            ax.grid(color="#eee", lw=0.8)
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
            for s in ("left", "bottom"):
                ax.spines[s].set_color("#bbb")
            ax.tick_params(labelsize=7.5, colors="#555")
    fig.suptitle("Mixed households against the monocultures' ECI line (circles: monocultures; diamonds: mixed; dotted: distance "
                 "from the line)", x=0.01, ha="left", fontsize=11)
    fig.text(0.01, 0.005, "Lines fitted to the monocultures only (Fallowmere: three models). ECI: Epoch AI, 29 Nov 2026; Fable 5.2 173. "
             "One run each.", fontsize=7, color="#555")
    fig.tight_layout(rect=(0, 0.02, 1, 0.96))
    fig.savefig(out, dpi=150)
    json.dump(report, open(out.replace(".png", ".json"), "w"), indent=1)
    for r in report:
        print(r)
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:2])
    main(*sys.argv[1:2], out=os.path.join(HERE, "eci_mixed_pd.png"), measures=PD_MEASURES)   # missed meals and person-days (Zach)
