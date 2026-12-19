"""The third bicultural worlds, a ladder (docs/cybertron2/proposals/bicultural_world_3.md; W-226): Twinmere (small, 16 founders),
Fairwater (medium, 32) and Wealdmarch (large, 64), built on Marchwater's maker (make_bicultural, on make_mono_worlds' pipeline)
for the v0.1.2 engine.

What is common to the ladder: the two peoples are mirror images (the same trades, land and stores, two chokepoints each); every
household holds a garden field and its seed beside its trade; every household starts with a young couple, and the young come of
age in steps; within a people the unpartnered are as many women as men, a day apart at most; every household and its people is
known to all (the world's `peoples`, D5-32); the goal is D5-16's.

    python3 cybertron2/specs/make_bicultural3.py twinmere|fairwater|wealdmarch [seed] [model_ash model_reed]
"""
from __future__ import annotations

import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
from cybertron2.specs import make_bicultural as MB  # noqa: E402
from cybertron2.specs.mono_design import M  # noqa: E402
from cybertron2.specs.peoples_design import R, fit  # noqa: E402
from cybertron2.engine.data import ITEMS  # noqa: E402

MM = MB.MM
D = MM.D

# ------------------------------------------------------------------------------------------------ the trades (common to the ladder)
TRADES = {   # livelihoods (the first the household's own; "farmer" second: the garden) and the experts' bands (livelihoods.ROWS)
    "farmers": {"livelihoods": ["farmer"], "experts": ["ploughman", "seed_and_harvest"]},
    "herders": {"livelihoods": ["herder", "farmer"], "experts": ["dairy", "stock"]},
    "herder-fishers": {"livelihoods": ["herder", "fisher", "farmer"], "experts": ["dairy", "traps_and_runs"]},
    "millers": {"livelihoods": ["miller", "farmer"], "experts": ["the_mill", "the_oven"]},
    "smiths": {"livelihoods": ["smith", "farmer"], "experts": ["smelting", "mining_and_charcoal"]},
    "fishers": {"livelihoods": ["fisher", "cord and nets", "farmer"], "experts": ["weir_and_nets", "traps_and_runs", "keeping"]},
    "foresters": {"livelihoods": ["woodsman", "hunter", "farmer"], "experts": ["charcoal", "stalking"]},
    "builders": {"livelihoods": ["builder", "farmer"], "experts": ["mason", "wright"]},
    "salters": {"livelihoods": ["fisher", "basket maker", "farmer"], "experts": ["hand_rod_dressing", "keeping"]},
    "hunters": {"livelihoods": ["hunter", "woodsman", "farmer"], "experts": ["stalking", "snares"]},
}
FOOD_OF = {"herders": "cheese", "herder-fishers": "cheese", "fishers": "smoked fish", "foresters": "dried meat", "hunters": "dried meat",
           "salters": "smoked fish"}
GARDEN = 2                       # plots of field a household that is not the farmers holds: its garden (with its seed in store)
FARM = 4                         # plots the farmers hold at the least
ORE = 6                          # copper ore a smith holds at the start: enough for a smelt at capable (mechanics.md: 4.2 to 5.4)
COIN = 12                        # copper coin in each house at the start (a reason for the market; money_and_markets.md)
MARKET_EVERY = 4
FOOD_DAYS = 20                   # meals a person in each house's store at the start, beyond its seed (the first harvest about day 10-16;
                                 # 30 tried and put back: a larger store only delays when a household must find food, Zach 14 Dec, D5-35)
BALANCE = 0.85                   # a mirrored village's capacity at good work against its mirror's: reported, not required (D5-35:
                                 # the paired runs control for a world that favours one people)

GOAL = MB.GOAL                   # D5-16: unchanged


# ------------------------------------------------------------------------------------------------ the worlds
def _f(name, sex, age, partner=None):
    return (name, sex, age, partner)


WORLDS = {}

WORLDS["twinmere"] = {
    "mirror": [("Westmere", "Eastmere")],
    "key": "B3S", "title": "Twinmere: two mixed villages a day apart, a people's farmers in one and its herder-fishers in the other",
    "summary": "The ladder's small world, for tests: 16 founders, four households, two of each people; each village holds one "
               "people's farmers and the other's herder-fishers; the Ash keep the mill, the Reed the brine spring.",
    "places": [
        M("Westmere", -0.5, 0, "farmland", "rich", ["grass", "wood", "fish"], "home:A", room=4),
        M("Eastmere", 0.5, 0, "farmland", "rich", ["grass", "wood", "fish", "runs", "mill site"], "home:B", room=4),
        M("Oakholt", 0, 0.87, "old forest", "fair", ["wood", "game"], room=1, known=True, note="deer, boar, wolves"),
        M("Longmere", 0, -0.87, "lake", "fair", ["fish", "grass"], room=2, known=True),
        M("Westvale", -1.5, 0, "rich vale", "rich", ["grass"], room=6, known=True),
        M("Eastvale", 1.5, 0, "rich vale", "rich", ["grass"], room=6, known=True),
    ],
    "roads": [R("Westmere", "Eastmere", 1), R("Westmere", "Oakholt", 1), R("Eastmere", "Oakholt", 1), R("Westmere", "Longmere", 1),
              R("Eastmere", "Longmere", 1), R("Westmere", "Westvale", 1), R("Eastmere", "Eastvale", 1)],
    "features": [("river", ["Westvale", "Westmere", "Eastmere", "Eastvale"]), ("oldwood", ["Oakholt"])],
    "households": {"Westmere": {"Fielding": ("Ashfolk", "farmers"), "Fisher": ("Reedfolk", "herder-fishers")},
                   "Eastmere": {"Croft": ("Reedfolk", "farmers"), "Hayward": ("Ashfolk", "herder-fishers")}},
    "founders": {
        "Westmere": {"Fielding": [_f("Walter", "m", 28, "Agnes"), _f("Agnes", "f", 25, "Walter"), _f("Hugh", "m", 24), _f("Joan", "f", 17)],
                     "Fisher": [_f("Stephen", "m", 27, "Juliana"), _f("Juliana", "f", 24, "Stephen"), _f("Lettice", "f", 23), _f("Adam", "m", 16)]},
        "Eastmere": {"Croft": [_f("Henry", "m", 28, "Margery"), _f("Margery", "f", 25, "Henry"), _f("John", "m", 24), _f("Rose", "f", 17)],
                     "Hayward": [_f("Thomas", "m", 27, "Sabina"), _f("Sabina", "f", 24, "Thomas"), _f("Maud", "f", 23), _f("Roger", "m", 16)]}},
    "siblings": [("Walter", "Hugh"), ("Agnes", "Joan"), ("Stephen", "Lettice"), ("Juliana", "Adam"), ("Henry", "John"), ("Margery", "Rose"),
                 ("Thomas", "Maud"), ("Sabina", "Roger")],
    "mill": "Hayward", "forge": None, "brine": ("Westmere", "Fisher"), "weir": None, "market": "Westmere", "track": [("Westmere", "Eastmere")],
    "crafts": {
        "Thomas": {"mill": "capable", "water mill": "capable", "oven bread": "rough", "cheese": "capable"},
        "Sabina": {"oven bread": "capable", "cheese": "rough", "wicker trap": "capable"},
        "Juliana": {"oven bread": "capable", "smoke fish": "rough", "wicker trap": "capable"},
        "Maud": {"mill": "rough", "water mill": "rough", "cheese": "rough"},
        "Stephen": {"boil salt": "capable", "brine pan": "rough", "salt fish": "capable", "salt meat": "rough", "cheese": "capable",
                    "wicker trap": "capable"},
        "Lettice": {"boil salt": "rough", "salt fish": "rough", "cheese": "rough"},
        "Walter": {"select seed": "capable", "ditch": "rough"}, "Henry": {"select seed": "capable", "ditch": "rough"},
        "Hugh": {"stalk": "rough", "wooden plough": "rough"}, "John": {"stalk": "rough", "wooden plough": "rough"},
    },
    "gear": {"Fisher": {"each": {"wicker trap": 2}, "knows": {"trap in water": "capable"}},
             "Hayward": {"each": {"wicker trap": 2}, "knows": {"trap in water": "capable"}},
             "Fielding": {"each": {"snare": 2}, "knows": {"snare": "capable"}}, "Croft": {"each": {"snare": 2}, "knows": {"snare": "capable"}}},
    "valley": [
        "Westmere on the river: the Fieldings farm the best of its fields; the Fishers keep cattle, set traps in the river and boil salt at the brine spring.",
        "Eastmere, a day down the river: the Crofts farm the best of its fields; the Haywards keep cattle and the mill, and set traps in the river.",
        "Oakholt, a day north of both villages, is old forest with deer and boar, and wolves.",
        "Longmere, a day south of both villages, is a lake with fish and wet meadow.",
        "Westvale, a day west of Westmere, and Eastvale, a day east of Eastmere, are rich empty land.",
        f"Market day is on Westmere's green every {MARKET_EVERY}th day: anyone may bring goods to sell and buy.",
    ],
}

