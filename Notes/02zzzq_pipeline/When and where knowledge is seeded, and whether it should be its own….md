---
id: docs/review/37_growth/02zzzq_pipeline/knowledge_seeding.md
kind: note
updated: "2026-12-08"
---
# When and where knowledge is seeded, and whether it should be its own stage

*note · `docs/review/37_growth/02zzzq_pipeline/knowledge_seeding.md`*


*§5's cut decided as [[DV-13 The society is made in two stages|DV-13]] (8 Dec) and built as A4c (`design/07_build_plan.md`); the elder rules (§3) are still open ([[QV-16 Whether knowledge|QV-16]]).*

8 Dec 2026, c2viz ([[WV-8 The lean generator rebuild, built|WV-8]]). Zach, 8 Dec: "when is the knowledge seeding stage? Really isn't that it's own stage, related to capital
and livelihoods, but also consdiering elderliness etc.?" This note answers from the code as it stands after [[DV-12 The people stage has one build, backward|DV-12]] (backward the
one people build). It proposes; nothing here is decided. The design package's version of the same part is
`design/05_society.md` §2.3 (the defects) and §3.4 (stage `livelihoods`, with knowledge); `proposals/world_as_built.md` lists
"the knowledge stage" as an open item (§ "What is left", item 9).

## 1. Where knowledge is written today: five places, three times

| When | Where | What it writes | Reads age? |
|---|---|---|---|
| Generator, stage 7 `make_people` | `engine/generate.py` `spec_from_tree` (knowledge loop) | each person's line crafts at an age-graded level and skill ([[D2-52 Skill by practice on all work|D2-52]]: `1.0 + 0.0125 * (age - 18)`), other lines' crafts as `aware_of` | **yes**, but in a generated world it writes nothing: the lines landgen passes carry no crafts (`society.people_facts`: "the people were written with no crafts"). Only the 11 hand-written bases reach it. |
| Generator, stage 7b `make_livelihoods` | `engine/livelihoods.fill` (via `landgen/society.make`) | bands (expert, capable, broad), experts and specialisms, apprentices, each person's crafts at a level and keyed skill, keepers, gear, neighbours' `aware_of`, the founders' lines; then `society.people_facts` (concerns, trade, a youth's aim) | **order only**: the head first, then the eldest, so experts are the oldest adults or elders; a youth past mid-youth may be apprenticed. The skill is a keyed draw inside the band's range, with no age term. |
| Generator, after 7b | `landgen/write._seed_ways` | the hidden ways (one or two grown people at the village end, rangers first), the wild places known to the trades that use them | no |
| Engine, at load | `World.__init__` → `knowledge.seed` | the spec's knows into the store; basic work known; a seeded mason also walls ([[D4-97 Decisions on 38.51's list|D4-97]]) | no |
|  | `knowledge.seed_world` ([[D2-129 Dibbling at least one person in the whole world knows it by default|D2-129]]) | each `KNOWN_SOMEWHERE` craft (dibbling) nobody knows, to one keyed **adult** whose trade fits | stage `adult` only: **elders are excluded** |
|  | `wild.seed` → `methods.seed_by_land` ([[D2-204 People answer the wild by general methods, not a technique per kind|D2-204]] §6) | each household's take methods by the wild kinds about its village; members familiar with those kinds | no |
|  | `perceive.seed_knowledge` | where one's kin live, the places one knows of, one's household's beasts, customs | no |
| Engine, in a run | `world.py` births | a newborn knows children's work | (newborn) |

Two consequences worth saying plainly:

- **What a generated world's people know cannot be read from the world file.** Measured on twin bays (05 §2.3): 280 knowledge
  records in the file, 485 in the state at load with no packs, 610 with `[wild, water]`. And the generator itself builds an
  engine `World` to learn what the load will add (`society.by_land`), which is the same defect from the other side.
- **Age barely enters.** The only age-graded rule ([[D2-52 Skill by practice on all work|D2-52]]'s skill by years) is in the path generated worlds no longer take. In
  `fill`, age decides who is expert, not how skilled anyone is: a 24-year-old expert and a 58-year-old expert draw from the same
  range. Elders are treated as prime workers in `fill`, and are passed over for the rare craft at load.

## 2. Is it its own stage?

Yes, I think so, with one constraint that decides where it goes.

**Why its own.** The livelihoods decision is per household: which rows it lives by, given its land and capital. Knowledge is per
person, and reads things the household's living does not: age (years at a craft), the line one was born in (a craft carried by
marriage), the land about the village (methods by land, which needs ecology), kin (who taught whom), and the ways. Folding it into
`livelihoods`, as 05 §3.4 does, makes one stage decide two different things; split, each has its own layer (`livelihoods.json`,
`knowledge.json`), which A4b's runner can rebuild from.

**The constraint.** Two things downstream read knowledge, and one of them can send the loop back:

