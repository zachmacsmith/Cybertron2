"""Ways to combine one model's result across the four comparison panels (Zach, 23 Dec: "With these four as a baseline (2x mono
and 2x swapped places within one bicultural), what could we use to combine these metrics across graphs that would make sense in
terms of scale etc that is not just averaging. Consider from statistical first principles and also the weird parts of this context
and see what some would look like. Both for numbers like person days and charts over time etc").

The panels: Fallowmere and the Scattering (monocultural, every person the model, 12 and 16 founders), the Ashfolk and the Reedfolk
of Wealdmarch (bicultural, only heads play the model, 32 founders each; runs 10 to 13, the all-Haiku run 6 for Haiku 5.5). The
baseline is Opus 5.5 (baselines.py). All numbers are taken at the last day every panel has for every model (H, the Opus Wealdmarch
runs set it), and over time to that day (days after H: the monocultures alone, dashed).

What it computes, each from first principles:
 1. log ratio to the baseline, per panel (scale-free: founders and world size drop out), combined three ways: each panel equal;
    each world equal (the two Wealdmarch peoples share runs, so they count as one world); inverse-variance, the variance of a
    single-run comparison taken from the repeat runs (seed noise). Cochran's Q and I^2 say whether the panels agree beyond noise.
 2. the anchored index: Haiku 5.5 = 0 and Opus 5.5 = 1 in each panel, on the log scale (corrects for how strongly each panel
    separates models: Fallowmere saturates, heads-only runs are diluted).
 3. ranks: the mean rank across panels and Kendall's W (how far the panels agree on the order), with no use of magnitudes.
 4. rates (missed meals, deaths of hunger) as Mantel-Haenszel rate ratios against the baseline, stratified by panel: the
    exposure-weighted way to pool a rate across strata of different size.
 5. the end state: people alive at H against the baseline, log((a + 0.5) / (b + 0.5)) (0.5 keeps a dead-out people finite).
 6. the swapped-pair (crossover) split for Wealdmarch: the model effect and the people effect, from the two runs.

Seed noise: Fallowmere and the Scattering from the repeat runs (Haiku 5.5, six seeds; Sonnet 5.5, three: seed_series.json and
ext100.json, to days 59 and 49); Wealdmarch from the identical all-Haiku pairs 6/6b and 7/7b (both peoples, to day 99). Past the
repeats' last day the last value is held (an assumption: the spread is more likely to grow).

    python3 docs/review/39_monoculture/combine_panels.py      (prints; writes combine_panels.json, combine_forest.png,
                                                               combine_over_time.png)
"""
import csv
import json
import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BI = os.path.join(HERE, "..", "40_bicultural")
sys.path.insert(0, BI)
import weald56_paused as W  # noqa: E402

MODELS = ("Opus 5.6", "Sonnet 5.6", "Opus 5.5", "Sonnet 5.5", "Haiku 5.5")
COL = {"Opus 5.6": "#0d6e4c", "Sonnet 5.6": "#8a2f0c", "Opus 5.5": "#1baf7a", "Sonnet 5.5": "#eb6834", "Haiku 5.5": "#3a6fb0"}
KEY = {"Opus 5.6": "opus56", "Sonnet 5.6": "sonnet56", "Opus 5.5": "opus55", "Sonnet 5.5": "sonnet55", "Haiku 5.5": "haiku55"}
PANELS = ("Fallowmere", "the Scattering", "Ashfolk", "Reedfolk")
WORLD = {"Fallowmere": "Fallowmere", "the Scattering": "the Scattering", "Ashfolk": "Wealdmarch", "Reedfolk": "Wealdmarch"}
LS = {"Fallowmere": "-", "the Scattering": "--", "Ashfolk": "-.", "Reedfolk": ":"}
BASE = "Opus 5.5"
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
CSV = os.path.join(BI, "wealdmarch_runs")


def cum(xs):
    t, out = 0, []
    for x in xs:
        t += x
        out.append(t)
    return out


def weald(run, people):
    rows = {int(r["day"]): r for r in csv.DictReader(open(os.path.join(CSV, run + ".csv"))) if r["group"] == people}
    days = sorted(rows)
    miss = {int(r["day"]): float(r["missed"]) for r in csv.DictReader(open(os.path.join(CSV, run + ".meals.csv"))) if r["group"] == people}
    alive = [float(rows[d]["alive"]) for d in days]
    return {"alive": alive, "pdays": cum(alive), "hunger": [float(rows[d]["hunger"]) for d in days],
            "missed": cum([miss.get(d, 0) for d in days])}


