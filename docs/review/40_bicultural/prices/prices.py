"""Prices in the Wealdmarch 100-day runs: is there one value for each good, and which good behaves most like a currency?

Reads each run's published tables/trades.parquet (the offers: give and get legs) from a cache of the HF dataset
zachmacsmith/cybertron2-runs, laid out as <cache>/runs/<run>/tables/trades.parquet.

The model. An offer of q_a of good A for q_b of good B says the offerer values q_a*A = q_b*B, so ln(q_b/q_a) = v_A - v_B, with v
the log value of a good. For each run, v is fitted by least squares over every offer with one goods leg each way (work and land
legs, and offers with several goods on a side, are left out), grain fixed at 0 (values are in grain). How well a single value per
good explains the offers (R^2 of ln price) is the run's price cohesion; a good's residual spread is how far its offers stray from
its one value. Offers include those never taken: they are prices people asked; `taken` repeats the measures on accepted offers.

Usage: python3 prices.py <cache dir> <out dir>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from cybertron2.engine.data import ITEMS  # noqa: E402

RUNS = [("6", "wealdmarch_6_ash-haiku55_reed-haiku55", "Haiku / Haiku"),
        ("8", "wealdmarch_8_ash-heads-sonnet55_reed-haiku55", "Sonnet 5.5 / Haiku"),
        ("14", "wealdmarch_14_ash-haiku55_reed-heads-sonnet55", "Haiku / Sonnet 5.5"),
        ("13", "wealdmarch_13_ash-heads-sonnet55_reed-heads-sonnet56", "Sonnet 5.5 / Sonnet 5.6"),
        ("11", "wealdmarch_11_ash-heads-sonnet56_reed-heads-sonnet55", "Sonnet 5.6 / Sonnet 5.5"),
        ("10", "wealdmarch_10_ash-heads-opus55_reed-heads-opus56", "Opus 5.5 / Opus 5.6"),
        ("12", "wealdmarch_12_ash-heads-opus56_reed-heads-opus55", "Opus 5.6 / Opus 5.5")]
MIN_OFFERS = 4                      # a good needs this many offers in a fit to get a value
WINDOWS = [(0, 24), (25, 49), (50, 74), (75, 99)]
HUES = ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#999999", "#D55E00", "#000000"]   # Okabe-Ito, fixed order
INK, MUTED = "#222222", "#666666"


def offers(cache: Path) -> pd.DataFrame:
    rows = []
    for k, run, lab in RUNS:
        t = pd.read_parquet(cache / "runs" / run / "tables" / "trades.parquet")
        for x in t.itertuples():
            g = [l for l in json.loads(x.give) if "item" in l]
            h = [l for l in json.loads(x.get) if "item" in l]
            if len(g) == 1 and len(h) == 1 and g[0]["item"] != h[0]["item"] and g[0]["qty"] > 0 and h[0]["qty"] > 0:
                rows.append(dict(run=k, label=lab, day=int(x.day), node=x.node, taken=bool(x.taken > 0), a=g[0]["item"],
                                 qa=float(g[0]["qty"]), b=h[0]["item"], qb=float(h[0]["qty"])))
    df = pd.DataFrame(rows)
    df["y"] = np.log(df.qb / df.qa)          # = v_a - v_b
    return df


def fit(df: pd.DataFrame, key=lambda r, g: g):
    """Least squares for v (grain = 0). key(row, good) names the parameter a good takes in that offer (to let values vary by
    window). Goods under MIN_OFFERS, or not linked to grain, are dropped. Returns (values, residuals, R^2, df used)."""
    while True:
        n = pd.concat([df.a, df.b]).value_counts()
        keep = set(n[n >= MIN_OFFERS].index) | {"grain"}
        d = df[df.a.isin(keep) & df.b.isin(keep)]
        if len(d) == len(df):
            break
        df = d
    # keep the part linked to grain
    linked, frontier = {"grain"}, {"grain"}
    pairs = list(zip(df.a, df.b))
    while frontier:
        new = {b for a, b in pairs if a in frontier and b not in linked} | {a for a, b in pairs if b in frontier and a not in linked}
        linked |= new
        frontier = new
    df = df[df.a.isin(linked) & df.b.isin(linked)].copy()
    if len(df) < 3:
        return {}, pd.Series(dtype=float), np.nan, df
    pa = [key(r, r.a) for r in df.itertuples()]
    pb = [key(r, r.b) for r in df.itertuples()]
    params = sorted({p for p in pa + pb if not str(p).startswith("grain")})
    ix = {p: i for i, p in enumerate(params)}
    X = np.zeros((len(df), len(params)))
    for j, (p, q) in enumerate(zip(pa, pb)):
        if p in ix:
            X[j, ix[p]] += 1
        if q in ix:
            X[j, ix[q]] -= 1
    v, *_ = np.linalg.lstsq(X, df.y.values, rcond=None)
    res = df.y.values - X @ v
    ss = ((df.y - df.y.mean()) ** 2).sum()
    r2 = 1 - (res ** 2).sum() / ss if ss > 0 else np.nan
    df["res"] = res
    return {p: v[ix[p]] for p in params}, df.res, r2, df


def per_good(d: pd.DataFrame, vals: dict) -> pd.DataFrame:
    out = []
    goods = sorted(set(d.a) | set(d.b))
    for g in goods:
        s = d[(d.a == g) | (d.b == g)]
        tk = s[s.taken]
        it = ITEMS.get(g, {})
        out.append(dict(good=g, offers=len(s), taken=len(tk), partners=len(set(s.a) | set(s.b)) - 1,
                        value=float(np.exp(vals.get(g, 0.0))), spread=float(s.res.std(ddof=0)) if len(s) > 1 else np.nan,
                        spread_taken=float(tk.res.std(ddof=0)) if len(tk) > 1 else np.nan,
                        weight=it.get("weight"), spoil=it.get("spoil"), food=it.get("food")))
    return pd.DataFrame(out)


def main(cache: Path, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    df = offers(cache)
    allg, cohesion = [], []
    for k, run, lab in RUNS:
        d = df[df.run == k]
        vals, res, r2, used = fit(d)
        sub = used[used.taken]
        _, _, r2t, _ = fit(sub) if len(sub) >= 5 else ({}, None, np.nan, None)
        cohesion.append(dict(run=k, label=lab, offers=len(d), used=len(used), goods=len(vals) + 1, r2=r2,
                             spread=float(res.std(ddof=0)) if len(res) else np.nan, r2_taken=r2t,
                             trades_taken=int(d.taken.sum())))
        if len(used):
            pg = per_good(used, vals)
            pg["run"], pg["label"] = k, lab
            allg.append(pg)
    coh = pd.DataFrame(cohesion)
    goods = pd.concat(allg)
    coh.to_csv(out / "cohesion_by_run.csv", index=False)
    goods.to_csv(out / "values_by_run.csv", index=False)

    # ---- pooled over all runs, a value for each good in each run: the residuals then say how consistent each good is within runs
    pooled = df.copy()
    vals, res, r2, used = fit(pooled, key=lambda r, g: g if g == "grain" else f"{g}|{r.run}")
    used = used.copy()
    pg = []
    for g in sorted(set(used.a) | set(used.b)):
        s = used[(used.a == g) | (used.b == g)]
        vr = {kk.split("|")[1]: np.exp(v) for kk, v in vals.items() if kk.split("|")[0] == g}
        it = ITEMS.get(g, {})
        pg.append(dict(good=g, offers=len(s), share=len(s) / len(used), partners=len(set(s.a) | set(s.b)) - 1,
                       runs=s.run.nunique(), spread=float(s.res.std(ddof=0)),
                       spread_taken=float(s[s.taken].res.std(ddof=0)) if s.taken.sum() > 1 else np.nan,
                       value_med=float(np.median(list(vr.values()))) if vr else 1.0,
                       cross_run=float(np.std(np.log(list(vr.values())))) if len(vr) > 1 else np.nan,
                       weight=it.get("weight"), spoil=it.get("spoil"), food=it.get("food")))
    pg = pd.DataFrame(pg).sort_values("offers", ascending=False)
    pg.to_csv(out / "goods_pooled.csv", index=False)
    print(coh.round(2).to_string(index=False))
    print(pg.round(3).to_string(index=False))

    # ---- chart 1: price cohesion by run
    fig, ax = plt.subplots(figsize=(8, 4.2))
    y = np.arange(len(coh))[::-1]
    ax.barh(y, coh.r2, color="#0072B2", height=0.6)
    for yy, r in zip(y, coh.itertuples()):
        ax.text(r.r2 + 0.01, yy, f"{r.r2:.2f}   ({r.used} offers, {r.goods} goods)", va="center", fontsize=8.5, color=INK)
    ax.set_yticks(y, [f"run {r.run}: {r.label}" for r in coh.itertuples()], fontsize=9)
    ax.set_xlim(0, 1.15)
    ax.set_xlabel("Share of the variation in offered prices explained by one value per good (R², log prices)", fontsize=9)
    ax.set_title("Wealdmarch: how far one value for each good explains the prices people offer", fontsize=11, loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", color="#e5e5e5")
    ax.set_axisbelow(True)
    fig.text(0.01, 0.01, "Heads' models listed Ashfolk / Reedfolk; everyone else is Haiku 5.5. Offers with one good each way, taken or "
             "not. 1 = every offer at one consistent set of values.", fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(out / "prices_cohesion.png", dpi=200)
    plt.close(fig)

    # ---- chart 2: which good is most like a currency (pooled): breadth against spread
    top = pg[pg.offers >= 12].copy()
    fig, ax = plt.subplots(figsize=(8.5, 6))
    ax.scatter(top.partners, top.spread, s=top.offers * 1.6, color="#56B4E9", edgecolor="#0072B2", linewidth=1, alpha=0.85, zorder=3)
    for r in top.itertuples():
        lab = r.good + (f"  (weighs 0)" if r.weight == 0 else "")
        off = {"coin": (-8, 10), "grain": (-8, -16), "straw": (-6, -14), "copper": (6, -10), "charcoal": (6, 6), "salt fish": (6, 10),
               "dried fish": (6, -4), "hot-smoked fish": (6, -12)}.get(r.good, (6, 4))
        ax.annotate(lab, (r.partners, r.spread), xytext=off, textcoords="offset points", fontsize=8.5, color=INK,
                    ha="right" if r.good in ("coin", "grain") else "left")
    ax.set_xlabel("Goods it was offered against (breadth of exchange)", fontsize=9.5)
    ax.set_ylabel("Spread of its offers around its one value (SD of log price)", fontsize=9.5)
    ax.set_title("Which good behaves most like money: traded against many goods, at a consistent value", fontsize=11, loc="left")
    ax.grid(color="#e5e5e5")
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.text(0.99, 0.02, "best: right and low", transform=ax.transAxes, ha="right", fontsize=8.5, color=MUTED)
    fig.text(0.01, 0.01, "All seven Wealdmarch 100-day runs pooled, a separate value for each good in each run. Circle area: offers "
             "naming it. Goods in 12+ offers.", fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(out / "prices_currency.png", dpi=200)
    plt.close(fig)

    # ---- chart 3: value over time (in grain) in the two Opus runs and the busier Sonnet run
    wl = lambda d: next(i for i, (a, b) in enumerate(WINDOWS) if a <= d <= b)
    show = ["coin", "salt", "cord", "timber", "firewood", "hay", "bread"]
    panels = [("10", "Opus 5.5 / Opus 5.6"), ("12", "Opus 5.6 / Opus 5.5"), ("13", "Sonnet 5.5 / Sonnet 5.6")]
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.6), sharey=True)
    tv = []
    for ax, (k, lab) in zip(axs, panels):
        d = df[df.run == k]
        vals, _, _, used = fit(d, key=lambda r, g: g if g not in show else f"{g}@{wl(r.day)}")
        for i, g in enumerate(show):
            xs, ys, ns = [], [], []
            for w in range(len(WINDOWS)):
                p = f"{g}@{w}"
                n = int(((used.a == g) | (used.b == g))[used.day.map(wl) == w].sum()) if len(used) else 0
                if p in vals and n >= 2:
                    xs.append(np.mean(WINDOWS[w])); ys.append(np.exp(vals[p])); ns.append(n)
                    tv.append(dict(run=k, good=g, window=f"{WINDOWS[w][0]}-{WINDOWS[w][1]}", value=np.exp(vals[p]), offers=n))
            if xs:
                ax.plot(xs, ys, color=HUES[i], linewidth=2, label=g, zorder=2)
                ax.scatter(xs, ys, s=[12 + 3 * n for n in ns], color=HUES[i], edgecolor="white", linewidth=1.5, zorder=3)
        ax.set_yscale("log")
        ax.set_title(f"run {k}: {lab}", fontsize=10, loc="left")
        ax.set_xticks([np.mean(w) for w in WINDOWS], [f"days {a}-{b}" for a, b in WINDOWS], fontsize=8)
        ax.grid(color="#e5e5e5", which="both")
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
    axs[0].set_ylabel("Value in grain (log scale)", fontsize=9.5)
    axs[0].set_yticks([0.125, 0.25, 0.5, 1, 2, 4, 8], ["1/8", "1/4", "1/2", "1", "2", "4", "8"])
    axs[0].minorticks_off()
    axs[-1].legend(fontsize=8.5, frameon=False, loc="upper left", bbox_to_anchor=(1.0, 1.0))
    fig.suptitle("What a unit of each good was worth in grain, by quarter of the run", fontsize=11.5, x=0.01, ha="left")
    fig.text(0.01, 0.01, "Fitted from every offer with one good each way, values free to change each 25 days; a point needs 2+ offers. "
             "Dot size: offers. All lines moving together would mean grain itself changed value.", fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(out / "prices_over_time.png", dpi=200)
    plt.close(fig)
    pd.DataFrame(tv).to_csv(out / "values_over_time.csv", index=False)

    # ---- chart 4: by place, runs 10 and 12 pooled: how far a good's offers there sit from its run-wide value
    d = df[df.run.isin(["10", "12"])]
    vals, _, _, used = fit(d, key=lambda r, g: g if g == "grain" else f"{g}|{r.run}")
    places = used.node.value_counts()
    places = [p for p in places.index if places[p] >= 8]
    gl = ["coin", "salt", "cord", "timber", "firewood", "hay", "bread", "beans", "straw", "cheese"]
    M = np.full((len(gl), len(places)), np.nan)
    N = np.zeros_like(M)
    for i, g in enumerate(gl):
        for j, p in enumerate(places):
            s = used[(used.node == p) & ((used.a == g) | (used.b == g))]
            if len(s) >= 2:
                sign = np.where(s.a == g, 1, -1)                 # residual in the direction of this good's value
                M[i, j] = np.exp(np.median(sign * s.res))
                N[i, j] = len(s)
    fig, ax = plt.subplots(figsize=(1.1 * len(places) + 3, 5.2))
    im = ax.imshow(np.log2(M), cmap="RdBu_r", vmin=-2, vmax=2, aspect="auto")
    for i in range(len(gl)):
        for j in range(len(places)):
            if not np.isnan(M[i, j]):
                ax.text(j, i, f"×{M[i, j]:.2g}\n({int(N[i, j])})", ha="center", va="center", fontsize=7.5,
                        color="white" if abs(np.log2(M[i, j])) > 1.2 else INK)
    ax.set_xticks(range(len(places)), places, fontsize=9)
    ax.set_yticks(range(len(gl)), gl, fontsize=9)
    cb = fig.colorbar(im, ax=ax, ticks=[-2, -1, 0, 1, 2])
    cb.ax.set_yticklabels(["÷4", "÷2", "same", "×2", "×4"])
    ax.set_title("Runs 10 and 12 (Opus heads): a good's price at each place against its value across the run",
                 fontsize=10.5, loc="left")
    fig.text(0.01, 0.01, "Median offer there relative to the good's fitted value in that run (grain as unit; offers in brackets). "
             "Red: dear there; blue: cheap. Places with 8+ offers.", fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(out / "prices_by_place.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
