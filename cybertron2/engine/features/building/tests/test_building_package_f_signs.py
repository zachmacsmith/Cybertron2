"""Every sign row reads its context, building's rows asked of its own signs module (DA-25 R5: BUILDING is no engine code's)."""

import copy
from cybertron2.engine import day as DY
from cybertron2.engine.here import Here
from cybertron2.engine.world import World, load_spec


SPEC = load_spec("cybertron2/specs/valley_s5.yaml")


def world(**parcels):
    s = copy.deepcopy(SPEC)
    for pid, x in parcels.items():
        node = next(n for n, v in s["nodes"].items() if pid in v["parcels"])
        s["nodes"][node]["parcels"][pid].update(x)
    w = World(s)
    w.s["today"] = DY.blank_today()
    return w


COPSE = {"cover": "forest", "size": 1, "state": {"wood": {"kind": "copse"}}}


def test_every_sign_row_reads_its_context_and_the_new_ones_fire():
    from cybertron2.engine import signs as SG
    from cybertron2.engine.features.building import api as BG, signs as BGS
    w = world(alder_copse=COPSE)
    here = Here(w, "Edric")
    mother = next(n for n, a in w.s["people"].items() if a["sex"] == "f" and a["stage"] == "adult" and w.at(n) == "millbrook")
    w.s["people"][mother]["pregnant"] = w.d - 4
    w.s["people"]["Edric"]["arrived"] = w.d
    w.s["people"]["Edric"]["ate_raw"] = w.d - 1
    b = w.s["buildings"]["reed_house"]
    b["unfinished"] = {"blueprint": "small room", "units_left": 3}
    w.s["parcels"]["alder_copse"].update(cover="scrub", was="forest")
    fired = set()
    for rows, xs in ((BGS.BUILDING, [BG.building_context(here, bid) for bid in here.buildings()]),
                     (SG.PERSON, [SG.person_context(here, n) for n in here.people()]),
                     (SG.WILD, [SG.context(here, pid) for pid in here.parcels()])):
        for x in xs:
            for row in rows:
                if row["when"](x):
                    fired.add(row["text"](x).split(":")[0][:40])
    text = " | ".join(sorted(fired))
    assert "is going up" in text and "heavy with child" in text and "just come in" in text
    assert "chewing raw grain" in text and "a wood no longer" in text
