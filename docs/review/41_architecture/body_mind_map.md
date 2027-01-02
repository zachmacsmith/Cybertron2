# Every way in and out of the body, the mind and skill, as the engine has them (WF-1)

Session bodymind, 2 Jan 2027. Zach: "map out all the current existing interfaz in and out of the body and mind". Read and measured on
`claude/arch-overhaul` at 115e6968d (not moved since the brief); paths are under `cybertron2/engine/`. What to do about it is in
[mind_body_split.md](../../cybertron2/proposals/mind_body_split.md). Instruments: `body_mind_scan.py`, `body_mind_trace.py`.

## 1. What the map says

1. **Most of what a person reads was never sensed.** In bots' ordinary play, 79% of the morning message is written straight from the world or the body at that
   moment (the house, its store, who is here, the ground), 12% is what one's acts came to, 6% is what was heard, and 4% came through the
   noticing rule. An interface for the mind that covers only what is sensed covers the small part.
2. **Nothing is one door.** A mind is written from 40 places in 17 files outside its own modules. A body's hidden state is read at 47 and changed at 30 (11 of them
   deaths), and part of it is kept in the day's notes and the night's record instead.
3. **A person has a third store nobody counted: the running conversation** (`converse.py`). Everything shown in a stretch of days stays in front of the
   model until the stretch ends, whatever the engine's record says.
4. **The engine reads its own sentences back as facts.** Whether an act failed, how much was said and what is worth remembering are decided by how a line
   begins or what words are in it. Those lines cannot go into a mind as plain text until the fact is carried beside the words.
5. **A person can die in 11 places, and 6 of them are never announced** (BC-12, known). Forced in a run: a wife died in childbirth, and next morning her husband's
   message listed "Edith: your wife" and, lower down, "the body of Edith lies at the Glade".
6. **Being told of a death changes nothing the engine keeps.** Naming a craft or a place in speech teaches it; saying "Edith is dead" does not
   touch the listener's list of kin. Only being where the death was announced does.

## 2. How it was counted

| Method | Body, lines | Mind, lines | Skill, lines | What it could not see |
|---|---|---|---|---|
| **By name** (syntax tree, every spelling I found) | 66 | 109 | 36 | a field named by a variable (`settle._strength` reads `x[base]`); what is inside a record once handed over; hooks called by a dotted name |
| **By what touches each record** (13 bot runs on 11 worlds, about 330 tests, the act tour on 3 runs, each record wrapped to log its caller) | 47 | 118 | 25 | code that did not run (poison, the "starving" rule); writes inside a nested part, which show as reads; the four worlds that must be generated first |
| **Backwards from each prompt** (which world tables each prompt function reads; the share of text by section) | see section 5 | | | which fact in a table; real models' messages (bots' only); the system prompt's share |
| Found by both of the first two | 31 | 77 | 15 | |

The two overlap by only about half to two thirds, so neither alone is a count. The totals in this file are the two together, with tests and false matches taken
out by hand. The first count (46 reads of the body in 12 files) was close. "About 15 of skill" was half: 31 lines in 18 files. "About 37 places in 13 files" writing
to a mind is 40 in 17.

## 3. The body

**In** (who starts it is the world in every row):

| Way | Where | Passes | Kind |
|---|---|---|---|
| a meal eaten or missed | `night.py:193, 201` with `missed` at `:194, 197, 202` | hunger one step up or down | write; the rule is the night's |
| the cold, or soaked and cold | `night.py:209` | hunger to -2 | write |
| a fight | `settle.py:155` | wounded, and hunger to -2 | write |
| a beast, hunting or at its kill | `features/wild/hunting.py:247`, `carrion.py:34` | wounded | write |
| bad food | `features/wild/foraging.py:198` | hunger one step down | write; reads the body first |
| ate raw | `night.py:183` | the day | write, for a sign only |
| slept out | `night.py:108` | the day, cold or not | owner's call |
| walked, tired | `labour.py:64, 66` | legs, units off tomorrow | owner's call |
| grew; conceived, lost, delivered; cared for | `features/life/life.py` `dawn`, `_conceive`, `_pregnancies`, `_birth`, `_young` | the day, the father, the carers | owner's call |
| born | `world.p_born` (`world.py:253`) | a whole person | write |
| stood guard | `verbs._guard` to `owners/people.guarded` | the day | a fact of the body kept as the person's |

Hunger's rule is in four places (meals, cold, poison, a fight). Nothing ever clears `wounded`.

**Kept elsewhere for the day** (`s["today"]`, gone at dawn), each a fact about a body:

| Note | Written | Read |
|---|---|---|
| `soaked` | `roads.py:288` | `night.py:207` |
| `units` (worked, pushed past) | `labour.py:68` | `labour.py:30`, `night.py:187` |
| `night_watch`, `guards` | `verbs._guard`, `fuse._defend`, `wild/groups.py:701` | `labour.py:35, 54`, `settle.py:27` |
| `care`, `care_by`, `care_gift` | the care act | `life.py:224, 470, 477, 546` |
| `fights`, `awake`, `fled` | `verbs._attack`, `fuse` | `settle.py:27, 47` |