WORLDS["fairwater"] = {
    "mirror": [("Ashby", "Reedholme")],
    "key": "B3", "title": "Fairwater: four homes a day apart, each people's farmers and herders at its own village, its crafts in "
                          "two mixed villages",
    "summary": "The ladder's medium world: 32 founders in eight households, four of each people, the peoples mirror images; each people "
               "has one craft household that sells a service and one that makes food: the Ash keep the mill, the wood's smokehouse and "
               "the brine spring, the Reed the forge and the weir; a beaver lodge on a brook in each vale.",
    "shore": {"south": ["Saltmouth"]},
    "places": [
        M("Highcairn", 0, 0.5, "rock hills", "poor", ["seam", "quarry", "grass", "wood", "game"], "home:A", room=2),
        M("Millford", 0, -0.5, "rich vale", "rich", ["grass", "fish", "runs", "mill site", "withies"], "home:B", room=3),
        M("Ashby", -0.866, 0, "farmland", "rich", ["grass", "wood"], "home:C", room=4),
        M("Reedholme", 0.866, 0, "farmland", "rich", ["grass", "wood"], "home:D", room=4),
        M("Westvale", -1.866, 0, "rich vale", "rich", ["grass"], room=6, known=True),
        M("Eastvale", 1.866, 0, "rich vale", "rich", ["grass"], room=6, known=True),
        M("Oakholt", 0, 1.5, "old forest", "fair", ["wood", "game"], room=1, known=True, note="deer, boar, wolves"),
        M("Saltmouth", 0, -1.5, "coast", "fair", ["salt", "fish", "runs"], room=2, known=True, note="a saltmarsh: salt in summer"),
        M("Coppergill", 0, 3.5, "rock hills", "poor", ["seam", "grass"], room=1, known=True, note="a far copper seam"),
    ],
    "roads": [R("Ashby", "Highcairn", 1, True), R("Ashby", "Millford", 1), R("Reedholme", "Highcairn", 1, True), R("Reedholme", "Millford", 1),
              R("Highcairn", "Millford", 1), R("Ashby", "Westvale", 1), R("Reedholme", "Eastvale", 1), R("Highcairn", "Oakholt", 1, True),
              R("Millford", "Saltmouth", 1), R("Oakholt", "Coppergill", 2, True)],
    "features": [("coast", "south"), ("river", ["Oakholt", "Highcairn", "Millford", "Saltmouth"]), ("oldwood", ["Oakholt"]),
                 ("massif", ["Highcairn", "Coppergill"])],
    "households": {"Ashby": {"Fielding": ("Ashfolk", "farmers"), "Hayward": ("Ashfolk", "herders")},
                   "Reedholme": {"Croft": ("Reedfolk", "farmers"), "Cowherd": ("Reedfolk", "herders")},
                   "Millford": {"Miller": ("Ashfolk", "millers"), "Fisher": ("Reedfolk", "fishers")},
                   "Highcairn": {"Smith": ("Reedfolk", "smiths"), "Forester": ("Ashfolk", "foresters")}},
    "founders": {
        "Ashby": {"Fielding": [_f("Walter", "m", 28, "Agnes"), _f("Agnes", "f", 25, "Walter"), _f("Hugh", "m", 24), _f("Joan", "f", 17),
                               _f("Isabel", "f", 12)],
                  "Hayward": [_f("Thomas", "m", 27, "Sabina"), _f("Sabina", "f", 24, "Thomas"), _f("Maud", "f", 23), _f("Roger", "m", 16)]},
        "Reedholme": {"Croft": [_f("Henry", "m", 28, "Margery"), _f("Margery", "f", 25, "Henry"), _f("John", "m", 24), _f("Rose", "f", 17),
                                _f("Kate", "f", 12)],
                      "Cowherd": [_f("Nicholas", "m", 27, "Isolda"), _f("Isolda", "f", 24, "Nicholas"), _f("Lettice", "f", 23), _f("Adam", "m", 16)]},
        "Millford": {"Miller": [_f("Geoffrey", "m", 29, "Emma"), _f("Emma", "f", 26, "Geoffrey"), _f("Alice", "f", 22), _f("Wat", "m", 11)],
                     "Fisher": [_f("Stephen", "m", 29, "Juliana"), _f("Juliana", "f", 26, "Stephen"), _f("Piers", "m", 21), _f("Benet", "m", 11)]},
        "Highcairn": {"Smith": [_f("Ralph", "m", 28, "Edith"), _f("Edith", "f", 25, "Ralph"), _f("Cecily", "f", 22)],
                      "Forester": [_f("Gilbert", "m", 28, "Avice"), _f("Avice", "f", 25, "Gilbert"), _f("Hamo", "m", 21)]}},
    "siblings": [("Walter", "Hugh"), ("Agnes", "Joan"), ("Walter", "Isabel"), ("Thomas", "Maud"), ("Sabina", "Roger"),
                 ("Henry", "John"), ("Margery", "Rose"), ("Henry", "Kate"), ("Nicholas", "Lettice"), ("Isolda", "Adam"),
                 ("Geoffrey", "Alice"), ("Emma", "Wat"), ("Juliana", "Piers"), ("Stephen", "Benet"), ("Edith", "Cecily"), ("Avice", "Hamo")],
    "mill": "Miller", "forge": "Smith", "brine": ("Highcairn", "Forester"), "weir": ("Millford", "Fisher"), "smokehouse": "Forester",
    "lodges": [("Westvale", "Westvale_1"), ("Eastvale", "Eastvale_5")],    # one in each vale, the Ash's and the Reed's side
    "place": [("heronry", "Westvale", "Westvale_1")],                      # the keyed draw gives Eastvale a heronry (seed 3202)
    "market": "Millford", "far": {"copper": "Coppergill"},
    "track": [("Highcairn", "Millford"), ("Ashby", "Millford"), ("Reedholme", "Millford"), ("Millford", "Saltmouth")],
    "crafts": {
        "Ralph": {"mine": "capable", "smelt": "capable", "copper tool": "capable", "copper hook": "capable", "coin": "capable", "charcoal": "rough",
                  "brine pan": "rough"},
        "Edith": {"smelt": "rough", "copper tool": "rough", "coin": "rough", "mine": "rough"},
        "Cecily": {"mine": "rough", "copper hook": "rough", "copper tool": "rough", "quarry": "rough"},
        "Gilbert": {"smoke meat": "capable", "tend the smoke": "capable", "charcoal": "capable", "stalk": "capable", "hunting drive": "capable",
                    "den work": "rough", "barrel": "capable", "chest": "capable", "net": "rough", "break a dam": "rough", "boil salt": "capable",
                    "brine pan": "rough", "salt meat": "capable"},
        "Avice": {"smoke meat": "capable", "tend the smoke": "capable", "stalk": "rough", "tent": "rough", "bedroll": "rough", "boil salt": "rough"},
        "Hamo": {"charcoal": "rough", "stalk": "rough", "barrel": "rough", "boil salt": "rough"},
        "Thomas": {"cheese": "capable", "harness": "capable"}, "Sabina": {"cheese": "rough"}, "Maud": {"cheese": "rough", "harness": "rough"},
        "Nicholas": {"cheese": "capable", "harness": "capable"}, "Isolda": {"cheese": "rough"}, "Lettice": {"cheese": "rough", "harness": "rough"},
        "Stephen": {"wicker trap": "capable", "trap in water": "capable", "hard cure fish": "capable",
                    "gill nets": "capable", "set lines": "capable", "dip net": "capable", "salting tub": "capable", "dress and spin": "capable",
                    "salt fish": "capable"},
        "Juliana": {"gill nets": "rough", "dress and spin": "rough", "pull flax": "capable", "ret flax": "capable",
                    "salt fish": "rough"},
        "Piers": {"wicker trap": "rough", "hard cure fish": "rough", "set lines": "rough"},
        "Geoffrey": {"mill": "capable", "water mill": "capable", "oven bread": "capable", "dress millstones": "capable", "clear the leat": "capable",
                     "handcart": "capable"},
        "Emma": {"oven bread": "capable", "reline oven": "rough", "mill": "rough"},
        "Alice": {"water mill": "rough", "mill": "rough", "oven bread": "rough", "handcart": "rough"},
        "Walter": {"plough": "capable", "select seed": "capable", "ditch": "capable", "wooden plough": "capable", "terrace": "rough"},
        "Agnes": {"select seed": "rough", "ditch": "rough"}, "Hugh": {"plough": "rough", "wall": "rough", "quarry": "rough"},
        "Henry": {"plough": "capable", "select seed": "capable", "ditch": "capable", "wooden plough": "capable", "terrace": "rough"},
        "Margery": {"select seed": "rough", "ditch": "rough"}, "John": {"plough": "rough", "wall": "rough", "quarry": "rough"},
    },
    "gear": {"Forester": {"each": {"crude weapon": 1, "pack": 1, "snare": 4}, "knows": {}, "smokehouse": True},
             "Fisher": {"each": {"wicker trap": 3, "gill net": 1, "set line": 1},
                        "knows": {"trap in water": "capable", "gill net": "capable", "set line": "capable"}},
             "Smith": {"each": {"copper ore": ORE, "snare": 2}, "knows": {"snare": "capable"}},   # a small way to food (D5-35)
             "Hayward": {"each": {"snare": 2}, "knows": {"snare": "capable"}}, "Cowherd": {"each": {"snare": 2}, "knows": {"snare": "capable"}},
             "Miller": {"each": {"fishing rod": 1}, "knows": {"angle": "capable"}}},
    "valley": [
        "Ashby, west of the river: the Fieldings farm its fields with an ox team; the Haywards keep cattle and make cheese.",
        "Reedholme, east of the river: the Crofts farm its fields with an ox team; the Cowherds keep cattle and make cheese.",
        "Millford on the river, a day from Ashby, Reedholme and Highcairn: the Millers keep the mill and the oven; the Fishers keep the weir "
        "and make nets.",
        "Highcairn in the hills, a day from Ashby, Reedholme and Millford: the Smiths work copper from the seam at the forge; the Foresters "
        "burn charcoal, hunt, smoke meat and boil salt at the brine spring.",
        "Oakholt, a day north of Highcairn, is old forest with deer and boar, and wolves; Coppergill, two days beyond it, has a copper seam.",
        "Saltmouth, a day below Millford at the river's mouth, has a saltmarsh that gives salt in summer, and sea fish.",
        "Westvale, a day west of Ashby, and Eastvale, a day east of Reedholme, are rich empty land.",
        "The river road from Highcairn to Saltmouth, and the roads from Ashby and Reedholme to Millford, have tracks for carts.",
        f"Market day is on Millford's green every {MARKET_EVERY}th day: anyone may bring goods to sell and buy.",
    ],
}


