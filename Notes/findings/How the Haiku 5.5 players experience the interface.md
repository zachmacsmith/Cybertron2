---
id: docs/review/38_space_engine/81_bug_sweep/findings/haiku_players.md
kind: note
updated: "2026-12-27"
---
# How the Haiku 5.5 players experience the interface

*note · `docs/review/38_space_engine/81_bug_sweep/findings/haiku_players.md`*


Angle: run 14 (`wealdmarch_14_ash-haiku55_reed-heads-sonnet55`), mostly the Fieldings of Ashby (Walter, days 1-15) and Maud of the
Haywards, plus targeted traces in the other four runs. "Day" is the day shown to people (engine day + 1) unless a key is given.
Code paths are under `/home/user/eng/wm/cybertron2/engine/`.

## 1. Children grow up silently; their carers go on "caring" for them for weeks

- **Noticed:** run 14, day 17: Gillian (born day 5) has become a youth. Laurence writes "Gillian and Wymarc each need one unit of
  care today or they may die" (`d16.decide.Laurence.1`), Petronel the same. Both are refused "there is no child called 'Gillian'
  here". Petronel is still minding Gillian on days 35-41 (`d34.decide.Petronel.1` onwards) and writes "the work still refuses
  Gillian by name as not a child; I must ask Amice how she is counted". On day 38 Petronel draws grain to hand-feed her.
- **Checked:**
  - `life.py:208` emits "X is grown now, a youth" at engine dawn with `concerns=household`, salience 0.4.
  - That morning's decide message does not carry it. Laurence's `d16.decide` "Since last evening" has only Carpenter House's crack.
  - At evening it is a "concerned" line read by chance (`perceive.py` `evening()`, `chance_of`; only things that "happened to
    one" get near-certainty). For Gillian, one of four carers (Robert) ever got it.
  - The child's block in the message just disappears (`prompt.py:850-861`), and the only other cue is that "(a child)" is gone
    after the name in "Here today".
  - The generic "a baby needs 1 a day or it may not live" stays while any other child is in the house.
  - The carer's own long-term line stays: "Gillian, a baby of my household... she may die; I must not let a day go by".
  - Ruled out: Gillian being away (she is in "Here today").
  - Amice did tell the household on day 18 that Gillian was grown. Petronel still went on, led by their own older memory lines.
- **Landed:** interface (1), compounded by stale own memory (3). The engine never reliably tells the household, and the refusal
  reason is wrong-footing: it does not say "Gillian is grown". **High confidence.**
- **Spread:** all five runs. 1,709 care acts planned for already-grown children (1,452 person-days), 1,212 of them 3 or more days
  after they grew, the longest 78 days. 368 of 516 carer-child pairs who did this have no message containing the engine's "X is
  grown now, a youth". 1,642 of the acts are Haiku, 67 Sonnet/Opus. Stronger heads do fall into it, much less often (they also do less
  of the caring, so this is not a controlled comparison).
- **Cost:** refused units and plans built round a baby who does not exist (staying home, not travelling, drawing food).

## 2. Herding holds the oxen in the barley, and the message goes on saying they are trampling it

- **Noticed:** run 14, Ashby, days 2-11. The Fieldings believe their oxen are destroying the barley day after day. Walter, Agnes,
  Joan and Isabel herd them ("I will herd them out first", `d1.decide.Walter.1`), spend about four days fencing, and are refused
  herding because "Agnes is watching them".
- **Checked:**
  - `herds.py:92-94`, `wander`: a herd watched today is "held". It returns before moving **or trampling**. `trample()` is only
    called from `wander`.
  - Changes for the Fielding oxen (`hunt_cattle`): they ate 2.56 of the crop on the first night only. They were watched every day
    from engine d1 to d9 and stayed on Ashby Field's barley parcel with no further `ate` entry until driven off on d9.
  - Yet messages on days 3-9 and 11 say "the Fielding oxen (H4) are in Ashby Field, trampling the young barley". `signs.py`
    ASTRAY tests only `in_crop`, not whether the herd is held. The "swathe flattened" line reads the cumulative trampled quantity
    and also keeps showing.
  - "You watched the Fielding oxen on Ashby Field today" never says they are still in the crop, or that they did no harm.
  - To get them out one must `drive`; `herd` means "watching the beasts" (action list).
