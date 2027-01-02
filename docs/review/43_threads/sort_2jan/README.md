# The sort of 2 January: loose work from 10 November on (WR-10)

One reading by the middle model in three parts, the same task and hiding as the 50-item test. **Placed the same day,** once the mark was merged (pull request 212): the 190 as batch `2027-01-02`, the eight labels as `2027-01-02-labels`. No thread's state or dates changed. To take one back: `records place --batch NAME --on none --why "..."`. 331,500 tokens.

| | |
|---|---|
| Pieces | 256: 205 commits and 51 decisions, asks and notes. Not taken: housekeeping commits, and 66 asks, conflicts and notes the records give no date |
| Placed | **190**: 120 sure, 70 likely (159 commits, 31 others), on 42 threads |
| A guess, stays loose | 23 |
| None / unknown | 26 / 17 |
| Firm by month | November 184 of 243, December 3 of 4, January 3 of 9 |

Every quote it rests on was found in the piece. `key.json` and the three answer files are what `records loose --take` reads; `moves.jsonl` holds the eight labels of the test that go to the model's thread.

## The counts as worked out, the ten threads that gain most, and the twenty drawn by a fixed seed

```
bad []
not found quotes []
256 firm 190 Counter({'sure': 120, 'likely': 70}) guess 23 Counter({'none': 26, 'unknown': 17})
2026-11 firm 184 of 243
2026-12 firm 3 of 4
2027-01 firm 3 of 9
commits 159 items 31
42 threads
   29 Build brief 5, river and water (D2-209; proposals/river_and_water.md): runs… (W-48)
   27 Build brief 4c, then the merge of the wild layer (briefs 1 to 4c, waves 2 to 4)… (W-36)
   16 Economy research, hunter-gatherers to the 21st-century urban economy (Zach, 15… (W-40)
   11 Environment systems: floods, drought, ice, fire, silt, built from the land's… (W-49)
   10 Build brief 4 (hunt_and_fixes.md, W-24): stage A the hunt over time, B shelter… (W-27)
   9 The first peoples run: Twin Hollows, Opus against Sonnet, 100 days ($212.91) (W-35)
   8 Brief 5's worlds and the runs-only world (Zach, 16 Nov: "design the world while… (W-47)
   8 The design of the records and the workflow (Zach, 20 Nov: "scope out the… (W-66)
   7 Writing up the 10 Nov wild-region live run (four villages, 30 days), and its… (W-29)
   4 The economy's web of dependence and how far it should reach (kept open on… (W-39)

1. 572151b5 (2026-11-10), sure: Wild brief 4 (WIP), stage D: drying in batches on a rack at the fire (8 meat a unit, 3 nights, flies and rain, smoke at a hearth; food left out while it hangs); salt meat. [files: cybertron2/engine/data.py, cybertron2/engine/night.py, cybertron2/engine/verbs.py, cybertron2/wild/kinds.py]
   -> Build brief 4 (hunt_and_fixes.md, W-24): stage A the hunt over time, B shelter in levels, C the gates' fixe... (W-27)
   rests on "stage D: drying in batches on a rack"; Brief 4's drying and salting stage.

2. 181611ed (2026-11-16), sure: Environment prototype (02zzn): the water half on the river world; findings to . [files: docs/cybertron2/proposals/environment_systems.md, docs/review/37_growth/02zzn_environment_prototype.cold.json, docs/review/37_growth/02zzn_environment_prototype.md, docs/review/37_growth/02zzn_environment_prototype.py, docs/review/37_growth/02zzn_environment_prototype.steady.json]
   -> Environment systems: floods, drought, ice, fire, silt, built from the land's own stocks (W-49)
   rests on "Environment prototype (02zzn): the water half"; Environment systems prototype.

3. 40779e68 (2026-11-10), sure: Wild brief 4 (WIP): tests; the schema at version 8 (levels, carcass and rack fields); gappy never fox-sized; the hunt's experts on the hard curve; den work finds a known earth; one's own carry; calibration (meet 0.055, snare 0.004, trap 0.02). [files: cybertron2/engine/schema.py, cybertron2/engine/wild.py, cybertron2/wild/kinds.py, cybertron2/wild/methods.py, tests/test_cybertron2_wild.py, tests/test_cybertron2_wild_calibrate.py]
   -> Build brief 4 (hunt_and_fixes.md, W-24): stage A the hunt over time, B shelter in levels, C the gates' fixe... (W-27)
   rests on "Wild brief 4 (WIP): tests"; Tests and calibration for the brief 4 build.

4. 2a70439b (2026-11-15), sure: 02zzj economy research: drafts updated (part 05 still being written). [files: docs/review/37_growth/02zzj_economy_research/02_farming_herding_food.md, docs/review/37_growth/02zzj_economy_research/05_labour_institutions_population.md, docs/review/37_growth/02zzj_economy_research/13_modern_global_industries.md]
   -> Economy research, hunter-gatherers to the 21st-century urban economy (Zach, 15 Nov: "Kick off different age... (W-40)
   rests on "02zzj economy research: drafts updated"; Economy research drafts.

5. da02681c (2026-11-13), sure: 38.70 flaw 6: wildlife in the peoples run (hunting, snares, raiders, no predators; the take refusal behind a false belief). [files: docs/review/38_space_engine/70_peoples_run1.md]
   -> The first peoples run: Twin Hollows, Opus against Sonnet, 100 days ($212.91) (W-35)
   rests on "wildlife in the peoples run"; Run 1 report section.

6. 8674efff (2026-11-14), sure: Brief 4c §7.1 done: wolves and boar fall from the spring birth pulse's cull, not seeding or starvation; a node's reach never holds a pack; fix in wolf terr, range_km2, groups counting adults. [files: docs/cybertron2/proposals/hunt_calibration.md, docs/review/37_growth/02zzd_ev/eco_trace_note.py]
   -> Build brief 4c, then the merge of the wild layer (briefs 1 to 4c, waves 2 to 4) and the peoples worlds into... (W-36)
   rests on "Brief 4c §7.1 done: wolves and boar fall"; Brief 4c work item.

7. beaf8fa8 (2026-11-15), sure: 02zzj economy research: drafts of parts 05 and 08, still being written. [files: docs/review/37_growth/02zzj_economy_research/05_labour_institutions_population.md, docs/review/37_growth/02zzj_economy_research/07_industrial_revolution.md, docs/review/37_growth/02zzj_economy_research/08_later_paradigms.md]
   -> Economy research, hunter-gatherers to the 21st-century urban economy (Zach, 15 Nov: "Kick off different age... (W-40)
   rests on "02zzj economy research: drafts of parts 05 and 08"; Economy research drafts.

8. d293adba (2026-11-12), sure: 38.67 §6: going rates between worlds, runs and within runs. Variance split of log price by world, run and offer for the main markets; replicate runs of one spec; anchoring and bid-ask convergence; patterns between worlds. Script rates_between.py. [files: docs/review/38_space_engine/67_offers.md, docs/review/38_space_engine/67_offers/rates_between.py, docs/review/38_space_engine/67_offers/rates_between.txt, docs/review/38_space_engine/67_offers/rates_rows.csv]
   -> Offers across all cybertron2 runs (Zach, 12 Nov): prices, roundness, and what moves them (own stock, food, ... (W-32)
   rests on "going rates between worlds, runs and within runs"; Part of the offers analysis.

9. a189bb76 (2026-11-14), sure: Wild brief 4c §3.1, §3.3, §5: the take as 1 - e^(-base x multipliers); hunting worth learning; the crew's bonus for the drive only. - §3.1: a beast met is taken at 1 - e^(-take_base x gear x skill x familiarity x (1 - flee)), no clip (wild.take_chance, wild.gear, wild.chance); take_base by method and gear rows by item in place ...
   -> Build brief 4c, then the merge of the wild layer (briefs 1 to 4c, waves 2 to 4) and the peoples worlds into... (W-36)
   rests on "Wild brief 4c §3.1, §3.3, §5"; Brief 4c build.

10. 6c5b349d (2026-11-10), likely: 02zzd addendum: brief 4 checked (wild_tame is an area label; a halved wood refills within a year; rats' fall is the ecology's birth pulse, not brief 4; a carcass cannot draw more animals); scripts in 02zzd_ev/. [files: docs/review/37_growth/02zzd_ev/rat_check.py, docs/review/37_growth/02zzd_ev/rat_check2.py, docs/review/37_growth/02zzd_ev/recover.py, docs/review/37_growth/02zzd_hunting_farming_ev.md]
   -> Hunting against farming and gathering in generated worlds: food per unit of work by method, range, skill, f... (W-22)
   rests on "02zzd_hunting_farming_ev.md"; Addendum to the hunting against farming note.

11. 7851f07e (2026-11-17), sure: c2viz site home: featured Peoples, Wild region, Wenbridge, The lake (maps saved by card_images.py); the showcase plays the lake, Peoples and the wild region too, every run read from its viewer files on the Hub; run counts from the catalog; the saved run copies dropped (9 MB to 7 MB, mostly the maps). [files: c2viz/site/card_images.py, c2viz/site/web/common.js, c2viz/site/web/data/c3_combe_rich.head.json, c2viz/site/web/data/d1_duo.head.json, c2viz/site/web/data/full/c1_combe.json, c2viz/site/web/data/full/d1_duo.json, ...
   -> The Cybertron 2 website: home, runs page, run explorer with each day's messages; viewer files on the Hub so... (W-28)
   rests on "c2viz site home: featured Peoples, Wild region"; Website.

12. 1670bba5 (2026-11-16), likely: : fresh fish keep twice as badly as meat in a store; OPEN closed; brief 5 §3b.9, spec, outcome log. [files: docs/cybertron2/proposals/README.md, docs/cybertron2/proposals/river_and_water.md, docs/cybertron2/spec/environment/wildlife.md]
   -> Build brief 5, river and water (D2-209; proposals/river_and_water.md): runs along the river with their lag,... (W-48)
   rests on "fresh fish keep twice as badly as meat"; Brief 5 §3b rule.

13. e98d893a (2026-11-14), sure: Test: the set catch reads 1 - e^(-x) through wild.chance after the 4c merge. [files: tests/test_cybertron2_wild_sets4c.py]
   -> Build brief 4c, then the merge of the wild layer (briefs 1 to 4c, waves 2 to 4) and the peoples worlds into... (W-36)
   rests on "wild.chance after the 4c merge"; Follows the 4c merge.

14. D2-229 (2026-11-17), likely: One fish stock per water body: a lake's resident fish are one stock, sized by the whole lake and fished from every water parcel on it, and the wild layer's fish in its areas are the same stock; a river's resident fish are one stock per reach ; the generator writes the water bodies (lakes and reaches: id, area, the ...
   -> One fish stock per water body, the engine half (D2-229; 37.2's handover 17 Nov, branch `floodplains` d69b52... (W-56)
   rests on "One fish stock per water body"; The decision that thread builds.

15. D2-236 (2026-11-20), likely: Every resolution names who made it [no spec]: `by:` zach (his own words), agent, default or relayed; an agent may resolve what seems obvious, marked as its own, and never as Zach's unless he said so; the last three provisional until confirmed in the digest; `revisit:` on any item; a thread closes only when each open child is moved, closed ...
   -> The design of the records and the workflow (Zach, 20 Nov: "scope out the desired design of how documents ar... (W-66)
   rests on "Every resolution names who made it"; Records design decision.

16. 6ab73ba2 (2026-11-17), sure: : the land in three speeds, places, spread functions, events from stocks, order, floodplains now, harsher places, calibration across a distribution of worlds; spec/environment/land.md; down to (6). [files: docs/cybertron2/proposals/README.md, docs/cybertron2/proposals/environment_systems.md, docs/cybertron2/spec/environment/README.md, docs/cybertron2/spec/environment/land.md]
   -> Environment systems: floods, drought, ice, fire, silt, built from the land's own stocks (W-49)
   rests on "the land in three speeds, places, spread functions"; Environment systems design.

17. D2-234 (2026-11-20), likely: Documents in the web [no spec]: spec files, proposals and session notes keep their place and gain the items' header (summary, threads, area); queries by level (the node in full, a document's rules and open asks in full, its links one line each, nothing further); five edge types (parent, waits_on/blocks, replaces, decides, relates with a reason) and mentions as links; ...
   -> The design of the records and the workflow (Zach, 20 Nov: "scope out the desired design of how documents ar... (W-66)
   rests on "Documents in the web"; Records design decision.

18. 21a939b9 (2026-11-10), sure: Wild region: carriers with pack oxen at Corneby and Weirford (goods, the region's facts, the ways to the wild places), a water mill at Weirford, small households of working adults; generator: built ground with room to build (1.5 cells a household), a world may narrow the people generator's bounds. [files: cybertron2/landgen/settle.py, cybertron2/landgen/write.py, cybertron2/specs/make_wild_region.py]
   -> Writing up the 10 Nov wild-region live run (four villages, 30 days), and its bot baseline (W-29)
   rests on "carriers with pack oxen at Corneby and Weirford"; Matches the four-village wild region described in the thread.

19. 50a4d155 (2026-11-10), sure: Wild brief 4: the rack's nights on the day clock; the capacity guard reads a rack as a source. [files: cybertron2/engine/clocks.py, tests/test_cybertron2_capacity.py]
   -> Build brief 4 (hunt_and_fixes.md, W-24): stage A the hunt over time, B shelter in levels, C the gates' fixe... (W-27)
   rests on "the rack's nights on the day clock"; Brief 4 build fix.

20. 3933be82 (2026-11-10), sure: Wild region: seed 7 with nine households of 37 people (most adults, a few children); planted memories for the carriers and a growth family; Haiku-only, Opus-only and a Fable 5.2 seat; trade lines by village; generator: warn_only lets a world make a default check a warning. [files: cybertron2/landgen/write.py, cybertron2/specs/make_wild_region.py]
   -> Writing up the 10 Nov wild-region live run (four villages, 30 days), and its bot baseline (W-29)
   rests on "Wild region: seed 7 with nine households"; Seeding the wild region's households and model seats.
```
