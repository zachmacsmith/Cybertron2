"""Small multiples of the Scattering's six Haiku 5.5 runs (Zach, 11 Dec: "make the small multiples chart for the scattering haiku
runs"): one column per run (seed 2311, the original arm, and the repeats 2312 to 2316, W-220), people alive above and food held below
on shared axes, and a last column with every run faint and the mean bold. People: a run that died out counts 0 after its end, so the
mean is the expected number alive on that day. Food: the mean is over the runs still going, drawn while at least three are.
Series from runs_compare.json (seed 2311) and seed_series.json (run seed_series.py first); per-run outcomes from seed_spread.json.
With --model sonnet55 it draws the Sonnet 5.5 runs instead (seed 2311 and the repeats 2312 and 2313, Zach, 11 Dec: "the food and
people charts of just sonnet with all 3 runs with their current progress"): repeats are read from their journals as they stand, a
run still going is marked "running", and the mean is drawn only up to the last day every run has reached.

    python3 docs/review/39_monoculture/seed_multiples.py [--model sonnet55] [/home/user/mono1]
    python3 docs/review/39_monoculture/seed_multiples.py --overlay        (Haiku 5.5 and Sonnet 5.5 on one chart: seed_overlay_scattering.png)
    --world fallowmere draws Fallowmere's runs instead (days 0 to 59; Zach, 12 Dec: the Sonnet repeats there finished)
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
INK, MUTED = "#333333", "#777777"
LAST = 49
WORLDS = {"scattering": dict(pre="m5", last=49, name="The Scattering", title="The Scattering (16 founders, 4 households)",
                             engine="00c8cb9b"),
          "fallowmere": dict(pre="m1b", last=59, name="Fallowmere", title="Fallowmere (12 founders, 3 households)", engine="c42fb8ee")}
CUR = dict(WORLDS["scattering"], key="scattering")


def set_world(key):
    global LAST
    CUR.clear()
    CUR.update(WORLDS[key], key=key)
    LAST = CUR["last"]
MODELS = {"haiku55": ("Haiku 5.5", "#2a78d6", "#9ec3ee", range(2312, 2317)),
          "sonnet55": ("Sonnet 5.5", "#eb6834", "#f6b99d", range(2312, 2314))}


def runs(model="haiku55", root="/home/user/mono1"):
    pre = CUR["pre"]
    base = json.load(open(os.path.join(HERE, "runs_compare.json")))[f"{pre}_{model}"]
    if model == "haiku55":
        reps = json.load(open(os.path.join(HERE, "seed_series.json")))
        out = [(2311, base)] + [(s, reps[f"{pre}_haiku55_s{s}"]) for s in MODELS[model][3]]
        outcome = {r["seed"]: r for r in json.load(open(os.path.join(HERE, "seed_spread.json")))[CUR["name"]]["haiku55"]}
        return out, outcome
    import mono_food as MF  # noqa: E402
    import mono_population as MP  # noqa: E402
    import seed_spread as SS  # noqa: E402
    out, outcome = [(2311, base)], {}
    for s in MODELS[model][3]:
        path = os.path.join(root, f"{pre}_{model}_s{s}")
        xs, ys, born = MP.series(path)
        fx, fy = MF.series(path)
        out.append((s, {"pop": (xs, ys), "food": (fx, fy), "born": born}))
    for s, r in out:
        xs, ys = r["pop"]
        running = bool(ys[-1]) and xs[-1] < LAST
        days = xs[-1] + 1 if running else LAST + 1                    # a finished run over the whole window, as seed_spread.py
        o = SS.measure(root, pre, model if s == 2311 else f"{model}_s{s}", days)
        if running:                                       # still going: person-days so far, per founder-day so far
            o.update(running=xs[-1], alive=ys[-1])
        outcome[s] = o
    return out, outcome


def daily(xs, ys, food=False):
    p = dict(zip(xs, ys))
    dead = xs and ys[-1] == 0
    return [p.get(t, 0 if (not food and dead and t > xs[-1]) else None) for t in range(LAST + 1)]


def style(ax, top, ylabel=None):
    ax.set_xlim(0, LAST + 1)
    ax.set_ylim(0, top)
    ax.grid(axis="y", color="#ececec", lw=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#bbb")
    ax.tick_params(labelsize=7, colors="#555")
    ax.set_xticks(list(range(0, LAST + 1, 10)))
    ax.yaxis.set_major_locator(MaxNLocator(integer=True, nbins=5))
    if not ylabel:
        ax.tick_params(axis="y", labelleft=False)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=8, color=INK)


def main(model="haiku55", root="/home/user/mono1"):
    name, BLUE, PALE, _ = MODELS[model]
    out = os.path.join(HERE, f"seed_multiples_{CUR['key']}.png" if model == "haiku55" else f"seed_multiples_{CUR['key']}_{model}.png")
    rs, outcome = runs(model, root)
    n = len(rs)
    fig, axes = plt.subplots(2, n + 1, figsize=(17 if n > 4 else 3.4 * (n + 1), 6.2), sharex=True, sharey="row")
    ptop = max(max(r["pop"][1]) for _, r in rs) + 2
    ftop = max(max(r["food"][1]) for _, r in rs) * 1.08
    pops, foods = [], []
    for i, (seed, r) in enumerate(rs):
        ap, af = axes[0][i], axes[1][i]
        xs, ys = r["pop"]
        fx, fy = r["food"]
        pops.append(daily(xs, ys))
        foods.append(daily(fx, fy, food=True))
        ap.plot(xs, ys, color=BLUE, lw=1.8, solid_capstyle="round")
        for bx, by in r.get("born") or []:
            ap.plot([bx], [by], marker="|", color=BLUE, ms=6, mew=1.2)
        af.plot(fx, fy, color=BLUE, lw=1.8, solid_capstyle="round")
        o = outcome[seed]
        end = f"died out, day {o['died_out']}" if not o["alive"] else f"{o['alive']} alive at day {LAST}"
        if o.get("running") is not None:
            end = f"running: day {o['running']}, {o['alive']} alive"
        if not o["alive"]:
            ap.plot([xs[-1]], [0], marker="x", color=INK, ms=6, mew=1.4, clip_on=False, zorder=4)
        ap.set_title(f"seed {seed}{' (original)' if seed == 2311 else ''}\n{end}", fontsize=8.5, color=INK, loc="left")
        so_far = " so far" if o.get("running") is not None else ""
        af.set_title(f"person-days/founder-day {o['person_days']:.2f}{so_far}\nmissed meals/10 pd {o['missed10']:.2f}{so_far}", fontsize=7.5,
                     color=MUTED, loc="left")
        style(ap, ptop, "people alive" if i == 0 else None)
        style(af, ftop, "food held (nights' meals)" if i == 0 else None)
    ap, af = axes[0][n], axes[1][n]
    for p, f in zip(pops, foods):
        ap.plot(range(LAST + 1), p, color=PALE, lw=1.1)
        af.plot(range(LAST + 1), [v if v is not None else float("nan") for v in f], color=PALE, lw=1.1)
    reach = min([o["running"] for o in outcome.values() if o.get("running") is not None] or [LAST])
    mp = [sum(p[t] for p in pops) / n for t in range(reach + 1)]
    ap.plot(range(reach + 1), mp, color=BLUE, lw=2.6, solid_capstyle="round")
    mf = []
    for t in range(reach + 1):
        v = [f[t] for f in foods if f[t] is not None]
        mf.append(sum(v) / len(v) if len(v) >= 3 else float("nan"))
    af.plot(range(reach + 1), mf, color=BLUE, lw=2.6, solid_capstyle="round")
    words = {3: "three", 6: "six"}.get(n, str(n))
    upto = f", to day {reach}" if reach < LAST else ""
    ap.set_title(f"all {words} runs (pale)\nmean, bold: expected people alive{upto}", fontsize=8.5, color=INK, loc="left")
    af.set_title("mean over the runs still going\n(drawn while at least 3 are)", fontsize=7.5, color=MUTED, loc="left")
    style(ap, ptop)
    style(af, ftop)
    for ax in axes[1]:
        ax.set_xlabel("day", fontsize=8, color=INK)
    fig.suptitle(f"{CUR['title']}: all {name}, {words} runs on the original engine ({CUR['engine']}), days 0 to {LAST}"
                 + (" (two still running)" if reach < LAST else ""), x=0.01, ha="left", fontsize=11.5, color=INK)
    fig.text(0.01, 0.01, "Ticks: births. x: the day the last person died. Seeds vary frailty, weather, blight, wild food, births, work "
             "and road chances and act order; the map, founders, lore and stores are the same in every run.", fontsize=7,
             color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    fig.savefig(out, dpi=150)
    print(out)


def overlay(root="/home/user/mono1", out=None):
    out = out or os.path.join(HERE, f"seed_overlay_{CUR['key']}.png")
    """Haiku 5.5 and Sonnet 5.5 on one chart (Zach, 11 Dec: "the sonnet averages and haiku averages (with all runs faded) on the same
    one for both people and food"): every run pale, each model's mean bold. People: a died-out run counts 0. Food: the mean over the
    runs still going, drawn while at least half of them are. A mean stops at the last day every one of its runs has reached."""
    from matplotlib.lines import Line2D  # noqa: E402
    fig, (ap, af) = plt.subplots(1, 2, figsize=(14, 5.4))
    handles = []
    for model in ("haiku55", "sonnet55"):
        name, col, pale, _ = MODELS[model]
        rs, outcome = runs(model, root)
        n = len(rs)
        pops = [daily(*r["pop"]) for _, r in rs]
        foods = [daily(*r["food"], food=True) for _, r in rs]
        for p_, f_ in zip(pops, foods):
            ap.plot(range(LAST + 1), [v if v is not None else float("nan") for v in p_], color=pale, lw=1, alpha=0.8)
            af.plot(range(LAST + 1), [v if v is not None else float("nan") for v in f_], color=pale, lw=1, alpha=0.8)
        reach = min([o["running"] for o in outcome.values() if o.get("running") is not None] or [LAST])
        mp = [sum(p_[t] for p_ in pops) / n for t in range(reach + 1)]
        need = (n + 1) // 2
        mf = []
        for t in range(reach + 1):
            v = [f_[t] for f_ in foods if f_[t] is not None]
            mf.append(sum(v) / len(v) if len(v) >= need else float("nan"))
        ap.plot(range(reach + 1), mp, color=col, lw=2.6, solid_capstyle="round")
        af.plot(range(reach + 1), mf, color=col, lw=2.6, solid_capstyle="round")
        going = sum(1 for o in outcome.values() if o.get("running") is not None)
        handles.append(Line2D([], [], color=col, lw=2.6, label=f"{name}: mean of {n} runs" + (f" ({going} still running, mean to day {reach})" if going else "")))
        handles.append(Line2D([], [], color=pale, lw=1.2, label=f"{name}: each run"))
    style(ap, None, "people alive")
    style(af, None, "food held (nights' meals, all stores and hands)")
    for ax in (ap, af):
        ax.set_ylim(bottom=0)
        ax.tick_params(axis="y", labelleft=True)
        ax.set_xlabel("day", fontsize=8, color=INK)
    ap.set_title("People alive (mean: expected people alive; a died-out run counts 0)", loc="left", fontsize=10, color=INK)
    af.set_title("Food held (mean over the runs still going, while at least half are)", loc="left", fontsize=10, color=INK)
    fig.legend(handles=handles, loc="upper center", ncol=2, frameon=False, fontsize=8.5, bbox_to_anchor=(0.5, 0.93))
    fig.suptitle(f"{CUR['title']}: Haiku 5.5 against Sonnet 5.5, every run, original engine ({CUR['engine']})",
                 x=0.01, ha="left", fontsize=11.5, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.84))
    fig.savefig(out, dpi=150)
    print(out)


if __name__ == "__main__":
    if "--world" in sys.argv:
        i = sys.argv.index("--world")
        set_world(sys.argv[i + 1])
        del sys.argv[i:i + 2]
    if "--overlay" in sys.argv:
        overlay(*[x for x in sys.argv[1:] if x != "--overlay"])
        sys.exit()
    a = sys.argv[1:]
    model = a[a.index("--model") + 1] if "--model" in a else "haiku55"
    rest = [x for i, x in enumerate(a) if x != "--model" and (i == 0 or a[i - 1] != "--model")]
    main(model, *rest)
