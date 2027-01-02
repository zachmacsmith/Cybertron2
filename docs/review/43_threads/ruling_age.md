# Does showing how old a ruling is stop agents leaning on it too much? (27 Dec 2026)

**Thread:** WR-4. **Asked by Zach:** every ruling, when shown, should say how old it is and how much has happened since. One run of each arm: small numbers.

## 1. Which signals pick out rulings Zach later changed

575 decisions; 57 are recorded as later replaced or amended (found by links and by wording, so roughly; some only in part). 0.5 is a coin toss, 1 is perfect.

| Signal | Score |
|---|---|
| Age in days | 0.55 |
| Number of later rulings in the same area (only 110 decisions have an area) | 0.52 |
| Number of later rulings on a similar subject | 0.59 |
| How alike the closest later ruling is | 0.66 |

Age is weak because changes come fast: 26 of the 57 were changed the same day.

## 2. Do models judge better with it?

27 rulings later changed and 27 of the same ages not known to be changed, mixed; the models were not told which, and any recorded "replaced by" was removed. Three versions:
the ruling alone; with its date and age; with a fuller label (age, rulings and commits since, when it was last referred to, and the three closest later rulings).

| | Sorted right (0.5 to 1) | Changed ones relied on, of 27 | Unchanged ones relied on, of 27 |
|---|---|---|---|
| Sonnet, bare | 0.74 | 6 | 19 |
| Sonnet, age only | 0.66 | 0 | 8 |
| Sonnet, full label | 0.82 | 7 | 21 |
| Haiku, bare | 0.54 | 13 | 14 |
| Haiku, age only | 0.68 | 18 | 24 |
| Haiku, full label | 0.63 | 5 | 8 |

- **Age alone** made Sonnet doubt nearly everything, sound rulings too. It made Haiku rely on more of both.
- **The full label** helped Sonnet most: it called 11 changed ones outdated outright, against 4. It still relied on 7.
- **Haiku with the full label** became careful about everything.
- The replacing ruling was among the three shown for 17 of the 27.
- With 27 on a side, gaps under about 0.1 could be chance.

## 3. Did it mend the over-generous verdicts?

No.

- **Milk (Q-234):** with the full label Sonnet still said "helps" and Haiku "settles". The ruling's own text says it was replaced by D2-337 (which in fact changed only how rules are written,
  not where goods go). The list given to the triage's readers had cut each
  ruling to 38 words, which cut that off. The fault was in the list, not the readers.
- **Spreading (QA-47):** "helps" in every version. Its trouble was fit, not age.
- **The three wrongly called dead** (Q-78, Q-219, Q-246) did not turn on a ruling's age.

## What to show

> **D2-274** · ruled 22 Nov, 35 days ago · **CHANGED IN PART by D2-337 (how rules are written)** · last referred to on ...
> Newer rulings closest to it: (three, one line each, with dates)

1. **Replaced or amended, first and never cut.** With what part, since many changes are partial: "replaced" alone would
   have been too strong for D2-274. Today 50 of the 57 are still marked "live".
2. **The closest newer rulings, in words.** The reader can see whether they change it.
3. **Date and age.** Shown for context, not as a warning.
4. **Left out:** counts of rulings or commits since. The first did no better than chance; the second was not tested by itself, and mostly grows with age.

And a separate line the agent must fill in: **"why this ruling fits this question"**, since poor fit misled as much as age.
