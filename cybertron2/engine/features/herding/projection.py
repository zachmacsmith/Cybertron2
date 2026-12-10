"""Herding's projection for the tools (DA-25 item 4): the beasts the herds hold, as the economy check and the capacity model's
levels count them. A leaf: it reads only the herds' records and the parcels' nodes."""
from __future__ import annotations


def beasts(w, node=None) -> dict:
    """Over the herds at `node` (a herd's own node, else its parcel's), or every herd: how many herds, their oxen and cows, and
    their cows in milk counted in whole cows a herd."""
    hs = [h for h in w.s["herds"].values()
          if node is None or (h.get("node") or (w.s["parcels"].get(h.get("parcel")) or {}).get("node")) == node]
    return {"herds": len(hs), "oxen": sum(int(h.get("oxen", 0) or 0) for h in hs), "cows": sum(int(h.get("cows", 0) or 0) for h in hs),
            "in_milk": sum(int(h.get("in_milk", 0) or 0) for h in hs)}
