---
id: docs/cybertron2/proposals/acts_on_animals.md
kind: proposal
updated: "2027-01-02"
---
# Acts on animals: a few general acts, said in natural words, and the animal decides

*proposal · discussion · `docs/cybertron2/proposals/acts_on_animals.md`*

> what people do with animals through a few general acts in natural words; with, wait, track; dens as features


**Status:** discussion (asks: [[QD-31 How acts on animals are made|QD-31]], [[QD-32 Whether to add three general things|QD-32]]). Design only.
**Owner:** agent-D (author); the verbs and their registry are 37.4's, the grammar of acts 37.2's ([verb_grammar.md](verb_grammar.md)). **Thread:** [[WD-3 Cats and dogs|WD-3]].

## Summary

[cats_and_dogs.md](cats_and_dogs.md) lists some sixteen things people can do with animals. Almost none needs an act of its own. **Three rules** sort them: what the animal does is not an act; the same deed on an animal is the same act as on a thing or a person; a new act only for a deed nothing else expresses. By these, animals need **no new shape** among the eleven ([[D2-314 The eleven act shapes are the verb list|D2-314]]), **two new acts that are not about animals at all** (wait, track), and **one addition to every act: who or what you do it with.** Natural words (feed, lead, tie, train) stay in the prompt; one mechanism runs beneath them.

## Three rules

**1. What the animal does is not an act.** Nobody tames, befriends, breeds or is followed by choosing to. People leave food, sit near, shut gates; the animal comes, trusts, follows, mates. So there is no "tame", "befriend" or "breed". A person who tries is told what they can do, not given a button.

**2. The same deed is the same act.** Giving food to a dog is giving. Moving it is moving. Teaching it is teaching. What differs is the answer: a thing does nothing, a person chooses, **an animal answers by its nature, its raising and whom it knows.** "You hold out the fish. She backs to the wall and will not come."

**3. A new act only for a new deed.** The test: would a person say it in ordinary words, does no act here already do it, and does it serve more than animals?

## The list, sorted