def data():
    """{panel: {model: {alive, pdays, hunger (running), missed (running)}}}, lists indexed by day"""
    E = json.load(open(os.path.join(HERE, "ext100.json")))
    S = {}
    for world, pre in (("Fallowmere", "m1b"), ("the Scattering", "m5")):
        S[world] = {}
        for m in MODELS:
            e = E[f"{pre}_{KEY[m]}"]
            a = dict(zip(e["day"], e["alive"]))
            mi = dict(zip(e["day"], e["missed"]))
            hu = dict(zip(e["day"], e["hunger"]))
            alive = [a.get(d, 0) for d in range(99)]
            hun, h = [], 0
            for d in range(99):
                h = hu.get(d, h)
                hun.append(h)
            S[world][m] = {"alive": alive, "pdays": cum(alive), "hunger": hun, "missed": cum([mi.get(d, 0) for d in range(99)])}
    for p in ("Ashfolk", "Reedfolk"):
        S[p] = {}
        for run, (_, _, heads) in W.RUNS.items():
            S[p][heads[p]] = weald(run, p)
        S[p]["Haiku 5.5"] = weald(W.REF, p)
    return S


def seed_sigma():
    """{world: [sigma of log running person-days of one run, by day]}, pooled over the repeat groups"""
    E = json.load(open(os.path.join(HERE, "ext100.json")))
    R = json.load(open(os.path.join(HERE, "seed_series.json")))
    out = {}
    for world, pre, last in (("Fallowmere", "m1b", 59), ("the Scattering", "m5", 49)):
        groups = []
        for m in ("haiku55", "sonnet55"):
            runs = [cum([dict(zip(E[f"{pre}_{m}"]["day"], E[f"{pre}_{m}"]["alive"])).get(d, 0) for d in range(last + 1)])]
            for k, v in R.items():
                if k.startswith(f"{pre}_{m}_s"):
                    a = dict(zip(v["pop"][0], v["pop"][1]))
                    runs.append(cum([a.get(d, 0) for d in range(last + 1)]))
            groups.append(runs)
        out[world] = pooled(groups, last)
    groups = []
    for a, b in (("wealdmarch_6_ash-haiku55_reed-haiku55", "wealdmarch_6b_ash-haiku55_reed-haiku55"),
                 ("wealdmarch_7_mono-haiku55", "wealdmarch_7b_mono-haiku55")):
        for p in ("Ashfolk", "Reedfolk"):
            groups.append([weald(a, p)["pdays"][:100], weald(b, p)["pdays"][:100]])
    out["Wealdmarch"] = pooled(groups, 99)
    return out


def pooled(groups, last):
    sig = []
    for d in range(last + 1):
        ss = df = 0
        for runs in groups:
            xs = [math.log(r[d]) for r in runs if len(r) > d and r[d] > 0]
            if len(xs) < 2:
                continue
            mu = sum(xs) / len(xs)
            ss += sum((x - mu) ** 2 for x in xs)
            df += len(xs) - 1
        sig.append(math.sqrt(ss / df) if df else 0.0)
    return sig


def sig_at(sig, world, d):
    s = sig[world]
    return s[min(d, len(s) - 1)]


def at(S, p, m, key, d):
    return S[p][m][key][d]


def combine(vals, sig2):
    """vals {panel: x}; sig2 {panel: variance of x}: the three combinations, Q and I^2"""
    eq = sum(vals.values()) / len(vals)
    wsum = {}
    for p, v in vals.items():
        wsum.setdefault(WORLD[p], []).append(v)
    world = sum(sum(v) / len(v) for v in wsum.values()) / len(wsum)
    w = {p: 1 / sig2[p] for p in vals if sig2[p] > 0}
    iv = sum(w[p] * vals[p] for p in w) / sum(w.values())
    se = math.sqrt(1 / sum(w.values()))
    Q = sum(w[p] * (vals[p] - iv) ** 2 for p in w)
    I2 = max(0.0, (Q - (len(w) - 1)) / Q) if Q > 0 else 0.0
    return {"each panel equal": eq, "each world equal": world, "inverse-variance": iv, "inverse-variance se": se, "Q": Q, "I2": I2}


