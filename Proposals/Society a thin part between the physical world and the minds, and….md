---
id: docs/cybertron2/proposals/architecture_society.md
kind: proposal
updated: "2026-12-08"
---
# Society: a thin part between the physical world and the minds, and what the engine may know about a society

*proposal · discussion (8 Dec, OA-8); decided beneath it: DA-5, DA-6. Open: QA-10, QA-16 to QA-18. · `docs/cybertron2/proposals/architecture_society.md`*

> society as its own thin part: habit, recognition, institutions; claims split three ways; agreements as speech and acts ([[WA-4 The society layer and what the engine may know about a society|WA-4]])


**Status:** discussion (8 Dec 2026). Decided beneath it: [[DA-5 People enforce|DA-5]] (people enforce), [[DA-6 No abstracted societies run elsewhere in a world, for now|DA-6]] (no abstracted societies elsewhere, for now)
(spec/architecture/society.md). What the part holds at all waits on [[QA-18 Where the line is for what the engine may know about a society|QA-18]].
**Owner:** arch (thread [[WA-4 The society layer and what the engine may know about a society|WA-4]], under [[W-112 Priority thread b|W-112]]), for the boundary. The contents are others': claims and agreements are 37.4's and 37.2's
([[L-106 MAJOR what the engine remembers and settles for agents, and…|L-106]], [[W-86 Households generalised into institutions and laws|W-86]]); law grammars are 37.4's (law.md) and 37.2's (rules_as_norms.md); spec/world/holding.md is 37.4's ([[CA-1 specworldholding.md|CA-1]]).
**Thread:** [[WA-4 The society layer and what the engine may know about a society|WA-4]]. Part 3 of [architecture_overhaul.md](architecture_overhaul.md). Moved here from target.md §18 to §18f and §21.

## Summary

Today the social structure is a set of methods on the physical world: about 90 calls in 18 modules read claims as truth, and
households are built inside `World.__init__`. This proposal makes society its own part, which the physical code never imports, and
draws it small. Explored on 7 and 8 Dec, the line moved twice:
- **§18 (7 Dec):** a full social part holding institutions, membership, offices, claims, the book and agreements, meeting physics
  through five ports (six with a key for barred doors).
- **[[DA-5 People enforce|DA-5]] (7 Dec):** people enforce. No institution's rule makes the engine refuse an act. So there is no restraint port.
- **§18d (7 Dec):** even recording may overreach ("automating information keeping that should be technology"). Candidate line: the
  part holds only **habit** (the household book) and **a co-resident group's shared belief** (who is in it, who heads it, whose
  field by custom). Records become objects in the world; debts and promises live in minds; agreements, collection and enforcement are
  speech and acts.
- **§21 (8 Dec):** with that line, the ports fall to four, and two redesigns follow.

## The proposal

### 1. The part ([[QA-10 Whether society is its own thin part between the world rules and the…|QA-10]], on hold for [[QA-18 Where the line is for what the engine may know about a society|QA-18]])

| | The physical world (world rules) | Society |
|---|---|---|
| Holds | places, bodies, goods in containers, stocks, buildings, herds, possession; parentage as a fact of birth | habit (the book); a co-resident group's shared belief: membership, head, homes, custom |
| Its rule | what can happen: any act a body can do where it stands | what a group takes as so: defaults when no one chooses, and what people are told |
| Never | asks whose a thing is | moves a good except through the physical primitives |

- **Institution kinds as rows.** A household is one row: who may admit and grant, which rights each office and member holds, the
  succession default, what it may hold. Today these are constants spread through `world.py`, `book.py` and `life.py`. A village is a
  second row. No new code for a new kind unless it needs a new operation.
