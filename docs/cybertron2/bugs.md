# The engine bug register

Faults found in the engine and its interface, written down and **not fixed yet**: they are fixed after the engine's overhaul
(W-112), on the restructured code (Zach, 27 Dec: "a running collection of bugs, where I document them but not fix them yet,
because I can fix them later after restructuring the engine"). Thread: W4-4.

**How an entry is written.** What happens, in the world's words; the evidence (run, day as shown to the people, person, and the
journal lines); where in the code (a file and line on `main`, and whether the overhaul branch `claude/arch-overhaul` still carries
it); why it is a fault and not a design choice (the decision or data it contradicts); what it costs in a run; and the fix as an
idea, not a change. **Status** is one of: *confirmed* (read in the code and seen in a run's journal), *suspected* (seen in a run,
cause not yet read), *not a bug* (kept, with why, so it is not found again).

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

### 1. A father is told of a birth he was not there for (engine; confirmed)

- **What happens:** the night's lines tell the child's father "In the night Hawise gave birth to your daughter, Ysolt" wherever he
  is. The mother's line is right (she was there); the father's has no test that he was at the place.
- **Evidence:** Wealdmarch 10 (`wealdmarch_10_ash-heads-opus55_reed-heads-opus56`, engine v0.2.2), day 8: Ranulf slept out on the
  road from Millford to Reedwick (journal: `d7.night depart`, `transit road:Millford-Reedwick`); Hawise gave birth at Reedwick
  (`d7.night birth`); Ranulf's night lines carried the birth.
- **Code:** `cybertron2/engine/run.py:705` (`night_lines`, the `elif n == child.get("father")` branch); overhaul branch
  `engine/day.py:695`, same.
- **Why a fault:** news no sense carried (the senses guide: never what the person was not present for). The comment cites D2-141,
  which is about pregnancy and food, not about telling the father.
- **Cost:** small; it gives news a day early, and to someone who could be far away.
- **Fix idea:** tell the father only if he slept at the same place; otherwise he learns it as any other news, on arrival or by word.

### 2. A fire in the open is accepted on a dry night's fuel, then silently fails in the rain (engine and report; confirmed)

- **What happens:** the `fire` act checks the fuel in hand against a dry night (1.5 heat) and says "You mean to light a fire
  tonight if you sleep out (1.5 heat: 3 firewood or 1.2 timber)". At night the fire burns 1.5 heat times the weather's fuel factor
  (rain, heavy rain and gale 1.5, snow 1.25), all or nothing. With fuel for a dry night but not a wet one, no fire is lit, no fuel
  is used, and no line says why; the person only reads "With no lit fire your grain went down raw and fed you little."
