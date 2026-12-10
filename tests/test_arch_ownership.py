"""The overhaul's ownership ratchets (Zach, 9 Dec, point 1; DA-20), counted on the syntax tree by tools/arch_measure.py. Each
number may only fall: when a change lowers one, lower it here in the same commit. Writes to a record from outside its owner are
banned once the record has an owner with its operations (a ceiling of 0); reads from outside are counted and may only fall.
"""
from __future__ import annotations

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import arch_measure as M

WRITES = {  # per record kind: places that change it from outside its owner
    "acts": 1,
    "agreements": 10,
    "books": 1,
    "buildings": 3,
    "claims": 20,
    "containers": 5,
    "events": 1,
    "farming": 0,
    "herds": 0,
    "institutions": 17,
    "know": 35,
    "life": 1,
    "mind": 4,
    "nodes": 2,
    "offers": 5,
    "parcels": 1,
    "people": 12,
    "roads": 0,
    "unknown": 5,
    "waters": 0,
    "wild": 1,
}
READS = {  # per record kind: places that reach it from outside its owner
    "acts": 1,
    "agreements": 7,
    "books": 11,
    "buildings": 188,   # 319 -> 216 -> 196 -> 189 -> 188 (10 Dec, DA-25 item 1): building answers by id (ids, name_of, store_of, fitted, kept, level, space, room) where book, verbs, processing, stores, the wild and knowledge read the record
    "claims": 6,
    "containers": 185,   # 191 -> 185 (10 Dec): fallen with DA-25 item 2's moves;   # 192 -> 191 (10 Dec, gear, DA-25 R1): the wild's bot asks gear's broken pieces by the hands' id, where it fetched their record
    "events": 9,
    "farming": 0,
    "herds": 59,   # 81 -> 59 (10 Dec): the wild's groups ask herding (DA-25 3c), and item 2's moves;
    "institutions": 44,
    "know": 18,
    "life": 0,
    "mind": 3,   # 4 -> 3 (10 Dec): fallen with DA-25 item 2's moves;
    "nodes": 78,
    "offers": 9,
    "parcels": 368,   # 367 -> 368 (10 Dec, DA-25 3a): farming's act turning a cleared parcel to a field reads the parcel by id (R1), where verbs passed it the soil it computed; verbs still reads it for the work a clearing needs
    "people": 217,   # 218 -> 217 (10 Dec): whether one is a minor asked of the people's owner (DA-25 3b);
    "roads": 34,          # 33 -> 34: the state checks an event's place is a node or a road itself (state.py names no feature, DA-25 2b)
    "unknown": 0,
    "waters": 0,
    "wild": 8,
}
# farming's record of each parcel off the parcel (9 Dec, DA-24 item 3, landing B): a new kind, s["farming"], owned by
# engine/features/farming/state.py, its primitives (reap, shares, set_share) with it; no place outside reaches it, by write or
# read. parcels reads 379 -> 368: the places that read a parcel's crop fields now ask farming. 368 -> 369: the measure now sees
# a view's table by key (Here.table, NodeView.table: farming/state.py's _parcels reads the parcels' sizes through it), which
# it could not see, so a feature's table reached through a view counts as reaching it.
# wild 137 -> 138 statements, 27 -> 28 modules (9 Dec): wild's writes to herds now go through their owner (engine/owners/herds.py),
# a dependency the scan could not see while wild wrote w.s["herds"] through the store. herds reads 85 -> 109: the owner moved from
# engine/herds.py (the herds' behaviour, now outside) to the leaf engine/owners/herds.py.
# wild 138 -> 139 statements (9 Dec): a house's hens at load go through the goods' owner (kept_from_the_start), where wild wrote
# w.s["containers"] through the store.
# wild 139 -> 140 statements, and containers reads 196 -> 197 (9 Dec): the wild's writes to the dead (dug open, cached, birds) go
# through the dead's owner (engine/owners/dead.py); things.eat_flesh's read of a body's `eaten` share stood on the line of its
# write and was not counted until the write moved into the owner.
# people writes 86 -> 70, reads 221 -> 222 (9 Dec): the body's fields (walked, tired, slept out, stage, a pregnancy, care) and harm
# go through the body's owner (engine/owners/body.py); a read of hunger in wild/layer.py stood on the line of a harm write and was
# not counted until harm became the owner's. containers writes 14 -> 8: a process's lot is process.py's facet, and an owner's own
# setter is inside it.
# people writes 70 -> 49, know 23 -> 35, institutions 8 -> 17 (9 Dec): the measure mapped learn and the household primitives
# (admit, leave, found, office) to people; learn writes what one knows (w.s["know"]), and the others a household's record.
# buildings reads 352 -> 353 (9 Dec): a comprehension's name no longer stands for records outside it (the measure); a read in
# view.py was counted as a write through a local dict's update.
# wild 140 -> 142 statements (9 Dec): the wild's writes to its set things (a run's catch, a robbed trap; wild/layer.py and
# wild/placed.py) go through the sets' owner (engine/owners/sets.py), where they wrote through set_thing and gear_night.
# buildings writes 82 -> 1, imports inside functions 422 -> 420 (9 Dec): a building's record goes through its owner
# (engine/owners/buildings.py), with the fields a feature keeps on it as facets (a fire row's smoke and the fire that hit it,
# process.py; a fitting's wear, wear.py; a raid or theft, settle.py; vermin and a weir's sections, wild/layer.py; a weir's work and
# gap, wild/weir.py); the one left is world.py writing a weir's crew, gap and sections (seeded or raised), the wild's fields, until
# a package's building hook (milestone 6). The weir reads the levels' words from the owner, without importing engine/buildings.py inside its functions.
# parcels writes 104 -> 87, offers 9 -> 5 (9 Dec): a name stands for what it was last bound to, and a new list of records is not
# a record (the measure): a field's works and a fence copied before the night changes them (farm.py, herds.py), today's kills and
# fights gathered in a new list (farm.py, verbs.py, settle.py, wild/layer.py), and an agreement's legs made anew from an offer's.
# parcels writes 87 -> 4, reads 382 -> 378, imports inside functions 420 -> 414 (9 Dec): a parcel's record goes through its owners,
# its ground, stocks, fence and the day's marks (engine/owners/parcels.py) and a field's holdings (engine/owners/holdings.py, moved
# from farm.py), with a field's works as farm.py's facet; draw, add_res, set_res, set_share and shares moved out of world.py. The four
# left: plots changing hands (world.p_plots, claims and holdings at once) and three building raises the measure maps to parcels.
# wild 142 -> 146 statements (9 Dec): the wild's writes to parcels (its plants, willow, shallows, a dam, a hunt's kills) name the
# parcels' owner (four files), where they wrote through set_res, set and the store.
# buildings writes 1 -> 4, parcels 4 -> 1 (9 Dec): raise makes a building on a parcel (world.p_raise, through world._new_building,
# not yet a leaf), so the measure counts its three applications in verbs.py under buildings, where it counted them under parcels.
# building's names 44 -> 46, reads 319 -> 283 (9 Dec, DA-24 item 4, rule E.2): a building's name and its store read through two
# named queries (building's name_of, store_of) in verbs, prompt, perceive and process, where 36 sites read the record; the
# buildings reads outside their owner 354 -> 318 with them.
# buildings reads 353 -> 354 (9 Dec): a camp falling in, moved from night.py to building/night.py, reads the buildings through
# w.s, which the measure follows, where night.py's part read them through n.w.s, which it does not: the same read, now seen.
# slot kinds 44 -> 42, the core's reads of the packages 46 -> 44, imports inside functions 414 -> 412 (9 Dec, QA-67): a renewal
# rule is one record (rule, context, after), read once by renewal.py, so night.py reads none; world.py imports the packages once.
# slot kinds 42 -> 38 (9 Dec, QA-67): a monument kind is one record (site, upgrade, repair, sound, broke_signs), found by the
# building's monument (packages.keyed), where five slots each asked every package; the core's five read sites stay five.
# slot kinds 38 -> 33 (9 Dec, QA-67): the work hook, six points (lead, check, meet, extra, notices, ready) with their arguments
# declared, in place of six slots; the core's seven read sites stay seven.
# slot kinds 33 -> 19, imports inside functions 412 -> 400 (9 Dec, QA-67): the day, signs, building and place hooks (17 slots
# as declared points; tend a point of work) and the packages imported at the top of each engine module; read sites stay 44.
# buildings writes 4 -> 3, the core's reads of the packages 44 -> 45 (9 Dec, LA-7): a weir's crew, gap and sections are the wild's
# fields, given by its building.made point and written by the buildings' owner (given), where world.py wrote them: one read site
# more for the one write gone.
# the woods moved out as a package (9 Dec, WA-19, QA-68): the core's reads of the packages 45 -> 46 (place.stocks, its seeding at a
# world's making), the largest import cycle 39 -> 38 and imports inside functions 400 -> 399 (forests left the engine); the woods'
# own measures start at its move: 6 import statements into 6 engine modules, 3 slot kinds.
# woods slot kinds 3 -> 4 (9 Dec, LA-14): its rows (the trees, young growth and dead wood; felling, firewood, cutting) joined
# through the rows slot from the package, where data.py held them; the core's reads of the packages stay 46.
# woods slot kinds 4 -> 5 (9 Dec, LA-14): felling's brash left as dead wood is the woods' work.extra point, where verbs.py's
# fixed yield named the felling and read FORESTS; the core's reads of the packages stay 46.
# engine modules wild imports 28 -> 33 (9 Dec, DA-22): the measure counts a module as a file at any depth, where it counted a
# subpackage (engine/owners/) as one module; wild imports the same modules. Owners moving into feature folders would otherwise
# raise it with no new import. The woods' count stays 6.
# imports inside functions 399 -> 391, wild imports into the engine 146 -> 139 (9 Dec, DA-22): wild/layer.py imports farming's farm
# once at the top, where eleven of its functions imported it (three splitting from a things import when farm moved to its folder).
# wild imports out of its folder 139 -> 141, modules wild imports 33 -> 35 (9 Dec, DA-23): a feature's imports are counted out of
# its folder, into the core and into other features (and the generator), where they counted imports into cybertron2.engine only;
# so a feature inside engine/features/ does not count its own modules. The wild's two imports of the generator (landgen's vocab and
# field) now count. The woods' stay 6 and 6. The core's reads of the packages leave out engine/features/.
# imports inside functions 391 -> 393 (9 Dec, DA-23): life moved to engine/features/life/, so two imports inside functions that named
# life and memory together (lore.seed, perceive.seed_knowledge) are two statements: a from-import names one package.
# herding's interface (9 Dec, DA-24): the largest import cycle 38 -> 39, its one new module (api.py) inside the cycle the core and
# herding's behaviour already formed, no new dependency (the core calls herding's behaviour through it); imports inside functions
# 392 -> 388, the imports of herds inside world, here and farm replaced by the interface at each file's top.
# herd husbandry into herding (9 Dec, DA-24): the largest import cycle 39 -> 40, husbandry.py one more module in the same cycle
# (moved from farm.py, which was in it), no new dependency.
# herding's signs into herding (9 Dec, DA-24): the largest cycle 40 -> 41 (herding/signs.py, moved from signs.py, in the same
# cycle); imports inside functions 388 -> 390 (herding's interface loads its signs on first use; the run record finds each
# feature's sign tables).
# herding's named queries (9 Dec, DA-24 rule E.2): its outside reads 50 -> 21; the core asks it by name instead: importers 9 -> 11
# (knowledge and layout, whose herd lines it now answers) and names 30 -> 46 (the queries, remember, leading, not_ready, unready).
# herding's names 29 -> 30 (9 Dec): register_fuse, which the day calls so the road's fuse kinds are there from the start.
# herds on the road into herding (9 Dec, DA-24): the largest cycle 41 -> 42 (herding/road.py, moved from roads.py, in the same
# cycle); imports inside functions 390 -> 391 (herding's interface loads road.py on first use).
# the people generator's society builder left the engine (9 Dec, DA-24 item 6): the largest import cycle 39 -> 36 (generate.py was
# in it); life's importers: core 11 -> 10, outside the engine 2 -> 3 (the same module, now peoplegen/generate.py).
# herding's names 46 -> 48 (9 Dec): its act rows (DRIVE_VERB, drive_shapes), which verbs' tables take by name.
# lanes merged (9 Dec): herding's carve and the tools lane together: the largest cycle 42 -> 39, the wild 141 -> 140 and 35 -> 34.
# parcels reads 378 -> 379 (9 Dec, DA-24 item 2, QA-79): farming's grazed stubble reads the head that grazed each field from the
# parcel (its 'grazed' quantity), where herding wrote farming's soil itself; the quantity at the parcel is the uncoupling.
# herding's names 42 -> 39, reads 21 -> 20; farming's features 4 -> 3, names 51 -> 46, past its interface 24 -> 23 (9 Dec): the
# fences at the parcels' owner, herding's husbandry no longer imports farming; one query for where a herd is, leading, YIELDS.
# herding's core importers 11 -> 10, names 39 -> 37 (9 Dec): knowledge's unreachable herd branch removed (unready); names_at
# answers the herds on a parcel too (on_parcel).
# herding's features 2 -> 3, reads 20 -> 18 (9 Dec): the woods ask grazing_at where they read herd records (a dependency the
# reads hid, now an import of herding's interface); the stray incident moved from day.py into herding.
# woods imports out of its folder 6 -> 7, modules 6 -> 7 (9 Dec): the same import, herding's interface (forests.py).
# herding's names 37 -> 38, reads 18 -> 16 (9 Dec): the beasts one may work (working, from farm.usable_herds), so farming reads
# no herd record.
# herding's names 38 -> 37 (9 Dec): the far party's ox asks pack_oxen (pack_with removed).
# farming's interface (9 Dec, DA-24 item 3): past its interface 23 -> 0, names 46 -> 45 (CROP_OF from data); the largest import
# cycle 39 -> 40 (api.py, one more module in the cycle the core and farm.py already formed, no new dependency); imports inside
# functions 391 -> 386 (world's and knowledge's farming imports hoisted, the interface being a leaf; one added in api.py).
# wild imports out of its folder 141 -> 143, herding reached from features 2 -> 3 (9 Dec, DA-24): wild/layer.py split, move only;
# the moved code's imports are counted per module, so herd_sickness.py and carrion.py import herding's api and the core's owners
# that layer.py already imported. No new dependency.
# wild imports out of its folder 143 -> 146, farming reached from features 2 -> 3 and past its interface 22 -> 23 (9 Dec, DA-24):
# wild/layer.py's groups and hunting moved to groups.py and hunting.py, move only; groups.py imports farming's farm and the core's
# owners that layer.py already imported, counted per module. No new dependency.
# wild imports out of its folder 146 -> 148, imports inside functions 388 -> 384 (9 Dec, DA-24): wild/layer.py's river night and
# set gear moved to riverside.py and setgear.py, move only; their imports of the core's gear and sets owners are counted per module
# (layer.py already imported them), and inner imports of layer left unused by the move are gone. No new dependency.
# imports inside functions 384 -> 383 (9 Dec, DA-24): the weirs and mills moved to wild/mills.py, and water.py's inner import of
# layer, unused after it, is gone.
# wild imports out of its folder 148 -> 149, farming reached from features 3 -> 4 and past its interface 23 -> 24 (9 Dec, DA-24):
# the vermin at the crops and stores moved to wild/vermin.py, move only; it reads the crops standing through farming's farm (farming
# has no interface yet) and the core's stores, as layer.py already did, counted per module. No new dependency.
# wild imports out of its folder 149 -> 101, imports inside functions 383 -> 319 (9 Dec, DA-24): each wild module imports a core
# module once, at its top (the data tables, things, signs, a building's buildings), not again inside each function that reads it
# (149 -> 102); the vermin's dry stores are read from the stores module it already imports, and unused imports are gone (102 -> 101).
# methods.py and rows.py keep their inner imports of data: data loads them while it is made.
# imports inside functions 319 -> 317 (9 Dec, DA-24): the conditions moved to wild/conditions.py, and water.py's two inner imports
# of layer, unused after it, are gone.
# wild imports out of its folder 101 -> 103 (9 Dec, DA-24): the wild plants and foraging moved to wild/foraging.py, move only; it
# imports the core's parcels owner and data tables, which layer.py still needs too, counted per module. No new dependency.
# wild imports out of its folder 103 -> 106, farming reached from features 4 -> 5 and past its interface 24 -> 25 (9 Dec, DA-24): the
# sites moved to wild/sites.py and the acts at them to wild/site_acts.py, move only; sites.py reads the crops standing through
# farming's farm (farming has no interface yet) and the core's parcels and waters, as layer.py does, counted per module.
# wild imports out of its folder 106 -> 107 (9 Dec, DA-24): the crop loads and pest work moved to wild/pests.py, move only; it
# imports the core's data tables, which layer.py still imports too; its read of farming's farm left layer.py with it.
# the wild's split merged with farming's interface (9 Dec, DA-24 items 3 and 5): the largest cycle 39 -> 40 (farming's api.py, as on
# this branch), imports inside functions 317 -> 315, the wild 107 -> 106 and 35 -> 34 (its four farming importers now import the
# interface: farming reached past it 25 -> 0). Farming reached from features 3 -> 6 and herding 3 -> 4: the split's modules
# (groups, pests, sites, vermin; herd_sickness) each counted, where layer.py was one; no new dependency.
# farming's signs into farming (9 Dec, DA-24 item 3): the largest cycle 40 -> 41 (farming/signs.py, moved from signs.py, in the
# same cycle, as herding's signs); imports inside functions 315 -> 316 (farming's interface loads its signs on first use).
# life's interface (9 Dec, after the queue): the largest cycle 41 -> 42 (life/api.py joins it, as farming's api did: its lazy
# load is an edge to life.py, which imports the engine); imports inside functions 316 -> 306 (the interface is a leaf, so the
# thirteen modules that imported life.py inside functions import its interface at their top; learning.py keeps its own, a leaf).
# Farming's names 46 -> 42: the core asks sign_view, crop_context and field_signs where it read the holdings and the crop itself.
# farming's fields through one accessor (9 Dec, DA-24 item 3, landing A of the state move): the wild 106 -> 107 (wild/foraging.py
# asks farming's interface for a parcel's fertility, which it read off the parcel); farming reached from features 6 -> 7 (the same
# import) and from outside the engine 6 -> 7 (landgen/gates.py asks standing for the ripe days it read off the parcel); names
# 42 -> 46: field, fertility, became_field and built_over, where the callers read or wrote the parcel's crop fields themselves.
# farming's names 46 -> 45 (landing B): world's seeding asks seed_record, where it asked seed_soil and seed_field; farming reads
# 0 (FEATURE_RECORDS farming: s["farming"], read by nothing outside its folder). Names 45 -> 41: world registers farming's
# primitives as one table (PRIMITIVES, for p_reap, p_set_share, p_shares); herding's trample asks trampled, where it read the
# holding's record (field, record) and wrote its crop (crop_now) itself.
# building's interface (9 Dec, DA-24 item 4): the largest cycle 41 -> 42 (building/api.py, one more module in the cycle the core and
# buildings.py already formed, no new dependency); imports inside functions 316 -> 305 (every inner building import hoisted, the
# interface being a leaf); the wild 106 -> 105 and 34 -> 33 (mills.py imports building once, not state and buildings).
# building's acts into building (9 Dec, DA-24 item 4): the largest cycle 42 -> 43 (building/acts.py, moved from verbs.py, in the
# same cycle); imports inside functions 305 -> 306 (building's interface loads its acts on first use). Building's names 68 -> 57
# and reads 347 -> 328: verbs hands build, write, erase and the repair yield to it; core importers 10 -> 11: shapes asks building
# whether a build reads its own words (build_reads, which verbs answered).
# building's signs into building (9 Dec, DA-24 item 4): the largest cycle 43 -> 44 (building/signs.py, moved from signs.py, in the
# same cycle, as herding's and farming's signs); imports inside functions 306 -> 307 (its interface loads them on first use);
# building's core importers 11 -> 12 and names 57 -> 58: signs.facts calls building_signs where it built and emitted them.
# building's seed steps into building (9 Dec, DA-24 item 4): the largest cycle 44 -> 45 (building/seed.py, moved from world.py,
# loaded on first use through building's interface and reading it, as its acts and signs do).
# building's night into building (9 Dec, DA-24 item 4): the largest cycle 45 -> 46 (building/night.py, loaded on first use
# through building's interface and reading it).
# building's prompt words into building (9 Dec, DA-24 item 4): the largest cycle 46 -> 47 (building/words.py, loaded on first use
# through building's interface and reading it); imports inside functions 307 -> 308 (that first use).
# the climate off the world (10 Dec): world.merge moved to data, so climate no longer imports the world; the largest cycle 52 -> 51.
# roads merged onto the physical features (10 Dec, lane 5): the largest cycle 49 -> 52 (roads' api, signs and seed, each counted as on
# its lane, 48 -> 51); imports inside functions 285 -> 276 and the core's package reads 42 -> 41, both sides' falls together; the
# weather's core importers 9 -> 8 and feature importers 10 -> 12 (roads.py and roads/signs.py, feature modules now); waters reads
# 8 -> 0 (the waters carve's slack: its reads moved into its folder).
# processing's refusal and words from the floor, not world (10 Dec, DA-25 R3): imports inside functions 265 -> 261.
# processing's named queries (10 Dec, rule E.2): wild's imports out of its folder 108 -> 109 (the wild's vermin asks processing's
# interface whether a thing holds a lot, where it read the thing's `lot`).
# processing's record and its lots in a leaf (state.py, rule C), its behaviour loaded on first use (10 Dec, QA-94): imports inside
# functions 276 -> 265 (process.py's imports of the data, the fuel and its own reads hoisted; one in the interface's __getattr__).
# processing containers into engine/features/processing (10 Dec, QA-94): the largest cycle 52 -> 53 (processing's interface joins it:
# it imports process.py, which reads the night, verbs and knowledge, and the night, verbs, knowledge and the book read it); core reads
# of the packages 41 -> 40 (process.py's place.spate hook is a feature module's now); building's, the weather's and stores' core
# importers fall by one and their feature importers rise by one (process.py, which imports all three, is a feature module now).
# stores into engine/features/stores (10 Dec, QA-94): the largest cycle 48 -> 49 (stores' interface joins it: stores reads building
# and the weather, and the night, the book and the prompt read stores); building's and the weather's core importers fall by one and
# their feature importers rise by one (stores, which imports both, is a feature module now).
# the weather into engine/features/weather (10 Dec, QA-94): the largest cycle 47 -> 48 (the weather's interface, through climate's
# import of world.merge); imports inside functions 298 -> 285 (each importer imports the interface once at its top); the wild's
# imports out of its folder 106 -> 108, modules 33 -> 32 (one statement naming climate or environment beside core modules split in two).
# water bodies into engine/features/waters (9 Dec, QA-94): the largest cycle 48 -> 47 (the bodies' module, a leaf now reached only
# through its interface, no longer counted in the cycle).
# building merged onto farming (9 Dec, DA-24 item 4 onto item 3): the largest cycle 42 -> 48, building's six modules (api, acts,
# signs, seed, night, words) in the cycle the core already formed, each counted as on its lane (41 -> 47); imports inside
# functions 306 -> 298, the wild 107 -> 106 and 34 -> 33 and parcels reads 369 -> 367, both lanes' falls together.
# roads' interface (9 Dec, the roads carve): the largest cycle 48 -> 49 (roads/api.py, one more module in the cycle roads.py and the
# core already formed); imports inside functions 298 -> 294 (every inner roads import hoisted, the interface being a leaf).
# roads' signs into roads (9 Dec, the roads carve): the largest cycle 49 -> 50 (roads/signs.py, moved from signs.py, loaded on first
# use through roads' interface and reading it, as herding's, farming's and building's signs are).
# roads' seed step into roads (9 Dec, the roads carve): the largest cycle 50 -> 51 (roads/seed.py, moved from world.py, loaded on first
# use through roads' interface and reading it).
# gear into engine/features/gear (10 Dec, QA-94): the wild's imports out of its folder 108 -> 109, placed.py's one statement that
# imported acting, gear and knowledge from the engine now two (gear's interface is its own module path); no new module named.
# gear's act into gear (10 Dec, DA-24 rule B): the largest cycle 52 -> 56 (reported, no longer a ceiling by DA-25). Mending (gear/acts.py, moved from verbs.py) reads acting
# and knowledge, so gear's interface loads it on first use (LAZY, counted as an edge): the interface and the act join the cycle, and
# with them the goods' owner (owners/goods.py, which moves pieces with goods through gear's interface) and fuel.py (which reads the
# goods' owner). No import at run time closes it: the act is loaded only when a mending is done.
# DA-25 (10 Dec): the two-way core modules replace the largest cycle as the number watched. The cycle is still reported (tools/
# arch_measure.largest_cycle, the end-of-day report) but is no longer a ceiling: splitting a file may grow it. The two-way modules are
# core files both imported by a feature module and importing one (rule R3: a floor file names no feature, no feature imports a caller
# file); at 74de9e899, 16: agreements, book, bots_livelihood, here, knowledge, layout, lore, memory, night, perceive, process, renewal,
# signs, things, verbs, world. The target is 0.
# imports inside functions 276 -> 277 (DA-25 2a): herding's interface loads its new place module on first use, as its other behaviour
# modules are; the wild's imports out of its folder 108 -> 110: its acts and signs ask herding for the herds where one is
# (the modules it imports stay 32: herding's interface was already among them). 277 -> 278: life's interface loads its place module.
# merge of the gear lane (10 Dec): two-way core modules 16 -> 17, the goods' owner (owners/goods.py) now imports a feature (gear's
# interface, for a pieced good's hooks on create, transfer, destroy and wear) and features import it; to be undone by gear answering
# those hooks through a slot (DA-25 item 2d); done: 17 -> 16 (gear a package, its goods hooks). The wild's imports out of its folder 110 -> 111: the gear lane's +1 on top of this lane's.
# core reads of the packages 41 -> 42 (DA-25 2d): the goods' owner reads the goods hooks where it imported gear's interface.
# merge of the processing lane (10 Dec): two-way core modules 16 -> 15 (process.py is processing's, a feature module); imports
# inside functions 278 -> 263 (the lane's 276 -> 261); core reads of the packages 42 -> 41 (the lane's -1); the wild's imports out
# of its folder 111 -> 112 (its vermin asks processing's is_lot); weather, stores and building: process.py, once core, is a feature
# module (weather and stores: core -1, features +1; building: core -1).
# two-way core modules 15 -> 14 (DA-25 2b): no feature imports world.py (the words it wrote moved down to amounts.py).
# DA-25 2b, a cold night asked of the weather: imports inside functions 263 -> 261 (world.cold imported the weather in itself); the
# wild's imports out of its folder 112 -> 114 (mills and setgear ask the weather whether a night is cold).
# two-way core modules 14 -> 13 (DA-25 2a): here.py imports no feature (one's gear in hand asked of gear's place module); the
# wild's imports out of its folder 114 -> 115 (its acts ask gear whether one holds a sound line).
# two-way core modules 13 -> 11 (DA-25 2c): memory and lore import no feature (a person's age in days asked of the people's owner,
# the minor stages a life row; the families' sowing lore computed in farming, from its own growth, and the wild asks farming for it);
# imports inside functions 261 -> 260.
# wild imports out of its folder 115 -> 124 (10 Dec, DA-25 item 1): nine of the wild's modules (river, riverside, water, bot,
# signs, acts, groups, vermin, layer) ask building by id where they read its record.
# two-way core modules 11 -> 10 (DA-25 2c): renewal.py imports no feature (a stock's night context, the weather where it stands, is
# asked of the weather: stock_context); the woods call their own rules where they looked them up in renewal's registry.
# two-way core modules 10 -> 9 (DA-25 2c): no feature imports agreements.py (the offers and acceptances of a meeting on the road
# moved from roads into agreements, which day already calls; agreements stays a caller of farming for land legs).
# two-way core modules 9 -> 8 (DA-25 2c): the livelihood bots are a feature (engine/features/bots/), not a core module.
# two-way core modules 8 -> 7 (DA-25 2d): no feature imports night.py (a good's spoiling a night is the goods' owner's, a stock's
# slow season and regrowth renewal's: pure rules the features and the capacity model asked night for); inner imports 260 -> 257.
# two-way core modules 7 -> 6 (DA-25 2d): no feature imports perceive.py (the techniques one reads signs by are knowledge's, built
# on its curve; remembering how bare a place is, a write to one's mind, is the minds' owner's).
# two-way core modules 6 -> 5 (DA-25 2d): no feature imports layout.py (the parcel graph's geometry moved down to parcel_graph.py,
# a leaf; a building's tier in words to building; counting in words to amounts.py).
# wild imports out of its folder 124 -> 126 (10 Dec, DA-25 2d): signs.py's general helpers (folk, age_words, since, spot_rows,
# readable, true_rows, roll) moved down to bundles.py, a floor file, and an event's place context to the weather's place view; the
# wild's signs and notices import both where they imported signs alone. signs.py itself stays two-way (QA-102).
# core modules standing on a feature (DA-25 R3 read through core imports; tools/arch_measure.stands_on_feature), new 10 Dec: 11 (acting,
# book, fuse, here, knowledge, memory, modifiers, settle, signs, things, verbs), e.g. here -> book -> building.
# two-way core modules 5 -> 4, standing on a feature 11 -> 10 (DA-25 2d): no feature imports verbs.py (life answers which act each
# child does and the day does them; what an act drew from the stores is told by stores; a follower's hunt reads its full cost from
# the act, set by the day beside the units the party cut it to); imports inside functions 257 -> 255.
# two-way core modules 4 -> 3, standing on a feature 10 -> 9, inner imports 255 -> 254 (10 Dec, DA-25 2c): knowledge.py asks no
# feature. Whether a technique can be done here now (ready, shortfall, the bots' candidates) and a craft's parts by level, the
# parts that asked farming, building, processing and gear, moved up to workable.py, a caller file no feature imports; learning
# reads the lifespan from rows/life.py, where it is defined, not through life's interface. The largest cycle 57 -> 54.
# imports inside functions 254 -> 253 (10 Dec, DA-25 item 4): farming's interface loads its behaviour, signs and projection with one
# import on first use, where it had one per module.
# imports inside functions 253 -> 254, woods imports out of its folder 7 -> 8 (10 Dec, DA-25 item 4): the woods' projection
# (year_take, in forests.py) asks renewal whether a season is slow, as the woods' night does, inside the function (renewal loads
# the packages, which load the woods); the capacity model's fuel no longer imports renewal or the woods' three night formulas.
OTHER = {"core modules standing on a feature": 9, "two-way core modules": 3, "imports inside functions": 254, "wild imports out of its folder": 126, "modules wild imports": 32, "wild slot kinds": 19,
         "core reads of the packages": 41,
         "woods imports out of its folder": 8, "modules woods imports": 7, "woods slot kinds": 5}


