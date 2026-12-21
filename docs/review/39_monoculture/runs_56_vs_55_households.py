"""People alive in each household by day, the 5.6-model monoculture runs so far against their 5.5 counterparts (W-232; Zach, 21 Dec:
"split population to be based on household ... comparing model within household"). One panel per household of Fallowmere (Ashby,
Reeve, Colle) and the Scattering (Strand, Fell, Meade, Holt); colours and line styles as runs_56_vs_55.py (solid 5.6, dashed 5.5).
A person counts for the household the day's checkpoint puts them in (people_days view: one row a person a day from each day's last
checkpoint; a person who joins another household moves with it). The 5.6 runs' table is built from their local journals
(exchange.view_tables); the 5.5 runs' is the published views/people_days.parquet, downloaded once to /home/user/mono1/analysis/hf55.

    python3 docs/review/39_monoculture/runs_56_vs_55_households.py
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
from cybertron2.engine import exchange  # noqa: E402
from runs_56_vs_55 import HEADS, OPUS, SONNET, WORLDS  # noqa: E402
from runs_compare import style  # noqa: E402

ROOT = "/home/user/mono1"
HF = os.path.join(ROOT, "analysis", "hf55")
DATASET = "zachmacsmith/cybertron2-runs"
HOUSEHOLDS = {"Fallowmere": ["Ashby", "Reeve", "Colle"], "The Scattering": ["Strand", "Fell", "Meade", "Holt"]}


def people_55(run):
    path = os.path.join(HF, "runs", run, "views", "people_days.parquet")
    if not os.path.exists(path):
        os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
        from huggingface_hub import hf_hub_download
        hf_hub_download(DATASET, f"runs/{run}/views/people_days.parquet", repo_type="dataset", local_dir=HF)
    return pd.read_parquet(path, columns=["day", "name", "alive", "household"])


def people_56(run):
    return pd.DataFrame(exchange.view_tables(os.path.join(ROOT, run))["people_days"])[["day", "name", "alive", "household"]]


def by_household(df):
    alive = df[df.alive.fillna(False).astype(bool)]
    t = alive.groupby(["household", "day"]).size().unstack(0).fillna(0)
    return t.reindex(range(int(df.day.max()) + 1)).fillna(0)


def main():
    ncol = max(len(h) for h in HOUSEHOLDS.values())
    fig, axes = plt.subplots(len(WORLDS), ncol, figsize=(5 * ncol, 9.6), squeeze=False)
    print("world | household | setup | 5.6 day | alive 5.6 / 5.5 same day")
    for row, (title, arms) in enumerate(WORLDS.items()):
        world = title.split(" (")[0]
        hhs = HOUSEHOLDS[world]
        tables = []
        for run, base, setup, col in arms:
            tables.append((setup, col, by_household(people_56(run)), by_household(people_55(base))))
            print(f"read {run} and {base}", flush=True)
        xmax = max(int(o.index.max()) for *_, o in tables) + 1
        top = max(max(n.values.max(), o.values.max()) for *_, n, o in tables)
        for i, hh in enumerate(hhs):
            ax = axes[row][i]
            for setup, col, n, o in tables:
                if hh in o:
                    ax.plot(o.index, o[hh], color=col, lw=1.3, ls=(0, (4, 2.5)), alpha=0.75, drawstyle="steps-post")
                ys = n[hh] if hh in n else pd.Series(0, index=n.index)
                ax.plot(n.index, ys, color=col, lw=2.4, drawstyle="steps-post")
                ax.plot([n.index[-1]], [ys.iloc[-1]], marker="o", ms=4.5, color=col)
                d = int(n.index[-1])
                o_at = o[hh].get(d, o[hh].iloc[-1]) if hh in o else 0
                print(f"{world} | {hh} | {setup} | {d} | {int(ys.iloc[-1])} / {int(o_at)}")
            ax.set_xlim(0, xmax)
            ax.set_ylim(0, top + 1)
            style(ax, "people alive")
            ax.set_title(f"{world}: the {hh} household", loc="left", fontsize=10)
        for j in range(len(hhs), ncol):
            axes[row][j].axis("off")
    who = [Line2D([], [], color=c, lw=2.2, label=l) for c, l in ((OPUS, "all Opus"), (SONNET, "all Sonnet"),
                                                                  (HEADS, "Opus heads, Haiku 5.5 rest"))]
    who += [Line2D([], [], color="#666", lw=2.4, label="5.6 (running; dot: latest day)"),
            Line2D([], [], color="#666", lw=1.3, ls=(0, (4, 2.5)), label="5.5, same seed and engine")]
    fig.legend(handles=who, loc="upper center", ncol=5, frameon=False, fontsize=8.5, bbox_to_anchor=(0.5, 0.955))
    fig.suptitle("People alive by household: the 5.6 runs so far against the 5.5 runs (seed 2311, one run each)",
                 x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    out = os.path.join(HERE, "runs_56_vs_55_households.png")
    fig.savefig(out, dpi=150)
    print(out)


if __name__ == "__main__":
    main()
