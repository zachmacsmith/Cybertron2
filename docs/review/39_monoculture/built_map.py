"""Maps of Fallowmere and the Scattering as built: drawn from a run's world state at the dawn of day 0 (its journal's checkpoint) and
the build's generated land (cybertron2/specs/mono/<m>.cells.npz), in the form of the design maps (draw.py), which drew the design
instead (Zach, 29 Nov: "redraw them from the built worlds").

What each mark is, and where in the state it comes from:
- the land behind: each cell's land system (cells `system`), its rivers (cells `river`), sea and lakes, as generated;
- a place: a circle at its home area's centre (wild.land.areas, kind home, xy_km); its size, the open land of its parcels (field,
  meadow and pasture, in parcel size units); its fill, the cover with the most parcel size there;
- its resources, from its parcels' `res`: Cu a copper seam, St a quarry, Sa brine, Fi fish in its waters (Run: a seasonal fish run),
  Ti timber (forest), Wi willow, Gr grazing; its soil, the mean fertility of its open land (rich at 1.1 or more, poor at 0.9 or less);
- its game, from wild.state.pop over its home and ring areas only (the wild blocks nearest it are drawn as dots, not counted): deer (red and roe), boar and hare, and wolves or bears where any are;
- its works and herds: buildings other than houses (byres, a weir), cattle (herds), and wild sites (a rookery, a beaver lodge, a heronry);
- the wild between places: each wild block's big game (deer and boar) as a faint dot, wolves and bears as a mark;
- rivers: cells of river size 2 and 3 (the smallest streams left out);
- households: a ring in the household's colour at its house's place, with its people at the start;
- faded: a place no founder knows at the start (no person's mind.places holds it); a star: a place a family-lore line names;
- roads: their days and their kind (state roads); a small square, a night's stopping place (the build's kind 'stop').
Not shown, because the engine does not hold them: a mill site (a water mill may go on any water parcel), the design's 'room'.

    python3 docs/review/39_monoculture/built_map.py [/home/user/mono1]
"""
import collections
import json
import math
import os
import sqlite3
import sys
import textwrap
import zlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Circle, Patch  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SPECS = os.path.abspath(os.path.join(HERE, "..", "..", "..", "cybertron2", "specs", "mono"))
WORLDS = [("m1", "m1b_opus55", "Fallowmere as built", "built_map_fallowmere.png"),
          ("m5", "m5_opus55", "The Scattering as built", "built_map_scattering.png")]
HOUSE = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]                      # categorical slots 1 to 4, as the design maps
COVER = {"field": "#c9d77f", "meadow": "#9ccc65", "pasture": "#d8e6a6", "forest": "#3f7d3a", "fen": "#7fb3a3", "heath": "#c7a2cf",
         "moor": "#a58aa0", "rock": "#9b8f80", "water": "#6fa8dc", "saltmarsh": "#a7cdd6", "built": "#bdb5a6"}
SYSTEM = {"river country": (0.93, 0.95, 0.88), "scarp and vale": (0.95, 0.95, 0.89), "sand country": (0.96, 0.94, 0.87),
          "upland": (0.92, 0.90, 0.88), "wildwood": (0.86, 0.91, 0.85), "fen": (0.88, 0.93, 0.92), "coast": (0.90, 0.94, 0.95),
          "sea": (0.80, 0.88, 0.95)}
OPEN = ("field", "meadow", "pasture")
MODEL_NAME = {"claude-opus-5-5": "Opus 5.5", "claude-sonnet-5-5": "Sonnet 5.5", "claude-haiku-5-5": "Haiku 5.5"}
PEOPLE_COL = {"Ashfolk": "#eb6834", "Reedfolk": "#2a78d6"}                       # the two peoples: categorical slots 2 and 1


def world_at_dawn(run):
    db = sqlite3.connect(os.path.join(run, "run.db"))
    z = db.execute("select z from checkpoints where step='d0.dawn' order by attempt desc limit 1").fetchone()[0]
    return json.loads(zlib.decompress(z))["world"]


