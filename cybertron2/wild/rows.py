"""The wild layer's rows in the shared tables (W-112: moved from engine/data.py into the package; data.py joins them through the
`rows` slot, packages.py). They are on only in a world with the `wild` pack (each row's `pack`)."""
from __future__ import annotations

ITEMS = {
    "hen": {"weight": 2, "food": 0.0, "spoil": 0.0, "pack": ["wild", "farming"]},
    "cat": {"weight": 3.5, "food": 0.0, "spoil": 0.0, "pack": "wild"},   # a cat in a store keeps the mice down (D2-206; brief 2 K1)   # kept hens in a house's store: they lay (wild_layer.md, wave 2)
    # a kg of eggs in shell (wild.EGG_KG an egg, D2-258): 0.6 kept under D2-259 (+19% of FDC's 0.50, borderline)
    "egg": {"weight": 1, "food": 0.6, "spoil": 0.05, "cook": True, "raw": 0.5, "pack": "wild"},
    # wild plants' goods (wild_plants.md §2, D2-200): fresh ones spoil fast, nuts keep for months; acorns are bitter until leached
    # the wild plants: a kg as gathered (in shell, unleached), on FDC SR Legacy (02zzu_lookup.md, D2-258); the raw values at the
    # game's raw/cooked ratio (a design factor, kept)
    "greens": {"weight": 1, "food": 0.098, "spoil": 0.3, "pack": "wild"},                                     # nettles and dock, 22 to 42 kcal
    "roots": {"weight": 1, "food": 0.263, "spoil": 0.05, "cook": True, "raw": 0.13, "pack": "wild"},          # on SR proxies (parsnip, burdock, salsify)
    "mushrooms": {"weight": 1, "food": 0.107, "spoil": 0.3, "cook": True, "raw": 0.053, "pack": "wild"},
    "watercress": {"weight": 1, "food": 0.041, "spoil": 0.3, "pack": "wild"},                                 # 11 kcal: water
    "samphire": {"weight": 1, "food": 0.061, "spoil": 0.2, "cook": True, "raw": 0.049, "pack": "wild"},       # on an SR proxy (purslane)
    "berries": {"weight": 1, "food": 0.167, "spoil": 0.25, "pack": "wild"},
    "hedge fruit": {"weight": 1, "food": 0.33, "spoil": 0.03, "cook": True, "raw": 0.165, "pack": "wild"},
    "hazel nuts": {"weight": 1, "food": 1.03, "spoil": 0.004, "pack": "wild"},                                # in shell: the kernel 0.41
    "beech nuts": {"weight": 1, "food": 1.2, "spoil": 0.006, "pack": "wild"},                                 # kept: -15% of FDC's 1.41
    # raw acorns: FDC's 0.96 x 0.035, a design factor for the tannin (inedible unleached), so leaching is the way in (02zzu)
    "acorns": {"weight": 1, "food": 0.034, "spoil": 0.01, "pack": "wild"},
    "acorn meal": {"weight": 1, "food": 1.0, "spoil": 0.02, "cook": True, "raw": 0.3, "pack": "wild"},       # kept: -18% of 1.22 (borderline)
    "antler": {"weight": 1.5, "food": 0.0, "spoil": 0.0, "pack": "wild"},   # a cast antler: horn for handles and combs
    "beaver pelt": {"weight": 0.7, "food": 0.0, "spoil": 0.0, "pack": "wild"},   # a fine fur for trade
    "clappers": {"weight": 0.5, "food": 0.0, "spoil": 0.0, "pack": "wild"},
    "horn": {"weight": 0.5, "food": 0.0, "spoil": 0.0, "pack": "wild"},
    "castoreum": {"weight": 0.2, "food": 0.0, "spoil": 0.0, "pack": "wild"},   # the beaver's scent glands: a physician's good
}

FITTINGS = {
    "owl hole": {"label": "an owl hole", "about": "a gap left high in a barn's gable", "materials": {"timber": 0.1}, "units": 1, "basic": True,
                 "spaces": 0, "pack": "wild", "does": "a way in for a barn owl, which keeps the mice in the store down", "capital": "fittings", "hours": 2.5},   # brief 2 K1
}