**And for the morning** (the night's record): who missed a meal, ate short, slept where, fell to the cold. Read at 11 more places as the body's state
(`day.py:670` on, `life.py:415, 443, 481, 495, 554`, `evening.py:196`), and by the meal line (`night.meal_lines`).

**Out, 47 reads of hidden fields in 14 files:**

| Question really being asked | Where | Lines |
|---|---|---|
| how much can they do | `state.base_units`, `yield_mult`; `labour.tired_units`; `life.late_pregnancy`; `settle._strength` | 8 |
| how much food do they need | `life.ration_factor`, `labour.work_need`, then `needs.food` | 1, and the day's notes |
| what do others see | `signs.py:462-468, 564, 573, 574, 1059`; `life.showing` | 11 |
| what do they feel | `view.py:99`, and by other routes the places below | 2 |
| how is the child (told exactly, to its household) | `prompt.py:460, 462` through `here.body` | 5 |
| does something in them turn | `night.py:193-222` (hunger), `life.py:368-452` (pregnancy) | 12 |
| how far have they walked; who is the father | `labour.py:58, 63`; `day.py:694` | 3 |
| does a household's rule apply | `book.py:450`, "starving", true wherever the person is | 1 |
| what draws their eye | `perceive.py:277` | 1 |
| analyses | `exchange.py:162` | 2 |

One is left over: `foraging.py:198`, which reads hunger in order to change it.

What one's own body feels is worded in nine places: `view._self`, `view._now`, `day.night_lines`, `night.meal_lines`, `prompt._family_lines`, `life._childhood`, `roads.py:290`,
`foraging.py:199`, `carrion.py:35`.

**Stage, alive, sex and birth day** are read at about 115 lines. They are public, and are not counted as crossings.

## 4. Every place a person can die

| Cause | Where | Who is told |
|---|---|---|
| hunger | `night.py:226` | event; household and housemates named |
| an infant or child in the night | `life.py:497` | the same |
| sudden illness, old age | `life.py:536` | the same |
| killed by a person | `settle.py:145` | event at the place |
| scripted | `day.py:444` | event at the place |
| a newborn too weak | `life.py:461` | **no event**; the mother's and father's night line |
| childbirth | `life.py:464` | **no event** |
| hunting | `hunting.py:244` | **no event**; the party's own lines |
| a beast at its kill | `carrion.py:32` | **no event**; a line to the one who died |
| poison | `foraging.py:201` | **no event**; a line to the one who died |
| cold on a pass | `roads.py:292` | **no event** |

All go through one primitive (`world.p_die`), which moves goods and the household on. The 11 callers each decide the odds, and the telling. Where there is no event the
body still lies somewhere and can be found.

## 5. The mind

**In, from other people:**

| Way | Where | Passes | Kind |
|---|---|---|---|
| said aloud, told, explained | `day.talk` (`day.py:332, 351, 368`) | the words | write to the listener's record, **and** straight into the listener's prompt by a second path (`box`) |
| said at the hearth, told at night | `evening.py:123, 135` | the words, worded differently on each path | both again |
| said at a meeting | `day.py:629`; offers witnessed `evening.py:226` | the words | write, and prompt |
| said on the road | `agreements.meeting_talk` to `prompt.meeting_wave_prompt` | the words | **prompt only**; on arrival only "you met X" is kept |
| what words teach | `day._mentions` (`day.py:401-429`) | a place, a way, a craft's name | write; the engine reading speech |
| a sentence passed on to a child | `life.care_gifts` to `memory.seed_line` | the words | write |
| writing on a building | `buildings.read` (`features/building/buildings.py:510`), at night and after the day | the lines, and changes to the house | write, by its own route |
| a lesson | `settle._teach_day`, `_teach_days`, `learning.taught` | skill; a sentence each | write |

**In, from the world:**

| Way | Where | Kind |
|---|---|---|
| noticed at dawn and evening | `perceive.dawn`, `evening`: from 96 places that announce an event and the sign rows | the one noticing rule |
| told because it concerns one | 43 of those 96 name who is concerned (`life.death_told` for deaths) | through the same rule, in full if it happened to one |
| kin's death | `perceive.py:586-590` | write, for everyone at the place, **noticed or not** |
| what the place is now like | `perceive._update_known` | write, without noticing |
| things, beasts, ways, landmarks, finds, bare ground, a kind of game, names | `things.py:462, 479`, `herds.py:535`, `layout.py:129`, `roads.py:129, 537, 641`, `verbs.py:622, 825, 827, 1348`, `foraging.py:187`, `hunting.py:478`, `wild/methods.py:273, 287`, `tags.py:49` | write, by the feature |
| seen doing a theft | `settle.py:287` | write, filed as "heard" |
| one's house on leaving | `night.py:374` | write, on the person's record |
| what one's acts came to | about 70 places append a sentence to a list, besides what each act returns (40 acts; about 145 lines that return a sentence) | not the mind: a list beside it, copied in by `perceive.close_day` |
| the night | `day.night_lines` | the same |

**Beginning and growing:** seeded (`perceive.seed`, `seed_knowledge`); at birth given its mother's places and its kin (`world.py:276, 291, 292`); what it was present for
(`life._childhood`); at coming of age, memories and its household's crafts (`life.come_of_age`).

**By the person's own choice:** notes and pins (`perceive.apply_notes`), the memory rewritten, lines kept and dropped (`memory.py`), tomorrow's plan (`day.py:561`).

**Put straight in a prompt, never in the mind** (read from the world while the message is written):

| Fact | Written by | Rule today |
|---|---|---|
| the store, its food and fuel, fire, door, beds, what hangs or lies there | `prompt._house_lines`, `house_known`, `view._changes` | only while at that place; away, as last seen |
| the household's children: fed or starving, who minded them, what they keep | `prompt._family_lines` | only while together |
| who is here, who came and went | `view._present`, `_changes` | everyone at the place, exactly |
| the ground, its crops and holders, buildings, roads | `prompt._place_lines`, `view._here` | as it is now, not as seen |
| the weather and day | `view._now` | |
| one's units, load, hunger, wound, meal, age | `view._now`, `_self`, `night.meal_lines` | |
| partner, heir, a head's death, the household's rules, what its book did | `prompt._family_lines`, `here.book_*` | |
| offers, agreements | `view.turn`, `agreements.lines` | |
| acts possible here | `iface.lines` | |

Away from home the rule that one knows only what one last saw holds already (`home_seen`). So these are mostly fair things to know. What is missing is a list of them.

**Out:**

| Way | Where | Who decides |
|---|---|---|
| a reply: acts, speech, offers, attention, rules, notes | `day.decide`: a model, a bot or a person | the person, now |
| a plan made last night | `day.py:863` | the person, earlier |
| one's own rules and fallback | `book.spare_units` | the person, earlier |
| the household's rules: chores, shares, who eats first, what is held back | `book.spare_units`, `meal_order`, `meal`, `held` | its head, earlier |
| the children's daily work | `life.children_orders` | its head, earlier |
| what to do on trouble or at a meeting, set on leaving | `roads.py:221` | the traveller, earlier; else a default |
| an open gate shut by whoever of the household notices it | `perceive._shut_gate` | **nobody** |

**Asked by something other than the person:**

| Asks | Where |
|---|---|
| has one crossed here before (halves the danger) | `roads.experience`, `knows` |
| does one know this way or place | `layout.way_known`, `state.knows_place`, from `here.roads` |
| how practised is one's eye (finds made) | `things.eye_level` |
| does one know this beast | `wild/methods.py:240`, `parties.py:63` |
| has anyone of the house seen it ("the run", "frost") | `book.seen`: searches the words of their lines |

**Where it is kept:** 27 keys of `s["mind"]` are in use. Eight are declared in `minds.KEYS`. Features also keep `familiar`, `read`, `read_changes` and `land` there undeclared. Four more
(`evening_shown`, `saw_day`, `view`, `view_next`) only track what has been shown already. Seven fields that are the mind's sit on the person's
record: notes, the pinned note, interests, concerns, relations, the home as last seen, tomorrow's plan.

## 6. Skill

Asked well in most places: `knowledge.skill`, `level`, `tried`, `practised`. Read or written directly on 31 lines in 18 files. The ones that matter:

- **Written outside:** `life.py:211` (coming of age), `settle.py:230` (the hunt taught), `wild/methods.py:350` and `layer.py:132` (at the start).
- **Physics reading the record:** `wild/parties.py:62`, `setgear.py:156`, `riverside.py:336`, `placed.py:63`, `things.py:421`, `labour.py:85`.
- **The interface reading it to choose words:** `iface.py` (4), `shapes.py` (2), `here.py:610`.

Skill decides whether a wild plant poisons one (`foraging.py:195`), so it does touch the body.

## 7. Sentences the engine reads back

| Decides | By |
|---|---|
| whether an act failed, so whether its units are spent | the line starts "Refused" (`day.py:973, 976`, `evening.py:156`, `book.py:1300`) |
| units spent on speaking, private messages left | counting lines that start "You said (" or "You told " (`day.py:320, 345, 894, 936`, `evening.py:131`) |
| an offer's id | the text after "You offered " (`day.py:384, 638`, `agreements.py:464`) |
| what goes in the lasting list (weak models) | words such as "died", "gave" (`perceive.py:713`) |
| whether a household's rule on a sign holds | words in its members' lines (`book.py:1108`) |
| the morning's line on rest | the line starts "You rested " (`core.py:133`) |

## 8. Not done

- No real model's run was measured for the shares in section 1, only bots'. With bots made to talk, heard text rises to 27% (my own invented chatter) and what is noticed stays at 4%.
- The 73 places reading the world round the gateway were counted again (73) but not sorted.
- Poison, a beast's kill and the cold on a pass were read in the code, not forced in a run.

*Current as of 2 Jan 2027 (115e6968d).*