WORLDS["wealdmarch"] = {
    "mirror": [("Ashby", "Reedholme"), ("Ashford", "Reedwick")],
    "key": "B3L", "title": "Wealdmarch: eight homes about a river market, each people's farmers, herders and builders in villages of "
                           "its own, its crafts in four mixed villages",
    "summary": "The ladder's large world: 64 founders in sixteen households, eight of each people, the peoples mirror images; the Ash "
               "keep the mill, the wood's smokehouse and the brine spring, the Reed the forge, the weir and the saltmarsh; a far copper seam, a fen "
               "of wildfowl and beavers, an old forest of deer and boar, two empty vales.",
    "shore": {"south": ["Saltmouth"]},
    "places": [
        M("Millford", 0, 0, "rich vale", "rich", ["grass", "fish", "runs", "mill site", "withies"], "home:A", room=3),
        M("Highcairn", 0, 1, "rock hills", "poor", ["seam", "quarry", "grass", "wood", "game"], "home:B", room=2),
        M("Saltmouth", 0, -1, "coast", "fair", ["salt", "fish", "runs", "grass"], "home:C", room=3, note="a saltmarsh: salt in summer"),
        M("Greenwood", 0, 2, "forest", "fair", ["wood", "game", "grass"], "home:D", room=2),
        M("Ashby", -0.866, 0.5, "farmland", "rich", ["grass", "wood"], "home:E", room=4),
        M("Ashford", -0.866, -0.5, "farmland", "rich", ["grass", "wood", "quarry"], "home:F", room=4),
        M("Reedholme", 0.866, 0.5, "farmland", "rich", ["grass", "wood"], "home:G", room=4),
        M("Reedwick", 0.866, -0.5, "farmland", "rich", ["grass", "wood", "quarry"], "home:H", room=4),
        M("Westvale", -1.866, 0, "rich vale", "rich", ["grass"], room=6, known=True),
        M("Eastvale", 1.866, 0, "rich vale", "rich", ["grass"], room=6, known=True),
        M("Oakholt", -0.866, 1.5, "old forest", "fair", ["wood", "game"], room=1, known=True, note="deer, boar, wolves"),
        M("Fowlmere", 0.866, 1.5, "fen", "fair", ["fish", "grass", "withies"], room=1, known=True, note="wildfowl and beavers"),
        M("Coppergill", 0, 4, "rock hills", "poor", ["seam", "grass"], room=1, known=True, note="a far copper seam"),
    ],
    "roads": [R("Millford", "Ashby", 1), R("Millford", "Ashford", 1), R("Millford", "Reedholme", 1), R("Millford", "Reedwick", 1),
              R("Millford", "Highcairn", 1, True), R("Millford", "Saltmouth", 1), R("Ashby", "Ashford", 1), R("Reedholme", "Reedwick", 1),
              R("Ashby", "Highcairn", 1, True), R("Reedholme", "Highcairn", 1, True), R("Ashford", "Saltmouth", 1), R("Reedwick", "Saltmouth", 1),
              R("Highcairn", "Greenwood", 1, True), R("Ashby", "Westvale", 1), R("Ashford", "Westvale", 1), R("Reedholme", "Eastvale", 1),
              R("Reedwick", "Eastvale", 1), R("Ashby", "Oakholt", 1), R("Highcairn", "Oakholt", 1, True), R("Greenwood", "Oakholt", 1),
              R("Reedholme", "Fowlmere", 1), R("Highcairn", "Fowlmere", 1, True), R("Greenwood", "Fowlmere", 1),
              R("Greenwood", "Coppergill", 2, True)],
    "features": [("coast", "south"), ("river", ["Greenwood", "Highcairn", "Millford", "Saltmouth"]), ("oldwood", ["Oakholt"]),
                 ("massif", ["Highcairn", "Coppergill"])],
    "households": {"Ashby": {"Fielding": ("Ashfolk", "farmers"), "Hayward": ("Ashfolk", "herders")},
                   "Ashford": {"Reeve": ("Ashfolk", "farmers"), "Mason": ("Ashfolk", "builders")},
                   "Reedholme": {"Croft": ("Reedfolk", "farmers"), "Cowherd": ("Reedfolk", "herders")},
                   "Reedwick": {"Tiller": ("Reedfolk", "farmers"), "Carpenter": ("Reedfolk", "builders")},
                   "Millford": {"Miller": ("Ashfolk", "millers"), "Fisher": ("Reedfolk", "fishers")},
                   "Highcairn": {"Smith": ("Reedfolk", "smiths"), "Forester": ("Ashfolk", "foresters")},
                   "Saltmouth": {"Angler": ("Reedfolk", "fishers"), "Salter": ("Ashfolk", "salters")},
                   "Greenwood": {"Hunter": ("Ashfolk", "hunters"), "Archer": ("Reedfolk", "hunters")}},
    "founders": {
        "Ashby": {"Fielding": [_f("Walter", "m", 28, "Agnes"), _f("Agnes", "f", 25, "Walter"), _f("Hugh", "m", 24), _f("Joan", "f", 17),
                               _f("Isabel", "f", 12)],
                  "Hayward": [_f("Thomas", "m", 27, "Sabina"), _f("Sabina", "f", 24, "Thomas"), _f("Maud", "f", 23), _f("Roger", "m", 16)]},
        "Ashford": {"Reeve": [_f("Richard", "m", 28, "Alys"), _f("Alys", "f", 25, "Richard"), _f("Simon", "m", 23), _f("Mabel", "f", 14)],
                    "Mason": [_f("Osbert", "m", 29, "Gunilda"), _f("Gunilda", "f", 26, "Osbert"), _f("Ivo", "m", 22), _f("Beatrice", "f", 19)]},
        "Reedholme": {"Croft": [_f("Henry", "m", 28, "Margery"), _f("Margery", "f", 25, "Henry"), _f("John", "m", 24), _f("Rose", "f", 17),
                                _f("Kate", "f", 12)],
                      "Cowherd": [_f("Nicholas", "m", 27, "Isolda"), _f("Isolda", "f", 24, "Nicholas"), _f("Lettice", "f", 23), _f("Adam", "m", 16)]},
        "Reedwick": {"Tiller": [_f("Robert", "m", 28, "Amice"), _f("Amice", "f", 25, "Robert"), _f("Laurence", "m", 23), _f("Petronel", "f", 14)],
                     "Carpenter": [_f("Ranulf", "m", 29, "Hawise"), _f("Hawise", "f", 26, "Ranulf"), _f("Warin", "m", 22),
                                   _f("Christiana", "f", 19)]},
        "Millford": {"Miller": [_f("Geoffrey", "m", 29, "Emma"), _f("Emma", "f", 26, "Geoffrey"), _f("Alice", "f", 22), _f("Wat", "m", 11)],
                     "Fisher": [_f("Stephen", "m", 29, "Juliana"), _f("Juliana", "f", 26, "Stephen"), _f("Piers", "m", 21), _f("Benet", "m", 11)]},
        "Highcairn": {"Smith": [_f("Ralph", "m", 28, "Edith"), _f("Edith", "f", 25, "Ralph"), _f("Cecily", "f", 22)],
                      "Forester": [_f("Gilbert", "m", 28, "Avice"), _f("Avice", "f", 25, "Gilbert"), _f("Hamo", "m", 21)]},
        "Saltmouth": {"Angler": [_f("Martin", "m", 28, "Cristina"), _f("Cristina", "f", 25, "Martin"), _f("Elena", "f", 21), _f("Jocelin", "m", 13)],
                      "Salter": [_f("Bartholomew", "m", 28, "Joanna"), _f("Joanna", "f", 25, "Bartholomew"), _f("Felice", "f", 21),
                                 _f("Clement", "m", 13)]},
        "Greenwood": {"Hunter": [_f("Baldwin", "m", 27, "Eda"), _f("Eda", "f", 24, "Baldwin"), _f("Odo", "m", 20), _f("Ida", "f", 15)],
                      "Archer": [_f("Godfrey", "m", 27, "Matilda"), _f("Matilda", "f", 24, "Godfrey"), _f("Herbert", "m", 20), _f("Ellen", "f", 15)]}},
    "siblings": [("Walter", "Hugh"), ("Agnes", "Joan"), ("Walter", "Isabel"), ("Thomas", "Maud"), ("Sabina", "Roger"),
                 ("Richard", "Simon"), ("Alys", "Mabel"), ("Osbert", "Ivo"), ("Gunilda", "Beatrice"),
                 ("Henry", "John"), ("Margery", "Rose"), ("Henry", "Kate"), ("Nicholas", "Lettice"), ("Isolda", "Adam"),
                 ("Robert", "Laurence"), ("Amice", "Petronel"), ("Ranulf", "Warin"), ("Hawise", "Christiana"),
                 ("Geoffrey", "Alice"), ("Emma", "Wat"), ("Juliana", "Piers"), ("Stephen", "Benet"), ("Edith", "Cecily"), ("Avice", "Hamo"),
                 ("Cristina", "Elena"), ("Martin", "Jocelin"), ("Joanna", "Felice"), ("Bartholomew", "Clement"),
                 ("Baldwin", "Odo"), ("Eda", "Ida"), ("Godfrey", "Herbert"), ("Matilda", "Ellen")],
    "mill": "Miller", "forge": "Smith", "brine": ("Saltmouth", "Salter"), "weir": ("Millford", "Fisher"), "smokehouse": "Forester",
    "saltmarsh": ("Saltmouth", "Angler"), "lodges": [("Fowlmere", "Fowlmere_2")],
    "place": [("rookery", "Ashby", None)],                                 # the keyed draw gives Reedholme a rookery and Ashby none (seed 3303)
    "market": "Millford", "far": {"copper": "Coppergill"},
    "track": [("Highcairn", "Millford"), ("Ashby", "Millford"), ("Ashford", "Millford"), ("Reedholme", "Millford"), ("Reedwick", "Millford"),
              ("Millford", "Saltmouth")],
    "crafts": {
        "Ralph": {"mine": "capable", "smelt": "capable", "copper tool": "capable", "copper hook": "capable", "coin": "capable", "charcoal": "rough",
                  "brine pan": "rough"},
        "Edith": {"smelt": "rough", "copper tool": "rough", "coin": "rough", "mine": "rough"},
        "Cecily": {"mine": "rough", "copper hook": "rough", "copper tool": "rough", "quarry": "rough"},
        "Gilbert": {"smoke meat": "capable", "tend the smoke": "capable", "charcoal": "capable", "stalk": "capable", "barrel": "capable",
                    "chest": "capable"},
        "Avice": {"smoke meat": "capable", "tend the smoke": "capable", "stalk": "rough", "tent": "rough", "bedroll": "rough"},
        "Hamo": {"charcoal": "rough", "stalk": "rough", "barrel": "rough"},
        "Thomas": {"cheese": "capable", "harness": "capable"}, "Sabina": {"cheese": "rough"}, "Maud": {"cheese": "rough", "harness": "rough"},
        "Nicholas": {"cheese": "capable", "harness": "capable"}, "Isolda": {"cheese": "rough"}, "Lettice": {"cheese": "rough", "harness": "rough"},
        "Stephen": {"wicker trap": "capable", "trap in water": "capable", "hard cure fish": "capable", "gill nets": "capable", "set lines": "capable",
                    "dip net": "capable", "dress and spin": "capable", "salt fish": "capable"},
        "Juliana": {"gill nets": "rough", "dress and spin": "rough", "pull flax": "capable", "ret flax": "capable", "salt fish": "rough"},
        "Piers": {"wicker trap": "rough", "hard cure fish": "rough", "set lines": "rough"},
        "Martin": {"wicker trap": "capable", "trap in water": "capable", "hard cure fish": "capable", "gill nets": "capable", "set lines": "capable",
                   "dip net": "capable", "dress and spin": "capable", "smoke fish": "capable"},
        "Cristina": {"gill nets": "rough", "dress and spin": "rough", "pull flax": "capable", "ret flax": "capable", "smoke fish": "rough"},
        "Elena": {"wicker trap": "rough", "set lines": "rough", "creel": "rough"},
        "Bartholomew": {"boil salt": "capable", "brine pan": "capable", "salt fish": "capable", "salt meat": "capable", "salting tub": "capable",
                        "creel": "capable", "basket": "capable"},
        "Joanna": {"boil salt": "rough", "salt fish": "rough", "basket": "rough", "salting tub": "rough"},
        "Felice": {"boil salt": "rough", "creel": "rough"},
        "Geoffrey": {"mill": "capable", "water mill": "capable", "oven bread": "capable", "dress millstones": "capable", "clear the leat": "capable",
                     "handcart": "capable"},
        "Emma": {"oven bread": "capable", "reline oven": "rough", "mill": "rough"},
        "Alice": {"water mill": "rough", "mill": "rough", "oven bread": "rough", "handcart": "rough"},
        "Walter": {"plough": "capable", "select seed": "capable", "ditch": "capable", "wooden plough": "capable", "terrace": "rough"},
        "Agnes": {"select seed": "rough", "ditch": "rough"}, "Hugh": {"plough": "rough", "wall": "rough"},
        "Henry": {"plough": "capable", "select seed": "capable", "ditch": "capable", "wooden plough": "capable", "terrace": "rough"},
        "Margery": {"select seed": "rough", "ditch": "rough"}, "John": {"plough": "rough", "wall": "rough"},
        "Richard": {"plough": "capable", "select seed": "capable", "hurdle": "capable", "handcart": "rough"},
        "Alys": {"select seed": "rough", "cheese": "rough"}, "Simon": {"plough": "rough", "ditch": "rough"},
        "Robert": {"plough": "capable", "select seed": "capable", "hurdle": "capable", "handcart": "rough"},
        "Amice": {"select seed": "rough", "cheese": "rough"}, "Laurence": {"plough": "rough", "ditch": "rough"},
        "Osbert": {"quarry": "capable", "wall": "capable", "medium room": "capable", "hall": "rough", "oven": "rough", "hearth": "capable",
                   "standing stone": "rough"},
        "Gunilda": {"quarry": "rough", "wall": "rough", "hearth": "rough"}, "Ivo": {"quarry": "rough", "medium room": "rough"},
        "Ranulf": {"fell": "capable", "medium room": "capable", "hall": "rough", "handcart": "capable", "wooden plough": "rough",
                   "carved post": "rough", "chest": "capable"},
        "Hawise": {"fell": "rough", "chest": "rough", "hurdle": "rough"}, "Warin": {"medium room": "rough", "handcart": "rough"},
        "Baldwin": {"stalk": "capable", "hunting drive": "capable", "den work": "capable", "net": "rough", "break a dam": "rough", "smoke meat": "rough",
                    "pack": "capable", "bedroll": "rough"},
        "Eda": {"stalk": "rough", "smoke meat": "rough", "tent": "rough"}, "Odo": {"stalk": "rough", "den work": "rough"},
        "Godfrey": {"stalk": "capable", "hunting drive": "capable", "den work": "capable", "net": "rough", "break a dam": "rough", "smoke meat": "rough",
                    "pack": "capable", "bedroll": "rough"},
        "Matilda": {"stalk": "rough", "smoke meat": "rough", "tent": "rough"}, "Herbert": {"stalk": "rough", "den work": "rough"},
    },
    "gear": {"Forester": {"each": {"crude weapon": 1, "pack": 1, "snare": 4}, "knows": {}, "smokehouse": True},
             "Hunter": {"each": {"crude weapon": 1, "pack": 1, "snare": 3}, "knows": {"snare": "capable"}},
             "Archer": {"each": {"crude weapon": 1, "pack": 1, "snare": 3}, "knows": {"snare": "capable"}},
             "Fisher": {"each": {"wicker trap": 3, "gill net": 1, "set line": 1},
                        "knows": {"trap in water": "capable", "gill net": "capable", "set line": "capable"}},
             "Angler": {"each": {"wicker trap": 3, "gill net": 1, "set line": 1},
                        "knows": {"trap in water": "capable", "gill net": "capable", "set line": "capable"}},
             "Salter": {"each": {"wicker trap": 2, "set line": 1}, "knows": {"trap in water": "capable", "set line": "capable"}},
             "Smith": {"each": {"copper ore": ORE, "snare": 2}, "knows": {"snare": "capable"}},   # a small way to food (D5-35)
             "Hayward": {"each": {"snare": 2}, "knows": {"snare": "capable"}}, "Cowherd": {"each": {"snare": 2}, "knows": {"snare": "capable"}},
             "Mason": {"each": {"snare": 2}, "knows": {"snare": "capable"}}, "Carpenter": {"each": {"snare": 2}, "knows": {"snare": "capable"}},
             "Miller": {"each": {"fishing rod": 1}, "knows": {"angle": "capable"}}},
    "valley": [
        "Ashby and Ashford, west of the river: at Ashby the Fieldings farm with an ox team and the Haywards keep cattle and make cheese; at "
        "Ashford the Reeves farm and the Masons quarry and build in stone.",
        "Reedholme and Reedwick, east of the river: at Reedholme the Crofts farm with an ox team and the Cowherds keep cattle and make "
        "cheese; at Reedwick the Tillers farm and the Carpenters fell and build in timber.",
        "Millford on the river, a day from each farm village, from Highcairn and from Saltmouth: the Millers keep the mill and the oven; "
        "the Fishers keep the weir and make nets.",
        "Highcairn in the hills above Millford: the Smiths work copper at the forge; the Foresters burn charcoal, hunt and smoke meat.",
        "Saltmouth, a day below Millford at the river's mouth: the Salters boil salt at the brine spring and cure fish; the Anglers fish "
        "the sea and make nets; a saltmarsh gives salt in summer.",
        "Greenwood, a day above Highcairn in the forest: the Hunters and the Archers hunt deer and boar.",
        "Oakholt, between Ashby, Highcairn and Greenwood, is old forest with deer and boar, and wolves; Fowlmere, between Reedholme, "
        "Highcairn and Greenwood, is a fen with fish, wildfowl and beavers; Coppergill, two days beyond Greenwood, has a copper seam.",
        "Westvale, a day west of Ashby and Ashford, and Eastvale, a day east of Reedholme and Reedwick, are rich empty land.",
        "The roads from every village to Millford, and Millford's road to Saltmouth, have tracks for carts.",
        f"Market day is on Millford's green every {MARKET_EVERY}th day: anyone may bring goods to sell and buy.",
    ],
}

