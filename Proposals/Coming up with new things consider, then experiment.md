---
id: docs/cybertron2/proposals/new_ideas.md
kind: proposal
updated: "2027-01-02"
---
# Coming up with new things: consider, then experiment

*proposal · partly accepted: DD-25 to DD-30 · `docs/cybertron2/proposals/new_ideas.md`*

> coming up with crafts nobody showed you: consider (an idea, matched by a small language model, decided by rule), then experiment


**Status:** partly accepted: [[DD-25 Every craft is a list of pieces with its own way of being discovered|DD-25]] (every craft a list of pieces with a way to be found), [[DD-26 An idea gives its purpose and its name, so that people can refer to…|DD-26]] (an idea has a purpose and a name), [[DD-27 A thought in a person's own words is matched by a language model that…|DD-27]] (how a thought is matched), [[DD-28 Each idea and piece is one row with a description of it that a…|DD-28]] (the row: a description, many triggers, routes to fit its rarity). Default taken on two steps ([[QD-35 Whether considering|QD-35]]), a unit for thinking ([[QD-38 Whether thinking toward something new takes a unit of the day, each…|QD-38]]), kinds of experiment and leads ([[QD-39 Whether experiments are of a few kinds|QD-39]]), two peoples with different pieces ([[QD-40 Whether in worlds with two peoples each begins with different pieces…|QD-40]]). Default taken on the aim as an idea of its own ([[QD-41 Whether the aim of a craft is an idea of its own, told apart from…|QD-41]]). [[DD-29 What a discovery needs is written as always these, and any one of…|DD-29]] (always these and any one of these sets), [[DD-30 The aim of a craft dawns on a person by chance, likelier with each…|DD-30]] (the aim dawns). A trial is being built ([[WD-6 A trial of discovery|WD-6]]).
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
> *smelting* (copper out of stone): charcoal + **?** · you wonder if a hotter fire would do it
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

## The mechanism: one row for each idea and piece

From Zach, 2 Jan: each idea or piece declares what may bring it, with chances, what helps, what it strictly needs, how repeats count, and its leads.

### The aim is an idea of its own

*"Copper could be got out of stone"* (the aim) and *"this green stone holds metal"* (a piece) are the same kind of thing: **a finding**. Either may come first.

| Order | How it goes |
|---|---|
| **aim first** | one sees a copper pot, or hears of smelting. One knows what one is after, and sets out to try things |
| **pieces first** | odd facts gather with no known use. Then one day the aim comes, likelier for having them |

- Each is told, taught, sold or kept **on its own.** One can boast to rivals that one draws copper from stone, and not say how.
- **But the aim alone gives much away:** it makes its pieces likelier, and people go looking. In the small model a village told only the aim, at the start, reached smelting by day 100 in 55% of runs, against 22%. So telling it is a choice with a price, as it was in history.
- **The engine does not say that an odd fact belongs to an aim,** unless it came from working on that aim. To join them, a person tries them together or considers them together. Told at once, *"the blue clay would do for your smelting"*, it would do the very thinking we want to see.

### The row

> **fuel: charcoal is hotter than wood**
> **says:** "a fire of charcoal burned hotter and whiter than any of wood"
> **description** (for matching only, never shown): "charcoal gives a hotter, cleaner fire than wood; hotter fire; better fuel; what to burn to melt or harden things"
> **needs:** nothing
> **comes from:** burning charcoal 0.03, *grows* · heating something with charcoal 0.15, *fades* · seeing a charcoal fire at night 0.01, *same*
> **helps:** has the aim of smelting x3 · skilled at charcoal x1.5
> **leads:** "I wonder what would melt in this" 0.2, to *heat, with charcoal*

| Field | What it says |
|---|---|
| **description** | what it is, in full, with the ways people might come at it. Only the matcher reads it, so it may hold the answer. It is checked against thoughts written by several models |
| **rarity** | plain, usual, rare or very rare: sets how many days it should take and how many routes it should have |
| **needs** | hard dependencies: findings, crafts, or things in hand. Always these, and any one of those sets (see "More than one way") |
| **comes from** | triggers, each with its own chance and its way of counting repeats |
| **helps** | what multiplies the chance: related skill, other findings, the aim, others at the work. At most five times in all |
| **leads** | wonderings it may give, each with its chance and the try it points to |
| **shown by** | what a finished thing, or the work, lets others see of it |

### More than one way

What is needed is written as **always these, and one of these sets**:

> **smelting**
> **always:** the aim · the green stone · charcoal's heat
> **and one of:** *blown air* (with bellows) · *a windy hill* **and** *a furnace with a mouth to the wind*

- **Always** is what nothing else can do instead (necessary). **Always with any one set** is enough (sufficient).
- **A set is a real different method,** not a second spelling of the same. It may cost or give differently: wind is free, but only on windy days and on that hill.
- So two villages may reach one craft by different roads, and each has something to show the other. One who knows the craft by one way can still find the other.
- Two levels at most (always; one of these sets). Deeper logic is a sign that a piece in the middle is missing and should be its own row.
- In the small model a second way took smelting by day 100 from 36% to 52% of villages with no baker or builder.

### How the aim comes, once one holds pieces

Zach, 2 Jan: on getting all the pieces, is it discovered, or is the aim still needed, or made much likelier?

**Much likelier, and not at once: it dawns.** Ideas bring ideas. With one piece held the aim may hardly ever come; with two, now and then; with all, about one day in five.

| How the aim comes | smelting by day 100 | 200 | 400 |
|---|---|---|---|
| only by its own triggers | 21% | 60% | 90% |
| **dawns, likelier with each piece** | **46%** | **99%** | 100% |
| given at once with the last piece | 30% | 82% | 99% |

- **Needing its own trigger is wrong:** someone could hold every piece and never see it.
- **Giving it at once is also wrong:** holding facts is not seeing what they make; and it does nothing for one who has two of three. Dawning at two sends them looking for the third, which is why it is quicker.
- **Whoever considers the right pieces together has it at once.** Chance is the slow way for those who do not think of it; putting two and two together is the quick way, and is what we want to see. This also keeps the rule that the engine does not say which odd facts belong together: it may dawn, but by chance.
- **After the aim, the knack is still to be learnt** by trying. Crafts with no knack are then simply known.
- Any row may have "held findings" among its triggers, not only aims.
- No avalanche: one finding a day for each person, and a finding made today counts from tomorrow.

### Triggers

**Many for each row, sharing one total.** A row's rarity sets how likely it is in all; each trigger has a **weight**, its share of that. So adding a tenth trigger spreads where the idea can come from without making it commoner, and nobody has to retune the rest. In the small model, many triggers against few with the same total made little difference to how fast (54% against 46% by day 100; 35% against 36% where two trades were missing). **What they buy is variety:** who finds it, from what, and in what order, and no find hanging on one odd event.

**Broad and niche.** Zach, 2 Jan: many triggers "can allow for more specific or niche ones allowing specific knowledge to emerge from different conditions". Each row mixes the two:

| | Happens | Chance each time | Example, for *this clay does not crack in heat* |
|---|---|---|---|
| **broad** | often, to many | tiny | firing pots |
| **niche** | seldom, in some places, seasons or mishaps | large, up to one in two | an oven built of the blue clay lives through a house fire; clay dried in a drought summer and then burned over |

- The chance each time is the trigger's share divided by how often its event happens, worked out from past runs. So a rare event is worth much when it comes.
- A niche trigger names **conditions**: place, season, weather, thing, mishap, or two of these within three days.
- **So each village comes to know what its own land and troubles taught it,** though the facts are the same in every world: a drought teaches one thing, a flood another, a hill village learns of draught and a fen village of withies. That gives them something to trade, and no model can know beforehand which finds its village will get. It does part of what pieces differing by world ([[LD-17 Pieces of a craft that differ from world to world, so that models…|LD-17]]) was for.
- A niche trigger that can never happen in a given world is left out of that world's sum, and the check at load says so.

The danger in many triggers is that everyone can find everything, and nobody needs anyone. So of a deep craft's pieces, **at least one leans on long work in one trade** (most of its weight there).


| Trigger | Example | In the engine now |
|---|---|---|
| **doing** an act, by what it is done to | mining green stone | every act is recorded |
| **an act the world stopped** | too heavy to carry: a cart, a sled | refusals are sent, their reason only as words; each needs a kind |
| **something sensed**, by what it is about | the stench of spoilt milk; a white-hot fire | what each person noticed is recorded each day |
| **two things close together** | clay by the fire, and it did not crack; rain, then sprouting | new: both within three days |
| **an experiment** of a kind, on a thing | heat, green stone | new |
| **considering** it | | new |
| **seeing or being told** | a finished trap; a neighbour's word | partly |

- **Only what the world stopped counts, never a badly written act.** If form errors could give ideas, weak models would be rewarded for mistakes.
- **"Close together" is the last three days,** counted for each person from any day, not from when their memory was last rewritten. Otherwise two things a day apart would miss each other for no reason in the world. Findings already held never run out.
- Three things together is the most; more is a craft's pieces, not a trigger.

### Repeats

Each trigger says which of three ways it counts, so nobody writes a formula:

| | Chance each time | For |
|---|---|---|
| **same** | alike | accidents; the knack |
| **grows** | from a third, to three times after 20 | long work at a thing: one comes to notice |
| **fades** | half as much each time | the same experiment again, the same thought, the same sight |

*Fades* starts afresh when something changes: a new finding, skill or thing. It matters which is used: with every trigger *fading*, smelting came by day 400 in 22% of runs; all *growing*, 90%.

### One night's reckoning

For each person, each thing that happened to them today: find the rows it may trigger; drop those held, and those whose needs are not met; work out the chance (trigger x repeats x helps x the world's dial); draw, by a fixed key, so the same run gives the same finds. **At most one finding and one lead a day.** It is then told as what caused it: *"As you raked the fire..."*.

### Trying it: smelting as five rows

One aim, three pieces, one knack that needs all four (`discovery_rows.py`). A village of 20 with one miner, one charcoal burner, one baker. First guesses:

| | By day 100 | 200 | 400 |
|---|---|---|---|
| nobody tells anyone | 18% | 43% | 70% |
| some telling | 22% | 69% | 94% |
| much telling | 43% | 85% | 99% |
| some telling, all chances halved | 3% | 25% | 66% |
| some telling, all chances doubled | 70% | 97% | 100% |
| some telling, no baker | 20% | 71% | 96% |

- The dial works, and is touchy: twice the chance is three times the finds by day 100. So it is set by running this, for every craft, before any live run.
- **Telling matters little by day 100 here, and much by 200.** Most pieces are found early by someone; putting them in one head and learning the knack is what takes time. Short runs will see pieces, seldom whole crafts.
- Losing the baker hardly matters, because experiments reach that piece too. **If every piece can be had by one person experimenting, other people are not needed.** So some pieces should come only from long work at another trade. This is the thing to watch in writing rows.

### Kept honest at load

Every finding can be reached, and by a trigger that can happen in the world. No finding waits on itself. **The number of routes fits how rare and complex it is** ([[DD-28 Each idea and piece is one row with a description of it that a…|DD-28]]): a first guess, to be set from the models:

| | Kinds of trigger | Trades it can come from | Days for a village that works near it |
|---|---|---|---|
| **plain** | 6 or more | nearly any | under 10 |
| **usual** | 5 to 8 | three or more | 10 to 40 |
| **rare** | 4 to 6 | two or three, one leading | 40 to 120 |
| **very rare** | 2 to 4 | one or two | over 120 |

A row outside its band is listed for a person to look at, not refused: one route may be right. The days come from running the rows through a village, so a slip in a chance is seen.

### Writing them

51 crafts at two to five rows is about 150 rows. Most come from a few patterns (near a skill, by accident, plain), which fill in the triggers; only the deep ones are written by hand.

## Time

Seeing what one already knows to do with a thing stays free. **Thinking toward something new takes a unit** ([[QD-38 Whether thinking toward something new takes a unit of the day, each…|QD-38]]). A second unit on the same thought gives half as much, a third a quarter, until something changes. This is kinder than a single chance, still cannot be worn down by asking daily, and makes thinking a choice against work. A household must be fed well enough to spare it, which is how it was.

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
- More than one way to a discovery ([[QD-43 Whether what a discovery needs can be written as always this, and…|QD-43]]); the aim dawning from held pieces ([[QD-44 Whether the aim of a craft dawns by itself, likelier with each piece…|QD-44]]).
- False findings: people already mislead and misremember each other in words; whether a try should ever teach something untrue. Left out.
- Whether pieces are forgotten. For now only crafts fade; findings last a life.
- How common finds should be. How much everyone has only heard of at the start.

## Affects

[acts_shown.md](acts_shown.md) (`consider`), `engine/knowledge.py`, `learning.py`, each technique's row, `run.py`, `infra/llm`.

## History

- 2 Jan 2027, the trial: each finding and craft written as a data class; all crafts' paths written; six live runs in three own worlds ([the report](../../review/42_transport/discovery_trial.md)). Learnt: using a thing comes with making it ([[DD-31 Using a thing is never a discovery of its own|DD-31]]); knacks left out for the trial ([[QD-45 Whether a knack stays as a further thing to find before a craft can…|QD-45]]); unasked findings share one chance, one night in five at most, and only what a world can hold is found in it; a needed craft must be pointed at, and a right step with nothing new must not read as a failure (both still to do).
- 2 Jan 2027: accepted in part: [[DD-31 Using a thing is never a discovery of its own|DD-31]] (Using a thing is never a discovery of its own: whoever can make it, or has one i).
- 2 Jan 2027: accepted in part: [[DD-30 The aim of a craft dawns on a person by chance, likelier with each…|DD-30]] (The aim of a craft dawns on a person by chance, likelier with each piece they ho).
- 2 Jan 2027: accepted in part: [[DD-29 What a discovery needs is written as always these, and any one of…|DD-29]] (What a discovery needs is written as always these, and any one of these sets; ea).
- 2 Jan 2027, later that night: [[DD-28 Each idea and piece is one row with a description of it that a…|DD-28]]. Routes to fit rarity in place of "at least two"; a description for matching; always-and-one-of needs; many triggers sharing one total; the aim dawning from held pieces; tried in a second model. Broad and niche triggers added from Zach's next message.
- 2 Jan 2027: accepted in part: [[DD-28 Each idea and piece is one row with a description of it that a…|DD-28]] (Each idea and piece is one row with a description of it that a thought can be ma).
- 2 Jan 2027, night: the mechanism, from Zach's message: the aim as an idea of its own, triggers, chances, repeats, leads and hard dependencies declared by each row; smelting tried as rows.
- 2 Jan 2027, evening: accepted in part ([[DD-25 Every craft is a list of pieces with its own way of being discovered|DD-25]] to [[DD-27 A thought in a person's own words is matched by a language model that…|DD-27]]); pieces that differ by world put off ([[LD-17 Pieces of a craft that differ from world to world, so that models…|LD-17]]). Added leads, kinds of experiment, what one sees of one's own ideas, and two peoples, from Zach's message.
- 2 Jan 2027: accepted in part: [[DD-27 A thought in a person's own words is matched by a language model that…|DD-27]] (A thought in a person's own words is matched by a language model that judges onl).
- 2 Jan 2027: accepted in part: [[DD-26 An idea gives its purpose and its name, so that people can refer to…|DD-26]] (An idea gives its purpose and its name, so that people can refer to it later whe).
- 2 Jan 2027: accepted in part: [[DD-25 Every craft is a list of pieces with its own way of being discovered|DD-25]] (Every craft is a list of pieces with its own way of being discovered).
- 2 Jan 2027, later still: pieces as a tree, held and taught one by one, what raises their chances, a cost in time, and whether it measures anything, from Zach's message. Pieces that differ by world, pieces found before their use is known, and the floor and ceiling are agent-D's.
- 2 Jan 2027, later: the whole system from Zach's message (kinds of things to know; an idea, then experiments; layers and chains; every craft findable; teaching far cheaper; watching as experimenting by eye), with the present crafts sorted into it. Instruments of discovery put off on his word.
- 2 Jan 2027: written from Zach's message: "maybe like a sonnet level llm matches to the appropriate actions ... things can match how hard they are to think of and pre-req knowledge ... then mechanical filters ... decide what chances of which things they should actually see. And maybe consider and experiment are similar things, and can also reveal recipes of crafts, especially if they are familiar with relevant related skills". The guards, the one chance and the list of what matched nothing are agent-D's.

## Sources

[knowledge.md](knowledge.md), [trying_and_learning.md](trying_and_learning.md), [knowledge_in_their_own_words.md](knowledge_in_their_own_words.md); docs/review/37_growth/02zzj_economy_research/15_knowledge_making.md; `docs/review/42_transport/ideas_model.py`, `discovery_reach.py`, `pieces_model.py`, `discovery_rows.py`, `discovery_sets.py`, `peoples_teaching.py`; `engine/learning.py`; the stored runs.
