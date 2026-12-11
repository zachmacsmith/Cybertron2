"""Seed spread of Haiku 5.5 (Zach, 11 Dec: "repeated runs of the cheaper models ... with varied seeds etc. to try and measure
variation"; "don't do the sonnets just haikus for now"). Six Haiku 5.5 runs per world on each world's original engine (Fallowmere
008566eb, the Scattering 00c8cb9b): the original arm (seed 2311) and five repeats, seeds 2312 to 2316. The measures are those of
pareto_cost.py and intermediate_measures.py over the same windows (Fallowmere days 0 to 59, the Scattering 0 to 49): alive at the
window's end, person-days per founder-day, missed meals per 10 person-days, API-equivalent cost. The other models' single runs are
printed and drawn beside them for scale.

    python3 docs/review/39_monoculture/seed_spread.py [/home/user/mono1]
"""
import json
import os
import statistics as S
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mono_population as MP  # noqa: E402
import intermediate_measures as IM  # noqa: E402

WORLDS = [
    ("Fallowmere", "m1b", 60, ["opus55", "sonnet55"], ["heads_orig", "heads_fable"], "mono_m1"),
    ("The Scattering", "m5", 50, ["opus55", "sonnet55", "sonnet5", "sonnet45", "haiku45"], ["heads_orig"], "mono_m5"),
]
SEEDS = [None, 2312, 2313, 2314, 2315, 2316]
NAMES = {"opus55": "Opus 5.5", "sonnet55": "Sonnet 5.5", "sonnet5": "Sonnet 5", "sonnet45": "Sonnet 4.5", "haiku45": "Haiku 4.5",
         "heads_orig": "Opus heads", "heads_fable": "Fable heads"}


def measure(root, world, model, days):
    run = os.path.join(root, f"{world}_{model}")
    xs, ys, _ = MP.series(run)
    p = dict(zip(xs, ys))
    pd = sum(p.get(t, 0) if t <= max(xs) else 0 for t in range(days)) / (ys[0] * days)
    alive = p.get(days - 1, 0) if days - 1 <= max(xs) else 0
    IM.WINDOW = days
    r = IM.measures(root, world, model)
    rows = [json.loads(x) for x in open(os.path.join(run, "days.jsonl"))][:days]
    died = None if alive else max(xs)
    return dict(founders=ys[0], alive=alive, died_out=died, person_days=pd,
                missed10=10 * float(r["outcome: missed meals / person-day"]), cost=float(rows[-1].get("cost_usd") or 0))


