"""Processing containers' records (DA-24 rule C): a lot's fields and a container's, declared once in the feature's folder
(engine/features/processing/state.py) and checked when each is made; a wrong one is refused, naming the thing and the field."""
from __future__ import annotations

import pytest

from cybertron2.engine.data import FITTINGS
from cybertron2.engine.features.processing import api as PROC

LOT = {"process": "keeping smoke", "item": "meat", "wait": "smoking meat", "into": "smoked meat", "ratio": 0.5, "by": "Odo",
       "household": "Reed", "day": 3, "kg": 10.0, "nights": 1, "had": 0, "out": None, "done": None, "got": None}


def test_a_lot_record_is_checked():
    PROC.check("racks", LOT)
    PROC.check("racks", dict(LOT, household=None, done=4, got=5.0, out=3))
    PROC.check("flax", dict(LOT, process="retting", item="flax", wait="retting flax", into="retted flax", ratio=0.8, ground="dew"))
    for bad, field in ((dict(LOT, kg="ten"), "'kg'"), (dict(LOT, nights=1.5), "'nights'"), (dict(LOT, had=True), "'had'"),
                       ({k: v for k, v in LOT.items() if k != "into"}, "'into'"), (dict(LOT, ground=1), "'ground'"),
                       (dict(LOT, process="salting"), "not a process that makes a lot")):
        with pytest.raises(ValueError, match=field):
            PROC.check("racks", bad)


def test_the_containers_fields_are_declared_and_their_rows_pass():
    racks = [f for f, r in FITTINGS.items() if "process" in r or "holds_kg" in r]
    assert {"smoke racks", "hearth", "fire ring"} <= set(racks)
    for f in racks:
        PROC.check_fitting(f, FITTINGS[f])
    assert set(PROC.FITTING) == {"process", "holds_kg"}
    for bad, field in (({"process": "hearth rack", "holds_kg": 8}, "'process'"), ({"process": ["hearth rack"]}, "'holds_kg'"),
                       ({"process": ["boiling"], "holds_kg": 8}, "no process 'boiling'")):
        with pytest.raises(ValueError, match=field):
            PROC.check_fitting("rack", bad)

