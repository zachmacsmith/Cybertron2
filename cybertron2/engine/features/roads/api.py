"""Roads' public interface (DA-24, rule A): every name code outside engine/features/roads/ may use. Nothing outside the folder
imports any other module of it.

Roads' behaviour (`roads`: a road's parts, the night on the road, crossings, meetings and finds; `signs`: what the road shows) imports the engine, so it is loaded
the first time one of its names is read (`__getattr__`), and importing this module stays a leaf. Its fuse kinds (meeting, find,
crossing) are registered by `register_fuse`, which the day calls once at load, before herding's (the order the night gathers them).
"""
from __future__ import annotations

ROADS = ("active", "arrived", "build", "challenge", "delay", "experience", "landmark_key", "meeting_stretch", "meeting_talk", "night",
         "note", "position", "settle_meeting", "st_cover", "stretch", "stretch_name", "stretch_of", "things_on", "turn_back")   # roads.py


SIGNS = ("GRAND_AHEAD", "PASSING", "ROAD", "TRACE", "TRAVELLER", "passing_context", "road_coming", "road_context", "trace_context",
         "traveller_context")   # signs.py: what the road shows, its rows and contexts


def register_fuse() -> None:
    """Roads' fuse kinds (meeting, find, crossing: roads.py's sources, detectors and choices), registered by loading roads.py."""
    from cybertron2.engine.features.roads import roads  # noqa: F401


def __getattr__(name):
    """Roads' behaviour, loaded on first use (a plain import, so the import graph sees it)."""
    if name in ROADS:
        from cybertron2.engine.features.roads import roads
        return getattr(roads, name)
    if name in SIGNS:
        from cybertron2.engine.features.roads import signs
        return getattr(signs, name)
    raise AttributeError(f"roads has no public {name!r} (engine/features/roads/api.py)")