- **Landed:** two faults.
  - (a) World/report (2 and 1): beasts standing in a crop all day under a minder do no damage, while the sign says they are
    trampling. **High confidence.**
  - (b) "herd" read as "drive off": Haiku misreads it (4). The action list is clear enough that Opus and Sonnet mostly use
    `drive`, but the English verb invites the mistake.
- **Spread:** (b) in replies saying they will get beasts off or out: Haiku used `herd` 34 times and `drive` 11 times across the
  five runs; Sonnet/Opus `drive` 34, `herd` 1. This is a regex count on "why", so it undercounts. (a) is a code rule, so any run.
- **Unexplained:** nothing on the mechanism. I did not check whether pests account for all the later night losses on that field
  (the oxen have no `ate` record, so they are not the cause).

## 3. One message says the house has a fresh crack and also that it is sound

- **Noticed:** `d8.decide.Walter.1`: under "Here", "Fielding House ... (you saw yesterday: a fresh crack down Fielding House's
  wall...)"; under "You", "Fielding House is sound". Walter plans two repairs, Agnes asks for timber for it, Walter plans to fell
  two loads for it. Refused: "Fielding House is sound".
- **Checked:**
  - Hugh had mended it during the previous day's work (`changes`, `hunt_house` level back to 5 at `d7.work`), after the sighting.
  - The "Here" annotation is the last sighting and is not withdrawn or marked when the thing is mended. The "You" line is live
    state (`knowledge.py:331`).
  - "sound" repair refusals are the most common refusal in run 14 (450 mentions, 66 people). Some are ordinary races (several
    people plan the same repair the same morning); the refusal does not say who mended it, unlike the herd and milk refusals.
- **Landed:** interface (1): contradictory, with no way to tell which is newer unless one knows "You" is current. A careful reader
  can infer it. **High confidence.**
- **Spread:** 2,449 decide messages across five runs carry both statements about the same building. In them Haiku planned the
  refused repair 338 times of 1,976 (17%), Sonnet/Opus 36 of 473 (8%).
- **Cost:** wasted units, and timber fetched or felled for nothing.

## 4. Nobody is told the hearth lights itself, so people "fire" at home

