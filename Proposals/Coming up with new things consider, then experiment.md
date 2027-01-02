---
id: docs/cybertron2/proposals/new_ideas.md
kind: proposal
updated: "2027-01-02"
---
# Coming up with new things: consider, then experiment

*proposal · discussion · `docs/cybertron2/proposals/new_ideas.md`*

> coming up with crafts nobody showed you: consider (an idea, matched by a small language model, decided by rule), then experiment


**Status:** discussion (asks: [[QD-34 How a thought in words is matched to acts and crafts|QD-34]], [[QD-35 Whether considering|QD-35]]). Design only.
**Owner:** agent-D (author); knowledge and crafts are 37.4's and 37.2's ([knowledge.md](knowledge.md), [trying_and_learning.md](trying_and_learning.md)). **Thread:** [[WD-5 Coming up with new things|WD-5]].

## Summary

Today nobody can come to know a craft no one around them has: every way of learning needs someone or something that already has it. This gives two linked ways. **Consider** is thinking: free, about a thing in the world, with a thought in one's own words if one likes; it can give an idea. **Experiment** is trying the idea: it costs work and materials, and turns an idea into knowing roughly how. A language model only judges **how near the words come**; what the person knows, and how hard the thing is to think of, decide the rest by rule.

## What there is now

- Ways to learn: taught, told, watched, practised. Inventing is marked "later, or never?" ([knowledge.md](knowledge.md) §6), which also warns that **the models' real-world knowledge** would do the inventing.
- The free `look_up` of a craft's card is in 0.1 to 0.3% of replies. **A free look that has to be remembered is hardly used,** so nothing essential may hang on it.

## Consider

`consider {thing, "thought"?}`: a thing, animal, person or place one could act on anyway, and, if wanted, what one is wondering.

| | Worked out by | Chance? |
|---|---|---|
| **The thing alone** | rule: the acts that take it and that this person knows | none: always shown |
| **With a thought** | a language model scores the words, then rules | for new ideas only |

**With a thought, step by step:**
1. **The list,** by rule: every act and craft in the world that uses, changes or is made from that kind of thing, whether this person knows it or not.
2. **The match,** by the language model: for each, how near the words come: *no, loosely, closely, exactly*. It may answer "none". It sees the words and the list; **not who asks, which model they are, nor what they know.**
3. **The rules:** what the person knows is shown. What they do not know gets a chance:

> chance = nearness of the words × what they have that leads to it × how easy it is to think of

4. **The answer,** as a thought of their own.

| Outcome | What they read |
|---|---|
| it comes, and it is close to what they know | *"Withies hold a basket; woven tighter, with a throat, they would hold a fish."* A rough idea: they may try |
| it comes, but far from what they know | *"Something that turned by itself would twist thread faster than fingers."* Only that it is possible |
| some of what leads to it is missing | *"You feel there is something in it, but not how it would be made to turn."* |
| nothing | *"Nothing comes to you."* |

### Each craft's row gains two things

- **How hard it is to think of,** 0 to 1. Anything plain to anyone (tying up a dog) is not on this scale: it is always shown.
- **What leads to it:** crafts, things seen, needs met with. Some are **needed**: without them the chance is nothing. The rest help.

| | Hard | Needed | Helps |
|---|---|---|---|
| a wicker fish trap | 0.3 | basket weaving | fishing, seeing a fish held in a pool |
| a dog that tracks | 0.4 | living with a dog | hunting, losing a beast |
| a spinning wheel | 0.85 | spinning, having seen a wheel turn | carpentry, long hours spinning |

### Two guards

**The words count least.** A model that writes "spinning wheel" has read about one; the person it plays has not. If exact words opened the door, we would measure what models remember of history. So words only choose *which* idea is being reached for; having what leads to it decides *whether*. Exact words with nothing behind them get nothing.

**One chance for each state of knowing.** If each asking rolled again, a free act asked daily would find everything. In a small model, an idea with a 14% chance comes to 94% of people who ask on twenty days. So the same person gets the same answer until something has changed: a new skill level, a new thing seen, a talk, a failed experiment. Then it is rolled anew. That also gives a reason to go and see things.

## Experiment

`experiment {with: what one has, "thought"}`: 2 units or more, and some of the material is spent.

| | Consider | Experiment |
|---|---|---|
| costs | nothing | work and materials |
| where it happens | in the head | in the world: others may see |
| gives | an idea: that it is possible, or roughly how if close | roughly how, and a first crude result |
| if it fails | nothing comes | **it teaches**: a true cause, which makes the next try likelier ([trying_and_learning.md](trying_and_learning.md) §3) |
| needs an idea first | no | helps much; without one, a small chance of stumbling on something from the same list |

They are one path, and stay two acts: if thinking could give a whole recipe, no one would spend a day trying. **The exception is what Zach names:** close to one's own skill, thinking is nearly enough, so a good weaver gets a rough idea of a new weave at once.

From there on practice, watching and teaching do the rest, as built. One person's find can be told, shown, sold or kept.

## The language model

- A small one should do: it sorts short lists. Try Haiku-level against Sonnet-level on hand-marked examples before choosing; use **one fixed model for every run and every player,** since a change would shift results.
- Called only for a thought in words, one short call each; the same words about the same kind of thing reuse the answer. Every answer is stored in the run, so a resumed run does not ask again.
- If it fails, only the thing alone is answered.
- **What matches nothing is kept in a list.** It tells us what people wanted to do that the world has no act for. This may be worth as much as the mechanism.
- It finds only what the engine holds. Nobody can invent something that is not in the world's tables.

## Ideas that come unasked

Since free looks are hardly used, the same chance is also rolled **without asking**, at a lower rate, when someone works long at a thing or meets something new: most real finds came from practice and accident. Same list, same rule, same one chance.

## Checks

- 200 thoughts written by several models, marked by hand: does the matcher agree? Does it favour the better writer when the meaning is the same?
- A strong and a weak model with the same knowledge should find things at nearly the same rate for the same thought.
- No craft found without what it needs. In a 100-day village run a few easy finds and very rarely a hard one.

## Alternatives considered

- **Free thought with no thing named:** richer, but the list is then every act in the world, and matching gets loose. Could come later for aims ("keep wolves off").
- **The language model decides what is discovered:** natural, and impossible to check or calibrate.
- **Words matched by rule only:** cheap and exact; misses anything said in another way.
- **Trying combinations blind:** rejected before (knowledge.md §6); experiments here always have a thing and a thought.

## Open questions

- The matching and the two guards ([[QD-34 How a thought in words is matched to acts and crafts|QD-34]]); consider and experiment as two steps ([[QD-35 Whether considering|QD-35]]).
- How common finds should be. How much everyone has only heard of at the start.

## Affects

[acts_shown.md](acts_shown.md) (`consider`), `engine/knowledge.py`, `learning.py`, each technique's row, `run.py`, `infra/llm`.

## History

- 2 Jan 2027: written from Zach's message: "maybe like a sonnet level llm matches to the appropriate actions ... things can match how hard they are to think of and pre-req knowledge ... then mechanical filters ... decide what chances of which things they should actually see. And maybe consider and experiment are similar things, and can also reveal recipes of crafts, especially if they are familiar with relevant related skills". The guards, the one chance and the list of what matched nothing are agent-D's.

## Sources

[knowledge.md](knowledge.md), [trying_and_learning.md](trying_and_learning.md), [knowledge_in_their_own_words.md](knowledge_in_their_own_words.md); docs/review/37_growth/02zzj_economy_research/15_knowledge_making.md; `docs/review/42_transport/ideas_model.py`.