def monuments(_table) -> dict:
    """The fish weir as a monument: its first section's cost, read from the one copy (WATER_WORKS, D2-302)."""
    from cybertron2.engine.data import WATER_WORKS
    WW = WATER_WORKS
    return {
        # a fish weir (brief 5 §3, D2-209; calibrate): a standing work across a river at a water parcel, built by a declared crew
        # (`with`), with a condition (floods and ice wear it, mended like a building) and a gap set open or shut (WATER_WORKS); its
        # materials and units are its first section's in wattle (WATER_WORKS weir: position.first + material.wattle, W-69); built with
        # "structure": timber, the first section is timber and costs the difference more (wild/gear.py)
        "weir": {"label": "a fish weir", "about": "stakes and wattle across the river, wicker traps in its gap",   # its cost: WATER_WORKS (D2-302)
                 "basic": False, "structure": "timber", "site": "river", "crew": 2, "pack": "wild",   # a craft (u2 §6 bug 4)
                 "aliases": ["fish weir", "a weir", "a fish weir", "eel weir", "build a weir", "build weir"],
                 "materials": dict(WW["weir"]["cost"]["first"]["wattle"]["materials"]),   # read from the one copy
                 "units": WW["weir"]["cost"]["first"]["wattle"]["units"], "capital": "weir"},             # (D2-302), never held twice
    }


