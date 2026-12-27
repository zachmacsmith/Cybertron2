---
id: docs/review/38_space_engine/81_bug_sweep/findings/refusals.md
kind: note
updated: "2026-12-27"
---
# Refusals: what people thought they could do

*note · `docs/review/38_space_engine/81_bug_sweep/findings/refusals.md`*


Five Wealdmarch runs (10 to 14). Code is `/home/user/eng/wm/cybertron2/engine/`. Unless a line says otherwise, counts are distinct (run, person, day) cases, mostly from the evening results, over all five runs. Causes use the brief's four: **1 interface, 2 world state or rules, 3 honest false information, 4 model**.

Note for the checker: `refusals.tsv` only holds "Refused:" lines. Unit shortfalls are reported as "Not done: ..." and are not in it.

## 1. Household members keep "caring for" children who have grown up, and are never told

- **What:** "Refused: work: there is no child called 'Isolde' here", with Isolde in the same room. 1,506 cases where a morning plan included the care (10: 448, 11: 272, 12: 247, 13: 397, 14: 142). The child is by then a youth or adult, sometimes an elder.
- **Trail (run 10, Eda, d16):** Isolde becomes a youth at `d16.dawn` (event: "Isolde is grown now, a youth", concerns Baldwin, Eda, Ida, Isolde, Odo). Eda, her mother, at home, plans `care at Isolde` in `d16.decide.Eda.1`, is refused, and her evening `why` is "I missed the care for Isolde because I was at East Wood. ... Tomorrow I'll see that Isolde is cared for first". She never got the "is grown" line. Baldwin got it in `d16.evening.Baldwin.1`. The household rule "2. Eda: work care at Isolde" still stands in her evening message, her system prompt says only "Isolde: your daughter", and her kept memory says "Keep her fed, warm and beside someone".
- **Mechanism:**
  - `life.py:208` raises "grown" at dawn without `dawn=True`, so `perceive.py` `dawn()` skips it (`e.get("dawn")`).
  - It has no `about`, so `happened_to` (perceive.py ~262) is false even for a parent, and `evening()` rolls a chance on it.
  - Measured: of concerned people, **1,215 of 1,651 (74%) never had the line** in any message in the following 2 days.
  - `prompt.py:830` `_who` tags only babies and children, so a youth reads like an adult, and nothing says when a child stopped being one.
  - The care rule and remembered intentions never expire.
- **Where I landed:** 1 (interface), with a rules part (the standing care rule outlives the child). High confidence. About 69% of refused cases had never been shown "X is grown now" at any earlier point. The other 31% had seen it and kept caring anyway, which is 4 plus the stale rule. Refusals are overwhelmingly Haiku. The message is also unhelpful: it says the child is not "here" when the truth is "no longer a child".
- **Cost:** the planned care unit is lost, "there is no child" reads as a missing child, and the same plan recurs for dozens of days.
- **Related, smaller:** `partner` accepts a youth (`verbs.py:3095 _grown`) but `try` needs adults (`verbs.py:3130`). Run 11 has Hamo, Richard and Wat partnering youths and planning tries (42 such tries in runs 10 to 13).

## 2. A mended house still shows "a fresh crack", and nobody is told it was mended

- **What:** "Refused: work: Forester House is sound", about 2,540 cases, every run and every head model (the largest refusal pattern).
- **Split** (checked against `changes.parquet` building levels):
  - 953 (38%): another person mended it earlier that same day (see finding 3).
  - 1,588: it was already sound at the start of the day. Of these, 484 had "a fresh crack down X's wall" in that morning's message, and about 240 had a last house line in the conversation saying worn, gappy or holed. About 690 more had a break within the last 8 days but no current sign. 192 had neither; unexplained.
