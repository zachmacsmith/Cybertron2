---
id: docs/cybertron2/proposals/mind_body_split.md
kind: proposal
updated: "2027-01-02"
---
# Proposal: the body and the mind closed behind declared interfaces, as the overhaul's next step

*proposal · partly accepted: DF-3 (2 Jan) · `docs/cybertron2/proposals/mind_body_split.md`*

> the body and the mind closed behind declared interfaces, as the overhaul's first step: what crosses today, the calls, five pull requests


**Status:** partly accepted: [[DF-3 Closing the body and the mind behind declared interfaces is the…|DF-3]], [[DG-1 The body and the mind are brought behind one interface by named calls…|DG-1]], [[DG-2 People simply know what is in their own home while they are in it|DG-2]], [[DG-3 Every death is recorded, whatever its cause|DG-3]]. The body, skill and most of the mind are built on `claude/body-mind-split`, not merged; what is left is listed under "Built".
**Owner:** bodymind ([[WF-1 The body and the mind closed behind declared interfaces|WF-1]]), a thread under the overhaul ([[W-112 Priority thread b|W-112]]).
**Carries out:** [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]] (the body apart, three reads), [[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]] (the mind behind one interface; physics never reads it), [[DF-2 A body's conditions affect each other through a few shared amounts|DF-2]]. It finishes steps 2.2
and 2.3 of [overhaul_build_plan.md](overhaul_build_plan.md). The design behind it: [mind_and_body.md](mind_and_body.md).

## Summary

Zach, 2 Jan: "can you scope out specifically declaring the interface for body / mind with the world and splitting that out? That seems like its
own distinct step for the overhaul that we could do before others?"

**Now (2 Jan, after the map):** three ways to do it are compared below. Recommended: named calls for what happens, and one list of looks for what is plain to see. The rest of this
summary is the first scope.

Yes, it can come before the others. It moves code and changes nothing in play. Writes already go through one place; what is left is mostly reads: 46
of the body's hidden state from 12 files, and about 15 of skill. Five pull requests. It waits only on the overhaul branch reaching main, since the
owners it builds on are there.

## What crosses today (the overhaul branch, 115e6968d)

| What | Crossings | Where |
|---|---|---|
| the body's hidden state read outside its owner | 46 in 12 files: hunger 16, pregnancy 9, wounds 5, the rest 16 | `life.py` 13, `signs.py` 8, `night.py` 6, `state.py` 4, then one to three each |
| the rule for how hunger moves | written 3 times | `night.py` (meals, cold), `features/wild/foraging.py` (poison), `settle.py` (a wound) |
| how much a person can do | asked well already, by `units` and `yield_mult`, but worked out in `state.py`, `life.py` and `labour.py` | |
| strength in a fight | read by field name | `settle._strength` |
| skill (`s["know"]`) read or written directly | 21 in 14 files, 6 of them in its own modules | `knowledge.py` 4 and `learning.py` 2 (its own); the wild 6, `here.py`, `life.py` and `settle.py` 2 each, three others |
| a mind's store written by features and the core | `world.py` (birth), `roads`, `herds`, `life`, `things`, `layout`, `tags`, `verbs`, `foraging`, `hunting` | |
| physics asking a mind | whether a landmark or way is known, practice at finding, familiarity with a kind | `roads`, `layout`, `things`, `hunting` |
| the world read round the gateway | 73 | the wild 37, `book.py` 8, `perceive.py` 6, `signs.py` 5, others |

Counts are by syntax tree and text search, not exact to the last one.

**Not hidden, so not closed:** whether one is alive, one's stage of life, sex and birth day. They are public facts, read about a hundred times (stage), and
closing them would add calls and protect nothing.

## What that count missed (2 Jan)

Zach asked how talk fits. The count above searched for one of the two ways the code reaches a mind, so it missed these. Found by a second search of the
same code, for writes, prompts and deaths; figures are approximate and the spike counts again.

| Into the mind | Today |
|---|---|
| **talk** | `day.talk`, `evening.apply` and the meeting write into the listener's record; naming a craft or place also teaches it (`day._mentions`) |
| **facts put straight in the prompt** | a household's stores, its family's hunger and its book's lines are read from the world at writing time; never sensed, never in the mind |
| **results of one's own acts** | about 60 places add finished sentences to a list beside the mind, what the body felt among them (soaked at a ford) |
| **written text** | reading on a building has its own route (`buildings.read`) |
| **news** | an event can carry the list of who is told (a death: `life.death_told`) |
| **birth and growing up** | a baby is given its mother's known places; a child's memories and skills are written as it grows (`world.p_born`, `life.come_of_age`) |

About 37 places in 13 files write to a mind from outside.

| Into the body | Today |
|---|---|
| **deaths** | 11 places kill a person directly: hunting, a carcass, poison, the cold on a pass, a fight, childbirth, a fever, old age, hunger, a scripted one |
| **facts kept elsewhere** | soaked, the day's work, night watches, a fight and care received sit in the day's temporary notes |

**A second way out of the mind:** a household's standing rules act with nobody deciding that day: an earlier intention still being carried out.

**Talk is sensed.** The speaker intends to speak; the body can or cannot; it carries to those in earshot; each listener hears it (`sensed`, kind told or heard),
word for word. Understanding it is the mind's. Nothing of the speaker's side writes to the listener.

Step 4 is then the largest, and is likely two: talk and writing, then the rest.

## Three ways to bring them into one interface (2 Jan, from the map)

The map of every way in and out is [body_mind_map.md](../../review/41_architecture/body_mind_map.md). Four facts in it decide most of this:

- In bots' ordinary play 79% of a person's morning message is written from the world at that moment, and 4% came through noticing. The draft further down covers the 4%.
- The mind is written from 40 places in 17 files, nearly always because something has just happened.
- The engine reads its own sentences back ("Refused", "You said (") to decide units and failure.
- Six of the eleven deaths are never announced ([[BC-12 Deaths by beasts, poison, childbirth and the road make no death event|BC-12]]).

**Earlier work used:** target.md section 19 and architecture_minds.md point 4 (`record`, `recall`, `forget`), [[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]] (Zach's yes), mind_and_body.md points 1 to 5, and `owners/body.py` and
`minds.py` as built. They agree on one writer for each part. None says what becomes of facts about home that are never written into a mind.

### Way 1. Named calls to each part (the draft further down)

The world calls the body by what happened (`night`, `worked`, `hurt`) and the mind by `sensed`. Others ask the body named questions.

**What is wrong with it as drafted:**
- It says nothing of the facts put straight in the prompt. They would stay as they are, unlisted.
- `night(who, need, ate, sheltered, cold, soaked)` grows with every new cause. "No caller changes" is true of what comes out of the body, not of what goes in.
- `fate(who)` is asked at night, but six of the eleven deaths come of one event, not of how a body is that night: a hunt, a beast's kill, poison, a fight, the cold on a pass, childbirth.
- `recall` is for the person's own prompt only. The roads, the eye for finds and the household's rules ask a mind too.
- It has no call for what people write in their own minds: notes, the memory, lines kept.

### Way 2. One stream of happenings

The world says once what happened, where and to whom. The body and the mind each keep a table of the kinds they answer to. Nothing calls either directly.

- **For it:** a soaking at a ford is said once, where today it is said twice (a note for the night, a line for the traveller). A new feature adds a kind and touches no caller. It is
  closest to the events there are (96 places announce one).
- **Against it:** the world needs answers at once (how many units today, did the blow kill), so calls are needed as well and there are two systems. Who answers a happening, and in what order,
  cannot be read from the place it is announced, which is the trouble agents already have here. What is in the store is not a happening.

### Way 3. Everything asked for when the message is written

Nothing is pushed into a mind. Every fact has a "teller", and writing a message asks each of them. The gateway (`Here`) grows into the whole interface.

- **For it:** it is how 79% works now, so least moves. Every fact a person is given is on one list.
- **Against it:** a mind must hold what was so **then**: the store as last seen, a promise, a thing noticed by a chance draw. Keeping each past state to be asked about later is
  a second world. Talk would be looked up in old events, and events are cleared every dawn.

### The same four cases through each

| Case | Way 1, as drafted | Way 2 | Way 3 |
|---|---|---|---|
| **One person talks to another** | `sensed(listener, heard, words)` for each in earshot. Works | one happening with its hearers; each mind takes it. **Best fit** | asks old events for what I could hear; **breaks** once they are cleared |
| **A fever** | inside the body; out through `need`, `can`, `feels`, `shows`. Works, but `night(...)` must gain who slept near | caught and nursed are happenings; but units and food are still asked by call | felt and shown are tellers; how it is caught and runs is **not answered** |
| **A herd** | the body's calls fit if an answer may be a number of beasts; its decider reads the land | the same | nothing: a herd reads no message |
| **What is in one's store** | **not covered** | **breaks**: nothing happened | a teller, asked while at home. **Best fit** |

### Recommended: way 1, with a look added and its faults mended

Call it **two doors and a look**. Things that happen go in by a named call. Facts that are simply there to see are looked at, through one list. Way 2's good idea is kept in one place: the world tells the
body once, and the body passes on what is felt.

**The body.** In, named calls, each fact a named argument with a default, so a new cause adds an argument and old callers stand:

| Call | Replaces |
|---|---|
| `ate(who, meals, need)`, `slept(who, where, cold, fire, near)` | the night's three rules for hunger; `slept_out` |
| `worked(who, units, over, walked, watched)` | the day's notes on units and watches |
| `struck(who, by, how)`, `soaked(who)`, `swallowed(who, what, how_much)`, `tended(who, by, units)` | wounds from fights and beasts; the ford; poison; care |
| life's own: `conceived`, `delivered`, `lost_child`, `grew` | as now |
| `passes(who)`: the night's turn of everything in it | starving, the cold's fall, later a fever's course |

`struck`, `swallowed` and `passes` answer with what came of it, death included, and **one place carries out every death**: it records it, moves the goods on, and leaves what can be sensed of it where it happened ([[DG-3 Every death is recorded, whatever its cause|DG-3]]). It tells nobody.

Out: `can` (units, strength, how well work goes), `need`, `feels`, `shows`, and `whole` for analyses. `who` is a person or a herd. An answer may be a count: two cows died.

**The mind.** In, two calls and a look:

| Call | For |
|---|---|
| `takes_in(who, way, about, words, by)`; ways: saw, heard, read, felt, did, always knew | everything that happens: talk, signs, results of acts, writing, the night, birth |
| `writes(who, reply)` | the person's own: notes, memory, lines kept |
| `looks(who)` | what is plain to see now: one's home and store, who is here, the ground, one's children, one's goods. One list, each with its reason. The last look is kept, which replaces `home_seen` and the morning's snapshot |

Out: `intends` (now), `standing` (rules, fallback, choices for the road, a plan made last night), and `knows(who, about)` for the roads and the interface. Each entry carries whether it has been
shown, which replaces four separate pieces of bookkeeping and the second path talk takes to the listener.

**Skill** beside it: `how_well`, `practised`, `taught`, `heard_of`, `used_to(who, a crossing, a beast, finding things)`.

**The four cases in it:**

| Case | Path |
|---|---|
| **Talk** | the speaker `intends` to speak; `can` says if there is a unit for it; the place says who is in earshot; each `takes_in(heard)`, word for word. Learning a craft's name from it is one listed reader, as now |
| **Fever** | `slept(near=...)` exposes; the illness lives in the body; `need` rises, `can` falls, `feels` is taken in each morning, `shows` gives the signs, `tended` helps, `passes` turns it or ends in the one death. **Outside the body:** the night says who slept near, and the care act takes a sick adult |
| **Herd** | `ate`, `struck` and `passes` by herd; `can` gives milk and draught; its decider reads `feels`. **Only the calls are shared:** a herd is counts of sick and immune beasts, a person is one, so each keeps its own insides unless every condition is made to carry a number |
| **The store** | `looks` while at home, in full, as now. Away, the last look |

**Where it breaks:**
- `looks` is a hole by design: anything awkward can be called a look. Held only by the list being short, reasoned, and checked.
- The engine must stop reading its own sentences before results of acts can go in. That touches the act results work ([[LF-4 An act returns a result|LF-4]]), and needs doing first.
- The running conversation stays outside it. A model remembers what it was shown in the last few days whatever the mind's record says.
- Bots still read the world directly ([[QA-45 Whether confinement to Here and Mind is enforced by a check rather…|QA-45]]).
- The evening's chances are drawn in one order. Moving what is noticed must keep that order, or what people notice changes.

**What each costs to reach**

| | Way 1 as drafted | Way 2 | Way 3 | Recommended |
|---|---|---|---|---|
| body | 47 reads and 30 changes moved | the same, and calls kept | 47 reads | 47 reads, 30 changes, and the day's notes |
| mind | 40 writes in 17 files | the same, and all 96 announcements sorted by who takes them | the builders of messages; 40 writes stay | 40 writes, about 12 looks named |
| skill | 31 lines in 18 files | the same | the same | the same |
| easy later | a new condition | a new kind of news | a new fact about home | all three |
| hard later | facts about home | following what caused what | memory, forgetting, a muddled mind | keeping the looks honest |

**Steps** (replacing the table further down): the body's questions; the body's calls and the one death; skill; facts beside the sentences; then the mind in three parts (talk and writing, what
features teach, results and looks); the gateway check last. Each leaves play unchanged, except how deaths are learned of, which is a change of its own.

### Built (2 Jan, `claude/body-mind-split`, off the overhaul branch)

| Part | Where | Held by |
|---|---|---|
| **The body** | `engine/body/`: the calls above, `can`, `need`, `feels`, `shows`, `passes`, and `dies`, the one way a person dies. Its signs are beside it | `tests/test_arch_body.py` |
| **Skill** | `knowledge.py`, with `learning.py`: `how_well`, `level_of`, `held`, `brought_up`, `taught_days`, `used_to`, `fade` | `tests/test_arch_mind.py` |
| **The mind** | `minds.py`: `takes_in`, `hears`, `reads`, `knows` and the rest; each kind of knowledge is a row | the same |
| **Looks** | `engine/looks.py`: every fact a message takes straight from the world, each under a reason | the same |

Play is unchanged: twelve bot worlds (records, every message, reply forms, final state) and the act tour are identical to the overhaul branch.

**The fever tried in a throwaway copy:** felt, seen by others, two units less work, more food, and a chance of dying, with edits to the two files of `engine/body/` only. It showed one fault, now fixed: the
night announced any such death as hunger. How a fever is caught from others, and nursing an adult, were not tried; both need a call from outside, as expected.

**Differs from what was proposed:**
- `looks` is a checked list, not a call. The writers of messages read as before, but only through names on the list.
- `slept` does not pass who slept near, since nothing uses it yet. `struck` and `swallowed` are told whether the blow kills; the odds stay with the hunt, the fight and the plant.
- The fields stay on the person's record and the mind's seven on theirs, behind the calls. Moving them would change the saved world for no gain in play.
- Speech goes in by one call that answers how it reads now. The four marks of what has been shown already are in one place but not merged.

**Left:** results of one's own acts going into the mind (waits on [[BG-1 The engine reads its own sentences back as facts|BG-1]], done elsewhere); how a death is learned of ([[DG-3 Every death is recorded, whatever its cause|DG-3]], changes play); the 73 reads round the gateway ([[LF-6 People know only what they sense, held by a check|LF-6]]); herds.

### How a death is learned of ([[DG-3 Every death is recorded, whatever its cause|DG-3]])

Zach, 2 Jan: "noticing shoukd depend on how they die. If they die far off then no, they have to discover. If they die in the night in the household, then everyone shoukd be told becuase they notice."
This agrees with [[D2-4 Agents are never told someone is missing|D2-4]] (a death on the road is never announced). The session's own earlier recommendation, to announce every death to the household, did not, and is withdrawn.

**Today.** Nobody is told directly: five of the causes leave an event at the place, read by the noticing rule. But its reach is the whole village (`EVENT_EXTENT`) and its odds are near certain, so a
death indoors at night is known next door by morning. The other six causes leave only the body. Deaths by hunting, a beast's kill, poison and the pass are also missing from the day's list of deaths;
only the journal has them. And the list of one's people is changed apart from all this ([[BG-2 The list of one's people marks kin dead for everyone in the village…|BG-2]]).

