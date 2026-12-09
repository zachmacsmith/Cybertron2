"""The processes' rows: what waits in a lot, the techniques that load them, the fittings' fields (moved from process.py: data.py joins them without importing the feature)."""

# ---------------------------------------------------------------------------------------------------------------------- data
# The rows (u4 §2; basis.md §1, §3; D2-271, D2-283, D2-284, D2-291, D2-295). `in`: input good -> (waiting good, output good, ratio);
# `nights` whole nights (D2-273); `fuel` bundles of firewood a kg loaded, burned evenly over the lot's nights (u4 Departure 11);
# `load` kg a unit of the act that loads it (hanging 30 a unit, a salted lot 60, a hearth's rack 8; D2-263's "up to"); `fire`: the
# condition is a tended fire burning its fuel; `cond` otherwise (the hearth lit inside, a dry night outside; water without a spate;
# none); `in_rate` the share lost a night while the condition holds (0.03 in the smoke or at the hearth, wave1 §2.2, est.; None: the
# waiting good's own base, for a salted lot whose base is lower); `structures` the buildings whose smoke it takes (D2-271).
PROCESSES = {
    "keeping smoke": {"label": "a keeping smoke", "in": {"fish": ("smoking fish", "smoked fish", 0.5), "meat": ("smoking meat", "smoked meat", 0.5)},
                      "nights": 1, "fuel": 0.15, "load": 30, "fire": True, "in_rate": 0.03, "fittings": ["smoke racks"],
                      "word": "smoked", "lot": True},
    "hard cure": {"label": "a hard cure", "in": {"salt fish": ("salt fish", "hard-cured fish", 0.4), "salt meat": ("salt meat", "hard-cured meat", 0.85)},
                  "nights": 3, "fuel": 0.25, "load": 60, "fire": True, "in_rate": None, "fittings": ["smoke racks"],
                  "structures": ["timber", "stone"], "word": "hard-cured", "lot": True},
    "hearth rack": {"label": "drying at the fire", "in": {"fish": ("drying fish", "dried fish", 0.5), "meat": ("drying meat", "dried meat", 0.5)},
                    "nights": 1, "load": 8, "fire": False, "cond": "hearth", "in_rate": 0.03, "fittings": ["hearth", "fire ring"],
                    "word": "dry", "lot": True},
    "retting": {"label": "retting", "in": {"flax": ("retting flax", "retted flax", 0.8)}, "nights": {"water": 1, "dew": 3}, "load": 50,
                "fire": False, "cond": "ground", "in_rate": 0.0, "covers": {"water": "water", "fen": "water", "meadow": "dew", "pasture": "dew"},
                "wash": 0.5, "word": "retted", "lot": True},
    # no lot: at once (u4 §2 notes; Departure 7)
    "salting": {"label": "salting", "in": {"fish": (None, "salt fish", 1.0), "meat": (None, "salt meat", 1.0)}, "nights": 0, "load": 40,
                "salt": {"fish": 0.25, "meat": 0.125}, "container": "salting tub", "lot": False},
    "hot smoke": {"label": "a hot smoke", "in": {"fish": (None, "hot-smoked fish", 0.67), "meat": (None, "hot-smoked meat", 0.67)},
                  "nights": 0, "fuel": 0.15, "load": 10, "lot": False},
}
WORK = {"take down": 120.0}                 # kg a unit taking a done lot down (u4 Basis rows needed, 4; est.)
WORK_FLOOR = {"hut": 1, "other": 2}         # floor a smokehouse keeps free to work and keep the fire (u4 §4; Basis rows needed, 8)
FIRE_HEAT = 0.5                             # a bundle of firewood's heat (data ITEMS firewood): fuel in bundles is heat x 2

# The goods while they wait (u4 §3): an in-process good keeps its input's food; its base off the fire is its input's (fresh fish
# 0.175, meat 0.129: data.py sets it from the curve) and in the smoke the row's `in_rate`
ITEMS = {
    "retting flax": {"weight": 1, "food": 0.0, "spoil": 0.0},
}

# The acts that load the containers, and the hot smoke (u4 §6): `does`, what doing each does in interface terms (W-109;
# D2-350); the world's figures (keeping times, firewood a kg) are in the engine's own results, never in the interface.
_KS_DOES = ("hang it on the racks of a smokehouse: done after 1 night of a tended fire (hanging it lights and tends tonight's fire; "
            "tend it on the days after; it burns firewood from the smokehouse's store or the woodpile at its door); a lot that misses its "
            "fire waits; take the done lot down with move")
_HC_DOES = ("hang salted goods in a timber or stone smokehouse: done after 3 nights of a tended fire (hanging them lights and tends "
            "tonight's; tend it on the days after); take the done lot down with move")
