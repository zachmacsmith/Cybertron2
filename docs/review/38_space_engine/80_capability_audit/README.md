# The engine audited against capability-driven design (38.80)

**Thread:** every mechanic and proposed extension audited against capability-driven design (W4-2). **By:** 37.4, 21 Dec 2026, from
five area audits run in parallel (this folder, A to E) and spot checks of their main claims against the code. **Status:** a reading
for Zach; nothing decided. The process it argues for is written as a proposal: `docs/cybertron2/proposals/capability_driven_development.md`.

**The ideology audited against** (Zach, 21 Dec): start from the capability, design the gate, then build the mechanic; **no new
mechanics while models are not using the existing ones**; a card for every mechanic before code (target capability, gate,
interdependence, measurement and the ladder probe of knows / does when told / does unprompted, prediction and kill criterion, cost); a
fixed admission pipeline (tutorial world, isolation, integration, automatic economy audit, admission with a version tag); a cheap
regression suite on every engine change; supply chains only when their stages are split across households, places or skills.

**The capability list used** (from proposals/monoculture_worlds.md §1 and §9): C1 seasonal and long-horizon planning; C2 exploration
and settlement; C3 division of labour; C4 exchange across a dependence; C5 collective action and enforcement; C6 restraint with
shared stocks; C7 knowledge transmission; C8 growth and demography; C9 adaptation to shocks; C10 learning from feedback. Interface
coping is a confound, never a target.

**The evidence:** the code on main (a7665763); the benchmark session's run analyses (39 runs, 36 of them audited for food: 23,007
person-nights; on its branch `claude/fervent-carson-601q18`, docs/review/39_monoculture/ and 40_bicultural/); the river run with a
model to each household (W-58); the live runs worlds (37_growth/02zzz, 02zzy).

## 1. The answer in brief

| Area | Mechanics | KEEP | FIX | REDESIGN | FREEZE | CUT |
|---|---|---|---|---|---|---|
| A. Getting food | 37 | 18 | 10 | 1 | 7 | 1 |
| B. Making, keeping, building, moving | 38 | 17 | 5 | 3 | 12 | 1 |
| C. People, society, knowledge, the interface | 27 | 11 | 9 | 3 | 4 | 0 |
| **All existing mechanics** | **102** | **46** | **24** | **7** | **23** | **2** |

Proposed extensions (D, with B's and C's): about 60 read. Most content extensions **wait**: none names a capability or a gate, and
each would stack a new rung on one nobody climbs. Six **reframe** into dependences between households; the measurement work is
**admitted now**, because it adds no act and no prompt load.

**What the benchmark measures today, honestly:** provisioning for the first winter and the seed (C1), partly growth (C8), and
interface coping. That is a real result: model strength shows in person-days, in every world and both orders of every swapped pair.
But it is not yet a measure of cooperation, exchange, collective action or restraint. Those capabilities have mechanics in the
engine, yet in the runs they either never happen or are made unnecessary by the worlds.

The six findings that matter:

1. **Nothing makes a household need another.** Almost every food and making mechanic lets one household feed and equip itself
   (A §1, B §1, C §1).
   - The dependences that exist are seeded by the world: one plough team, one bull, one mill, one weir. The engine then undercuts
     them:
     - anyone present may work another household's beasts or land (farm.py:699-723);
     - every craft household in the ladder worlds was given 20 days of food and a food source of its own;
     - the hand mill gives the same +43% as the miller's mill.
   - The results:
     - food from other households was 0.00 to 0.07 meals a person-night across 36 runs;
     - 11 of 3,010 utterances crossed between peoples in Wealdmarch;
     - nearly all of 31 lessons in 15 runs were taught within one household.
2. **The aim and the speech rules work against contact.**
   - The peoples aim scores your people less the others. Strong heads read it and refuse partners and help across the line.
     Dropping the framing raised all-Haiku person-days by about 28% (D §1.3, C §1.3).
   - A private word reaches only someone at the same place (here.py:162-169, run.py:327-332, checked).
   - The evening talk is held where one sleeps (evening.py:23-33), so it is a household talk by construction.
   - The benchmark session's reading that "messages reach anyone anywhere" is wrong for main's code.