def main(root="/home/user/mono1"):
    out = {}
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.6))
    keys = [("person_days", "Person-days per founder-day"), ("missed10", "Missed meals per 10 person-days"), ("cost", "Cost ($)")]
    for wi, (wname, pre, days, others, heads, hpre) in enumerate(WORLDS):
        reps = []
        for s in SEEDS:
            m = "haiku55" if s is None else f"haiku55_s{s}"
            reps.append(dict(seed=s or 2311, **measure(root, pre, m, days)))
        out.setdefault("_sonnet", {})
        if os.path.exists(os.path.join(root, f"{pre}_sonnet55_s2312")):                 # Sonnet 5.5 repeats (the Scattering, 11 Dec)
            son = []
            for s in [None] + [x for x in range(2312, 2317) if os.path.exists(os.path.join(root, f"{pre}_sonnet55_s{x}"))]:
                son.append(dict(seed=s or 2311, **measure(root, pre, "sonnet55" if s is None else f"sonnet55_s{s}", days)))
            out["_sonnet"][wname] = son
            print(f"\n{wname}: Sonnet 5.5, {len(son)} runs")
            for r in son:
                print(f"  Sonnet 5.5 s{r['seed']:<4}{r['alive']:>6}{str(r['died_out'] or ''):>9}{r['person_days']:>8.3f}"
                      f"{r['missed10']:>10.2f}{r['cost']:>8.2f}")
            for k, _ in keys:
                v = [r[k] for r in son]
                print(f"  {k:<14} mean {S.mean(v):.3f}  sd {S.stdev(v):.3f}  range {min(v):.3f} to {max(v):.3f}")
        oth = {NAMES[o]: measure(root, pre, o, days) for o in others}
        oth.update({NAMES[h]: measure(root, hpre, h, days) for h in heads})
        out[wname] = dict(haiku55=reps, others=oth)
        print(f"\n{wname} (days 0 to {days - 1}, {reps[0]['founders']} founders)")
        print(f"  {'run':<16}{'alive':>6}{'died out':>9}{'pd/fd':>8}{'missed/10':>10}{'cost':>8}")
        for r in reps:
            print(f"  Haiku 5.5 s{r['seed']:<5}{r['alive']:>6}{str(r['died_out'] or ''):>9}{r['person_days']:>8.3f}"
                  f"{r['missed10']:>10.2f}{r['cost']:>8.2f}")
        for k, _ in keys:
            v = [r[k] for r in reps]
            print(f"  {k:<14} mean {S.mean(v):.3f}  sd {S.stdev(v):.3f}  range {min(v):.3f} to {max(v):.3f}")
        print(f"  alive at end: {sorted(r['alive'] for r in reps)}; died out: {sum(1 for r in reps if r['alive'] == 0)} of 6")
        for n, r in oth.items():
            print(f"  {n:<16}{r['alive']:>6}{str(r['died_out'] or ''):>9}{r['person_days']:>8.3f}{r['missed10']:>10.2f}{r['cost']:>8.2f}")
        for ki, (k, label) in enumerate(keys):
            ax = axes[ki]
            y0 = wi * (len(others) + len(heads) + 2)
            ax.scatter([r[k] for r in reps], [y0] * 6, color="#2a78d6", s=40, zorder=3, edgecolor="white", linewidth=1)
            ax.scatter([reps[0][k]], [y0], color="#2a78d6", s=90, marker="o", facecolor="none", zorder=4, linewidth=1.5)
            labels = [(y0, f"{wname}: Haiku 5.5 (6 seeds)")]
            son = out.get("_sonnet", {}).get(wname)
            for j, (n, r) in enumerate(oth.items()):
                if n == "Sonnet 5.5" and son:                                  # Sonnet 5.5 with repeats: its runs, the original ringed
                    ax.scatter([x[k] for x in son], [y0 + j + 1] * len(son), color="#eb6834", s=40, zorder=3, edgecolor="white", linewidth=1)
                    ax.scatter([son[0][k]], [y0 + j + 1], s=90, facecolor="none", edgecolor="#eb6834", zorder=4, linewidth=1.5)
                    labels.append((y0 + j + 1, f"{wname}: Sonnet 5.5 ({len(son)} seeds)"))
                    continue
                ax.scatter([r[k]], [y0 + j + 1], color="#555555", s=36, marker="D" if "heads" in n else "o", zorder=3)
                labels.append((y0 + j + 1, f"{wname}: {n}"))
            ax.set_title(label, fontsize=10)
            ax.grid(axis="x", color="#e5e5e5", linewidth=0.8)
            ax.spines[["top", "right", "left"]].set_visible(False)
            if ki == 0:
                out.setdefault("_labels", []).extend(labels)
    labels = out.pop("_labels")
    for wname, son in out.pop("_sonnet").items():
        out[wname]["sonnet55"] = son
    for ki, ax in enumerate(axes):
        ax.set_yticks([l[0] for l in labels])
        ax.set_yticklabels([l[1] for l in labels] if ki == 0 else [], fontsize=8.5)
        ax.tick_params(axis="y", length=0)
        ax.invert_yaxis()
    axes[2].set_xscale("log")
    fig.suptitle("Haiku 5.5 across six seeds (blue) and Sonnet 5.5 across three in the Scattering (orange), the original seed ringed, "
                 "against the other models' single runs (grey)",
                 fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "seed_spread.png"), dpi=150)
    json.dump(out, open(os.path.join(HERE, "seed_spread.json"), "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:])