# Each feature as code outside its folder reaches it (DA-24; tools/arch_measure.feature_use): the core's modules, other features'
# and modules outside the engine importing it; the names they use; the outside modules importing any module of it but its public
# interface (every importer, until it has one); reads of its records from outside the folder. Each only falls.
FEATURES = {
    "herding": {"core": 10, "features": 9, "outside": 0, "names": 47, "past interface": 0, "reads": 10},   # reads 15 -> 10, names 43 -> 47 (10 Dec, DA-25 3c): the wild's groups ask herding which herds are out at a place (out_at), which beast a raider takes and the herd's name (prey), whether it was watched today (watched) and where a herd is (place), where they read the herd record; what one can carry with a pack ox led asked of herding, not of the state (DA-25 2b): core 9 -> 10, names 41 -> 43 (capacity, capacity_here); DA-25 2a: the herds where one is asked of herding with the place view (place.py), not of here.py: names 37 -> 41 (herds_here, herd_meant, herd_tag, tagged_here, herd_home, pack_ox, led... replace at, find, place, by_tag, tag_of, leading, pack_ox_for read by here.py), features 6 -> 9 (farming's signs, the wild's acts and signs asked the place view before), reads 16 -> 15; core 10 -> 9, features 4 -> 5: roads.py, which leads oxen on the road, moved into features/roads (its own folder); features 5 -> 6: roads/signs.py asks herding whether a party leads a pack ox
    # the livelihood bots, moved out of the core into their own folder (DA-25 2c; the module said of itself "this module is the whole
    # feature"): day and run ask for a run's bots, the wild registers its policy and calls the shared rules.
    "bots": {"core": 2, "features": 1, "outside": 0, "names": 7, "past interface": 0, "reads": 0},
    # farming features 8 -> 9, names 41 -> 42 (DA-25 2c): the families' sowing lore is computed in farming, so the wild's signs ask
    # farming for it (sowing_times) where they asked lore.py, which made lore a two-way core file.
    "farming": {"core": 13, "features": 9, "outside": 8, "names": 39, "past interface": 0, "reads": 0},   # outside 7 -> 8, names 42 -> 39 (10 Dec, DA-25 item 4): the rotation tool became farming's projection (projection.py), so the capacity model's costs and graph, which imported the tool, import farming's interface (one outside importer became two); the model asks ripening and first_sowing, and crop_base and weed_gain leave the interface; herding's husbandry and signs (item 2); names 45 -> 46: the seed step out of world (seed_soil, seed_field for normalise_crop), seed_soil goes with the state move
    "building": {"core": 12, "features": 15, "outside": 3, "names": 59, "past interface": 0, "reads": 149},   # 10 Dec (DA-25 item 1): with the overhaul's tier_words (core 9 -> 10, features 5 -> 6, names 52 -> 53: a building's tier in words moved from layout into building's words); reads 282 -> 179 -> 159 -> 151 -> 150 -> 149, names 58 -> 56 -> 57 -> 58 (raid_context: a house as a night break-in meets it, its walls by building's WALLS, where signs.py tested a structure's name): a sleeper's shelter, the house fires and their heat, and the camps' and breaks' night asked of building's night (shelter, fires, heat, night), where night.py read the record and tested a camp by name; a new house with no beds asked of building (bedless), where prompt.py tested a camp by name; features 11 -> 14 and names 57 -> 58: the wild's raids, vermin and hens ask building (gaps: the largest gap in its walls, with the gaps' table moved from the wild); core 9 -> 11, features 5 -> 11, names 52 -> 57 for now: knowledge, the wild's modules and stores ask building by id (ids, kept, level, space, sound) where they read the record, the queries before the names are merged;   # names 46 -> 52: a fitting's wear moved in (QA-94), verbs asks six of its names through the interface where it imported engine/wear.py; core 11 -> 10, features 4 -> 5: process.py, which imports building, is a feature module now (processing); reads 281 -> 282: processing's smoke_last_night reads the smoke facet and the racks building's signs read in its folder (processing, E.2)
    "waters": {"core": 2, "features": 3, "outside": 1, "names": 6, "past interface": 0, "reads": 0},   # water bodies carved (QA-94): before, engine/waters.py, 9 importers, 5 names, 8 reads of s["waters"] outside it
    "weather": {"core": 7, "features": 23, "outside": 3, "names": 27, "past interface": 0, "reads": 0},   # features 22 -> 23 (10 Dec, DA-25 item 4): the rotation tool, which reads the weather, moved into farming as its projection; features 21 -> 22, names 26 -> 27 (10 Dec, DA-25 2d): an event's place context (event_context: the weather, wet, snow and cold here) asked of the weather's place view, where signs.py built it from the weather; the signs of features that read it now ask the weather; names 24 -> 26 (10 Dec, DA-25 item 1): a fire under no roof in the night's weather (fire_fuel, fire_out) moved from night.py into the weather, asked by night's open fires and building's camp fires; features 20 -> 21 (DA-25 2c): the livelihood bots, which read it, moved from the core into a feature folder; names 23 -> 24 (DA-25 2c): a stock's night context asked of the weather (stock_context), where renewal.py built it and imported the weather; a cold night asked of the weather, not of the state (DA-25 2b): core 7 -> 9, features 15 -> 20, outside 0 -> 3 (who asked world.cold now names the weather, as they always depended on it: farming, life, the wild, the capacity model, landgen, c2viz); DA-25 2a: the weather where one is asked of the weather with the place view (place.py), not of here.py: names 18 -> 23 (weather_here, wet_here, snow_lying_here, since_heavy_rain_here, values_here, words_here), features 12 -> 14 (building's and herding's signs asked the place view before); climate and environment into features/weather (QA-94): before, 19 importing modules, 18 names, no interface; farming core 14 -> 13, features 7 -> 8 (environment, which asks farming whether a crop stands high, is a feature module now)
    "stores": {"core": 5, "features": 5, "outside": 0, "names": 23, "past interface": 0, "reads": 0},   # names 25 -> 23, past interface 1 -> 0 (10 Dec, DA-25 3d): founders.py asks the interface for CONTAINERS and SPACES (an import path only, OA-14); core 4 -> 5, names 22 -> 25 (DA-25 2d): what an act drew from the stores, in words, moved from verbs into stores (drew_reset, drew_words, store_name), so verbs and processing ask stores; stores into features/stores (QA-94): before, engine/stores.py, 9 importers, 22 names (one underscore: _cap, now space_cap); past interface 1 is founders.py (frozen, OA-14: an import path only)
    "wild": {"core": 1, "features": 0, "outside": 3, "names": 21, "past interface": 0, "reads": 0},
    "woods": {"core": 0, "features": 0, "outside": 2, "names": 4, "past interface": 0, "reads": 0},   # its interface (api.py), 9 Dec
    "life": {"core": 9, "features": 3, "outside": 4, "names": 23, "past interface": 0, "reads": 0},   # names 20 -> 23, core 10 -> 9 (10 Dec, DA-25 3b): no engine module does its own age arithmetic with life's constants: whether one is a minor (minor, the people's owner's, given by life), the day one came of age (grown_on), an elder failing (failing) and a stage from a birth day (stage_by_birth) are life's answers, where perceive, night, signs and world used MINOR, spans, lifespan, elder_from and stage_of (left to peoplegen, frozen, and landgen's economy, item 4); features 2 -> 3 (DA-25 2c): the livelihood bots, which read it, moved from the core into a feature folder; the load one carries and one's units asked of life, not of the state (DA-25 2b): features 1 -> 2 (roads), outside 3 -> 4 (fuel_budget), names 18 -> 20 (load, units, load_here, units_here; unit_penalty and carried_weight no longer asked from outside); its interface (api.py); DA-25 2a: a person's life asked of life in one status query with the place view, not of here.py: names 23 -> 18, core 10 -> 13 (the prompt, iface and the view ask life where they asked the place view)
    "roads": {"core": 4, "features": 2, "outside": 0, "names": 16, "past interface": 0, "reads": 34},   # the state checks an event's place is a node or a road itself (DA-25 2b: state.py names no feature): reads 33 -> 34; its interface (api.py), the roads carve: past it 6 -> 0; its seed step in (names 15 -> 14, reads 41 -> 38); named queries (between, days_of, end_of, is_road) for day, night and world (names 14 -> 18, reads 38 -> 33)
    "gear": {"core": 9, "features": 5, "outside": 1, "names": 29, "past interface": 0, "reads": 0},   # one's gear in hand asked of gear with the place view, not of here.py (DA-25 2a): features 4 -> 5 (the wild's acts); gear a package (DA-25 2d): the goods' owner reaches its pieces through the goods hooks, not its interface (core 10 -> 9, names 34 -> 29: on_create, on_destroy, on_transfer, wear and life_of out by R5); core 9 -> 10, names 33 -> 34: run.py checks gear's records when a world is restored (rule C, check); gear into features/gear (QA-94): before, engine/gear.py and rows/layers/gear.py, 15 importers (past interface 15), 34 names; its rows stay in the rows registry (data.py joins them there: core 10 -> 9, names 34 -> 32); its act, mending, in (names 32 -> 31: verbs asks mend_gear, no longer full_uses and mend_cost); reads: a set thing's laid gear (`"gear" in sp`) read outside it 8 -> 0 (arch_measure.field_reads), by its named queries (names 31 -> 33: placed, nothing_laid, broken, broken_laid in; sound and laid_pieces no longer asked from outside)
    "processing": {"core": 10, "features": 7, "outside": 1, "names": 32, "past interface": 0, "reads": 3},   # features 6 -> 7 (DA-25 2c): the livelihood bots, which read it, moved from the core into a feature folder; processing containers into features/processing (QA-94): before, engine/process.py, 14 importers (core 9, features 4, outside 1), 24 names, no interface; founders.py (frozen) asks the api for PROCESSES, so past interface is 0. Named queries (E.2): reads of a lot or a container's holds_kg outside the folder 18 -> 3 (founders' three holds_kg, frozen: OA-14), names 24 -> 32 and core 9 -> 11, features 4 -> 6 (things, shapes, building's buildings and the wild's vermin ask is_lot, lot_words, is_container where they read the field); the names the engine does not use left the interface (DA-25 R5)   # its interface (api.py), the roads carve: past it 6 -> 0; its seed step in (names 15 -> 14, reads 41 -> 38); named queries (between, days_of, end_of, is_road) for day, night and world (names 14 -> 18, reads 38 -> 33)
}


