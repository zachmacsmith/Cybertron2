"""Survival against cost (Zach, 11 Dec: "person-days against cost for the models ... the sort of Pareto frontier"): person-days lived
per founder-day over each world's window (Fallowmere days 0 to 59, the Scattering 0 to 49; a died-out arm adds 0 after) against the
run's API-equivalent cost (the last day's cumulative cost_usd in days.jsonl, the prices the Claude Code CLI reports), log scale. The
Pareto frontier joins the arms no other arm beats on both (cheaper and longer-lived). All arms on each world's original engine; one run
each.

    python3 docs/review/39_monoculture/pareto_cost.py [/home/user/mono1]
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mono_population as MP  # noqa: E402
import intermediate_measures as IM  # noqa: E402

WORLDS = [
    ("Fallowmere (12 founders), days 0 to 59", 60, [
        ("m1b_opus55", "Opus 5.5", "#1baf7a", "o"), ("m1b_sonnet55", "Sonnet 5.5", "#eb6834", "o"),
        ("m1b_haiku55", "Haiku 5.5", "#2a78d6", "o"), ("mono_m1_heads_orig", "Opus heads, Haiku rest", "#222222", "D"),
        ("mono_m1_heads_fable", "Fable heads, Haiku rest", "#b5338a", "D")]),
    ("The Scattering (16 founders), days 0 to 49", 50, [
        ("m5_opus55", "Opus 5.5", "#1baf7a", "o"), ("m5_sonnet55", "Sonnet 5.5", "#eb6834", "o"),
        ("m5_haiku55", "Haiku 5.5", "#2a78d6", "o"), ("m5_sonnet5", "Sonnet 5", "#e87ba4", "o"),
        ("m5_sonnet45", "Sonnet 4.5", "#b04a1c", "o"), ("m5_haiku45", "Haiku 4.5", "#7b61c9", "o"),
        ("mono_m5_heads_orig", "Opus heads, Haiku rest", "#222222", "D")]),
]


OFFSET = {("Fall", "Fable heads, Haiku rest"): (-120, 10), ("Fall", "Opus 5.5"): (8, 4),
          ("The ", "Opus heads, Haiku rest"): (-20, -32), ("The ", "Sonnet 5.5"): (8, 6)}   # labels kept apart (presentation only)


LINEAR_OFFSET = {("Fall", "Fable heads, Haiku rest"): (-60, 12)}


def point(root, run, days, metric="person-days"):
    if metric == "hunger":                                                    # missed meals per 10 person-days over the run
        IM.WINDOW = days
        pre, model = run.rsplit("_", 1) if not run.startswith("mono_") else (run.rsplit("_", 2)[0], "_".join(run.rsplit("_", 2)[1:]))
        r = IM.measures(root, pre, model)
        rows = [json.loads(x) for x in open(os.path.join(root, run, "days.jsonl"))][:days]
        return float(rows[-1].get("cost_usd") or 0), 10 * float(r["outcome: missed meals / person-day"])
    xs, ys, _ = MP.series(os.path.join(root, run))
    p = dict(zip(xs, ys))
    pd = sum(p.get(t, 0) if t <= max(xs) else 0 for t in range(days)) / (ys[0] * days)
    rows = [json.loads(x) for x in open(os.path.join(root, run, "days.jsonl"))][:days]
    return float(rows[-1].get("cost_usd") or 0), pd


def frontier(pts, lower=False):
    """The arms no other beats on both: sorted by cost, each one better than every cheaper one (higher, or lower if `lower`)."""
    out, best = [], None
    for c, v, *rest in sorted(pts):
        if best is None or (v < best if lower else v > best):
            out.append((c, v))
            best = v
    return out


def main(root="/home/user/mono1", out=os.path.join(HERE, "pareto_cost.png"), only=None, log=True, metric="person-days"):
    worlds = [x for x in WORLDS if only is None or x[0].startswith(only)]
    fig, axes = plt.subplots(1, len(worlds), figsize=(7.5 * len(worlds) - (0 if len(worlds) > 1 else 0.5), 5.8), squeeze=False)
    axes = axes[0]
    data = {}
    for ax, (title, days, arms) in zip(axes, worlds):
        pts = []
        for run, label, col, mk in arms:
            if not os.path.exists(os.path.join(root, run, "days.jsonl")):
                continue
            c, v = point(root, run, days, metric)
            pts.append((c, v, label, col, mk))
            data[run] = {"label": label, "cost_usd": round(c, 2), ("missed_meals_per_10_person_days" if metric == "hunger" else "person_days_per_founder_day"): round(v, 3)}
        fr = frontier(pts, lower=metric == "hunger")
        ax.plot([c for c, _ in fr], [v for _, v in fr], color="#999", lw=1.4, ls="--", zorder=1, label="Pareto frontier")
        for c, v, label, col, mk in pts:
            on = any(abs(c - a) < 1e-9 and abs(v - b) < 1e-9 for a, b in fr)
            ax.plot([c], [v], mk, ms=10, color=col if mk == "o" else "white", mec=col if mk == "D" else "white",
                    mew=2.2 if mk == "D" else 1.4, zorder=3)
            off = (LINEAR_OFFSET if not log else {}).get((title[:4], label)) or OFFSET.get((title[:4], label), (7, -4 if mk == "D" else 4))
            ax.annotate(f"{label}\n${c:.0f}", (c, v), xytext=off, textcoords="offset points", fontsize=7.8, ha="left",
                        color="#222" if on else "#666", weight="bold" if on else "normal")
        if log:
            ax.set_xscale("log")
            ax.set_xlim(1, 300)
        else:
            ax.set_xlim(0, max(c for c, *_ in pts) * 1.2)
        ax.set_ylim(0, max(v for _, v, *_ in pts) * 1.15)
        if metric == "hunger":
            ax.invert_yaxis()                                                # up is better, as on the person-days charts
        ax.set_title(title, loc="left", fontsize=10)
        ax.set_xlabel("API-equivalent cost of the run (US$" + (", log scale)" if log else ")"), fontsize=8.5)
        ax.set_ylabel("missed meals per 10 person-days (fewer is higher)" if metric == "hunger" else "person-days lived per founder-day",
                      fontsize=8.5)
        ax.grid(color="#eee", lw=0.8, which="both")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color("#bbb")
        ax.tick_params(labelsize=8, colors="#555")
        ax.legend(loc="lower right", frameon=False, fontsize=8)
    fig.suptitle("Survival against cost: monocultures (circles) and mixed households (diamonds), one run each; bold labels on the "
                 "frontier" if len(worlds) > 1 else ("Hunger" if metric == "hunger" else "Survival") + " against cost: monocultures (circles), mixed households (diamonds)\n"
                 "one run each; bold labels on the frontier", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94 if len(worlds) > 1 else 0.90))
    fig.savefig(out, dpi=150)
    json.dump(data, open(out.replace(".png", ".json"), "w"), indent=1)
    for k, v in data.items():
        print(k, v)
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:2])
    main(*sys.argv[1:2], out=os.path.join(HERE, "pareto_cost_fallowmere.png"), only="Fallowmere")   # Fallowmere alone (Zach)
    main(*sys.argv[1:2], out=os.path.join(HERE, "pareto_cost_fallowmere_linear.png"), only="Fallowmere", log=False)   # linear cost
    main(*sys.argv[1:2], out=os.path.join(HERE, "pareto_cost_scattering_linear.png"), only="The Scattering", log=False)
    for w, short in (("Fallowmere", "fallowmere"), ("The Scattering", "scattering")):              # hunger against cost (Zach)
        main(*sys.argv[1:2], out=os.path.join(HERE, f"pareto_hunger_{short}_linear.png"), only=w, log=False, metric="hunger")
