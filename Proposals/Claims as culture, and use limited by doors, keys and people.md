---
id: docs/cybertron2/proposals/claims_and_doors.md
kind: proposal
updated: "2026-12-27"
---
# Claims as culture, and use limited by doors, keys and people

*proposal · discussion (27 Dec), for later · `docs/cybertron2/proposals/claims_and_doors.md`*

> claims leave the engine and become what people say, mark or write; use limited by bars, locks, keys and people; letting someone in as an act by a person inside, made routine by a standing rule


**Status:** discussion (27 Dec 2026), for later. Nothing here is decided or built.
**Owner:** site wrote it up at Zach's request; for arch ([[WA-4 The society layer and what the engine may know about a society|WA-4]]) and 37.4 (doors, holding) to take on.
**Thread:** [[WA-4 The society layer and what the engine may know about a society|WA-4]], the society layer.

## Summary

Who owns what would stop being a fact the engine holds. People would say it, remember it, mark it or write it down. What stops
someone using a store would be physical: a wall, a bar, a lock, or a person watching. Letting someone in would be an act by a person
inside. A household could make it routine with a standing rule, so nobody has to answer the door by hand each time.

## The proposal

### 1. Claims leave the engine (Zach's question, 27 Dec)

| What the claims table does today | What would do it |
|---|---|
| A barred door admits whoever has `access` on record (`world.py` `can_enter`) | a bar worked from inside, or a lock and its key |
| Putting goods into another household's store is refused as "not yours to use" (`verbs.py` `_store_here`) | anyone inside can put or take |
| The engine decides that a taking is theft and tells the taker so (`verbs.py` `_take`) | the engine records the taking; people call it theft or not |
| Who holds a field, shown to everyone there (`prompt.py` `_holders`, `farm.py` `held_words`) | who works it, fences and markers, talk, documents |
| `host`, `grant` and `revoke` write a time-limited claim | a person lets someone in; a standing rule; a key lent (§2, §3) |
| `claim` writes a claim | saying it, marking it, writing it |

**What stays:** a household's habits. The day needs to know which store a family eats from, where each sleeps, and what a worker
draws on when nobody says. That is routine, and binds nobody outside.

### 2. Letting someone in

Zach's idea: a standing rule such as "if I'm already in the house, let X in if it is locked".

- **A person at a barred or locked door asks to come in.** Trying to enter counts as asking, so it needs no act of its own.
- **Someone inside opens, or does not.** With nobody inside, the door stays shut to anyone without a key.
- **A standing rule answers for the person inside.** It is one more kind of rule in the household book, kept by a household or by one
  person, whose own rule comes first as in the rest of the book. A sketch:
  `{"rule": "let in", "who": ["Hugh", "the Reeds"], "at": "Miller House", "for": "household" | "me", "when"?, "unless"?}`.
- **With no rule that fits, the people inside are asked** when they next decide (the evening already takes such answers, [[D4-66 The evening settles the night|D4-66]]).
- **The rule belongs to those inside.** Hugh does not see it; he knows he may come in if told, or because the door was opened before.

**Recommended over asking every time:** a daily visitor would otherwise cost a decision each visit, for an answer that does not
change. The physical test still holds, because a person inside does the opening.

**So "granting access" becomes three separate things:**

| What is meant | What is done |
|---|---|
| "Our household lets Hugh in" | a rule in the household's book; works only while a member is inside |
| "Hugh may come when we are away" | a key lent or given, or the door left open |
| "Hugh may eat from our store" | said to Hugh, and to the household. Once inside, he can take whatever is said; the words settle only what people think of it |

Telling someone changes what they know, never what the door does. Withdrawing leave means dropping the rule, and getting the key back
or changing the lock.

### 3. Locks and keys

- **A bar** is worked from inside only. It holds while someone is in and cannot protect an empty house.
- **A lock** is a fitting, on a door or a chest, worked by its key from either side. It is what protects a house left empty.
- **A key** is a thing: made, carried, lent, lost, stolen, copied, passed on at a death. It is a piece with identity
  (`goods_with_identity.md`, "A key": `{opens, by}`; [[QA-40 Whether goods with identity is built as proposed|QA-40]]).
- **Making one is a craft.** A smith makes a lock with its first key; a further key needs one to copy. Work and iron to be set by
  37.2.
- **A lock can be broken,** at a cost in work, with noise and a sign left (already designed for the locked chest, [[L-156 The locked chest and its key|L-156]]).
- **Guards and watchers** exist (`guard`, [[D2-320 Crop protection stays as it is for now|D2-320]]) and need no change of principle.