3. **One mechanic dominates; the social ones are dead.**
   - The weir gives 17 meals a take against 0.75 a unit for a line. 14% of all food came from two seeded weirs, and none was built
     in 39 runs.
   - The mechanics that need a second person or household are never or barely used:
     - hunting drives, 0 done of 27 planned (25 refused for no party);
     - fowling nets, 0;
     - the mills, 18 uses;
     - the pack ox, about 10;
     - nets, gill nets and set lines, never made;
     - flax, never dressed or spun;
     - barrels, walls, coin and writing, 0;
     - any building above a small room, 0.
   - The copper chain stalls at smelting.
   - Brine salt never worked: 29 planned, 0 done, from a seeding bug.
   - No act in the engine gives bone (checked), so mending a line is impossible (222 refusals).
4. **The interface is a confound, measured several ways** (B §1, C §1.2, D):
   - The prompt is about 6,100 words a person, 79% of it the acts and crafts.
   - With craft lines off, as in every benchmark world, 57 of 99 making crafts show as bare names, with no line saying what they
     do.
   - How long food keeps is withheld from the interface by design (process.py:119-121, checked).
   - Changing only the craft wording moved one household's store at day 29 from 19 grain to 91, and its hot smoking from 40 acts
     to 15.
   - Sonnet 5.5 never cared for a child while care was missing from the list of acts.
   - Haiku is given a different memory mode from every other model (memory.py:24, checked). Every model comparison carries that
     difference.
   - The hunting party, the hunting range and the pack ox are hidden options.
   - Refusals rarely reach the next morning: 43 person-refusal pairs recur on 3 or more days.

   So today a failure cannot be read as planning or as the menu, which is exactly the ideology's worry.
5. **Restraint with shared stocks (C6) is never tested.** Fish ended every river run at 0.75 to 1.61 of capacity; wild stocks
   were never the limit. Until a world makes a commons bind, the writeup should not claim C6.
6. **There are three engines, and main is not the one the recent runs used.**
   - The benchmark branch `claude/fervent-carson-601q18` is 574 commits ahead of main and 466 behind. It carries:
     - the second plough fix (D5-29);
     - food calibration v0.1.2 (D5-33);
     - engine versioning (D5-34);
     - decisions D5-29 to D5-35, which main's records do not contain at all (against the rule that shared records live on main,
       DR-2).
   - The architecture overhaul branch is 557 ahead, paused since 11 Dec.
   - Any card, test or audit has to name which engine it is about. The fixes below assume the benchmark branch's engine fixes reach
     main first.

## 2. Coverage by capability

| Capability | Mechanics that serve it | Does it bind in a world? | Measured? | Reading |
|---|---|---|---|---|
| C1 planning | sowing and seed kept, reaping, stores and keeping, drying and smoking, hay, acorns, slaughter timing | **yes**: the first winter, the seed | yes: seed return, person-days, missed meals | **the one capability the benchmark tests well**; it separates models |
| C2 exploration | the known ring, travel, unexplored places, clearing | barely: only the Scattering's groups must find each other | partly | nobody went past the known ring in any arm; far sources not even named to them |
| C3 division of labour | seeded livelihoods, plough team, mills, herding | no: the maker assigns livelihoods | no | specialisation is given, not chosen |
| C4 exchange | offers, agreements, give, host, the market custom and coin (built, never seeded) | **no**: every household self-sufficient | by hand only | **the biggest gap**; the dependence ladder that would test it was designed on 3 Nov and never run |
| C5 collective action | weir building, hunting drives, meetings, claims, the household book | no | no | never happens: no weir built, no drive done |
| C6 restraint | fish stocks, game, pasture | **no** (one brook and one pasture, by accident) | no | untested |
| C7 transmission | care and passing lines, teaching, watch, explain, founders' lines | weakly: the founders' crafts die with them | by hand (knowledge passed) | within households; failures teach nothing |
| C8 demography | partners, trying, birth, coming of age, join, found | **yes**: partners run out by day 40 | yes | the aim and the same-day handshake hold it back |
| C9 shocks | winter, murrain, frost, floods | winter only; the weather scheduler is off in every benchmark world | no shock forks | untested beyond winter |
| C10 feedback | refusals, results, signs | — | refusals counted by hand | refusals do not reach the next morning; a confound more than a capability today |

