"""The stores' rows: goods by what they meet, spaces, containers, their items, fittings and techniques, and the fields they set on the engine's goods and fittings (moved from stores.py: data.py joins them without importing the feature)."""

# ---------------------------------------------------------------------------------------------------------------------- data
# The goods by what they meet (u5 §3; wave1 §2.3, est.)
GRAINS = ("grain", "rye", "beans")                                                          # a granary's goods; "grain" in a book
DRY = GRAINS + ("meal", "flour", "salt", "bread")                                 # floor damp x2, x1.5 in sacks or baskets
CURED = ("dried fish", "dried meat", "smoked fish", "smoked meat", "hard-cured fish", "hard-cured meat")   # floor damp x3, x1.5 baskets
SALTED = ("salt fish", "salt meat")                                                          # out of brine x1.5
FLIES = ("fish", "meat", "smoking fish", "smoking meat", "drying fish", "drying meat", "cheese")   # flies in the warm season x1.5
WARM = ("fish", "meat", "milk", "cheese", "egg")                                             # the warm season, removed by a cellar
ROOTS = ("roots",)                                                                            # the heap x1.5 loose; frost x3
NUTS = ("hazel nuts", "beech nuts", "acorns", "acorn meal")
FRUIT = ("hedge fruit", "berries")
# what the wild kinds take from stores (u5 §5: ITEMS `vermin`, in place of wild.DRY_STORES)
VERMIN = DRY + NUTS + ROOTS + ("cheese", "egg") + CURED + SALTED
PENALTY = {"floor damp": {"dry": 2.0, "cured": 3.0}, "flies": 1.5, "brine": 1.5, "heap": 1.5, "frost": 3.0, "in hand": 1.5}

# Spaces (u5 §1): `holds` kg (`by`: a space of the building's footprint, of the fitting's own floor, of the whole floor), what goods
# it takes (`suits`: None any), what it removes (`removes`) and adds (`adds`), its vermin factor (`vermin`). The loose floor of a
# ground-floor room and of an upper storey are spaces of their own; the door pile is outside (wild._left_out, at 1.5).
SPACES = {
    "granary": {"holds": 400, "by": "space", "suits": GRAINS, "removes": ("floor damp",), "vermin": 0.6,
                "words": "on the granary floor"},
    "cellar": {"holds": 30, "by": "footprint", "suits": None, "removes": ("warm", "frost"), "adds": ("cellar damp",), "vermin": 1.0,
               "words": "in the cellar"},
    "bins": {"holds": 300, "by": None, "suits": DRY + NUTS + CURED, "removes": ("floor damp",), "vermin": {"rats": 0.5, "mice": 0.4},
             "words": "in the bins"},
    "smoke loft": {"holds": 40, "by": "floor", "suits": CURED + SALTED, "removes": ("floor damp", "flies"), "vermin": 0.3,
                   "words": "hung in the smoke loft"},
    "woodshed": {"holds": 9600, "by": None, "suits": ("timber", "firewood", "charcoal"), "removes": ("rain",), "vermin": 0.0,
                 "words": "in the woodshed"},
    "vault": {"holds": 30, "by": "space", "suits": None, "removes": ("fire",), "vermin": 1.0, "words": "in the vault"},
    "upper floor": {"holds": 30, "by": None, "suits": None, "removes": ("floor damp",), "vermin": 1.0, "words": "on the upper floor"},
    "floor": {"holds": 30, "by": None, "suits": None, "removes": (), "vermin": 1.0, "words": "loose on the floor"},
}
SPACE_ORDER = ("granary", "cellar", "bins", "smoke loft", "woodshed", "vault")

# Containers (u5 §2): counted goods of a building's store, each taking floor (`per_space` to a space), holding some goods up to its
# kg, removing named risks (`half`: floor damp at x1.5 in place of x2 or x3), its exposure to rats and mice; lives and making are
# u3's (gear.py: rot by the year)
CONTAINERS = {
    "sack": {"holds": 50, "per_space": 12, "suits": DRY + NUTS, "removes": (), "half": ("floor damp",), "vermin": {"rats": 0.8, "mice": 0.7}},
    "basket": {"holds": 25, "per_space": 10, "suits": ROOTS + NUTS + FRUIT + ("egg", "cheese") + CURED, "removes": ("heap",),
               "half": ("floor damp",), "vermin": {"rats": 0.8, "mice": 0.7}},
    "chest": {"holds": 400, "per_space": 1, "suits": DRY + NUTS + CURED, "removes": ("floor damp",), "vermin": {"rats": 0.2, "mice": 0.15}},
    "salting tub": {"holds": 120, "per_space": 3, "suits": SALTED, "removes": ("brine", "flies"), "vermin": {"rats": 0.05, "mice": 0.05}},
    "barrel": {"holds": 120, "per_space": 4, "suits": SALTED + DRY, "removes": ("brine", "flies", "floor damp"),
               "vermin": {"rats": 0.05, "mice": 0.05}},
}
CONTAINER_ORDER = ("salting tub", "barrel", "chest", "basket", "sack")
WORDS = {"sack": ("sack", "sacks"), "basket": ("basket", "baskets"), "chest": ("the chest", "chests"),
         "salting tub": ("the salting tub", "salting tubs"), "barrel": ("a barrel", "barrels")}

# the new goods and the smoke loft (u5 §1, §2): a chest made by a carpenter of 4 timber (wave1 §3.3; its making is u3's to price)
ITEMS = {"chest": {"weight": 40, "food": 0.0, "spoil": 0.0}}
FITTINGS = {
    "smoke loft": {"label": "a smoke loft", "about": "hooks in the roof over the hearth", "materials": {"timber": 2}, "units": 1, "basic": True,
                   "spaces": 0, "needs": "hearth", "capital": "fittings", "hours": 4, "does": "hooks in the roof over the hearth: cured, salt and dried goods hung out of the "
                   "damp and the flies (40 kg a space of the room's floor)"},
}
TECHNIQUES = {
    "chest": {"verb": "make", "label": "making a chest", "hint": "an ark of boards", "aliases": ["chests", "an ark", "make a chest"], "basic": False,
              "trade": "carpenter", "inputs": {"timber": 4}, "units": 2, "gives": {"chest": 1}, "tags": ["craft"]},
}
# vermin's sudden illness (u5 §6; G11): the adult's chance x (1 + `most` x min(1, rats a km2 / `rats`) x the household's exposure)
ILLNESS = {"most": 2.0, "rats": 1200.0}   # D5-15 (Zach, 28 Nov; Q-108): scaled to the worlds' own densities (290 to 430 a km2 at every
                                          # home), x1.3 at a store's usual exposure, so keeping rats down matters; was 120 (x1.9 to x3
                                          # everywhere from night 1); D2-149's base kept


def item_fields(items) -> dict:
    """The stores' fields on the goods (data.py sets them): what vermin take, and what a container holds."""
    out = {}
    for k in VERMIN:
        if k in items:
            out.setdefault(k, {})["vermin"] = True
    for k, v in CONTAINERS.items():
        if k in items:
            out.setdefault(k, {})["container"] = {"holds_kg": v["holds"], "per_space": v["per_space"]}
    return out


def fitting_fields(fittings) -> dict:
    """The stores' fields on the fittings that are spaces (data.py sets them; None drops a field)."""
    out = {}
    for k, v in SPACES.items():
        if k in fittings:
            out[k] = {"spoil": None,                                    # no store slows a food below its base (D2-272)
                      "holds": {"kg": v["holds"]}, **({"by": v["by"]} if v["by"] in ("footprint", "space", "floor") else {})}
    return out
