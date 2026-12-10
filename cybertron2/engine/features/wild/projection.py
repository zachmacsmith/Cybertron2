"""The wild's projection for the tools (DA-25 item 4): the first day a run of fish opens, from the layer's model and day and the
runs' windows (layer.on, layer.model, layer.eco_day; runs.active, runs.runners_of, runs._window). The world's gates (landgen) ask
this and no other piece of the wild's."""
from __future__ import annotations

from cybertron2.engine.features.wild import layer as WL, runs as RU


def first_run(w) -> int | None:
    """The first ecology day a run's window opens from today (the fisher's year), or None: no wild, no ecology yet, or no runs."""
    if not WL.on(w) or not (w.s.get("wild") or {}).get("state"):
        return None
    m = WL.model(w)
    if not RU.active(m):
        return None
    d0 = WL.eco_day(w)
    for j in range(int(w.year_days()) + 1):
        if any(RU._window(m, d0 + j, r["seasons"])[0] for r in RU.runners_of(m).values()):
            return j
    return None