### 4. What a person is told

Holders are no longer listed to everyone in a place. A person is told of a claim only if they heard it, saw it marked or read it.
**A test:** two worlds that differ only in claims a person has had no way to learn of give that person the same prompt. The society
proposal's own test ([[QA-16 Whether a law decides only what the society layer holds|QA-16]]) covers what acts do, not what people are shown.

### 5. Order

1. Goods with identity ([[QA-40 Whether goods with identity is built as proposed|QA-40]]), then locks, keys and documents or markers.
2. The "let in" rule, and bars worked from inside.
3. The holder list taken out of the prompt.
4. A world without the claims table, run against the current engine; then the table deleted if it holds up ([[DR-1 Substitute, don't layer|DR-1]]).

## Why

- Zach, 27 Dec: "should claim as a mechanic [j]ust be removed? Surely it is really a cultural thing, that they state or record with
  documents, not a physics mechanic? Things like only certain people being able to use things etc. is like keys to lock stores, or
  people watching / standing guard at a store" (typing corrected).
- Zach, 27 Dec, on doors: "'granting access' is really setting a family standing rule, or telling others" (typing corrected).
- It carries [[DA-17 Society is separate from physics|DA-17]] (society is separate from physics) and [[DA-5 People enforce|DA-5]] (people enforce) through to doors and stores.
- A newcomer today is told every holder in a place, disputes included, though spec/world/holding.md says what a person believes about
  a claim comes from being told, seeing a grant or reading a deed.

## Alternatives considered

- **Asking and answering every time, with no rule.** Truest, but many decisions for the same answer. It stays as what happens when no
  rule fits.
- **An access list on the door, as today.** The door then knows who is allowed, whoever is inside. This is what is being replaced.
- **Keys only.** Every visitor would need a key, and a household at home could not simply open the door.
- **A co-resident group's shared belief of "whose field by custom" kept in the engine** (`architecture_society.md` §3). Smaller than
  today's table; this file would leave that to memories too. For [[QA-18 Where the line is for what the engine may know about a society|QA-18]] to settle.

## Open questions

1. Are claims removed as an engine mechanic, fields included? This would replace the part of [[D4-23 Holding is a recognised claim|D4-23]] that keeps claims as records.
2. Does a bar keep out a household's own members when nobody is inside? If a bar works only from inside, an empty house is open
   until locks exist, so locks may have to come first.
3. Who inside may open: anyone, or adults only? What if two people inside have opposite rules?
4. May anyone inside bar the door? Today only those who manage the house may.
5. Do people begin with a door that is open or barred by day and at night? Do founders begin with locks?
6. What do founders begin knowing about who works which field, and may they differ?
7. What replaces the default that a guest let in "with food" eats at the household's meal (`host` with `feed`)? Perhaps a line in the
   household's `share` rule.

**Risks.** With claims only in memory, disputes may come from agents forgetting, not disagreeing; markers or documents should exist
first. Agents may also respect any stated claim, so property may look stable for reasons unrelated to locks or guards.

## Affects

spec/world/holding.md and the door and household rules (37.4's); the household book's grammar ([[D2-339 The household book's grammar|D2-339]]) and the crafts (37.2's);
`architecture_society.md` (arch's). Code: `world.py`, `here.py`, `verbs.py`, `farm.py`, `night.py`, `prompt.py`, `book.py`.

## History

- **27 Dec 2026:** written up from a conversation about what newcomers are told of claims, at Zach's request ("write this up
  somewhere for the future"). The rule and "granting access" as a household rule are his ideas; the split into three, the test and the
  open questions are the site session's.

## Sources

architecture_society.md; goods_with_identity.md; hunt_fish_materials.md §7.4; docs/review/41_architecture/target.md §18d, §21;
spec/world/holding.md; [[D4-23 Holding is a recognised claim|D4-23]], [[D4-66 The evening settles the night|D4-66]], [[D2-320 Crop protection stays as it is for now|D2-320]], [[D2-339 The household book's grammar|D2-339]], [[DA-5 People enforce|DA-5]], [[DA-17 Society is separate from physics|DA-17]]; [[QA-16 Whether a law decides only what the society layer holds|QA-16]], [[QA-18 Where the line is for what the engine may know about a society|QA-18]], [[QA-40 Whether goods with identity is built as proposed|QA-40]]; [[L-156 The locked chest and its key|L-156]].
