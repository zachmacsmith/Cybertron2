"""Processing containers' public interface (DA-24, rule A): every name code outside engine/features/processing/ may use. Nothing
outside the folder imports any other module of it.

Two halves, so that reading a lot costs no import of the engine:
- **a lot's record and the lots** (`state`, a leaf: it reads only the processes' rows): its fields and a container's, declared and
  checked; the rows (PROCESSES, a row, its nights, whether a good only waits); the lots in or at a building or on a parcel, what
  each waits with or has done, what it holds of the room, what waits in some, as people say it. Imported here at the top.
- **processing's behaviour** (`process`): a building's capacity and room for a process, whether it is a smokehouse, what a loading
  is refused for; the acts (`load`, `lay_ground`, `tend`, `take_down` and its units, `salt`); the night (`night`, `finish`, `decay`;
  a smokehouse's fire catching and a fire in a building, `catch`, `burn_building`: the day's house fire asks it too); the fire's
  fuel tonight and what is there; the floor a smokehouse keeps free (`work_floor`, `sets_fit`); what the household knows
  (`house_lines`, the book's `states`). It imports the engine, so it is loaded the first time one of its names is read
  (`__getattr__`), and importing this module stays a leaf.
"""
from __future__ import annotations

from cybertron2.engine.features.processing.state import (  # noqa: F401  a lot's record (a leaf) and the lots
    FITTING, LOT, LOT_OPTIONAL, PROCESSES, check, check_fitting, done_kg, held_kg, lots, nights_of, row, waiting, waiting_kg, what_of,
)

PROCESS = ("burn_building", "capacity", "catch", "decay", "finish", "fuel_have", "fuel_tonight", "house_lines", "is_smokehouse",
           "lay_ground", "load", "night", "process_of", "refuse_load", "room", "salt", "sets_fit", "states", "take_down",
           "take_down_units", "tend", "work_floor")   # process.py


def __getattr__(name):
    """Processing's behaviour, loaded on first use (a plain import, so the import graph sees it)."""
    if name in PROCESS:
        from cybertron2.engine.features.processing import process
        return getattr(process, name)
    raise AttributeError(f"processing has no public {name!r} (engine/features/processing/api.py)")