- **Hands** (capital to persons): each holding's keeper and the gear each person carries are chosen by who knows the working
  crafts (`fill`'s keepers, `:405-420`; gear, `:428-440`). So they come after knowledge.
- **The run gate** (P3, M1) reads who knows what and can bar a household's living, which rewrites the holdings
  (`society.make`'s rounds). So knowledge sits inside that loop, not after it.

So the order would be: **holdings** (capital to households) → **livelihoods** (the rows each household lives by) →
**knowledge** (who knows what, at what level and skill) → **hands** (keepers and gear to persons) → **gate**, with the gate's
refusal going back to holdings as it does now. Then the ways and the kin/places knowledge, which nothing in the loop reads, close
the stage after the loop ends.

**What it would read and decide.**

| Reads | Decides |
|---|---|
| the households' rows (livelihoods) | bands, experts, specialisms, apprentices, by the row and the household's working people |
| capital (holdings, buildings, herds) | which specialism an expert takes: the one that works the most valuable holding (today's rule) |
| each person's age and stage | **skill by years at the craft** within the band's range ([[D2-52 Skill by practice on all work|D2-52]]'s rule brought into `fill`); apprentices from mid-youth |
| birth line, marriage | crafts carried from the birth line (`source: carried`, [[DV-2 A craft a person brought by marriage from their birth house|DV-2]]) |
| ecology about the village | methods by land (today at load), each member's familiarity with the kinds |
| roads and wild places | the hidden ways and wild places, by trade **and by age** |
| `KNOWN_SOMEWHERE` | the rare craft to one person, **adult or elder** |
| kin, places | what each knows of kin, places, beasts, customs (today at load) |

## 3. Elderliness, concretely

What "considering elderliness" could mean, as separate rules (each a choice for Zach; none built):

1. **Skill by years practised.** Within the band's range, the keyed draw is shifted by years since the craft was learned, so an
   elder expert is at the top of the range and a young one at the bottom. This is [[D2-52 Skill by practice on all work|D2-52]]'s rule, which generated worlds have lost.
2. **Elders hold the rare and the old.** The `KNOWN_SOMEWHERE` craft, the hidden ways and the far wild places go first to elders
   (today: an adult; rangers). An elder dying then loses something, which is a real dependence to design from
   (`docs/scenario_design.md`: leverage and dependence).
3. **Elders as teachers.** An apprentice is placed with the household's elder expert where there is one (today: the first
   expert).
4. **Not knowledge: the body.** That an elder works less or tires sooner is the needs and body side (frailty, the arch session's
   needs), not this stage. The knowledge stage should not lower an elder's skill to stand in for it.

What would make the case false: if the gate and the runs only ever read band and level, never skill or who holds the rare
things, then (1) to (3) change the file and nothing that happens in a run. Rule 2 is the one that changes a run for certain
(a craft or a way held by someone likely to die soon); rule 1 matters only if skill changes outcomes enough to be seen.

## 4. What it would take, and whose it is

- `engine/livelihoods.fill` is 37.2's (`world_as_built.md` §5, row 7); `knowledge.seed_world` and `methods.seed_by_land` are
  37.4's and the wild pack's. Splitting `fill` and moving the load-time seeding into the generator crosses both; the load keeps
  only "seed the store from the file".
- Hand-written worlds also go through `fill` (u11), so the split must keep `fill` callable on a hand world.
- Cost: of the order of A3's livelihoods work. It should come after A5 (the engine reads the built world), since moving the load's
  seeding is part of what A5 changes.

## 5. Knowledge with keepers and gear: one stage (added 8 Dec)

Zach, 8 Dec: "should keepers and gear be built alongside each other after livelihoods? Because they are coupled? Knowledge and
capital?" Yes. Reading the couplings in `fill` (`livelihoods.py:279-440`):

| Direction | Where |
|---|---|
| household capital → knowledge | an expert's specialism is the one that works the household's most valuable holding (`:290-300`) |
| person capital → knowledge | a holding no expert keeps needs a capable hand, so a broad member is raised to capable (P1, `:325-336`) |
| knowledge → person capital | a holding's keeper is its specialism's expert, else the first able hand, head first then eldest (`:399-418`) |
| knowledge → person capital | gear by level: six traps to a capable setter, the gill net to the weir's expert, a hand line to each angler (`:419-440`) |

The second row runs against the order of §2 (knowledge, then hands): P1 is the knowledge rule bent to make a keeper possible.
So the cut is not knowledge against capital but **the household against the person**: the household's living and its holdings in
one stage (the rows it lives by, the land and buildings it holds); who in it knows what, keeps what and carries what in the next,
solved together. Order: holdings (household) → people's work (knowledge, keepers, gear) → gate, with the gate's refusal going
back to holdings. Age belongs in the second: an elder who owns but no longer keeps, an elder expert keeping with a younger capable
hand, gear to the working members.

## 6. Two kinds of knowledge (added 8 Dec)

Zach, 8 Dec: "knowledge being both skills and seeded knowledge?" The engine keeps two kinds, in two places:

| Kind | In the state | Written today |
|---|---|---|
| **Know-how**: crafts at a level and skill; crafts seen (`aware_of`); familiarity with the wild kinds | `s["know"]`; `mind.familiar` | the work stage ([[DV-13 The society is made in two stages|DV-13]]), except familiarity, still at load (`methods.seed_by_land`) |
| **Know-that**: where one's kin live; the places one knows of and their roads; one's household's beasts; customs; family lore ([[D4-105 Sowing windows are lore, not rules|D4-105]]); one's own kept lines; the hidden ways; where seeded things lie | `mind` (`kin`, `places`, `lasting`, ...) | the ways in the work stage (`_seed_ways`); a person's memories and ties in the people stage (`spec_from_tree`); everything else at load (`perceive.seed_knowledge`, `lore.seed`, `things.remember`): on twin bays 1,406 kin entries and 170 known places, none in the file (05 §2.3) |

[[DV-13 The society is made in two stages|DV-13]] covers know-how only. Know-that reads the finished world (where everyone lives, the roads, the herds, the things in
stores) and nothing in the gate's loop reads it, so it fits a last stage of its own after work, outside the loop: **what each
knows of the world**. The dependence runs one way (the hidden ways go first to those who know the ranging crafts), which is what
justifies a stage boundary. The memories of the past stay in the people stage, since they are written from the tree. Familiarity
with the wild kinds is know-how and belongs in work. Age enters here too: an elder knows more places and more lore, a child
fewer. What would make this false: a skill that depends on a place known (a method usable only where one knows the ground); none
does today (methods by the land read the land about the village, not what a person knows of it).
