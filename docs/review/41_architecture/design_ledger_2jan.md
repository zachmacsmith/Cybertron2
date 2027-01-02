# The restructure's design ideas: how they moved, what was built, what was lost (2 Jan 2027)

Written by the review session (code F) at Zach's request: "go through the full discussion / threads and varioud designs / redesigns of
the restructure to ensure we have a cohesive record of the actual progression ... find waht all the actual, design ideas in it were and
what was lost etc. what contradicted? I want you to find the core ideas that we should pin to the erestructure version."

Nothing here is decided. "Built" means seen in the code of `claude/arch-overhaul` at 115e6968d, which is not on main. The short
story is also the thread's own history: `python3 tools/records.py open W-112 chapters`.

## Who had already done what

| Work | By | What it gives | What it does not |
|---|---|---|---|
| `phase_comparison.md` (8 Dec) | arch | every proposal up to 8 Dec against the consolidated design: 12 left out, 9 contradicted | stops before the long branch of 9 to 11 Dec, which is where most was lost |
| `architecture_overhaul.md` §14 (8 Dec) | arch | what it did with those 12 | marks the kind registry outdated in one line |
| `../43_threads/overhaul/` (27 Dec) | critic | 958 dated entries in order, and Zach's reasons for starting, not landing and stopping | a timeline, not an explanation; no list of ideas |
| `../43_threads/ideas_that_came_back.md` (27 Dec) | critic | packages and society apart each returned several times | nothing on what was dropped |
| `unconfirmed_rulings_2jan.md` | review | six rulings of 9 and 10 Dec were agents' text | only those six |
| pins on the overhaul (2 Jan) | critic | bug fixes, and seven redesigns | none of the structural ideas below |

This note adds the part from 9 Dec on, and a state for each idea.

## 1. How the aim moved

| When | The aim | What turned it |
|---|---|---|
| 7 Nov | Processes as data: a new process is rows, tested by adding fishing (D4-103) | it worked for processes; features still had to be wired in by hand |
| 16 to 20 Nov | **Features plug in.** A small core; each feature a folder declaring all it adds, kinds of thing included (`feature_packages.md`) | postponed for the verbs and livelihoods (D2-244) |
| 24 Nov | **Content is data on shared mechanisms,** each feature in its folder, a mechanism shared at its second user (`target.md` §1 to §12; D2-353, D2-354) | Zach was annoyed at mechanisms built for one exact case |
| 6 to 8 Dec | **Six parts with one-way imports,** one owner per record, society and minds apart, body and needs, time within the day | fresh reads of the code; Zach's questions. One general form for every registry was dropped as likely to break |
| 8 Dec | **A plan in waves,** the safety checks first | "Please start the build" |
| 9 Dec, early | One long branch; an owner for each record; the wild, then the woods, made into packages | Zach: "actually restrucutre now". The waves were left without the plan being changed |
| 9 Dec, evening, to 11 Dec | **Locality of the features there are:** a folder and one interface each, outside reads driven down | two briefs by the review session (DA-24, DA-25) |
| 9 to 10 Dec, beside it | The skeleton: types that enforce what they need; public facts; then a map and a full redesign | Zach's objection to "JUST privatisaation"; none of it reached the branch |
| 11 Dec | Paused | exams, holidays, experiments |
| 27 Dec to 2 Jan | Triage, versions and pins, the review that found the loss | |

**The turn that cost most** was the evening of 9 Dec. Until then the aim was that *new* things plug in. After it, the aim was that
*existing* things are tidy. Zach had named both: locality "alongside extensibility / abstraction". Tidy folders did not give the
second: of 95 feature commits from November replayed on the branch, 18 would stay in one folder.

## 2. The ideas, and where each stands

State: **built**, **part**, **not built** (decided or planned, no code), **dropped** (by a text, with or without a reason),
**never carried** (no plan ever held it).

### The shape of the engine

