"""Processing containers' public interface (DA-24, rule A): every name code outside engine/features/processing/ may use, and only
those the engine uses (DA-25 R5). Nothing outside the folder imports any other module of it.

Two halves, so that reading a lot costs no import of the engine:
- **the lots** (`state`, a leaf: it reads only the processes' rows, and declares and checks a lot's fields and a container's): the
  rows (PROCESSES); the lots in or at a building or on a parcel, what a done one holds; whether a thing holds a lot, what it
  becomes, a lot as one sees the thing. Imported here at the top.
- **processing's behaviour** (`process`): a technique's process, whether it loads a lot, salts at once or hangs in a building;
  whether a fitting is a container, a building a smokehouse; a building's room for a process and what a loading is refused for; the
  acts (`load`, `lay_ground`, `tend`, `take_down` and its units, `salt`); the night (`night`, `finish`, `decay`; a fire in a building,
  `burn_building`: the day's house fire asks it); the floor a smokehouse keeps free and
  the racks it takes; what the household knows (`house_lines`, the book's `states`, what hung in the smoke last night). It imports
  the engine, so it is loaded the first time one of its names is read (`__getattr__`), and importing this module stays a leaf.
- **its projection** (`projection`, DA-25 item 4): a day of smoking as the fuel budget's scripted smoker reads it (`smoking`).
"""
from __future__ import annotations

from cybertron2.engine.features.processing.state import (  # noqa: F401  the lots (a leaf)
    PROCESSES, done_kg, is_lot, lot_into, lot_words, lots,
)

PROCESS = ("burn_building", "decay", "finish", "hangs_in_building", "house_lines", "is_container",
           "is_smokehouse", "lay_ground", "load", "loads_lot", "night", "process_of", "refuse_load", "room", "salt", "salts",
           "sets_fit", "smoke_last_night", "states", "take_down", "take_down_units", "tend", "work_floor")   # process.py

PROJECTION = ("smoking",)   # projection.py: a day of smoking as a scripted smoker reads it, for the tools (DA-25 item 4)


def __getattr__(name):
    """Processing's behaviour, loaded on first use (a plain import, so the import graph sees it)."""
    if name in PROCESS:
        from cybertron2.engine.features.processing import process
        return getattr(process, name)
    if name in PROJECTION:
        from cybertron2.engine.features.processing import projection
        return getattr(projection, name)
    raise AttributeError(f"processing has no public {name!r} (engine/features/processing/api.py)")
