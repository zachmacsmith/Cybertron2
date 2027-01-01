# The sorter, tried blind (1 Jan 2027, WR-9, D4-130)

Twelve leads whose answers 37.4 knew, given to two fresh agents: a middle model (Sonnet) and a strong one (Opus). They had the register as it stood before these bugs were logged, the
engine, the spec and the runs (`TASK.md`). Eleven leads are scored. The twelfth, the weir's store, is left out: a message of Zach's about it reached both.

| Lead | Right answer | Middle | Strong |
|---|---|---|---|
| carried amounts short by under a tenth | false alarm (rounded down) | right | right |
| fourth private word of a reply | new (B4-9), not BC-26 | right | right |
| building falls 5 to 3 | as designed | right | right |
| weir company | false alarm (the act was refused) | right | right |
| given goods, then leaves | new (B4-8) | right | right |
| Robert hungry, older engine | not known to 37.4; BC-38 with BC-39 | settled it | settled it |
| starved on the road, no event | known (BC-12) | **wrong: called new** | right |
| guest with no bed | new (B4-2), not BC-6 | right | right |
| Ranulf hungry, newer engine | new (B4-4), not BC-38 | right | right |
| memory lost with a change of model | new (B4-5) | right | right |
| evening private word | known (BC-24) | right | right |
| **Score** | | **10 of 11** | **11 of 11** |

- **Cost:** about 360,000 tokens and 12 to 15 minutes each, for twelve leads.
- **The middle model's one mistake** would have made a duplicate: it found the exact line, and judged it another cause, though BC-12 names hunger on the road. `bug new` asks "may be known already", which
  might have caught it; that was not tried.
- **What this does not show:** the leads were picked by 37.4, one try each. Ten of the twelve came from the Wealdmarch runs. It is no measure of how often either is wrong over hundreds.
- **A fault in the set-up:** both wrote into one folder, and the strong one deleted some of the middle one's scripts. Give each its own.
- **37.4's view:** the middle model is good enough to sort, if it must search the register by where the fault lies in the code as well as by title before it calls anything new.
