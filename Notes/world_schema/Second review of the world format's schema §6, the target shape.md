---
id: docs/review/37_growth/02zzzq_pipeline/world_schema/fable_review_2.md
kind: note
updated: "2026-12-09"
---
# Second review of the world format's schema: §6, the target shape

*note · `docs/review/37_growth/02zzzq_pipeline/world_schema/fable_review_2.md`*


**For:** c2viz ([[WV-8 The lean generator rebuild, built|WV-8]]), asked for by Zach. **Reviewed:** `docs/cybertron2/proposals/world_schema.md` at `ac8038ff` (574 lines),
chiefly §6 (the open ask to take it is [[QV-25 The world format|QV-25]]). **By:** the same independent reviewer as `fable_review.md`. **Date:** 9 Dec 2026.

Each claim is marked **read** (I read the lines cited), **ran** (I ran something) or **inferred** (my reasoning from what I read).
Nothing was committed and no other file was edited. This review does not repeat the first one; where the first review's survey
(its §6) is the evidence, I cite it.

## Verdict

§6 is a better target than §1 to §5 and should be taken as the direction: three things kept apart (the world, the run, the
making), sections by coarse domain with one writer each, engine units, no compiled `world.yaml`, one loader for two forms. I
would not take it as written. Four things in it do not hold up against the code, in this order of consequence:

1. **"Holdings runs the fill in memory as a check" is the single economy stage under two names.** The fill is the whole of the
   work stage's computation. Either say so and take one stage, or have holdings check only what its own draw decides (§3 below).
2. **The people stage is not only kin and bodies: it draws the social ties** (a feud and its second claim, two debts as
   agreements, friendships, old love) and writes them as relations and memories. §6.2 gives `rights` to holdings and relations and
   memories to minds, so three sections have a hidden second source. One of those ties is already lost in generated worlds today
   (§2 below).
3. **"All content stored" is right for amounts and wrong for rule parameters, and its stated reason ([[DV-18 Three versions are always kept and recorded with every built world…|DV-18]]) does not support
   it.** It also leaves the 117 test sites and every `physics` arm without an answer (§4 below).
4. **About twenty keys the engine reads have no home in §6.2, and about ten have two** (§1 below).

The stage order (people before holdings) is sound. §6.7's order of work is sound, with one caution about [[DA-17 Society is separate from physics|DA-17]] (§5).

## 1. The thirteen sections against what the engine reads

Method: I set §6.2's lists (**read**, `world_schema.md:330-396`) against the first review's survey of the seed steps and the
run-time reads (`fable_review.md` §6; the run walk found 438 paths, 54 read only during the run, **ran** in round 1). I did not
re-run the walk. A key is an orphan when §6.1 and §6.2 name no home for it; "two homes" when two sections, or two writers, would
each hold or decide it.

### 1.1 Orphans (the engine reads them; §6 names no home)

| Key | Read at | What I would do |
|---|---|---|
| `wild.knobs`, `wild.kinds_off`, `wild.runs_off`, `wild.resident_fish`, `wild.history_years`, `wild.legend_scale`, `wild.methods_known` | the wild seed and the history (`fable_review.md` §6); the stock filter `world.py:1065` with `wild/switches.py:87` (**read**) | name them in `rules` (they are stated and they change the ecology section); `history_years` and `legend_scale` are read by the ecology stage only and belong in the statement, not the world |
| `runs_set_nights` | `wild/river.py:342,420`, `founders` (**read**, round 1) | `rules` |
| `gate.waive`, `gates` | the start gate (`gate_check.py`, `gates.py`) (**read**) | a run setting if a run may waive a gate; a rule if only the maker may. This is a decision, not a detail: it says who may start a world the gate refuses |
| `skills.depth` | `founders.seed_world` and the gate (**read**, round 1) | `rules` (it is not per household, so it does not fit `work`) |
| `systems` | `packs.py` (**read**, round 1) | `rules`, beside packs |
| `generated.by`, `generated.world`, `generated.cells` | the run's keep-land path `run.py:878`; the viewer `c2viz/ground.py:32,288,324` (**read**, round 1) | §6.1 puts all of the making outside what the engine reads; the run does read these. Give the run the world's id and the cells' path from the directory, and delete the key |
| parcel `ground` | `world.py:1077,1092` (**read**, round 1) | `places` if it is a land property, `farming` if it changes with breaking: say which |
| person `born_line`, `widowed_of`, `gap_until` | life and births (**read**, round 1) | `kin` (the first two), `bodies` (`gap_until`, beside pregnancy) |
| person `interests`, `pinned` | prompts and memory (**read**, round 1) | `minds` |
| person `role` | head of household | drop it; `kin` holds the head |
| `stock_mouths` | load-time stocking (**read**, round 1) | goes if nothing is stocked at load; say so |

