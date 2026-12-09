"""Crops, the seed each is sown from, turf, and sowing lore (moved from data.py, build plan 1.4)."""

# Crops (D2-53, D4-38, D4-39; 02l §2-§3, calibrate). Since D4-106 (proposals/crop_growth.md): a crop grows by its `growth` rate in
# each season, `share` of the year at full rate; what it gives is scaled by the mean rate it grew at; a tender crop loses a share
# to each winter or cold night; sown seed lies until the season lets it come up, and is lost a little each night meanwhile;
# winter grain that meets no winter gives `needs_winter` of a crop. Reaped before it is ripe, a crop gives its `green` good.
# Before D4-106: grow for a share of the year from the day sown; the cold kills what is still
# growing unless it is hardy; each takes from the soil and restores it toward a level.
CROPS = {
    "grain": {"pack": "farming", "seed": "grain", "gives": "grain", "share": 0.25, "growth": {"spring": 1.0, "summer": 1.0, "autumn": 0.5, "winter": 0.0},
              "green": "green grain", "yield": 1.0, "hardy": False, "takes": 0.15, "restores": [0.10, 1.0], "straw": True,
              "names": ["barley", "oats", "wheat", "grain"]},
    "winter grain": {"pack": "farming", "seed": "rye", "gives": "rye", "share": 0.33, "growth": {"spring": 1.0, "summer": 1.0, "autumn": 0.6, "winter": 0.1},
                     "needs_winter": 0.4, "green": "green rye", "yield": 1.0, "hardy": True, "takes": 0.15, "restores": [0.10, 1.0], "straw": True,
                     "names": ["rye", "winter grain"]},
    "legumes": {"pack": "farming", "seed": "beans", "gives": "beans", "share": 0.17, "growth": {"spring": 0.8, "summer": 1.0, "autumn": 0.4, "winter": 0.0},
                "green": "green beans", "yield": 0.6, "hardy": False, "takes": 0.0, "restores": [0.40, 1.0], "straw": False,
                "names": ["beans", "peas", "legumes"]},
    # flax (u3 §1.2, §1.3; D2-264): sown in a strip of a holding (up to a quarter of a plot, B35) or as a whole plot's crop; pulled,
    # not reaped (engine/strips.py); its straw (kg) for retting and spinning, its seed rippled from it
    "flax": {"pack": "farming", "seed": "flax seed", "gives": "flax", "share": 0.27, "growth": {"spring": 1.0, "summer": 1.0, "autumn": 0.5, "winter": 0.0},
             "green": "flax", "yield": 5.5, "hardy": False, "takes": 0.15, "restores": [0.10, 1.0], "straw": False, "strip": 0.25,
             "seed_kg": 11, "names": ["flax", "linseed"]},
}

CROP_OF = {n: c for c, d in CROPS.items() for n in d["names"]}

TURF = ["meadow", "pasture", "heath", "scrub"]     # ground with turf: seed thrown on it takes poorly (D4-106: PHYSICS farming turf)

# Lore (D4-105): what a family knows from long practice and is never told by the rules: seeded as lines kept for good (D4-64) to
# those it fits, passed on as kept lines are. `to`: "farmers" (the adults of a household, or a person, holding a field). The text
# is made from the data (lore.py). A world turns one off with `lore: {sowing: false}`.
LORE = {"sowing": {"to": "farmers", "pack": "farming"}}

SEED_CROP = {d["seed"]: c for c, d in CROPS.items()}
