# The engine bug register

Faults found in the engine and its interface, written down and **not fixed yet**: they are fixed after the engine's overhaul
(W-112), on the restructured code (Zach, 27 Dec: "a running collection of bugs, where I document them but not fix them yet,
because I can fix them later after restructuring the engine"). Thread: W4-4.

**This page is made from the entries** (`python3 tools/records.py render`); do not edit it. A bug is an entry of the records, one file each: `open BC-3`
shows one in full, with its evidence, the code and what a fix might be. Add one with `bug new`, a sighting with `bug seen`: how is in
`proposals/bug_register.md` §5. **Whether a version has a bug is worked out** from where it was seen, where its code was read, and which changes
fix it. *Confirmed*: read in the code and seen in a run. *Suspected*: one of the two.

Kinds: **engine** (the rules do the wrong thing), **interface** (the rules are right but what a person is told leads them wrong),
**report** (a line misstates what happened).

Days are given as the people see them (day 1 is the engine's day 0).

## What the fixes follow

Two of Zach's rules for the interface (27 Dec), which every fix here is written to and which a reader of a run checks against:

- **A failure says why (D4-126).** When an act fails, or does not do what the person meant, they are told why in the world's
  terms, so they can work out what to do differently: "the rain took more wood than you carried, and the fire would not catch";
  "you lay down at home, but every bed was taken". It explains and does not prescribe, and it is for the interface and the rules'
  mechanics, not for knowledge people are meant to find out. A silent failure, or a refusal whose reason is wrong or unhelpful,
  is an interface fault under this rule.
- **A refusal that breaks the plan wakes the person (D4-127).** When a refused act leaves the rest of the day's plan pointless,
  the person is asked again before the day goes on, as a refused departure under too heavy a load already is (D4-32). Which
  refusals do so is open: which refusals wake a person to change their plan (Q4-3).

## Entries

### Standing (73)

**Animals**

- In Wealdmarch, Fairwater and Twinmere nearly all the cattle start on a common that is ploughland, where no grass grows: the village can feed about half its herd, and most starve (BD-10; engine, suspected, large; has it: 0.2.2; not checked: 0.1.0, 0.1.1)
- A herd can graze a pasture down to a twentieth, where it hardly regrows, and then every beast is unharmed for three nights and one dies each night after: an overgrazed herd vanishes instead of thinning (BD-13; engine, suspected, large; has it: 0.2.2; not checked: 0.1.0, 0.1.1; wanted in after-overhaul, the one after the next, as a fix)
- Beasts shut in stalls are as open to wolves as beasts outside: the attack looks at the ground's fence and a herder, never at the building (BD-11; engine, suspected, some; has it: 0.2.2; not checked: 0.1.0, 0.1.1; wanted in after-overhaul, the one after the next, as a fix)
- Hunger and wolves always take a calf first, then a cow, then an ox, then the bull, so a herd loses its future first (BD-12; engine, suspected, some; has it: 0.2.2; not checked: 0.1.0, 0.1.1; wanted in after-overhaul, the one after the next, as a fix)
- A herd cannot be taken on the road on purpose: drive only works inside one place, and leading takes one ox, so families that planned to graze a hungry herd a day away had no way to do it (BD-14; engine, suspected, some; has it: 0.2.2; not checked: 0.1.0, 0.1.1; wanted in after-overhaul, the one after the next, as a fix)
- People are told a dog will turn boar and other raiders, and can name a dog for a watch, but no dog can be had: none was in any of 99 stored runs and nothing in the engine gives one (BD-16; interface, suspected, some; has it: 0.2.2; not checked: 0.1.0, 0.1.1)
- A cat is a good in the store: it never eats, ages, breeds or has kittens, though people promise each other kittens (BD-17; engine, suspected, some; has it: 0.2.2; not checked: 0.1.0, 0.1.1)
- A herded herd stops trampling but the sign still says it is trampling (BC-11; report, confirmed, small; has it: 0.1.0, 0.1.1; not checked: 0.2.2)
- Winter stalls for cattle are poorly explained (BC-31; interface, suspected, small; has it: 0.1.0, 0.1.1; not checked: 0.2.2)

**Births**

- A father is told of a birth he was not there for (BC-1; engine, confirmed, small; has it: 0.1.0, 0.1.1; not checked: 0.2.2)

**Building**

- A member who chooses to sleep at home sleeps outdoors when the beds are full (BC-6; engine, confirmed, large; has it: 0.1.0, 0.1.1; not checked: 0.2.2; wanted in overhaul, the next version, as a fix)
- A guest who finds no bed sleeps outdoors and is not told why (B4-2; interface, suspected, some; has it: 0.1.1; not checked: 0.1.0, 0.2.2)
- What a builder knows of a weir's cost is a small river's: on a large river it costs two and a half times as much (B4-13; interface, suspected, some; has it: 0.1.1; not checked: 0.1.0, 0.2.2)
- A mended house still shows "a fresh crack" beside "is sound" (BC-8; interface, confirmed, some; has it: 0.1.0, 0.1.1; not checked: 0.2.2)
- Carrying on a half-built weir by the act that began it is refused, with advice on adding sections (B4-12; interface, suspected, small; has it: 0.1.1; not checked: 0.1.0, 0.2.2)
- One who knows how to build a weir is not told that it wants a crew; one with a rough idea is (B4-14; interface, suspected, small; has it: 0.1.1; not checked: 0.1.0, 0.2.2)
- Two people are told different amounts for the same weir, and not why (B4-15; interface, suspected, small; has it: 0.1.1; not checked: 0.1.0, 0.2.2)
- the weir's scripted trial no longer begins the weir, so tests/test_trials.py fails on main: timber on day 3, withies on day 2, begun never (BD-18; engine, suspected; has it: 0.1.1; not checked: 0.1.0, 0.2.2)

**Death**

- Deaths by beasts, poison, childbirth and the road make no death event (BC-12; engine, confirmed, some; has it: 0.1.0, 0.1.1; not checked: 0.2.2; wanted in overhaul, the next version, as a fix)
- Killed on the day's first act, one is found dead at home, unhurt; and a beast can feed on a body indoors (BC-13; engine, confirmed, some; has it: 0.1.0, 0.1.1; not checked: 0.2.2)
- The list of one's people marks kin dead for everyone in the village where the death was announced, noticed or not, and never for one who finds the body or is told (BG-2; interface, suspected; has it: 0.1.1; not checked: 0.1.0, 0.2.2)

**Farming**

- A crop's standing area is changed at night outside the step that should record it, so replaying the steps from the run's record gives a different field (BG-5; engine, suspected, small; not checked: 0.1.0, 0.1.1, 0.2.2)
- Calves never grow up: a birth adds one to the young, and nothing turns young into cows, oxen or bulls, so a lost ox is never replaced (BD-8; engine, suspected; has it: 0.2.2; not checked: 0.1.0, 0.1.1; wanted in after-overhaul, the one after the next, as a fix)
- Working beasts never tire and have no day's limit: the same pair of oxen can plough for any number of people on one day, and work costs them no extra feed (BD-9; engine, suspected; has it: 0.2.2; not checked: 0.1.0, 0.1.1; wanted in after-overhaul, the one after the next, as a fix)

**Fire**

- A fire in the open is accepted on a dry night's fuel, then silently fails in the rain (BC-2; engine, confirmed, some; has it: 0.1.0, 0.1.1; not checked: 0.2.2)
- A fire in the open does not warm someone with no tent or bedroll (BC-3; engine, confirmed, some; has it: 0.1.0, 0.1.1; not checked: 0.2.2)
- People at home do not know the hearth lights itself (BC-25; interface, confirmed, small; has it: 0.1.0, 0.1.1; not checked: 0.2.2)

**Fishing**

- On day 1 the people named as working a weir are refused: you work no weir here (B4-10; engine, suspected, small; has it: 0.1.1; not checked: 0.1.0, 0.2.2)

**Food**

- One member sleeping without a fire makes the whole household's food count as raw, and everyone at home is put on short rations (B4-4; engine, suspected, some; has it: 0.1.1; not checked: 0.1.0, 0.2.2)

**Gathering**

- Children cannot be sent to gather wild food (BC-30; engine, suspected, small; has it: 0.1.0, 0.1.1; not checked: 0.2.2)

**Households**

- Households are not told reliably that a child has grown, and caring for the youth is refused with a wrong reason (BC-7; interface, confirmed, large; has it: 0.1.0, 0.1.1; not checked: 0.2.2; wanted in overhaul, the next version, as a fix)
- Every household head is shown other households' rule breaches (BC-10; engine, confirmed, small; has it: 0.1.0, 0.1.1; not checked: 0.2.2)
- The dead keep running their standing rules, and can die twice (BC-14; engine, confirmed, small; has it: 0.1.0, 0.1.1; not checked: 0.2.2)
- Resending the plan at talk time adds the household's rules a second time (BC-17; engine, confirmed, small; has it: 0.1.0, 0.1.1; not checked: 0.2.2)
- "Not done by the rules" does not say whose act failed (BC-18; interface, confirmed, small; has it: 0.1.0, 0.1.1; not checked: 0.2.2)
- The partner line outlives the partner's death (BC-22; interface, confirmed, small; has it: 0.1.0, 0.1.1; not checked: 0.2.2)

**Hunting**

- Hunting parties never form: companions on a hunt are silently dropped (BC-9; engine, confirmed, large; has it: 0.1.0, 0.1.1; not checked: 0.2.2; wanted in overhaul, the next version, as a fix)
- "make snares" tends the household's line instead (BC-19; interface, confirmed, small; has it: 0.1.0, 0.1.1; not checked: 0.2.2)

**Knowledge**

- The stated odds of making things differ from the real odds (BC-29; interface, suspected, small; has it: 0.1.0, 0.1.1; not checked: 0.2.2)

**Memory**

- A person whose model changes loses the memory they wrote, most often on becoming head (B4-5; engine, confirmed, large; has it: 0.1.1; not checked: 0.1.0, 0.2.2; wanted in overhaul, the next version, as a fix)
- A memory over its limit is cut off and the person is not told (B4-6; interface, suspected, some; has it: 0.1.1; not checked: 0.1.0, 0.2.2)
- A Haiku villager's memory of a stretch is cut at 150 words, mid-sentence, and they are not told (B4-17; interface, suspected, some; has it: 0.1.1; not checked: 0.1.0, 0.2.2)
- Childhood memories are not shown to most models (BC-28; engine, confirmed, some; has it: 0.1.0, 0.1.1; not checked: 0.2.2)
- An empty pin (`"pin": "[]"` or `[]`) is read as a note's name (BC-21; engine, confirmed, small; has it: 0.1.0, 0.1.1; not checked: 0.2.2)

**Players**

- When the disk is full a run plays on with rows missing from its record, and the count of failures is wiped (B4-16; engine, confirmed, small; has it: 0.1.1; not checked: 0.1.0, 0.2.2)

**Property**

- A village's land is cut to what its starting families need, not what lies within a day's reach, so nothing beyond about 11 to 23 plots can be grazed, mown or cleared (BD-15; engine, suspected, large; has it: 0.2.2; not checked: 0.1.0, 0.1.1)
- A thief can be named to the household by accident (BC-27; engine, suspected, small; has it: 0.1.0, 0.1.1; not checked: 0.2.2)

**Signs**

- Raw building ids are printed to people (BC-20; report, confirmed, small; has it: 0.1.0, 0.1.1; not checked: 0.2.2)
- The sound of straying animals mentions hedges that do not exist (BC-32; report, confirmed, small; has it: 0.1.0, 0.1.1; not checked: 0.2.2)

**Stores**

- A weir has a store like a house's, with no limit, and people use it as a shed (B4-11; engine, suspected, small; has it: 0.1.1; not checked: 0.1.0, 0.2.2)
- Moving goods out of a house store costs a unit, though the act list shows move at no cost (BC-15; interface, confirmed, small; has it: 0.1.0, 0.1.1; not checked: 0.2.2)
- A refused move to store explains it falsely: "work done for your household puts what it gives straight into its store" (BC-16; interface, confirmed, small; has it: 0.1.0, 0.1.1; not checked: 0.2.2)

**Talk**

- A person's fourth private message in one reply is dropped without a word (B4-9; engine, suspected, large; has it: 0.1.1; not checked: 0.1.0, 0.2.2; wanted in overhaul, the next version, as a fix)
- A private answer given in the morning's talk mostly never reaches the person who asked (BC-24; engine, confirmed, large; has it: 0.1.0, 0.1.1; not checked: 0.2.2; wanted in overhaul, the next version, as a fix)
- "Here today" leaves out the people one is dealing with (BC-4; interface, confirmed, some; has it: 0.1.0, 0.1.1; not checked: 0.2.2)
- Spoken and private words past 600 letters are cut off without a word (B4-7; interface, suspected, small; has it: 0.1.0; probably has it: 0.1.1; not checked: 0.2.2)
- The evening does not say how many private messages are left (BC-26; interface, confirmed, small; has it: 0.1.0, 0.1.1; not checked: 0.2.2)
- Speaking at a morning meeting is said to be free but takes a unit of the day's work each time (BG-4; engine, suspected; has it: 0.1.1; not checked: 0.1.0, 0.2.2)

**Travel**

- Someone given goods on the day they set off is never told of it (B4-8; interface, suspected, some; has it: 0.1.1; not checked: 0.1.0, 0.2.2)
- People are never told what one unit of each good weighs until they are already too heavy to leave (BD-1; interface, suspected, some; has it: 0.1.1; not checked: 0.1.0, 0.2.2)
- Someone with a handcart who is over the limit on a cart track is told they can carry only the weight of a person on foot (BD-2; interface, suspected, some; has it: 0.1.1; not checked: 0.1.0, 0.2.2)
- Leading a pack ox is explained wrongly or not at all: the option says only your own household's ox, nothing says it may need hay, and the plain line about harness and ox is never shown (BD-3; interface, suspected, some; has it: 0.1.1; not checked: 0.1.0, 0.2.2)
- Too heavy to leave: goods put into one's own house with "for": "my household" come out of its store, not out of the hands, so the load never drops and the journey is refused (BD-4; engine, suspected, some; has it: 0.1.1; not checked: 0.1.0, 0.2.2)
- A traveller still over the limit after one chance to set goods down is kept home, often for a kilo or two, without being asked again (BD-5; engine, suspected, some; has it: 0.1.1; not checked: 0.1.0, 0.2.2)
- The weight limit is checked when the journey is chosen, not at departure (BC-23; engine, confirmed, small; has it: 0.1.0, 0.1.1; not checked: 0.2.2)
- A ford on a road runs high by its own rule (recent heavy rain), while weirs and traps read the river's flow: the same river can be in flood at the weir and low at the ford (BD-6; engine, suspected; has it: 0.2.2; not checked: 0.1.0, 0.1.1)
- Maybe: the morning message says who is "Gone from here since", though nobody is ever to be told that someone is missing (D2-4) (BG-3; interface, suspected; has it: 0.1.1; not checked: 0.1.0, 0.2.2)

**Work**

- An act planned after the day's units are used up is dropped without a word (B4-1; engine, suspected, some; has it: 0.1.1; not checked: 0.1.0, 0.2.2)
- A refused act does not stop the acts that depended on it (BC-5; interface, suspected, some; has it: 0.1.0, 0.1.1; not checked: 0.2.2)
- Company named for work or a walk is dropped without a word (B4-3; interface, suspected, small; has it: 0.1.1; not checked: 0.1.0, 0.2.2)
- Several result messages are clumsily worded (BC-33; report, confirmed, small; has it: 0.1.0, 0.1.1; not checked: 0.2.2)
- People twist far more cord than they can use: a standing fallback repeats it every day with no point at which there is enough, and the prompt says units not used are wasted (BD-7; interface, suspected; has it: 0.2.2; not checked: 0.1.0, 0.1.1)
- The engine reads its own sentences back as facts: how a line begins or the words in it decide whether an act failed, the units speech costs, and what is worth remembering (BG-1; engine, suspected; has it: 0.1.1; not checked: 0.1.0, 0.2.2; wanted in overhaul, the next version, as a fix)

### Gone from the newest version of its line (7)

**Births**

- Children born in a run grow up without a goal (BC-34; engine, confirmed, large; has it: 0.1.0; fixed: 0.1.1; not checked: 0.2.2)

**Farming**

- Ploughing a sown field destroys the crop (BC-35; engine, confirmed, large; has it: 0.1.0; fixed: 0.1.1; not checked: 0.2.2)

**Food**

- Hungry people are not told a household rule kept the food back (BC-38; interface, confirmed, some; has it: 0.1.0; fixed: 0.1.1; not checked: 0.2.2)
- A rule to keep some food back keeps too much (BC-39; engine, suspected, some; has it: 0.1.0; fixed: 0.1.1; not checked: 0.2.2)

**Illness**

- Rats cause sudden illness at full strength in every home (BC-36; engine, confirmed, some; has it: 0.1.0; fixed: 0.1.1; not checked: 0.2.2)

**Property**

- Claiming someone's house or herd gives full rights to it (BC-37; engine, suspected, some; has it: 0.1.0; fixed: 0.1.1; not checked: 0.2.2)

**Travel**

- Overloaded travellers can never set out (BC-40; engine, confirmed, some; has it: 0.1.0; fixed: 0.1.1; not checked: 0.2.2)

## Design questions the sweep raised (not faults)

- Everyone takes the same shared job: many mend one house or bury one body (953 of the repair refusals, 337 of 409 burial
  refusals), all refused correctly; who claims a shared task is a design call (`refusals.md` §3).

- From the draft wiki, each perhaps intended: wounds never heal; mills take only `grain`, so rye cannot be ground or baked; a
  household left with no grown member gets no head when a youth later grows up.

## Not bugs (kept so they are not found again)

- **"Your offer O2253 is already open" after "You offered O2253"** (Wealdmarch 10, day 8, Ranulf): his plan and his talk reply both
  carried the same three offers; the engine kept one of each, and they lapsed at night when he left (`close_offer ... lapsed`), as
  "open while you stay here" says. Noise in the report only.

## Earlier lists (found before this register; not yet moved here)

- Engine bugs found by the package inventory (Q-49).
- The 33 suspected engine faults found while writing the craft lines; first: manuring never uses its dung, the rough and capable
  lines promise failure odds that gathering and field work never roll, hunting weapons and dip nets never wear (Q-229).
- The fishing bugs the live runs exposed (Q-79), the lamprey's run size (Q-106), wording bugs in household names and meal lines
  (L-178).

BC-1 to BC-24 were this page's entries 1 to 24, in order. BC-6 to BC-23 come from the sweep of Wealdmarch 10 to 14
(`docs/review/38_space_engine/81_bug_sweep/`). BC-25 to BC-33 were its smaller ones; BC-34 to BC-40 were fixed before World 2.
Milk recorded for a herd with only a bull was left out: a stored figure under one, with no effect found in any run.

Current as of 27 Dec 2026.

<!--made:518d781463-->
