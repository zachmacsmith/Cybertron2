---
id: docs/review/38_space_engine/81_bug_sweep/findings/opus_runs.md
kind: note
updated: "2026-12-27"
---
# Opus-headed runs: what the heads were confused by, and why

*note · `docs/review/38_space_engine/81_bug_sweep/findings/opus_runs.md`*


Runs 10 (`ash-heads-opus55_reed-heads-opus56`) and 12 (`ash-heads-opus56_reed-heads-opus55`). Where a count says "all five runs" it was made over 10 to 14.
Days are the days **shown to people** (key `dN` is shown day N+1). Code paths are under `/home/user/eng/wm/cybertron2/`.
Cause classes: (1) interface, (2) world state or rules, (3) honest in-world false information, (4) model.
Ordered by how much each costs a run. Items 1 to 6 are traced to code; 7 and 8 are less firm.

## 1. Party hunts never form; every hunting drive is refused (all five runs)

**Noticed.** Run 10, Baldwin (Opus), shown days 18 and 19: Baldwin plans `hunting drive`; Odo, Ida and Isolde each plan `hunt the wild ... "with": "Baldwin"`. Baldwin is refused "a hunting drive needs others with you". The others hunt the same wood separately and find nothing. At shown day 21 (`d20.memory.Baldwin.1`) Baldwin writes: "My drives (days 18-19) were refused ... even though the others said they had joined." Baldwin was right.

**Checked.**
- `d17.decide`/`d17.talk.0` replies: the leader and three followers all planned correctly, at the same village.
- Events: the followers' hunts are separate "hunting in the wild" events; Baldwin only gathers firewood.
- `engine/run.py:1062-1070` builds `plans` from the **raw** reply actions and calls `HP.resolve(w, plans)`.
- `engine/parties.py:20-30` `hunting(a)` returns a method only if `a["do"] == "gather"`. People write `{"do": "hunt the wild"}` (the form the prompt teaches), and `shapes.normalize` turns that into `gather` only later, act by act (`verbs.py:555`). So `resolve` sees no hunting acts.
- `run.py:95-105` (`lighten_acts`) records the same trap for travel ("read the raw word", [[W-111 Priority thread a|W-111]]) and was fixed there.
- Ruled out: followers elsewhere, `alone`/`only` set, wrong leader name.

**Landed.** (2) rules bug, high confidence. In all five runs not one "You set out ... with" line exists. Decision replies with `with` on a hunting act: run 10 125, run 11 51, run 12 211, run 13 63, run 14 22. Drive-refusal mentions: 15, 4, 28, 8, 7. The `with` is silently ignored for ordinary hunts, so nobody is told they hunted alone. Party hunting and drives (boar, big game) are effectively absent from these runs. A few replies wrote `gather` + `what`; I did not check whether any of those carried a `with`.

## 2. `"snares"` named alone sets or empties a line, it does not make snares (all five runs)

**Noticed.** Run 10, shown day 28. Godfrey asks Ellen to "make 12 new snares from the cord". Ellen writes `{"do": "snares", "qty": 12}` (`d27.talk.0.Ellen.1`). Ellen holds no snares. The engine instead tends **Godfrey's** line at Cow Close (T179): 2 hares (2.5 kg) go into Ellen's hands. No snares are made. Godfrey's own tend that day finds "nothing in them", and in the evening Godfrey writes: "One thing puzzles me: two hares hung in T179 this morning, but it was empty when I tended it."

**Checked.**
- The system prompt lists two things called `snares`: under `make`, "- snares: making snares", and under `set`, "- snares {qty}: set a line of nooses". Both forms are `{"do": craft}`.
- `engine/shapes.py` (end of `normalize`): a set technique named alone becomes `gather`/set. It becomes `make` only for traps with `at` a building.
- `engine/placed.py:387-402` `named_alone`: if a line of one's own or one's household's stands there, tend it and take the catch; else lay from hands; else refuse.
- Changes: `transfer set:10286 -> hands:Ellen meat 2.5` at key day 27; the set was Godfrey's.
- Godfrey learnt the truth only because Ellen said so at the hearth.

