"""Each household's share of the food held in its world, day by day, in all three worlds (Zach, 26 Dec: "a chart showing the
percentage of the world's total food portion over time each household has, for each of the different househols in eahc of hte
different worlds").

Read from each run's published views on the dataset (exchange.view_tables: one row a day from that day's last checkpoint, the
night's memory step), downloaded once to a cache folder:
- food: every good with a food value (engine data.ITEMS `food`, in person-day rations), in every container but a carcass;
- whose it is: a person's hands go to the household that person is in that day (people_days); a building's stock and any other
  container of a building go to the household with a live claim on the building (claims: not granted or disputed, not lapsed), as
  household_food.by_household does from the dawn checkpoints;
- the share: a household's food over the food held by all households that day. Food held by no household (a pile on a parcel, a
  set catch, remains) is left out of the base; its size is printed.

One run a model: the original seed (2311) of each monoculture, and the Wealdmarch runs to day 99. A run that died out before day 99
ends on its last day (ext100.json died_out). Worlds 1 and 3 are drawn as stacked shares with the food held below; Wealdmarch's 16 households as a grid
(a row a household, Ashfolk above Reedfolk), the share as shade.
    python3 docs/review/39_monoculture/household_food_share.py [cache_dir]
"""
import json
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
from cybertron2.engine.data import ITEMS  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = sys.argv[1] if len(sys.argv) > 1 else "/home/user/mono1/analysis/hfviews"
REPO = "zachmacsmith/cybertron2-runs"
MIN_FOOD = 5.0                      # below this many rations held in all, a share is noise: the day is left blank
FOOD = {i: float(v.get("food") or 0) for i, v in ITEMS.items() if float(v.get("food") or 0) > 0}

W1 = [("m5_haiku55", "Haiku 5.5"), ("m5_sonnet55", "Sonnet 5.5"), ("m5_sonnet56", "Sonnet 5.6"),
      ("m5_opus55", "Opus 5.5"), ("m5_opus5", "Opus 5"), ("m5_opus56", "Opus 5.6")]
W3 = [("m1b_haiku55", "Haiku 5.5"), ("m1b_sonnet55", "Sonnet 5.5"), ("m1b_sonnet56", "Sonnet 5.6"),
      ("m1b_opus55", "Opus 5.5"), ("m1b_opus56", "Opus 5.6")]
W2 = [("wealdmarch_6_ash-haiku55_reed-haiku55", "run 6: all Haiku 5.5"),
      ("wealdmarch_8_ash-heads-sonnet55_reed-haiku55", "run 8: Ash Sonnet 5.5 heads, Reed Haiku"),
      ("wealdmarch_14_ash-haiku55_reed-heads-sonnet55", "run 14: Ash Haiku, Reed Sonnet 5.5 heads"),
      ("wealdmarch_13_ash-heads-sonnet55_reed-heads-sonnet56", "run 13: Ash Sonnet 5.5 heads, Reed Sonnet 5.6 heads"),
      ("wealdmarch_11_ash-heads-sonnet56_reed-heads-sonnet55", "run 11: Ash Sonnet 5.6 heads, Reed Sonnet 5.5 heads"),
      ("wealdmarch_10_ash-heads-opus55_reed-heads-opus56", "run 10: Ash Opus 5.5 heads, Reed Opus 5.6 heads"),
      ("wealdmarch_12_ash-heads-opus56_reed-heads-opus55", "run 12: Ash Opus 5.6 heads, Reed Opus 5.5 heads")]
ASH = ["Fielding", "Forester", "Hayward", "Hunter", "Mason", "Miller", "Reeve", "Salter"]          # run.json spec peoples
REED = ["Angler", "Archer", "Carpenter", "Cowherd", "Croft", "Fisher", "Smith", "Tiller"]
HUE = {"Strand": "#2a78d6", "Fell": "#c9a227", "Meade": "#c62828", "Holt": "#2e8b57", "Meade of Highcairn": "#e8a0a0",
       "Ashby": "#2a78d6", "Reeve": "#c9a227", "Colle": "#c62828"}