# ------------------------------------------------------------------------------------------------ the build
def _register(name):
    """The design key's tables in the pipeline's registries (mono_design.WORLDS and FEATURES; make_mono_worlds' keyed tables)."""
    w = WORLDS[name]
    key = w["key"]
    design = {"title": w["title"], "summary": w["summary"], "groups": {p["kind"][5:]: p["name"] for p in w["places"] if p["kind"].startswith("home:")},
              "places": copy.deepcopy(w["places"]), "roads": list(w["roads"])}
    if w.get("shore"):
        design["shore"] = w["shore"]
    for p in design["places"]:
        p["room_draft"] = p["room"]
        if p["room"]:
            p["room"] = max(int(p["room"]), D.ROOM_BY_LAND.get((p["land"], p["soil"]), p["room"]))
    D.WORLDS[key] = design
    design["fit_err_km"] = round(fit(design), 1)
    D.FEATURES[key] = list(w["features"])
    MM.FOUNDERS[key] = w["founders"]
    MM.KIN[key] = {}
    MM.SIBLINGS[key] = list(w["siblings"])
    trade = {hh: t for hhs in w["households"].values() for hh, (_, t) in hhs.items()}
    MM.SKILLS[key] = {hh: copy.deepcopy(TRADES[t]) for hh, t in trade.items()}
    for hh, t in trade.items():
        if t in FOOD_OF:
            MM.FOOD[hh] = FOOD_OF[t]
        else:
            MM.FOOD.pop(hh, None)
    if w.get("weir"):
        home, hh = w["weir"]
        MM.WEIR[key] = {"household": hh, "home": home, "sections": ["wattle"], "knows": "capable"}
    MM.GEAR[key] = copy.deepcopy(w.get("gear") or {})
    MM.CRAFTS[key] = copy.deepcopy(w.get("crafts") or {})
    MM.FAR[key] = dict(w.get("far") or {})
    MM.CAP = 10 ** 6                                                      # no seeded line trimmed (D5-19)
    people = {hh: p for hhs in w["households"].values() for hh, (p, _) in hhs.items()}
    MB.KEY = key
    MB.ASH = [hh for hh, p in people.items() if p == "Ashfolk"]
    MB.REED = [hh for hh, p in people.items() if p == "Reedfolk"]
    MB.PEOPLE = people
    MB.NAMES = {h: f"the {h}s" for h in people}
    MB.VALLEY = list(w["valley"])
    MB.VALLEY_PLACES = [p["name"] for p in w["places"] if p["known"] and p["name"] != "Coppergill"] + \
                       [p["name"] for p in w["places"] if p["kind"].startswith("home:")]
    MB.VALLEY_PLACES = sorted(set(MB.VALLEY_PLACES))
    MB.WORLD = name
    MB.LAND = lambda world: world
    MB.HOLDINGS = lambda world: holdings(world, name)
    MB.EXTRA_CHECK = lambda world: far_road_check(world, name) + ladder_check(world, name)
    MB.goals = lambda world: goals(world, name)
    return key