**Landed.** (1) interface: one word, two crafts. High confidence. Very widespread: hundreds of bare `snares` actions per run, from heads too. Heads often write `twist cord`, `snares`, `snares at X` meaning make then set (run 10 `d10.decide.Baldwin.1`, `d7.decide.Martin.1`; run 12 `d4.decide.Baldwin.1`). The first `snares` is read as setting; the make is lost, and the second is then refused "no snares in hand" or the first silently lays or empties another line. Some do write `make snares` (50 to 138 times a run), probably learnt from the refusal "(snares are made: make snares)". I did not get a clean count of lost makes.

## 3. Every head is told of other households' rule breaches, as if their own (runs 10, 13)

**Noticed.** Run 10, shown days 8 to 16. Heads see, under what happened: "Against the household's rule 1: Hugh's own rule takes the grain the household keeps back." (also beans and rye, each line twice or more). Hugh is a Fielding at Ashby. Richard, head of the Reeves at Ashford, writes it into memory on shown days 14 and 17: "A strange note keeps showing ... keep an eye on it." The Reeves' own rule 1 is also "keep at least 60 grain as seed", so it reads as a breach of their rule.

**Checked.** `engine/book.py:1205` `_against` records `{by, rule, words}` with no household. `book.py:1540-1542` shows it `if head or a.get("by") == name`: any head, any household. Repeats come from `held()` (`book.py:1098-1120`) appending on every call, not once per use. The wording says "takes", but it is appended whenever Hugh's own rule overrides the floor, whether or not Hugh ate any. In run 10, 18 people read it (heads and Hugh); the line appears in 204 distinct message texts (24 in run 13; 0 in 11, 12, 14).

**Landed.** (2)/(1): a plain leak across households, high confidence. It tells Reedfolk heads about an Ashfolk store too.

## 4. A failed "move to store" says work puts goods straight into the store (false)

**Noticed.** Run 10, Isolde (Opus), shown day 56. Isolde's plan: hunt, move meat to store, hunt, move meat to store. The first hunt and move work (3.75 kg). The second hunt yields nothing. The second move is refused: "there is no meat in your hands; Hunter House's store holds 3.7 (work done for your household puts what it gives straight into its store)". The 3.7 is what Isolde had just put there. Isolde writes to memory: "Kills go STRAIGHT INTO THE STORE when I hunt for the household, so I don't need to move meat after a hunt."

**Checked.** Changes: `create hands:Isolde meat` x3 then `transfer hands -> stock 3.75`. Kills go to hands. `engine/verbs.py:2228-2231` appends the parenthesis to **any** "move to store" with empty hands where some store holds that good. Work goes to the store only with `"for"` (`verbs.py:638`). Of the distinct refusals carrying this note, only 28 of 159 (run 10) and 26 of 171 (run 12) had any `for` in that person's actions that day. It also contradicts the system prompt, "gather ... into your hands".

**What followed.** From shown day 57 Isolde adds `"for": "my household"` to every hunt, which does deliver to the store, so the belief now looks confirmed.

**Landed.** (1), high confidence. A frequent note: about 160 distinct refusals per run.

## 5. "Not done by the rules" omits who; a head drops a sound rule

**Noticed.** Run 10, Henry (Opus, head of the Crofts). Again and again: "Not done by the rules today: whoever has time: gather firewood at South Wood ... (Refused: gather: there is no place called 'South Wood' here)." Henry is at Reedholme, where South Wood is. `d57.evening`: "The firewood rule keeps being refused, so I will set it again in plainer words." `d58.evening`: "Rule 2 keeps being refused ... so I am dropping rule 2." It was dropped.

**Checked.** The rule runs for each member wherever they stand. Members away at Millford (for example Lambert, Christian and Rohese around shown days 56 to 57; John on day 24) have no South Wood "here". `engine/book.py:1536-1539` shows the head every miss of the household and prints `what` and `why` but never `person`. The parallel "gave nothing" lines do name the person (`empty_lines`).