TECHNIQUES = {
    "smoke fish": {"pack": "water", "verb": "make", "label": "hanging fish for a keeping smoke in a smokehouse",
                   "aliases": ["smoking fish", "smoke the fish", "cure fish", "hang fish", "hang fish to smoke", "keeping smoke"],
                   "basic": True, "at": {"fittings": ["smoke racks"]}, "inputs": {"fish": 30}, "units": 1, "gives": {"smoking fish": 30},
                   "batch": True, "process": "keeping smoke", "tags": ["food", "cooking", "fishing"], "does": _KS_DOES},
    "smoke meat": {"verb": "make", "label": "hanging meat for a keeping smoke in a smokehouse", "aliases": ["smoking meat", "smoke the meat",
                   "hang meat to smoke"], "basic": True, "at": {"fittings": ["smoke racks"]}, "inputs": {"meat": 30}, "units": 1,
                   "gives": {"smoking meat": 30}, "batch": True, "process": "keeping smoke", "tags": ["food", "cooking"], "does": _KS_DOES},
    "hard cure fish": {"pack": "water", "verb": "make", "label": "hanging salt fish for a hard cure in a timber or stone smokehouse",
                       "aliases": ["hard cure", "hard-cure fish", "hang salt fish", "hard cure the fish", "hard cure salt fish"],
                       "basic": True, "at": {"fittings": ["smoke racks"]}, "inputs": {"salt fish": 60}, "units": 1,
                       "gives": {"salt fish": 60}, "batch": True, "process": "hard cure", "tags": ["food", "cooking", "fishing"], "does": _HC_DOES},
    "hard cure meat": {"verb": "make", "label": "hanging salt meat for a hard cure in a timber or stone smokehouse", "world": "bacon, ham",
                       "aliases": ["hard-cure meat", "hang salt meat", "cure bacon", "make bacon", "hard cure salt meat"], "basic": True,
                       "at": {"fittings": ["smoke racks"]}, "inputs": {"salt meat": 60}, "units": 1, "gives": {"salt meat": 60},
                       "batch": True, "process": "hard cure", "tags": ["food", "cooking"], "does": _HC_DOES},
    "hot smoke fish": {"pack": "water", "verb": "make", "label": "hot-smoking fish over a fire", "hint": "cooked, to eat cold or carry",
                       "aliases": ["hot smoke", "hot-smoke fish", "hot smoking"], "basic": True,
                       "at": {"fittings": ["hearth", "fire ring"]}, "inputs": {"fish": 10, "firewood": 0.15}, "units": 1,
                       "gives": {"hot-smoked fish": 6.7}, "batch": True, "process": "hot smoke", "tags": ["food", "cooking", "fishing"], "does": "smoke it over a fire in one go: done in the act, cooked"},
    "hot smoke meat": {"verb": "make", "label": "hot-smoking meat over a fire", "hint": "cooked, to eat cold or carry",
                       "aliases": ["hot-smoke meat"], "basic": True, "at": {"fittings": ["hearth", "fire ring"]},
                       "inputs": {"meat": 10, "firewood": 0.15}, "units": 1, "gives": {"hot-smoked meat": 6.7}, "batch": True,
                       "process": "hot smoke", "tags": ["food", "cooking"], "does": "smoke it over a fire in one go: done in the act, cooked"},
    "dry meat": {"verb": "make", "label": "drying meat over a fire", "aliases": ["drying meat", "cure meat"], "basic": True,
                 "at": {"fittings": ["hearth", "fire ring"]}, "inputs": {"meat": 8}, "units": 1, "gives": {"drying meat": 8}, "batch": True,
                 "process": "hearth rack", "tags": ["food", "cooking"], "does": "hang it on the rack at a hearth or a fire ring: dry after a night of the fire (outside, a dry night), at half "
                           "the weight"},
    "dry fish": {"pack": "water", "verb": "make", "label": "drying fish over a fire", "aliases": ["drying fish", "dry the fish", "hang fish to dry"],
                 "basic": True, "at": {"fittings": ["hearth", "fire ring"]}, "inputs": {"fish": 8}, "units": 1, "gives": {"drying fish": 8},
                 "batch": True, "process": "hearth rack", "tags": ["food", "cooking", "fishing"], "does": "hang it on the rack at a hearth or a fire ring: dry after a night of the fire (outside, a dry night), at half "
                           "the weight"},
    "tend the smoke": {"verb": "work", "label": "tending a smokehouse fire", "hint": "feeding and banking it for the night",
                       "aliases": ["tend the smokehouse", "tend smokehouse", "tend the fire", "bank the fire", "tend smoke"], "basic": True,
                       "at": {"fittings": ["smoke racks"]}, "yield": {"kind": "smoke_tend"}, "units": 1, "gives": "", "tags": ["food", "fuel"]},
    "ret flax": {"verb": "make", "label": "retting flax", "hint": "laid in still water, or spread on the grass", "aliases": ["retting", "ret the flax",
                 "rett flax", "lay flax to ret"], "basic": True, "at": {"covers": ["water", "fen", "meadow", "pasture"]},
                 "inputs": {"flax": 50}, "units": 1, "gives": {"retting flax": 50}, "batch": True, "process": "retting", "tags": ["craft"], "does": "lay pulled flax in still water for a night, or spread on the grass for 3, until the stems part from the "
                           "fibre; lift it with a take"},
}


# the containers (u4 §4; D2-284, D2-291): a set of racks holds 250 kg on 1 space; the building caps the sets (`per`, `work floor`)
FITTINGS = {
    "smoke racks": {"process": ["keeping smoke", "hard cure"], "holds_kg": 250, "spaces": 1, "per": "set", "racks": None,
                    "does": "a smokehouse: a set of racks holds about 250 kg hung over a smouldering fire, tended daily (a keeping smoke a "
                            "night; a hard cure 3 nights in timber or stone); its fire can catch the house, a wattle one most"},
    "hearth": {"process": ["hearth rack"], "holds_kg": 8, "racks": None},
    "fire ring": {"process": ["hearth rack"], "holds_kg": 8, "racks": None},
}