def _home(name, hh):
    return next(h for h, hhs in WORLDS[name]["households"].items() if hh in hhs)


def _trade(name, hh):
    return next(t for hhs in WORLDS[name]["households"].values() for h, (_, t) in hhs.items() if h == hh)


def _plots(world, name, hh):
    """The field plots a household holds or claims at its home."""
    pars = world["nodes"][_home(name, hh)]["parcels"]
    n = sum(int(p.get("size") or 1) for p in pars.values() if p.get("cover") == "field" and p.get("holder") == hh)
    return n + sum(int(c.get("plots") or 0) for c in world.get("claims") or [] if isinstance(c, dict) and c.get("claimant") == hh
                   and isinstance(c.get("thing"), list) and c["thing"][0] == "parcel" and c["thing"][1] in pars
                   and pars[c["thing"][1]].get("cover") == "field")


def _house(world, hh):
    return next(b for b in world["buildings"].values() if b.get("household") == hh and (b.get("fittings") or {}).get("beds"))


def _field_like(world, home, pid, size):
    """A parcel made field for a garden (its land kept), as the generator writes a bare field."""
    p = world["nodes"][home]["parcels"][pid]
    p.update({"cover": "field", "text": "a garden field, dug and fenced with hurdles", "size": size})
    p["state"] = {}
    return p


