"""The parcel graph inside a node (world/parcel_graph.md; D2-114 to D2-116): its geometry, for any module (DA-25 item 2d).

A node's parcels are a graph of neighbours (each parcel's `adj`, two-way), each with a side and a height; distance is steps on the
graph. Here: a parcel's side and height, the parcels of a node, the steps and a shortest way between two parcels, and where the
roads leave a node (their ends). A leaf: it reads the store and nothing else of the engine. What is read from it (presence, the
village's layout, an arrival's overview, hidden ways) is layout.py's.
"""
from __future__ import annotations

from collections import deque

SIDES = ("centre", "north", "east", "south", "west")


def side(w, pid) -> str:
    return w.s["parcels"][pid].get("side") or "centre"


def height(w, pid) -> int:
    return int(w.s["parcels"][pid].get("height", 1))


def parcels_of(w, node) -> list:
    return sorted(pid for pid, p in w.s["parcels"].items() if p["node"] == node)


# ---------------------------------------------------------------------- distance and the way between (D2-114, D2-115)
def layers(w, a) -> dict:
    """Steps from parcel a to every parcel it reaches."""
    dist = {a: 0}
    q = deque([a])
    while q:
        x = q.popleft()
        for y in w.s["parcels"][x]["adj"]:
            if y not in dist and y in w.s["parcels"]:
                dist[y] = dist[x] + 1
                q.append(y)
    return dist


def steps(w, a, b):
    """The number of steps between two parcels, or None if the land gives no way between them."""
    return layers(w, a).get(b)


def path(w, a, b, key=()) -> list:
    """A shortest way from a to b, both ends included ([] if none); ties between shortest ways broken by a keyed draw (D2-70)."""
    if a == b:
        return [a]
    dist = layers(w, a)
    if b not in dist:
        return []
    out = [b]
    rng = w.rng("way", w.d, a, b, *key)
    while out[-1] != a:
        x = out[-1]
        prev = sorted(y for y in w.s["parcels"][x]["adj"] if dist.get(y) == dist[x] - 1)
        out.append(prev[int(rng.random() * len(prev))])
    return out[::-1]


# ---------------------------------------------------------------------- road ends (D2-90)
def road_ends(w, node) -> list:
    """[(road id, other node, end)] for the roads leaving this node; end = {side, parcels, hidden, ...}."""
    out = []
    for rid, r in sorted(w.s["roads"].items()):
        if node in (r["a"], r["b"]):
            out.append((rid, r["b"] if r["a"] == node else r["a"], (r.get("ends") or {}).get(node) or default_end(w, node)))
    return out


def default_end(w, node) -> dict:
    built = [pid for pid in parcels_of(w, node) if w.s["parcels"][pid]["cover"] == "built"] or parcels_of(w, node)[:1]
    return {"side": side(w, built[0]) if built else "centre", "parcels": built[:1], "hidden": False}


def build_ends(w, extra, a, b) -> dict:
    """A road's two ends from its spec (`ends: {node: {side, parcels, hidden}}`), defaulting to each node's built ground."""
    given = extra.get("ends") or {}
    out = {}
    for node in (a, b):
        g = given.get(node) or {}
        d = default_end(w, node)
        ps = [p for p in (g.get("parcels") or ([g["parcel"]] if g.get("parcel") else d["parcels"])) if p in w.s["parcels"]]
        out[node] = {"side": g.get("side") or (side(w, ps[0]) if ps else d["side"]), "parcels": ps, "hidden": bool(g.get("hidden")),
                     "worn": 0.0, "used": None}
    return out
