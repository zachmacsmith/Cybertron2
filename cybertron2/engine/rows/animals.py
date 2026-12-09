"""Herds (moved from data.py, build plan 1.4)."""

# Herds that are not held (livestock.md: D2-117, D2-123, D2-124, D2-128, D2-131; calibrate where the spec says so).
HERDS = {
    "gad": {"temp": 18.0, "wind": 3.0, "rain": 0.5, "through": 0.7},   # cattle gadding: a warm, still, dry summer day (the flies
                                                          # work in sun from about 18 degrees); a fence's odds at least this (brief 2 K1; calibrate)
    "steps": {"fed": 1, "drawn": 8},             # a day: a fed herd on good pasture 0 to 1 steps; hungry or drawn up to 8 (D2-123)
    "good_grass": 0.3,                           # grazing above this share of the pasture's best counts as good
    "draw": {"ripe": 1.0, "water": 0.3},         # beyond the food a parcel offers: a ripe crop's pull, water when hungry
    "dusk": {"milk": 0.8, "dry": 0.3, "fed_here": 0.7},   # D4-54: the chance a herd that wandered walks home at dusk (cows in milk,
                                                 # others), less by this share of how well it is feeding where it is (calibrate)
    "trample": 0.01,                             # of the standing crop, a head a day
    "onto_road": 0.1,                            # a step from a parcel where a road leaves
    "own": 0.95,                                 # a herd's own conspicuousness (information/noticing.md)
    "road": {"die": 0.15, "die_winter": 0.3, "gone": 0.15, "search": 5.0},   # D2-124, D2-125
    "capacity": {"drover": 10, "herder": 30, "unherded": 6},                 # D2-128
    "split": {"under": 0.01, "over": 0.1, "max": 0.6},                       # D2-128
    "share": {"centre": 0.25, "sd": 1.0, "max": 0.5},                        # D2-131: a quarter x 2^z, z Laplace (sd 1 doubling)
    "call": {"share": 0.25, "head": 3},          # a split while driving calls a drover who notices it, if this big (D2-127)
    # the pack ox (transport.md, D2-136; D2-135 capacity): led on a road by someone of its household, with a harness; it grazes on
    # stretches that pass grass, else eats hay from the load
    "pack_ox": {"carry": 100, "hay": 1.0, "graze": ["farmland", "plain", "river valley"], "graze_landmarks": ["meadow"]},
}
