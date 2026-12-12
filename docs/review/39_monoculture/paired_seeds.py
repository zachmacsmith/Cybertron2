"""Haiku 5.5 against Sonnet 5.5, paired by seed (Zach, 12 Dec: "try a paired analysis for the shared haiku and sonnet runs").

The engine draws all its chance from World.rng(seed, parts...), keyed by labels such as ("hazard", day, name), so two runs with one
seed should share much of their world (weather, wild growth, frailty, blight) whatever the agents do. Part 1 checks that: the wild
food on every parcel each day (days.jsonl "wild"/"shared"), as its deviation from the average of the runs, correlated between runs with the same seed and different models, and
between runs with the same model and different seeds. Part 2 pairs the outcomes by seed: the differences, a paired t-test, an exact
sign-flip test, and the spread of the differences against what unpaired runs would give.

    python3 docs/review/39_monoculture/paired_seeds.py [/home/user/mono1]
"""
import itertools
import json
import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
INK, MUTED, BLUE, ORANGE = "#333333", "#777777", "#2a78d6", "#eb6834"
WORLDS = [("The Scattering", "m5", 50, 16), ("Fallowmere", "m1b", 60, 12)]
SEEDS = (2311, 2312, 2313)


def run_name(pre, model, seed):
    return f"{pre}_{model}" if seed == 2311 else f"{pre}_{model}_s{seed}"


def finished(root, pre, model, seed, days):
    p = os.path.join(root, run_name(pre, model, seed), "days.jsonl")
    if not os.path.exists(p):
        return False
    rows = [json.loads(x) for x in open(p)]
    last = rows[-1]
    gone = not ((set(last.get("ate") or {}) | set(last.get("slept") or {})) - set(last.get("deaths") or []))
    return len(rows) >= days or gone


def wild(root, run, days):
    """{(day, node, item, parcel): amount} from each day's wild shared food."""
    out = {}
    for x in open(os.path.join(root, run, "days.jsonl")):
        d = json.loads(x)
        if d["day"] >= days:
            break
        for node, items in ((d.get("wild") or {}).get("shared") or {}).items():
            for item, parcels in items.items():
                for parcel, v in parcels.items():
                    out[(d["day"], node, item, parcel)] = v
    return out


def corr(a, b):
    keys = sorted(set(a) & set(b))
    x, y = [a[k] for k in keys], [b[k] for k in keys]
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sxy = sum((p - mx) * (q - my) for p, q in zip(x, y))
    sxx, syy = sum((p - mx) ** 2 for p in x), sum((q - my) ** 2 for q in y)
    return sxy / math.sqrt(sxx * syy), len(keys)


def tcdf2(t, df):
    """Two-sided p for a t statistic (no scipy needed): regularised incomplete beta by continued fraction."""
    x = df / (df + t * t)
    a, b = df / 2, 0.5

    def cf(x):
        qab, qap, qam = a + b, a + 1, a - 1
        c, d = 1.0, 1 - qab * x / qap
        d = 1 / d
        h = d
        for m in range(1, 200):
            m2 = 2 * m
            aa = m * (b - m) * x / ((qam + m2) * (a + m2))
            d = 1 / (1 + aa * d)
            c = 1 + aa / c
            h *= d * c
            aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
            d = 1 / (1 + aa * d)
            c = 1 + aa / c
            h *= d * c
        return h
    lb = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    return math.exp(lb) * cf(x) / a


def sd(v):
    m = sum(v) / len(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1)) if len(v) > 1 else float("nan")


