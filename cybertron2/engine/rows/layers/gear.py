"""Gear's rows: the wave's goods and gear in real kilograms, each piece's recipe, the lives of what wears and rots, and the rows they
make of the engine's ITEMS and TECHNIQUES. Data only. Gear (engine/features/gear) reads them, and its interface carries them; they
stay in the rows registry because data.py joins them while it loads, and reaching them through gear's interface would make data.py
a party to the cycle gear's act (acts.py) sits in (DA-24: the rows' move was conditional on that)."""

# ---------------------------------------------------------------------------------------------------------------------- data
# Goods and gear of the wave (basis §2; u3 §2.2, §2.3, §10): weight in kg a unit; keeping in real days (D2-289's curve), where it
# keeps less than for ever. `carry`: kg more one carries (basis §5: a creel +5). Packs: the water's gear with the water pack, snares
# with the wild pack's snaring; materials everywhere.
ITEMS = {
    "cord": {"weight": 1, "keep": 2000, "note": "cord, twine or light line, by the kg (basis §2)"},
    "flax": {"weight": 1, "keep": 365, "note": "pulled flax straw, by the kg (u3 §1.2)"},
    "retted flax": {"weight": 1, "keep": 365},
    "flax seed": {"weight": 1, "keep": 2500},
    "bone": {"weight": 1},
    "wicker trap": {"weight": 2.5, "seen": True, "pack": "water"},
    "creel": {"weight": 1, "seen": True, "carry": 5, "pack": "water"},
    "basket": {"weight": 1.5, "seen": True},
    "keep box": {"weight": 8, "pack": "water"},
    "hurdle": {"weight": 10},
    "hand line": {"weight": 0.05, "seen": True, "pack": "water"},
    "set line": {"weight": 0.5, "seen": True, "pack": "water"},
    "bone hook": {"weight": 0.005, "pack": "water"},
    "copper hook": {"weight": 0.005, "pack": "water"},
    "snare": {"weight": 0.008, "seen": True, "pack": "wild"},
    "gill net": {"weight": 4, "seen": True, "pack": "water"},
    "dip net": {"weight": 1, "seen": True, "pack": "water"},
    "sack": {"weight": 0.6},
    "salting tub": {"weight": 30},
    "barrel": {"weight": 25},
}

