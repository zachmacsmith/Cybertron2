"""Meals not eaten per 10 founder-nights, every arm of Fallowmere and the Scattering on each world's original engine (Zach, 12 Dec:
"try the meals not eaten per founder night"; O-226). The cumulative missed-meals rate (all_hunger.py) divides by person-days, so a
person who starves leaves the count after three to six missed nights (engine/night.py: the hazard from the third missed night in a
row, certain at the sixth), and a run that dies out is read over a shorter, easier window. Here every run is read over the same whole
window against the same base, the founders: each night counts the meals missed by the living plus one for every founder's seat left
empty (founders minus people alive, when fewer are alive than founded), and a run that has died out counts every founder's meal as
not eaten until the window ends. Births fill empty seats; a population above its founders counts no empty seats.

Top row: the running figure (so far, per 10 founder-nights so far). Bottom row: the whole-window figure for each arm, split into the
two parts (empty seats, missed by the living), with the person-days per founder-day each arm reached; a model with repeat runs is the
mean of its runs, its runs as dots.

    python3 docs/review/39_monoculture/founder_meals.py [/home/user/mono1]
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import all_hunger as AH  # noqa: E402
import seed_hunger as H  # noqa: E402

INK, MUTED = "#333333", "#777777"
FOUNDERS = {0: 12, 1: 16}


def nights(root, run, founders, last):
    """Per night 0..last: (missed by the living, empty founders' seats, people alive); None for nights past a run that stopped
    alive before the window's end."""
    H.LAST = last
    rows = H.daily(root, run)
    dead = H.died_out(root, run)
    out = []
    for t in range(last + 1):
        if t < len(rows):
            alive, missed = rows[t]
            out.append((missed, max(0, founders - alive), alive))
        elif dead is not None:
            out.append((0, founders, 0))
        else:
            out.append(None)
    return out, dead


def main(root="/home/user/mono1"):
    fig, axes = plt.subplots(2, 2, figsize=(15, 10.5), gridspec_kw={"height_ratios": [1.15, 1]})
    res = {}
    for col_i, (title, last, arms) in enumerate(AH.WORLDS):
        F = FOUNDERS[col_i]
        al, ab = axes[0][col_i], axes[1][col_i]
        res[title] = {}
        handles = []
        bars = []
        for name, col, runs in arms:
            runs = [r for r in runs if os.path.exists(os.path.join(root, r, "days.jsonl"))]
            per = []
            for r in runs:
                ns, dead = nights(root, r, F, last)
                cum, sm = [], 0
                for t, n in enumerate(ns):
                    if n is None:
                        cum.append(float("nan"))
                        continue
                    sm += n[0] + n[1]
                    cum.append(10 * sm / (F * (t + 1)))
                full = all(n is not None for n in ns)
                k = len([n for n in ns if n is not None])
                whole = {"run": r, "full": full, "nights": k, "dead": dead,
                         "missed": 10 * sum(n[0] for n in ns if n) / (F * k),
                         "empty": 10 * sum(n[1] for n in ns if n) / (F * k),
                         "pdfd": sum(n[2] for n in ns if n) / (F * k), "cum": cum}
                per.append(whole)
            n = len(per)
            if n == 1:
                p = per[0]
                al.plot(range(last + 1), p["cum"], color=col, lw=2.2 if "heads" in name else 1.8)
                if p["dead"] is not None:
                    al.scatter([p["dead"]], [p["cum"][p["dead"]]], s=40, facecolor="white", edgecolor=col, linewidth=1.3, zorder=5)
            else:
                for p in per:
                    al.plot(range(last + 1), p["cum"], color=col, lw=0.8, alpha=0.25)
                    if p["dead"] is not None:
                        al.scatter([p["dead"]], [p["cum"][p["dead"]]], s=18, facecolor="white", edgecolor=col, linewidth=1.1,
                                   zorder=5, alpha=0.5)
                m = [sum(p["cum"][t] for p in per) / n if all(p["cum"][t] == p["cum"][t] for p in per) else float("nan")
                     for t in range(last + 1)]
                al.plot(range(last + 1), m, color=col, lw=2.2)
            handles.append(Line2D([], [], color=col, lw=2.2, label=name + (f" (mean of {n} runs)" if n > 1 else "")))
            mean = {k: sum(p[k] for p in per) / n for k in ("missed", "empty", "pdfd")}
            short = [p for p in per if not p["full"]]
            bars.append((name, col, mean, per, short))
            res[title][name] = {"runs": [{k: v for k, v in p.items() if k != "cum"} for p in per],
                                **{k: round(v, 3) for k, v in mean.items()}, "total": round(mean["missed"] + mean["empty"], 3)}
        H.LAST = last
        AH.style(al, last)
        al.set_ylim(0, 10)
        al.set_title(f"{title}\nmeals not eaten so far, per 10 founder-nights so far", loc="left", fontsize=9.5, color=INK)
        al.legend(handles=handles + [H.ring_handle()], loc="upper left", frameon=False, fontsize=8)
        bars.sort(key=lambda b: b[2]["missed"] + b[2]["empty"])
        ys = range(len(bars))
        for y, (name, col, m, per, short) in zip(ys, bars):
            ab.barh(y, m["empty"], color=col, height=0.62, alpha=0.45)
            ab.barh(y, m["missed"], left=m["empty"], color=col, height=0.62)
            tot = m["missed"] + m["empty"]
            note = f"  {tot:.2f}   (person-days/founder-day {m['pdfd']:.2f})"
            if short:
                note += f"  ran to day {short[0]['nights'] - 1}"
            far = max([tot] + [p["missed"] + p["empty"] for p in per])
            ab.text(far + 0.08, y, note, va="center", fontsize=7.5, color=INK)
            if len(per) > 1:
                ab.scatter([p["missed"] + p["empty"] for p in per], [y] * len(per), s=10, color=INK, zorder=5)
        ab.set_yticks(list(ys))
        ab.set_yticklabels([b[0] + (f" ({len(b[3])})" if len(b[3]) > 1 else "") for b in bars], fontsize=8, color=INK)
        ab.set_xlim(0, 10)
        ab.grid(axis="x", color="#ececec", lw=0.8)
        for s in ("top", "right"):
            ab.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ab.spines[s].set_color("#bbb")
        ab.tick_params(labelsize=7.5, colors="#555")
        ab.set_xlabel("meals not eaten per 10 founder-nights, whole window (0: every founder's meal eaten; 10: none)", fontsize=8,
                      color=INK)
        ab.set_title("whole window. Pale: empty seats (deaths not replaced by births). Solid: missed by the living.\n"
                     "Dots: each run of a model with repeats", loc="left", fontsize=9, color=INK)
    fig.suptitle("Meals not eaten per founder-night: hunger and death on one base, every run read over the whole window",
                 x=0.01, ha="left", fontsize=12, color=INK)
    fig.text(0.01, 0.008, "Each night: meals missed by the living, plus one for each founder's seat left empty (founders minus people "
             "alive, when fewer). A run that died out counts every founder's meal as not eaten to the window's end. Rings: the day a "
             "population died out. A model with repeats: faint runs, bold mean.", fontsize=7, color=MUTED)
    fig.tight_layout(rect=(0, 0.02, 1, 0.96))
    fig.savefig(os.path.join(HERE, "founder_meals.png"), dpi=150)
    json.dump(res, open(os.path.join(HERE, "founder_meals.json"), "w"), indent=1)
    for title, arms in res.items():
        print(title)
        for name, d in sorted(arms.items(), key=lambda kv: kv[1]["total"]):
            shorts = [r["run"] + f" to {r['nights'] - 1}" for r in d["runs"] if not r["full"]]
            print(f"  {name:<26} total {d['total']:.2f} = empty {d['empty']:.2f} + missed {d['missed']:.2f};"
                  f" pd/fd {d['pdfd']:.2f}" + (f"  SHORT: {shorts}" if shorts else ""))
    xs = [d["pdfd"] for a in res.values() for d in a.values()]
    ys = [d["total"] for a in res.values() for d in a.values()]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    r = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (
        sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)) ** 0.5
    print(f"r (total against person-days/founder-day, all arms both worlds) = {r:.3f}")


if __name__ == "__main__":
    main(*sys.argv[1:])