def test_each_feature_is_reached_less():
    over = {(f, k): (n, FEATURES[f][k]) for f in FEATURES for k, n in M.feature_use(f).items() if n > FEATURES[f][k]}
    assert not over, f"a feature reached more from outside its folder (now, ceiling): {over}; go through its public interface"


def test_writes_outside_each_owner_only_fall():
    got = {k: v["write"] for k, v in M.outside().items()}
    over = {k: (n, WRITES.get(k, 0)) for k, n in got.items() if n > WRITES.get(k, 0)}
    assert not over, f"writes to a record from outside its owner rose (now, ceiling): {over}; go through the owner's operations"


def test_reads_outside_each_owner_only_fall():
    got = {k: v["read"] for k, v in M.outside().items()}
    over = {k: (n, READS.get(k, 0)) for k, n in got.items() if n > READS.get(k, 0)}
    assert not over, f"reads of a record from outside its owner rose (now, ceiling): {over}"


def test_the_structure_measures_only_fall():
    s, m = M.package_imports("engine/features/wild")
    got = {"core modules standing on a feature": len(M.stands_on_feature()), "two-way core modules": len(M.two_way()), "imports inside functions": M.imports_inside_functions(),
           "wild imports out of its folder": s, "modules wild imports": m, "wild slot kinds": M.slot_kinds(),
           "core reads of the packages": M.package_reads()}
    ws, wm = M.package_imports("engine/features/woods")
    got.update({"woods imports out of its folder": ws, "modules woods imports": wm,
                "woods slot kinds": M.slot_kinds("cybertron2.engine.features.woods.package")})
    over = {k: (n, OTHER[k]) for k, n in got.items() if n > OTHER[k]}
    assert not over, f"rose (now, ceiling): {over}"


# A feature's underscore names used from outside its folder (9 Dec, DA-24 section 3): none from the engine or the tools; the tests'
# uses are counted per feature and may only fall (QA-93: they move to the public path or into the feature's own tests).
# tests' private uses of farming 1 -> 2 (10 Dec, DA-25 item 4): the capacity test's use of the rotation tool's _sowing, which it
# had before, counts against farming now that the tool is farming's projection; item 5 moves that test behind the interface.
# cybertron2's private uses of stores 2 -> 0 (10 Dec, DA-25 3d: founders imports stores' interface); tests' of the weather 11 -> 0
# (10 Dec, DA-25 item 5a: the climate test moved into the weather's folder).
PRIVATE = {"cybertron2": {},
           "tools": {}, "tests": {"wild": 88, "herding": 9, "life": 8, "farming": 2, "roads": 3}}


def test_private_uses_only_fall():
    for where, ceiling in PRIVATE.items():
        got = M.private_uses(where)
        over = {f: (n, ceiling.get(f, 0)) for f, n in got.items() if n > ceiling.get(f, 0)}
        assert not over, f"{where}: rose (now, ceiling): {over}"