| # | Idea | From | Whose | State |
|---|---|---|---|---|
| 1 | One state, one way to change it, a journal, keyed draws | before | D4-34 | built; kept by every design |
| 2 | Each feature in its own folder | 16 Nov | Zach: "I like the idea of each being its own folder"; DA-23 | built for 13 |
| 3 | A feature declares everything it adds, in a manifest; the core names no feature | 16 Nov | agent's design; Zach, 9 Dec: "whatever things registers through the core itself only works through the public inteface of hte feature" | **part.** The mechanism exists (`engine/packages.py`: hooks, keyed records, 12 registries, checked at load). Five features have a manifest; only the wild and the woods use it fully; life, gear and farming use one or a few points. Then banned for the rest (DA-24) |
| 4 | A registration says what other features it needs (`requires`, `unless`) | 16 Nov | Zach: "each sign can register which other packages it requires" | part: on craft rows by pack; not in the manifest |
| 5 | **Kinds of thing declared by features,** with what each can do (be a place, be claimed, hold goods, have a name) | 16 Nov; again 9 Dec | agent's design, then Zach: "we don't have types of things, that enforce what they need" | **dropped** 8 Dec as "outdated: each has a home in the parts". The homes were named; the registry was not replaced. Returned as the skeleton, which never reached the branch |
| 6 | One-way imports between six parts; society and minds above physics | 6 to 8 Dec | arch; QA-1 open | part: the engine no longer imports its tools; no check by part |
| 7 | One public interface per feature, private internals | 7 and 9 Dec | Zach, both days | built for the carved features |
| 8 | One owner for each record, changed only by named operations | 7 Dec | arch, from Zach's complaint of coupling | built for the physical records; not for institutions, claims, knowledge, agreements |
| 9 | Build it privately, share it at the second user | 24 Nov | Zach's framing; QA-36 open | a rule, not code. DA-24 turned it into "no new general structure" |
| 10 | Content is rows with properties; code never asks a thing's name | 24 Nov | D2-353 | part: about 73 of 161 crafts are still in the central file |
| 11 | Registries checked at load | 24 Nov | D2-353 | part: packages and interfaces; not every table |
| 12 | Facts of the world public, a rule's own bookkeeping private | 10 Dec | Zach: "Why should that not be public?" | **never carried.** The branch did the opposite with the soil: it is in farming's record |
| 13 | Requirements fail when the code loads | 10 Dec | Zach: "fail at 'compile time' so to speak" | never carried |
| 14 | Documentation as data: required for mechanisms, the rest generated | 24 Nov | Zach; QA-5 open | not built |

### The world's own mechanisms

| # | Idea | From | Whose | State |
|---|---|---|---|---|
| 15 | Needs as one table; shelter a need | 7 Nov, 8 Dec | Zach: DA-14, DA-15 | not built: food only |
| 16 | The body apart from the person | 8 Dec | Zach: DA-14 | part: it has an owner; its fields are still on the person. Pinned (LR-14) |
| 17 | The mind behind one interface | 7 Dec | QA-38, Zach yes | built in the main (`minds.py`); birth in `world.py` still writes it directly |
| 18 | A general schedule for the day | 8 Dec | Zach: DA-16 | part: the day's steps; the night's parts are a list; no acts at times. Pinned (LR-15) |
| 19 | Plans with anchors, sleep as a quantity, effort by act | 8 Dec | DA-7 | not built; comes with LR-15 |
| 20 | An act returns a result with a code, time and effort, not a sentence | 24 Nov; wave 3 | arch | **not built, and nothing tracks it.** Time, effort and refusals all wait on it |
| 21 | Yield kinds, night parts and seed steps as lists features join | 16 Nov | arch | built |
| 22 | A birth, a death, a claim changing as one event each feature answers | 9 Dec | arch | part: death and claims; birth not (LA-13) |
| 23 | Weather, water, disease and senses as layers, each with its own way of travelling | 8 Dec | Zach's definition on QA-47 | not built |
| 24 | Some signs carry between places | 23 Oct | Zach: D2-74 | not built since October (LR-18) |
| 25 | Goods with identity | 7 Dec | arch; QA-40 open | not built; pinned (WA-1) |
| 26 | The other copies merged: works, wear, keeping, draws from stores, stocks | 24 Nov | survey; QA-4 open | not built; by design, each waits for content that needs it |
| 27 | Noticing drawn per sign, so a new sign does not change what else is noticed | 16 Nov | agent | not built: still one draw sequence per person per day |
| 28 | Shared conditions and signs with stable names | 24 Nov | QA-2 open | part: packages may add named conditions |

### Society, minds and the experiment

