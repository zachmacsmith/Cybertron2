---
id: docs/cybertron2/spec/architecture/world_rules.md
kind: spec
updated: "2027-01-02"
---
# The world rules

*spec · `docs/cybertron2/spec/architecture/world_rules.md` · area [[architecture - world_rules|architecture/world_rules]]*

> The world rules are what the world does: acts, techniques, processes and the shared mechanisms they run on. Every act and technique is a registered row with its descriptions. A rule another system needs is a function both call. These rules are grouped here by the proposed parts, which are not decide


## Summary

The world rules are what the world does: acts, techniques, processes and the shared mechanisms they run on. Every act and
technique is a registered row with its descriptions. A rule another system needs is a function both call. These rules are grouped
here by the proposed parts, which are not decided ([[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]]).

## Decided

- [[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]]: features are data on the core's general mechanisms; every registry is checked when it loads.
- [[D2-354 The architecture is a healthy balance, not a strict one|D2-354]]: most of the world is data on general, shared primitives; a system may own its specifics.
- [[D2-350 Every act and every technique a person can take is registered with…|D2-350]]: every act and technique is registered with required descriptions.
- [[D2-356 A technique's name, what it does, what it needs and its working hints…|D2-356]]: a technique's name, what it does, what it needs and its hints are separate fields.
- [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]] (written in satellites.md): where the engine's behaviour is inline in a procedure, it is made a function the engine and
  the analyses both call.
- [[DA-5 People enforce|DA-5]] (written in society.md): no institution's rule makes the engine refuse an act.
- [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]]: The body and a person's needs are part of the architecture overhaul, built by arch (mechanism and contents): the body separated from the person as the mind is, its conditions written only by its own processes and read through felt lines to oneself, signs to others and full state to analyses; needs as a registry the body's conditions and the capacity tool read; 37.2's body threads (health, fatigue and illness [[W-87 Health, fatigue and illness|W-87]]; disease [[L-9 Disease (mortality, the sick, immunity, nursing, a healer)|L-9]]; rest days [[L-157 Rest days, with health, fatigue and illness|L-157]]; strength [[L-168 Strength as an aptitude|L-168]]) move to arch under [[WA-10 A person's needs as a registry|WA-10]]
- [[DA-15 Shelter is a need in the needs table|DA-15]]: Shelter is a need in the needs table: a roof (a house or a camp) meets it. Its shortfall's consequence is, for now, a modifier (today's shelter tables on food's size); later it may feed the body's state directly, apart from food
- [[DF-2 A body's conditions affect each other through a few shared amounts|DF-2]]: A body's conditions affect each other through a few shared amounts (strength, reserves, warmth and the like), not by naming each other; a named link between two conditions is the exception, where it is really needed

## Mechanics

- **Behaviour attaches to declared properties of rows,** never to a thing's name. Every registry is checked when it loads
  ([[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]]).
- **Every act and technique a person can take is registered** with its interface (what it does, how it is said, its arguments and
  every option, its cost) and what it needs. One without them is a build error ([[D2-350 Every act and every technique a person can take is registered with…|D2-350]]).
- **Every act is listed under its shape** on a line of its own, never folded into another act's sentence ([[D2-350 Every act and every technique a person can take is registered with…|D2-350]]).
- **A technique's name, what it does, what it needs and its working hints are separate fields** of its row, rendered together
  where shown. Nothing is encoded in one string and split apart ([[D2-356 A technique's name, what it does, what it needs and its working hints…|D2-356]]).
- **A rule that an analysis also needs is a function** that the engine and the analysis both call ([[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]]).
- **The world rules never refuse an act because an institution's rule forbids it** ([[DA-5 People enforce|DA-5]]).
- **The body is separate from the person, as the mind is:** its conditions are written only by its own processes and read through
  felt lines to the person, signs to others and the full state to analyses ([[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]]).
- **A person's needs are a registry** that the body's conditions and the capacity tool both read; the body and the needs are built by
  arch, mechanism and contents ([[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]]).
- **Shelter is a need,** met by a roof (a house or a camp). Its shortfall is, for now, a modifier: the shelter tables on food's
  size. It may later act on the body's state directly, apart from food ([[DA-15 Shelter is a need in the needs table|DA-15]]).

## Open

- Whether contracts are row schemas checked at load, signatures at registration and one conformance test ([[QA-11 Whether the programme's contracts are expressed as row schemas…|QA-11]]).
- Whether a feature's records are reached only through its declared public interface ([[QA-12 Whether to record as a rule|QA-12]]).
- Whether conditions another system reads are matched by stable names and named predicates ([[QA-2 Whether conditions that another system reads|QA-2]]).
- Whether a mechanism has a lifecycle ([[QA-36 Whether a mechanism has a lifecycle|QA-36]]), and whether the overdue promotions are paced by content ([[QA-4 Whether the overdue promotions|QA-4]]).
- Whether every feature declares a manifest ([[QA-5 Whether every feature declares a manifest|QA-5]]) and the state keys it writes and reads ([[QA-7 Whether each feature declares the state keys it writes and reads…|QA-7]]).

*Current as of 8 Dec 2026: [[D2-350 Every act and every technique a person can take is registered with…|D2-350]], [[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]], [[D2-354 The architecture is a healthy balance, not a strict one|D2-354]], [[D2-356 A technique's name, what it does, what it needs and its working hints…|D2-356]], [[DA-2 Analyses (the capacity model, the gate check) hold no physics of…|DA-2]], [[DA-5 People enforce|DA-5]], [[DA-14 The body and a person's needs are part of the architecture overhaul…|DA-14]], [[DA-15 Shelter is a need in the needs table|DA-15]].*