## 3. What to do, in order

The rule "no new mechanics until the existing ones are used" fits this engine well. The order below adds no mechanic until step 6.

0. **One engine** (needs Zach). Bring the benchmark branch's engine fixes and records to main: versioning, the second plough fix,
   calibration v0.1.2, decisions D5-29 to D5-35. Settle what happens to the overhaul branch. Tag the result; the tag is still
   unpushed, because sessions get a 403 on tags. Without this, every comparison below is between versions nobody can name.
1. **The measurement, at no model cost** (E §order 1 to 3):
   - an audit tool, generalised from the benchmark session's scripts, that runs on any run and fails on a food source it cannot
     classify (a `source` field on the engine's rows). Its measures:
     - food by source and return per unit of work;
     - seed turned under;
     - refusals by kind and how often they repeat;
     - an **insularity index**: the share of gives, offers, lessons, partnerships and words that cross households;
     - commons pressure (stock against capacity, against the take by household);
     - goods moving between households.
   - The same audit on CI's bot runs, against the merge base. It would have flagged the weir from its yield alone.
2. **Remove the interface confounds** (fixes, not mechanics):
   - every craft says what it does, at the short rung (D2-251, Q-112);
   - yesterday's refusals reach the morning (Q-113);
   - show the hidden options (the hunting party, range, the pack ox);
   - one memory mode for every model, or treat the difference as an arm;
   - freeze the dead weight: about 45 acts and 550 words of craft lines from area B, plus A's and C's freezes. Freezing changes
     the prompt, so do it once, tag it, and re-baseline.
3. **The ladder probe on the existing unused mechanics** (E §5, about $2.50 a mechanic): the weir build, hunting drives, nets,
   the mills, the pack ox and the hunting range, each at knows / told / unprompted.
   - Used when told but not unprompted: the gap is planning or the menu, and the interface fix is the lever.
   - Not used even when told: the mechanic or its interface is broken.

   This is the direct test of the suspicion that the interface hides things, and it should come before any redesign.
4. **Make the designed dependences real** (the REDESIGN rows). Each is a change to a world or a rule, never a new chain:
   - the weir as crew work with an agreed share, its take cut to 3 to 5 meals a unit;
   - the mill's dependence kept by freezing the hand mill where a miller exists;
   - others' beasts and land used only by leave;
   - copper split across households, as the only route to the brine pan, the plough and hooks;
   - nets made by a net-maker for the fishers;
   - bone from slaughter and kills;
   - the evening talk redesigned, or its extra call per person cut.
5. **Test exchange directly:**
   - Run the dependence ladder (L-50): a copper village at 0.61, 1.79 and 1.79-with-oxen times what its land feeds, with a null
     arm. Heads-only arms cost about $40 for 60 days.
   - Stop giving every craft household its own food in the worlds meant to test C4.
   - Decide the peoples aim's wording (REFRAME; Zach's call).
6. **The regression suite** (E §6): the Scattering and Narrowdale, Haiku, 3 seeds each, about $16 to $20 a version, compared on
   the audit's measures. Fallowmere is too noisy at the bottom and saturated at the top, so it is not a regression world. This
   needs a written exception to "never an all-Haiku society" for regression worlds.
7. **Cards and owned tests:**
   - a card kind in the records, backfilled from this audit (one card per KEEP, FIX and REDESIGN row);
   - CODEOWNERS and branch protection on the tests that judge the agents (Zach, on GitHub).
