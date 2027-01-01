---
id: docs/cybertron2/proposals/mechanics.md
kind: proposal
updated: "2027-01-01"
---
# What a mechanic is, what each must have, and which worlds test it

*proposal · discussion · `docs/cybertron2/proposals/mechanics.md`*

> what a mechanic is, what each must have, a first list of 68, and the kinds of world that test them


**Status:** discussion (2 Jan 2027). A first list only; nothing enforces it.
**Owner:** 37.4. **Thread:** [[W4-7 Small worlds that test one mechanic at several levels, so a failure…|W4-7]]. **Builds on:** `mechanic_trials.md`, `test_infrastructure.md` (§2 cards, §4 coverage), `capability_driven_development.md` (the card).

## Summary

- **A mechanic is a rule of the world that can work or fail on its own:** something a person does, or that happens by itself, turns one state into another.
- **It is the unit for knowing what is tested,** and nothing else: not for code (a feature is), nor for content (a row is).
- **Every mechanic has one owner:** a feature, or `society` or `minds`. Tests that cross owners belong to none, and name the mechanics they touch.
- **Test worlds are made from the mechanics they test,** not kept as files.

## In Zach's words (2 Jan; spelling corrected)

> What would you classify as a mechanic? What even is one and is it a useful classification? What should be required of one (this could be part of the auto documentation where it shows current mechanics etc?) and should mechanics always be grouped by feature? I imagine a feature should probably own its mechanics? Though what if there are things we want to test that go across multiple interconnected systems? Is that just a different type of test world? Partly when I was asking about reorganising this I was thinking of the various test worlds, since it would make sense to generate the ones for specific mechanics or longer processes etc.

## The proposal

### 1. What is one

It passes three tests: (a) it is one sentence of cause and effect; (b) it can break while its neighbours still work; (c) a small world can show it, and the journal say whether it happened.

| Is not a mechanic | Why | Example |
|---|---|---|
| a row | same rule, other numbers | drying fish and drying meat are one mechanic |
| a feature | a folder of code holding several | farming holds seven |
| a process | several mechanics in a row towards a goal | building a weir; bread from seed |