| What people want to do | Said as | The act beneath | New? |
|---|---|---|---|
| leave food out | leave | give, to a place | no |
| feed it | feed | give, to an animal | an animal can be given to |
| carry, lead, drive it somewhere; put it in a pen; leave it with the herd | carry, lead, drive, put | move; *how* follows from the animal: small is carried, one that trusts you or is roped is led, a herd is driven | `drive` widened from herds to any animal |
| tie it, shut it in, let it out | tie, shut, open | move with `"tied"`; the door and gate settings there are | `tied` |
| look after it, sit with it, clean it, treat it | tend | tend: time given to what is yours | an animal can be tended |
| train it | train | teach, `to` an animal: one side only, it cannot refuse in words | an animal can be taught |
| take it on a journey | with | travel, `with` | `with`, below |
| hunt, track, herd, guard, plough, haul, attack with it | with | the ordinary act, `with` | `with` |
| set it on someone | attack, with | attack, `with` | `with` |
| take a young one from a den | take | take, from a den | a den is a place to take from |
| catch one with food | set | set, as for snares and traps, with `"bait"` | a pen's gate, a box, a pit are gear |
| breed it | put together, keep apart | move | no |
| give, sell, lend it | give, offer | as now | no |
| drive it off | drive off | drive, `to: away` | `away` |
| kill it | slaughter, hunt | as now; its target must be named ([[D2-304 An unnamed act on several of one's own things at a place|D2-304]]) | no |
| name it, claim it, mark it | name, claim | as now; a mark is a way of claiming | a mark |
| sit still and see what comes | wait | **wait** | **new** |
| follow a trail | track | **track** | **new** |

## The three additions

### `with`: who or what you do it with

One optional part of any act: `{"do": "hunt", "with": "Bran"}`. It takes an animal, and later people or a cart.

- Each kind of animal says what it is any use for, as data: a dog to hunting, tracking, herding, guarding, attacking; an ox to ploughing and hauling; a cat to nothing. With something useless, the act is done as usual and the person is told it did not help.
- **An animal already following you need not be named:** it comes along and does what it would ([[QD-27 Whether a dog follows the person it knows best by itself whenever…|QD-27]]). Naming it makes it part of the work; `"without"` leaves it behind.
- It replaces special cases: `lead` on travel for a pack ox, the ox looked up by the plough, a dog fitting read by the henhouse.

### `wait`: be still at a place and see what comes

Hours spent quietly at a spot, by day or night. Today only `guard` keeps someone at a place, and a guard **drives things off**, which is the opposite. Waiting is for:
- a wildcat eating with you in sight; a den, to see who lives there;
- deer at the water; a pen's gate, to drop on the right one: `"for": "the wolf"`;
- a thief, a smuggler, a lover. It is as much about people as animals.

### `track`: follow a trail

From a print, blood, a smell, as far as it goes. Alone one reads what the eye can see; `with` a dog taught it, much more. It finds strayed cattle, a hurt deer, a lost child, a thief, a den. Today only searching a road does this.

Skill in tracking is the person's; the nose is the dog's.

## Natural words above, one mechanism beneath

Folding acts together helps the engine and can harm the reader: nobody thinks "I give fish to the cat's mouth" or "I move the dog, tied". So:

- **The prompt lists the words people use,** each on its own line with what it does ([[D2-350 Every act and every technique a person can take is registered with…|D2-350]], [[D5-2 The prompt's interface shows every act a person can take, each with a…|D5-2]]): feed, lead, tie, tend, train, drive off. They are names for the shared acts, not new ones. Either word works.
- **They appear only when they can matter:** to someone who has an animal, knows of one near, or lives among people who keep them. A person with no animals sees none of these lines but `with`, `wait` and `track`.
- **An act is never stretched until it reads oddly.** If the plain sentence in the prompt needs an exception to be true of animals, it becomes a line of its own.
- **An impossible try is answered in the world's terms,** and hints at why: "She will not let you put a rope on her. She has eaten near you four times." Not "invalid target".
- "Tame the wolf" or "befriend the cat" is not done, and the answer says what one could do: leave food, wait near it, keep it shut in and feed it.

**What is said on a page** for someone with a dog, about 90 words in all:

> feed {animal, item, qty}: food from your hands or store, to an animal here.
> lead {animal, to}: bring it to a place, a building, a pen or a herd here; "tied" to keep it there. A small one is carried. One that does not trust you may pull free.
> tend {animal, units}: time with it: you see how it is, and it gets to know you.
> train {animal, what, units}: teach it herding, tracking, guarding or hunting, if you know how.
> "with": on any act, an animal that helps: hunt with Bran.

## The same acts, told through

- **A wildcat.** *leave* milk by the woodshed each evening · *wait* there at dusk, after a week · it eats in sight · *feed* it from the hand · one night it comes in. Two of these acts are for anything at all.
- **A wolf for breeding.** *build* a pen · *leave* offal inside · *set* the gate with bait, or *wait* `for` the wolf · *feed* it daily · *lead* a second one in · in spring *take* the pups from the den and *tend* them.
- **A theft at night.** The dog was quiet. *track* from the store door `with` Bran · the trail ends at a neighbour's door · what to do with that is talk.
- **A herd.** *train* the dog in herding · *herd* `with` Bran · at night *lead* Bran to the herd and leave him.

## What the engine needs

One kind of target added to the acts, **an animal**, beside a thing, a person and a place. Each kind's row says: how it can be moved, what holds it, what it eats, what it can be taught, what it helps with. Each act asks the animal for its answer, through one function: this animal, this person, this act, now. A new kind of animal is a row, and no act changes.

## Dens, as small features of the land ([[DD-23 Wolves and wildcats and dogs gone wild live by a yearly round with…|DD-23]])

A **feature** is a small fixed thing on a parcel: a den, a hollow tree, a cave, a spring, a wild bees' nest. Colonies of herons and rooks and beaver lodges are already nearly this (`SITES`), and the rule for finding things at a spot is built.

- **It has:** what it is, which parcel, how hard it is to see, who uses it, when it was last used.
- **Animals choose and leave them.** Wolves dig or reuse one each spring; they move the young within a day or two when disturbed, and make a new one when the food moves, the den is fouled, or people come too near. A pair often has two or three.
- **Old dens stay.** An empty fox earth may be taken by a wildcat or dug wider by a wolf. Unused, a dug one falls in after a year or two; rock and hollow trees stay.
- **Finding one** is by the noticing rule, tracking or waiting. Signs tell use: fresh earth, bones, a smell; or cobwebs over the mouth. A found den can be named, told, kept secret, watched, dug out, blocked.
- **People can use them:** shelter for a night, or a place to hide goods.

## Steps

1. **Word test, before any build.** Give several models, weak and strong, short scenes (a cat at the woodshed, a strayed cow, a dog and a boar) with these lines, and read what they write. Count wrong words, refusals, and things wanted that have no act. Change the words, not the mechanism.
2. The animal as a target; feed, lead, tend, kill, give on it. `drive` becomes lead.
3. `with`, replacing the pack ox's `lead`.
4. `wait` and `track`.
5. Dens and other features.
6. Train; set with bait.

**Checks:** acts on animals refused no more often than others; no one tries "tame" twice after the answer; a person without animals has a prompt no longer than about 60 words more.

## Why

Zach, 2 Jan: "It seems like a lot of [quite] specific different things. How can they be well generalized in a way that makes sense and falls under natural ways to act so each things doesn't need its own custom action? While also not confusing the mod[els] by shoehorning where it doesn't make sense?"

In 89 stored runs, people did about 9,600 acts on animals, all with four acts: herding, milking, driving, slaughtering. At most 303 of 26,127 refusals in the diaries even mention an animal, so what exists is understood; the danger is in what is added. One known pattern: a cat, held as a good, was moved from "your hands" when it was in the store.

## Alternatives considered

- **An act for each thing** (tame, kennel, unleash, set on): clear one by one; over a dozen lines for everyone, and another set for the next animal.
- **One act, "handle" an animal, with what to do in words:** shortest, but the person is not told what is possible, and the engine has to guess.
- **"tell" the dog, in free words:** natural, and charming; the engine would have to read the sentence. Could be added later as a way of saying the same acts.
- **Guard with a setting "quiet" in place of wait:** saves an act, but "guard, and do not guard" is the kind of stretch this avoids.

## Open questions

- Whether this is the way acts on animals are made ([[QD-31 How acts on animals are made|QD-31]]); whether to add wait, track and `with` ([[QD-32 Whether to add three general things|QD-32]]).
- Whether `with` should also take people and carts, in place of parties and the cart's own rules. Left for the acts' owners.

## Affects

`engine/verbs.py` (give, drive, tend, teach, set, take, attack), `engine/shapes.py`, `iface.py`, `herds.py`, `things.py`, `wild/kinds.py` SITES; [cats_and_dogs.md](cats_and_dogs.md) §6; spec/agents/actions.md, modifiers.md.

## History

- 2 Jan 2027: written at Zach's question.

## Sources

[[D2-304 An unnamed act on several of one's own things at a place|D2-304]], [[D2-305 Acts on held things take the thing as their target, by tag or a known…|D2-305]], [[D2-314 The eleven act shapes are the verb list|D2-314]], [[D2-350 Every act and every technique a person can take is registered with…|D2-350]], [[D5-2 The prompt's interface shows every act a person can take, each with a…|D5-2]], [[D4-24 The world grows by data, and agents explore and learn it|D4-24]]; `engine/shapes.py`, `verbs.py`; the stored runs' acts and diaries.
