---
id: docs/review/38_space_engine/81_bug_sweep/findings/physics.md
kind: note
updated: "2026-12-27"
---
# Physics check: goods, people, herds, bodies, births and deaths across the five runs

*note · `docs/review/38_space_engine/81_bug_sweep/findings/physics.md`*


Scripts are in `/home/user/sweep/findings/physics_checks/` (run them from that folder; `common.py` loads the committed rows).
Run numbers below are the folder numbers (10 to 14). "Day" is the day shown (engine day + 1). Code paths are under
`/home/user/eng/wm/cybertron2/engine/`. Findings are in order of importance.

---

## 1. A bear eats a body inside a house, lies up there, and kills the household (run 11)

**What happened.** Run 11 (Sonnet heads), Ashby, days 29 to 34. Roger and Thomasin were killed by a bear "at its kill" on day 29.
Their bodies were found in Hayward House (see 2). That night the bear came to a body **in the house**, ate about a quarter of it
and covered it as its own kill. For the next four days, acting at or near Hayward House met the bear: 27 "At Hayward House, a brown
bear rose from where it lay by its kill" lines in 11 people's evening messages. Agnes, Joyce, Maud, Randal, Olive, Ivy and Annora
were killed by a bear on days 32 to 34.

**Trail.**
- `changes`: `set_thing remains:9039` `eaten` 0.014 then 0.28, then `cached {brown bear, until 33}` at `d29.night`. `remains:` is a
  person's body. Two cattle carcasses had been cached earlier; this cache is the only one after day 31.
- Messages: "the grave of Roger in Hayward House" and "... of Thomasin in Hayward House". Thomas and Maud had part-dug it (0.67) on
  day 30, so it was still open to beasts. Buried on day 37.
- Code: `wild._dead_at` (wild.py:1796) and `things.open_dead` (things.py:227) offer every unburied body at a node, with no check of
  `c["in"]` or the door. The neighbouring "left out" food row does check (wild.py:1639, `_gets_in`). `wild.cache_meet` (wild.py:1712)
  then fires for any taking or work on that parcel. The line takes the building's name because the thing is `in` it.
- Ruled out: a second carcass at Hayward. No other cache was live there, and no `new_thing` carcass lies in the house.

**Where it landed.** Cause in the rules (world state does not make sense). Sure about the body, the cache and the hurt lines. The
seven deaths are tied to this cache by timing and parcel; the dead get no message, so which cache each met is inferred.
Run 11 only (checked all five for the same line naming a building, `indoor_beast.py`). It can happen in any run: a body in a house
plus a bear in reach. Cost: most of a village's adults in this run. Nobody was told a bear was *in* the house; the only sight
line was "the dead beast at Ashby Green dragged and torn open", and they kept to the house for safety.

## 2. Someone killed on their first act of the day is found at home, unwounded

**What happened.** Walter (run 11, day 20) was killed by the bear working at Ashby Field. His body "lies in Fielding House".
Isabel said: "I saw Walter's body in Fielding House this evening, with no wound I can see." Same for Roger and Thomasin
(day 29, "in Hayward House"; Maud: "I saw no wound on Roger, so the cause is unknown"), Maud and Annora.

**Trail.** `verbs.py:897-901`: `cache_meet` runs and returns before the act is added to `today["worked"]` (verbs.py:918).
`things.spot_of` (things.py:20) then falls back to the person's home, and `house_at_death` (things.py:38) reads "no work yet" as
"died at home or abed". So the body is put inside the house.

**Where it landed.** Rules; sure. 6 of the 13 bear or mushroom deaths where a later message shows the body put it indoors
(`bodies.py`); all in run 11. It feeds finding 1, and it hides the danger: households saw a mysterious death at home, not a bear
in the field.

## 3. Bear, childbirth, mushroom and road deaths make no death event

**What happened.** Run 11: 12 bear deaths, 1 mushroom poisoning and 2 "born too weak" have no `death` event; so do starvation
deaths on a road. Across runs: 2, 17, 1, 5 and 3 die rows with no event (runs 10 to 14; `death_events.py`).

**Trail.** Only `night.py:185` (starvation at a node), `life.py:493/533` (age, sickness) and `run.py:443` call `w.event(..., "death")`.
`wild.py:675, 1738`, `life.py:453-456` (childbirth) and `roads.py:294` only apply `die`; `night.py:184` skips the event on a road.
The one place a person's `kin[x]["alive"]` turns False is `perceive.py:655`, which needs a death *event*.

**Where it landed.** Rules/report line; sure from code and rows. Those present hear nothing; they can learn only by coming on the
body. After that they still carry the dead as alive (finding 4). Households in run 11 said they did not know how Roger or
Thomasin died.

## 4. "Your partner: X." in the same message as X's grave

**What happened.** Agnes, run 11, day 23: the message lists "the grave of Walter in Fielding House, under a cairn", her own pinned
note says "Walter died autumn day 4", and the You block says "Your partner: Walter." It stays until she dies on day 32.
Avice (run 12) reads "Your partner: Gilbert." from day 68 to the end; Gilbert died on day 67 at Millford while she was elsewhere.