**Landed.** (1), high confidence on the mechanism; that the particular days 57 and 58 came from absent members is inferred from where members were, since the per-person miss record is not in the changes. Heads saw such lines 71 times in run 10 and 68 in run 12; most are of this "no place called X here" kind (also Ashby Copse, Ashford Copse). The stray "here)." punctuation is only the wrapper.

## 6. Resending the plan at talk time adds every standing rule again

**Noticed.** Run 12, shown day 1: Osbert is told "Rule 1: at least 6 hen ..." and "Rule 2: at least 6 hen ..." with the same words. Osbert drops "2" in both evening waves (the second is refused "there is no rule 2"). Run 12 `d38.memory.Bartholomew.1`: "The firewood rule was written twice, so I drop one."

**Checked.** The talk prompt says "give your whole plan for the day again (it replaces the one before)" (`engine/prompt.py:988-990`). Actions are replaced; `rules` are applied at once in both waves and appended with a new number (`book.py:~896` replaces only a matching `n`). Osbert's `decide` and `talk.0` carry the identical rule.

**Landed.** (1), high confidence. Same-day identical rule sets, nearly all from the talk wave: run 10 9, run 11 4, run 12 17, run 13 5 (3 of them evening), run 14 0. Cheap per case; clutters books.

## 7. Byre stalls: nothing says what they do, and Richard tries to drive oxen "into" the byre

**Noticed.** Run 10, Richard (Opus): builds stalls "so the oxen can be penned", and repeatedly tries `drive ... to "the Reeve Byre"`. Refused "there is no place called 'the Reeve Byre' here to drive them to" (5 mentions; Simon 4; Henry 4 for the Croft Byre). Richard works out at `d53.evening` that a building is not a place, then tries to pen them again, and suggests Simon name the byre once more.

**Checked.** The prompt's only words are "stalls: building stalls (2 timber a stall ...)". I found no text in `prompt.py`, `view.py` or `signs.py` about their effect. In code they work by themselves, in winter only, when the herd stands on the building's parcel (`buildings.py:515-525`, `farm.py:1506-1513`, `farm.py:1312-1318`). There is no act of penning. The refusal does not say the building stands on Ashford Green.

**Landed.** (1), fairly confident. Few people, but weeks of a head's planning. Whether stalls were meant to stop straying at all I did not establish.

## 8. Private-message limit: heads overrun it in the evening

"You have sent your 4 private messages for today" is the commonest head refusal (193 distinct in run 10, 161 in run 12). Rebuilding the order of `tell`s, most over-limit ones were sent in the evening waves or the talk wave. The evening prompts (`evening.py:104-112`) say "You may answer (say, tell)" without the remaining count, which the talk prompt does give. The refusal also does not say **to whom** or what was lost (`evening.py:141-142`, `run.py:328-331`), so the sender cannot tell which answer never arrived. Run 10 `d23.memory.Henry.1` and run 12 `d32.memory.Baldwin.1` show heads noticing and having to re-ask. Mixed (1)/(4): the morning states the number.

## Minor, not confusing anyone much

- "Forester House is sound" / "there is no one lying unburied here" (hundreds of mentions): mostly several members acting on one night's damage or one death, so the later ones are refused. The refusal does not say who had done it (run 10 `d6.decide.Baldwin.1`: a gale did damage, Eda mended first). Refused acts seemed to cost no units. Interface, low cost.

## Leads followed and dropped

- Baldwin refused repair of a "cracked" house: a housemate had mended it first; the levels and signs agreed.
- Godfrey's vanished hares: not theft or a catch bug; it is item 2.
- "with child already" refusals: conception is not announced until the child is near; looked deliberate. Not traced further.
- "no place called 'South Wood' here)." punctuation: the wrapper only; the substance is item 5.
- "there is no child called X here" (run 10 346 mentions): mostly Haiku evening care acts; not traced.
- Crop refusals after harvest ("there is no crop in X", "turn it under first"): rules chores running on; the wording is clear.

## Still open

- Whether any other code reads raw `do` words before `normalize`, as item 1 does.
- How many `make snares` intentions were lost to item 2.
- Whether the same single-word clash affects other make/set names (`wicker traps` is only guarded at a building).