ORDER = {"m5": ["Strand", "Fell", "Meade", "Meade of Highcairn", "Holt"], "m1b": ["Ashby", "Reeve", "Colle"]}


def views(run):
    from huggingface_hub import hf_hub_download
    out = {}
    for t in ("holdings", "claims", "people_days"):
        p = os.path.join(CACHE, "runs", run, "views", t + ".parquet")
        if not os.path.exists(p):
            os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
            hf_hub_download(REPO, f"runs/{run}/views/{t}.parquet", repo_type="dataset", local_dir=CACHE)
        out[t] = pd.read_parquet(p)
    return out


def shares(run):
    """Food held by each household each day, and the food held by no household."""
    v = views(run)
    pdays, cl, h = v["people_days"], v["claims"], v["holdings"]
    hhs = sorted(pdays.household.dropna().unique())
    days = sorted(pdays.day.unique())
    h = h[(h.kind != "carcass") & h.item.isin(FOOD)].copy()
    h["food"] = h.item.map(FOOD) * h.qty
    cl = cl.copy()
    cl["t"] = cl.thing.map(json.loads)
    cl = cl[cl.t.map(lambda t: len(t) == 2 and t[0] == "building") & ~cl.grounds.isin(["granted", "disputed"]) & cl.claimant.isin(hhs)]
    held = pd.DataFrame(0.0, index=days, columns=hhs)
    loose = pd.Series(0.0, index=days)
    for d in days:
        hh_of = dict(pdays[(pdays.day == d) & pdays.household.notna()][["name", "household"]].values)
        bhh = {}
        for t, c, u in cl[cl.day == d][["t", "claimant", "until"]].values:
            if u is None or (isinstance(u, float) and math.isnan(u)) or u >= d:
                bhh.setdefault(t[1], c)
        for kind, of, f in h[h.day == d][["kind", "of", "food"]].values:
            who = hh_of.get(of) if kind == "hands" else bhh.get(of)
            if who:
                held.at[d, who] += f
            else:
                loose[d] += f
    return held, loose


def stacked(world, runs, title, fname):
    fig = plt.figure(figsize=(4.2 * len(runs), 5.6))
    gs = fig.add_gridspec(2, len(runs), height_ratios=[3, 1], hspace=0.12, wspace=0.12)
    print(f"\n{title}")
    for k, (run, label) in enumerate(runs):
        held, loose = shares(run)
        tot = held.sum(axis=1)
        cols = [c for c in ORDER[world] if c in held.columns]
        frac = held[cols].div(tot.where(tot >= MIN_FOOD), axis=0) * 100
        ax, bx = fig.add_subplot(gs[0, k]), fig.add_subplot(gs[1, k])
        x = np.array(held.index)
        ax.stackplot(x, *[frac[c].values for c in cols], colors=[HUE[c] for c in cols],
                     labels=cols, edgecolor="white", linewidth=0.4)
        ax.set_xlim(0, 99), ax.set_ylim(0, 100)
        ax.set_title(f"{label}" + ("" if x.max() >= 98 else f" (died out day {x.max()})"), fontsize=11, loc="left")
        ax.set_xticklabels([])
        if k == 0:
            ax.set_ylabel("share of the food households hold (%)")
        else:
            ax.set_yticklabels([])
        bx.fill_between(x, tot.values, color="#888888", alpha=0.35, linewidth=0)
        bx.plot(x, tot.values, color="#555555", linewidth=1.2)
        bx.set_xlim(0, 99), bx.set_ylim(0, None), bx.set_xlabel("day")
        if k == 0:
            bx.set_ylabel("food held,\nperson-day rations", fontsize=9)
        for a in (ax, bx):
            a.spines[["top", "right"]].set_visible(False)
            a.tick_params(labelsize=9)
        print(f"  {run}: days {x.min()}-{x.max()}, food held by no household {loose.sum() / (loose.sum() + tot.sum()) * 100:.1f}% of all "
              f"food-days; end shares " + ", ".join(f"{c} {frac[c].iloc[-1]:.0f}%" for c in cols if not math.isnan(frac[c].iloc[-1])))
    handles, labels = fig.axes[0].get_legend_handles_labels()
    allc = [c for c in ORDER[world] if any(c in a.get_legend_handles_labels()[1] for a in fig.axes[::2])]
    hmap = {}
    for a in fig.axes[::2]:
        for hd, lb in zip(*a.get_legend_handles_labels()):
            hmap.setdefault(lb, hd)
    fig.legend([hmap[c] for c in allc], allc, loc="upper right", ncol=len(allc), frameon=False, fontsize=10)
    fig.suptitle(title, x=0.01, ha="left", fontsize=13)
    fig.text(0.01, 0.005, "Top: each household's share of all the food held by households that night (hands of its members, stocks of the "
             "buildings it holds); blank on days households hold under 5 rations in all (or everyone is dead). Bottom: that food in all. One run a model (seed 2311).",
             fontsize=8.5, color="#555555")
    fig.savefig(os.path.join(HERE, fname), dpi=130, bbox_inches="tight")
    plt.close(fig)


