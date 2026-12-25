"""The repeat runs over 100 days (W-234; Zach, 25 Dec: "for the repeat runs, show the spread similar to the charts we did originally
for haiku in the earliest repat runs. E.g all the runs alongside each other, in one shared, and then comaprison e.g between two models
with the runs"). The 50-day charts were seed_spread.py, seed_multiples.py and its --overlay; these are the same three for days 0 to 99:

  repeats_spread.png               every run of every model as a dot, the original seed (2311) ringed, a model with one run grey:
                                   person-days lived and missed meals per 10 person-days, the Scattering and Fallowmere
  repeats_multiples_<model>.png    one column per run of one model in the Scattering (people alive above, food held below, shared
                                   axes) and a last column with every run pale and the mean bold
  repeats_overlay_<a>_<b>.png      two models on one chart, every run pale, each model's mean bold

Each run's series is read the same way as ext100_charts.read (its run.db: alive after night d, food at dawn d, missed meals on
night d). Person-days are counted as on the social charts: the days 0 to 98 that read gives, plus the people alive at the end of
day 99 for a run that did not die out (scattering_ceiling.runs). The original runs come from ext100.json and ext100_day99.json (as
scattering_ceiling.runs), Sonnet 5 and Opus 5 from ext_sonnet5.json and ext_opus5.json. Four repeats died out before day 50 and
were never carried on (Haiku 5.5: the Scattering seed 2312, Fallowmere seeds 2315 and 2316; Sonnet 5.5: the Scattering seed 2312):
their run.db is not kept here, so their
series come from seed_series.json (people alive at dawn, mono_population.series) and their missed meals from seed_spread.json; a
one-day offset against the others is possible. A run still alive there is waiting to be carried on and counts as still going. A run still going is drawn to the day it has reached and left out of means and dots.

    python3 docs/review/39_monoculture/repeats_100.py [--cached]
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import to_rgb  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scattering_ceiling as SC  # noqa: E402

ROOT = "/home/user/mono1"
CACHE = os.path.join(HERE, "repeats_100.json")
INK, MUTED, GRID, GREY = "#333333", "#777777", "#ececec", "#555555"
LAST = 99
KEY = {"Opus 5.6": "opus56", "Sonnet 5.6": "sonnet56", "Opus 5.5": "opus55", "Sonnet 5.5": "sonnet55", "Haiku 5.5": "haiku55",
       "Sonnet 5": "sonnet5", "Opus 5": "opus5"}
SEEDS = {("m5", "Opus 5.6"): [2312, 2313], ("m5", "Opus 5.5"): [2312, 2313], ("m5", "Sonnet 5.6"): [2312, 2313],
         ("m5", "Haiku 5.5"): [2312, 2313, 2314, 2315, 2316], ("m1b", "Haiku 5.5"): [2312, 2313, 2314, 2315, 2316],
         ("m5", "Sonnet 5.5"): [2312, 2313], ("m1b", "Sonnet 5.5"): [2312, 2313], ("m1b", "Sonnet 5.6"): [2312, 2313]}
WORLD = {"m5": ("The Scattering", "the Scattering", "The Scattering (16 founders, 4 households)"),
         "m1b": ("Fallowmere", "Fallowmere", "Fallowmere (12 founders, 3 households)")}
CEIL = json.load(open(os.path.join(HERE, "ceiling.json")))


def pale(c, f=0.62):
    r, g, b = to_rgb(c)
    return (r + (1 - r) * f, g + (1 - g) * f, b + (1 - b) * f)


def from_db(run):
    import ext100_charts as X
    _, r = X.read(run)
    if not r["alive"]:
        return dict(alive=[])
    done = os.path.exists(os.path.join(ROOT, f"{run}.done"))
    end = None if "died_out" in r else r["alive"][-1]
    return dict(alive=r["alive"], food=r["food"], missed=r["missed"], births=r["births"], died_out=r.get("died_out"),
                end99=end if done else None, running=None if done else r["day"][-1])


def original(pre, model):
    if model in ("Sonnet 5", "Opus 5"):
        e = json.load(open(os.path.join(HERE, f"ext_{KEY[model]}.json")))
        return dict(alive=e["alive"], food=e["food"], missed=e["missed"], births=e["births"], died_out=e.get("died_out"),
                    end99=None, running=None)
    e = json.load(open(os.path.join(HERE, "ext100.json")))[f"{pre}_{KEY[model]}"]
    x99 = json.load(open(os.path.join(HERE, "ext100_day99.json"))).get(f"{pre}_{KEY[model]}", {})
    return dict(alive=e["alive"], food=e["food"], missed=e["missed"], births=e["births"], died_out=e.get("died_out"),
                end99=None if "died_out" in e else x99.get("alive99", 0), running=None)


def from_series(run, world, model="haiku55"):
    s = json.load(open(os.path.join(HERE, "seed_series.json")))[run]
    (xs, ys), (fx, fy) = s["pop"], s["food"]
    p, f = dict(zip(xs, ys)), dict(zip(fx, fy))
    days = range(xs[-1] + 1)
    alive = [p.get(d, 0) for d in days]
    seed = int(run.rsplit("_s", 1)[1])
    o = next(r for r in json.load(open(os.path.join(HERE, "seed_spread.json")))[world][model] if r["seed"] == seed)
    born, tot = [], 0
    bdays = {bx for bx, _ in s.get("born") or []}
    for d in days:
        tot += d in bdays
        born.append(tot)
    return dict(alive=alive, food=[f.get(d) for d in days], missed=None, missed10=o["missed10"], births=born,
                died_out=xs[-1] if ys[-1] == 0 else None, end99=None, running=None if ys[-1] == 0 else xs[-1])  # alive: still to be carried on


def gather():
    out = {}
    for pre in ("m5", "m1b"):
        models = ["Opus 5.6", "Sonnet 5.6", "Opus 5.5", "Sonnet 5.5", "Opus 5", "Sonnet 5", "Haiku 5.5"]
        for m in models if pre == "m5" else models[:4] + ["Haiku 5.5"]:
            runs = {2311: original(pre, m)}
            for s in SEEDS.get((pre, m), []):
                run = f"{pre}_{KEY[m]}_s{s}"
                if os.path.exists(os.path.join(ROOT, run, "run.db")):
                    r = from_db(run)
                    if r["alive"]:                       # a run just started has no night yet
                        runs[s] = r
                elif run in json.load(open(os.path.join(HERE, "seed_series.json"))):
                    runs[s] = from_series(run, WORLD[pre][1] if pre == "m1b" else WORLD[pre][0], KEY[m])
            out[f"{pre}|{m}"] = {str(s): r for s, r in runs.items()}
    json.dump(out, open(CACHE, "w"))
    return out


def pdays(r):
    return sum(r["alive"]) + (r["end99"] or 0)


def missed10(r):
    if r["missed"] is None:
        return r["missed10"]
    return 10 * sum(r["missed"]) / max(pdays(r), 1)


def drawn(r, what):
    """The series as drawn: to the run's last day (a died-out run's line stops at its end)."""
    v = daily(r, what)
    return [x if x is not None and (r["died_out"] is None or t <= r["died_out"]) else float("nan") for t, x in enumerate(v)]


def daily(r, what):
    v = r[what]
    n = len(v)
    out = []
    for t in range(LAST + 1):
        if t < n:
            out.append(v[t])
        elif what == "alive" and r["died_out"] is not None:
            out.append(0)
        elif what == "alive" and r["end99"] is not None and t == LAST:
            out.append(r["end99"])
        else:
            out.append(None)
    return out


def ends(r):
    if r["running"] is not None:
        return f"running: day {r['running'] + 1}, {r['alive'][-1]} alive"
    if r["died_out"] is not None:
        return f"died out, day {r['died_out']}"
    return f"{r['end99']} alive at day {LAST}"


def style(ax, top, ylabel=None, left=True):
    ax.set_xlim(0, LAST + 1)
    ax.set_ylim(0, top)
    ax.grid(axis="y", color=GRID, lw=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#bbb")
    ax.tick_params(labelsize=7, colors="#555")
    ax.set_xticks(list(range(0, LAST + 2, 20)))
    ax.yaxis.set_major_locator(MaxNLocator(integer=True, nbins=5))
    ax.tick_params(axis="y", labelleft=left)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=8, color=INK)


def mean_series(rs):
    """Expected people alive (a died-out run counts 0) and mean food over the runs still going (while at least half are), over the
    finished runs."""
    done = [r for r in rs if r["running"] is None]
    pops = [daily(r, "alive") for r in done]
    foods = [daily(r, "food") for r in done]
    top = min(max(i for i, v in enumerate(p) if v is not None) for p in pops)
    mp = [sum(p[t] for p in pops) / len(pops) for t in range(top + 1)]
    need = (len(done) + 1) // 2
    mf = []
    for t in range(LAST + 1):
        v = [f[t] for f in foods if f[t] is not None]
        mf.append(sum(v) / len(v) if len(v) >= need else float("nan"))
    return mp, mf, len(done)


def multiples(D, pre, model):
    rs = sorted(((int(s), r) for s, r in D[f"{pre}|{model}"].items()), key=lambda x: x[0])
    col = SC.COL[model]
    n = len(rs)
    fig, axes = plt.subplots(2, n + 1, figsize=(max(3.0 * (n + 1), 10), 6.2), sharex=True, sharey="row")
    ptop = max(max(r["alive"]) for _, r in rs) + 2
    ftop = max(max(v for v in r["food"] if v is not None) for _, r in rs) * 1.08
    for i, (seed, r) in enumerate(rs):
        ap, af = axes[0][i], axes[1][i]
        p = daily(r, "alive")
        xs = [t for t, v in enumerate(p) if v is not None and (r["died_out"] is None or t <= r["died_out"])]
        ap.plot(xs, [p[t] for t in xs], color=col, lw=1.8, solid_capstyle="round")
        prev = 0
        for t, b in enumerate(r["births"][: len(r["alive"])]):
            if b > prev:
                ap.plot([t], [r["alive"][t]], marker="|", color=col, ms=6, mew=1.2)
            prev = b
        f = daily(r, "food")
        fx = [t for t, v in enumerate(f) if v is not None]
        af.plot(fx, [f[t] for t in fx], color=col, lw=1.8, solid_capstyle="round")
        if r["died_out"] is not None:
            ap.plot([r["died_out"]], [0], marker="x", color=INK, ms=6, mew=1.4, clip_on=False, zorder=4)
        if r["running"] is not None:
            ap.plot([xs[-1]], [p[xs[-1]]], marker="o", color=col, ms=4)
        ap.set_title(f"seed {seed}{' (original)' if seed == 2311 else ''}\n{ends(r)}", fontsize=8.5, color=INK, loc="left")
        sofar = " so far" if r["running"] is not None else ""
        af.set_title(f"person-days {pdays(r)}{sofar}\nmissed meals/10 pd {missed10(r):.2f}{sofar}", fontsize=7.5, color=MUTED, loc="left")
        style(ap, ptop, "people alive" if i == 0 else None, i == 0)
        style(af, ftop, "food held (nights' meals)" if i == 0 else None, i == 0)
    ap, af = axes[0][n], axes[1][n]
    for _, r in rs:
        ap.plot(range(LAST + 1), drawn(r, "alive"), color=pale(col), lw=1.1)
        af.plot(range(LAST + 1), drawn(r, "food"), color=pale(col), lw=1.1)
    mp, mf, k = mean_series([r for _, r in rs])
    ap.plot(range(len(mp)), mp, color=col, lw=2.6, solid_capstyle="round")
    af.plot(range(LAST + 1), mf, color=col, lw=2.6, solid_capstyle="round")
    going = n - k
    ap.set_title(f"all {n} runs (pale)\nmean of the {k} finished, bold", fontsize=8.5, color=INK, loc="left")
    af.set_title("mean over the runs still going\n(drawn while at least half are)", fontsize=7.5, color=MUTED, loc="left")
    style(ap, ptop, left=False)
    style(af, ftop, left=False)
    for ax in axes[1]:
        ax.set_xlabel("day", fontsize=8, color=INK)
    world = WORLD[pre][2]
    fig.suptitle(f"{world}: all {model}, {n} runs, days 0 to {LAST}" + (f" ({going} still running)" if going else ""),
                 x=0.01, ha="left", fontsize=11.5, color=INK)
    fig.text(0.01, 0.01, "Ticks: births. x: the day the last person died. Seeds vary frailty, weather, blight, wild food, births, work "
             "and road chances and act order; the map, founders, lore and stores are the same in every run.", fontsize=7, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    out = os.path.join(HERE, f"repeats_multiples_{'' if pre == 'm5' else 'fallowmere_'}{KEY[model]}.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(out)


def overlay(D, pre, a, b):
    fig, (ap, af) = plt.subplots(1, 2, figsize=(14, 5.4))
    handles = []
    same = a.split()[0] == b.split()[0]
    for model, dash in ((a, None), (b, (0, (4, 2.5)) if same else None)):
        col = SC.COL[model]
        rs = [r for r in D[f"{pre}|{model}"].values()]
        ls = dict(ls=dash) if dash else {}
        for r in rs:
            ap.plot(range(LAST + 1), drawn(r, "alive"), color=pale(col), lw=1, alpha=0.9, **ls)
            af.plot(range(LAST + 1), drawn(r, "food"), color=pale(col), lw=1, alpha=0.9, **ls)
        mp, mf, k = mean_series(rs)
        ap.plot(range(len(mp)), mp, color=col, lw=2.8, solid_capstyle="round", zorder=5, **ls)
        af.plot(range(LAST + 1), mf, color=col, lw=2.8, solid_capstyle="round", zorder=5, **ls)
        going = len(rs) - k
        handles.append(Line2D([], [], color=col, lw=2.8, label=f"{model}: mean of {k} runs" + (f" ({going} more still running)" if going else ""), **ls))
        handles.append(Line2D([], [], color=pale(col), lw=1.2, label=f"{model}: each run", **ls))
    for ax, yl in ((ap, "people alive"), (af, "food held (nights' meals, all stores and hands)")):
        style(ax, None, yl)
        ax.set_ylim(bottom=0)
        ax.set_xlabel("day", fontsize=8, color=INK)
    ap.set_title("People alive (mean: expected people alive; a died-out run counts 0)", loc="left", fontsize=10, color=INK)
    af.set_title("Food held (mean over the runs still going, while at least half are)", loc="left", fontsize=10, color=INK)
    fig.legend(handles=handles, loc="upper center", ncol=2, frameon=False, fontsize=8.5, bbox_to_anchor=(0.5, 0.93))
    fig.suptitle(f"{WORLD[pre][2]}: {a} against {b}, every run, days 0 to {LAST}", x=0.01, ha="left", fontsize=11.5, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.84))
    out = os.path.join(HERE, f"repeats_overlay_{KEY[a]}_{KEY[b]}.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(out)


def spread(D):
    rows = []                                   # (pre, model, [(seed, pdays, missed10)], running count)
    for pre in ("m1b", "m5"):
        for key in [k for k in D if k.startswith(pre + "|")]:
            m = key.split("|")[1]
            rs = D[key]
            done = [(int(s), pdays(r), missed10(r)) for s, r in rs.items() if r["running"] is None]
            rows.append((pre, m, sorted(done), sum(1 for r in rs.values() if r["running"] is not None)))
    fig, axes = plt.subplots(2, 2, figsize=(13, 8.4), gridspec_kw=dict(height_ratios=[5, 7], hspace=0.75, wspace=0.08))
    for wi, pre in enumerate(("m1b", "m5")):
        rr = [r for r in rows if r[0] == pre]
        rr.sort(key=lambda r: -sum(x[1] for x in r[2]) / len(r[2]))
        ceil = CEIL[WORLD[pre][1]]["pdays"]["median"][SC.H]
        for ci in (0, 1):
            ax = axes[wi][ci]
            for yi, (_, m, done, going) in enumerate(rr):
                y = len(rr) - 1 - yi
                many = len(done) > 1
                col = SC.COL[m] if many else GREY
                for seed, pd_, mm in done:
                    x = pd_ if ci == 0 else mm
                    ax.plot([x], [y], marker="o" if many else "D", color=col, ms=6 if many else 6.5, mec="white", mew=0.8, zorder=3)
                    if seed == 2311 and many:
                        ax.plot([x], [y], marker="o", mfc="none", mec=col, ms=13, mew=1.6, zorder=3)
                if ci == 0 and many:
                    lo, hi = min(d[1] for d in done), max(d[1] for d in done)
                    ax.plot([lo, hi], [y, y], color=pale(col, 0.5), lw=2.2, zorder=1, solid_capstyle="round")
            ax.set_yticks(range(len(rr)))
            labels = []
            for _, m, done, going in reversed(rr):
                n = len(done)
                lab = f"{m} ({n} runs" + (f", 1 more running" if going == 1 else f", {going} more running" if going else "") + ")" if n > 1 else f"{m} (1 run)"
                labels.append(lab)
            ax.set_yticklabels(labels if ci == 0 else [""] * len(rr), fontsize=8.5, color=INK)
            ax.tick_params(axis="y", length=0)
            ax.tick_params(axis="x", labelsize=8, colors="#555")
            ax.grid(axis="x", color=GRID, lw=0.8)
            ax.set_axisbelow(True)
            for s in ("top", "right", "left"):
                ax.spines[s].set_visible(False)
            ax.spines["bottom"].set_color("#bbb")
            ax.set_ylim(-0.6, len(rr) - 0.4)
            if ci == 0:
                ax.set_xlim(0, ax.get_xlim()[1] * 1.04)
                sec = ax.secondary_xaxis("top", functions=(lambda v, c=ceil: 100 * v / c, lambda v, c=ceil: v * c / 100))
                sec.tick_params(labelsize=7.5, colors=MUTED)
                sec.set_xlabel("share of the world's ceiling (%)", fontsize=8, color=MUTED)
                sec.spines["top"].set_color("#ddd")
                ax.set_title(f"{WORLD[pre][0]}: person-days lived, days 0 to {LAST}", loc="left", fontsize=10, color=INK, pad=30)
            else:
                ax.set_xlim(left=0)
                ax.set_title("missed meals per 10 person-days", loc="left", fontsize=10, color=INK, pad=30)
    fig.suptitle("Every run of every model, the original seed (2311) ringed; a model with one run so far in grey", x=0.01, ha="left",
                 fontsize=11.5, color=INK)
    fig.text(0.01, 0.012, "Bars: the range of a model's runs. Seeds vary frailty, weather, blight, wild food, births, work and road "
             "chances and act order; the map, founders, lore and stores are the same in every run. Runs still going are left out.",
             fontsize=7, color=MUTED)
    fig.subplots_adjust(left=0.17, right=0.98, top=0.82, bottom=0.07)
    out = os.path.join(HERE, "repeats_spread.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(out)
    for pre, m, done, going in rows:
        print(pre, m, [(s, p, round(100 * p / CEIL[WORLD[pre][1]]["pdays"]["median"][SC.H], 1)) for s, p, _ in done], "running", going)


if __name__ == "__main__":
    D = json.load(open(CACHE)) if "--cached" in sys.argv else gather()
    spread(D)
    for model in ("Opus 5.6", "Opus 5.5", "Sonnet 5.5", "Haiku 5.5"):
        multiples(D, "m5", model)
    multiples(D, "m1b", "Haiku 5.5")
    overlay(D, "m5", "Opus 5.6", "Opus 5.5")
    overlay(D, "m5", "Opus 5.5", "Haiku 5.5")