# The recipes (u3 §2.2): each piece's inputs in the handling units (withies a 10 kg bundle, timber a 25 kg load, cord a kg), its
# real hours a piece and its clock (capital: at the world's factor; day: real hours, things used up in a few uses, D2-276), its class
# (simple: everyone knows it; practised, skilled: a craft learned), where it is made. Leather, the frame and the fowling net wait
# (D2-327, D2-318); the spear with the hunting build-out.
RECIPES = {
    "wicker trap": {"label": "making wicker traps", "aliases": ["wicker traps", "make traps", "make wicker traps", "weave traps", "traps"],
                    "inputs": {"withies": 0.45}, "hours": 6, "class": "practised", "pack": "water", "tags": ["fishing", "craft"]},
    "creel": {"label": "making a creel", "hint": "a fish basket on the back", "aliases": ["creels"], "inputs": {"withies": 0.25}, "hours": 6,
              "class": "practised", "pack": "water", "tags": ["fishing", "craft"]},
    "basket": {"label": "making a basket", "aliases": ["baskets"], "inputs": {"withies": 0.3}, "hours": 6, "class": "practised",
               "tags": ["craft"]},
    "keep box": {"label": "making a keep box", "hint": "a wicker box to hold fish alive in the water", "aliases": ["keep boxes"],
                 "inputs": {"withies": 1}, "hours": 9, "class": "practised", "pack": "water", "tags": ["fishing", "craft"]},
    "hurdle": {"label": "making hurdles", "hint": "woven wattle panels", "aliases": ["hurdles", "wattle hurdles"], "inputs": {"withies": 1},
               "hours": 2.8, "class": "practised", "tags": ["craft", "building"]},
    "hand line": {"label": "making a hand line", "aliases": ["hand lines", "a line"], "inputs": {"cord": 0.02, "hooks": {"bone hook": 2, "copper hook": 2}},
                  "hours": 1.5, "class": "simple", "pack": "water", "tags": ["fishing", "craft"]},
    "set lines": {"label": "making a set line", "hint": "a line of about 30 hooks", "gives": "set line", "aliases": ["set line", "a set line", "long line"],
                 "inputs": {"cord": 0.3, "hooks": {"bone hook": 30, "copper hook": 30}}, "hours": 9, "class": "simple", "pack": "water",
                 "tags": ["fishing", "craft"]},
    "bone hook": {"label": "making bone hooks", "aliases": ["bone hooks"], "inputs": {"bone": 0.005}, "hours": 0.4, "clock": "day",
                  "class": "simple", "pack": "water", "tags": ["fishing", "craft"]},
    "copper hook": {"label": "making copper hooks", "aliases": ["copper hooks", "hooks"], "inputs": {"copper": 0.005}, "hours": 0.4,
                    "class": "skilled", "trade": "smith", "at": {"fittings": ["anvil"]}, "pack": "water", "tags": ["fishing", "smithing"]},
    "snares": {"label": "making snares", "hint": "a noose and tether of cord", "gives": "snare", "aliases": ["snare", "make snares", "nooses"],
              "inputs": {"cord": 0.005}, "hours": 0.165, "clock": "day", "class": "simple", "pack": "wild", "tags": ["hunting", "craft"]},
    "gill nets": {"label": "making a gill net", "hint": "netting twine, with sinkers", "gives": "gill net", "aliases": ["gill net", "a gill net", "fish net"],
                 "inputs": {"cord": 1, "stone": 0.1}, "hours": 50, "class": "practised", "at": {"building": True}, "pack": "water",
                 "tags": ["fishing", "craft"]},
    "dip net": {"label": "making a dip net", "hint": "a hoop net on a pole", "aliases": ["dip nets", "hoop net", "hand net"],
                "inputs": {"cord": 0.1, "withies": 0.2}, "hours": 3.5, "class": "practised", "pack": "water", "tags": ["fishing", "craft"]},
    "sack": {"label": "making a sack", "hint": "woven of cord", "aliases": ["sacks"], "inputs": {"cord": 0.6}, "hours": 4, "class": "practised",
             "tags": ["craft"]},
    "salting tub": {"label": "making a salting tub", "hint": "a hollowed log or boards, hooped", "aliases": ["salting tubs", "a tub"],
                    "inputs": {"timber": 2, "withies": 0.1}, "hours": 6, "class": "practised", "tags": ["craft", "food"]},
    "barrel": {"label": "making a barrel", "hint": "staves and hoops", "aliases": ["barrels"], "inputs": {"timber": 7, "withies": 0.3},
               "hours": 9.5, "class": "skilled", "trade": "cooper", "tags": ["craft"]},
}

# Lives (u3 §3.3; D2-310, D2-329): `count` how a use is counted (nights set, acts of work, used up by the night, or none: it only
# rots); `uses` real uses (nights or acts), converted by the clock; `rot` (wet, dry) in world years, or None for no rot; `mend` the
# mending's own inputs a piece where they are not a tenth of the making's; `torn` a used-up thing's chance a night set of being lost.
LIVES = {
    "wicker trap": {"count": "nights", "uses": 228, "rot": (2.0, 5.0), "mends": True},           # 20 nights set (real 200 to 300)
    "gill net": {"count": "nights", "uses": 285, "rot": (0.5, 5.0), "mends": True},              # 25 set; about 16 nights in the
                                                                                                 # water until barking (D2-329)
    "set line": {"count": "nights", "uses": 68, "rot": (0.5, 5.0), "mends": True,               # 6 nights set (real 50 to 100)
                 "mend": {"cord": 0.03, "hooks": {"bone hook": 15, "copper hook": 15}}},          # its cord as the nets' (D2-329)
    "hand line": {"count": "acts", "uses": 56, "rot": (None, 2.0), "mends": True, "mend": {"hooks": {"bone hook": 1, "copper hook": 1}}},
    "fishing rod": {"count": "acts", "uses": 210, "rot": (None, 3.0), "mends": False},          # 14 acts at 1/15, remade
    "dip net": {"count": "acts", "uses": 175, "rot": (None, 2.0), "mends": True},
    "snare": {"count": "used", "torn": 1 / 6},                                                 # lost or torn 1 in 6 a night set
    "creel": {"count": None, "rot": (None, 4.0)},
    "basket": {"count": None, "rot": (None, 2.0)},
    "pack": {"count": None, "rot": (None, 2.5)},
    "keep box": {"count": None, "rot": (2.0, 5.0)},
    "hurdle": {"count": None, "rot": (None, 7.0)},
    "sack": {"count": None, "rot": (None, 3.0)},
    "salting tub": {"count": None, "rot": (None, 5.0)},
    "barrel": {"count": None, "rot": (None, 10.0)},
}
# the older engine's tools on their wear map, their lives converted (D2-310): real uses in acts at the capital factor (u3 §3.3: at
# 1/7 a crude tool 40, a copper tool 140, a crude weapon 14, a harness 100; the plough 18 plots at every stage); nights slept at the
# calendar's (a bedroll and a tent 30 nights)
TOOL_LIVES = {"crude tool": ("acts", 280), "copper tool": ("acts", 980), "crude weapon": ("acts", 98), "harness": ("acts", 700),
              "wooden plough": ("fixed", 18), "bedroll": ("nights", 342), "tent": ("nights", 342)}