| # | Idea | From | Whose | State |
|---|---|---|---|---|
| 29 | Society apart from physics | 12 Nov | Zach: L-106, DA-17, DA-5 | not built: about 90 places read claims as truth |
| 30 | Claims are what people say, mark or write | 27 Dec | Zach: LE-1 | design only; pinned |
| 31 | One port for every player: model, bot, person | 7 Dec | QA-8 open | not built |
| 32 | People see only where they are and what they know, by a check | 23 Oct, 8 Dec | D4-35; QA-45 open | not enforced: about 70 reads go round it |
| 33 | The experiment declared as its own layer | 8 Dec | QA-39 open | not built |
| 34 | One stream for what the engine skips or refuses | 24 Nov | Zach: "there is no unified error logging"; QA-37 open | not built |
| 35 | Reacting within the day | 8 Dec | WA-3 | design only |

## 3. What contradicted what

| | One text | Another | Where it stands |
|---|---|---|---|
| 1 | The core names no feature; features register (Nov; Zach 9 Dec) | "No new slot for a feature every world has; the core calls it by name" (DA-24) | open: clauses 13 and 14 of QF-1 |
| 2 | Kinds of thing are declared (Nov; Zach 9 Dec) | "Outdated" (overhaul §14); "no new general structure" (DA-24, DA-25) | open: clause 18 |
| 3 | Facts are public (Zach 10 Dec) | Reads from outside may only fall; the soil moves into farming (DA-20, DA-24) | open: clauses 4, 15, 17 |
| 4 | The goal is locality and extensibility (Zach 9 Dec) | The goal is locality (DA-24) | open: clause 9 |
| 5 | DA-24 (9 Dec, 18:31): "no manifest" for anything but the wild and woods | Life and farming had been given one an hour before, to answer a death and a changed claim; gear was given one the next morning, under DA-25 | the work needed the banned thing. The review session had told Zach only two features had one; five do |
| 6 | The plan cuts folders last, in one step (8 Dec) | The branch cut them first (9 Dec) | overtaken (CR-2); the plan still reads as if the waves go on |
| 7 | One general registry form first (24 Nov) | Plain registries, a common form after three (6 Dec) | settled: the second |
| 8 | Order of phases worked out from what each reads (16 Nov) | Order written by hand, since it is a decision about the world (8 Dec) | settled: the second |
| 9 | An event scheduler rejected (8 Dec, morning) | A general schedule (DA-16, Zach, the same day) | settled: DA-16 |
| 10 | Claims, offers and agreements are records of the physical core (D4-34) | Society is separate (DA-17) | settled: DA-17; the code still has the first |
| 11 | Claims leave the engine: pinned to the overhaul (LE-1) | Separating society from the world: moved to the version after (L-106) | **live, from today's pins.** LE-1 waits on QA-18, where the line is for what the engine may know, which is the heart of L-106 |
| 12 | Nothing is seen beyond one's place (D4-35) | Some signs carry (D2-74) | settled: D2-74 amends it; not built |
| 13 | Gates inside the engine (generator redesign) | Gates outside (DA-2) | open: CR-1 |
| 14 | A herd is a basic type (the 10 Dec redesign) | A herd is one kind of animal group (Zach, 2 Jan) | in `world_skeleton.md` §11, under discussion |

## 4. What was lost, by how

- **Overruled as a side effect, with no one saying so:** features plug in (3), extensibility as a goal, sharing structure (9).
- **Called outdated in one line, and then needed:** kinds of thing (5). A trial feature on the branch (beehives, 2 Jan) worked from
  one folder and three small core edits, and broke exactly here: a hive could not be found by name, and a claim on one had no place.
- **Said by Zach, agreed with, and not carried to the branch:** public facts (12), failing at load (13). Both failures were the review
  session's.
- **Planned, then left behind when the waves were:** act results (20), the needs table (15), the player port (31).
- **Decided in October and still unbuilt:** signs between places (24).

Left out on purpose and rightly: one form for all registries, a full entity-component system, an event bus, a phase order worked out
by the machine, coarse societies elsewhere (DA-6).

## 5. The core ideas

Thirty-five ideas come down to five that the rest hang from. The first three are one design: what a thing is, how a feature adds to
it, and who may read it.

1. **Types of thing that enforce what they need** (5, 13; the skeleton §1, §3, §11). The root: it is what makes a new feature local,
   and its absence is why packages had to be wired point by point.
2. **Every feature plugs in the same way** (3, 4, 10, 11, 21, 22). Mostly finishing what `packages.py` began, and moving each craft to
   its feature.
3. **Facts are public, bookkeeping is private** (12, 7, 8). Small: change the measure, put the soil back, drop getters that only wrap
   a field.
