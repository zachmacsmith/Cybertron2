"""Processing containers' records (DA-24 rule C): a lot's fields and a container's, declared once in the feature's folder
(engine/features/processing/state.py) and checked when each is made; a wrong one is refused, naming the thing and the field."""
from __future__ import annotations

import pytest

from cybertron2.engine.data import FITTINGS
from cybertron2.engine.features.processing import state as PROC   # its checks and fields: the module (not in the interface, DA-25 R5)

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



def test_the_named_queries_answer_what_callers_read_off_a_lot():
    """Rule E.2 (DA-24): code outside the folder asks these, where it read a thing's `lot` or a technique's process."""
    from cybertron2.engine.features.processing import api as PRA
    hung = {"kind": "pile", "in": "b1", "goods": {"smoked meat": 5.0}, "lot": dict(LOT, done=4, got=5.0)}
    laid = {"kind": "pile", "parcel": "p1", "goods": {"retting flax": 50.0},
            "lot": dict(LOT, process="retting", item="flax", wait="retting flax", into="retted flax", ground="water")}
    pile = {"kind": "pile", "door": "b1", "goods": {"fish": 3.0}}
    assert PRA.is_lot(hung) and PRA.is_lot(laid) and not PRA.is_lot(pile)
    assert PRA.lot_into(hung) == "smoked meat" and PRA.lot_into(pile) is None
    assert PROC.done_on({"a": hung, "b": laid, "c": pile}, "keeping smoke", 4) == 5.0
    assert PROC.done_on({"a": hung}, "keeping smoke", 3) == 0.0
    assert PRA.lot_words(hung, "the Smokehouse", "5 smoked meat") == "5 smoked meat hanging on the smoke racks in the Smokehouse"
    assert PRA.lot_words(laid, "the Mere", "") == "flax laid in the water to ret at the Mere"
    assert PRA.lot_words(pile, "x", "") is None and PRA.lot_words(dict(hung, hidden="buried"), "x", "") is None
    assert PRA.loads_lot("smoke fish") and PRA.loads_lot("ret flax") and not PRA.loads_lot("salt fish")
    assert PRA.salts("salt fish") and not PRA.salts("smoke fish")
    assert PRA.hangs_in_building("dry meat") and not PRA.hangs_in_building("ret flax")
    assert PRA.is_container("smoke racks") and PRA.is_container("hearth") and not PRA.is_container("beds")