**Trail.** `prompt.py:842-845`: the widowed line shows the dead partner while `kin[late]["alive"]` is true. That flag is set only by
a perceived death event (`perceive.py:655`). Finding or burying the body does not set it.

**Where it landed.** Interface. Messages with a partner's body or grave *and* "Your partner: X": 2, 9, 1, 3, 1 (runs 10 to 14;
`partner_grave.py`). Partner lines naming someone already dead 2+ days are far more common (70, 119, 215, 154, 115 lines, 4 to 7
survivors a run; `stale_kin.py`), but most of those survivors were away and could not know, which is fair inside the world. The
fault is for those who saw the body. **Not a fault in itself:** absent kin are not told (65 of 75 untold "concerned" people in run
10 were elsewhere, `death_told2.py`). The few untold who *were* at the node (10, 32, 3, 25, 3) are unexplained; my guess is the
noticing roll for those who slept under another roof (`perceive.py:442`), not traced.

## 5. The carry limit is checked when travel is chosen, not when one leaves

**What happened.** Thomas (run 13, day 25, Sonnet): set out at nightfall; next morning reads "weight 117.7 of the 10 you can travel
with". Walter (run 10, day 48) left with 234.8 against a limit of 125 (handcart on a track).

**Trail.** `verbs.py:2842` compares load and capacity at the `go` act. `night.departures` (night.py:271-303) applies `depart` with
no check. Goods gathered, taken or given after the act ride along. Ralph (run 12, day 23) was made to set goods down, then got 4
grain in an evening trade and said he was "still 1.3 over"; he left anyway. Thomas got 2 firewood from Maud after his `go`.

**Where it landed.** Rules; sure. Departures over the limit (`depart_load.py`, my own recomputation from the change rows):
21/204, 3/84, 15/160, 6/105, 2/67 (runs 10 to 14), 7 of them over twice the limit; all models. In 29 of the 47 another person
gave them goods that day. Cost: the transport limit does not bind, and people are told a limit they then visibly exceed.
(The departure counts are depart rows of adults, children excluded.)

## 6. Dead people keep doing their standing rules, and can die twice

**What happened.** Agnes (run 11, day 32) and Joan (run 13, day 97) each have **two** `die` rows, back to back, verb `gather`.

**Trail.** `book.spare_units` picks `live` once; `book._run` (book.py:1424-1470) loops while `w.at(n)` is set and units remain, and
never checks `alive`. `p_die` does not clear `at`. So after the bear kills the person on a fallback gather, the next one runs, and
kills them again. `p_die` then makes a second remains container marked as a body and runs `LF.on_death` again. The plan loop does
check (`run.py:1084`).

**Where it landed.** Rules; sure. Only these two cases show in the rows (`dead.py`): nothing else was done by a dead person. No
message showed two bodies of Agnes in one view, so whether the second body is ever seen is open.

## Small ones, seen in passing

- "Richolda, a infant, died in the night" (`life.py:493`, article not chosen by the word).
- When the last cow of a herd dies, `in_milk` stays above zero with only a bull left (all five runs, `herds_check.py`; herds.py:275-292
  and the hunger death do not lower it). No visible effect found (it is under 1).
- Babies get names like "Godiva's child 42" once the name lists run out (`world.p_born`, world.py:1001-1004); mostly in run 11.

## What held up

- **Goods are conserved exactly.** Replaying every create, destroy, transfer, lay, unlay, rot, wear and death from the starting
  state leaves no container short at any step end, in any run (`goods.py`), once the 6 seeded hens a house are counted.
- **Herd numbers** always equal cows + oxen + bulls + young, never negative (`herds_check.py`).
- **Births:** mothers female, fathers male, no child of a dead mother; the two "dead father" cases are a death the same or previous
  day.
- **The dead** do not eat, carry, receive goods or act, apart from finding 6.

## Leads followed and dropped

- 100+ "transfer of more than was there" per run in the first ledger: journal order only. An overflow move made by a hook is written
  **before** the change that caused it, so judge balances at step end, not row by row (a trap for anyone replaying).
- Hen shortfalls: the replay had not seeded them (`wild.py:125-131`).
- `fishing rod`/`hand line` below zero in the first ledger: the same replay errors.
- Aborted attempts' rows (22 to 66 per run): filtered by `steps.status`; no state leak seen.
- Cord made with no resource drawn, 0.01 to 0.05 a time: the craft is defined so (`data.py:540`).
- People in two places: the engine refuses it (`PlaceError` in `World.apply`); I did not re-check positions independently.
- Every herd shrinking to 0 to 3 beasts from 24, mostly by hunger: real and large, but husbandry rather than a physics violation;
  left for whoever has the economy.
- `p_die` moves hands goods without their wear records or gear pieces (`world.py:935-949`), so worn or broken gear may come back
  new from a body. Code reading only; not checked in the rows.

## Not covered

Crops (order of sowing and harvest, yields), fires and cooking, building space and storage capacity, and whether heirs and claims
pass correctly.

## About the scripts in `physics_checks/`

`ledger.py`, `ledger2.py`, `ledger.txt` and `people.py` are the earlier reader's and are left as they were. Do not rely on the
ledger ones: they judge balances row by row and do not seed the hens, so their shortfalls are false. `goods.py` replaces them.
