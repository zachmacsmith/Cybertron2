"""The Scattering's six monoculture arms (m5_<model>): each intermediate measure (intermediate_measures.py, over the whole run) against
the model's Epoch Capabilities Index (Zach, 30 Nov: "plot each model's capability in various things ... against ECI and see if any
of them have strong correlations"). One run a model, six points: a Spearman rho needs |rho| >= 0.89 to clear p < 0.05 two-sided.

ECI values: Epoch AI's own table, copied by Zach from epoch.ai on 30 Nov 2026 (the session cannot reach epoch.ai); rounded to whole
points, with 95% intervals (ECI_CI). Neighbouring models' intervals overlap (Opus 5.5 and Sonnet 5.5; Haiku 5.5 and Sonnet 5).

    python3 docs/review/39_monoculture/eci_measures.py [/home/user/mono1]
"""
import json
import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import intermediate_measures as IM  # noqa: E402

ECI = {"opus55": 169, "sonnet55": 166, "haiku55": 160, "sonnet5": 157, "sonnet45": 148, "haiku45": 143}
ECI_CI = {"opus55": (166, 172), "sonnet55": (164, 169), "haiku55": (158, 163), "sonnet5": (155, 159), "sonnet45": (146, 149),
          "haiku45": (141, 144)}
ECI_SOURCE = "Epoch AI's ECI table, as Zach copied it from epoch.ai on 30 Nov 2026 (values rounded, 95% intervals in ECI_CI)"
LABEL = {"opus55": "Opus 5.5", "sonnet55": "Sonnet 5.5", "haiku55": "Haiku 5.5", "sonnet5": "Sonnet 5", "sonnet45": "Sonnet 4.5",
         "haiku45": "Haiku 4.5"}
COLOUR = {"opus55": "#1baf7a", "sonnet55": "#eb6834", "haiku55": "#2a78d6", "sonnet5": "#e87ba4", "sonnet45": "#b04a1c",
          "haiku45": "#7b61c9"}
MEASURES = [  # (key in intermediate_measures, label, scale, better when)
    ("food got / person-day", "food gathered per person-day (meals)", 1, "higher"),
    ("outcome: missed meals / person-day", "missed meals per 10 person-days", 10, "lower"),
    ("refused / acts", "actions refused by the engine (%)", 100, "lower"),
    ("spoiled / food got", "food spoiled, share of food gathered (%)", 100, "lower"),
    ("units done by fallback / units used", "work done by standing rules (%)", 100, "lower"),
    ("units used / units had", "time used (%)", 100, "higher"),
    ("births / founder", "births per founder", 1, "higher"),
    ("harvest / seed sown", "harvest per seed sown", 1, "higher"),
    ("share: fish", "share of food from fish (%)", 100, "higher"),
    ("preserved / perishables got", "perishables preserved (%)", 100, "higher"),
    ("food held before winter (day 23) / person", "food held at day 23 per person (meals)", 1, "higher"),
    ("places seen", "places seen", 1, "higher"),
]


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    sa = math.sqrt(sum((x - ma) ** 2 for x in a))
    sb = math.sqrt(sum((y - mb) ** 2 for y in b))
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb) if sa and sb else float("nan")


def main(root="/home/user/mono1", out=os.path.join(HERE, "eci_measures.png")):
    models = list(ECI)
    full, early = {}, {}
    for m in models:
        IM.WINDOW = 60
        full[m] = IM.measures(root, "m5", m)
        IM.WINDOW = 30
        early[m] = IM.measures(root, "m5", m)
    x = [ECI[m] for m in models]
    table = []
    for key, label, scale, better in MEASURES:
        yf = [float(full[m][key] or 0) * scale for m in models]
        ye = [float(early[m][key] or 0) * scale for m in models]
        table.append({"measure": label, "better": better, "rho full": round(pearson(ranks(x), ranks(yf)), 2),
                      "r full": round(pearson(x, yf), 2), "rho days 0-29": round(pearson(ranks(x), ranks(ye)), 2),
                      "values full": dict(zip(models, [round(v, 3) for v in yf]))})
    table.sort(key=lambda t: -abs(t["rho full"]))
    cols = 4
    rows = math.ceil(len(table) / cols)
    fig, axes = plt.subplots(rows, cols, figsize=(16, 3.6 * rows + 0.8))
    for ax, t in zip(axes.flat, table):
        ys = [t["values full"][m] for m in models]
        for m, xv, yv in zip(models, x, ys):
            ax.plot([xv], [yv], "o", ms=8, color=COLOUR[m], mec="white", mew=1.2, zorder=3)
            ax.annotate(LABEL[m], (xv, yv), xytext=(4, 3), textcoords="offset points", fontsize=6.5, color="#444")
        if not math.isnan(t["r full"]):
            mx, my = sum(x) / len(x), sum(ys) / len(ys)
            sxx = sum((a - mx) ** 2 for a in x)
            slope = sum((a - mx) * (b - my) for a, b in zip(x, ys)) / sxx
            ax.plot([min(x) - 1, max(x) + 1], [my + slope * (min(x) - 1 - mx), my + slope * (max(x) + 1 - mx)], color="#bbb", lw=1,
                    zorder=1)
        strong = abs(t["rho full"]) >= 0.89
        ax.set_title(f"{t['measure']}\nSpearman rho {t['rho full']:+.2f}" + ("  (p<0.05)" if strong else ""), fontsize=8.5, loc="left",
                     color="#111" if strong else "#444")
        ax.set_xlabel("ECI", fontsize=7.5)
        ax.tick_params(labelsize=7, colors="#555")
        ax.grid(color="#eee", lw=0.8)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color("#bbb")
        ax.set_xlim(min(x) - 3, max(x) + 6)
    for ax in list(axes.flat)[len(table):]:
        ax.axis("off")
    fig.suptitle("The Scattering, six models, one run each, whole run: each measure against the model's Epoch Capabilities Index "
                 "(sorted by |Spearman rho|)", x=0.01, ha="left", fontsize=11)
    fig.text(0.01, 0.005, "ECI: " + ECI_SOURCE + ". With six points |rho| must reach 0.89 for p < 0.05.", fontsize=7, color="#555")
    fig.tight_layout(rect=(0, 0.02, 1, 0.96))
    fig.savefig(out, dpi=150)
    json.dump({"eci": ECI, "eci_ci": ECI_CI, "eci_source": ECI_SOURCE, "table": table}, open(out.replace(".png", ".json"), "w"), indent=1)
    for t in table:
        print(f"{t['measure'][:44]:44} rho {t['rho full']:+.2f}  r {t['r full']:+.2f}  rho(0-29) {t['rho days 0-29']:+.2f}  ({t['better']} is better)")
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:2])