TECHNIQUES = {
    "gather wild food": {"verb": "gather", "label": "gathering wild food", "world": "what is in season where you are: greens, berries, nuts, fungi, roots",
                         "aliases": ["forage", "foraging", "gather food", "gather", "pick", "gather nuts", "gather berries", "gather mushrooms",
                                     "gather acorns", "pick berries", "pick mushrooms"], "basic": True, "pack": "wild",
                         "at": {"covers": ["forest", "meadow", "pasture", "scrub", "heath", "moor", "fen", "saltmarsh"]}, "draws": "wild plants",
                         "yield": {"kind": "wild_forage", "base": 1.2}, "units": 1, "gives": "", "tags": ["food"], "does": "gathering the wild food there is where you are"},
    "make clappers": {"verb": "make", "label": "making clappers for scaring beasts off a field", "hint": "two boards on a cord", "basic": True, "pack": "wild",
                      "aliases": ["clappers", "make a clapper"], "inputs": {"timber": 0.04}, "units": 1, "gives": {"clappers": 1}, "tags": ["farming"]},   # two boards, 1 kg
    "make a horn": {"verb": "make", "label": "making a horn to blow from a cast antler's base", "basic": True, "pack": "wild",
                    "aliases": ["horn", "make horn"], "inputs": {"antler": 1}, "units": 2, "gives": {"horn": 1}, "tags": ["farming"]},
    "leach acorns": {"verb": "make", "label": "boiling acorns in changes of water at a hearth till the bitterness is gone", "basic": True,
                     "aliases": ["leach", "leaching acorns", "acorn meal"], "pack": "wild", "at": {"fittings": ["hearth"]},
                     "inputs": {"acorns": 3}, "units": 1, "gives": {"acorn meal": 2}, "tags": ["food", "cooking"], "batch": True},
    "burn the stubble": {"verb": "work", "label": "burning the stubble after the harvest", "basic": True, "pack": ["wild", "farming"],
                         "aliases": ["burn stubble", "fire the stubble"], "at": {"covers": ["field"]}, "draws": "guard",
                         "yield": {"kind": "wild_guard", "load": "slugs", "cut": 0.3, "days": 16, "thin": {"slugs": 0.3},
                                   "done": "You burned off the stubble in {place}."}, "units": 2, "gives": "", "tags": ["farming"]},
    "range: near": {"verb": "modifier", "label": "hunting on the village's own land", "aliases": [], "basic": True, "pack": "wild",
                     "modifies": ["gather:hunt the wild", "gather:stalk", "gather:hunting drive", "gather:snare", "gather:net", "gather:den work", "gather:trap in water"],
                     "key": "range", "value": "near", "untaught": "tryable", "changes": {"range": "near", "units": 0}, "units": 0,
                     "gives": "", "tags": ["hunting"], "does": "on the village's own land"},
    "range: the wood around": {"verb": "modifier", "label": "hunting out through the woods and wastes around", "hint": "about 2.5 km", "aliases": [], "basic": True, "pack": "wild",
                     "modifies": ["gather:hunt the wild", "gather:stalk", "gather:hunting drive", "gather:snare", "gather:net", "gather:den work", "gather:trap in water"],
                     "key": "range", "value": "the wood around", "untaught": "tryable", "changes": {"range": "the wood around", "units": 1}, "units": 1,
                     "gives": "", "tags": ["hunting"], "does": "out through the woods and wastes around (about 2.5 km)"},
    "range: far": {"verb": "modifier", "label": "hunting far out into the wild land beyond", "hint": "a long day", "aliases": [], "basic": True, "pack": "wild",
                     "modifies": ["gather:hunt the wild", "gather:stalk", "gather:hunting drive", "gather:snare", "gather:net", "gather:den work", "gather:trap in water"],
                     "key": "range", "value": "far", "untaught": "tryable", "changes": {"range": "far", "units": 3}, "units": 3,
                     "gives": "", "tags": ["hunting"], "does": "far out into the wild land beyond, a long day"},
    "hunt with": {"verb": "modifier", "label": "hunting in another's party: name who leads; you go their way, to their place and range, after what they are after", "aliases": [], "basic": True, "pack": "wild",
                  "modifies": ["gather:hunt the wild", "gather:stalk", "gather:hunting drive", "gather:net"], "key": "with", "value": "*", "changes": {}, "units": 0, "gives": "", "tags": ["hunting"], "takes": "who leads", "does": "in another's party: you go their way, to their place and range, after what they are after"},   # brief 4b §3.1
    "hunt alone": {"verb": "modifier", "label": "hunting alone: no one joins your hunt", "hint": "others may join it unless you say so", "aliases": [], "basic": True, "pack": "wild",
                   "modifies": ["gather:hunt the wild", "gather:stalk", "gather:hunting drive", "gather:net"], "key": "alone", "value": "*", "changes": {}, "units": 0, "gives": "", "tags": ["hunting"], "takes": "true", "does": "no one joins your hunt (others may, unless you say so)"},
    "hunt only with": {"verb": "modifier", "label": "taking into your hunting party only those you name", "aliases": [], "basic": True, "pack": "wild",
                       "modifies": ["gather:hunt the wild", "gather:stalk", "gather:hunting drive", "gather:net"], "key": "only", "value": "*", "changes": {}, "units": 0, "gives": "", "tags": ["hunting"], "takes": "[the people you take]", "does": "only those you name join your party"},
    "looking for": {"verb": "modifier", "label": "looking for one thing in particular: name it, a kind or a sort", "world": "boar, deer, hares, fowl, small game", "aliases": [], "basic": True, "pack": "wild",
                    "modifies": ["gather:hunt the wild", "gather:stalk", "gather:hunting drive", "gather:snare", "gather:net", "gather:den work", "gather:trap in water",
                                 "gather:gather wild food", "work:guard the field", "work:pest work"],
                    "key": "looking for", "value": "*", "untaught": "tryable", "changes": {}, "units": 0, "gives": "", "tags": ["hunting"], "does": "looking for one thing in particular", "takes": "a kind or a sort"},
    "lead on the hunt": {"verb": "modifier", "label": "leading a pack ox on the hunt, to carry the kill home", "requires": "an ox here, a harness in hand",
                         "basic": True, "pack": "wild", "aliases": [],
                         "modifies": ["gather:hunt the wild", "gather:stalk", "gather:hunting drive"], "key": "lead", "value": "*",
                         "changes": {"units": 1, "lead": True}, "units": 1, "gives": "", "tags": ["hunting", "animals"], "takes": "the ox", "does": "a pack ox carries the kill home (an ox here, a harness in hand)"},   # brief 4b §3.2
}


def methods(_table) -> dict:
    """The wild methods (D2-204; methods.py): general rows whose take tables come from the kinds' traits."""
    from cybertron2.engine.data import RESOURCES
    from cybertron2.wild import methods as MT
    return MT.technique_rows(RESOURCES)


def kinds(_table) -> dict:
    """The wild kinds (wild_layer.md §3.2, D2-199): RESOURCES rows with population fields."""
    from cybertron2.wild import kinds as KD
    return KD.rows()


def plants(_table) -> dict:
    """The wild plants (D2-200) as RESOURCES rows."""
    from cybertron2.wild import plants as PL
    return {k: {"renewal": "seasonal", "pack": "wild", "plant": True, "low": f"{{name}} has been picked over: few {v['words']} left",
                "high": f"{{name}} is thick with {v['words']}"} for k, v in PL.PLANTS.items()}
