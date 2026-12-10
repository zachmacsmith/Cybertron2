"""Tests from tests/test_cybertron2_capacity.py that reach inside wild (its own modules, tables or underscore rules), moved into its folder by function with the helpers they need (DA-25 item 5a)."""

from cybertron2.capacity import food as FD
from cybertron2.engine.data import CROPS, TECHNIQUES


# ---------------------------------------------------------------------------------------------------------- guards
def test_every_edible_good_has_a_source_or_a_route():
    made = {d["gives"] for d in TECHNIQUES.values() if d.get("verb") == "gather" and isinstance(d.get("gives"), str)}
    made |= {"milk", "meat"} | {CROPS[c]["gives"] for c in CROPS} | {CROPS[c]["green"] for c in CROPS}   # milking, slaughter, reaping
    made |= {"egg"}                                     # kept hens laying (the wild pack, wild_layer.md; not yet in the capacity model)
    from cybertron2.engine.features.wild import plants as PL
    made |= {v["item"] for v in PL.PLANTS.values()}      # the wild plant kinds' goods, gathered (D2-200; not yet in the capacity model)
    for t in FD.FOOD_TECHS:
        made |= set(TECHNIQUES[t]["gives"])
    from cybertron2.engine.features.processing import api as PROC                    # what the processing containers give after their nights, and
    made |= {x[1] for r in PROC.PROCESSES.values() for x in r["in"].values()}   # salting and the hot smoke (u4 §2, stage 3, W-99)
    assert set(FD.EDIBLE) <= made, f"edible goods no source makes: {set(FD.EDIBLE) - made}"