- **Evidence:** Wealdmarch 10, day 8: Ranulf gave 5 firewood to Fisher House as thanks for his bed, keeping about 3.5 ("At
  nightfall I start for home with a fire's worth of wood"); the act was accepted; that night it rained on the road ("the road was
  mud under the rain"); no firewood left his hands (no `destroy` of firewood at `d7.night`); he ate 2.5 grain raw (0.5 meals) and
  missed a meal.
- **Code:** the check, `cybertron2/engine/verbs.py:2948` (`_fire`: `need = heat.open`, no weather); the burn,
  `cybertron2/engine/night.py:460` (`open_fires`: `heat.open * weather_fuel`); the weather table, `data.py` `heat.weather`. The
  overhaul branch keeps the same check (`engine/verbs.py:1858`).
- **Why a fault:** the person did exactly what the engine said was enough. Two checks of one thing disagree, and the failure is
  silent.
- **Same root, a report fault:** "You lit a fire in the open (1.5 heat from what you carried)" (`run.py`, `night_lines`) always
  prints the dry night's heat, also on a wet night when 2.25 burned.
- **Under D4-126:** the silent failure is the fault; the night line should say why the fire did not catch.
- **Fix idea:** check against the night's weather when the act is taken (the weather is known by then), or warn that rain takes
  more; and a night line when a fire meant does not catch ("the rain took more fuel than you carried, and the fire would not
  catch"); print the heat that burned.

### 3. A fire in the open does not warm someone with no tent or bedroll (engine; confirmed)

- **What happens:** someone sleeping out in the cold with no gear lights a fire ("You lit a fire in the open ...; up to 4 slept by
  it") and is still fed and chilled as if there were none: a cold night's need of 2 rations (not 1.6), and the full chance (0.3)
  of the cold's fall of 2 hunger ("The night in the cold left you starving"), even after eating enough ("Ate 2.2 meals").
- **Code:** `cybertron2/engine/needs.py:33-39` (`food`): the open fire's warmth sits inside `if gear:`, and `night._gear` returns
  `None` for someone with neither tent nor bedroll (`night.py:366`), so the branch is skipped. The data has the case it never
  reaches: `camping_fire["out"]` = 1.6 (`data.py`). The overhaul branch keeps the same code (`engine/needs.py:39`).
- **Evidence:** a night line shown by Zach (27 Dec, a Wealdmarch run): "You slept out, with no roof over you. You lit a fire in
  the open ... The night in the cold left you starving. Ate 2.2 meals." The run and person are not yet looked up.
- **Why a fault:** D2-159 (a fire in the open warms) has no exception for the gearless, and the table's `out` entry shows it was
  meant to apply.
- **Cost:** falls on the poorest and least prepared, the ones a fire matters most for.
- **Fix idea:** take the gearless as gear `"out"` for the camping and fire tables.

### 4. "Here today" leaves out the people one is dealing with (interface; confirmed)

- **What happens:** the morning message names at most 10 of the people present (`PRESENT_MAX`), one's household first, then kin,
  then the rest in no chosen order, and counts the others ("and 4 others"). Someone one has live dealings with (sought for days,
  about to partner, with an open offer, who spoke to one) can be among the uncounted. Private words and acts with a person need
  them here, so a person reads the missing name as "not here".
- **Evidence:** Wealdmarch 10, day 83: Jory, a guest at Croft House, had searched Millford for Rohese for days (his `partner` and
  `try` with her refused on days 79 to 81: "there is nobody called 'Rohese' here"). On day 83 she was at Reedholme with him all
  day (weeding, fishing; they became partners that evening), but his "Here today" named ten others and "4 others". He wrote "I
  speak aloud because I cannot send her a private word", with 3 private messages and 2 used. A `tell` to her would have been
  delivered.
- **Code:** `cybertron2/engine/view.py` (`_present`, `PRESENT_MAX = 10`); the overhaul branch keeps it (`engine/view.py:22`).
- **Cost:** here one unit of work (he spoke aloud instead); in a 64-person village it hides most of who is present, worst for
  guests and travellers, who have few kin to be listed first.
- **Fix idea:** name everyone present (a name is a word or two), or put first those one has dealings with: open offers either
  way, who spoke to one or was spoken to, a partner sought, one's host.

### 5. A refused act does not stop the acts that depended on it (interface; suspected, the case not yet looked up)

- **What happens:** the day's plan runs act by act, and a refused act is skipped while the rest go ahead (`run.py`, the work
  loop: a refusal is recorded and the next act is tried). A departure planned for the evening goes ahead though the take it was
  for was refused.
- **Evidence:** Zach, 27 Dec: Maud went to pick up a pile and then leave; the take was refused because there were several piles
  and the engine did not know which; she left anyway, without what she came for. The run and day are not yet looked up.
- **Why a fault:** D4-127. Only a refused departure under too heavy a load wakes the person again (D4-32, `lighten_prompt`).
- **Fix idea:** as Q4-3 settles; and for an ambiguous target, a refusal that names the choices ("there are two piles of timber
  here: Hugh's by the door and the common pile").

### 6. A member who chooses to sleep at home sleeps outdoors when the beds are full (engine; confirmed)

- **What happens:** the fallback onto the home's floor when its beds are taken covers only members who named no sleeping place. One who names their own house and finds no free bed is left outdoors, with no line saying why; a housemate who said nothing gets the floor.
- **Evidence:** all five runs: of the mornings reading "You slept out", those where the person had chosen their own home: 58 of 288 (run 10), 202 of 352 (11), 150 of 265 (12), 198 of 365 (13), 80 of 144 (14). `docs/review/38_space_engine/81_bug_sweep/findings/sonnet_runs.md` §1.
- **Code:** `night.py:375-433` (`sleeping_places`): a chosen sleeper skips the first loop, so never enters `homeless`, and the floor fallback reads `homeless` only.
- **Why a fault:** D2-165 puts members with no bed on their home's floor; choosing that home should not take it away. Breaks D4-126 too (no reason given). A large share of the cold nights, and the hunger after them, come from this.

### 7. Households are not told reliably that a child has grown, and caring for the youth is refused with a wrong reason (interface; confirmed)

- **What happens:** the "X is grown now, a youth" event reaches carers only if they happen to notice it; the child's lines simply leave the message. Carers go on caring for weeks, and are refused with "there is no child called X here", which reads as "not here".
- **Evidence:** three readers found it apart. About 1,500 to 1,700 care acts on youths across the five runs, the longest 78 days after; 368 of 516 carer and child pairs, and 74% of those concerned, never had the line. A parent in another household (run 11, Simon) cared for his grown children for three weeks, decided the other house was barred, and dismissed a true report. `docs/review/38_space_engine/81_bug_sweep/findings/refusals.md` §1, `haiku_players.md` §1, `sonnet_runs.md` §2-3.
- **Code:** `life.py:208` (the event: no dawn delivery, no `about`); `verbs.py:3145-3149` (the refusal's reason).
- **Why a fault:** D4-126: the reason is wrong (the person is here; they are no longer a child).

### 8. A mended house still shows "a fresh crack" beside "is sound" (interface; confirmed)

- **What happens:** repairing does not clear the record of the break, and the crack sign reads that record, not the building's level, so for up to two days after the mending one message says both. The daily line of what changed does not report a change between the upper levels, so no one is told it was mended, and housemates queue to mend it again.
- **Evidence:** 2,449 morning messages across the five runs carry both; Haiku planned the refused repair in 17% of them, Sonnet and Opus in 8%. `docs/review/38_space_engine/81_bug_sweep/findings/sonnet_runs.md` §4, `haiku_players.md` §3, `refusals.md` §2.
- **Code:** `verbs.py:2990-3024` (`_repair`); `signs.py:518-525` (`BROKE`, lingering `age <= 2`).

### 9. Hunting parties never form: companions on a hunt are silently dropped (engine; confirmed)

- **What happens:** people ask for company with `{"do": "hunt the wild", "with": ...}`; the party code knows only `"do": "gather"` and is handed the plans before act names are normalised, so everyone hunts alone and drives that need a crew are refused.
- **Evidence:** acts with `with` on a hunt in the decisions: 219 (run 10), 98 (11), 346 (12), 89 (13), 31 (14), more for stalking and drives; one "You set out ... with" line in all five runs. Run 10, Baldwin (Opus), day 21: the drives were refused "even though the others said they had joined". `docs/review/38_space_engine/81_bug_sweep/findings/opus_runs.md` §1.
- **Code:** `run.py:1062-1070` (`HP.resolve(w, plans)` on the raw acts); `parties.py:20-30` (`hunting`: `do == "gather"` only).
- **Why a fault:** every cooperative hunt in these runs was a solo hunt; D4-126 too (the `with` vanishes without a word).

### 10. Every household head is shown other households' rule breaches (engine; confirmed)

- **What happens:** a breach of a household's rule is recorded without the household, and the line is shown to any head.
- **Evidence:** run 10, days 8 to 16: heads read "Against the household's rule 1: Hugh's own rule takes the grain ..." about a Fielding; Richard (Reeve) saved it as "a strange note". `docs/review/38_space_engine/81_bug_sweep/findings/opus_runs.md` §3.
- **Code:** `book.py:1205` (`_against`: no household); `book.py:1541` (`if head or ...`; the missed lines just above do check the household).

### 11. A herded herd stops trampling but the sign still says it is trampling (report; confirmed)

- **What happens:** herding a herd skips its whole wandering step, trampling included; the "are in the barley, trampling the young barley" sign does not ask whether it is held.
- **Evidence:** run 14: the Fieldings herded and fenced for days against damage that had stopped after the first night. `docs/review/38_space_engine/81_bug_sweep/findings/haiku_players.md` §2.
- **Code:** `herds.py:152-156` (`wander` returns when `held`; `trample` is called from it, line 189); `signs.py:248-252` (`ASTRAY`).

### 12. Deaths by beasts, poison, childbirth and the road make no death event (engine; confirmed)

- **What happens:** starvation and the night's deaths write a `death` event that those present notice; the deaths in `wild.py`, `life.py` (childbirth) and `roads.py` apply `die` and nothing else, so nobody present is told.
- **Evidence:** run 11: 17 such deaths. `docs/review/38_space_engine/81_bug_sweep/findings/physics.md` §3.
- **Code:** `world.py:925` (`p_die` writes no event); without one: `wild.py:675, 1738, 2549`, `life.py:453, 456`, `roads.py:294`; with one: `night.py:182-186`, `life.py:490-493, 530-533`.
- **Why a fault:** the same thing (a death) is told by some paths and not others; one event from the primitive would make them agree.

### 13. Killed on the day's first act, one is found dead at home, unhurt; and a beast can feed on a body indoors (engine; likely)

- **What happens:** a bear lying up by its kill can kill a person as the act begins, which returns before the day's work is recorded; the body is then laid in the person's house as a death abed. Bodies are open to beasts whether indoors or not, so a brown bear fed on a body in Hayward House and lay up there.
- **Evidence:** 6 of 13 bear and mushroom deaths whose place shows were laid at home; run 11, days 29 to 34, a bear cached a body in Hayward House, 27 "At Hayward House, a brown bear rose ..." lines to 11 people, and 7 deaths to bears on days 32 to 34 (the link of each death to this cache is inferred). `docs/review/38_space_engine/81_bug_sweep/findings/physics.md` §1-2.
- **Code:** `verbs.py:896-901` (`cache_meet` returns before `worked` is set); `things.py:38-44` (`house_at_death` reads `worked`); `wild._dead_at`, `things.open_dead` (no indoor check; not read by me).

### 14. The dead keep running their standing rules, and can die twice (engine; likely)

- **What happens:** household and own rules run for a person who died earlier that day; two people died a second time, leaving two bodies.
- **Evidence:** run 11 Agnes, run 13 Joan. `docs/review/38_space_engine/81_bug_sweep/findings/physics.md` §6.
- **Code:** `book.py:1424-1440` (`_run` checks units, place and the rule, not `alive`).

### 15. Moving goods out of a house store costs a unit, though the act list shows move at no cost (interface; likely)

- **What happens:** a move out of a store is charged as taking (deliberately, W-102), while the table that gives the acts' costs gives `move` 0.
- **Evidence:** about 450 such moves. `docs/review/38_space_engine/81_bug_sweep/findings/refusals.md` §4.
- **Code:** `verbs.py:30` (`"move": ... "cost": 0`); `verbs.py:324-326` (out of a store: `VERB["take"]["cost"]`). Whether the menu prints the 0 is not checked.

### 16. A refused move to store explains it falsely: "work done for your household puts what it gives straight into its store" (interface; confirmed)

- **What happens:** the parenthesis is added to any refused move to store when some store holds the good; work goes to the worker's hands unless `for` names the household.
- **Evidence:** run 10, Isolde (Opus), day 56: learned it as true and added `"for": "my household"` to every hunt, which then seemed to confirm it. `docs/review/38_space_engine/81_bug_sweep/findings/opus_runs.md` §4.
- **Code:** `verbs.py:2225-2231`.

### 17. Resending the plan at talk time adds the household's rules a second time (engine; likely)

- **What happens:** the talk prompt says the whole plan given again replaces the one before; acts are replaced, rules are appended with new numbers.
- **Evidence:** 17 identical same-day rule sets in run 12, 9 in run 10; run 12, Osbert, day 1: "Rule 1: at least 6 hen ..." and "Rule 2" alike. `docs/review/38_space_engine/81_bug_sweep/findings/opus_runs.md` §6.
- **Code:** `prompt.py:988-990` (the promise); `book.py` near 896 (the append; not read by me).

### 18. "Not done by the rules" does not say whose act failed (interface; likely)

- **What happens:** a household rule run for a member who is away fails where they are, and the head reads the reason with no name: "there is no place called 'South Wood' here", while standing where South Wood is.
- **Evidence:** run 10, Henry dropped a working firewood rule because it "keeps being refused". `docs/review/38_space_engine/81_bug_sweep/findings/opus_runs.md` §5, `refusals.md` §8.
- **Code:** `book.py:1536-1539`.

### 19. "make snares" tends the household's line instead (interface; likely)

- **What happens:** snares are listed under both making and setting; a set technique named alone tends one's standing line (u2 §3), so a request to make snares takes the catch.
- **Evidence:** run 10, day 28: Ellen, asked to make snares, took 2 hares from Godfrey's line, and Godfrey found it empty. `docs/review/38_space_engine/81_bug_sweep/findings/opus_runs.md` §2.
- **Code:** `placed.py:393-402` (`named_alone`).

### 20. Raw building ids are printed to people (report; likely)

- **What happens:** "As you last saw them" is built with an empty map of names, so it falls back to the id ("reed_house, 3 days ago: ...").
- **Evidence:** 2,741 messages across the five runs. `docs/review/38_space_engine/81_bug_sweep/findings/refusals.md` §5.
- **Code:** `view.py:218-221` (`PC.beliefs_lines(..., {})`).

### 21. An empty pin (`"pin": "[]"` or `[]`) is read as a note's name (engine; confirmed)

- **What happens:** the empty case catches none, null and empty quotes, not an empty list, so it is refused "you have no note called '[]'".
- **Evidence:** 1,088 Haiku replies, none from Sonnet or Opus. `docs/review/38_space_engine/81_bug_sweep/findings/haiku_players.md` §5.
- **Code:** `perceive.py:835-851`.

### 22. The partner line outlives the partner's death (interface; likely)

- **What happens:** "Your partner: X." is cleared only by a perceived death event; finding or burying the body does not clear it (and see 12: many deaths make no event).
- **Evidence:** `docs/review/38_space_engine/81_bug_sweep/findings/physics.md` §4.
- **Code:** `perceive.py:655-659`.

### 23. The weight limit is checked when the journey is chosen, not at departure (engine; likely)

- **What happens:** goods received later that day are carried off over the limit.
- **Evidence:** 47 of 620 departures over the limit, one at 117.7 of 10; 29 of them had been given goods that day. `docs/review/38_space_engine/81_bug_sweep/findings/physics.md` §5.
- **Code:** not read by me.

### 24. A private answer given in the morning's talk mostly never reaches the person who asked (engine; confirmed)

- **What happens:** B answers A's private message in the morning's round of talk. A is not asked again before work, the evening does
  not show it, and the next morning says "Heard (besides what was said to you, which you answered at the time)" and leaves it out.
  A sees the answer only when that morning opens a new three-day stretch.
- **Evidence:** `m5_opus56` (engine v0.0 with the heads patch), every day: of 1,306 private answers of 50 letters or more, 767 (59%) are not in
  the asker's next morning message, all on mornings with that line; the 496 on the other mornings are all there. In 43 cases the
  asker had no message or heard nothing.
- **Code:** `cybertron2/engine/prompt.py:401` (`_yesterday_record`); the same line stands at v0.0 (00c8cb9b) and v0.2.2 (1c7681be).
  The evening's second round looks to have the same path (`evening.py:136`; read, not measured).
- **Why a fault:** the line's premise, that the person answered at the time, is false for whatever arrives in the answer round.
- **Cost:** likely large for cooperation: agreements, lessons and shared work arranged by private word are left hanging. Whether it
  weighs more on models that use private words more is not measured.
- **Fix idea:** show at the next morning the private words that arrived after one's last reply of the day.

### Smaller, not yet checked against the code

From the readers' accounts (`docs/review/38_space_engine/81_bug_sweep/findings/`): nothing says the hearth at home lights itself,
and Haiku uses `fire` indoors hundreds of times a run (`haiku_players.md` §4, `refusals.md` §6); byre stalls are never explained
(`opus_runs.md` §7); the evening invites a private word when the day's allowance is spent and never gives the count
(`refusals.md` §7, `opus_runs.md` §8); "a infant" in the death line, milk on a herd with only a bull, names like "Godiva's child
42" (`physics.md`); "You put 19 ... (0 went in)", goods in hand over the printed weight limit, repeated result lines and amounts
near zero printed as "0" (`refusals.md`, `sonnet_runs.md`); the sound "the crack of hedges" read as a gap in a hedge
(`haiku_players.md` §6).

From writing the draft wiki (`docs/review/44_wiki_check/spec_v_code.md`; read in the code, none seen in a run): a theft from a
house store is logged as an ordinary draw, so a householder short of that good the same day can be told who took it
(`verbs.py:754`, `_short_note`); a child's memories are saved to a list shown only to models that do not rewrite their own memory,
in practice Haiku (`life.py:190`, `prompt.py:673`); people are told making works about 1 in 2 with a rough idea and 3 in 4 when
capable, where the code uses 55% and 80% for most crafts and 35% and 65% for the hardest (compare Q-229); a head's order to
forage does nothing for children where wild food is on, as the craft that replaced it is not open to them.

### Which engines of Society Eval 0.1 each stands in (27 Dec)

Every entry above was read in both engines the 0.1 runs used (00c8cb9b for Worlds 1 and 3, 1c7681be for World 2): entries 1 to 24 and nine
of the smaller ones stand in both, with file and line for each in `docs/review/44_wiki_check/v0.1.0/faults.json`. Seen since in runs: 13, 14,
17, 20 and 23, and childhood memories shown to Haiku models only (0 of 1,440 morning messages in m5_opus56, 857 of 7,494 in a World 2 run).

Only in Worlds 1 and 3, fixed before World 2 and not registered until now (`faults_fixed.json` there): people born in a run never given the
goal (0 of 225 memory openings in m5_opus56, against 335 of 335 for founders; D5-22); a plough or hoe digs in a standing crop beside bare
ground (D5-24, D5-29); an overloaded traveller's "go" misread, so none set out (0 of 108; 0 of 26 in m5_opus56); a claim on another's
building or herd gives full rights (D5-20); "keep at least N" over several goods keeps N of each; a hungry person not told which rule kept
food back; rats' sudden illness at its cap in every home (D5-15).

### Design questions the sweep raised (not faults)

- Everyone takes the same shared job: many mend one house or bury one body (953 of the repair refusals, 337 of 409 burial
  refusals), all refused correctly; who claims a shared task is a design call (`refusals.md` §3).

- From the draft wiki, each perhaps intended: wounds never heal; mills take only `grain`, so rye cannot be ground or baked; a
  household left with no grown member gets no head when a youth later grows up.

### Not bugs (kept so they are not found again)

- **"Your offer O2253 is already open" after "You offered O2253"** (Wealdmarch 10, day 8, Ranulf): his plan and his talk reply both
  carried the same three offers; the engine kept one of each, and they lapsed at night when he left (`close_offer ... lapsed`), as
  "open while you stay here" says. Noise in the report only.

## Earlier lists (found before this register; not yet moved here)

- Engine bugs found by the package inventory (Q-49).
- The 33 suspected engine faults found while writing the craft lines; first: manuring never uses its dung, the rough and capable
  lines promise failure odds that gathering and field work never roll, hunting weapons and dip nets never wear (Q-229).
- The fishing bugs the live runs exposed (Q-79), the lamprey's run size (Q-106), wording bugs in household names and meal lines
  (L-178).

Entries 6 to 23 come from the sweep of Wealdmarch 10 to 14 (`docs/review/38_space_engine/81_bug_sweep/`), checked against the
code at 1c7681be: *confirmed* where the code was read and the journal shows it, *likely* where a reader traced it and the code
was read only in part.

Current as of 27 Dec 2026.
