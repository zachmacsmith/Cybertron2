"""The Scattering alone, every model that has run there (Zach, 24 Dec: "Everyone has run on scattering. What if you make a version
of the chart just for the scattering?"): person-days lived to day 98 as a share of the demographic ceiling's median for the same 16
founders (ceiling.json), the style of pooled_bar_ceiling.png. Seed 2311 throughout.

Sources: the 5.5 and 5.6 models from ext100.json; Sonnet 5 from ext_sonnet5.json (carried on from day 49, died out day 74, O-246);
Sonnet 4.5 and Haiku 4.5 from the overnight demography.json (alive at dawn, shifted one day to match: person-days = dawn 1 onward).
Sonnet 4.5 stopped at day 49 with 2 alive and cannot be carried on (retired): its bar is what it lived, the hatched part what it
would add if both lived to day 98 with no children (a presentation choice, named on the chart).

    python3 docs/review/39_monoculture/scattering_ceiling.py      (writes scattering_ceiling.png)
"""
import ast
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.path import Path  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
H = 99      # shown 1-indexed on the charts (Zach, 24 Dec: "just say day 100 on chart? Same thing if 1 indexed"): the last day the runs played (days 0 to 99); night 99 from ext100_day99.json (no dawn 100 to read it from)
COL = {"Opus 5.6": "#0d6e4c", "Sonnet 5.6": "#8a2f0c", "Opus 5.5": "#1baf7a", "Sonnet 5.5": "#eb6834", "Haiku 5.5": "#3a6fb0",
       "Sonnet 5": "#e87ba4", "Sonnet 4.5": "#d9a441", "Haiku 4.5": "#7b61c9", "Opus 5": "#7a9a3a"}


def runs(prefix="m5"):
    """[(model, person-days to day H, how it ended, extra person-days if the stopped run's people all lived on)]"""
    E = json.load(open(os.path.join(HERE, "ext100.json")))
    X99 = json.load(open(os.path.join(HERE, "ext100_day99.json")))
    out = []
    for key, m in (("opus56", "Opus 5.6"), ("sonnet56", "Sonnet 5.6"), ("opus55", "Opus 5.5"), ("sonnet55", "Sonnet 5.5"),
                   ("haiku55", "Haiku 5.5")):
        e = E[f"{prefix}_{key}"]
        d99 = X99.get(f"{prefix}_{key}", {}).get("alive99", 0) if "died_out" not in e else 0
        out.append((m, sum(e["alive"]) + d99, ("died", e["died_out"]) if "died_out" in e else ("alive", d99), 0))
    if prefix != "m5":                      # the older models ran only the Scattering at this version (Fallowmere: 9 days, older map)
        return out
    s5 = json.load(open(os.path.join(HERE, "ext_sonnet5.json")))
    out.append(("Sonnet 5", sum(s5["alive"]), ("died", s5["died_out"]), 0))
    D = json.load(open(os.path.join(HERE, "..", "40_bicultural", "overnight_14dec", "demography.json")))
    for x in D["runs"]:
        if x["folder"] in ("m5_sonnet45", "m5_haiku45"):
            a = ast.literal_eval(x["alive_series"]) if isinstance(x["alive_series"], str) else x["alive_series"]
            a = a["the Scattering"]
            pd_ = sum(a[1:])
            if x["folder"] == "m5_haiku45":
                out.append(("Haiku 4.5", pd_, ("died", len(a) - 1), 0))
            else:
                out.append(("Sonnet 4.5", pd_, ("stopped", a[-1], len(a) - 1), a[-1] * (H - (len(a) - 1) + 1)))
    return out


GREEN, GREY = "#2e8b57", "#8a8a8a"
PERSON = Path.make_compound_path(Path.circle((0, 0.62), 0.26),
                                 Path([(-0.42, -0.62), (-0.42, 0.06), (-0.2, 0.28), (0.2, 0.28), (0.42, 0.06), (0.42, -0.62),
                                       (-0.42, -0.62)], [1, 2, 2, 2, 2, 2, 79]))
GRAVE = Path([(-0.42, -0.62), (-0.42, 0.2), (-0.3, 0.5), (0, 0.62), (0.3, 0.5), (0.42, 0.2), (0.42, -0.62), (-0.42, -0.62)],
             [1, 2, 2, 2, 2, 2, 2, 79])


def wealdmarch(end=99):
    """Both peoples together: each model's Ashfolk and Reedfolk heads come from two runs (10 to 13, heads swapped), Haiku 5.5 from
    the all-Haiku run 6 (mono_bi_2x2.series()). Person-days over both peoples' ceilings; alive summed over both."""
    import mono_bi_2x2 as MB
    S, CJ = MB.series(), json.load(open(os.path.join(HERE, "ceiling.json")))
    C = sum(CJ[p]["pdays"]["median"][end] for p in ("Ashfolk", "Reedfolk"))
    rows, notes = [], []
    for m in ("Opus 5.6", "Sonnet 5.6", "Opus 5.5", "Sonnet 5.5", "Haiku 5.5"):
        pd_ = sum(S[p][m][end][1] for p in ("Ashfolk", "Reedfolk"))
        alive = sum(int(S[p][m][end][0]) for p in ("Ashfolk", "Reedfolk"))
        for p in ("Ashfolk", "Reedfolk"):
            gone = [d for d in sorted(S[p][m]) if S[p][m][d][0] == 0]
            if gone and alive:
                notes.append(f"{m}'s {p} died out on day {gone[0] + 1}.")
        rows.append((m, pd_, ("alive", alive) if alive else ("died", max(min(d for d in S[p][m] if S[p][m][d][0] == 0)
                                                                          for p in ("Ashfolk", "Reedfolk"))), 0))
    return rows, C, notes