Two kinds that would fail together are one mechanic; one that can half-work is two. Three kinds: **act** (people choose it), **process** (it happens by itself), **told** (what reaches a person's page). Only an
act has all the trial's levels: nobody can be asked to "want" spoilage, so a process is tested by script alone, and a told one by a rule over runs.

### 2. What each must have

| Required, by hand | Read from the engine or runs | Only where it is meant to be a test of ability |
|---|---|---|
| name, one sentence, kind, owner | its crafts and acts | what ability it tests, the gate, |
| what it needs | how often it is asked for, by model | the expected yield, what would remove it |
| how the journal shows it worked | its open bugs, rules, changes, wiki section | (the card of capability_driven_development) |
| a scripted trial, **or a line saying why there is none** | its latest trial results | |

A check fails if a craft or act belongs to no mechanic, or to two. That is what keeps the list true as the engine grows.

### 3. Worlds, by what they test

| Kind | The world gives | The world leaves out | Owner |
|---|---|---|---|
| **Mechanic** | everything it needs | only the act itself | the mechanic's owner |
| **Process** | the raw start | every step between | nobody: `checks/`, naming its mechanics |
| **Collision** | two mechanics, each ready to happen on the same day | nothing | nobody: `checks/`, naming both |
| **Whole world** | a society | – | as now |

So the first three can be made from the list: a mechanic's world is a base village plus its needs; a process's world is the same with the needs in between taken away. For crafts the engine's tables already
say the place, materials and tools. For `society` and `minds` they do not, and a person writes the set-up. **Not tried yet.**

### 4. The first list

68 mechanics: 50 acts, 14 processes, 4 told. They cover all 178 crafts and acts of the engine once each. 9 have a trial or are part of one.

| Owner | Mechanic | What it does | Kind | Crafts and acts | Asked for, in 11 runs | Trial |
|---|---|---|---|---|---|---|
| farming | **breaking ground** | ground is cleared and broken until it can be sown | act | 6 | 6,909 (10 runs) | none |
| farming | **sowing** | seed put in broken ground becomes a standing crop | act | 2 | 3,686 (10 runs) | none |
| farming | **growth of crops** | a crop ripens by season, soil, weather and weeds, or fails | process |  | not an act | none |
| farming | **tending and harvest** | a crop is weeded and reaped for its yield | act | 3 | 12,119 (10 runs) | none |
| farming | **soil** | cropping wears the soil out, manure and rest restore it | act | 2 | 1,468 (9 runs) | none |
| farming | **guarding crops** | raiders and pests are kept off a field | act | 3 | 5,058 (10 runs) | none |
| farming | **fences and gates** | a fence or wall keeps beasts in or out while it is whole and shut | act | 4 | 1,852 (8 runs) | none |
| herding | **herding** | a herd is watched, moved and brought to grass | act | 2 | 2,909 (11 runs) | none |
| herding | **feeding beasts** | hay is cut and stored, and beasts without feed weaken | act | 2 | 1,645 (10 runs) | none |
| herding | **milk** | a cow in milk gives milk for work | act | 1 | 619 (10 runs) | none |
| herding | **slaughter** | a beast becomes meat and hide | act | 1 | 112 (9 runs) | none |
| herding | **breeding and loss of beasts** | herds breed, sicken, stray and die | process |  | not an act | none |
| wild | **gathering wild food** | food is picked where and when it grows, and thins as it is taken | act | 3 | 20,049 (10 runs) | none |
| wild | **hunting** | a beast is found, and killed or lost, alone or in company | act | 5 | 3,364 (10 runs) | none |
| wild | **snares and nets** | gear is set, catches by itself, and is gone back to | act | 2 | 299 (10 runs) | none |
| wild | **raiders and vermin** | foxes, rats, boar and birds take stock, stores and crops unless kept out | process | 1 | 2,303 (10 runs) | none |
| wild | **dangerous beasts** | beasts hurt and kill people | process |  | not an act | none |
| wild | **wild populations** | kinds breed, move and run dry by place and season, the fish runs among them | process | 1 | 0 (0 runs) | none |
| waters | **fishing by hand and line** | fish are taken from a water's shared stock | act | 2 | 8,714 (10 runs) | none |
| waters | **set fishing gear** | traps, nets and lines fish by night and can be wrecked by a spate | act | 4 | 8,016 (10 runs) | none |
| waters | **weirs** | a crew builds across a river, and it takes a share of each run | act | 1 | 8 (4 runs) | weir |
| waters | **river** | the river rises, floods, freezes and falls with the weather | process |  | not an act | none |
| woods | **felling** | trees become timber, and a wood thins and grows back | act | 1 | 749 (10 runs) | none |
| woods | **firewood** | dead wood and young growth are gathered to burn | act | 2 | 5,530 (10 runs) | none |
| woods | **withies and poles** | rods are cut for weaving and building | act | 1 | 2,153 (10 runs) | none |
| woods | **stone and ore** | stone and ore are dug where they lie | act | 2 | 261 (8 runs) | none |
| weather | **weather** | each day has weather, which changes work, warmth and land | process |  | not an act | none |
| processing | **cooking and milling** | raw food becomes food that feeds more | act | 10 | 713 (10 runs) | none |
| processing | **preserving** | food is dried, smoked or salted over nights and then keeps | act | 11 | 4,327 (10 runs) | smoking |
| processing | **salt** | salt is made from sea or brine | act | 3 | 304 (8 runs) | none |
| processing | **charcoal and copper** | wood and ore become charcoal, copper, tools and coin | act | 4 | 276 (7 runs) | none |
| processing | **cord and cloth** | plants become cord, thread and cloth goods | act | 6 | 12,756 (10 runs) | none |
| gear | **making gear** | tools, traps, vessels and carts are made | act | 25 | 4,587 (10 runs) | none |
| gear | **tools** | a tool makes work go faster and wears out | process |  | not an act | none |
| gear | **mending gear** | worn gear is mended, or is lost | act | 1 | 489 (9 runs) | none |
| building | **raising buildings** | ground and materials become rooms | act | 6 | 743 (10 runs) | none |
| building | **fittings** | a building is fitted for a use: beds, bins, oven, mill | act | 18 | 883 (11 runs) | none |
| building | **damage and repair** | weather and fire break a building down and work restores it | act | 1 | 5,316 (10 runs) | none |
| building | **monuments and writing** | posts, stones and cairns are raised and written on, and read | act | 5 | 46 (7 runs) | none |
| building | **sleeping places** | each person sleeps in a bed, on a floor or outdoors | act | 2 | 3,346 (11 runs) | guest |
| building | **hearth and warmth** | fuel burns at night, and cold harms those without it | process | 1 | 262 (11 runs) | none |
| stores | **storing goods** | goods are put in and taken from stores and hands | act | 1 | 4,130 (11 runs) | none |
| stores | **who may use a store** | a store is open to some people and not to others | act | 2 | 542 (11 runs) | none |
| stores | **carrying** | what one carries is limited, and slows or stops a journey | process |  | not an act | none |
| stores | **spoilage** | goods go off by kind, place and season | process |  | not an act | none |
| roads | **moving about** | a person goes to another place in the village | act | 2 | 20,030 (11 runs) | none |
| roads | **journeys** | a party travels for days between villages and meets what is on the road | act | 1 | 38 (1 runs) | none |
| life | **eating and hunger** | people eat each night, or weaken and starve | process |  | not an act | none |
| life | **work and rest** | a day has so many units, and overwork costs | act | 2 | 2,979 (11 runs) | none |
| life | **children** | a couple conceive, a child is born | act | 3 | 3,852 (11 runs) | child |
| life | **care** | babies and the sick live or die by being looked after | act | 1 | 13,979 (10 runs) | care |
| life | **sickness and wounds** | illness spreads, wounds heal or kill | process |  | not an act | none |
| life | **age and death** | people grow, age and die, and what they held passes on | process | 1 | 366 (11 runs) | none |
| life | **the dead** | bodies lie, foul a place, and are buried or burned | act | 2 | 1,892 (11 runs) | none |
| society | **joining a household** | people join, leave and found households | act | 4 | 129 (10 runs) | none |
| society | **household rules** | a household keeps standing rules for work, food and stores | act | 2 | 35 (6 runs) | none |
| society | **giving** | goods pass from one person to another | act | 1 | 4,154 (11 runs) | none |
| society | **trade and debts** | goods are offered, accepted and owed for | act | 2 | 683 (11 runs) | trade |
| society | **hosting** | a guest is let into another household's house | act | 1 | 488 (11 runs) | guest |
| society | **land claims** | land is claimed, kept by use, and let go | act | 2 | 75 (9 runs) | none |
| society | **theft and violence** | people take, guard, rob and fight | act | 2 | 142 (11 runs) | none |
| society | **meetings** | people are called together to settle something | act | 2 | 151 (6 runs) | none |
| society | **crews** | several people do one piece of work that one cannot | act |  | not an act | weir |
| minds | **talk** | what is said aloud or privately reaches those it was meant for | told |  | not an act | none |
| minds | **memory** | what a person writes down comes back to them | told |  | not an act | none |
| minds | **noticing** | people sense what is near and true, and not the rest | told |  | not an act | none |
| minds | **teaching and learning** | a craft passes by teaching, watching and practice | act | 3 | 728 (11 runs) | lesson |
| minds | **being told what came of it** | each act is done, or the person is told why not | told |  | not an act | none |

Counts are of acts asked for, not done, and are rough: a word such as "snares" can mean making or setting them, and `tend` is one act for several mechanics.

## Open questions

- **Is 68 too many?** It is about twice 37.4's guess beforehand. Merging by owner would lose the use: "farming works" says nothing.
- **`society` and `minds` have no feature folders** in the overhaul; who owns theirs is arch's to say.
- Whether the list waits for the feature folders, or starts as one file in `checks/` and is split later (37.4: the second).

## History

- 1 Jan 2027: accepted in part: [[D4-136 The trials' results are kept|D4-136]] (The trials' results are kept: one line a try, by engine version, with the runs t).
- **2 Jan 2027:** written at Zach's asking, with the list made from the engine's tables and the acts of eleven runs.
- **1 Jan 2027:** the list is in `checks/mechanics.yaml` with a test that every craft and act is in exactly one (pull request 206). Default taken: Zach said "go and build the stuff to test" and did not answer on the grain ([[Q4-10 Whether the first list of 68 mechanics is at the right grain, and may…|Q4-10]]).

## Sources

`docs/review/38_space_engine/85_mechanics/` (the list as data, and the script that checks it); `mechanic_trials.md`.