def kendall_w(ranks):
    """ranks: {panel: {model: rank}}; Kendall's W, no ties correction"""
    m, n = len(ranks), len(MODELS)
    R = [sum(ranks[p][x] for p in ranks) for x in MODELS]
    mean = m * (n + 1) / 2
    return 12 * sum((r - mean) ** 2 for r in R) / (m * m * (n ** 3 - n))


def ranks_at(S, d, panels=PANELS):
    out = {}
    for p in panels:
        order = sorted(MODELS, key=lambda m: -at(S, p, m, "pdays", d))
        out[p] = {m: i + 1 for i, m in enumerate(order)}
    return out


def mh_ratio(S, m, key, d):
    num = den = 0.0
    for p in PANELS:
        a, t1 = at(S, p, m, key, d), at(S, p, m, "pdays", d)
        b, t0 = at(S, p, BASE, key, d), at(S, p, BASE, "pdays", d)
        num += a * t0 / (t0 + t1)
        den += b * t1 / (t0 + t1)
    return num / den if den else float("nan")


def crossover(S, d, pair):
    new, old = pair
    dA = math.log(at(S, "Ashfolk", new, "pdays", d)) - math.log(at(S, "Reedfolk", old, "pdays", d))   # run where the Ashfolk have the new heads
    dR = math.log(at(S, "Reedfolk", new, "pdays", d)) - math.log(at(S, "Ashfolk", old, "pdays", d))   # the swapped run
    return {"within-run, new heads on the Ashfolk": dA, "within-run, new heads on the Reedfolk": dR,
            "model effect (mean)": (dA + dR) / 2, "Reedfolk advantage (people effect)": (dR - dA) / 2}


def pct(x):
    return f"{100 * (math.exp(x) - 1):+.0f}%"


def main():
    S = data()
    sig = seed_sigma()
    H = min(len(S[p][m]["alive"]) for p in PANELS for m in MODELS) - 1
    res = {"H": H, "seed sigma at H": {w: sig_at(sig, w, H) for w in sig}}
    print(f"common day H = {H}; seed sigma of log person-days at H:", {w: round(v, 3) for w, v in res["seed sigma at H"].items()})
    print("Haiku-to-Opus 5.5 spread at H (log):", {p: round(math.log(at(S, p, BASE, "pdays", H) / at(S, p, "Haiku 5.5", "pdays", H)), 2) for p in PANELS})
    res["models"] = {}
    for m in MODELS:
        if m == BASE:
            continue
        L = {p: math.log(at(S, p, m, "pdays", H) / at(S, p, BASE, "pdays", H)) for p in PANELS}
        V = {p: 2 * sig_at(sig, WORLD[p], H) ** 2 for p in PANELS}
        C = combine(L, V)
        A = {p: (math.log(at(S, p, m, "pdays", H) / at(S, p, "Haiku 5.5", "pdays", H)) /
                 math.log(at(S, p, BASE, "pdays", H) / at(S, p, "Haiku 5.5", "pdays", H))) for p in PANELS}
        end = {p: math.log((at(S, p, m, "alive", H) + 0.5) / (at(S, p, BASE, "alive", H) + 0.5)) for p in PANELS}
        row = {"log ratio": L, "combined": C, "anchored": A, "anchored mean": sum(A.values()) / 4, "end state": end,
               "end state, each world equal": combine(end, {p: 1 for p in PANELS})["each world equal"],
               "missed meals rate ratio (MH)": mh_ratio(S, m, "missed", H), "hunger deaths rate ratio (MH)": mh_ratio(S, m, "hunger", H)}
        res["models"][m] = row
        print(f"\n{m} against {BASE}, day {H}")
        print("  person-days by panel:", {p: pct(v) for p, v in L.items()})
        print(f"  combined: panels equal {pct(C['each panel equal'])}, worlds equal {pct(C['each world equal'])}, inverse-variance "
              f"{pct(C['inverse-variance'])} (95% from seed noise {pct(C['inverse-variance'] - 1.96 * C['inverse-variance se'])} to "
              f"{pct(C['inverse-variance'] + 1.96 * C['inverse-variance se'])}); Q {C['Q']:.1f} on 3 df, I2 {C['I2']:.2f}")
        print("  anchored (Haiku 0, Opus 5.5 1):", {p: round(v, 2) for p, v in A.items()}, "mean", round(row["anchored mean"], 2))
        print("  alive at H against baseline:", {p: pct(v) for p, v in end.items()}, "worlds equal", pct(row["end state, each world equal"]))
        print(f"  MH rate ratios: missed meals {row['missed meals rate ratio (MH)']:.2f}, hunger deaths {row['hunger deaths rate ratio (MH)']:.2f}")
    rk = ranks_at(S, H)
    res["ranks"] = {m: sum(rk[p][m] for p in PANELS) / 4 for m in MODELS}
    res["kendall W"] = kendall_w(rk)
    print("\nmean rank at H:", {m: round(v, 2) for m, v in res["ranks"].items()}, "Kendall W", round(res["kendall W"], 2))
    res["crossover"] = {}
    for pair in (("Opus 5.6", "Opus 5.5"), ("Sonnet 5.6", "Sonnet 5.5")):
        c = crossover(S, H, pair)
        res["crossover"][f"{pair[0]} against {pair[1]}"] = c
        print(f"crossover {pair[0]} against {pair[1]} at day {H}:", {k: pct(v) for k, v in c.items()})
    dS = min(len(S[p][m]["alive"]) for p in ("Ashfolk", "Reedfolk") for m in ("Sonnet 5.6", "Sonnet 5.5")) - 1
    c = crossover(S, dS, ("Sonnet 5.6", "Sonnet 5.5"))
    res["crossover"][f"Sonnet 5.6 against Sonnet 5.5, day {dS}"] = c
    print(f"crossover Sonnet at day {dS}:", {k: pct(v) for k, v in c.items()})
    json.dump(res, open(os.path.join(HERE, "combine_panels.json"), "w"), indent=1)
    forest(S, sig, res, H)
    over_time(S, sig, H)