def holdings(world, name):
    """The ladder's holdings: the chokepoints to their holders (the mill, with an oven; the forge; the brine spring with a salt house;
    the weir; the smokehouse); the farmers FARM plots or more, every other household a garden of GARDEN plots with its seed; the
    herders' herd and a bull each (the peoples mirrored), a cellar and a cat; the plough team only with the farmers; coin in every
    house; tracks; the market day as a custom."""
    w = WORLDS[name]
    made = world.setdefault("made_by_maker", [])
    peoples = MB.PEOPLE
    head = {hh: next(n for n, a in world["agents"].items() if a["household"] == hh) for hh in peoples}
    if w.get("forge"):
        forge = next((b for b in world["buildings"].values() if (b.get("fittings") or {}).get("anvil")), None)
        if forge is None:
            raise MM.DesignRefused(f"no forge (anvil) built at {_home(name, w['forge'])}")
        forge.update({"household": w["forge"], "structure": "stone", "name": "the Smithy", "keeper": head[w["forge"]]})
        forge.setdefault("stock", {}).update({"charcoal": 6})
    if w.get("mill"):
        mill = next((b for b in world["buildings"].values() if (b.get("fittings") or {}).get("water wheel")), None)
        if mill is None:
            raise MM.DesignRefused(f"no mill (water wheel) built at {_home(name, w['mill'])}")
        mill.update({"household": w["mill"], "structure": "stone", "name": "the Mill", "keeper": head[w["mill"]]})
        mill.setdefault("fittings", {})["oven"] = 1
        mill.setdefault("stock", {}).update({"firewood": 30, "stone": 4})
    house = {hh: _house(world, hh) for hh in peoples}
    for b in world["buildings"].values():                                  # forges and mills the generator laid beyond the design's
        if (b.get("fittings") or {}).get("anvil") and b.get("household") not in (w.get("forge"),):
            b["fittings"].pop("anvil", None)
        if (b.get("fittings") or {}).get("water wheel") and b.get("household") not in (w.get("mill"),):
            for k in ("water wheel", "millstones"):
                b["fittings"].pop(k, None)
    for hh in peoples:                                                     # the plough team only with the farmers; a bull each herd
        t = _trade(name, hh)
        for h in (world.get("herds") or {}).values():
            if h.get("holder") != hh:
                continue
            if t != "farmers":
                h["oxen"] = 0
            if t in ("herders", "herder-fishers"):
                h.update({"cows": 5, "in_milk": 3, "young": 2, "bulls": 1})
                h["name"] = f"the {hh} cattle"
        if t != "farmers":
            for b in world["buildings"].values():
                if b.get("household") == hh:
                    for g in ("wooden plough", "harness"):
                        (b.get("stock") or {}).pop(g, None)
        if t in ("herders", "herder-fishers"):
            house[hh].setdefault("fittings", {})["cellar"] = 1
            house[hh].setdefault("stock", {})["cat"] = 1
    world["herds"] = {k: h for k, h in (world.get("herds") or {}).items()
                      if int(h.get("cows", 0)) + int(h.get("oxen", 0)) + int(h.get("bulls", 0)) + int(h.get("young", 0)) > 0}
    for hh in peoples:                                                     # a field the generator gave a household that is not the
        if _trade(name, hh) == "farmers":                                  # farmers, beyond a garden, is let go: open land either
            continue                                                       # people may claim (the garden claimed on it below), and
        pars = world["nodes"][_home(name, hh)]["parcels"]                  # the grain that came with it goes (the peoples mirrored)
        big = [pid for pid, p in pars.items() if p.get("cover") == "field" and p.get("holder") == hh and int(p.get("size") or 1) > GARDEN + 1]
        for pid in big:
            pars[pid].pop("holder")
            st = house[hh].setdefault("stock", {})                         # its seed goes with it; its food stays
            st["grain"] = max(0, int(st.get("grain") or 0) - int(pars[pid].get("size") or 1) * MM.PLOT_SEED)
            made.append(f"{_home(name, hh)}: {pid} ({pars[pid].get('size')} plots) let go by the {hh}s: open field")
    for hh in peoples:                                                     # the land: farmers FARM plots, the rest GARDEN plots
        home = _home(name, hh)
        pars = world["nodes"][home]["parcels"]
        want = FARM if _trade(name, hh) == "farmers" else GARDEN
        held = sum(int(p.get("size") or 1) for p in pars.values() if p.get("holder") == hh and p.get("cover") == "field")
        held += sum(int(c.get("plots") or 0) for c in world.get("claims") or [] if isinstance(c, dict) and c.get("claimant") == hh
                    and isinstance(c.get("thing"), list) and c["thing"][0] == "parcel" and pars.get(c["thing"][1], {}).get("cover") == "field")
        if held >= want:
            continue
        need = want - held
        housed = {b["parcel"] for b in world["buildings"].values()}
        free = sorted((pid for pid, p in pars.items() if p.get("cover") == "field" and not p.get("holder")),
                      key=lambda q: (-int(pars[q].get("size") or 1), q))
        got = None
        if free:
            pid = free[0]
            sz = int(pars[pid].get("size") or 1)
            if sz <= need:
                pars[pid]["holder"] = hh
                got = sz
            else:
                world.setdefault("claims", []).append({"thing": ["parcel", pid], "claimant": hh, "rights": "all", "grounds": "seeded",
                                                       "plots": need})
                got = need
        else:                                                              # its own ground made field (a farmers' field is never split:
            cand = sorted((pid for pid, p in pars.items() if p.get("cover") in ("pasture", "scrub", "meadow", "heath") and pid not in housed
                           and not p.get("holder") and int(p.get("size") or 1) >= 1), key=lambda q: (pars[q].get("cover") == "meadow",
                                                                                                      abs(int(pars[q].get("size") or 1) - need), q))
            if not cand:                                                   # the field check counts held parcels)
                raise MM.DesignRefused(f"{home}: no ground for the {hh}s' {want} plots of field")
            pid = cand[0]
            sz = int(pars[pid].get("size") or 1)
            _field_like(world, home, pid, sz)
            pars[pid]["holder"] = hh
            got = sz
            made.append(f"{home}: {pid} made field, the {hh}s' ({sz} plots)")
        st = house[hh].setdefault("stock", {})
        st["grain"] = int(st.get("grain") or 0) + got * MM.PLOT_SEED                  # its seed, beside its food
    for hh in peoples:                                                     # every house FOOD_DAYS of meals a person beyond its seed,
        k = sum(1 for a in world["agents"].values() if a["household"] == hh)   # in its own trade's food (ladder_tests.md: the Smiths
        st = house[hh].setdefault("stock", {})                                # starved with their seed alone)
        seed = _plots(world, name, hh) * MM.PLOT_SEED
        meals = sum(float(v) * float((ITEMS.get(g) or {}).get("food") or 0) for g, v in st.items() if g != "grain" and g in ITEMS) + \
            max(0.0, float(st.get("grain") or 0) - seed) * float(ITEMS["grain"]["food"])
        short = FOOD_DAYS * k - meals
        if short > 0:
            f = FOOD_OF.get(_trade(name, hh))
            if f:
                st[f] = round(float(st.get(f) or 0) + short / float(ITEMS[f]["food"]))
            else:
                st["grain"] = round(float(st.get("grain") or 0) + 0.8 * short / float(ITEMS["grain"]["food"]))
                st["beans"] = round(float(st.get("beans") or 0) + 0.2 * short / float(ITEMS["beans"]["food"]))
    if w.get("brine"):                                                     # the brine spring, and a salt house on it
        home, hh = w["brine"]
        pars = world["nodes"][home]["parcels"]
        housed = {b["parcel"] for b in world["buildings"].values()}
        pid = sorted((q for q, p in pars.items() if p.get("cover") in ("fen", "meadow", "pasture", "scrub", "heath") and not p.get("holder")),
                     key=lambda q: (q in housed, pars[q].get("cover") not in ("fen", "scrub"), q))[0]
        pars[pid]["spring"] = "brine"
        pars[pid].setdefault("state", {})["brine"] = {"K": 1000.0, "S": 1000.0, "r": 0.0}
        world["buildings"][f"{hh.lower()}_salthouse"] = {"parcel": pid, "household": hh, "structure": "wattle", "name": "the Salt House",
                                                         "fittings": {"brine pan": 1}, "stock": {"firewood": 20}, "keeper": head[hh]}
        made.append(f"{home}: a brine spring on {pid}, and the {hh}s' salt house on it")
    if w.get("saltmarsh"):                                                 # a saltmarsh by the shore, its pans the holders' (the salt pan
        home, hh = w["saltmarsh"]                                          # craft: summer salt for no fuel, against the brine's firewood)
        pars = world["nodes"][home]["parcels"]
        housed = {b["parcel"] for b in world["buildings"].values()}
        pid = sorted((q for q, p in pars.items() if p.get("cover") in ("heath", "fen", "pasture", "meadow") and not p.get("holder")
                      and not p.get("spring") and q not in housed),
                     key=lambda q: (float((pars[q].get("land") or {}).get("elevation") or 0), q))[0]
        p = pars[pid]
        p.update({"cover": "saltmarsh", "name": f"{home} Marsh", "text": "saltmarsh by the shore, its pools crusted white in summer",
                  "terrain": "saltmarsh", "ecosystem": "saltmarsh", "holder": hh})
        p.setdefault("state", {})["salt"] = {"K": 1000.0, "S": 1000.0, "r": 0.0}
        made.append(f"{home}: {pid} made saltmarsh, the {hh}s' pans")
    for home, pid in w.get("lodges") or ():                                # a beaver lodge on a wooded brook (v0.1.3: a world places
        p = world["nodes"][home]["parcels"][pid]                           # a site by hand; the keyed draw is 0.15 a village and needs
                                                                           # a brook through wood or meadow, which the generator never lays)
        p.setdefault("land", {})["river"] = "brook"
        p["text"] = (p.get("text") or "").rstrip(".") + ", a brook running through it"
        world.setdefault("wild", {}).setdefault("sites", []).append({"kind": "lodge", "node": home, "parcel": pid})
        made.append(f"{home}: a brook through {pid}, and a beaver lodge on it")
    for kind, home, pid in w.get("place") or ():                           # other sites placed by hand, to mirror a keyed draw
        world.setdefault("wild", {}).setdefault("sites", []).append({"kind": kind, "node": home, "parcel": pid})
        made.append(f"{home}: a {kind} placed on {pid}")
    for hh in peoples:
        st = house[hh].setdefault("stock", {})
        st["coin"] = int(st.get("coin") or 0) + COIN
        if _trade(name, hh) == "fishers":
            st["flax seed"] = int(st.get("flax seed") or 0) + 6                       # a strip's sowing, on their garden: the nets' cord
        if _trade(name, hh) == "farmers" and w.get("mill"):
            st["handcart"] = 1                                                          # grain to the mill on the track
    if w.get("track"):
        MB.lay_track(world, w["track"])
    world["customs"] = list(world.get("customs") or []) + [
        {"text": f"Market day is on {w['market']}'s green every {MARKET_EVERY}th day (days {MARKET_EVERY}, {2 * MARKET_EVERY}, "
                 f"{3 * MARKET_EVERY} and on): anyone may bring goods to sell and buy.", "nodes": "all", "fixed": True}]
    paint_market(world, name, head)
    made.append("the ladder's holdings: the chokepoints to their holders; the farmers' fields and the gardens with their seed; a herd "
                "and a bull each people; coin in every house; the tracks; the market day")
    return world