- **Named operations** are the only writers of its records; **queries** the only readers outside; **its phases** sit in the day's
  list (at dawn, answers to life events; in the evening, the book's rules).
- **Four ports,** declared by the physical side and answered by society, wired in by the day:

| Port | Physics asks | Today |
|---|---|---|
| default sources | from which stores does this person draw inputs, food and fuel when they chose nothing, in what order and share? | `may_take` in `verbs.py`; the meal order and shares in `night.py` and the book |
| concern | whose is this, so that a use of it is an event they are concerned in? | `rights` and `claims` read in herds, farm and signs |
| home | where does this person sleep and keep a hearth? | `homes`, `household_of` |
| life events | a birth, a death, a coming of age happened | `life.py` writes membership and heads itself |

  Settlement (a fifth port) goes if agreements become speech and acts (§3). The key (a sixth) goes if a barred door opens with a
  physical key (goods with identity, [[QA-40 Whether goods with identity is built as proposed|QA-40]]).
- **A `society` section in the world file,** so an arm can change the society on the same land: common land against held plots;
  households against one village store.

### 2. The test that keeps the line ([[QA-16 Whether a law decides only what the society layer holds|QA-16]], on hold)

An act a person explicitly chooses has the same physical outcome whatever the society's records say. Society may change only what
happens when a person chooses nothing (defaults), what people are told, and what is recognised. As a property test: one act run
against two society states, the physical outcome compared (contracts.md §7; architecture_overhaul.md §5, addition 1).

Three code paths fail it today (d2a08834):
- a barred door admits only holders of `access` (`world.py` `can_enter`; its docstring cites [[D4-23 Holding is a recognised claim|D4-23]]);
- putting goods into another's store is refused (`verbs.py`), while taking from it is allowed and recorded as theft;
- `say` into a building checks `access` (`run.py:306`).

Each is a behaviour change, to be decided and checked against the reference runs.

### 3. The two redesigns (target.md §21; content owned by 37.2 and 37.4)

- **Claims split three ways** (redesign 2): **possession** is physical (who holds what, where); **custom** is a co-resident group's
  shared belief (society); **a registered claim** is a document, an identity piece (goods with identity, [[QA-40 Whether goods with identity is built as proposed|QA-40]]). Today one global
  `claims` table is read as truth at about 90 call sites in 18 modules. The default draws and the meal are calibrated ([[D2-339 The household book's grammar|D2-339]]), so
  the change is made behind the reference runs and run first as a world option against the null arm.
- **Agreements as speech and acts** (redesign 3): agreements become events both parties saw, paid by deliberate acts, with tallies
  and documents as the reliable record. Today the engine keeps every agreement, shows it each turn and settles goods legs by itself
  (`agreements.py`). This is [[L-106 MAJOR what the engine remembers and settles for agents, and…|L-106]]'s own direction (37.2, 12 Nov, not decided), first as a world option.
- **Order:** goods with identity first (a registered claim, a tally and a key are all pieces). All three change behaviour, so they
  come after the reference runs. The claims code is not touched until [[QA-18 Where the line is for what the engine may know about a society|QA-18]] picks between §18b's part and §18d's line
  (review_8dec.md).

### 4. Laws and compositions ([[QA-16 Whether a law decides only what the society layer holds|QA-16]], [[QA-17 Whether institutions may later define their own named compositions of…|QA-17]], on hold)

Under [[DA-5 People enforce|DA-5]], a law never refuses, taxes or changes a physical act, never moves a good at a distance, and never judges. Under §18d's
line it is text (proclaimed, carved, written, remembered) that reaches the engine only when a person or a household adopts it into
its own book as a habit. Compositions an institution defines ([[QA-17 Whether institutions may later define their own named compositions of…|QA-17]]) would be compositions of book habits, with no loops, checked
when defined, spreading as text; they need row schemas callable at runtime (architecture_overhaul.md §5, addition 2). Which grammar
carries the rules is [[W-86 Households generalised into institutions and laws|W-86]]'s owners' choice, not the architecture's.

### 5. The media a growing society needs ([[LA-1 The media a growing society needs, as world and information features…|LA-1]], deferred)

Marks and provenance; documents with seals; common knowledge through acts at gatherings; holding a person; signals at a distance.
All are world features and mind content, never society-layer state. No reputation, legitimacy or trust meters. Each belongs to its
area's owner.

## Why

- spec/world/holding.md already says physics never refuses for want of a right; the code does not hold it.
- Society as an experimental variable on the same land, people and seed is likely the largest research payoff of the split.
- Institutions and trade ([[W-86 Households generalised into institutions and laws|W-86]], [[W-89 Trade between villages markets, carriage, what flows where|W-89]]) were the one deferred thread that did not fit the parts (target.md §16).
- Zach, 7 Dec: "my main concern is not wanting the institutional layer to overreach."

## Alternatives considered

- **A restraint port** (an institution's rule refusing its own members' acts, as [[D4-23 Holding is a recognised claim|D4-23]] and holding.md had): rejected by [[DA-5 People enforce|DA-5]].
- **Cybertron 1's law as Python on the chokepoint's hooks:** it moved goods at a distance and needed the Board, the Fixer and gas,
  which were gamed (target.md §18c). Kept possible only as an experiment arm (law.md).
- **§18c's table of what a law may decide** (membership, offices, registers, obligations, defaults, duties, procedure,
  publication): by §18d's tests, much of it is record-keeping done for free. Kept only as a step in the exploration.
- **Coarse societies run as rates elsewhere:** ruled out for now ([[DA-6 No abstracted societies run elsewhere in a world, for now|DA-6]]).

## Open questions

- [[QA-18 Where the line is for what the engine may know about a society|QA-18]]: where the line is for what the engine may know (no default; open for Zach's exploration).
- [[QA-10 Whether society is its own thin part between the world rules and the…|QA-10]]: society as its own thin part with four ports (on hold for [[QA-18 Where the line is for what the engine may know about a society|QA-18]]).
- [[QA-16 Whether a law decides only what the society layer holds|QA-16]]: what a law may decide, the test, and the three paths that fail it (on hold).
- [[QA-17 Whether institutions may later define their own named compositions of…|QA-17]]: compositions institutions define (on hold).
- From the 8 Dec review: a co-resident shared belief hides disagreement inside a group; keys for barred doors need seeding and an
  inside latch (with [[WA-1 Goods with identity|WA-1]]).
- [[CA-1 specworldholding.md|CA-1]]: holding.md and spec/institutions still give institutions a refusal; 37.4 to rewrite to [[DA-5 People enforce|DA-5]].
- [[QA-56 Whether D4-34's 'claims, hosting, offers and agreements as records'…|QA-56]]: the split of claims and agreements as speech and acts changes [[D4-34 Rebuild the M1 engine on the designed general core|D4-34]] ("households, claims, hosting, offers and agreements
  as records", spec/core/architecture.md, 37.4's), which no document flagged; 37.4 to propose the amendment with wave 8's design.
- Carried from target.md §18c (8 Dec comparison): society's defaults bind only members, and each person is shown them and can act
  otherwise.

## Affects

spec/world/holding.md, spec/institutions/ (37.4's); spec/economy/agreements.md (37.2's); `world.py`, `here.py`, `book.py`,
`agreements.py`, `life.py`, `night.py`, `verbs.py`, `run.py`; the world file's `society` section.

## History

- 8 Dec 2026: accepted in part: [[DA-17 Society is separate from physics|DA-17]] (Society is separate from physics: [[D4-34 Rebuild the M1 engine on the designed general core|D4-34]]'s 'households, claims, hosting, offers a).
- **7 Dec 2026:** explored as target.md §18 (the split), §18b (the layer in the engine), §18c (what a law may decide, against
  Cybertron 1), §18d (what the engine may know), §18e (media a growing society needs). [[DA-5 People enforce|DA-5]] decided ("People enforce."). Asks [[QA-10 Whether society is its own thin part between the world rules and the…|QA-10]],
  [[QA-15 Whether an institution's rule may make the engine refuse its own…|QA-15]] (closed by [[DA-5 People enforce|DA-5]]), [[QA-16 Whether a law decides only what the society layer holds|QA-16]] to [[QA-18 Where the line is for what the engine may know about a society|QA-18]]; [[LA-1 The media a growing society needs, as world and information features…|LA-1]] deferred; [[CA-1 specworldholding.md|CA-1]] raised.
- **8 Dec 2026:** §18f (levels of abstraction, now architecture_levels.md) and §21 (the society part drawn smaller; ports from five
  to four; redesigns 2 and 3). [[DA-6 No abstracted societies run elsewhere in a world, for now|DA-6]] decided. The outside review (review_8dec.md) added the third failing path (`say` into a
  building) and the hold on the claims code until [[QA-18 Where the line is for what the engine may know about a society|QA-18]].
- **8 Dec 2026:** moved into this file from target.md §18 to §18f and §21, as [[WA-4 The society layer and what the engine may know about a society|WA-4]]'s own proposal at the rewrite ([[OA-8 Write the architecture itself as spec records in specarchitecture|OA-8]]). [[QA-10 Whether society is its own thin part between the world rules and the…|QA-10]]
  rewritten to the four-port, thin part. Nothing in the substance changed.

## Sources

target.md §18 to §18f, §21; review_8dec.md; spec/world/holding.md; law.md; rules_as_norms.md; [[L-106 MAJOR what the engine remembers and settles for agents, and…|L-106]]; [[D4-23 Holding is a recognised claim|D4-23]]; [[DA-5 People enforce|DA-5]]; [[DA-6 No abstracted societies run elsewhere in a world, for now|DA-6]]; the code at
d2a08834 (`world.py` `can_enter`, `run.py:306`).