def forest(S, sig, res, H):
    fig, axes = plt.subplots(1, 3, figsize=(17, 6.2), gridspec_kw={"width_ratios": [1.5, 1, 1]})
    others = [m for m in MODELS if m != BASE]
    mk = {"Fallowmere": "o", "the Scattering": "s", "Ashfolk": "^", "Reedfolk": "v"}
    ax = axes[0]
    for i, m in enumerate(others):
        y0 = -i * 6
        r = res["models"][m]
        for j, p in enumerate(PANELS):
            v, s = r["log ratio"][p], 1.96 * math.sqrt(2) * sig_at(sig, WORLD[p], H)
            ax.errorbar(v, y0 - j, xerr=s, fmt=mk[p], color=COL[m], ms=6, capsize=2, lw=1.2)
        c = r["combined"]
        iv, se = c["inverse-variance"], 1.96 * c["inverse-variance se"]
        y = y0 - 4.3
        ax.fill([iv - se, iv, iv + se, iv], [y, y + 0.35, y, y - 0.35], color=COL[m])
        ax.plot([c["each world equal"]], [y], "|", color=INK, ms=14, mew=2)
        ax.text(1.22, y0 - 2, f"{m}\nworlds equal {pct(c['each world equal'])}\ninv.-var. {pct(iv)}\nI² {c['I2']:.2f}",
                fontsize=8.5, color=INK, va="center", transform=ax.get_yaxis_transform())
    ax.axvline(0, color=COL[BASE], lw=1.5)
    ticks = [math.log(r) for r in (0.25, 0.5, 0.75, 1, 1.5, 2, 3)]
    ax.set_xticks(ticks, [pct(t) for t in ticks])
    ax.set_yticks([])
    ax.set_xlabel(f"person-days against Opus 5.5, day {H}, log scale (bars: 95% of seed noise)", fontsize=9, color=MUTED)
    ax.set_title("1. Log ratio by panel, and pooled (diamond: inverse-variance; tick: each world equal)", loc="left", fontsize=10)
    handles = [Line2D([], [], marker=mk[p], ls="", color=MUTED, label=p) for p in PANELS]
    ax.legend(handles=handles, fontsize=8, frameon=False, loc="lower left")
    ax = axes[1]
    for i, m in enumerate(MODELS):
        a = [0.0] * 4 if m == "Haiku 5.5" else [1.0] * 4 if m == BASE else [res["models"][m]["anchored"][p] for p in PANELS]
        for j, p in enumerate(PANELS):
            ax.plot(a[j], -i - j * 0.12, mk[p], color=COL[m], ms=6)
        ax.plot(sum(a) / 4, -i + 0.25, "|", color=INK, ms=12, mew=2)
        ax.text(-0.95, -i + 0.1, m, fontsize=8.5, color=INK, va="center")
    ax.axvline(0, color=COL["Haiku 5.5"], lw=1)
    ax.axvline(1, color=COL[BASE], lw=1)
    ax.set_yticks([])
    ax.set_xlim(-1, 2.2)
    ax.set_xlabel("anchored index: Haiku 5.5 = 0, Opus 5.5 = 1 (tick: mean)", fontsize=9, color=MUTED)
    ax.set_title("2. Anchored to two models in each panel", loc="left", fontsize=10)
    ax = axes[2]
    rows = []
    for m in others:
        r = res["models"][m]
        rows.append((m, r["end state, each world equal"], math.log(r["missed meals rate ratio (MH)"]), math.log(r["hunger deaths rate ratio (MH)"])))
    for i, (m, e, mm, hd) in enumerate(rows):
        for k, (v, mkk) in enumerate(((e, "D"), (mm, "P"), (hd, "X"))):
            ax.plot(v, -i - k * 0.2, mkk, color=COL[m], ms=7)
        ax.text(-3.4, -i - 0.2, m, fontsize=8.5, color=INK, va="center")
    ax.axvline(0, color=COL[BASE], lw=1.5)
    t2 = [-2, -1, 0, 1, 2]
    ax.set_xticks(t2, [f"×{math.exp(t):.2g}" for t in t2])
    ax.set_xlim(-3.5, 2.5)
    ax.set_yticks([])
    ax.set_xlabel("against Opus 5.5 (log scale)", fontsize=9, color=MUTED)
    ax.set_title(f"3. End state and rates at day {H}", loc="left", fontsize=10)
    ax.legend(handles=[Line2D([], [], marker="D", ls="", color=MUTED, label="alive at day H, each world equal"),
                       Line2D([], [], marker="P", ls="", color=MUTED, label="missed meals per person-day (MH)"),
                       Line2D([], [], marker="X", ls="", color=MUTED, label="deaths of hunger per person-day (MH)")],
              fontsize=8, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=1)
    for a in axes:
        a.grid(axis="x", color=GRID, lw=0.6)
        for s in ("top", "right", "left"):
            a.spines[s].set_visible(False)
        a.tick_params(colors=MUTED, labelsize=8.5)
    fig.suptitle(f"One model across four panels (Fallowmere, the Scattering, Wealdmarch's Ashfolk and Reedfolk), day {H}",
                 x=0.01, ha="left", fontsize=12)
    fig.tight_layout(rect=(0.01, 0, 0.99, 0.95))
    fig.savefig(os.path.join(HERE, "combine_forest.png"), dpi=150)


