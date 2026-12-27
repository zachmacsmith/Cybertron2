"""Prices in Wealdmarch, part 2: do prices follow scarcity and place, and are accepted offers more coherent than offers made?

Reads, from a cache of the HF dataset zachmacsmith/cybertron2-runs (<cache>/runs/<run>/...): tables/trades.parquet,
tables/nights.parquet, views/holdings.parquet; and the run's world file cybertron2/specs/bicultural/<run>.yaml (where buildings stand).

Scarcity: for each offer, how much of each of its two goods was held at that place the day before (in houses and stores there, and
in the hands of people who were there), per person there; and the same across the whole world. The log price of A in B is modelled
ln(qb/qa) = v_A - v_B [+ place and time terms] [+ beta * (ln s_A - ln s_B)], grain = 0; beta < 0 means a good is dearer where and
when it is scarce. Models are compared by 5-fold cross-validated error, since more terms always fit the offers better in-sample.

Accepted against made: the same models fitted on all offers and on taken offers alone, each scored on predicting taken offers out of
sample; and, under one fit on all offers, how far taken and untaken offers stray from the fitted values, and in which direction
(asking more than the value: a positive residual for the offerer).

Usage: python3 prices_scarcity.py <cache dir> <out dir>
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
from prices import RUNS, offers, INK, MUTED  # noqa: E402

WINDOWS = [(0, 24), (25, 49), (50, 74), (75, 99)]
MIN_CELL = 3          # a place or time term for a good needs this many offers, else the good's one value is used
EPS = 0.1             # added to stock per person before the log
SEED = 11


def win(d):
    return next(i for i, (a, b) in enumerate(WINDOWS) if a <= d <= b)


def stocks(cache: Path, run: str) -> tuple[dict, dict, dict]:
    """(local[(day, node, item)] per person, world[(day, item)] per person, people[(day, node)])."""
    spec = yaml.safe_load(open(ROOT / "cybertron2" / "specs" / "bicultural" / f"{run}.yaml"))
    n = pd.read_parquet(cache / "runs" / run / "tables" / "nights.parquet")
    n = n[n.alive.fillna(True).astype(bool)]
    homes = n[n.day == n.day.min()].groupby("household")["at"].agg(lambda s: s.mode().iloc[0]).to_dict()
    bnode = {}
    for bid, b in (spec.get("buildings") or {}).items():
        p = b.get("parcel")
        bnode[bid] = p.rsplit("_", 1)[0] if p else homes.get(b.get("household"))
    at = {(r.day, r.name): r.at for r in n[["day", "name", "at"]].itertuples()}
    h = pd.read_parquet(cache / "runs" / run / "views" / "holdings.parquet")
    h = h[h.kind.isin(["hands", "stock"])]
    def node_of(r):
        if r.kind == "hands":
            return at.get((r.day, r.of))
        return bnode.get(r.of)
    h = h.assign(node=[node_of(r) for r in h.itertuples()]).dropna(subset=["node"])
    ppl = n.groupby(["day", "at"]).size().to_dict()
    tot = n.groupby("day").size().to_dict()
    loc = h.groupby(["day", "node", "item"]).qty.sum()
    loc = {k: v / max(ppl.get((k[0], k[1]), 1), 1) for k, v in loc.items()}
    wor = h.groupby(["day", "item"]).qty.sum()
    wor = {k: v / max(tot.get(k[0], 1), 1) for k, v in wor.items()}
    return loc, wor, ppl


def design(df, keys_a, keys_b, extra=None):
    params = sorted({p for p in list(keys_a) + list(keys_b) if p != "grain"})
    ix = {p: i for i, p in enumerate(params)}
    X = np.zeros((len(df), len(params) + (0 if extra is None else extra.shape[1])))
    for j, (p, q) in enumerate(zip(keys_a, keys_b)):
        if p in ix:
            X[j, ix[p]] += 1
        if q in ix:
            X[j, ix[q]] -= 1
    if extra is not None:
        X[:, len(params):] = extra
    return X, params


def keyer(df, kind):
    """The parameter each side of each offer takes: the good's one value, or a (good, place) / (good, quarter) value where the
    training offers hold MIN_CELL of them."""
    def k(g, node, day, cnt):
        if g == "grain":
            return "grain"
        keys = [g]
        if "place" in kind and cnt.get(("p", g, node), 0) >= MIN_CELL:
            keys = [f"{g}|{node}"]
        if "time" in kind and cnt.get(("t", g, win(day)), 0) >= MIN_CELL:
            keys = [keys[0] + f"@{win(day)}"]
        return keys[0]
    return k


def counts(df):
    c = {}
    for r in df.itertuples():
        for g in (r.a, r.b):
            c[("p", g, r.node)] = c.get(("p", g, r.node), 0) + 1
            c[("t", g, win(r.day))] = c.get(("t", g, win(r.day)), 0) + 1
    return c


def fit_predict(train, test, kind):
    cnt = counts(train)
    k = keyer(train, kind)
    def build(d):
        ka = [k(r.a, r.node, r.day, cnt) for r in d.itertuples()]
        kb = [k(r.b, r.node, r.day, cnt) for r in d.itertuples()]
        ex = None
        if "scarcity" in kind:
            ex = np.c_[d.sa_loc - d.sb_loc]
        if "world" in kind:
            w = np.c_[d.sa_wor - d.sb_wor]
            ex = w if ex is None else np.c_[ex, w]
        return ka, kb, ex
    ka, kb, ex = build(train)
    X, params = design(train, ka, kb, ex)
    beta, *_ = np.linalg.lstsq(X, train.y.values, rcond=None)
    ix = {p: i for i, p in enumerate(params)}
    ka2, kb2, ex2 = build(test)
    known = np.array([(a == "grain" or a in ix) and (b == "grain" or b in ix) for a, b in zip(ka2, kb2)])
    # unseen keys: fall back to the good's one value if trained, else drop the offer
    def fb(key, g):
        return key if (key == "grain" or key in ix) else (g if g in ix else None)
    ka2 = [fb(a, r.a) for a, r in zip(ka2, test.itertuples())]
    kb2 = [fb(b, r.b) for b, r in zip(kb2, test.itertuples())]
    known = np.array([a is not None and b is not None for a, b in zip(ka2, kb2)])
    pred = np.full(len(test), np.nan)
    for j, (a, b) in enumerate(zip(ka2, kb2)):
        if not known[j]:
            continue
        v = (beta[ix[a]] if a != "grain" else 0.0) - (beta[ix[b]] if b != "grain" else 0.0)
        if ex2 is not None:
            v += float(ex2[j] @ beta[len(params):])
        pred[j] = v
    extra = beta[len(params):] if ex is not None else np.array([])
    return pred, extra


MODELS = [("one value per good", ""), ("+ place", "place"), ("+ quarter of the run", "time"),
          ("+ local scarcity", "scarcity"), ("+ world scarcity", "world"), ("place + quarter + local scarcity", "place time scarcity")]


def cv(df, kind, train_on="all", folds=5):
    """Cross-validated squared error on the offers of each fold (and on the taken ones), training on all or on taken offers."""
    rng = np.random.default_rng(SEED)
    f = rng.integers(0, folds, len(df))
    err_all, err_tk = [], []
    for i in range(folds):
        tr, te = df[f != i], df[f == i]
        if train_on == "taken":
            tr = tr[tr.taken]
        if len(tr) < 5 or len(te) == 0:
            continue
        pred, _ = fit_predict(tr, te, kind)
        e = (te.y.values - pred) ** 2
        ok = ~np.isnan(e)
        err_all += list(e[ok])
        err_tk += list(e[ok & te.taken.values])
    return np.mean(err_all) if err_all else np.nan, np.mean(err_tk) if err_tk else np.nan, len(err_tk)


def main(cache: Path, out: Path):
    df = offers(cache)
    rows = []
    for k, run, lab in RUNS:
        loc, wor, _ = stocks(cache, run)
        d = df[df.run == k].copy()
        f = lambda day, node, g: np.log(loc.get((day - 1, node, g), 0.0) + EPS)
        w = lambda day, g: np.log(wor.get((day - 1, g), 0.0) + EPS)
        d["sa_loc"] = [f(r.day, r.node, r.a) for r in d.itertuples()]
        d["sb_loc"] = [f(r.day, r.node, r.b) for r in d.itertuples()]
        d["sa_wor"] = [w(r.day, r.a) for r in d.itertuples()]
        d["sb_wor"] = [w(r.day, r.b) for r in d.itertuples()]
        rows.append(d)
    df = pd.concat(rows)
    # goods in fewer than 4 offers in their run are dropped, as in part 1
    keep = []
    for k, d in df.groupby("run"):
        n = pd.concat([d.a, d.b]).value_counts()
        ok = set(n[n >= 4].index) | {"grain"}
        keep.append(d[d.a.isin(ok) & d.b.isin(ok)])
    df = pd.concat(keep)
    df.to_csv(out / "offers_with_stocks.csv", index=False)

    # ---- model comparison, per run and pooled (a run's goods keep their own values: keys carry the run)
    pooled = df.copy()
    for c in ("a", "b"):
        pooled[c] = [g if g == "grain" else f"{g}#{r}" for g, r in zip(pooled[c], pooled.run)]
    var_all = lambda d: float(np.var(d.y))
    res = []
    for name, kind in MODELS:
        for k, lab in [(r[0], r[2]) for r in RUNS] + [("all", "all runs")]:
            d = pooled if k == "all" else pooled[pooled.run == k]
            if len(d) < 40:
                continue
            e_all, e_tk, n_tk = cv(d, kind, "all")
            t_all, t_tk, _ = cv(d, kind, "taken")
            res.append(dict(model=name, run=k, label=lab, offers=len(d), taken=int(d.taken.sum()),
                            r2_cv=1 - e_all / var_all(d), r2_cv_taken=1 - e_tk / float(np.var(d[d.taken].y)),
                            r2_cv_taken_trained_on_taken=1 - t_tk / float(np.var(d[d.taken].y))))
    res = pd.DataFrame(res)
    res.to_csv(out / "scarcity_models.csv", index=False)
    print(res.round(3).to_string(index=False))

    # ---- the scarcity coefficients (fitted on everything, pooled with run-specific values)
    coefs = []
    for k in ["all"] + [r[0] for r in RUNS]:
        d = pooled if k == "all" else pooled[pooled.run == k]
        if len(d) < 40:
            continue
        for train_on in ("all", "taken"):
            dd = d if train_on == "all" else d[d.taken]
            if len(dd) < 30:
                continue
            _, b_loc = fit_predict(dd, dd.iloc[:1], "scarcity")
            _, b_wor = fit_predict(dd, dd.iloc[:1], "world")
            _, b_both = fit_predict(dd, dd.iloc[:1], "place scarcity")
            coefs.append(dict(run=k, trained_on=train_on, offers=len(dd), beta_local=b_loc[0], beta_world=b_wor[0],
                              beta_local_within_place=b_both[0]))
    coefs = pd.DataFrame(coefs)
    coefs.to_csv(out / "scarcity_coefficients.csv", index=False)
    print(coefs.round(3).to_string(index=False))

    # ---- taken against untaken, under one fit on all offers (one value per good, per run)
    pred, _ = fit_predict(pooled, pooled, "")
    pooled["res"] = pooled.y - pred
    pooled["state"] = np.where(pooled.taken, "taken", "not taken")
    tv = []
    for k, lab in [(r[0], r[2]) for r in RUNS] + [("all", "all runs")]:
        d = pooled if k == "all" else pooled[pooled.run == k]
        for st, s in d.groupby("state"):
            tv.append(dict(run=k, label=lab, state=st, offers=len(s), spread=float(s.res.std(ddof=0)),
                           asks_over_value=float(s.res.mean()), mean_abs=float(s.res.abs().mean())))
    tv = pd.DataFrame(tv)
    tv.to_csv(out / "taken_vs_not.csv", index=False)
    print(tv.round(3).to_string(index=False))

    # ---- chart A: model comparison (pooled), cross-validated, on all offers and on taken offers
    p = res[res.run == "all"].set_index("model").loc[[m for m, _ in MODELS]]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    y = np.arange(len(p))[::-1]
    h = 0.26
    ax.barh(y + h, p.r2_cv, height=h, color="#0072B2", label="all offers, trained on all offers")
    ax.barh(y, p.r2_cv_taken, height=h, color="#56B4E9", label="taken offers, trained on all offers")
    ax.barh(y - h, p.r2_cv_taken_trained_on_taken, height=h, color="#E69F00", label="taken offers, trained on taken offers only")
    for yy, (_, r) in zip(y, p.iterrows()):
        for off, v in ((h, r.r2_cv), (0, r.r2_cv_taken), (-h, r.r2_cv_taken_trained_on_taken)):
            ax.text(max(v, 0) + 0.01, yy + off, f"{v:.2f}", va="center", fontsize=8, color=INK)
    ax.set_yticks(y, p.index, fontsize=9)
    ax.set_xlim(0, 1)
    ax.axvline(0, color=INK, linewidth=0.8)
    ax.set_xlabel("Share of price variation predicted for offers held out of the fit (5-fold cross-validated R²)", fontsize=9)
    ax.set_title("Wealdmarch: what predicts the price of an offer", fontsize=11, loc="left")
    ax.legend(fontsize=8, frameon=False, loc="upper right")
    ax.grid(axis="x", color="#e5e5e5")
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(0.01, 0.01, f"All seven runs pooled, each run's goods valued separately; {len(pooled)} offers with one good each way, "
             f"{int(pooled.taken.sum())} taken. Scarcity: stock per person at that place (or in the world) the day before.",
             fontsize=7.3, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(out / "prices_models.png", dpi=200)
    plt.close(fig)

    # ---- chart B: price against local scarcity, binned: a good's value at an offer against how much of it was held there
    one = []
    for r in pooled.itertuples():
        for g, s, sign in ((r.a, r.sa_loc, 1), (r.b, r.sb_loc, -1)):
            one.append(dict(run=r.run, good=g.split("#")[0], key=g, s=s, dev=sign * r.res, taken=r.taken))
    one = pd.DataFrame(one)
    one["z"] = one.s - one.groupby("key").s.transform("mean")
    fig, axs = plt.subplots(1, 4, figsize=(13, 3.9), sharey=True)
    for ax, g in zip(axs, ["grain", "coin", "salt", "all other goods"]):
        d = one[one.good == g] if g != "all other goods" else one[~one.good.isin(["grain", "coin", "salt"])]
        d = d[d.z.abs() > 0]  # a good never held anywhere near an offer gives no contrast
        bins = np.quantile(d.z, np.linspace(0, 1, 7))
        bins = np.unique(bins)
        d = d.assign(bin=pd.cut(d.z, bins, include_lowest=True))
        gm = d.groupby("bin", observed=True).agg(z=("z", "mean"), dev=("dev", "mean"), se=("dev", lambda s: s.std(ddof=1) / np.sqrt(len(s))),
                                                  n=("dev", "size"))
        ax.errorbar(gm.z, np.exp(gm.dev), yerr=[np.exp(gm.dev) - np.exp(gm.dev - gm.se), np.exp(gm.dev + gm.se) - np.exp(gm.dev)],
                    color="#0072B2", marker="o", markersize=6, linewidth=2, capsize=3)
        b = np.polyfit(d.z, d.dev, 1)[0]
        ax.axhline(1, color="#999999", linewidth=1)
        ax.set_yscale("log")
        ax.set_title(f"{g}  (slope {b:+.2f}, {len(d)} offer sides)", fontsize=9.5, loc="left")
        ax.set_xlabel("held at that place per person,\nlog, against its usual level", fontsize=8.5)
        ax.grid(color="#e5e5e5", which="both")
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
    axs[0].set_ylabel("Price against its usual value", fontsize=9)
    axs[0].set_yticks([0.5, 0.71, 1, 1.41, 2], ["÷2", "÷1.4", "same", "×1.4", "×2"])
    axs[0].minorticks_off()
    fig.suptitle("Is a good dearer where little of it is held? (scarce at the left, plentiful at the right)", fontsize=11, x=0.01,
                 ha="left")
    fig.text(0.01, 0.01, "Each offer counted once for each of its two goods; price relative to the good's one fitted value in that run. "
             "Six bins of equal count, mean ± 1 SE. Falling to the right = dearer where scarce.", fontsize=7.3, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.93))
    fig.savefig(out / "prices_scarcity.png", dpi=200)
    plt.close(fig)

    # ---- chart C: taken against untaken, per run: spread and how far the offerer asked over the value
    t = tv[tv.run != "all"].copy()
    lab = {r[0]: f"run {r[0]}: {r[2]}" for r in RUNS}
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    order = [r[0] for r in RUNS if r[0] in set(t.run)]
    y = np.arange(len(order))[::-1]
    for ax, col, title in ((axs[0], "spread", "Spread around the fitted values (SD of log price)"),
                           (axs[1], "asks_over_value", "Offerer's ask over the fitted value (mean log)")):
        for st, c, off in (("not taken", "#999999", 0.18), ("taken", "#0072B2", -0.18)):
            s = t[t.state == st].set_index("run").reindex(order)
            ax.barh(y + off, s[col], height=0.34, color=c, label=st)
            for yy, v, n in zip(y + off, s[col], s.offers):
                if not np.isnan(v):
                    ax.text(v + (0.01 if v >= 0 else -0.01), yy, f"{v:+.2f}" if col != "spread" else f"{v:.2f} ({int(n)})",
                            va="center", ha="left" if v >= 0 else "right", fontsize=7.5, color=INK)
        ax.axvline(0, color=INK, linewidth=0.8)
        ax.set_title(title, fontsize=9.5, loc="left")
        ax.grid(axis="x", color="#e5e5e5")
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
    axs[0].set_yticks(y, [lab[k] for k in order], fontsize=8.5)
    axs[1].set_xlim(-0.6, 0.6)
    h_, l_ = axs[0].get_legend_handles_labels()
    fig.legend(h_, l_, fontsize=8.5, frameon=False, loc="upper right", ncol=2)
    fig.suptitle("Accepted offers against offers that lapsed or were withdrawn", fontsize=11, x=0.01, ha="left")
    fig.text(0.01, 0.01, "One fit on all offers in each run (one value per good). Offers in brackets. A positive ask: the offerer wanted "
             "more than the fitted value for what it gave.", fontsize=7.3, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.93))
    fig.savefig(out / "prices_taken.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
