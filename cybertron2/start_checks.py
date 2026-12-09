"""What a new run checks at its start, from the tools above the engine (DA-24 item 6: the engine imports none of them): the gate
check of a world in which anyone acts by a model (landgen/gate_check.py; Q-100, W-111 §4) and the world's carrying capacity at its
start, by the engine's own rules (capacity/model.py; D4-102, D4-103). The program's entry (`python -m cybertron2.engine`,
engine/__main__.py) passes this module to the engine's run; a run started without it records that it was not checked."""
from __future__ import annotations

import copy

from cybertron2.landgen import gate_check as GC

LEVELS = ("bare", "standing", "worked", "best")


def gate(spec) -> dict:
    """The gate check's report on a world about to start (refuse, waived, verdict)."""
    return GC.at_start(spec)


def gate_line(rep, ungated=False) -> str:
    """One line for the run's start: what the gate found (None: not checked, no one acts by a model)."""
    return GC.start_line(rep, ungated)


def capacity(spec) -> dict:
    """The capacity model's report on the world at its start, at each level of work."""
    from cybertron2.capacity import model as CM                             # loaded only when a run starts
    return CM.analyse(copy.deepcopy(spec), levels=LEVELS)