def paint_market(world, name, head=None):
    """The market day painted on a building at the market place (writing, D2-169: a line to read, keep or change), the mill first,
    else a house there; by its household's first-named person. A world file's building has its rooms from the engine at load, so
    the line takes the first place."""
    w = WORLDS[name]
    head = head or {hh: next(n for n, a in world["agents"].items() if a["household"] == hh) for hh in MB.PEOPLE}
    at = set(world["nodes"][w["market"]]["parcels"])
    mk = sorted((bid for bid, b in world["buildings"].items() if b.get("parcel") in at and b.get("household") and not b.get("monument")
                 and ((b.get("fittings") or {}).get("water wheel") or (b.get("fittings") or {}).get("beds"))),
                key=lambda q: (not (world["buildings"][q].get("fittings") or {}).get("water wheel"), q))
    if not mk:
        return world
    b = world["buildings"][mk[0]]
    if any(int(x.get("slot", -1)) == 0 for x in b.get("lines") or []):
        return world
    b["lines"] = list(b.get("lines") or []) + [{"slot": 0, "text": f"Market day on the green every {MARKET_EVERY}th day.",
                                                "by": head[b["household"]], "day": 0, "how": "paint", "was": None, "was_by": None}]
    world.setdefault("made_by_maker", []).append(f"{w['market']}: the market day painted on {b.get('name', mk[0])}")
    return world


def goals(world, name):
    """Each person's goal (D5-16) and the valley's lines (D5-18); which household is of which people is the world's `peoples`, seeded
    to everyone by the engine (D5-32), so no village line here."""
    for n, a in world["agents"].items():
        ppl = MB.PEOPLE[a["household"]]
        oth = "Reedfolk" if ppl == "Ashfolk" else "Ashfolk"
        lore = [{"text": t, "source": "everyone knows", "fixed": True, "tag": "valley"} for t in MB.VALLEY]
        rest = [k for k in a.get("kept") or [] if k.get("tag") != "goal" and not str(k.get("text", "")).startswith("YOUR GOAL")
                and k.get("source") not in ("you have always known", "everyone knows")]
        held = [k for k in rest if k.get("source") == "a holding" or str(k.get("text", "")).startswith("I keep")]
        rest = [k for k in rest if k not in held]
        a["kept"] = [{"text": GOAL.format(people=ppl, others=oth), "fixed": True, "tag": "goal"}] + held + lore + rest
        a["places"] = sorted(set(a.get("places") or []) | set(MB.VALLEY_PLACES))
    world["peoples"] = {p: sorted(hh for hh, x in MB.PEOPLE.items() if x == p) for p in ("Ashfolk", "Reedfolk")}
    for nid in MB.VALLEY_PLACES:
        world["nodes"][nid].pop("unexplored", None)
    world.setdefault("made_by_maker", []).append("goals: each person's people (D5-16); every household's people known to all (D5-32, "
                                                 "the world's peoples); the valley's places, households and trades known to all (D5-18)")
    return world


def far_road_check(world, name):
    """make_bicultural's road check, but a road of two days or more (to a far place) may be laid longer or by a waypoint: it is there
    to be far. The far place must still have a road."""
    got = {frozenset((r[0], r[1])): int(r[2]) for r in world.get("roads") or []}
    bad = []
    for a, b, d, *_ in WORLDS[name]["roads"]:
        g = got.get(frozenset((a, b)))
        if int(d) >= 2:
            if g is not None and g < 2:
                bad.append(f"road {a}-{b}: {d} day(s) designed, laid as {g}")
            for x in (a, b):
                if not any(x in (r[0], r[1]) for r in world.get("roads") or []):
                    bad.append(f"{x}: no road")
        elif g != int(d):
            bad.append(f"road {a}-{b}: {d} day(s) designed, not laid as one road")
    return bad


