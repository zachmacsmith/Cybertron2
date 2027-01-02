# Minds: what a person sees and how they reply

## Summary

Agent-facing code sees only where the person is and what they know. A person's interface is rendered from registered data, never
left to their memory. Standing rules are written in a stated grammar. The old prompt and the old learning path are removed
(DA-10). These rules are grouped here by the proposed parts, which are not decided (QA-1).

## Decided

- D4-34 (written in spec/core/architecture.md): agent-facing code sees only Here and Mind.
- D2-353: interface and signs are rendered from data.
- D2-350: every act and technique is shown to each person at the detail their familiarity gives.
- D2-337: standing rules are written in a stated grammar the prompt gives in full.
- DA-10: the peoples world w4 and the multi-model runs world move to the core prompt; the old prompt and the old learning path are
  removed.
- DG-1: The body and the mind are brought behind one interface by named calls for what happens to a body or reaches a mind, with one list of looks for what is plain to see

## Mechanics

- **Code that serves a person sees only Here and Mind** (D4-34).
- **Interface and signs are rendered from data** (D2-353). Each act and technique is shown to each person at the detail their
  familiarity gives. Interface is never left to memory; the world is (D2-350).
- **Standing rules use a grammar the prompt gives in full:** each kind and its fields (rule, goods, to / from / in, qty, by,
  when, unless, words). The engine reads the fields, not the words. 'words' is the person's own sentence, kept and shown beside
  the engine's reading. A rule missing a field is refused, saying which field and its form (D2-337).
- **The peoples world w4 and the multi-model runs world move to the core prompt,** learning as one record, and skills; the old
  prompt and the old learning path are then removed (DA-10).

## Open

- Whether a mind is written and read only through one memory interface (QA-38).
- Whether players and readers keep two contracts: one view and one parse for model, bot and person (QA-8).
- Whether the reply schema is held fixed for a stretch (QA-28).
- Whether conditions the book of signs reads are matched by stable names (QA-2).
- Whether behaviour and recipes may have levels behind one interface (QA-19), and whether those levels stand beside the overhaul
  (QA-24).

*Current as of 8 Dec 2026: D4-34, D2-353, D2-350, D2-337, DA-10.*