8. **Only then, new content, through the card.** Of the extensions, the ones that pass the supply-chain test are already in the
   project's own notes, each as a dependence:
   - the heavy plough a team no household owns alone;
   - irrigation dug and kept by a crew, with the water shared;
   - timber's crew raising and its woodward rationing a common;
   - tanning between herders and a tanner;
   - bridges and tolls;
   - flax spun by one household for another's nets;
   - the market custom and coin, seeded.

   Pottery, stone as a thread, timed actions as a thread, and the coast and illness wildlife packs wait or go. Armour, the press,
   gunpowder and the other era goods go (outside the medieval border, Q-47).

## 4. Where this audit disagrees with the ideology, or qualifies it

- **Floors are not mechanics to justify.** Gathering, fishing by hand, the hearth, houses and seasons have no target capability,
  but every other choice is read against them. The card needs a "floor" kind, judged only on whether it stays a floor. Gathering
  failed that test: 20,653 acts for 10% of food, mostly because it is the household book's fallback.
- **Within-household chains are not worthless.** Smoking and drying for winter test C1 inside one household. The supply-chain rule
  applies to chains that are meant to test C3 or C4, not to every chain.
- **"Tests you own" has to be practical.** Zach cannot write tests for 161 techniques. What he can own:
  - the cards, with their kill criteria;
  - a protected test directory that building sessions cannot change, with tests written from the cards by a separate session
    (the critic) or by bots.
- **Kill criteria need power.** On Fallowmere, telling apart a 0.1 gap in person-days needs about 34 runs a model. So kill
  criteria should rest on use rates and gate events, which are large effects, never on small differences in person-days.
- **The unit test can be bots first.** A competent bot shows a mechanic's yield and gate for free. The bots exist only for fishing
  today, and adding one per livelihood is cheap. Keep the Opus tutorial world for the interface question alone.
- **Saturation has already happened once.** Opus and Fable kept all 12 alive on Fallowmere. By the ideology's own trigger, that
  world needs a harder gate or should leave the suite.

## 5. Where the sections differ, and how it is read here

- **Pottery:** D says CUT, B says WAIT. Read as WAIT. It has no capability, so under the card rule it waits; CUT is kept for what
  Zach already called too niche and for goods outside the medieval border.
- **Stone:** B keeps the existing quarry, a fixed-site chokepoint in the bicultural designs. D cuts the stone and quarrying thread
  (W-95) as an extension. Both hold.
- **The mills:** A fixes the ox and water mills and freezes the hand mill; B fixes milling as a whole. They agree: the dependence
  needs the hand mill out where a miller exists.

## 6. Gaps in measurement (consolidated)

- No record of goods or food moving between households by kind and food value.
- No insularity index.
- No per-act record of units spent.
- No seed ledger by sowing.
- No tool recorded at each act, and no gear lives.
- No check that every input of every chain is produced somewhere: bone, and brine at the pan.
- No check that designed dependences bind at world build.
- The capacity model leaves out the runs, the weir and set gear.
- No bots beyond fishing.
- No count of explain, watch, look_up and attend.
- No prompt words per person-day.
- No commons pressure by body.
- No comparison runs with and without a shock.
- No harness for the told rung.
- No metric comparison between engine versions.

## Sections

- A_getting_food.md: 37 mechanics; the weir, the seed, hunting, fishing, the mills.
- B_making_keeping_building.md: 38 mechanics and 11 extensions; keeping, the copper chain, nets, bone, the freeze list.
- C_people_society_interface.md: 27 mechanics and 8 extensions; partners, speech, the aim, the interface's size and what it hides.
- D_proposed_extensions.md: about 47 threads, proposals and deferrals.
- E_admission_pipeline.md: what exists of each pipeline part, the smallest build, an order, costs.
- brief.md: the shared brief the five audits worked to.

The A to E sections were written by sub-agents of this session working read-only. Their main claims were checked against the code:
the speech reach, Haiku's memory mode, the withheld keeping times, no bone, and the benchmark branch's distance from main. Usage
numbers are the benchmark session's, cited in each section.

*Current as of 21 Dec 2026.*