- **Trail (run 10):** Forester House drops to level 4 at `d1.night` and is repaired to 5 at `d2.work`. `d2.evening.Hamo.1` then lists both "a fresh crack down Forester House's wall, fallen daub at its foot" and "fresh timber in Forester House's walls: someone has been mending it". Both appear together in **1,266 messages**. Gilbert's `d3.decide` memory still says "Forester House (wattle) is worn and cracked ... needs repairing (2 units)", though the same message's house line says sound.
- **Mechanism:**
  - `signs.py:524` shows the crack while `age <= 2 and to > 0`, without looking at the building's current level.
  - `view.py:_changes` (~line 162) reports a house only when the coarse `condition` changes. Levels 5, 4 and 3 are all condition 2 (`buildings.py:304`), so worn, gappy and mended are never reported in the daily "Since your last morning".
  - The level word appears only in the full house line at a conversation's opening (`prompt.py:689`), so it goes stale until the next opening.
- **Where I landed:** 1 and 2 together (a sign that contradicts the state, and a changes line that hides level changes). High confidence for the code; the split is measured. Beatrice, run 10 `d2.evening`, was refused and then wrote "I helped repair the house": refusals are sometimes not read (4).

## 3. Shared jobs are shown to every member, and they all take them

- **What and where:**
  - Repair: the 953 above.
  - Burial: "there is no one lying unburied here", 337 of 409 had a burial by someone else that same day (run 10, Isolda, Margery and Ida each plan the same bodies).
  - Racks: "nothing done hangs in Hunter House to take down", 243 mentions, mostly run 13 (Randal, Eda, Lucy, Ida, Odo). Each sees "On the rack by the hearth: 2.6 kg of dried meat, done last night, waiting to be taken down" (`d29.decide.Randal.1`) and each plans the `move`, although Ida had said the night before that they would do it.
  - Probably also "the beasts there are watched today" (307 mentions) and "milked today" (55); not traced.
- **Cause:** plans are made at the same time, and the chore line does not say who else has it or will do it. Talk sometimes settles it, often not. In a real village people would see each other start.
- **Where I landed:** 2 (how the day is resolved) and partly 1. The individual refusals are correct. Whether this needs fixing is a design call. Cost: a planned unit each time (free acts such as rack takedown cost nothing).

## 4. `move` from a house's store costs a unit, though the menu calls it free

- **What:** "Not done: move: it takes 1 units and you have 0 left today". Run 10, Henry, `d10.evening.Henry.1`: `move 190 grain from Croft House to the Croft Byre`, to clear the floor for a bed, was not done (reported in `d11.decide`).
- **Mechanism:** the menu says of move, "between your hands and a store here ... (free; a lot taken down, a unit for each 120 kg)", and the evening text lists "give or move goods" among acts that take no work. But `verbs.py:295 cost()` charges the `take` cost for any move whose `from` names a store or thing (`move_from`, ~line 325). Both `run.py:1101` and `evening.py:163` spend it. `"from": "Croft House"` on your own house counts.
- **Where I landed:** 1 (menu against code). High confidence from the code. About 450 move acts across the runs name a house in `from`; those that succeeded were presumably charged silently. I saw few outright "Not done" cases (under 100 distinct person-days).

## 5. Raw internal building ids are printed to people

- **What:** under "## As you last saw them": `- reed_house, 3 days ago: Hunter House's door is barred; children's voices about Hunter House` (run 10, `d16.decide.Baldwin.1`). Ids such as `croft_house`, `cole_house` and `fletcher_house`, unrelated to the shown names.
- **How widespread:** every run; 2,741 messages, up to 64 people in run 10, about 5,300 lines.
- **Mechanism:** `view.py:220` calls `PC.beliefs_lines(..., {})` with an empty names map, so `perceive.py:808` falls back to the id. Not a refusal; found on the way.
- **Where I landed:** 1, certain. No reply used an id, so the harm seen is noise.

## 6. The evening offers "fire", and people take it to mean the hearth