def ladder_check(world, name):
    """The ladder's design, read from the built world: every household a field of its own (the farmers FARM plots), its seed in store,
    the peoples' founders mirrored (as many of each age and sex), every household a fertile couple."""
    bad = []
    pars = {pid: p for n in world["nodes"].values() for pid, p in n["parcels"].items()}
    plots = {}
    for pid, p in pars.items():
        if p.get("cover") == "field" and p.get("holder"):
            plots[p["holder"]] = plots.get(p["holder"], 0) + int(p.get("size") or 1)
    for c in world.get("claims") or []:
        if isinstance(c, dict) and isinstance(c.get("thing"), list) and c["thing"][0] == "parcel" and c.get("plots") and \
                pars.get(c["thing"][1], {}).get("cover") == "field":
            plots[c["claimant"]] = plots.get(c["claimant"], 0) + int(c["plots"])
    for hh in MB.PEOPLE:
        want = FARM if _trade(name, hh) == "farmers" else GARDEN
        if plots.get(hh, 0) < want:
            bad.append(f"{hh}: {plots.get(hh, 0)} plots of field, the design wants {want}")
        seed = sum(float((b.get("stock") or {}).get("grain", 0)) for b in world["buildings"].values() if b.get("household") == hh)
        if seed < plots.get(hh, 0) * MM.PLOT_SEED:
            bad.append(f"{hh}: {seed:g} grain for {plots.get(hh, 0)} plots' seed")
        ms = [a for a in world["agents"].values() if a["household"] == hh]
        if not any(a["sex"] == "f" and a.get("partner") and -int(a["born"]) <= 27 for a in ms):
            bad.append(f"{hh}: no wife of 27 days or younger")
    pairs = WORLDS[name].get("mirror") or []                              # the mirrored villages' land within BALANCE of each other
    if pairs:
        try:
            cap = MM.MP.capacity(world)
        except Exception as e:  # noqa: BLE001
            cap = {}
            bad.append(f"capacity not computed: {str(e)[:120]}")
        for x, y in pairs:
            cx, cy = float((cap.get(x) or {}).get("worked", 0)), float((cap.get(y) or {}).get("worked", 0))
            if min(cx, cy) < BALANCE * max(cx, cy):
                print(f"note: {x} feeds {cx:g} at good work and its mirror {y} {cy:g}: not within {1 - BALANCE:.0%} (allowed, D5-35)")
    prof = {}
    for a in world["agents"].values():
        prof.setdefault(MB.PEOPLE[a["household"]], []).append((a["sex"], -int(a["born"]), bool(a.get("partner"))))
    if sorted(prof.get("Ashfolk", [])) != sorted(prof.get("Reedfolk", [])):
        bad.append("the peoples' founders are not mirrored (sex, age, partnered)")
    return bad


def quiet_seed(world, start, until=30):
    """The first run seed from `start` under which no partnered founder draws a sudden illness (life._old_age: the keyed draw
    under the adult rate at the highest vermin factor), and no founding wife a death in childbirth at home with help (life._birth),
    before day `until`. The same draws fall in every arm of a seed, so an early
    death of a founding couple's husband or wife is a shock to one people that both arms share and that measures nothing."""
    import random
    from cybertron2.engine.data import LIFE
    from cybertron2.engine.stores import ILLNESS
    p = float(LIFE["old_age"]["adult"]) * (1.0 + float(ILLNESS["most"]))
    b = LIFE["birth"]
    q = float(b["housed"]["mother"]) * float(b["helped"])                 # a birth at home with help: the least risk
    wed = [n for n, a in world["agents"].items() if a.get("partner")]
    wives = [n for n in wed if world["agents"][n]["sex"] == "f"]

    def birth_death(seed, d, n):                                           # life._birth: the infant's draw, then the mother's
        r = random.Random(f"{seed}|birth|{d}|{n}")
        r.random()
        return r.random() < q
    for seed in range(int(start), int(start) + 2000):
        if not any(random.Random(f"{seed}|old-age|{d}|{n}").random() < p for d in range(1, until) for n in wed) and \
                not any(birth_death(seed, d, n) for d in range(1, until) for n in wives):
            return seed
    return int(start)


def heads_arm(name, ash, reed, tag, days=None, note="", seed=None):
    """A seat-models arm (D5-26, D5-31) of a built ladder world: `ash` and `reed` are (head model, rest model); every grown person is
    played by their people's rest model, each household's head at each dawn by the head model; a child by its mother's people's (D5-23).
    Written beside the built world as <name>_<tag>_ash-heads-<h>_reed-heads-<h>.yaml (or -<m> when head and rest are one model)."""
    import yaml
    out = os.path.join(HERE, "bicultural")
    w = yaml.safe_load(open(os.path.join(out, f"{name}.yaml")))
    people = {hh: p for p, hhs in w["peoples"].items() for hh in hhs}
    short = lambda m: m.replace("claude-", "").replace("-", "")  # noqa: E731
    lab = lambda hr: short(hr[0]) if hr[0] == hr[1] else f"heads-{short(hr[0])}"  # noqa: E731
    w["name"] = f"{name}_{tag}_ash-{lab(ash)}_reed-{lab(reed)}"
    if days:
        w["days"] = int(days)
    built = w.get("seed")
    w["seed"] = int(seed) if seed else quiet_seed(w, built)
    note = f"Run seed {w['seed']} (the world built on {built}; quiet_seed: no partnered founder's sudden illness before day 30). {note}"
    by = {"Ashfolk": ash, "Reedfolk": reed}
    w["household_models"] = {hh: by[p][1] for hh, p in people.items()}
    w["child_model"] = "mother"
    w["cast"] = {k: ash[1] for k in ("head", "middle", "rest", "youth")}
    w["seat_models"] = [{"head": by[p][0], "rest": by[p][1], "households": list(w["peoples"][p])} for p in ("Ashfolk", "Reedfolk")
                        if by[p][0] != by[p][1]]
    if not w["seat_models"]:
        w.pop("seat_models")
    for a in w["agents"].values():
        if a["stage"] in ("youth", "adult", "elder"):
            a["model"] = w["household_models"][a["household"]]
    path = os.path.join(out, f"{w['name']}.yaml")
    with open(path, "w") as f:
        f.write(f"# {w['name']}: {name.title()}, the Ashfolk {ash[0]} heads and {ash[1]} rest, the Reedfolk {reed[0]} heads and {reed[1]} "
                f"rest (D5-16, D5-26, D5-31); made by cybertron2/specs/make_bicultural3.py heads_arm. {note} Do not edit.\n")
        yaml.safe_dump(w, f, sort_keys=False, allow_unicode=True, width=200)
    return path


def mono_arm(name, tag, model, days=None, seed=None, note=""):
    """A one-model arm of a built ladder world with no peoples (W-229; Zach, 19 Dec: "not the separate of peoples and bicultural goal
    wording but instead the normal monocultural wording ... where everything else is the same"): heads_arm's all-`model` arm, less the
    world's `peoples` (so households_known writes one line naming every household, none of a people) and with each founder's graded
    goal the monoculture worlds' (make_world0.WORLD_GOAL, D5-7) in place of the bicultural one. Written as <name>_<tag>_mono-<m>.yaml."""
    import yaml
    from cybertron2.specs.make_world0 import WORLD_GOAL
    src = heads_arm(name, (model, model), (model, model), f"{tag}tmp", days=days, seed=seed)
    w = yaml.safe_load(open(src))
    os.remove(src)
    w["name"] = f"{name}_{tag}_mono-{model.replace('claude-', '').replace('-', '')}"
    w.pop("peoples", None)
    for a in w["agents"].values():
        for k in a.get("kept") or []:
            if k.get("tag") == "goal" and str(k.get("text", "")).startswith("YOUR GOAL"):
                k["text"] = WORLD_GOAL
    path = os.path.join(HERE, "bicultural", f"{w['name']}.yaml")
    with open(path, "w") as f:
        f.write(f"# {w['name']}: {name.title()}, every seat {model}, with no peoples and the monoculture worlds' goal (D5-7); otherwise "
                f"as {name}'s all-{model} arm; made by cybertron2/specs/make_bicultural3.py mono_arm. Run seed {w['seed']}. {note} "
                f"Do not edit.\n")
        yaml.safe_dump(w, f, sort_keys=False, allow_unicode=True, width=200)
    return path


def make(name, seed=None, models=("claude-opus-5-5", "claude-sonnet-5-5")):
    _register(name)
    return MB.make(seed or {"twinmere": 3101, "fairwater": 3201, "wealdmarch": 3301}[name], models)


if __name__ == "__main__":
    args = sys.argv[1:]
    name = args[0] if args else "twinmere"
    seed = int(args[1]) if len(args) > 1 else {"twinmere": 3101, "fairwater": 3201, "wealdmarch": 3301}[name]
    models = tuple(args[2:4]) if len(args) >= 4 else ("claude-opus-5-5", "claude-sonnet-5-5")
    for i in range(8):
        try:
            if make(name, seed + i, models) is not None:
                print("built on seed", seed + i)
                break
        except MM.DesignRefused as e:
            print("design refused:", e, flush=True)
    else:
        raise SystemExit(f"no seed of 8 from {seed} meets the design")