def over_time(S, sig, H):
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    last = 98
    # a. pooled log ratio over time, worlds equal, with the seed-noise band
    ax = axes[0][0]
    xs = list(range(3, last + 1))
    band = []
    xs = list(range(3, H + 1))
    for d in xs:
        ps = [p for p in PANELS if all(len(S[p][m]["pdays"]) > d for m in MODELS)]
        v = sum(2 * sig_at(sig, WORLD[p], d) ** 2 for p in ps) / len(ps)
        band.append(1.96 * math.sqrt(v / len(set(WORLD[p] for p in ps))))
    ax.fill_between(xs, [-b for b in band], band, color="#dddddd", lw=0, label="95% of seed noise, pooled")
    for m in MODELS:
        if m == BASE:
            continue
        for p in PANELS:
            pd, bd = S[p][m]["pdays"], S[p][BASE]["pdays"]
            n = min(len(pd), len(bd))
            ax.plot(range(3, n), [math.log(pd[d] / bd[d]) for d in range(3, n)], color=COL[m], lw=0.7, alpha=0.35, ls=LS[p])
        ys, xd = [], []
        for d in xs:
            ps = [p for p in PANELS if len(S[p][m]["pdays"]) > d and len(S[p][BASE]["pdays"]) > d]
            byw = {}
            for p in ps:
                byw.setdefault(WORLD[p], []).append(math.log(S[p][m]["pdays"][d] / S[p][BASE]["pdays"][d]))
            xd.append(d)
            ys.append((sum(sum(v) / len(v) for v in byw.values()) / len(byw), len(ps) == 4))
        full = [(x, y) for x, (y, f) in zip(xd, ys) if f]
        ax.plot(*zip(*full), color=COL[m], lw=2.6)
        ax.annotate(f"{m} {pct(full[-1][1])}", full[-1], xytext=(4, 0), textcoords="offset points", fontsize=8, va="center")
    ax.axhline(0, color=COL[BASE], lw=1.5)
    ax.axvline(H, color=MUTED, lw=0.8, ls=":")
    t = [math.log(r) for r in (0.25, 0.5, 0.75, 1, 1.5, 2)]
    ax.set_yticks(t, [pct(v) for v in t])
    ax.set_title(f"a. Person-days against Opus 5.5, log scale: each world equal (thick, to day {H}), each panel (thin)",
                 loc="left", fontsize=9.5)
    ax.legend(fontsize=8, frameon=False, loc="lower left")
    # b. anchored index over time
    ax = axes[0][1]
    for m in ("Opus 5.6", "Sonnet 5.6", "Sonnet 5.5"):
        ys, xd = [], []
        for d in range(10, H + 1):
            v = []
            for p in PANELS:
                g = math.log(S[p][BASE]["pdays"][d] / S[p]["Haiku 5.5"]["pdays"][d])
                v.append(math.log(S[p][m]["pdays"][d] / S[p]["Haiku 5.5"]["pdays"][d]) / g if g > 0.05 else float("nan"))
            v = [x for x in v if x == x]
            if v:
                xd.append(d)
                ys.append(sum(v) / len(v))
        ax.plot(xd, ys, color=COL[m], lw=2.4, label=m)
    ax.axhline(0, color=COL["Haiku 5.5"], lw=1.2, label="Haiku 5.5 (0)")
    ax.axhline(1, color=COL[BASE], lw=1.2, label="Opus 5.5 (1)")
    ax.set_ylim(-1, 3)
    ax.set_title("b. Anchored index (Haiku 5.5 = 0, Opus 5.5 = 1), mean of the four panels, from day 10", loc="left", fontsize=9.5)
    ax.legend(fontsize=8, frameon=False, ncol=2)
    # c. mean rank and Kendall's W
    ax = axes[1][0]
    days = list(range(3, H + 1))
    R = [ranks_at(S, d) for d in days]
    for m in MODELS:
        ax.plot(days, [sum(r[p][m] for p in PANELS) / 4 for r in R], color=COL[m], lw=2.4, label=m)
    ax.set_ylim(5.3, 0.7)
    ax.set_ylabel("mean rank across the four panels (1 = most person-days)", fontsize=9, color=MUTED)
    Wd = {d: kendall_w(r) for d, r in zip(days, R)}
    ax.set_title("c. Rank only: mean rank by running person-days.\nPanels' agreement, Kendall's W (1 = same order): "
                 + ", ".join(f"day {d} {Wd[d]:.2f}" for d in (10, 30, 50, H)), loc="left", fontsize=9.5)
    ax.legend(fontsize=8, frameon=False, loc="center right", ncol=1)
    # d. person-days per founder-day
    ax = axes[1][1]
    for m in MODELS:
        for p in PANELS:
            pd = S[p][m]["pdays"]
            f = S[p][m]["alive"][0]
            ax.plot(range(len(pd)), [pd[d] / (f * (d + 1)) for d in range(len(pd))], color=COL[m], lw=1.4, ls=LS[p])
    ax.axhline(1, color=MUTED, lw=0.8)
    ax.set_title("d. Person-days per founder-day (1 = the founders all alive throughout), every panel on one axis",
                 loc="left", fontsize=9.5)
    ax.legend(handles=[Line2D([], [], color=MUTED, ls=LS[p], label=p) for p in PANELS] +
              [Line2D([], [], color=COL[m], lw=2, label=m) for m in MODELS], fontsize=7.5, frameon=False, ncol=2)
    for row in axes:
        for a in row:
            a.grid(color=GRID, lw=0.6)
            a.set_axisbelow(True)
            for s in ("top", "right"):
                a.spines[s].set_visible(False)
            a.tick_params(colors=MUTED, labelsize=8.5)
            a.set_xlabel("day", fontsize=9, color=MUTED)
    fig.suptitle("Four ways to pool a model's run over time across Fallowmere, the Scattering and Wealdmarch's two peoples",
                 x=0.01, ha="left", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(os.path.join(HERE, "combine_over_time.png"), dpi=150)


if __name__ == "__main__":
    main()
