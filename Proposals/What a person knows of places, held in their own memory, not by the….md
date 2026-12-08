---
id: docs/cybertron2/proposals/agent_held_place_knowledge.md
kind: proposal
updated: "2026-12-08"
---
# What a person knows of places, held in their own memory, not by the engine

*proposal · deferred (Zach, 3 Dec: "write up a proposal so that mechanically kept informatio · `docs/cybertron2/proposals/agent_held_place_knowledge.md`*

> Today the engine keeps, for each person, a record of every place they have been (`mind.store["places"]`: its name, how many days from home, the roads from it, a description such as "0 houses; much woodland, much pasture, much meadow, water, much fen", and the names of its buildings, parcels and herd


**Status:** deferred (Zach, 3 Dec: "write up a proposal so that mechanically kept information e.g. about places is left. we will
revisit that")
**Owner:** bench (the area, information/, is 37.4's: its spec is not touched here)

## Summary

Today the engine keeps, for each person, a record of every place they have been (`mind.store["places"]`: its name, how many days
from home, the roads from it, a description such as "0 houses; much woodland, much pasture, much meadow, water, much fen", and the
names of its buildings, parcels and herds), refreshed whenever they are there (perceive.\_update\_known), and shows it in the system
prompt every turn as a map ("- Threeways, 2 days from home (as you saw it on spring day 4): ... Roads lead from it to ..."). The
same holds for people (kin; "as you last saw them"). This proposal moves what a place *holds* out of the engine's record and into
the person's own memory: the engine keeps only what a body would carry without trying (that one has been there, its name, and the
way back), and what one learned there lasts only if one writes it into one's memory or notes, or is told it.

## The proposal

1. **Kept by the engine:** a place's name, that one has been there (and when last), the roads from it one has walked or been told
   of. Names stay known so acts can name them (prompt.\_names; the verbs' name resolution).
2. **No longer kept by the engine:** the place's description, its buildings, parcels and herds as last seen. While one is *there*,
   "Here, as you see it" shows all of it as now (perception, unchanged); once one leaves, it is gone unless remembered.
3. **The map in the system prompt** shows only the names, the days and the ways; what each place holds comes from the person's
   long-term memories, rewritten memory and notes.
4. **On arrival at a new place** (see the open point on arrival signs): what a newcomer notices at first sight should be enough to
   judge it (open land against home, soil, water, people), so there is something worth writing down.
5. **People:** the same split for what one knows of others (their skills, holdings, last seen) is a second step, not this one.

## Why

- Zach (3 Dec): "Ideally most of it should be things that they store themselves in their own memories, rather than things the engine
  stores for them."
- What one knows of the wider world then depends on what one chooses to remember and pass on: exploring, reporting back and
  teaching become things a model does well or badly, and a measured capability (memory and its use), not a free record.
- About three quarters of a turn's text is the engine's (perception and state, rightly), and the system prompt's map is on top of
  that; the place records are the part of it that is memory, not perception (39_monoculture, 3 Dec).

## Alternatives considered

- Keep the record, but only as of the first visit (no refresh): still the engine's memory.
- Keep it, but let it fade (lines dropped after N days unseen): a rule standing in for the person's own forgetting.
- Leave it as is and improve its words (comparisons with home): better signs, but still held for them.

## Open questions

- Whether the roads one has walked stay known without writing them down (a body remembers a way it has walked; proposed yes).
- How much of a household's knowledge of its own home is kept (the home is seen every day: no change needed).
- Whether a weaker model's forgetting makes worlds unplayable for it (to measure: a Haiku arm before and after).
- The arrival view (what a newcomer notices) should be settled first, with the senses guide.

## Affects

perceive.\_update\_known, perceive.place\_record (seeding), prompt.\_map\_lines and system\_prompt, prompt.\_names (names stay);
spec/information/ (37.4's) and the senses guide.

## History

- 3 Dec 2026: written at Zach's request, status deferred ("we will revisit that") (bench).

## Sources

Conversation, 3 Dec 2026; [[D4-35 Everything happens in a place|D4-35]], [[D4-47 Some places start unexplored|D4-47]] (knowing a place only by being there; places found); cybertron2/engine/perceive.py,
prompt.py.