def grid(runs, title, fname):
    rows = ASH + REED
    fig = plt.figure(figsize=(13, 3.0 * len(runs)))
    gs = fig.add_gridspec(len(runs), 2, width_ratios=[60, 1], hspace=0.35, wspace=0.02, top=0.965, bottom=0.03)
    axes = [fig.add_subplot(gs[i, 0]) for i in range(len(runs))]
    cax = fig.add_subplot(gs[len(runs) // 2 - 1:len(runs) // 2 + 1, 1])
    print(f"\n{title}")
    for ax, (run, label) in zip(axes, runs):
        held, loose = shares(run)
        tot = held.sum(axis=1)
        frac = held.reindex(columns=rows, fill_value=0.0).div(tot.where(tot >= MIN_FOOD), axis=0) * 100
        m = frac.T.values
        im = ax.imshow(m, aspect="auto", cmap="Blues", vmin=0, vmax=40, interpolation="nearest",
                       extent=(frac.index.min() - 0.5, frac.index.max() + 0.5, len(rows) - 0.5, -0.5))
        ax.axhline(7.5, color="#c62828", linewidth=1.5)
        ax.set_yticks(range(len(rows)))
        ax.set_yticklabels([f"{r} (A)" if r in ASH else f"{r} (R)" for r in rows], fontsize=7.5)
        ash = frac[ASH].sum(axis=1)
        ax.set_title(f"{label}: Ashfolk hold {ash.iloc[:10].mean():.0f}% (days 0-9), {ash.iloc[45:55].mean():.0f}% (days 45-54), "
                     f"{ash.iloc[-10:].mean():.0f}% (last 10 days)", fontsize=10, loc="left")
        ax.set_xlim(-0.5, 99.5)
        print(f"  {run}: food held by no household {loose.sum() / (loose.sum() + tot.sum()) * 100:.1f}%; "
              f"top at end: " + ", ".join(f"{c} {v:.0f}%" for c, v in frac.iloc[-1].sort_values(ascending=False).head(4).items()))
    for ax in axes[:-1]:
        ax.set_xticklabels([])
    axes[-1].set_xlabel("day")
    cb = fig.colorbar(im, cax=cax, extend="max")
    cb.set_label("share of the food households hold (%)", fontsize=9)
    fig.suptitle(title, x=0.01, ha="left", fontsize=13, y=0.99)
    fig.text(0.01, 0.002, "Each row a household (A Ashfolk, above the red line; R Reedfolk); shade: its share of all the food held by "
             "households that night. Shares above 40% are drawn at the darkest shade. White: none held, or households hold under 5 rations in all.", fontsize=8.5, color="#555555")
    fig.savefig(os.path.join(HERE, fname), dpi=120, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    stacked("m5", W1, "World 1, the Scattering: each household's share of the food held, by model", "household_food_share_w1.png")
    stacked("m1b", W3, "World 3, Fallowmere: each household's share of the food held, by model", "household_food_share_w3.png")
    grid(W2, "World 2, Wealdmarch: each household's share of the food held, by run", "household_food_share_w2.png")