`cold_days` has a home (the run's script) but is read in `World.__init__` (`world.py:142`, **read**), not by the run: under
§6.4 `World` is built from sections, so either the constructor also takes the script or `cold_days` is a rule. The same question
stands for scripted weather wherever the ecology stage's history weathers its years; I did not trace that (**not checked**).

### 1.2 Two homes, or two writers

| Fact | The two | Why it matters |
|---|---|---|
| the claims | `rights` is holdings' (§6.2); the people build appends a claim (`generate.py:209`, **read**) | §2 below |
| the seeded debts | `rights.agreements` is holdings'; the people build draws them (`generate.py:219-226`, **read**) | §2 below |
| relations and memories | `minds` (§6.2, `world_schema.md:395`); drawn in the people build with the feud, debts, friendships (`generate.py:210-225`, **read**); and read as kin structure by `perceive.seed_knowledge` (`perceive.py:58-64`, **read**, round 1) | the kin fact (who is whose mother) and the held tie (bad blood) are one string today; they must be split before either section has one writer |
| what a person carries | `work` ("what each carries"); the kit is decided by holdings' draw and handed to heads (`society.py:373-377`, **read**) | one section, two deciders. Either the kit is a holdings output in `gen/` that work renders, or it is `things` |
| a parcel's fertility | `places` (base) and `farming` (where it differs) | by design, but then the engine merges two sections to get one number; say which wins and test it |
| mineral stocks against living stocks | `places` against `ecology` | the engine reads all of them through one `res` table on the parcel ([[D4-100 The world record's shape is declared and versioned|D4-100]], one name). Fine as a file split, but the loader then builds one table from two sections and a stock's home is decided by its kind, which the schema must list |
| water bodies and their fish | `places` against `ecology`; `waters.seed` sums the parcels' fish into the body (`waters.py:24-48`, **read**, round 1) | the body's fish is derived from the parcels' or stored twice: say derived |
| wild areas | `places` (the areas) against `ecology` (the wild state); the state aliases `wild.land` (**read**, round 1) | workable; name the join key |
| a seeded thing's `known_by` | `things` against `minds` ("things known") | pick `minds`; else `things` has a second writer |
| customs | `minds`: "as stated" and as kept lines ([[DV-15 The minds stage reads its own words in the statement, under…|DV-15]]) | one fact in two forms in one section. Keep the stated customs in the statement and the making; the world holds the lines |
| `children` | `rules`; also read as a prompt setting (`core.py:113`, **read**, round 1) | one key doing two jobs, as `seed` did; split it |
| hens | `buildings` (store goods), written by holdings; seeded by the ecology step today | fine, but it is a move, and the wild-off world still needs them |

### 1.3 The claim that the thing no longer says who holds it

§6.2 makes `rights` "the only record of holding": no `holder` on a parcel or herd, no `household` on a building. Today
`homes`, `seed_houses` (`world.py:1199-1205`), the gate, the fill, `peoplegen/world.py:40-49` and `generate.py:134` read
`building.household`, and holdings writes `holder` on parcels while `claims` stays empty (`write.py:581`) (**read**). So this is
not a format move. It is the claims redesign that [[DA-17 Society is separate from physics|DA-17]] put on hold (§5). I would keep `household` and `holder` in the file
until that is settled, in the section of the thing, written by holdings, and say `rights` holds only what is not a plain
holding (shared rights, disputed claims, agreements).

## 2. Can people run before holdings?

**Yes, for what the proposal claims; no, for what it leaves out.**

What holds (**read**):
- `peoplegen/world.py:38-48` (`homes`) reads the lines and the houses only to map a line to its place, falling back to the first
  node; `road_days` reads roads; `build` reads the population and the nodes.
- In the generated path the lines handed over are `{place, acting, min_adults}` only (`write.py:539`), so the people build reads
  no crafts, tools or holdings from them: `spec_from_tree`'s reads of `crafts`, `tools`, `holdings` per line
  (`generate.py:247-248, 258-259, 290-298`) are for hand worlds. Knowledge is the work stage's ([[DV-13 The society is made in two stages|DV-13]]).
- The population is already planned before any land (`plan_people`, `write.py:440-454`), and `make_people` refuses a build whose
  people differ from the plan (`write.py:612-615`).
- `_merged_for_people` gives the build the settings (`lifespan`, `calendar`, `cast`, `household_models`); the first two are
  rules, the last two are the run's and must leave the build, or the world's id again depends on the cast.

What the proposal misses (**read**):
- **The feud reads the claims.** `generate.py:200-209`: a feud "over who has the right to" a field is drawn only if one of the
  two households claims a field, and it then appends a second claim, grounds custom. With people first there are no claims, so
  the feud is always "a pig that went missing". That is already so in generated worlds (claims are `[]`, `write.py:581`), so
  nothing is lost against today; but the field feud, which is the better seed of a dispute, then needs to move to holdings or
  after it.
- **The debts are dropped today.** `generate.py:219-226` gives the debtor and creditor a relation and a memory ("you owe them 2
  grain from last winter") and appends an agreement. `make_people` copies back only `agents`, `tree`, `history`, `generated`
  (`write.py:616-618`). So in every generated world two people remember a debt that has no agreement behind it. This is a
  present fault, independent of §6, and worth its own record.
- **`generate.py:325-332` sizes beds, building size and stock to the people.** In the generated path this result is thrown away
  (same lines), so people-first loses nothing; the hand-world path still relies on it.

So: the people stage has a third output, the ties (feud, debts, friendships, old love), that is neither kin nor bodies. I would
name it: the people stage writes a `ties` table (who, what kind, how long ago, over what) in `kin` or in `gen/`; holdings turns
a debt into an agreement and a field feud into a second claim; minds turns each tie into relations and memories. Then every
section has one writer and the dropped agreement comes back.

**An error in the stated benefit.** §6.3 says holdings "then sizes beds, stores and herds to the actual mouths, not the planned
ones (`_mouths`)". `_mouths` already returns the planned tree's counts (`write.py:550-556`), and the check at
`write.py:612-615` makes planned and actual equal or the build fails (**read**). The benefit is nil in numbers. The real
benefit is that holdings could read ages and sexes (who can work, who is nursing), which the plan's `working` count only
approximates. And `write.py:615` is the error line of that check, not where "the land is sized to them".

## 3. The gate inside holdings

**As written it does not keep [[DV-13 The society is made in two stages|DV-13]]'s two stages; it keeps their names.**

What the fill is (**read**): `society.fill` (`society.py:364` on) sets each household's livelihood rows, calls
`livelihoods.fill` (`livelihoods.py:255` on), gives the kit to heads, writes the people facts and the weir crew.
`livelihoods.fill` reads every person (household, stage, age, pinned band) and writes bands, specialisms, levels, skills,
keepers, apprentices and gear. That is everything §6.2 lists under `work`. A holdings stage that runs it in memory and hands the
result over through `gen/` has done the work stage's job; the work stage then prints it. And an arm that varies the work on
fixed holdings (the reason §6.3 gives for refusing one economy stage) would produce a work section the kept holdings were never
checked against.

What the gate's refusals actually need (**read**):
- P3 (`gate_check.py:72-84`) needs each household's livings and the covers and springs of the world's parcels. It reads the
  livings from the members' `livelihoods`, which the fill writes, but the holdings draw already has them per household. It needs
  no person's knowledge. (It also checks the fit against all the world's parcels, not the village's; a fault of its own.)
- M1 (`gates.py:279-286`) needs, per craft, a source of each input within a day (`_source_within`, over an engine world: the
  parcels' stocks and the stores). The crafts come from `_crafts` (`gates.py:191-207`), which reads the members' knowledge, but
  the core ones are exactly those in the household's own livelihood rows (`_own_crafts`, `gates.py:176-190`); the others are
  "carried" and only warn.
- `gate_check.check` builds a `World` (`gate_check.py:171`), and a world with `agents: {}` is already accepted
  (`write.py:808`).

So (**inferred**) the refusals that send a living back can be decided from holdings' own draw, the places and the ecology
section, with no fill: P3 and core M1 computed from the livelihood rows. That is what `05` called the gate's rules as
constraints on the draw. I would write §6.3 that way:

- holdings applies P3 and core M1 from its rows, inside its rounds, and keeps the round with the fewest refusals;
- work fills, and writes only `work`;
- the whole gate runs after work and again after minds, as a check that **refuses the build** and never redraws.

This is a real two-stage design and it supports the work arm. It also changes [[DV-13 The society is made in two stages|DV-13]]'s words ("then the run gate, whose refusal
of a living goes back to holdings", `DECISIONS.md:564`): the refusal no longer goes back from the gate; a build the late gate
refuses fails. That is Zach's to decide, as §6.3 says, but the ask ([[QV-25 The world format|QV-25]]) should put it this way and not as "the fill in
memory". If a gate check turns up that cannot be decided without persons' knowledge, then neon's single economy stage is the
honest answer for that check, and I would rather take it than keep a second stage that only writes out the first's result. I
did not run the two forms against each other to see whether core-M1-from-rows refuses the same households as the full gate
(**not checked**); that is the test to run before deciding.

One smaller point: `_source_within` needs engine state. With every stock stored (§4), holdings can read sources from the
`ecology` and `places` sections and its own stores without building a `World`, which is the one clear gain storing gives the
generator.

## 4. Storing every stock

**Store the amounts. Do not store the rule's parameters. And [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]] is not the reason.**

- **What a stock record holds (read).** `forests.seed` returns `{S, K, r, kind}` with `r = grow / year` (`forests.py:19-44`);
  the willow `{S, K, K0, r: 0, renewal: "willow"}` (`wild/willow.py:45`, K0 read at `:63-64`); the shallows
  `{S, K, r, renewal: "shallows"}` (`wild/water.py:97`); the grass from `physics.cattle` (`world.py:1068-1073`). Growth reads
  `S`, `K` and `r` from the record (`renewal.py:38,44,97,103`). So `S` and `K` are content and `r`, `renewal`, `K0`,
  `response`, `run_*` are the rule's parameters copied onto the record. Storing whole records freezes the engine's growth rates
  into every world; a change to the definitions' rates would silently not reach a built world. Store `S`, `K` and `kind`; the
  engine attaches the rest from the definitions at load. That is structure, by §6.5's own test.
- **The woods read their own day-0 values (inferred from the above).** Nothing breaks: growth reads the record whether it was
  derived or stored. The one case to pin is `K0` for the willow, which is a day-0 value kept for later; it is content and must
  be stored.
- **[[DV-18 Three versions are always kept and recorded with every built world…|DV-18]] does not force storage (inferred).** §6.5 argues a derived stock "depends on the engine's code, so the same world id
  would hold different stocks under two engines". [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]] records the engine's hash with every run precisely so that is
  attributable, and the same argument applies to a building's size from its rooms and to every rule of the run, which §6.5
  keeps derived. The reasons that do hold are: one implementation instead of two (the generator and `capacity` no longer build
  a `World` to learn the stocks), holdings reading sources from a section (§3), and a world a person can read. Say those.
- **The capacity model (read).** `capacity/interface.py:66-71` calls `forests.seed` itself, with the default year length, where
  the engine passes `4 * season_len` (`world.py:1060`). So the model and the engine already can disagree on a wood's growth
  for any world whose year is not the default. Storage does not fix that (it is the rate, not the amount) and the
  "Alternatives" worry that storage would make them disagree is backwards: they disagree now. `capacity/model.py:59-64` builds a
  `World`; with stocks stored it can read the section.
- **Hand-made and test worlds (read, round 1: 117 `World(` sites in 65 test files).** They state no grass, woods, willow or
  shallows and rely on the load. §3.4 says "a test's small dict world with the wild pack off needs no ecology"; under §6.5 that
  is false, since the willow seed is unconditional (`world.py:1296`) and the grass and woods are laid in `seed_places`
  whatever the pack. So every such world must pass through the ecology stage, and §6.5's "built through the stages" then puts
  the generator in the path of every engine test. I would split the ecology stage: a **default part** (woods, grass, willow,
  shallows from the stated covers; pure, fast, no history, in code the engine's tests may import without the generator) and the
  **history part** (the spin-up). A dict world is completed by the default part through one named call. This is honest only if
  it is not called from `World.__init__`; otherwise it is load-time derivation again.
- **`physics` overrides and arms (read, round 1: `nolabour.yaml` and its kind, a `physics` change over a `base:`).** With
  `physics` in `rules` and "changing it builds a new world", every physics arm is a new world id and a full rebuild, though
  `physics.labour` touches no stock. §2's declared reads are the answer and §6 should use them: each section records the hash of
  the rules it read; a rules change rebuilds only the sections that read the changed rule; the world's id is the hash of its
  sections' hashes. Without that, storage makes arms dearer than today. The same holds for `wild.kinds_off` and
  `resident_fish` (the nutrition arms).
- **Pack switching (inferred).** Stocks are filtered at load by pack and switch today (`world.py:1065`). Stored, a pack switched
  off must mean its stocks are absent from the section (the ecology stage reads the packs) and a present stock of an absent pack
  is refused, which is the proposal's own open question (4) and now has only one consistent answer: refused.

## 5. Against arch's direction ([[DA-17 Society is separate from physics|DA-17]], [[DA-18 The engine's restructure is built on one long-lived branch|DA-18]])

Read: `architecture_overhaul.md` §3 (the kinds table: a state fragment owned by one feature, assembled by the kernel; a seed
step its feature's; a stage a builder satellite) and lines 536-562; `architecture_society.md` §1 to §3 and its history;
`origin/claude/arch-overhaul` is one commit ahead of main (`5d350d0f`, the night as named parts; **ran** `git log`).

- **Consistent:** sections by coarse domain with features declaring their fields inside them matches "state fragment owned by
  one feature"; the generator as a satellite that never builds a `World` matches the stage row; a world-file schema is on the
  overhaul's own list of needs.
- **In conflict: `rights` and `kin` against arch's one `society` section.** `architecture_society.md:49-50` wants "a `society`
  section in the world file, so an arm can change the society on the same land: common land against held plots; households
  against one village store" (**read**). §6.2 spreads that over `kin` (households, head, rules), `rights` and the holders
  implied by `buildings` and `herds`, by writer. An arm of the kind arch names would have to replace parts of three sections.
  Splitting by writer is the right rule for the generator; arch's split is by what physics may not know. Both can hold if the
  section list is: `kin` holds only parentage and partners (a fact of birth, physics' by arch's table), and one `society`
  section holds membership, head, homes, custom, the book's rules and holding, with the people stage writing a membership part
  and holdings a holding part as two named sub-tables. That is two writers in one section by declared part, which the
  proposal's own test can express.
- **In conflict: "claims as the only record of holding".** [[DA-17 Society is separate from physics|DA-17]] marks [[D4-34 Rebuild the M1 engine on the designed general core|D4-34]]'s claims-as-physical-core outdated and leaves the
  claims and agreements split open ([[QA-10 Whether society is its own thin part between the world rules and the…|QA-10]], [[QA-16 Whether a law decides only what the society layer holds|QA-16]] to [[QA-18 Where the line is for what the engine may know about a society|QA-18]], [[QA-56 Whether D4-34's 'claims, hosting, offers and agreements as records'…|QA-56]]); arch's candidate line (§18d) has debts in minds and
  agreements as speech and acts, with no agreements table at all. §6.2 builds the format around a `rights` section with claims
  and seeded agreements. The format should not settle what arch has on hold. Keep today's shape (`holder`, `household`, a
  claims list) in the file until [[QA-18 Where the line is for what the engine may know about a society|QA-18]] is answered, and mark `rights` provisional.
- **Under [[DA-18 The engine's restructure is built on one long-lived branch|DA-18]], what §6.7 step 3 calls "the engine's cut" is several behaviour changes,** each its own commit on arch's branch:
  removing `household` from buildings, `w.rules` for `w.spec`, deleting the renames and `_unit`, and removing each seed step's
  generation. §6.7 lists them as one cut. Arch's branch is at the night's parts, not at the seed steps; step 1 (agreeing the
  sections with arch) is therefore the real gate, and §6.7 is right to put it first.
- **Stale framing:** the file still speaks of the engine's later cut into packages as something to wait for; since [[DA-13 The engine's rework is no longer postponed|DA-13]] the
  rework is under way and [[DA-18 The engine's restructure is built on one long-lived branch|DA-18]] says where.

## 6. Errors of fact and stale text

1. §6.3: "sizes ... to the actual mouths, not the planned ones": they are forced equal (`write.py:612-615`); `_mouths` already
   reads the tree (**read**). §2 above.
2. §6.3 cites `write.py:615` for "the land is already sized to them"; that line is the error raised when they differ. The sizing
   is `plan_people` (`write.py:440-454`) and `SO.plan(..., _mouths(pl), ...)` (`write.py:538`).
3. §6.3 and the History: "the people stage reads houses only for each household's place". True of `peoplegen/world.py:40-49`;
   not true of the build as a whole, which also reads `claims` (`generate.py:201`) and `buildings` (`generate.py:134, 325-332`).
4. §6.3: "keeps [[DV-13 The society is made in two stages|DV-13]]'s two stages": not with the fill run inside holdings (§3 above).
5. §6.5: [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]] given as the reason for storing stocks (§4 above).
6. §3.4 against §6.5: "a wild-off test world needs no ecology" is false once grass, woods and willow are stored.
7. "Alternatives considered" still rejects "Holdings after people" and "Moving every load-time content into the file", both of
   which §6 adopts; its "capacity model and the engine could disagree" is the present state (`interface.py:66-71`).
8. Open question (3) still gives the order "land, places, ecology, holdings, people, work, minds".
9. §3.2 still lists the woods, grass, willow and shallows as derived; §6.5 says it reverses them, but a reader of §3 alone is
   misled. With §1 to §5 and §6 disagreeing in four places, the file needs either §6 folded back or §1 to §5 marked "as today".
10. §6.2 `rules` lists "packs" and climate but none of the wild switches, `runs_set_nights`, `skills.depth` or `systems` (§1.1).
11. §6.1 says the engine never reads the making; the run reads `generated` (`run.py:878`).
12. §6.6 "there is nothing left for [the load] to add": the stock records' rule parameters, if §4's advice is taken, and the
    water bodies' fish totals.

Checked and found right: the summary's count of 13 run settings (`world_format/__init__.py`, **read**); that the generated
path copies back only four keys from the people build; that the engine reads no land arrays (round 1 survey).

## 7. The changes I would make, ranked

1. Rewrite §6.3's gate: holdings checks P3 and core M1 from its own rows; the full gate after work and minds refuses the build;
   put [[DV-13 The society is made in two stages|DV-13]]'s changed clause to Zach in those words. Before deciding, run both forms on the five generated worlds and compare
   the refused households.
2. Give the people stage's ties a declared home, and record today's dropped agreements as a fault.
3. Hold `rights` and the removal of `holder` and `household` until arch's claims question ([[QA-18 Where the line is for what the engine may know about a society|QA-18]]) is answered; shape the social
   sections so arch's society arm replaces one section.
4. §6.5: store amounts and kinds, not rule parameters; replace the [[DV-18 Three versions are always kept and recorded with every built world…|DV-18]] argument; add the default ecology part for dict worlds;
   add per-section hashes over declared reads so a rules change rebuilds only its readers.
5. Place the orphans of §1.1 and settle the doubles of §1.2 in the field tables, before step 1 of §6.7.
6. Fold §6 back into §1 to §5 or mark those "as today"; fix the twelve items of §6 above.

## 8. What I did not check

- Whether core M1 from the rows refuses the same households as the full gate (the test named in §3).
- Whether the ecology history reads scripted weather or `cold_days`.
- The size or load time of a world with every stock stored.
- `architecture_society.md` §4 and §5, `contracts.md` §7, and arch's records beyond [[DA-13 The engine's rework is no longer postponed|DA-13]], [[DA-17 Society is separate from physics|DA-17]] and [[DA-18 The engine's restructure is built on one long-lived branch|DA-18]].
- I did not re-run the run walk at `ac8038ff`; §1 rests on the round 1 survey, taken a few commits earlier. `forests.seed`'s
  default year length I took from its call sites, not from a run.