def main(root="/home/user/mono1"):
    import seed_spread as SS
    spread = json.load(open(os.path.join(HERE, "seed_spread.json")))
    report = {}
    fig, axes = plt.subplots(1, 4, figsize=(16, 4.8), gridspec_kw={"width_ratios": [1, 1, 1, 1]})
    col = 0
    for wname, pre, days, founders in WORLDS:
        seeds = [s for s in SEEDS if finished(root, pre, "haiku55", s, days) and finished(root, pre, "sonnet55", s, days)]
        if not seeds:
            continue
        # part 1: is the world shared by seed?
        W = {(m, s): wild(root, run_name(pre, m, s), days) for m in ("haiku55", "sonnet55") for s in seeds}
        keys = set.intersection(*[set(v) for v in W.values()])            # raw amounts correlate 0.9+ whatever the seed (the map and
        avg = {k: sum(v[k] for v in W.values()) / len(W) for k in keys}  # the season decide them), so compare each run's deviation
        W = {ms: {k: v[k] - avg[k] for k in keys} for ms, v in W.items()}   # from the average of these runs
        same_seed = [corr(W[("haiku55", s)], W[("sonnet55", s)])[0] for s in seeds]
        same_model = [corr(W[(m, a)], W[(m, b)])[0] for m in ("haiku55", "sonnet55") for a, b in itertools.combinations(seeds, 2)]
        # part 2: outcomes by seed
        cached = {r["seed"]: r for r in spread[wname]["haiku55"]}
        son = {r["seed"]: r for r in (spread.get("_sonnet") or {}).get(wname, [])}
        out = {}
        for s in seeds:
            h = cached.get(s) or SS.measure(root, pre, run_name("", "haiku55", s)[1:], days)
            so = son.get(s) or SS.measure(root, pre, run_name("", "sonnet55", s)[1:], days)
            out[s] = {"haiku": {k: h[k] for k in ("person_days", "missed10")}, "sonnet": {k: so[k] for k in ("person_days", "missed10")}}
        allh = [r["person_days"] for r in spread[wname]["haiku55"]]
        res = {"seeds": seeds, "wild_r_same_seed": same_seed, "wild_r_same_model": same_model, "runs": out}
        for key in ("person_days", "missed10"):
            d = [out[s]["sonnet"][key] - out[s]["haiku"][key] for s in seeds]
            n = len(d)
            md, sdd = sum(d) / n, sd(d)
            hs, ss = [out[s]["haiku"][key] for s in seeds], [out[s]["sonnet"][key] for s in seeds]
            r_hs = corr(dict(enumerate(hs)), dict(enumerate(ss)))[0] if n > 2 else float("nan")
            t = md / (sdd / math.sqrt(n)) if n > 1 and sdd > 0 else float("nan")
            p_t = tcdf2(t, n - 1) if t == t else float("nan")
            flips = [sum(x * sg for x, sg in zip(d, signs)) / n for signs in itertools.product((1, -1), repeat=n)]
            p_flip = sum(abs(f) >= abs(md) - 1e-12 for f in flips) / len(flips)
            unpaired = math.sqrt(sd(hs) ** 2 + sd(ss) ** 2) if n > 1 else float("nan")
            res[key] = {"diffs": d, "mean": md, "sd_diff": sdd, "sd_unpaired": unpaired, "r_across_seeds": r_hs, "t": t,
                        "p_t": p_t, "p_signflip": p_flip, "min_p_signflip": 2 / 2 ** n}
        report[wname] = res
        # chart: person-days, Haiku -> Sonnet by seed, with all Haiku runs as ticks
        for key, label in (("person_days", "person-days per founder-day"), ("missed10", "missed meals per 10 person-days")):
            ax = axes[col]
            col += 1
            for s in seeds:
                a, b = out[s]["haiku"][key], out[s]["sonnet"][key]
                ax.plot([0, 1], [a, b], color="#999", lw=1.2, zorder=1)
                ax.scatter([0], [a], color=BLUE, s=36, zorder=3)
                ax.scatter([1], [b], color=ORANGE, s=36, zorder=3)
                ax.text(1.06, b, str(s), va="center", fontsize=7.5, color=MUTED)
            if key == "person_days":
                others = [v for k, v in zip([r["seed"] for r in spread[wname]["haiku55"]], allh) if k not in seeds]
                ax.scatter([0] * len(others), others, facecolor="white", edgecolor=BLUE, s=22, zorder=2, lw=1)
            r = res[key]
            ax.set_title(f"{wname}: {label}\nSonnet − Haiku by seed: {', '.join(f'{x:+.2f}' for x in r['diffs'])}\n"
                         f"paired t p = {r['p_t']:.3f}; sign-flip p = {r['p_signflip']:.2f} (smallest possible {r['min_p_signflip']:.2f})",
                         loc="left", fontsize=8.5, color=INK)
            ax.set_xticks([0, 1])
            ax.set_xticklabels(["Haiku 5.5", "Sonnet 5.5"], fontsize=8.5)
            ax.set_xlim(-0.3, 1.35)
            for sp in ("top", "right"):
                ax.spines[sp].set_visible(False)
            for sp in ("left", "bottom"):
                ax.spines[sp].set_color("#bbb")
            ax.tick_params(labelsize=7.5, colors="#555")
            ax.grid(axis="y", color="#ececec", lw=0.8)
    for ax in axes[col:]:
        ax.set_visible(False)
    fig.suptitle("Haiku 5.5 against Sonnet 5.5, paired by seed: a line joins the two models' runs on one seed (hollow: Haiku's other seeds)",
                 x=0.01, ha="left", fontsize=11, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(os.path.join(HERE, "paired_seeds.png"), dpi=150)
    json.dump(report, open(os.path.join(HERE, "paired_seeds.json"), "w"), indent=1)
    for w, r in report.items():
        print(f"\n{w}: seeds {r['seeds']}")
        print(f"  wild food deviations, r between runs: same seed, different model {[round(x, 3) for x in r['wild_r_same_seed']]}; "
              f"same model, different seed {[round(x, 3) for x in r['wild_r_same_model']]}")
        for key in ("person_days", "missed10"):
            k = r[key]
            print(f"  {key}: diffs {[round(x, 3) for x in k['diffs']]}  mean {k['mean']:+.3f}  sd of diffs {k['sd_diff']:.3f} "
                  f"(unpaired would be {k['sd_unpaired']:.3f})  r(Haiku, Sonnet) across seeds {k['r_across_seeds']:.2f}  "
                  f"paired t {k['t']:.2f} p {k['p_t']:.4f}  sign-flip p {k['p_signflip']:.3f}")


if __name__ == "__main__":
    main(*sys.argv[1:])
