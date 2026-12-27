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

Current as of 27 Dec 2026.