**Proposed** (the middle column follows his words; the last is the session's and is not decided):

| Where and how | The household | Others |
|---|---|---|
| at home in the night, childbirth too | those in the house know | signs next morning, or being told |
| in the village by day: a fight, poison | by noticing, as anyone there | by noticing; a fight is plain, a quiet death less so |
| out with others: a hunt | told by those who come home, if they say so | those who were there know |
| alone and far off, or on the road | they discover it: the body, or word brought | the same |

All of it goes through `takes_in`. One's list of people follows from what one took in: finding the body or noticing the death changes it. Whether being told in talk should too is open, since the engine would have
to read the words; recommended no, the person remembers it themselves.

**A conflict found:** `view._changes` writes "Gone from here since: Edith". [[D2-4 Agents are never told someone is missing|D2-4]] says nobody is ever told someone is missing. To settle with the looks.

## The body's interface (way 1, as first drafted)

In, each a thing that happened:

| Call | Says | Called by |
|---|---|---|
| `night(who, need, ate, sheltered, cold, soaked)` | how the night went | the night |
| `worked(who, units, over, walked, watched)` | the day's effort | the day's close |
| `hurt(who, how, how_badly)` | a wound | fights, hunts, a carcass's owner |
| `exposed(who, to, how_much)` | poison now; illness later | foraging |
| `grew`, `conceived`, `delivered`, `lost_child`, `cared` | as now | life |

Out, each a question:

| Call | Answers | Asked by |
|---|---|---|
| `need(who, conditions)` | the food tonight, and the cold's pull | the night, capacity |
| `can(who)` | units today, a multiplier on work, strength in a fight | the day, acts, fights |
| `feels(who)` | a list: what, how strongly | the person's mind only |
| `shows(who)` | a list: what another could sense, by which sense | signs, the place view |
| `fate(who)` | whether this body dies tonight, and of what | the night |
| `whole(who)` | everything | the viewer, capacity, analyses; refused in play |

- **Lists, not fields.** `feels` and `shows` return entries, so a new condition adds an entry and no caller changes. This is the part that lets the
  body grow. The words stay with the minds part; the sign rows for a body's state move into the body's folder.
- **The world keeps the eating.** Which store, in what order and by whose rule stays in the night. The body hears only what was eaten.
- **Every call takes a body, not a name from `people`,** so beasts can join later. Only people are moved here. On paper a herd fits if `fate` may answer with a
  count and `can` covers milk and draught.

## The mind's interface (way 1, as first drafted)

| Way | Call | Notes |
|---|---|---|
| in | `sensed(who, entry)`: kind (seen, heard, told, read, felt, came of one's act), about what, when, words | the one way in; features register their kinds, as `minds.KEYS` does now |
| out | `intends(who)`: the acts chosen, in order, how hard to push | `day.decide`'s answer, as now |
| its own | `recall(who, kind)` | only the person's own prompt and decider |
| analyses | `whole(who)` | as the body's |

**Skill is its own record beside it** ([[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]]): `how_well(who, craft)`, `practised(who, craft, worked, units)`, `taught`, `faded`. Familiarity with a beast, and
practice at a crossing or at finding, go here too, since physics uses them.

**Exceptions kept, each named in the interface:** a carer sees what a child keeps ([[D4-64 Lines kept for good, passed on through care, replacing customs|D4-64]]); a household's standing rule may ask if a member is starving, answered from `shows`.

## The steps (for way 1, as first drafted)

| # | Pull request | Done when |
|---|---|---|
| 1 | **The body's questions:** `can`, `feels`, `shows`, `need`, `fate`, `whole`; the 46 reads moved; the body's sign rows into its folder | no read of a hidden field outside the body; a check fails a new one |
| 2 | **The body's events:** `night`, `worked`, `hurt`, `exposed`; the three hunger rules made one place, the results as now | `harm` is called only from the body |
| 3 | **Skill:** one module, its calls; the 15 direct uses outside it moved | `s["know"]` named in one module |
| 4 | **The mind:** `sensed` and `recall`; features' direct writes and the birth's moved; the eight fields on the person's record moved into the store | `s["mind"]` and those fields named only in the minds part |
| 5 | **The gateway check** ([[LF-6 People know only what they sense, held by a check|LF-6]]): each of the 73 sorted into allowed (building the view), moved, or listed with a reason | the list may only shrink |

1 to 3 can run side by side; 4 after 3; 5 last.

**Checks for all:** the six worlds, prompts and the act tour unchanged. A changed number or word means the step is wrong, not the check.

**The real test, after 2, and kept:** the random deaths by fever replaced by a real one ([fever.md](fever.md); Zach put it in the overhaul, [[DF-4 The random death by fever is replaced by a real fever, built in the…|DF-4]]). It must be
felt, seen, slow work and raise the food needed with no edit outside the body but what exposes a person to it and the acts that answer it. If it needs
another, the interface is wrong and is fixed before 3 to 5. It changes play, so it is its own pull request with its own checks.

## Not in this step

New conditions; the shared amounts ([[DF-2 A body's conditions affect each other through a few shared amounts|DF-2]]) and conditions as rows; animals on the body; clear-headedness; noticing by sign ([[LF-7 Noticing drawn for each sign on its own, so a new sign does not…|LF-7]]); time. All change play, and
come after on these interfaces. Known and left as it is: a wound never heals (already on the bugs list); this step keeps that.

## Why before the others

- It rests on nothing undecided: [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]] and [[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]] are answered.
- Types of living thing ([[LF-1 Types of thing that enforce what they need|LF-1]]), act results ([[LF-4 An act returns a result|LF-4]]) and needs ([[WA-10 A person's needs as a registry|WA-10]]) all call the body. Doing them first means rewriting their calls.
- It costs no model runs.

**The risk:** an interface drawn from people alone may not fit beasts or a type system not yet designed. Held by the herd checked on paper before step 1, and by lists instead
of fields. **Against:** it adds little a player would see, and life's 13 reads may only move from one file to another if pregnancy belongs in the body (question 1).

## Open questions

Settled 2 Jan: which way ([[DG-1 The body and the mind are brought behind one interface by named calls…|DG-1]]), one's own home ([[DG-2 People simply know what is in their own home while they are in it|DG-2]]), deaths ([[DG-3 Every death is recorded, whatever its cause|DG-3]]).

Still to design: the odds of noticing a death by how and where it happened (below).

Going ahead on a default unless he says otherwise: pregnancy's state moves into the body, its rules stay in life; bots keep their wider reads ([[QA-45 Whether confinement to Here and Mind is enforced by a check rather…|QA-45]]); the household rule "someone is starving" goes on being
true wherever that person is, listed as an exception.

## Affects

`owners/body.py`, `owners/people.py`, `needs.py`, `minds.py`, `knowledge.py`, `learning.py`, `labour.py`, `state.py`, `night.py`, `settle.py`, `signs.py`, `here.py`, `view.py`, `prompt.py`,
`perceive.py`, `book.py`, `features/life`, `features/wild`, `features/roads`. 37.4's memory and senses, told on the merge.

## History

- 2 Jan 2027: accepted in part: [[DG-3 Every death is recorded, whatever its cause|DG-3]] (Every death is recorded, whatever its cause; who learns of it depends on how and).
- 2 Jan 2027: accepted in part: [[DG-2 People simply know what is in their own home while they are in it|DG-2]] (People simply know what is in their own home while they are in it; away, they kn).
- 2 Jan 2027: accepted in part: [[DG-1 The body and the mind are brought behind one interface by named calls…|DG-1]] (The body and the mind are brought behind one interface by named calls for what h).
- 2 Jan 2027: accepted in part: [[DF-3 Closing the body and the mind behind declared interfaces is the…|DF-3]] (Closing the body and the mind behind declared interfaces is the overhaul's first).
- **2 Jan 2027:** written at Zach's request, from a count of every crossing.
- **2 Jan 2027, built:** the body, skill, the mind's door and the list of looks, at Zach's word ("go ahead with the body / mind restructure build based on the interface we agreed on").
- **2 Jan 2027, after the map:** Zach chose way 1 with looks ([[DG-1 The body and the mind are brought behind one interface by named calls…|DG-1]]) and home as now ([[DG-2 People simply know what is in their own home while they are in it|DG-2]]), and ruled on deaths ([[DG-3 Every death is recorded, whatever its cause|DG-3]]). How a death is learned of added. That the engine reads its own
  sentences back is a bug for the overhaul to fix ([[BG-1 The engine reads its own sentences back as facts|BG-1]]).
- **2 Jan 2027, last:** every way in and out mapped by three methods (body_mind_map.md). Three ways compared on the same four cases; way 1 criticised and mended. The counts in the
  first table are replaced by the map's: 47 reads of the body in 14 files, 31 lines of skill in 18, 40 writes to a mind in 17.
- **2 Jan 2027, later:** Zach agreed it is the overhaul's first step, and made the fever a real part of it, not a throwaway test. His question on talk showed the count
  was short; the missed routes added. He asked that a session of its own do the work, starting by mapping every way in and out and exploring how best to bring
  them into one interface ([[WF-1 The body and the mind closed behind declared interfaces|WF-1]]).

## Sources

The code at 115e6968d; [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]], [[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]], [[QA-45 Whether confinement to Here and Mind is enforced by a check rather…|QA-45]], [[DF-2 A body's conditions affect each other through a few shared amounts|DF-2]]; architecture_overhaul.md section 6; the build plan.