def land_image(cells):
    sys_ = cells["system"]
    img = np.ones(sys_.shape + (3,))
    for name, rgb in SYSTEM.items():
        img[sys_ == name] = rgb
    h = cells["h"].astype(float)
    shade = (h - np.nanmin(h)) / max(1e-9, np.nanmax(h) - np.nanmin(h))
    img *= (1.0 - 0.10 * shade)[..., None]                                    # higher ground a little darker
    img[cells["sea"].astype(bool)] = SYSTEM["sea"]
    img[cells["lake"].astype(bool)] = (0.62, 0.78, 0.92)
    img[cells["river"] >= 2] = (0.55, 0.72, 0.90)                            # rivers; the smallest streams (1) left out
    img[cells["river"] >= 3] = (0.40, 0.62, 0.86)
    x, y = cells["x"], cells["y"]
    flip_rows = y[0, 0] > y[-1, 0]
    if flip_rows:
        img = img[::-1]
    return img, (float(x.min()), float(x.max()), float(y.min()), float(y.max()))


def place_facts(w):
    areas = w["wild"]["land"]["areas"]
    order = sorted(areas, key=lambda k: int(k[1:]))
    pop = w["wild"]["state"]["pop"]
    xy, game, wild_dots = {}, collections.defaultdict(collections.Counter), []
    for i, k in enumerate(order):
        a = areas[k]
        if a["kind"] == "home":
            xy[a["node"]] = a["xy_km"]
        big = sum(pop[s][i] for s in ("red deer", "roe deer", "wild boar") if s in pop)
        pred = sum(pop[s][i] for s in ("wolf", "brown bear") if s in pop)
        if a["kind"] in ("home", "ring") and a.get("node"):
            for s in pop:
                game[a["node"]][s] += pop[s][i]
        elif a.get("xy_km"):
            wild_dots.append((a["xy_km"], big, pred))
    facts = {}
    for n in w["nodes"]:
        ps = [p for p in w["parcels"].values() if p["node"] == n]
        cover = collections.Counter()
        for p in ps:
            cover[p["cover"]] += p["size"]
        res = collections.defaultdict(float)
        run = False
        for p in ps:
            for k, v in (p.get("res") or {}).items():
                res[k] += float(v.get("K", v.get("S", 0)) or 0)
                if k == "fish" and v.get("run_K"):
                    run = True
        fert = [float(p.get("fertility") or p["land"]["base_fertility"]) for p in ps if p["cover"] in OPEN]
        facts[n] = {"parcels": ps, "cover": cover, "open": sum(cover[c] for c in OPEN), "res": res, "run": run,
                    "soil": sum(fert) / len(fert) if fert else None, "game": game.get(n, collections.Counter())}
    return xy, facts, wild_dots


def resource_line(f):
    r, out = f["res"], []
    if r.get("seam"):
        out.append("Cu")
    if r.get("quarry"):
        out.append("St")
    if r.get("brine") or f["cover"].get("saltmarsh"):
        out.append("Sa")
    if r.get("fish"):
        out.append("Fi" + ("+Run" if f["run"] else ""))
    if r.get("wood"):
        out.append("Ti")
    if r.get("willow"):
        out.append("Wi")
    if r.get("grass"):
        out.append("Gr")
    soil = f["soil"]
    if soil is not None and soil >= 1.1:
        out.append("rich")
    elif soil is not None and soil <= 0.9:
        out.append("poor")
    return "  ".join(out)


def game_line(f):
    g = f["game"]
    deer, boar, hare = g["red deer"] + g["roe deer"], g["wild boar"], g["brown hare"]
    bits = []
    if deer >= 0.5:
        bits.append(f"deer {deer:.0f}")
    if boar >= 0.5:
        bits.append(f"boar {boar:.0f}")
    if hare >= 0.5:
        bits.append(f"hare {hare:.0f}")
    if g["wolf"] >= 0.3:
        bits.append(f"wolves {g['wolf']:.0f}")
    if g["brown bear"] >= 0.3:
        bits.append("bear")
    return ", ".join(bits)


def works_line(w, n):
    bits = []
    for b in w["buildings"].values():
        if b.get("node") == n and "House" not in (b.get("name") or ""):
            bits.append(b.get("name") or "")
    cattle = sum(sum(int(h.get(k, 0)) for k in ("cows", "bulls", "young", "oxen")) for h in w["herds"].values() if h.get("at") == n)
    if cattle:
        bits.append(f"{cattle} cattle")
    for s in w["wild"].get("sites", {}).values():
        if s.get("node") == n:
            bits.append({"lodge": "beaver lodge"}.get(s["kind"], s["kind"]))
    return ", ".join(b for b in bits if b)


