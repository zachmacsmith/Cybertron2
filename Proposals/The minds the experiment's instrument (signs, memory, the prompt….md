---
id: docs/cybertron2/proposals/architecture_minds.md
kind: proposal
updated: "2026-12-08"
---
# The minds: the experiment's instrument (signs, memory, the prompt, the interface, the resolver)

*proposal · discussion (8 Dec, OA-8). Open: QA-2, QA-8, QA-28, QA-38. · `docs/cybertron2/proposals/architecture_minds.md`*

> minds: what a person sees, one memory interface, one view and one parse for model, bot and person


**Status:** discussion (8 Dec 2026). Decided beneath it: [[D4-35 Everything happens in a place|D4-35]] (agent-facing code reads only `Here` and `Mind`), [[D2-350 Every act and every technique a person can take is registered with…|D2-350]], [[D2-337 Standing rules are written in a stated grammar the prompt gives in…|D2-337]],
[[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]], [[DA-10 The peoples world w4 and the multi-model runs world move to the core…|DA-10]] (spec/architecture/minds.md).
**Owner:** arch ([[W-112 Priority thread b|W-112]]), for the boundary. The prompt, perception and memory code are 37.4's; the interface is 37.2's ([[W-109 The prompt's interface restored|W-109]]);
the senses guide is docs/cybertron2/guides/senses.md.
**Thread:** [[W-112 Priority thread b|W-112]]. Part 4 of [architecture_overhaul.md](architecture_overhaul.md).

## Summary

Everything an agent reads is an experimental stimulus: a change to a sign's words, a prompt line or the parse changes what is being
measured. So the minds are their own part, not the kernel (target.md §15 item 2): signs and the noticing rule, memory, the prompt,
the interface registry, the resolver and the parse. They read the world and society through queries, write only the mind tables,
are snapshot-tested, and carry a version recorded per run.

## The proposal

1. **One boundary.** The minds part imports the kernel and the queries of the world rules and society. Features never import it.
   Features register sign rows and prompt lines into registries the minds read; where those registries live is knot 1 of
   architecture_overhaul.md §2 (recommended: in the kernel, with minds owning the noticing rule and rendering).
2. **The gateway holds.** `Here`, which protects what a person may know ([[D4-35 Everything happens in a place|D4-35]]), is reached around 73 times outside `here.py`
   (d2a08834). A counter of them may only fall (architecture_kernel.md §4).
3. **Signs by name** ([[QA-2 Whether conditions that another system reads|QA-2]]). Every sign row gets a stable name; sign rows today are identified by position and dropped without a
   word when a condition raises (target.md §1.2). Shared conditions (the book's "seen" rules, the founders' lines, pulses, landmark
   trouble) become named predicates in a registry, each declaring what it reads and its words. The book then matches names, not words
   ("few fish rising" no longer fires a rule on "the river rising"). No combinator grammar unless names prove too few. The senses
   guide governs what a sign may be.
4. **One memory interface** ([[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]]). `record(person, kind, entry)`, `recall(person, kind, query)`, `forget(...)`, with entry kinds
   that features register, journaled. Physics never reads a mind; what it needs from one (practice, familiarity, landmarks crossed)
   is a mechanism with its own state. Today the mind is written outside the chokepoint from 13 modules and read by `roads` and
   `things` (d2a08834). Who calls `record` is knot 2 of architecture_overhaul.md §2. It is also where [[L-106 MAJOR what the engine remembers and settles for agents, and…|L-106]]'s agent-controlled memory
   would be built: behind one interface, the store can change without touching callers.
5. **The interface and the resolver.** Every act and technique is registered with its required descriptions ([[D2-350 Every act and every technique a person can take is registered with…|D2-350]]); the
   interface is rendered from data ([[D2-353 Everything new in the engine is built within the agreed architecture…|D2-353]]); the engine reads a reply's fields, never its words ([[D2-337 Standing rules are written in a stated grammar the prompt gives in…|D2-337]]). One resolver maps names in
   replies to referents (a person, a building, a parcel, a good, a craft, a set, an act's face, an option) through `aliases` on rows,
   and the load check fails a world where two names the resolver can reach collide (the hunting method `drive` against the herd act
   `drive`, [[Q-109 The hunting method 'drive'|Q-109]]).
6. **The reply schema.** Whether it is held fixed for a whole stretch, with names as free text checked by the verbs, is [[QA-28 Whether the reply schema is held fixed for a whole stretch|QA-28]] (it
   changes the stimulus, so it needs an arm; the code is 37.4's). A schema that changes mid-stretch restarts the conversation at the
   price of a start (review_8dec.md part 2: 9 to 12% of a run's cost).
7. **The instrument's version.** What agents read (the prompt's frame and lines, sign words, the interface, the parse) is versioned
   as a unit and recorded per run, with prompt snapshots as its test ([[WR-1 Record-keeping to enforcement redesign|WR-1]] runs them). Whether this joins the experiment's own layer
   is [[QA-39 Whether the experiment becomes its own layer|QA-39]] (architecture_harness.md).
8. **One prompt path.** Every world now uses the core prompt and record learning ([[DA-10 The peoples world w4 and the multi-model runs world move to the core…|DA-10]]); the evening, tags and the beliefs view are
   always on (pull request 20, 8 Dec). The minds part has one path to snapshot, not several.
9. **Players speak the minds' language.** A model, a bot and a person get the same view and reply through the same parse, behind the
   day's player port ([[QA-8 Whether the players and readers keep two contracts|QA-8]]; architecture_day.md). Levels of behaviour are in architecture_levels.md.

## Why

- Ordinary software does not treat its interface text as a variable under test; this engine must (target.md §20).
- Physics reading minds, and minds written from everywhere, couple the stimulus to the world's code (target.md §19).
- The book matched words in sign text because signs had no names (C §1), which fired rules falsely.

## Alternatives considered

- **Minds in the kernel** (target.md draft 1): then any kernel change risks the stimulus, and minds' edits risk the spine.
- **A condition grammar with combinators first** (target.md §2): cut by §15 item 9 to names first.
- **Lambdas in every sign row:** fluid, but nothing else can read them and the load check cannot see inside them.

## Open questions

[[QA-1 Whether the engine is split into six parts, each importing only the…|QA-1]] (minds as a part); [[QA-2 Whether conditions that another system reads|QA-2]] (stable names, named predicates); [[QA-38 Whether a person's mind is written and read only through one memory…|QA-38]] (the memory interface); [[QA-28 Whether the reply schema is held fixed for a whole stretch|QA-28]] (a schema held for a stretch);
[[QA-39 Whether the experiment becomes its own layer|QA-39]] (the instrument's version in the experiment's layer); [[QA-8 Whether the players and readers keep two contracts|QA-8]] (players and the parse); knots 1 and 2 of architecture_overhaul.md
§2. Noticing within the day ([[L-176 Noticing in parts of the day, so what is seen at mid-morning can…|L-176]]) waits on the timeline ([[QA-20 Whether time within a day goes into the target and its build order as…|QA-20]]).

## Affects

spec/information/ (37.4's: perception, memory, speech); spec/agents/; `signs.py`, `perceive.py`, `memory.py`, `converse.py`,
`prompt.py`, `core.py`, `view.py`, `iface.py`, `shapes.py`, `tags.py`, `here.py`; `book.py`'s seen rules.

## History

- **8 Dec 2026:** written from target.md §1.2, §2, §14 item 3, §15 items 2 and 9, §16 (signs, named predicates), §17 (the words
  agents read), §19 (the memory encapsulation) and §20, with [[DA-10 The peoples world w4 and the multi-model runs world move to the core…|DA-10]] and pull request 20, as part of the rewrite ([[OA-8 Write the architecture itself as spec records in specarchitecture|OA-8]]). Counts taken on
  main at d2a08834.

## Sources

target.md §1, §2, §14 to §17, §19, §20; contracts.md §3; review_8dec.md part 2; legacy_paths.md; the senses guide; [[L-106 MAJOR what the engine remembers and settles for agents, and…|L-106]]; the code
at d2a08834.
