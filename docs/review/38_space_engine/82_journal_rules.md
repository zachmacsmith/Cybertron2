# 82. The world list and the first journal rules: what they found

**By:** 37.4, 1 Jan 2027. **Thread:** W4-5. **Decision:** D4-128 (these two steps, then stop and judge). **Code:** branch
`claude/journal-rules` (`checks/`), not merged.

## Result

Ten rules were run over eleven stored runs: the sweep's five (Wealdmarch 10 to 14) and six it never read (wealdmarch_4, m5_opus56_s2312,
m1b_sonnet55, narrowdale_9, twinmere_3, water_runs_models_r1).

- **Re-found: 7 of the 9 registered bugs the proposal said rows would catch** (BC-6, 9, 10, 12, 14, 17, 23), and BC-20 from text. The
  other two have no rule: BC-13 (found dead at home) needs where a body lies, BC-15 (moving costs a unit) needs what an act cost.
- **New: three faults**, all of one kind, something asked for and dropped with nothing said (D4-126):
  - an act planned after the day's units are used up vanishes (B4-1; read in the code, still on `main`);
  - a guest who finds no bed is not told why (B4-2; read in the code);
  - company named for work or a walk is ignored (B4-3; seen only, code not read).
- **False alarms: one left** (a weir refused under another name). **Two not explained** (choosing a partner, run 10 day 57 and the water
  run day 23).

**The fair half is smaller than it looks.** I wrote the rules knowing the bugs, so re-finding them proves little. The new faults came from
general rules, but they are small, and no unread run held a serious fault of a new kind.

## Counts

| Rule | Break | Sweep's 5 runs | 6 unread runs | Bug |
|---|---|---|---|---|
| bed asked | at their own home | 506 | 170 | BC-6 |
| bed asked | in another's house | 113 | 43 | B4-2 |
| company asked | hunting, stalking, drives | 329 | 70 | BC-9 |
| company asked | trying for a child | 9 | 6 | B4-1 |
| company asked | work, walks, gathering | 1 | 3 | B4-3 |
| company asked | partner; weir | 2 | 1 | two unexplained, one false alarm |
| dead | acts after death; dies again | 2; 2 | 2; 2 | BC-14 |
| death told | no event | 30 | 14 | BC-12 |
| load | over the limit | 22 | 4 | BC-23 |
| others' rules | another household's breach (messages) | 594 | 66 | BC-10 |
| held twice | a rule twice in a book | 33 | 19 | BC-17 |
| inner names | a building's id (messages) | 2741 | 1349 | BC-20 |
| goods; one place | | none | none | |

"Trying for a child" counts only what the rule caught. Counted directly, 32 such acts vanished in the eleven runs, against 34 reported as
not done. The sightings are in the register for the runs whose engine version it knows. Three unread runs (narrowdale_9, twinmere_3,
water_runs_models_r1) match no listed version, so theirs are only here.

## My own mistakes on the way, and what they cost

Each first looked like a fault in the engine, or hid one:

- **Reading whole messages.** "Barred" in a diary counted as a reason, which hid most of BC-6. Rules now read only what the engine reports
  of the person's own day.
- **Resumed steps.** A step stopped and resumed reuses answers asked in the attempt rolled back. Dropping them lost a whole evening
  (run 10 day 54, run 13 day 5) and made about 20 false alarms.
- **Worn-out tools** stayed in the ledger and made 14 false overloads; an ox led on the road made others.

So a rule's first results are not to be trusted until a handful are read by hand.

## The worlds

`checks/worlds.yaml` gives all 55 world files a job: 11 recipes, 10 trials, 9 reference, 2 benchmark, 23 experiment. The jobs are my draft,
for Zach to look over; nothing was removed. "Recipe" is a job the proposal did not have: 11 files are input for the generator, with nobody
in them.

- **Bots never do 36 of the acts** in two days on any of the 44 playable worlds. Models do at least 21 of those in the eleven runs: giving,
  taking, accepting offers, building, hosting, tending traps. So the checks played by bots cannot see a change to most of social life.
  (Two days is short; an act that changes nothing in the state is not counted either.)
- **The worlds most runs are played on are not on `main`:** Wealdmarch (15 published runs), Narrowdale, Twinmere and Fairwater have no file
  here, only the copy inside each run.

## What is not done

- CI does not run for a change to `checks/` alone: its path filter does not name the folder. That is a change to the checks, so it goes by
  itself if this is taken on.
- Nothing runs the rules by itself yet.

## To judge (D4-128)

The bar was true faults outside the register, or most of its nine found again, with few false alarms. Both are met, with the caution above.
My view: keep the rules and run them on every published run, which costs seconds. Do not build the rest of the proposal's structure yet. The
larger gap this showed is the bots: scripted trials of the social acts would catch more than more rules would.
