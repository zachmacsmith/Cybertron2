# 83. Twenty rules written blind from the wiki: what they found, and the whole collection

**By:** 37.4, 1 Jan 2027. **Thread:** W4-6. **Code:** branch `claude/blind-rules` (on top of pull request 202), not merged.
**Runs read:** the same eleven as in `82_journal_rules.md`.

## How they were made

Two readers saw only ten wiki pages and the lists of goods, crops and the year, never the code or the bug register. They wrote 59 checks
of what must be true (30 of bodies, goods and land; 29 of what people are told and do). I built the 20 that a run's journal can answer.

## Result

- **Bodies, goods and deaths hold.** Nothing was found by 13 of the 20: age, birth, the count of missed meals, causes of death, fires
  and fuel, herds, heads (one run only), what one is told one carries, what one is told is in the store, one's hunger, who is present,
  refusals for want of goods, and both sides of a trade.
- **The faults are where words pass from one person to another, or from one day to the next.** Six new bugs, and one known bug measured.
- One more new bug came from the mechanic trials, not from a rule.

| Bug | What | Count, 11 runs |
|---|---|---|
| B4-9 | the fourth private message in one reply is dropped; the page allows three to six | 1,258, all runs |
| B4-5 | a person whose model changes loses the memory they wrote | 49, each the day after a switch; 8 runs |
| B4-4 | one member sleeping without a fire puts the whole house on short rations | one certain night, six people |
| B4-6 | a memory over its limit is cut and the writer not told | 759, 10 runs |
| B4-7 | words past 600 letters are cut and nobody told | 203, 9 runs; 178 of them in one |
| B4-8 | goods given on the day one sets off are never mentioned | 121, 9 runs |
| B4-10 | a weir's keepers are refused on day 1 (from the trials) | 2 people in Wealdmarch 13 on day 1 |
| BC-24, known | private answers the asker never sees: the evening, not measured before | 3,205, beside 12,539 in the morning talk |

**B4-5 bears on results already published.** A new head starts without the memory they wrote, and only in runs where heads are played by
another model. Comparisons of heads by model carry it.

## Not explained

- *Corrected 1 Jan, later:* the 17 buildings that fell two or three levels in a night are explained. Serious damage takes one to three levels by design and a fire leaves a house holed; the rule and the
  wiki ("one step") were both wrong. The rule now allows for it.
- Robert (m1b_sonnet55, five nights) told food was shared out evenly with 4 kg of beans left. The grain beside it was kept back by a rule he
  was not told of (as BC-38); the beans are not explained.
- Matthew's open agreement not shown on two days; three private words another person was shown.
- Milk kept to the next morning, 21 in 4 runs: the engine halves spoilage in a byre, the wiki says it lasts the day. Page or engine, one is wrong.

## What my own rules got wrong first

| Rule | First count | After reading by hand | Why |
|---|---|---|---|
| carried told | about 28,700 | 0 | the page rounds down |
| company told | about 9,000 | 0 | the list ends "and 3 others" |
| hungry beside food | 20 | 6, of two people | people on the road or outdoors; reasons in words the rule did not know |

So nearly everything a new rule says at first is about the rule. And the last one was once blind: an early version took "what needs no
fire" for a reason and found nothing, missing a known bug. **"None" is only worth something with the number of cases looked at and proof that the rule
can find the fault.** Each rule now prints the first and has a planted fault for the second.

## The collection

Every rule has a **state**. `trusted`: its hits have been read by hand, and it counts. `trial`: new, its hits are questions. All are in `checks/rules/`.

| Rule | State | Looked at | Breaks now |
|---|---|---|---|
| goods, load, dead, death told, one place, bed asked, company asked, inner names, others' rules, held twice | trusted | not counted yet | see `82_journal_rules.md` |
| age | trusted | 1,838 | 0 |
| birth | trusted | 479 | 0 |
| hunger count | trusted | 47,417 | 0 |
| cause of death | trusted | 740 | 0 |
| fire | trusted | 22,617 | 0 |
| building | trusted | 3,148 | 0 (17 were the rule's own mistake) |
| herds | trusted | 5,246 | 0 |
| head | trial | 270; ten runs cannot be checked | 0 |
| milk | trial | 5,426 | 21 |
| carried told; hunger told | trusted | 42,601 each | 0 |
| store told | trusted | 35,114 | 0 |
| company told | trusted | 58,230 | 0 |
| private word | trusted | 66,756 | 17,208 (B4-7, B4-9, BC-24; 3 unexplained) |
| memory kept | trusted | 13,791 | 808 (B4-5, B4-6) |
| no goods in hand | trusted | 1,436 | 0 |
| hungry beside food | trusted | 1,019 | 6 (B4-4; Robert) |
| gift told | trusted | 3,699 | 129 (B4-8; 8 in the evening not read) |
| store in a monument | trusted | see leads | 24 in two Wealdmarches (B4-11: every weir has a store like a house's) |
| debt told | trial | 1,236 | 2, unexplained |
| trade | trusted | 793 | 0 |

**Written by the readers and not built**, with the reason:
- *Needs what the journal does not keep:* labour spent against labour told; what each act cost; where a body lies; the odds of noticing.
- *The wiki does not say enough to check:* spoilage rates, store room, loads carried, who plays a youth.
- *Worth building next:* knowledge has a path (nobody uses a craft or a fact they were never told); a changed plan is the plan carried
  out; partners agree that they are partners; two people told of one event are told the same.

Both readers also listed where the wiki contradicts itself or leaves a rule unsaid (units of meat, which fuel a hearth burns, who plays a
youth, heir or eldest). Those are for the wiki's owner.

## Running them when a run is published

Tried on paper only: the eleven runs fed in one by one, as if each had just been published, all 30 rules. The order is by name: the runs' files
carry no date.

- 24,323 hits fall into **36 groups** (rule and kind of break).
- The first two runs bring 9 new groups each. The last six bring 4, 2, 0, 1, 0 and 1.
- Reading a run takes about half a minute, calls no model, and needs only the published files.

What to do with the groups is WR-9 (`proposals/bug_leads.md`).
