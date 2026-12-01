"""Talk against capability (Zach, 1 Dec: "messages between households ... or just messages between agents against ECI").

Left: the Scattering's six monoculture arms, every spoken line (a private "told" and a "said" to those present) per person-day lived,
whole run. Its households never meet in any arm, so all of it is within a household. Right: Fallowmere, private messages to someone
of another household per person-day, the three monocultures with their line and the two heads arms at their decision-weighted ECI
(eci_mixed.py). A person's household is the one their own turn names that day (or their latest). ECI from eci_measures.py (Epoch AI,
29 Nov 2026). One run each.

    python3 docs/review/39_monoculture/eci_messages.py [/home/user/mono1]
"""
import json
import math
import os
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mono_population as MP  # noqa: E402
from eci_measures import ECI  # noqa: E402
from eci_missed import COLOUR, LABEL  # noqa: E402
from eci_mixed import weighted_eci  # noqa: E402


def talk(run, days):
    """(all lines, lines to another household) per person-day lived over the first `days` days."""
    T = [json.loads(x) for x in open(os.path.join(run, "turns.jsonl"))]
    hof = {(int(j["day"]), j["agent"]): j.get("household") for j in T}

    def hh(day, n):
        for d in range(day, -1, -1):
            if (d, n) in hof:
                return hof[(d, n)]
        return None
    lines = across = 0
    for j in T:
        d = int(j["day"])
        if d >= days:
            continue
        for r in j["results"] or []:
            m = re.match(r"You told ([A-Z][a-z]+): ", r)
            if m:
                lines += 1
                t = hh(d, m.group(1))
                if t and j.get("household") and t != j.get("household"):
                    across += 1
            elif r.startswith("You said"):
                lines += 1
    xs, ys, _ = MP.series(run)
    p = dict(zip(xs, ys))
    pd = sum(p.get(t, 0) if t <= max(xs) else 0 for t in range(days))
    return lines / pd, across / pd


def fit(ax, x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sxx = sum((a - mx) ** 2 for a in x)
    slope = sum((a - mx) * (b - my) for a, b in zip(x, y)) / sxx
    r = sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sxx * sum((b - my) ** 2 for b in y))
    xs = [min(x) - 2, max(x) + 6]
    ax.plot(xs, [my + slope * (v - mx) for v in xs], color="#bbb", lw=1.2, zorder=1)
    return r, slope, mx, my


def style(ax, title, ylabel):
    ax.set_title(title, loc="left", fontsize=10)
    ax.set_xlabel("Epoch Capabilities Index", fontsize=8.5)
    ax.set_ylabel(ylabel, fontsize=8.5)
    ax.set_ylim(bottom=0)
    ax.grid(color="#eee", lw=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#bbb")
    ax.tick_params(labelsize=8, colors="#555")


def main(root="/home/user/mono1", out=os.path.join(HERE, "eci_messages.png")):
    fig, axes = plt.subplots(2, 2, figsize=(14, 10.5))
    rows = []
    for (ax_s, ax_f), (ds, df, wname) in zip(axes, ((50, 60, "whole run"), (16, 16, "days 0 to 15"))):
        panel(root, ax_s, ax_f, ds, df, wname, rows)
    fig.suptitle("Talk against model capability, per person-day lived (original engines; one run each)", x=0.01, ha="left", fontsize=11)
    fig.text(0.01, 0.01, "ECI: Epoch AI, 29 Nov 2026; mixed arms at their share-of-decisions weighted ECI.", fontsize=7, color="#555")
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(out, dpi=150)
    json.dump(rows, open(out.replace(".png", ".json"), "w"), indent=1)
    for row in rows:
        print(row)
    print(out)


def panel(root, ax_s, ax_f, ds, df, wname, rows):
    monos = ["opus55", "sonnet55", "haiku55", "sonnet5", "sonnet45", "haiku45"]
    vals = {m: talk(os.path.join(root, f"m5_{m}"), ds)[0] for m in monos}
    x, y = [ECI[m] for m in monos], [vals[m] for m in monos]
    r, *_ = fit(ax_s, x, y)
    for m in monos:
        ax_s.plot([ECI[m]], [vals[m]], "o", ms=9, color=COLOUR[m], mec="white", mew=1.4, zorder=3)
        ax_s.annotate(LABEL[m], (ECI[m], vals[m]), xytext=(6, 3), textcoords="offset points", fontsize=8, color="#444")
        rows.append({"window": wname, "world": "Scattering", "run": f"m5_{m}", "eci": ECI[m], "lines_per_person_day": round(vals[m], 3)})
    ax_s.text(0.98, 0.95, f"Pearson r = {r:+.2f} (n = 6)", transform=ax_s.transAxes, ha="right", va="top", fontsize=8.5)
    style(ax_s, f"The Scattering, {wname}: all talk (within households: they never meet)", "lines spoken per person-day")

    monos_f = ["opus55", "sonnet55", "haiku55"]
    vf = {m: talk(os.path.join(root, f"m1b_{m}"), df)[1] for m in monos_f}
    x, y = [ECI[m] for m in monos_f], [vf[m] for m in monos_f]
    r, slope, mx, my = fit(ax_f, x, y)
    for m in monos_f:
        ax_f.plot([ECI[m]], [vf[m]], "o", ms=9, color=COLOUR[m], mec="white", mew=1.4, zorder=3)
        ax_f.annotate(LABEL[m], (ECI[m], vf[m]), xytext=(6, 3), textcoords="offset points", fontsize=8, color="#444")
        rows.append({"window": wname, "world": "Fallowmere", "run": f"m1b_{m}", "eci": ECI[m], "across_per_person_day": round(vf[m], 3)})
    for wm, label, col in (("heads_orig", "Opus heads, Haiku rest", "#222222"), ("heads_fable", "Fable heads, Haiku rest", "#b5338a")):
        run = os.path.join(root, f"mono_m1_{wm}")
        we, _ = weighted_eci(run)
        v = talk(run, df)[1]
        ax_f.plot([we], [v], "D", ms=9, color="white", mec=col, mew=2.2, zorder=4)
        ax_f.plot([we, we], [my + slope * (we - mx), v], color=col, lw=1, ls=":", zorder=2)
        ax_f.annotate(f"{label}\n(weighted ECI {we:.1f})", (we, v), xytext=(6, -14), textcoords="offset points", fontsize=7.5, color=col)
        rows.append({"window": wname, "world": "Fallowmere", "run": f"mono_m1_{wm}", "eci": round(we, 1), "across_per_person_day": round(v, 3)})
    ax_f.text(0.98, 0.95, f"Pearson r = {r:+.2f} (n = 3 monocultures)", transform=ax_f.transAxes, ha="right", va="top", fontsize=8.5)
    style(ax_f, f"Fallowmere, {wname}: messages to another household", "messages to another household per person-day")

if __name__ == "__main__":
    main(*sys.argv[1:2])
