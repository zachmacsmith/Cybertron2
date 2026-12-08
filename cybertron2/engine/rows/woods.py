"""Forests by cover, and the work of clearing ground (moved from data.py, build plan 1.4)."""

# Forests (environment/resources.md "Forests", D2-156): three stocks a unit of size, as timber (trees) and firewood (young growth,
# dead wood); yearly rates. A world file gives `wood: {kind, ...}` on a forest or scrub parcel; an older world's `wood` stock is
# read as its trees, with young growth and dead wood in a copse's proportions.
FORESTS = {
    "kinds": {
        # in the handling units (D2-288): the trees' timber x 9.6 of the count at the old 240 kg reading, young growth and dead wood
        # x 6 of the old 60 kg firewood (wave1 §1.8); a world file's counts are in the old units (RESOURCES spec_unit)
        "old forest": {"trees": 24000, "young": 300, "dead": 1800, "grow": 0.005, "regrow": 0.5},
        "managed wood": {"trees": 5760, "young": 2400, "dead": 600, "grow": 0.01, "regrow": 1.0},
        "copse": {"trees": 2880, "young": 240, "dead": 300, "grow": 0.01, "regrow": 0.6},
        "scrub": {"trees": 0, "young": 360, "dead": 60, "grow": 0.0, "regrow": 0.6},
    },
    "shed": 0.01,                  # of the trees' timber a year, as dead wood
    "per_timber": 2.5,             # firewood to a timber's mass (10 kg bundles to a 25 kg timber; was 4 at 60 and 240)
    "rot": 0.3,                    # of the dead wood a year
    "brash": 0.625,                # firewood left as dead wood for each timber felled: a quarter of its mass, as before
    "scrub_below": 0.4,            # under this share of its trees a forest's cover is scrub
    "gale": 0.002,                 # of the trees thrown in a gale (as dead wood: a windfall, D2-79)
}

CLEARING = {"meadow": 6.0, "pasture": 6.0, "scrub": 10.0,      # units of work a unit of size to make it a field (calibrate)
            "fertility": {"meadow": 1.1, "pasture": 1.0, "scrub": 0.85},   # what the new field starts at, unless the land says
            # clearing for building (02zh §8; proposed, calibrate): units a unit of size to make it built ground; farmland stops being
            # farmland; a wood must be felled to scrub first, and grubbing its roots out is the dearer work
            "built": {"field": 4.0, "pasture": 4.0, "meadow": 4.0, "scrub": 10.0}}
