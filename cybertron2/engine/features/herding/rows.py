"""Herding's rows in the engine's tables (DA-24 rule B): its act, drive, as the verb table and the act shapes hold it (verbs.VERB,
verbs._IFACE). Data only: a leaf, so herding's interface carries it at the top."""
from __future__ import annotations

DRIVE_VERB = {"args": '{"thing": a herd here, "item"?: cows | oxen | bulls | calves | all, "qty"?, "to": a place here}', "cost": 1,
              "when": "herds", "doc": "move beasts to another place here (a bull kept apart from the cows does not breed)"}


def drive_shapes(_a) -> list:
    """The act shape of drive, its arguments made by the act table's own maker (verbs._a)."""
    return [{"shape": "move", "word": "drive", "does": "move beasts to another place here", "needs": "",
             "args": [_a("thing", "a herd here", True), _a("item", None, False, {"cows": "", "oxen": "", "bulls": "", "calves": "",
                                                                                 "all": "the default"}),
                      _a("qty", "how many"), _a("to", "a place here", True)], "who": ["herds"]}]
