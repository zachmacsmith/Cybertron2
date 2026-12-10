"""Roads' seed step (moved from world.seed_roads: DA-24, the roads carve): the roads between places, their stretches and ends, each
record checked (rule C)."""
from __future__ import annotations

from cybertron2.engine.features.roads import api as RD
from cybertron2.engine.features.roads import state as RST   # a road record checked by its own module (check is not an interface name, DA-25 R5)


def seed(w, spec) -> None:
    """Roads between places, their stretches and ends."""
    s = w.s
    for i, e in enumerate(spec.get("roads") or spec.get("edges") or []):
        a, b, k = e[0], e[1], int(e[2]) if len(e) > 2 else 1
        extra = next((x for x in e[3:] if isinstance(x, dict)), {})
        s["roads"][f"road:{a}-{b}"] = {"a": a, "b": b, "days": k, "track": "track" in e[3:],     # a track lets carts pass
                                       "way": extra.get("way", "an unexplored way"),             # seen from the known end (D4-47)
                                       **RD.build(extra, k)}                                    # terrain, stretches (D2-104)
        from cybertron2.engine import parcel_graph as PG
        s["roads"][f"road:{a}-{b}"]["ends"] = PG.build_ends(w, extra, a, b)                   # a side and parcels (D2-90)
    for rid, r in s["roads"].items():
        RST.check(rid, r)
