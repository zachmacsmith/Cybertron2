---
id: docs/cybertron2/proposals/new_ideas.md
kind: proposal
updated: "2027-01-02"
---
# Coming up with new things: consider, then experiment

*proposal · partly accepted: DD-25 to DD-27 · `docs/cybertron2/proposals/new_ideas.md`*

> coming up with crafts nobody showed you: consider (an idea, matched by a small language model, decided by rule), then experiment


**Status:** partly accepted: [[DD-25 Every craft is a list of pieces with its own way of being discovered|DD-25]] (every craft a list of pieces with a way to be found), [[DD-26 An idea gives its purpose and its name, so that people can refer to…|DD-26]] (an idea has a purpose and a name), [[DD-27 A thought in a person's own words is matched by a language model that…|DD-27]] (how a thought is matched). Default taken on two steps ([[QD-35 Whether considering|QD-35]]). Open: [[QD-38 Whether thinking toward something new takes a unit of the day, each…|QD-38]], [[QD-39 Whether experiments are of a few kinds|QD-39]], [[QD-40 Whether in worlds with two peoples each begins with different pieces…|QD-40]].
**Owner:** agent-D (author); knowledge and crafts are 37.4's and 37.2's ([knowledge.md](knowledge.md), [trying_and_learning.md](trying_and_learning.md)). **Thread:** [[WD-5 Learning and discovery|WD-5]].

## Summary

Today nobody can come to know a craft no one around them has: every way of learning needs someone or something that already has it. This gives two linked ways. **Consider** is thinking: free, about a thing in the world, with a thought in one's own words if one likes; it can give an idea. **Experiment** is trying the idea: it costs work and materials, and turns an idea into knowing roughly how. A language model only judges **how near the words come**; what the person knows, and how hard the thing is to think of, decide the rest by rule.

## The whole, in one picture

Zach, 2 Jan: what there is to know; how one first thinks of it; how one then finds out how; and passing it on, which is far cheaper.

**What there is to know**

| | Needs this system? |
|---|---|
| **Ordinary acts** (give, lead, wait, offer, guard: about 40) | no: plain to anyone, full interface always ([acts_shown.md](acts_shown.md)) |
| **Crafts and works** (138, with 23 finer ways of doing them) | yes |
| **How the world works** (beans rest the soil, wolves come in late winter) | no: people see signs and pass it on in their own words |

**From nothing to knowing**

| Step | How | What one then has |
|---|---|---|
| **1. An idea** | comes by itself, by considering, from seeing the thing or the work, by hearing of it | **what it would do for them,** and how near they feel to it. Not how |
| **2. The pieces** | experimenting; watching; looking closely at a finished one; being told | each shows one or more of the craft's pieces |
| **3. Can do it** | once the needed pieces are had | the full interface, poorly done |
| **4. Good at it** | practice, and better with a teacher | as built |

**A craft is a short list of pieces:** what it takes, where or in what it is done, and the trick that makes it work (*"cut in winter", "a throat", "blow on it till it is white"*). This is the list of lessons in [trying_and_learning.md](trying_and_learning.md) §3, used for everything:

- **Experimenting, watching, looking and being told are one thing:** each uncovers pieces of the same list. A finished basket shows what it is made of, not how to start it. Watching shows the steps. A failed try shows the next piece missing. A teacher gives all of them.
- **How many pieces is how hard it is to work out.** None for the plain ones: a pit with a cover over a deer path comes whole with the idea. One or two for a basket. Three or four for smelting.
- **Some pieces can only be had with something else in hand:** the heat that melts ore cannot be learnt without bellows and a hearth. So capital and steps in between come first, and discoveries form chains.

**An idea says what it would do, and has a name** ([[DD-26 An idea gives its purpose and its name, so that people can refer to…|DD-26]]): *"gill net: a net hung in open water, that fish would swim into and stick"*. The name is how one returns to it, to experiment, think or ask others.

## The crafts there are, sorted

51 of the 138 are not known to everyone. From the basics alone, **all 51 can be reached; none waits on itself** (`discovery_reach.py`). The other 87 are given at the start, as a people's common ways, and need an entry only for worlds that begin with less.

| How the idea comes | Crafts | Pieces |
|---|---|---|
| **Plain:** one sees the thing, and it is there (12) | quarrying, a wall, a ditch, a standing stone, a larger room, a hall, milking, stalking, a hunting drive, den work, taking young birds, breaking a dam | 0 to 1 |
| **Near a skill:** comes while working at something like it, or considering it (19) | *from withies:* basket, creel, hurdle, keep box, wicker trap and setting it · *from cord:* sack, dip net, gill net and setting it, set line, fowling net · *from timber:* chest, salting tub, barrel, handcart · *from hides:* harness · *from fields:* choosing seed, terraces | 1 to 2; the barrel 3 |
| **Met by chance:** something happens, and someone notices (8) | charcoal (a fire covered over), cheese (milk kept too long), smelting (a green stone in a hot fire), mining, a hearth, an oven, a cellar, spinning flax | 2 to 4 |
| **At the end of a chain** (12) | anvil and bellows, copper tool, copper hook, coin, brine pan, boiling salt, plough and ploughing, millstones, water wheel, a vault, a weir | 2 to 4, some needing what came before |

Also three finer ways: hiding under brush, burying (both plain), setting seed by hole (near a skill).

- **The longest chain is copper:** hearth, mine, anvil, smelting, then a tool, a plough, a brine pan, a water wheel: five finds before the sixth.
- **Chance needs something to happen in the world.** Covered fires, kept milk, and ore in a fire have to be events the engine makes, and someone has to be there. Few are now. This is the part that needs new work.
- **Coin does not fit:** the craft is easy, the idea is that people will take it. That is an agreement between people, not a discovery.
- **The tables are shallow.** Most crafts are one step from raw materials: a net needs no knot, a barrel no bent stave. Long chains of invention will need steps in between, added where they give people something to work on, as with the wheel ([moving_goods.md](moving_goods.md)).

## Pieces as a tree, held by people

Zach, 2 Jan: pieces as a tree of things that depend on each other; recorded for each person; taught one at a time; found by different people for different causes; so discovery is also managing, routing and handing down knowledge.

**The tree.** A piece may need other pieces, a craft one can do, or a thing in hand. Most crafts are one to three pieces side by side. A deep one branches:

> smelting ← *this green stone holds metal* (from mining) · *charcoal burns hotter than wood* (from charcoal burning) · *blown air whitens a fire* (from tending an oven or forge) · *this clay does not crack in such heat* (from firing pots or building ovens)

Four pieces, four kinds of work. One person could meet them all; four neighbours meet them far sooner.

**Each person holds pieces,** kept with where each came from. Pieces are used by several crafts: the clay serves ovens, pots and smelting.

**A piece is often found before anyone knows what it is for.** *"The blue clay by the Copse did not crack in the fire."* It is told as an odd fact, with no craft named. That makes putting things together the hard part: someone must see that it matters to what another is trying to do.

**Passing on a piece.** Teaching takes a craft or a piece; a piece is quick (a quarter of a session, or a plain telling for the simplest). One can only pass what one holds. Telling in plain words, by someone who holds it, counts.

**Pieces are the same in every world for now** (Zach, 2 Jan: "for now I'm like no"; put off as [[LD-17 Pieces of a craft that differ from world to world, so that models…|LD-17]]). So a strong model can guess what goes into a thing from what it has read. What it cannot skip is the knack, the materials and tools, and the steps before. The more a craft's difficulty lies in those, the less recall helps; each row should have at least one knack unless it is plain.

**Two kinds of piece,** so that the rule on right guesses holds:

| | Example | Can it be guessed? |
|---|---|---|
| **what goes in, and where** | charcoal, not wood; the blue clay | yes, by trying it: a right guess is right |
| **the knack** | when to draw the metal; how tight to weave | no: tries, watching or a teacher |

## Leads: what to try next

A try, or a thought, may give less than a piece: **a lead**, a question worth trying. *"The stone went green at the edges. I wonder what a hotter fire would do."*

- It names a kind of experiment and a thing, never the answer.
- It comes from the piece that is nearest: each piece's row says which try uncovers it, so the lead is that try said as a wondering. No other writing is needed.
- **Following a lead is likelier to give the piece** than trying at random. It is never wrong, but may be out of reach: a hotter fire needs bellows.
- It can come from watching, an accident, or another person's telling, and can be passed on.

## Kinds of experiment

A few, for all crafts: what one can do to a thing to see what happens.

| Kind | Such as |
|---|---|
| **heat** it, burn it | stone, clay, wood covered over |
| **wet** it, soak it, boil it | flax, hides, withies, acorns |
| **leave** it, and look again | milk, meat, salted fish |
| **break** it, grind it, take it apart | stone, grain, a finished trap |
| **join** it to, or **mix** it with, another thing | withies and hide, clay and straw |
| **shape** it: cut, bend, twist, weave | bark, withies, copper |
| **try** it on a beast, the land or the water | a harness, dung, a new bait |

`experiment {"heat", "thing": "green stone", "with"?: "charcoal", "idea"?: "melting stone", "thought"?}`

- Each piece's row says which kind, on what, uncovers it. So the engine can judge any experiment, and **most give an honest "nothing came of it": it got hot, it cooled.** That too is worth knowing and telling.
- With an idea named, the try counts toward it. Without one, it may still turn up something ([[DD-25 Every craft is a list of pieces with its own way of being discovered|DD-25]]).
- The thing may be spoiled. It happens in the world, so others may see it, and fire can spread.

## What one sees of one's own ideas

A short list, by name:

> **Ideas you are working on**
> *smelting* (copper out of stone): green stone + charcoal + **?** · you wonder if a hotter fire would do it
> *cheese* (milk that keeps): **?**
> **Odd things you have noticed:** the blue clay by the Copse does not crack in fire

- **"+" for what is known, one "?" while anything is missing.** Not how many are missing: no one trying to find something out knows that.
- **When all pieces are had, it leaves this list** and becomes an ordinary craft line, with what it takes ("charcoal + green stone, in a furnace, blown"). The pieces stay, to be taught.
- The list follows the one rule for what is in view ([acts_shown.md](acts_shown.md)): what was worked on since memory was last rewritten, and what is pinned; the rest by name.
- **`consider` an idea:** free, it gives back all one knows of it: pieces, where each came from, what was tried and came to nothing, who else is known to be at it. With a unit spent (if [[QD-38 Whether thinking toward something new takes a unit of the day, each…|QD-38]] is yes), perhaps a new piece or lead. Failed tries are kept by the engine, so no one repeats one because their memory was rewritten.

## Two peoples, and secrets

Nothing forces sharing, and the engine never says to keep a secret. What makes it a real choice:

- **Each people begins with different pieces** of the same few crafts worth having: one knows the ore, the other the charcoal. Neither can finish alone by what it starts with; either may find the rest slowly.
- **A piece can be given, sold, promised in a marriage, asked for as the price of peace, lied about, seen over a fence or learnt by someone who moves house.** All of these use acts there are; only a lie needs care: a false telling must be stored as what was told, and found out by trying.
- **Who knows what about the other people's pieces** is a belief like any other: seen at the work, heard at market.
- It shows: do they see that the other side holds what they lack; do they trade it, guard it, or take it; does a secret hold, for how long, and who lets it out.

**What the runs show:** in 32 runs with two peoples, 742 lessons were within a people and 23 (3%) across. They mostly live apart, so this is not proof of keeping secrets; a search of what they said found nobody choosing to keep a craft from the other side. So models do **not** pour out all they know, as feared above. But they may simply not think of it, and then pieces give them a reason to.

## What moves the chances

Every piece and idea has one row, all of it data:

| Field | Meaning |
|---|---|
| **needs** | pieces, crafts or things without which the chance is nothing |
| **helps** | related skills, things seen, a need felt lately, company at the work: each multiplies the chance |
| **comes from** | the acts that may give it, each with its chance: doing that work, a try that fails, an accident, looking closely, considering |
| **hard** | how rarely it comes at all |

- **Any act may cause an idea or a piece,** if a row names it. Nothing is written into the acts.
- **One dial for the whole world,** one for each group of crafts, one for each row. Set the whole first, from runs; touch single rows last.

**Time.** Seeing what one already knows to do with a thing stays free. **Thinking toward something new takes a unit** ([[QD-38 Whether thinking toward something new takes a unit of the day, each…|QD-38]]). A second unit on the same thought gives half as much, a third a quarter, until something changes. This is kinder than a single chance, still cannot be worn down by asking daily, and makes thinking a choice against work. A household must be fed well enough to spare it, which is how it was.

## Is it worth having, for what is being measured?

**In a small model, yes, and sharing matters more than luck** (`pieces_model.py`; first guesses; lives of 48 days). One craft of four pieces; the middle day on which one person first holds all:

| | Nobody shares | Chance talk | People ask for what they lack | They also send someone after the missing piece |
|---|---|---|---|---|
| 20 people, different work | not in 400 days | day 76 | 22 | 18 |
| 60 people, different work | not in 400 | 52 | 9 | 8 |
| 20 people, all at the same work | not in 400 | 357 | 221 | **34** |
| 20, different work, nothing passed to children | not in 400 | **171** | 25 | 18 |
| seven pieces, 20 people | not in 400 | 297 | 50 | 35 |

- Sharing well is worth more than three times as many people.
- Sending people to look matters when everyone does the same work, that is, when nobody would meet the missing piece.
- Handing down to children matters when talk is loose, and with long chains.

**What it would measure that little else does:** knowing who knows what; noticing that another's odd fact matters to one's own problem; choosing who goes to find out; keeping knowledge past a death; and, between rivals, what to keep back.

**Where it could fail to measure anything**
- **Everyone tells everyone everything.** Models are open and helpful; if each find is announced to all, every model does equally well. What holds this off: pieces not known to matter, few words a day, distance, rival households and peoples, people who die. Whether it is enough has to be seen.
- **Luck.** One craft in one run says almost nothing. Count pieces and crafts over many, not whether smelting was found.
- **Hunger first.** Where people starve, nobody thinks. A poor result may be about food.
- **Recall of history,** since pieces do not vary by world. Watch for it: right first guesses by strong models in crafts nobody near them knows.

**The comparison to run:** the same world three ways: no sharing counted (the floor), every piece known to all at once (the ceiling), and as designed. A model's score is how far up between the two its society gets. That takes out luck, numbers and how hard the world is.

## What the numbers say

| From having only heard of it, to able | Tries alone | Materials | With a teacher |
|---|---|---|---|
| simple | 3 | 4 times one batch | 1 session |
| practised | 6 | 9 | 1 |
| skilled | 9 | 17 | 2 |

(The engine's present odds. A session is 2 units from each.)

- **Teaching is already far cheaper,** and it is what people do: in 36 runs (M1 and M5), 226 rises to able came from teaching, 23 from practice.
- **Hardly anyone builds on having heard of a craft.** Trying is already allowed from there, yet in those 36 runs it raised someone to a rough idea 8 times. An idea must say what it is good for and what to do next, or it will lie unused.
- **Working it out is now too quick, if ideas were free.** The whole copper chain is about 106 units of trying: some 18 full days of one person. So what makes it long must be the ideas, the materials and the pieces that need something else first.

## What to watch

- **The models know the real recipes.** Told "melt green stone", any of them knows to use charcoal and bellows. So a hidden recipe is not a puzzle for them, and guessing must not be where the difficulty lies. It lies in having the materials, the tools and the steps before, and in spoiled tries. Experiments are therefore judged by what is really put in, and a right guess is right.
- **If everyone can find everything, nobody needs anybody.** Crafts a few hold are a reason to trade, teach and keep secrets. So hard finds should be rare enough that most people learn from someone.
- **Any society can, in theory, find everything; few will in 100 days.** That needs long runs, or worlds begun further along.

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
| it comes, and it is close to what they know | *"Withies hold a basket; woven tighter, with a throat, they would hold a fish."* The idea, and its first piece or all of them |
| it comes, but far from what they know | *"Something that turned by itself would twist thread faster than fingers."* The idea, with no pieces |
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

**Asking again must not wear it down.** (Now softened by the cost in time: see "Time" above, [[QD-38 Whether thinking toward something new takes a unit of the day, each…|QD-38]].) If each asking rolled again, a free act asked daily would find everything. In a small model, an idea with a 14% chance comes to 94% of people who ask on twenty days. So the same person gets the same answer until something has changed: a new skill level, a new thing seen, a talk, a failed experiment. Then it is rolled anew. That also gives a reason to go and see things.

## Experiment

`experiment {with: what one has, "thought"}`: 2 units or more, and some of the material is spent.

| | Consider | Experiment |
|---|---|---|
| costs | nothing for what one knows; a unit for something new ([[QD-38 Whether thinking toward something new takes a unit of the day, each…|QD-38]]) | work and materials |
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
- A unit for thinking toward something new ([[QD-38 Whether thinking toward something new takes a unit of the day, each…|QD-38]]); leads and kinds of experiment ([[QD-39 Whether experiments are of a few kinds|QD-39]]); peoples beginning with different pieces ([[QD-40 Whether in worlds with two peoples each begins with different pieces…|QD-40]]).
- How common finds should be. How much everyone has only heard of at the start.

## Affects

[acts_shown.md](acts_shown.md) (`consider`), `engine/knowledge.py`, `learning.py`, each technique's row, `run.py`, `infra/llm`.

## History

- 2 Jan 2027, evening: accepted in part ([[DD-25 Every craft is a list of pieces with its own way of being discovered|DD-25]] to [[DD-27 A thought in a person's own words is matched by a language model that…|DD-27]]); pieces that differ by world put off ([[LD-17 Pieces of a craft that differ from world to world, so that models…|LD-17]]). Added leads, kinds of experiment, what one sees of one's own ideas, and two peoples, from Zach's message.
- 2 Jan 2027: accepted in part: [[DD-27 A thought in a person's own words is matched by a language model that…|DD-27]] (A thought in a person's own words is matched by a language model that judges onl).
- 2 Jan 2027: accepted in part: [[DD-26 An idea gives its purpose and its name, so that people can refer to…|DD-26]] (An idea gives its purpose and its name, so that people can refer to it later whe).
- 2 Jan 2027: accepted in part: [[DD-25 Every craft is a list of pieces with its own way of being discovered|DD-25]] (Every craft is a list of pieces with its own way of being discovered).
- 2 Jan 2027, later still: pieces as a tree, held and taught one by one, what raises their chances, a cost in time, and whether it measures anything, from Zach's message. Pieces that differ by world, pieces found before their use is known, and the floor and ceiling are agent-D's.
- 2 Jan 2027, later: the whole system from Zach's message (kinds of things to know; an idea, then experiments; layers and chains; every craft findable; teaching far cheaper; watching as experimenting by eye), with the present crafts sorted into it. Instruments of discovery put off on his word.
- 2 Jan 2027: written from Zach's message: "maybe like a sonnet level llm matches to the appropriate actions ... things can match how hard they are to think of and pre-req knowledge ... then mechanical filters ... decide what chances of which things they should actually see. And maybe consider and experiment are similar things, and can also reveal recipes of crafts, especially if they are familiar with relevant related skills". The guards, the one chance and the list of what matched nothing are agent-D's.

## Sources

[knowledge.md](knowledge.md), [trying_and_learning.md](trying_and_learning.md), [knowledge_in_their_own_words.md](knowledge_in_their_own_words.md); docs/review/37_growth/02zzj_economy_research/15_knowledge_making.md; `docs/review/42_transport/ideas_model.py`, `discovery_reach.py`, `pieces_model.py`; `engine/learning.py`; the stored runs.
