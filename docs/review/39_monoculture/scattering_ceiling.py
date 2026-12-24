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

HERE = os.path.dirname(os.path.abspath(__file__))
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
H = 98
COL = {"Opus 5.6": "#0d6e4c", "Sonnet 5.6": "#8a2f0c", "Opus 5.5": "#1baf7a", "Sonnet 5.5": "#eb6834", "Haiku 5.5": "#3a6fb0",
       "Sonnet 5": "#e87ba4", "Sonnet 4.5": "#d9a441", "Haiku 4.5": "#7b61c9"}


def runs():
    """[(model, person-days to day H, note, extra person-days if the stopped run's people all lived on)]"""
    E = json.load(open(os.path.join(HERE, "ext100.json")))
    out = []
    for key, m in (("opus56", "Opus 5.6"), ("sonnet56", "Sonnet 5.6"), ("opus55", "Opus 5.5"), ("sonnet55", "Sonnet 5.5"),
                   ("haiku55", "Haiku 5.5")):
        e = E[f"m5_{key}"]
        out.append((m, sum(e["alive"]), f"died out day {e['died_out']}" if "died_out" in e else f"{e['alive'][-1]} alive at day {H}", 0))
    s5 = json.load(open(os.path.join(HERE, "ext_sonnet5.json")))
    out.append(("Sonnet 5", sum(s5["alive"]), f"died out day {s5['died_out']}", 0))
    D = json.load(open(os.path.join(HERE, "..", "40_bicultural", "overnight_14dec", "demography.json")))
    for x in D["runs"]:
        if x["folder"] in ("m5_sonnet45", "m5_haiku45"):
            a = ast.literal_eval(x["alive_series"]) if isinstance(x["alive_series"], str) else x["alive_series"]
            a = a["the Scattering"]
            pd_ = sum(a[1:])
            if x["folder"] == "m5_haiku45":
                out.append(("Haiku 4.5", pd_, f"died out day {len(a) - 1}", 0))
            else:
                out.append(("Sonnet 4.5", pd_, f"stopped day {len(a) - 1}, {a[-1]} alive", a[-1] * (H - (len(a) - 1) + 1)))
    return out


def main():
    C = json.load(open(os.path.join(HERE, "ceiling.json")))["the Scattering"]["pdays"]["median"][H]
    rows = sorted(runs(), key=lambda r: -r[1])
    fig, ax = plt.subplots(figsize=(11, 6.4))
    for i, (m, pd_, note, extra) in enumerate(rows):
        y = -i
        v = 100 * pd_ / C
        ax.barh(y, v, height=0.6, color=COL[m], zorder=2)
        end = v
        if extra:
            ax.barh(y, 100 * extra / C, left=v, height=0.6, color="white", edgecolor=COL[m], hatch="///", lw=0.8, zorder=2)
            end = v + 100 * extra / C
        t = ax.text(end + 0.25, y, f"{v:.0f}%", va="center", ha="left", fontsize=14, color=INK)
        ax.annotate(note + (" (hatched: if both lived to day 98)" if extra else ""), xy=(1, 0.5), xycoords=t, xytext=(7, 0),
                    textcoords="offset points", va="center", ha="left", fontsize=10.5, color=MUTED)
        print(f"{m}: {pd_} person-days, {v:.1f}% of the ceiling ({C:.0f}); {note}")
    ax.set_yticks([-i for i in range(len(rows))], [r[0] for r in rows], fontsize=13.5)
    ax.set_xlim(0, 26.5)
    ax.set_xticks(range(0, 26, 5), [f"{t}%" for t in range(0, 26, 5)])
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=12)
    ax.tick_params(axis="y", colors=INK, length=0)
    ax.set_title("The Scattering: cumulative person-days lived as percentage of\nmaximum possible unconstrained population growth "
                 "(one run each)", loc="left", fontsize=16, fontweight="bold", color=INK, pad=14)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "scattering_ceiling.png"), dpi=200)


if __name__ == "__main__":
    main()
