"""Every good a craft, fitting or building needs in a bicultural world: its ways of being got (taken from the land, made, or the
yield of a kill, a slaughter or a process), each checked against the built world (the covers and stocks its land holds, the
fittings standing or buildable, who knows the craft, the starting stores), with the nearest place a day count from the homes.

    python3 docs/review/40_bicultural/sources_check.py cybertron2/specs/bicultural/narrowdale.yaml
"""
import collections
import sys

import yaml

sys.path.insert(0, ".")
from cybertron2.engine.data import FITTINGS, TECHNIQUES  # noqa: E402
from cybertron2.engine.process import PROCESSES  # noqa: E402

DRAW = {"wood": ["wood"], "dead": ["wood"], "game": ["game"], "wild": ["game"], "wild plants": ["plants", "grass"], "seam": ["seam"],
        "quarry": ["quarry"], "brine": ["brine"], "salt": ["salt"], "grass": ["grass"], "fish": ["fish"], "young": ["wood"]}


def load(path):
    w = yaml.safe_load(open(path))
    homes = sorted({b["parcel"].rsplit("_", 1)[0] for b in w["buildings"].values() if (b.get("fittings") or {}).get("beds")})
    adj = collections.defaultdict(dict)
    for r in w["roads"]:
        adj[r[0]][r[1]] = adj[r[1]][r[0]] = int(r[2])
    dist = {}
    for h in homes:                                                           # days from the nearest home
        d, todo = {h: 0}, [h]
        while todo:
            a = todo.pop(0)
            for b, k in adj[a].items():
                if b not in d or d[a] + k < d[b]:
                    d[b] = d[a] + k
                    todo.append(b)
        for n, k in d.items():
            dist[n] = min(dist.get(n, 99), k)
    return w, homes, dist


def producers(item):
    out = []
    for t, r in TECHNIQUES.items():
        g = r.get("gives")
        gs = [g] if isinstance(g, str) else list((g or {}).keys())
        y = r.get("yield") or {}
        if isinstance(y, dict):
            gs += list((y.get("by") or {}).keys())
            for v in (y.get("gives") or {}).values():
                gs += list(v.keys()) if isinstance(v, dict) else []
        if item in gs:
            out.append(("craft", t, r))
    for p, r in PROCESSES.items():
        for _, v in (r.get("in") or {}).items():
            if isinstance(v, (list, tuple)) and len(v) > 1 and item == v[1]:
                out.append(("process", p, r))
    return out


def where(w, dist, covers, draws):
    """The places (with days from the nearest home) whose parcels have one of the covers and the stock drawn."""
    found = {}
    keys = DRAW.get(draws, [draws]) if draws else None
    for nid, n in w["nodes"].items():
        for p in n["parcels"].values():
            if covers and p.get("cover") not in covers:
                continue
            st = p.get("state") or {}
            ok = True
            if draws == "willow":
                ok = p.get("cover") == "fen" or any(n["parcels"].get(a, {}).get("cover") == "water" for a in p.get("adj") or [])
            elif draws == "herd":
                ok = any(h.get("parcel", "").rsplit("_", 1)[0] == nid for h in w["herds"].values())
            elif draws == "crop":
                ok = p.get("cover") == "field"
            elif draws == "brine":
                ok = p.get("spring") == "brine"
            elif keys:
                ok = any(k in st for k in keys)
            if ok:
                found[nid] = dist.get(nid, 99)
    return found


def main(path):
    w, homes, dist = load(path)
    knows = collections.defaultdict(list)
    for n, a in w["agents"].items():
        for c, v in (a.get("knows") or {}).items():
            knows[c].append(f"{n} ({a['household']}, {v.get('level')})")
    fits = collections.defaultdict(list)
    stock = collections.Counter()
    for b in w["buildings"].values():
        for f in (b.get("fittings") or {}):
            fits[f].append(f"{b['name']} ({b['parcel'].rsplit('_', 1)[0]}, {b.get('household')})")
        for i, q in (b.get("stock") or {}).items():
            stock[i] += float(q or 0)
    for a in w["agents"].values():
        for i, q in (a.get("holdings") or {}).items():
            stock[i] += float(q or 0)
    needed = collections.defaultdict(set)
    for t, r in TECHNIQUES.items():
        for i, q in (r.get("inputs") or {}).items():
            for j in (q.keys() if isinstance(q, dict) else [i]):
                needed[j].add(t)
    for f, r in FITTINGS.items():
        for i in (r.get("materials") or {}):
            needed[i].add(f"fitting: {f}")
    rows = []
    for item in sorted(needed):
        ways = []
        for kind, name, r in producers(item):
            if kind == "process":
                ways.append((True, f"process {name}"))
                continue
            at = r.get("at") or {}
            who = knows.get(name, [])
            known = bool(r.get("basic")) or bool(who)
            place_ok, note = True, ""
            if at.get("covers"):
                found = where(w, dist, at["covers"], r.get("draws"))
                place_ok = bool(found)
                near = sorted(found.items(), key=lambda x: x[1])[:3]
                note = ", ".join(f"{n} {d}d" for n, d in near) or "nowhere in the world"
            if at.get("fittings"):
                have = [x for f in at["fittings"] for x in fits.get(f, [])]
                place_ok = place_ok and bool(have or any(f in FITTINGS for f in at["fittings"]))
                note += ("; " if note else "") + (", ".join(have) if have else f"no {'/'.join(at['fittings'])} standing (buildable)")
            if r.get("draws") == "herd":
                note += "; herds: " + ", ".join(f"{h['holder']} ({h.get('cows')} cows, {h.get('oxen')} oxen, {h.get('bulls')} bull)" for h in w["herds"].values())
            ok = place_ok and known
            ways.append((ok, f"{name}: {'everyone' if r.get('basic') else ('; '.join(who) or 'NOBODY KNOWS IT')} | {note}"))
        rows.append((item, stock.get(item, 0.0), sorted(needed[item])[:4], ways))
    for item, st, uses, ways in rows:
        good = [x for ok, x in ways if ok]
        flag = "ok" if good else ("STOCK ONLY" if st > 0 else "NO WAY")
        print(f"\n{item} [{flag}] start {st:g}; needed by {', '.join(uses)}{'...' if len(uses) >= 4 else ''}")
        for ok, x in ways:
            print(f"   {'+' if ok else '-'} {x}")


if __name__ == "__main__":
    main(sys.argv[1])
