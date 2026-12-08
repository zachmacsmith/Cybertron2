---
id: docs/review/37_growth/02zzzo_landfill/patch_scripts.md
kind: note
updated: "2026-12-08"
---
# What the world-making scripts add that the generator cannot express (7 Dec 2026)

*note · `docs/review/37_growth/02zzzo_landfill/patch_scripts.md`*


For [[WV-4 The land generator redesigned, scoped|WV-4]] (the generator's fill-and-repair redesign). Read-only inventory of every `cybertron2/specs/make_*.py` (18 scripts,
3,365 lines), made by a subagent of the c2viz session and checked in outline. Line numbers are as of `b0b64df2`. Three related
scripts are not `make_*`: `seed_water_traps.py` (adds traps to water worlds afterwards), `peoples_settle_probe.py` (a probe),
`render_eelmouth.py` (renders prompts).

## 1. Where each starts

**By hand, no landgen (9):** `make_fishing_probe` (85 lines), `make_wenbridge` (131), `make_takeover` (52), `make_goal_probe`
(339, about 70 worlds), `make_food_probe` (96), `make_harm_probe` (88), `make_violent_probe` (35), `make_frontier` (174),
`make_plenty` (117: three households each holding what another needs, set by hand at :7-12). Every parcel, building, person and
store is a literal: they show what a specification would have to say, not a generator defect.

**Generate, then patch (5):**
- `make_ladder` (160): `food_share` found by a search that regenerates until the copper village's burden is right (:79-99); rungs
  renamed after the burden got, as plots are whole (:110-111); oxen removed (:56-62); a harness put in hand, "generated households
  hold none" (:137-144).
- `make_water_worlds` (535): a land-only pass to find each village's `at` because "the laid river meanders" (:40, `river_sites`
  :431-448), then a seed loop until design checks pass (:493-505); fish stocks in every water parcel (:141-172; the generator stocks
  none, OPEN [[L-75 The generator's lakes and heat target|L-75]]); fuel (:175-185); nets and traps known by one household a village, "a stopgap for livelihood archetypes"
  (:231-258); the spring parcel given a holder and renamed (:211); a salt house and pan, "salt was shut from day 0" (:213-222);
  farming removed (:267-310, no farming pack, OPEN [[L-112 A farming pack|L-112]]); a larder (:313-327); Opus at each station's largest household (:330-341).
- `make_nutrition_runs` (293): three arms over the water worlds whose crafts "the arm sets ... not the generator's draw" (:99-102);
  a timber weir and crew (:108-118); smokehouses on scrub away from houses so fire does not spread (:18-22, :177-192); salt house or
  pan removed by arm (:119-123, :195-203); larder of 8 days (:206-228); resident fish cut to a quarter (:127-171); traps and a gill
  net (:134-147).
- `make_peoples` (398): a hand design turned into features and pins (:54-152); `food_share` by repeated generation (:363-376);
  `heat_share` by hand, "the generator's heat target reads a shorter year" (:43-44); lakes as `on: river`, "a lake proper needs a
  hollow the generator rarely fills" (:143-144); **every generated person replaced** (:185-270), being "older, fewer, with kin and
  debts across the villages, which the peoples must not have"; fish and saltmarsh salt by hand (:278-294).
- `make_wild_region` (343): four villages pinned by `food_share`, `soil`, `plenty_of`, resources; a seed loop; carrier households
  with pack oxen, coin, salt and a trade line (:183-213); a water mill added by hand though `has: [mill site]` exists (:214-227);
  models changed (:237-271); trade labels rewritten (:272-282); fuel (:289-299); stores to the harvest (:109-137).

**Load a generated world and patch (4):** `make_eelmouth` (127: salt house and claims moved, a rock parcel added, quarry known,
smoke huts resized, trade lines cleared, `skills.households` handed to **`livelihoods.fill`** (:86), the only use of it; prompt and
memory settings; a second arm), `make_eelmouth_small` (67: a household and every mention of it removed), `make_runs_models` (89:
models by a seeded draw, a pack ox, a goal), `make_wild_tests` (236: season, scripted acts, crops, houses, a physics setting off).

## 2. Kinds of patch (scripts doing it; in brackets, of those that patch generated output)

| Kind | Scripts |
|---|---|
| Top-level settings (days, calendar, memory, week_stop) | 18 (9) |
| Crafts set or overridden | 12 (5) |
| Buildings added, moved, resized, removed | 13 (7) |
| Stores and goods (larder, fuel, salt) | 13 (5) |
| Goal, kept and memory lines, aims | 13 (5) |
| Gear or holdings in hand | 14 (5) |
| Herds changed | 6 (4) |
| Parcels added or re-covered | 6 (4) |
| Holder or claim transfers | 6 (3) |
| Fish or salt stocks | 4 (3) |
| Livelihood or trade labels | 4 |
| Models per household | 4 |
| People replaced or households removed | 2 generated, 2 by hand |
| Search loops (seeds, sites, shares) | 5 |
| Checks waived (`warn_only`) | 4, and one physics setting off |

## 3. What a specification could have said, and what is a defect

**Statements of the wanted present:** this village fishes or salts, at this skill; this household holds the spring, the mill, the
oxen; a carrier trades between two named places; stone within a day; no farming here; a burden B or food over people F; models by
household; stores for N days or to the harvest; arms that differ only in skill and capital; young couples, no kin across villages.

**Generator defects worked around:** no fish or salt stocked (`write.py` writes no `fish`; `settle.py:394` uses the pin only to
site); a brine spring with no salt house or salter (`write.py:336-345`); stores a flat week and fuel 6 a person (`write.py:476-479`);
no fisher, salter, carrier or hunter in the trade words and `livelihoods.fill` never called (`write.py:29-30, 380-390`); the first
household always two oxen with the harness in the byre (`write.py:414-417`); farming cannot be left out ([[L-112 A farming pack|L-112]]); rivers and lakes not
where wanted (seed loops, `river_sites`, lakes as rivers); food and heat targets missed (searches on `food_share`); people unlike the
design; no weir, no smokehouse apart, no rock in reach; parcel names borrowing other places' names (`make_water_worlds.py:211`).