- **What:** "a fire in the open takes 1.5 heat from what you carry" to someone at home. 1,179 evening `fire` acts were sent from inside a house or byre; 1,081 of their `why`s talk of the hearth, the house or warmth ("I will keep the fire going and sleep at Mason House", Beatrice, run 10 `d2.evening`). Haiku 1,153 of 1,179.
- **Cause:** the "Tonight" list puts `fire` beside `sleep` with no "in the open". "How life goes" point 4 says a house needs a fire each night, and never that it lights itself from the store. The morning then says "fire lit last night".
- **Where I landed:** 1, high. Cost: low (no fuel is burned at home), but people believe they keep the hearth going.
- The same list offers "set the door" to everyone. 1,466 door refusals are almost all Haiku non-heads. The refusal is clear, yet repeats about 4 times per person. Interface plus 4.

## 7. Private messages: the evening invites a `tell` when the day's allowance is gone

- **What:** "you have sent your 4 private messages for today", 444 person-runs, all models (Opus 5.6 269 mentions, Sonnet 5.6 174).
- **Check:** in 251 of 354 refused person-days with a morning decision, the morning's plan and talk had already used the allowance. None of the 354 evening messages states the count, and the Tonight text says '"tell" is a private word to one person at this place'.
- **Where I landed:** 1, high. Cost: the night's private word is silently lost until the next report.

## 8. Household rules run for members who are away, and the report does not say who or where

- **What:** "Not done by the rules today: whoever has time: gather firewood at South Wood ... (Refused: gather: there is no place called 'South Wood' here)." South Wood is at Reedholme. Henry (head, at Croft House, who gathered at South Wood that same day) reads it in `d23.evening.Henry.1`. John is at Millford that evening.
- **Mechanism:** `book.py:1538` shows the head every member's missed rule, without the name. The refusal says there is no such place "here" rather than that the person is elsewhere.
- **Where I landed:** 1, fairly sure. That John's absence is what caused Henry's line is inference. About 200 mentions, 37 person-runs, mostly heads. The doubled "here)." is a cosmetic fault.

## Smaller items

- **Rooks:** signs say "rooks and pigeons are at the ripe barley" and "rooks and gulls following the plough" (`signs.py:96,123`). `pest work` answers "you know of no pest called 'rooks' on a crop" (111 cases, all models). Pigeons get the helpful "guard the field or scare them" (`wild.py:1184`); rooks are not in the list that triggers it. 1.
- **Drive into a byre:** "there is no place called 'the Croft Byre' here to drive them to", while the byre is right there (`farm.py:1309`: `drive` takes parcels only). Opus 5.6 and 5.5 heads build stalls and then try. Wrong reason given. 1.
- **"You put 19 firewood into Croft House (0 firewood went into Croft House; it is full...)"** (`verbs.py:652 _full_note`): about 1,280 distinct lines. The lead verb contradicts the bracket. 1, wording.
- **`pin`:** "you have no note called '<a whole sentence>'", Haiku, 217 person-runs. They put the thing to remember into `pin`. 4, helped by the terse `"note", "pin", "open", "forget"` line.
- **Talk replies re-send rules:** run 10, Martin drops rule 1 in `d1.decide`, then `[drop 2, drop 1]` in `d1.talk.0`, and gets "there is no rule 1". Harmless.

## Leads followed and dropped

- "Door is barred" on sleeping (420 cases): only 2 looked like someone's own house; visitors at barred doors is as designed.
- "Try: Name is with child already": pregnancy is hidden until it shows (`prompt.py:831`), by design.
- Evening `try` with 0 units: the menu says how many were kept back, and the refusal is correct.
- "Day's work is done" for work sent in the evening: the message says so clearly.
- "Nothing in season", "grazed too short", "fished out": ordinary scarcity.
- Fire in the open refused for lack of fuel when sleeping out: overlaps the known fire items.
- "No body or dead beast called X", "no beasts on X", "no crop in X", "needs bone hook": not traced; the first three may be more of finding 3 or stale sightings.
