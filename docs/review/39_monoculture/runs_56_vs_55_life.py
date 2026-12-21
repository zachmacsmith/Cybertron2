"""Births and deaths in the 5.6-model monoculture runs so far against their 5.5 counterparts (W-232): running totals by day of births,
of all deaths, and of deaths of hunger, in Fallowmere and the Scattering (seed 2311, same engine copies). Colours and line styles as
runs_56_vs_55.py (solid 5.6, dashed 5.5). Counted from the journal's events table (kind birth and death; a death is of hunger when
its text says so): the 5.6 runs from their local run.db, the 5.5 runs from the events table published on the dataset (their local
journals were removed after they were verified on the dataset), downloaded once to /home/user/mono1/analysis/hf55.

    python3 docs/review/39_monoculture/runs_56_vs_55_life.py
"""
import os
import sqlite3
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from runs_56_vs_55 import HEADS, OPUS, SONNET, WORLDS  # noqa: E402
from runs_compare import style  # noqa: E402

ROOT = "/home/user/mono1"
HF = os.path.join(ROOT, "analysis", "hf55")
DATASET = "zachmacsmith/cybertron2-runs"
KEYS = [("births", "births"), ("deaths", "deaths, every cause"), ("hunger", "deaths of hunger")]


def events_56(run):
    db = sqlite3.connect(f"file:{os.path.join(ROOT, run, 'run.db')}?mode=ro", uri=True)
    ev = pd.read_sql("select day, kind, text from events where kind in ('birth', 'death')", db)
    last = db.execute("select max(day) from events").fetchone()[0]
    return ev, last


def events_55(run):
    path = os.path.join(HF, "runs", run, "journal", "events.parquet")
    if not os.path.exists(path):
        os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
        from huggingface_hub import hf_hub_download
        hf_hub_download(DATASET, f"runs/{run}/journal/events.parquet", repo_type="dataset", local_dir=HF)
    ev = pd.read_parquet(path, columns=["day", "kind", "text"])
    return ev[ev.kind.isin(["birth", "death"])], int(ev.day.max())


def totals(ev, last):
    out = {}
    for key, _ in KEYS:
        if key == "births":
            sel = ev[ev.kind == "birth"]
        elif key == "deaths":
            sel = ev[ev.kind == "death"]
        else:
            sel = ev[(ev.kind == "death") & ev.text.str.contains("of hunger", na=False)]
        per = np.bincount(sel.day.astype(int), minlength=last + 1)[:last + 1]
        out[key] = (list(range(last + 1)), np.cumsum(per).tolist())
    return out


def main():
    fig, axes = plt.subplots(len(WORLDS), len(KEYS), figsize=(18, 10.4), squeeze=False)
    print("world | setup | 5.6 day | births 5.6 / 5.5 | deaths 5.6 / 5.5 | of hunger 5.6 / 5.5   (5.5 at the same day)")
    for row, (title, arms) in enumerate(WORLDS.items()):
        xmax = 0
        for run, base, setup, col in arms:
            n_ev, n_last = events_56(run)
            o_ev, o_last = events_55(base)
            n, o = totals(n_ev, n_last), totals(o_ev, o_last)
            xmax = max(xmax, o_last + 1)
            for ax, (key, _) in zip(axes[row], KEYS):
                ax.step(*o[key], where="post", color=col, lw=1.3, ls=(0, (4, 2.5)), alpha=0.75)
                ax.step(*n[key], where="post", color=col, lw=2.4)
                ax.plot([n[key][0][-1]], [n[key][1][-1]], marker="o", ms=4.5, color=col)
            d = min(n_last, o_last)
            print(f"{title.split(' (')[0]} | {setup} | {n_last} | " + " | ".join(
                f"{n[k][1][n_last]} / {o[k][1][d]}" for k, _ in KEYS))
        for ax, (key, label) in zip(axes[row], KEYS):
            ax.set_xlim(0, xmax)
            style(ax, f"{label}, running total")
            ax.set_title(f"{title.split(' (')[0]}: {label}", loc="left", fontsize=10)
    who = [Line2D([], [], color=c, lw=2.2, label=l) for c, l in ((OPUS, "all Opus"), (SONNET, "all Sonnet"),
                                                                  (HEADS, "Opus heads, Haiku 5.5 rest"))]
    who += [Line2D([], [], color="#666", lw=2.4, label="5.6 (running; dot: latest day)"),
            Line2D([], [], color="#666", lw=1.3, ls=(0, (4, 2.5)), label="5.5, same seed and engine")]
    fig.legend(handles=who, loc="upper center", ncol=5, frameon=False, fontsize=8.5, bbox_to_anchor=(0.5, 0.955))
    fig.suptitle("Fallowmere and the Scattering: births and deaths, the 5.6 runs so far against the 5.5 runs (seed 2311, one run each)",
                 x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    out = os.path.join(HERE, "runs_56_vs_55_life.png")
    fig.savefig(out, dpi=150)
    print(out)


if __name__ == "__main__":
    main()
