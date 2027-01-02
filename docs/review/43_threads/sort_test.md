# Can a model put past work on its thread? The 50-item test (WR-10, 2 Jan)

**Result: no, not well enough. Both parts of the bar are missed, in both readings.** Nothing was placed, and nothing was retuned. (Read by hand afterwards, its firm answers hold up: last section.)

| The bar, set before the result | Needed | Reading 1 | Reading 2 |
|---|---|---|---|
| Of what it called sure or likely, wrong | at most 1 in 10 | 10 of 32 | 9 of 32 |
| Of 10 whose thread was taken off the list, given no thread | at least 7 | 5 | 5 |

## The numbers

| | Commits (25) | Decisions and notes (15) | Thread taken off (10) |
|---|---|---|---|
| Reading 1 | 16 right, 6 wrong, 3 don't know | 10 right, 5 wrong | 2 said none, 3 don't know, 5 wrong |
| Reading 2 | 16 right, 8 wrong, 1 don't know | 10 right, 5 wrong | 4 said none, 1 don't know, 5 wrong |
| The files rule alone | 3 right, 22 no answer | no answer (they touch no files) | no answer |
| Plain word match | 6 right, 19 wrong | 9 right, 5 wrong, 1 no answer | 10 wrong (it always answers) |

| How sure it said it was | Reading 1 | Reading 2 |
|---|---|---|
| sure | 10 right, 4 wrong | 8 right, 5 wrong |
| likely | 12 right, 6 wrong | 15 right, 4 wrong |
| a guess | 6 right, 6 wrong, 6 don't know | 7 right, 9 wrong, 2 don't know |

- **"Sure" is no safer than "likely"**, so its own confidence cannot be used to pick the good answers.
- **Two readings agreeing does not help either.** 31 pieces got the same thread in both, sure or likely each time: 9 are wrong. It makes the same mistakes again.
- 12 of the 50 answers changed between the readings (2 of the 15 loose), mostly guesses.
- The files rule is never wrong here and almost never answers. Every quote the model gave was found in its text.

## What the wrong ones are

The 10 pieces wrong in either reading while it was sure or likely. The last column is the build chat's reading, made after the result.

| Piece | It said | Our label | |
|---|---|---|---|
| D2-284, a smokehouse's capacity | the design wave's part on keeping (W-80) | fishing and hunting together (W-73), taken off | a child of the right one |
| 27f0843c, Zach's go for the batch fix | gates checked and recipes shown (W-75) | the crafts design evaluated (W-74), taken off | a child |
| D2-343, teaching settled before evening | the after-runs list (W-104) | live run 1 (W-101), taken off | a child |
| 2908e1fd, Zach's go for stage 5 | stage 5 (W-106) | the wave's design (W-85) | a sibling; either could be right |
| 178c018e, Fallowmere's weir section | building Fallowmere (W-203) | the runs on Fallowmere (W-204) | a sibling; either could be right |
| df48a819, twelve calibration worlds | the twelve calibration worlds (W-54) | floodplains (W-53) | **our label is wrong**: its subject names both, and code took the first |
| D2-242, living off runs or hunting alone | nutrition worlds (W-69) | the runs world (W-59) | **our label looks wrong** |
| D2-243, verbs reshaped before the engine | how many verbs there are (W-70) | feature packages (W-43) | either could be right |
| D2-247, a most and not a least for a batch | gates and recipes (W-75) | nutrition worlds (W-69) | unrelated |
| a61d5ad0, household skills answered | the wave's part on people (W-78; reading 1) | how many verbs there are (W-70) | unrelated |

So the misses are mostly to a neighbour, and a few labels are ours to put right. That does not rescue the result: taking out the two labels that look wrong, reading 1 is still wrong 8 times in 30, and the second
part of the bar is missed whatever one thinks of the labels. It does say why the task is hard: threads were often split from one another in the same week, and a piece may fairly belong to two.

## The fifteen loose ones, unscored

13 and 13 of 15 were given no thread, and one "don't know" in reading 1. Both readings put one on a thread: the boar's range (71a775b6), on build brief 4c (W-36), which its own words name. Reading 2 also put D2-177 on the
generator's spec (W-9), as a guess. Most are from 23 and 24 October, before there were threads. **So even a model that passed would place few of the loose ones:** about 1 in 15 here, too few to put a number on.

## Cost

212,000 tokens for the two readings (107,000 and 105,000), for 65 pieces each. At that size the 900 commits and 500 notes are about 22 readings, **2.3 million tokens**. Larger readings would cost less for each piece, and
were not tried.

## What could still give an answer away

- File names that say what the work was (`river_signs.md`, `calibration_worlds.md`), and words such as "brief 4c" or "stage 5". The loose ones have these less often.
- The dates: a thread's days are worked out without the 65 pieces, but most threads lived only a few days.
- Known pieces are easier than loose ones: they were made when there were threads to name. The true rate on the loose ones is likely worse.

## Limits

One model, one wording, one draw; 50 pieces. 14 of the 15 decisions and notes are from 10 to 20 November, nine of them from one day.

Script, key, both readings and the full score: `sort_test.py`, `sort_test/`. The key was on `main` (91caeec89) before a model read.

## Read by hand, 2 Jan (critic): the firm answers hold up, and the scoring does not

Zach, 2 Jan: "go and actually read what they decided, and their justification, and see if you agree, rather than relying on our labels" (spelling corrected). All 65 pieces, both readings and the model's reasons were read. The scores
above stand as the result against the bar; this says what they measured.

**Firm answers (sure or likely), 32 in each reading: none clearly wrong.** The 22 and 23 that match our label are right. Of the 10 pieces that do not match:

| Piece | The model's thread | Our label | The critic's reading |
|---|---|---|---|
| D2-284, a smokehouse's capacity | W-80, whose title names the smokehouse | W-73, the whole effort | the model's: narrower |
| 27f0843c, go for the batch fix, gate check and recipes | W-75, which this commit opens | W-74 | the model's |
| 2908e1fd, go for stage 5, then live run 2 | W-106, stage 5 and then live run 2 | W-85 | the model's |
| D2-247, a most and not a least for a batch | W-75, whose title cites D2-247 | W-69 | the model's; "unrelated" above is mistaken |
| D2-242, living off runs or hunting alone | W-69, that question | W-59 | the model's |
| df48a819, twelve calibration worlds | W-54, those worlds | W-53 | the model's |
| D2-243, verbs and archetypes reshaped first | W-70, which had that name until 27 Dec | W-43 | the model's |
| D2-343, teaching before the evening | W-104, whose title cites D2-343 | W-101 | the model's |
| 178c018e, Fallowmere's one weir section | W-203, building Fallowmere | W-204, its runs | either |
| a61d5ad0, household skills answered (reading 1) | W-78, whose title names household skills | W-70 | either |

**Guesses are weak,** and the task says a guess is not filed: 2755da58 and 6480287f are wrong, D2-248 fits neither the guess nor our label well, L-9 is better on the model's W-87.

**"None" on the loose ones rests on dates.** Eleven of the fifteen are from October, before the first listed thread, and nearly every reason given is that date, as the task told it to weigh. So they say that October work was
done for no listed thread, not that no thread would want it, and say nothing much about later loose work: only four of the fifteen are from 2 Nov on.

Limits: one reader, not blind (our labels and the scores were seen first), and a model judging a model.

Loose now, by date: before 2 Nov, 639 commits and runs and 240 notes; 2 to 9 Nov, 340 and 93; from 10 Nov, where the test's known pieces come from, 242 and 48.