def main(world="the Scattering", prefix="m5", out="scattering_ceiling.png", rows=None, C=None, last=H, notes=(), sub=""):
    if rows is None:
        C = json.load(open(os.path.join(HERE, "ceiling.json")))[world]["pdays"]["median"][H]
        rows = runs(prefix)
    rows = sorted(rows, key=lambda r: -r[1])
    fig, (ax, col) = plt.subplots(1, 2, figsize=(10, 2.55 + 0.55 * len(rows)), sharey=True, gridspec_kw={"width_ratios": [8, 1.35], "wspace": 0.02})
    for i, (m, pd_, how, extra) in enumerate(rows):
        y = -i
        v = 100 * pd_ / C
        ax.barh(y, v, height=0.6, color=COL[m], zorder=2)
        end = v
        if extra:
            ax.barh(y, 100 * extra / C, left=v, height=0.6, color="white", edgecolor=COL[m], hatch="///", lw=0.8, zorder=2)
            end = v + 100 * extra / C
        ax.text(end + 0.25, y, f"{v:.0f}\u2013{end:.0f}%\u2020" if extra else f"{v:.0f}%", va="center", ha="left", fontsize=14, color=INK)
        alive = how[0] in ("alive", "stopped")
        col.plot(0.2, y, marker=PERSON if alive else GRAVE, ms=21 if alive else 17, color=GREEN if alive else GREY, mew=0, zorder=3)
        col.text(0.35, y, str(how[1] + (1 if how[0] == "died" else 0)) + ("\u2020" if how[0] == "stopped" else ""), va="center", ha="left", fontsize=14,
                 color=GREEN if alive else GREY, fontweight="bold" if alive else "normal")
        print(f"{m}: {pd_} person-days, {v:.1f}% of the ceiling ({C:.0f}); {how}")
    ax.set_yticks([-i for i in range(len(rows))], [r[0] for r in rows], fontsize=13.5)
    ax.set_ylim(-len(rows) + 0.5, 1.2)
    top = max(100 * (r[1] + r[3]) / C for r in rows)
    ax.set_xlim(0, top * 1.1)
    step = 5 if top < 30 else 10
    ax.set_xticks(range(0, int(top * 1.1) + 1, step), [f"{t}%" for t in range(0, int(top * 1.1) + 1, step)])
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=12)
    ax.tick_params(axis="y", colors=INK, length=0)
    col.set_xlim(0, 1)
    col.axis("off")
    for k, (mk, ms, c, lab) in enumerate(((PERSON, 14, GREEN, f"alive at day {last + 1}"), (GRAVE, 12, GREY, "day it died out"))):
        yy = 0.68 + 0.34 * (1 - k)
        col.plot(0.2, yy, marker=mk, ms=ms, color=c, mew=0, clip_on=False)
        col.text(0.35, yy, lab, va="center", ha="left", fontsize=10, color=c, clip_on=False)
    ax.set_title(world[0].upper() + world[1:] + ": cumulative person-days lived after 100 days\nas percentage of maximum possible unconstrained\npopulation growth "
                 f"({sub or 'one run each'})", loc="left", fontsize=16, fontweight="bold", color=INK, pad=14)
    foot = list(notes)
    if any(r[3] for r in rows):
        foot.append("\u2020 Sonnet 4.5 was stopped at day 50 with 2 alive (Anthropic retired the model before runs were extended to "
                    "100 days);\nhatched indicates extrapolation if both survived to day 100.")
    if foot:
        fig.text(0.01, 0.015, "\n".join(foot), fontsize=9.5, color=MUTED)
    h = fig.get_figheight()
    fig.subplots_adjust(left=0.12, right=0.97, top=1 - 1.3 / h, bottom=(0.5 + 0.22 * sum(f.count("\n") + 1 for f in foot)) / h)
    fig.savefig(os.path.join(HERE, out), dpi=200)


if __name__ == "__main__":
    main()
    w_rows, w_c, w_notes = wealdmarch()
    main("Wealdmarch", out="wealdmarch_ceiling.png", rows=w_rows, C=w_c, last=99, sub="household heads only",
         notes=["Only each household's head plays the model; everyone else is Haiku 5.5. Both peoples together: each model's "
                "Ashfolk and Reedfolk\nheads come from two runs with the heads swapped (runs 10 to 13); Haiku 5.5 is the all-Haiku run 6. "
                + " ".join(w_notes)])
    main("Fallowmere", "m1b", "fallowmere_ceiling.png")       # Fallowmere: only the 5.5 and 5.6 models ran this version
