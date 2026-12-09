"""The woods' rows in the shared tables (LA-14: moved from engine/data.py into the package; data.py joins them through the `rows`
slot, packages.py): the trees, young growth and dead wood as stocks (D2-156), and the work that draws them."""
from __future__ import annotations

RESOURCES = {
    "wood": {"renewal": "slow", "remembered": "timber", "low": "{name} is thinned out: stumps where the big trees stood", "high": "",     # the trees (D2-156)
             "spec_unit": 9.6},                                         # a world file's old 240 kg timber in 25 kg ones (D2-288)
    "young": {"renewal": "young", "low": "", "high": "", "spec_unit": 6.0},   # young growth: cut for firewood (D2-156); old 60 kg
    "dead": {"renewal": "dead", "remembered": "firewood", "low": "", "high": "", "spec_unit": 6.0},     # dead wood: gathered for firewood (D2-156)
}

FELLING = {   # in the table after the core's hunting
    "fell": {"verb": "gather", "label": "felling timber", "aliases": ["felling", "chop timber", "cut wood"], "basic": True,
             "at": {"covers": ["forest"]}, "draws": "wood", "yield": {"kind": "fixed", "base": 8.0},   # 4 timber a unit with a crude tool
             "tools": {"bare": 0.25, "crude": 1.0, "copper": 2.0}, "wear": 1, "units": 2, "gives": "timber", "tags": ["timber", "woodland"]},   # (basis §1; was 3 an act)
    "firewood": {"verb": "gather", "label": "gathering firewood", "hint": "dead wood, by hand", "basic": True,
                 "aliases": ["gather firewood", "gathering firewood", "sticks", "dead wood", "kindling"],
                 "at": {"covers": ["forest", "scrub"]}, "draws": "dead", "yield": {"kind": "pool", "base": 3.0}, "units": 1,
                 "gives": "firewood", "tags": ["timber", "woodland", "fuel"], "open": True},    # D2-156, D2-157; anyone's (D2-158)
}

CUTTING = {   # in the table after the core's clearing
    "cut": {"verb": "gather", "label": "cutting young growth for firewood", "basic": True,
            "aliases": ["cut young growth", "coppice", "coppicing", "cut brush", "cut poles"],
            "at": {"covers": ["forest", "scrub"]}, "draws": "young", "yield": {"kind": "fixed", "base": 5.0},
            "tools": {"crude": 1.0, "copper": 1.5}, "wear": 0.5, "units": 1, "gives": "firewood", "tags": ["timber", "woodland", "fuel"]},
}
