---
id: docs/cybertron2/proposals/mind_and_body.md
kind: proposal
updated: "2027-01-02"
---
# Proposal: mind and body, two systems with a narrow door between them

*proposal · discussion (2 Jan) · `docs/cybertron2/proposals/mind_and_body.md`*

> mind and body as two closed systems with one narrow door: senses in, intentions out through the body; animals share the body and have a simpler decider


**Status:** discussion (2 Jan 2027); mind and body both pinned to the overhaul by Zach ([[LF-5 The mind as its own system, closed inside as the body is, with one…|LF-5]], [[LR-14 Each person's body state gets one owner and one interface, as the…|LR-14]]), the design itself undecided. Only the words quoted from Zach are his; the rest is the review session's.
**Owner:** none yet (arch the natural owner, [[W-112 Priority thread b|W-112]]).
**Builds on, and must not replace:** [architecture_overhaul.md](architecture_overhaul.md) section 6 (8 Dec; [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]], [[DA-15 Shelter is a need in the needs table|DA-15]], [[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]]), which already designs the person as
where they are, the mind and the body. This file was first written without comparing the two; the comparison is below.
**Extends:** [world_skeleton.md](world_skeleton.md) section 11 (the body) and [architecture_minds.md](architecture_minds.md) (the minds part).

## Summary

A living thing has a body and may have a mind. Each keeps its own state and is closed inside. The mind never touches the world: everything
reaches it through senses, and everything it does leaves as an intention the body tries to carry out. Mind is worth treating as one
boundary, but not as one mechanism: it has a store, a filter on the senses, and a decider, and the decider is what differs between a
person and a cow.

## What Zach asked (2 Jan)

"also mind should be its own system as well that interfaces. in a simialr way ... Should mind interface with the world at all or just body?
I guess mind has senses as inputs, which I imagine should be a clean interface ... is anything else felt from internal body states? I guess
mind would have components? memory, skills, senses, etc. I think animals should share the same body system. Should they also have a mind
system? Or something different? Irdecision making something that lives in the mind? ... I wodnerif htere would betimeswhere they would make
decisions, and it goes through the body and doesn't work? ... I do think the internal minds / behaviors is osmething that would differ
between different animals ... Should mind and body be two systems that have htier owncondtions that can differ separately and only affect
eacho ther through some shared itnerface ... or is mind not one thing and treating it as such is a confusion? Mark this down and consdier"

## The proposal

**1. The path of a day.**

```
world --signs--> body's senses --what got through--> mind: notices, remembers, decides
                 body ----------what it feels-----> mind
world <--act---- body: tries <-------intention----- mind
```

**2. What crosses between mind and body.**

| Way | What |
|---|---|
| body to mind | signs its senses let through; what it feels (hungry, hurt, tired); how clear-headed it is; how the last attempt went |
| mind to body | what it means to do, in what order, and how hard to push |

Nothing else crosses. Neither reads the other's conditions. `clear-headed` is one amount the body works out (sleep, fever, hunger, drink) and
the mind uses without knowing why.

**3. Everything the mind learns comes as a sense, outward or inward.** Being told something and reading are heard and seen. What the body feels is
an inward sense: hunger, pain, tiredness and cravings (Zach, 2 Jan, of cravings: "I think cravings would come through as senses?", spelling
corrected). So the mind has one kind of input, and a feature that adds something felt adds a row to the same list as one that adds something
seen. An inward sense states what the body feels and how strongly; it never says what to do or what emotion it is. `Clear-headed` is the one
thing that is not a sense: it changes how well the others are noticed, and the person may not know.

**4. The mind's parts.**

| Part | Holds | Who has it |
|---|---|---|
| store | memories, places and people known, notes, names | people; a little for animals (what scared it, where it fed) |
| skill | what one has learned to do | people; animals if a feature needs it |
| filter | of what got through, what is noticed, by attention and knowledge | people |
| decider | turns all this into intentions | a model, a bot, a human player, or a kind's rules |

**5. A decision can fail in three places, and they stay apart.**

| Where | Example | Whose |
|---|---|---|
| the mind had it wrong | it remembers a full store that is empty | mind |
| the body could not | too tired, arm broken, asleep | body |
| the world would not | the door is barred | world |

The record of an act says which, in the act's result ([[LF-4 An act returns a result|LF-4]]).

**6. Altered minds change what goes in, never the choice.** Dementia loses or muddles the store. A hallucination is a sense line with nothing
behind it. Delirium lowers clear-headedness. The engine does not rewrite a decision and does not tell a person what emotion it has. Two
things this would need: a false line marked false in the run's record, and an exception to the senses guide, which says every sign is grounded
in state. And a model keeps its conversation for a stretch of days (`converse.py`), so wiping the store does not make it forget until the
conversation restarts.

**7. Conditions of the mind.** For people, few: only what changes the store, the filter or what goes in. No "sad: 0.7": the mood of a person is the
model's own. For animals, more (wary, used to a scare), because no model holds them.

**8. Animals** (read with [[D2-203 Each wild kind's behaviour is designed first, then built as a module…|D2-203]], in the comparison) share the body system. They have a mind with the same door and a different decider: rows each kind declares, of what draws or drives
it, when (state, season, time, weather), how strongly, and what it learns. A group decides as one. An animal's decider may read the true
state of the land within a stated reach, in place of the whole machinery of signs. Three things have no mind: a plant, an infant (others act for it), and
wildlife kept only as numbers.

**9. Skill** (settled by [[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]] in substance; see the comparison). Zach lists it in the mind. His yes of 27 Dec ([[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]]) was to "physics never reads a mind, and what it needs from
one (practice ...) becomes state of its own". Recommended: skill belongs to the mind's side but is asked for through one question at the act, "how
well can this person do this?", which joins skill with what the body can do today. What a person believes of their own skill is separate.

**10. What the overhaul builds, and what waits** (recommended).

| In the overhaul | Later |
|---|---|
| the door: senses outward and inward, intentions, clear-headedness | dementia, hallucination, delirium, drink and dependence |
| one home for skill, and one question asked of it | the mind affecting the body other than by intention |
| `perceive.relevance` parted into what the body lets through and what the mind notices | agent-controlled memory ([[L-106 MAJOR what the engine remembers and settles for agents, and…|L-106]], already the version after) |
| what the body feels written once, for the prompt, the view and the day's lines | |
| herds deciding by rows, as wild kinds do | |

The body's edge and the mind's door are designed together, since each is half of the other. What an agent reads should not change by accident
while this is built: prompt snapshots before and after, and any changed words shown to Zach.

## Compared with what was already designed (added 2 Jan, when Zach asked)

Zach, 8 Dec: "as well as separating mind, should we separate body of the character, for when we maybe introduce sickness, different
interconnected stages of health, that might have their own signs etc.? (both felt by themselves and shown to others?)".

| Point | Earlier | Here | Which holds |
|---|---|---|---|
| body apart from the person, as the mind is | decided ([[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]]) | said again | [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]] |
| who may read the body | three reads: felt lines to oneself, signs to others, full state to analyses ([[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]]) | "nothing outside asks which condition", analyses forgotten | [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]]; the rule here is for play, and analyses read everything |
| no feelings a person did not choose | decided ([[D4-72 No sign asserts an act or a feeling the person did not choose|D4-72]]) | said again | [[D4-72 No sign asserts an act or a feeling the person did not choose|D4-72]] |
| physics never reads a mind; practice is state of its own | Zach's yes to [[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]] | skill "in the mind" | [[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]]: skill is its own record, and an act asks it one question. Calling it part of the mind is only a name |
| a need's shortfall | a condition, or a modifier, as shelter's is ([[DA-15 Shelter is a need in the needs table|DA-15]]) | conditions only | [[DA-15 Shelter is a need in the needs table|DA-15]] |
| how conditions affect each other | each row names its links: hunger raises an illness's odds (section 6, not decided) | through a few shared amounts, never by name | **shared amounts**, a named link only where really needed ([[DF-2 A body's conditions affect each other through a few shared amounts|DF-2]], Zach, 2 Jan) |
| what reaches the mind from the body | felt lines and signs only (section 6) | the same, and clear-headedness | the addition is new and open. Zach's list of 23 Oct already had it in part: a wound or exhaustion lowers all noticing (senses.md section 1) |
| how a disease travels | contact between bodies as a layer of the world ([[QA-47 Whether the world's spreading systems|QA-47]], open) | the world's, arriving as an exposure | agree |
| order of building | fields moved (wave 2), needs (wave 4), conditions as rows with time and heat in one calibration (wave 5) | no order | the build plan |
| the mind's parts, where a decision fails, altered minds | not designed | points 4 to 7 | new |
| beasts sharing the body | only their fodder, in the needs table | the whole body (Zach, 2 Jan) | new |
| how an animal's behaviour is made | each wild kind designed first, then a module of its own, which may have its own code, perceives only through the animal interface and acts only through the engine's primitives ([[D2-203 Each wild kind's behaviour is designed first, then built as a module…|D2-203]]) | rows each kind declares | **[[D2-203 Each wild kind's behaviour is designed first, then built as a module…|D2-203]]**: rows where they are enough, a module where a kind needs more; the animal interface is its senses |
| animals deciding, what they learn | a study of wild behaviour with memory, learning and standing toward a village (02zr), partly built | one decider, herds too | 02zr holds more on learning than this file; start from it |
| a body with parts (a leg, an arm) | noted as left out (phase_comparison.md, left-out 3) | not mentioned | open |

**Already built on the overhaul branch:** `owners/body.py` (a person's body fields written in one place) and `minds.py`. Not built: reads of the body through its
three ways, needs beyond food, conditions as rows. The mind also still sits in two places: its store, and eight fields on the person's record (notes,
tomorrow's plan, interests and others; the world map's `mind` type).

## Is "mind" one thing?

As a boundary, yes: nearly everything inside is private to one person, arrives one way and leaves one way. As a mechanism, no: a body can
have one step that every condition goes through, and a mind cannot, since remembering, noticing and choosing are different kinds of work. For
people the most important part, the choosing, is not in the engine at all. The confusion to avoid is building a second body: a list of mental
conditions stepped each night.

## What exists now (the overhaul branch, 115e6968d)

| Piece | State |
|---|---|
| the store | one owner, `minds.py`, with eight declared keys; a few modules still reach into it directly |
| skill | `w.s["know"]`, a second store, read directly from about 14 modules, the acts of physics among them |
| what a person may see | `Here` and `Mind` ([[D4-34 Rebuild the M1 engine on the designed general core|D4-34]]); `Here` also hands over facts nobody sensed, such as household stock |
| senses | `perceive.relevance` is one sum of hunger, interests, kinship and danger: body and mind mixed. It orders what was noticed; the chance of noticing comes from the one rule ([[D4-53 Every sign and every event is noticed by the one noticing rule|D4-53]], [[D4-75 Every perceived line about the world comes from the one noticing rule|D4-75]]) |
| what the body feels | written separately in the prompt, the view and the day's lines |
| the decider | already swappable: `day.decide` asks a model, a bot or a human through one call |
| the body's limits | work units fall with hunger, wounds and tiredness (`state.base_units`), never below 1; pushing on costs tomorrow |
| herds | behaviour as code in `herds.py` (`value`, `target`, `wander`) |
| wild kinds | behaviour as rows (`kinds.WHEN`: hungrier, bolder; season; snow), and groups that learn (`habit`, `wary`) |

So the decider for people and the rows for wild animals are the two good halves. Missing are the single door between body and mind, one home for
skill, and herds using rows.

## Tried on paper

| Case | Result |
|---|---|
| a fever | body lowers clear-headedness and work; the mind is not edited |
| dementia | store only, and the limit of point 6 |
| drink | body lowers clear-headedness; nothing in the mind knows of ale |
| a named dog | same body as a wolf, its own rows; knowing its owner is a memory, so an animal's store must be able to hold a person |
| grief | **does not fit as a condition**, and should not: the person learns of the death and the model does the rest |
| fear that keeps one awake | **strains it**: mind affecting body other than by intention. Leave out until a feature needs it |
| habit, or craving for drink | fits, as Zach put it: the body holds the dependence and its timing, the mind gets a felt line of a strength, and the choice stays free. For an animal the same strength is a drive in its rows |

## Alternatives considered

- **One system, a person.** Simplest, and how it was. Every new disease then meets memory, prompts and senses.
- **The mind meets the world directly, beside the body.** Shorter, but sleep, darkness, blindness and fever must each be handled at every sense.
- **Four systems, no "mind"** (memory, skill, senses, decider). Honest about the mechanisms, but gives four doors to guard, not one.
- **Full senses for animals.** Truer, and costs much for behaviour that would look the same.

## Open questions

1. Which shared amounts (that conditions meet through them is decided: [[DF-2 A body's conditions affect each other through a few shared amounts|DF-2]]).
2. Whether any sense line may be false. Recommended: not until a feature needs it, but leave room in the record.
3. How much of what `Here` gives unsensed (one's own household's stock, for one) should stay free. Recommended: keep; one is taken to know one's home.

## Affects

[[LR-14 Each person's body state gets one owner and one interface, as the…|LR-14]] (the body), [[WA-10 A person's needs as a registry|WA-10]] (needs), [[LF-1 Types of thing that enforce what they need|LF-1]] (types of living thing), [[LF-4 An act returns a result|LF-4]] (act results), [[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]], [[QA-45 Whether confinement to Here and Mind is enforced by a check rather…|QA-45]], agent-controlled memory ([[L-106 MAJOR what the engine remembers and settles for agents, and…|L-106]], the version after);
37.4's memory and perception; the senses guide; `minds.py`, `here.py`, `perceive.py`, `knowledge.py`, `owners/body.py`, `features/herding`,
`features/wild`.

## History

- 2 Jan 2027: accepted in part: [[DF-2 A body's conditions affect each other through a few shared amounts|DF-2]] (A body's conditions affect each other through a few shared amounts (strength, re).
- **2 Jan 2027, last:** Zach: "Didn't we already scope stuff about body and mind in the past? Try and find it and compare". It had been, on 8 Dec. Comparison
  added; analyses' full read restored; the skill question withdrawn as already answered; the claim about noticing corrected.
- **2 Jan 2027, later:** Zach pinned mind and body to the overhaul, and held that cravings come as senses. Point 3 widened to inward senses; cravings
  no longer strain the design. Point 10 (what is built now, what waits) added by the review session.
- **2 Jan 2027:** written at Zach's request to mark it down and consider it. He said animals should share the body system. The rest is undecided.

## Sources

The code at 115e6968d; [architecture_minds.md](architecture_minds.md); the senses guide; [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]]; [[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]].