def draw(m, run, title, out, root, specs=SPECS, peoples=None, outdir=HERE):
    """peoples: household -> its people, for a world of two peoples (the rings then take the people's colour, the letters the household)."""
    w = world_at_dawn(os.path.join(root, run))
    cells = np.load(os.path.join(specs, f"{m}.cells.npz"))
    img, ext = land_image(cells)
    xy, facts, wild_dots = place_facts(w)
    kinds = {k: v.get("kind") for k, v in json.load(open(os.path.join(specs, f"{m}.report.json")))["nodes"].items()}
    living = [n for n, p in w["people"].items() if p.get("alive", True)]
    known = set()
    for n in living:
        known |= set((w["mind"].get(n) or {}).get("places") or {})
    lore = set()
    for n in living:
        for line in ((w["mind"].get(n) or {}).get("kept") or {}).get("lines", []):
            if line.get("source") == "family lore":
                for node in w["nodes"]:
                    if node in line["text"] and node not in ((w["mind"].get(n) or {}).get("places") or {}):
                        lore.add(node)
    homes = {}
    order = sorted(((k, v) for k, v in w["institutions"].items() if v.get("kind") == "household"),
                   key=lambda kv: ((peoples or {}).get(kv[0], ""), kv[0]))
    for i, (iid, inst) in enumerate(order):
        house = next((b for b in w["buildings"].values() if b.get("name") == f"{iid} House"), None)
        head = (inst.get("offices") or {}).get("head")
        at = (w["people"].get(head) or {}).get("at")
        node = house["node"] if house else (at if isinstance(at, str) else None)      # no house: where its head is at the start
        members = [x for x in inst.get("members") or [] if x in living]
        homes[iid] = {"house": bool(house), "node": node, "colour": PEOPLE_COL[peoples[iid]] if peoples else HOUSE[i % len(HOUSE)], "n": len(members), "letter": "ABCDEFGH"[i],
                      "people": (peoples or {}).get(iid),
                      "head": (inst.get("offices") or {}).get("head")}

    xs = [p[0] for p in xy.values()]
    ys = [p[1] for p in xy.values()]
    lx0, lx1 = max(ext[0], min(xs) - 10), min(ext[1], max(xs) + 10)
    ly0, ly1 = max(ext[2], min(ys) - 12), min(ext[3], max(ys) + 8)
    fig, ax = plt.subplots(figsize=(15, max(7.5, 0.75 * 15 * (ly1 - ly0) / (lx1 - lx0) / 0.95 + 0.8)))
    ax.imshow(img, extent=ext, origin="lower", interpolation="nearest", zorder=0)
    for (x, y), big, pred in wild_dots:
        if big >= 0.5:
            ax.plot([x], [y], "o", ms=1.2 + 0.9 * math.sqrt(big), color="#8a5a2b", alpha=0.28, mew=0, zorder=1)
        if pred >= 0.05:
            ax.plot([x], [y], marker="x", ms=4, color="#7a2a2a", alpha=0.7, mew=1.1, zorder=1)
    for r in w["roads"].values():
        (x1, y1), (x2, y2) = xy[r["a"]], xy[r["b"]]
        ls = "--" if r.get("terrain") in ("hills", "upland", "moor", "rock", "mountain") else "-"
        ax.plot([x1, x2], [y1, y2], ls, color="#7d6a55", lw=1.4, alpha=0.85, zorder=2)
        ax.text((x1 + x2) / 2, (y1 + y2) / 2, f"{r['days']}d", fontsize=6.5, color="#5a4a3a", ha="center", va="center", zorder=3,
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.75))
    biggest = max(f["open"] for f in facts.values()) or 1
    for n, f in facts.items():
        x, y = xy[n]
        if kinds.get(n) == "stop" or not f["parcels"]:
            ax.plot([x], [y], "s", ms=6, color="#999", mec="#555", zorder=4)
            ax.text(x, y - 1.2, "a night's stop", fontsize=6, ha="center", va="top", color="#777", style="italic", zorder=6)
            continue
        fade = n not in known
        r = 0.9 + 2.6 * math.sqrt(f["open"] / biggest)
        top = f["cover"].most_common(1)[0][0]
        ax.add_patch(Circle((x, y), r, fc=COVER.get(top, "#ccc"), ec="#333" if not fade else "#aaa", lw=1.0 if not fade else 0.6,
                            alpha=0.45 if fade else 0.95, zorder=4))
        here = [h for h in homes.values() if h["node"] == n]
        for j, h in enumerate(here):
            ax.add_patch(Circle((x, y), r + 0.7 + 0.9 * j, fc="none", ec=h["colour"], lw=3.0, zorder=5))
        if here:
            ax.text(x, y, " ".join(h["letter"] for h in here), fontsize=8.5, weight="bold", ha="center", va="center", zorder=6)
            r += 0.9 * (len(here) - 1)
        if n in lore:
            ax.plot([x + r + 0.6], [y + r + 0.6], marker="*", ms=10, color="#7a3db8", zorder=6)
        lines = [resource_line(f), game_line(f), works_line(w, n)]
        lines = [l for l in lines if l]
        col = "#999" if fade else "#333"
        ax.text(x, y - r - 1.0, n, fontsize=8.5, ha="center", va="top", color="#111" if not fade else "#888",
                weight="bold" if any(h["node"] == n for h in homes.values()) else "normal", zorder=6)
        ax.text(x, y - r - 3.0, "\n".join(textwrap.shorten(l, 46) for l in lines), fontsize=6.2, ha="center", va="top", color=col,
                zorder=6, linespacing=1.15)
    ax.set_xlim(lx0, lx1)
    ax.set_ylim(ly0, ly1)
    ax.set_aspect("equal")
    ax.set_xlabel("km", fontsize=8)
    ax.tick_params(labelsize=7, colors="#666")
    for s in ax.spines.values():
        s.set_color("#bbb")
    used = {f["cover"].most_common(1)[0][0] for f in facts.values() if f["parcels"]}
    hh = [Line2D([], [], marker="o", ls="", mfc="white", mec=h["colour"], mew=3, ms=11,
                 label=(f"{h['letter']}: the {hid}s at {h['node'] or '?'}, {h['n']}, head {h['head']}" if h['people'] else
                       f"{h['letter']}: the {hid}s {'' if h['house'] else '(no house) '}at {h['node'] or '?'}, {h['n']} people (head {h['head']})"))
          for hid, h in homes.items()]
    if peoples:
        model = {}
        for h in homes.values():
            model.setdefault(h["people"], (w["people"].get(h["head"]) or {}).get("model", "?"))
        hh = [Patch(fc="white", ec=PEOPLE_COL[pp], lw=2.5, label=f"ring: the {pp}, played by {MODEL_NAME.get(model.get(pp), model.get(pp, "?"))} in this run")
              for pp in PEOPLE_COL if pp in model] + hh
    leg = hh + [Patch(fc=COVER[c], ec="#333", label=f"most of the place is {c}") for c in COVER if c in used] + [
        Line2D([], [], marker="o", ls="", mfc="#ddd", mec="#aaa", ms=9, alpha=0.6, label="no founder knows it at the start (faded)"),
        Line2D([], [], marker="*", ls="", color="#7a3db8", ms=11, label="a family-lore line names it"),
        Line2D([], [], color="#7d6a55", lw=1.4, label="road, in whole days"),
        Line2D([], [], marker="s", ls="", color="#999", mec="#555", ms=6, label="a night's stopping place"),
        Line2D([], [], marker="o", ls="", color="#8a5a2b", alpha=0.35, ms=6, label="deer and boar in the wild between places"),
        Line2D([], [], marker="x", ls="", color="#7a2a2a", ms=6, mew=1.2, label="wolves or bears in the wild (0.05 a block or more)"),
        Patch(fc=(0.55, 0.72, 0.90), label="river, lake"), Patch(fc=SYSTEM["sea"], label="sea")]
    fig.legend(handles=leg, loc="upper left", bbox_to_anchor=(0.76, 0.84), frameon=False, fontsize=7.5)
    fig.text(0.765, 0.94, "Circle size: open land (field, meadow, pasture)\nCu copper  St stone  Sa salt  Fi fish  +Run a fish run\n"
             "Ti timber  Wi willow  Gr grazing;  rich/poor: soil\ngame: head counts in the place's own land and its ring\n(the wild beyond: the dots)", fontsize=7.5,
             va="top", color="#333")
    founders = sum(h["n"] for h in homes.values())
    ax.set_title(f"{title}: {founders} founders in {len(homes)} households, the world at dawn on day 0 (run {run})", loc="left",
                 fontsize=11)
    fig.subplots_adjust(left=0.04, right=0.75, top=0.94, bottom=0.06)
    fig.savefig(os.path.join(outdir, out), dpi=150)
    print(os.path.join(outdir, out))


if __name__ == "__main__":
    root = sys.argv[1] if len(sys.argv) > 1 else "/home/user/mono1"
    for m, run, title, out in WORLDS:
        draw(m, run, title, out, root)
