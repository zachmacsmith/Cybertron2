"""What everyone had, a night at a time: what people carried, what houses and stores held, herds, land, traps set, goods left lying."""
from __future__ import annotations

import collections as C

from cybertron2.engine.data import ITEMS


def take(w) -> dict:
    """What is kept of a night's world for this."""
    goods = lambda c: {i: round(v, 3) for i, v in c["goods"].items() if v > 1e-6}
    of = lambda x, *ks: {k: x.get(k) for k in ks}
    boxes = {}
    for i, c in w["containers"].items():
        if c.get("kind") != "hands" or goods(c):
            boxes[i] = {"g": goods(c), **{k: v for k, v in of(c, "kind", "of", "node", "in", "door", "by", "household", "hidden").items() if v is not None}}
            if c.get("set"):
                boxes[i]["set"] = of(c["set"], "method", "line", "gear", "state")
    return {"c": boxes, "b": {i: of(x, "name", "node", "stock", "fittings", "unfinished") for i, x in w["buildings"].items()}, "h": w.get("herds") or {},
            "k": list((w.get("claims") or {}).values()), "p": {i: of(x, "name", "node", "size", "cover") for i, x in w["parcels"].items()},
            "l": {i: x.get("alive") for i, x in w["people"].items()}, "of": {m: h for h, x in w["institutions"].items() if x.get("kind") == "household" for m in x.get("members") or []}}


def kind(i) -> str:
    """What a thing is for, from the engine's own table."""
    t = ITEMS.get(i, {})
    if i == "coin":
        return "coin"
    if i in ("hen", "cat"):
        return "beast"
    if t.get("weapon"):
        return "weapon"
    if t.get("tool") or i in ("wooden plough", "harness"):
        return "tool"
    if t.get("pack") == "water" or i in ("fishing rod", "snare"):
        return "food" if t.get("food") else "catch"
    if t.get("carry") or t.get("container") or t.get("camp"):
        return "carry"
    return "food" if t.get("food") else "stuff"


def r(v):
    return round(v, 2) if v < 10 else round(v, 1)


def build(H: dict) -> tuple:
    """(rows of the holdings table, the counts a night for the charts, each place's ground)."""
    N = len(H)
    line = lambda: C.defaultdict(lambda: C.defaultdict(lambda: [0] * N))
    houses, people, places, none, rows, seen = line(), line(), line(), C.defaultdict(lambda: [0] * N), [], set()
    for d in range(N):
        w = H[d]
        of, held = w["of"], C.defaultdict(list)
        for c in w["k"]:
            if {"alienation", "exclusion"} & set(c.get("rights") or ()):
                held[tuple(c["thing"])].append(c)
        own = lambda k, i: list(dict.fromkeys(of.get(c["claimant"], c["claimant"]) for c in held[k, i]))      # noqa: B023 (used within its day)
        clean = lambda g: {i: r(q) for i, q in g.items() if r(q) > 0}

        def count(g, hs, who=None, at=None):
            for i, q in g.items():
                k = kind(i)
                seen.add(i)
                if k in ("food", "stuff") or i == "cat":
                    continue
                k = "hen" if k == "beast" else k
                for h in hs:
                    houses[h][k][d] += q / len(hs)                          # noqa: B023
                if not hs:
                    none[k][d] += q                                         # noqa: B023
                if who:
                    people[who][k][d] += q                                  # noqa: B023
                if at:
                    places[at][k][d] += q                                   # noqa: B023
        for c in w["c"].values():
            if c["kind"] == "hands" and w["l"].get(c.get("of")):
                rows.append([d, "p", c["of"], clean(c["g"])])
                count(c["g"], [of[c["of"]]] if c["of"] in of else [], who=c["of"])
        rack = C.defaultdict(C.Counter)                                     # goods on a building's racks and at its door go with the building
        for c in w["c"].values():
            b = c.get("door") or c.get("in")
            if c["kind"] == "pile" and b in w["b"]:
                rack[b].update(c["g"])
            elif c["kind"] == "set":
                s, g, h = c.get("set") or {}, clean(c["g"]), c.get("household") or of.get(c.get("by"))
                if s.get("state") != "spent" or g:
                    rows.append([d, "s", h, [c.get("by"), s.get("method"), s.get("line"), c.get("node"), s.get("state"), g]])
                    count(s.get("gear") or {}, [h] if h else [], at=c.get("node"))
            elif c["kind"] == "pile" and c.get("node") and not c["node"].startswith("road:") and not c.get("hidden") and clean(c["g"]):
                rows.append([d, "x", c["node"], [clean(c["g"])]])
        for b, x in w["b"].items():
            o, g = own("building", b), (w["c"].get(x["stock"]) or {"g": {}})["g"]
            by = next((c["claimant"] for c in w["k"] if c["thing"] == ["building", b] and c.get("grounds") == "built" and c["claimant"] in w["l"]), None)
            rows.append([d, "b", x["name"], [x["node"], o, (x["fittings"] or {}).get("beds", 0), 1 if x.get("unfinished") else 0, clean(g), clean(rack[b]), by]])
            count(g, o, at=x["node"])
            count(rack[b], o, at=x["node"])
        for i, x in w["h"].items():
            n = [int(x.get(f) or 0) for f in ("oxen", "cows", "bulls", "young")]
            if not sum(n):
                continue
            o = own("herd", i)
            rows.append([d, "a", x.get("name"), [x["node"], o, *n, int(x.get("hungry") or 0)]])
            for k, q in (("ox", n[0]), ("cattle", sum(n))):
                for h in o:
                    houses[h][k][d] += q / len(o)
                if not o:
                    none[k][d] += q
                places[x["node"]][k][d] += q
        plots = C.defaultdict(lambda: [0, 0])
        for (what, p), cs in list(held.items()):
            for c in cs if what == "parcel" else ():
                z, t, over = w["p"][p]["size"], plots[of.get(c["claimant"], c["claimant"]), p], int(c.get("over") or 0)
                t[0] = z if c.get("plots") is None else min(z, t[0] + max(0, c["plots"] - over))
                t[1] += over
        for (h, p), (n, over) in plots.items():
            x = w["p"][p]
            rows.append([d, "l", x["name"], [x["node"], h, n, x["size"], x["cover"], over]])
            houses[h]["land"][d] += n
            places[x["node"]]["land"][d] += n
    cut = lambda D: {a: {k: [r(q) if q else 0 for q in v] for k, v in s.items() if any(v)} for a, s in D.items() if any(any(v) for v in s.values())}
    counts = {"n": N, "per": 10, "kind": {i: kind(i) for i in sorted(seen)}, "food": {i: ITEMS[i]["food"] for i in sorted(seen) if ITEMS.get(i, {}).get("food")},
              "hh": cut(houses), "p": cut(people), "l": cut(places), "un": cut({"": none}).get("", {})}
    ground = {}
    for d in range(N):
        for i, x in H[d]["p"].items():
            g = ground.setdefault(x["node"], {}).setdefault(i, [x["name"], x["size"], []])
            if not g[2] or g[2][-1][1] != x["cover"]:
                g[2].append([d, x["cover"]])
    return rows, counts, {k: list(v.values()) for k, v in ground.items()}