4. **An act returns a result, not a sentence** (20). Small, and time within the day, effort and counted refusals wait on it.
5. **Needs as one table** (15). Already ruled by Zach; the body's redesign writes into it.

**2 Jan, later.** Zach: "1 yes, 4 definitely, 5 definitely". LF-1, LF-4 and WA-10 are pinned. He asked why 2 has to be so, and how certain 3
is. Looked at again, both were put too strongly:
- **2 (LF-2).** It need not be every feature. In the replay of 95 commits, plugging in everything moved 18 to 33 in one folder: some gain,
  and calls by name are easier to follow. What is needed is that a *new* feature can join each list; existing ones move when touched.
- **3 (LF-3).** The principle is his and sound. "The soil goes back to the parcel" is not certain: fertility is kept for each holder's part of a
  field, only farming changes it, and anyone can already ask for it. The sure part is to stop counting reads of public facts as faults.
- **The test** is no longer bees alone (`world_skeleton.md` §11).

Proposed for the overhaul at first, as suggestions until Zach says so: LF-1, LF-2, LF-3, LF-4 and WA-10. All five redo parts the overhaul already
rebuilt or planned, so they fit DR-10. For the version after: signs that carry between places (LR-18), with layers as its frame (QA-47).

**The order:** 4 and 3 are small and independent. 1 comes before 2, or every plug-in point is shaped round the feature that needed it
first, as several were for the wild.

**The test for 1 and 2 together:** split the herd into animal group, its kind, and its keeping; then add bees and hives with no core
edit but the install list. Bees stay a test and are not content for the overhaul (DR-10).

**The case against.** This is the third time a general structure is proposed, and Zach said on 24 Nov of earlier ones that they "break
and you build around them". The guard is to build types for living things and made things only, since herds and buildings already
need them, and to stop if bees force a change to the shared code.

**Not proposed,** and why: the player port (31), confinement as a check (32) and the experiment's layer (33) matter more to the
experiments than to new features, and no run is waiting on them; noticing per sign (27) changes what people see, so it goes with the
signs design; merging the other copies (26) waits for content, as designed.

## What is still missing (2 Jan, after types, act results, needs, body, mind, public facts and plug-ins were pinned)

Zach: "moving to rest of estructura. What else is missing?" The review session's reading; only the pins are his.

**Not pinned, and now needed by what is:**
- **People limited to what they sense, by a check (32; QA-45).** About 70 reads on the branch go round the gateway. With the mind a closed system this is its wall, so
  the earlier "not proposed" no longer holds.
- **Noticing drawn per sign (27).** One sequence of draws serves each person each day (`perceive.py:371` on), so adding a sign changes what else they notice. Every new
  condition adds signs, so a fever would change unrelated behaviour and spoil a comparison of runs.
- **One record of what the engine skips or defaults (34; QA-37).** About a dozen places swallow an error and carry on. Act results already bring the codes.

**Pinned, with little or no design:**
- **The act** (LF-4). Only the result's shape is sketched. Not designed: the order of checks (the person meant it, the body can, the world allows), what stops part-way, what
  is used up on a failure.
- **Time within the day** (LR-15). Needs, tiredness and act results all lean on it.
- **Claims and society** (LE-1, L-174) against L-106, in the version after: the line between them is QA-18.

**No plan that holds.** `overhaul_build_plan.md` still reads as its waves, which the branch did not follow. None says what finished means.

**The branch is not on main.** 557 commits since 9 Dec. A trial merge on 2 Jan conflicts in two engine files and one deleted one, besides records, so it is still cheap.
Waits on the six demonstrations (QA-98) and QF-1.

**Redesigned elsewhere meanwhile.** Travel is moving to one-day roads with places between (WD-2), and boats and carts are designed (WD-1). Roads' inside should not be
reworked in the overhaul, and a thing that moves, carries and can be boarded is a case the types must allow.

**Can wait:** layers and signs between places, the player port, the experiment's layer, merging other copies, reacting within the day.

**Order proposed:** land the branch; rewrite the plan; then types and the act designed together; body, mind and needs; time; claims last.

## 6. What could not be checked

- Who wrote DA-19 to DA-22 (see `unconfirmed_rulings_2jan.md`).
- Conversations held in other sessions are read only through what those sessions recorded.
- Counts on the branch (crafts, outside reads) are text and syntax-tree counts of 1 and 2 Jan, not committed.