MEND = {"share": 0.1, "uses": 0.5, "units": 0.2}           # a tenth of the materials, half the uses back, a fifth of the units
PIECED = tuple(k for k, v in LIVES.items() if v.get("count") != "used")     # snares are a count, used up; the rest are pieces
SET_GEAR = {"trap in water": "wicker trap", "gill net": "gill net", "set line": "set line", "snare": "snare"}   # a set method's gear
SET_MOST = {"wicker trap": 6, "snare": 25, "gill net": 1, "set line": 1}       # one setting lays at most (u2 §3; D2-264)


def _keep_spoil(d) -> float:
    n = min(float(d), 2.0) + max(0.0, float(d) - 2.0) / 11.4                    # the keeping curve (D2-289), as data.base_spoil
    return round(1.0 - 0.75 ** (1.0 / n), 4)


def item_rows() -> dict:
    """The wave's goods and gear as rows of the engine's ITEMS (data.py adds them)."""
    out = {}
    for k, v in ITEMS.items():
        row = {"weight": v["weight"], "food": 0.0, "spoil": _keep_spoil(v["keep"]) if v.get("keep") else 0.0}
        for f in ("seen", "carry", "pack"):
            if f in v:
                row[f] = v[f]
        out[k] = row
    return out


def technique_rows() -> dict:
    """The recipes as rows of the engine's TECHNIQUES, and the mending act (data.py writes them)."""
    techniques = {}
    for k, r in RECIPES.items():
        row = {"verb": "make", "label": r["label"], "aliases": list(r.get("aliases", [])), "basic": r["class"] == "simple",
               "inputs": dict(r["inputs"]), "units": 1, "gives": {r.get("gives", k): 1}, "tags": list(r.get("tags", ["craft"])),
               "hours": r["hours"], "clock": r.get("clock", "capital"), "class": r["class"]}
        for f in ("pack", "trade", "at", "hint", "requires"):
            if f in r:
                row[f] = r[f]
        techniques[k] = row
    mended = [plural(i) for i, x in sorted(LIVES.items()) if x.get("mends")]      # what mends and what is made again, from LIVES
    remade = [plural(i) for i, x in sorted(LIVES.items()) if x.get("count") and not x.get("mends")]   # the taking gear that wears out
    techniques["mend gear"] = {"verb": "make", "label": "mending gear", "basic": True,                 # and is made again (W-111: rods
                                                                                                       # read as lines, mended)
                               "hint": ", ".join(mended) + ("; " + " and ".join(remade) + " are made again, not mended" if remade else ""),
                               "aliases": ["mend", "mend traps", "mend the traps", "mend nets", "mend the net", "mend the nets", "mend lines"],
                               "mend_gear": True, "units": 1, "gives": "", "inputs": {}, "tags": ["craft", "fishing"],
                               "does": "mend the worn gear in your hands, one kind an act: half its full uses back, a tenth of its "
                                       "materials a piece",
                               "args": [{"key": "item", "is": "the gear to mend (else the most worn in your hands)", "req": False,
                                         "opts": {}, "who": []}]}
    return techniques


def plural(item) -> str:
    return {"gill net": "gill nets", "dip net": "dip nets", "set line": "set lines", "hand line": "hand lines", "keep box": "keep boxes",
            "salting tub": "salting tubs", "fishing rod": "fishing rods", "bone hook": "bone hooks", "copper hook": "copper hooks",
            "wicker trap": "wicker traps", "snare": "snares"}.get(item, item + "s")