- **Noticed:** Haiku players end the evening with `{"do":"fire"}` to light the house hearth ("I will sleep at Miller House with the
  hearth lit", `d4.evening.Emma.1`). Then: "Refused: fire: a fire in the open takes 1.5 heat from what you carry; you carry 0".
- **Checked:**
  - `night.py:53-79`: a building with a hearth and someone asleep in it burns its store or woodpile automatically. No act is
    needed.
  - The system text says only "A house needs a fire at its hearth each night to cook and keep warm". The only verb named "fire"
    is the open one ("if you sleep out"). The message reports "fire lit last night" but never says who or what lights it.
  - `verbs.py:2963-2972`: the refusal talks about carried fuel, not about being at home. With fuel in hand the act is accepted
    ("...if you sleep out") and does nothing.
- **Landed:** interface omission (1), mostly catching the weak reader (4). The "if you sleep out" text is there, but nothing says
  what does light the hearth. Telling others "light the hearth" (Maud, `d20.evening.Maud.1`) shows the belief. **High on the
  mechanism, medium on how much a stronger model is misled** (they do it far less, but not never).
- **Spread:** evening `fire` acts with home/hearth reasons per run: Haiku 226-440, Sonnet/Opus 3-22. Run 14: 254 mentions of the
  refusal, 50 people.
- **Cost:** small (a free act), plus some confusion about fuel. I found only a few who went to gather fuel afterwards, and could
  not tie that to the refusal.

## 5. `"pin": "[]"` is taken as a note title

- **Noticed:** "Refused: pin: you have no note called “[]”" (e.g. `d8.evening.Walter.1`'s results).
- **Checked:** `pin` is a string in the schema (`prompt.py:45`). The text lists it between array fields (`"note": [...], "pin",
  "open", "forget"`). Haiku fills unused fields with empties and sends the string "[]". `perceive.py:835-853` clears
  "none"/"null"/""/quotes ([[W-111 Priority thread a|W-111]]) but not "[]" or "{}".
- **Landed:** engine parsing bug, triggered by a weak model. **Certain.**
- **Spread:** 1,088 Haiku replies across five runs, none from Sonnet/Opus; 75-94 refusal mentions per run.
- **Cost:** a nonsense refusal line in their morning; no other effect seen.

## 6. A sound sign invents a hedge, and a village goes looking for the gap in it

- **Noticed:** run 14, Ashby: "keep an eye on the oxen and the gaps in the hedge" (Joan, day 2), then "stop the hedge gap"
  (Isabel), `shut the gate` (refused: "there is no fence round Ashby Field, so no gate"), and a kept long-term line "the hedge gap
  stopped".
- **Checked:** `signs.py:260`: any loose herd makes "lowing and the crack of hedges from X". Joan got that line on day 2
  (`d1.evening.Joan.1`) before speaking. The world has no hedge: fences are wood or stone (`data.py` FENCES), and the field had no
  fence at all.
- **Landed:** interface (1): flavour text read as a physical fact, then spread by talk and memory (3). **High for run 14.**
- **Spread:** 21 replies, 5 people, one village. A handful elsewhere in run 10 and 11, which I did not trace.
- **Cost:** a few refused acts. The fence they then built was useful anyway, so little harm.

## Smaller things seen on the way (not traced far)

- **Burial race:** Martin buried Wilmot; three others who planned it got "there is no one lying unburied here" without learning
  who had (`d8.work`). True refusal, unhelpful wording.
- **Offers cannot express a loan or use of an ox, cart, bed or storage room:** "could not read 'the use of the Fielding oxen for a
  day'" (Maud, `d22`), "a bed for the night", "room in the Reeve Byre for 24 grain". 23 distinct unreadable strings across the
  runs, most of them of this kind.
- **No limit on what is held at home:** Walter carries "158.1 grain, 4.9 stone... weight 404.4 of the 10 you can travel with" while
  ploughing and reaping (`d11.decide.Walter.1`). Ploughing puts stone into the hands unasked, and reaping one's own field puts
  grain there unless `for` is given.
- **"no unbroken ground beside it"** (plough refused on a fully ploughed, sown field): Walter read it as "the barley stands on the
  unbroken ground, so I cannot plough it" and carried that in memory (`d3.evening.Walter.1`, `d5.memory.Walter.1`).
- The goal says "at the end of day 200", graded by a score; these runs are 100 days (`run.json`). Possibly intended. The
  project's notes say goals should not be scoring proxies.
- "Market day is on Millford's green every 4th day" appears twice in every long-term memory list read.

## Leads followed and dropped

- "You did:" in the morning lists only evening acts, not the day's work: intended ([[D4-65 An evening at the hearth, and one wave of answers|D4-65]], already read at the hearth), and the
  conversation carries the evening turn into the morning.
- `memory` sent as "null"/"[]": no such line appears in any later message, so it is handled.
- `turn under` suggested in the plough refusal leading people to destroy crops: the turn-under acts I sampled were deliberate
  (old beans, stubble).
- Houses breaking often (224 breaks, 28 buildings, 99 days, mostly frost/snow or ordinary wear): reads as the wear rule working.
- "work done for your household puts what it gives straight into its store" refusals: the text explains it; model slips.
- Known items (birth told to absent father, open fire failing in rain or without gear, ten-name "Here today"): not re-examined.
