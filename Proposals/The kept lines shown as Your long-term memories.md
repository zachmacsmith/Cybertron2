---
id: docs/cybertron2/proposals/long_term_memories_heading.md
kind: proposal
updated: "2026-12-08"
---
# The kept lines shown as "Your long-term memories"

*proposal · retrospective, accepted: D5-28 · `docs/cybertron2/proposals/long_term_memories_heading.md`*

> The lines a person keeps word for word ([[D4-64 Lines kept for good, passed on through care, replacing customs|D4-64]]) are shown under "## Your long-term memories" at every opening and in the memory request ("## Your long-term memories (3 of 5 places)"), and the request's question opens "Your long-term memories: what you want to remember for good ...". Before, all three


**Status:** retrospective, accepted: [[D5-28 The lines a person keeps word for word|D5-28]]
**Owner:** bench

## Summary

The lines a person keeps word for word ([[D4-64 Lines kept for good, passed on through care, replacing customs|D4-64]]) are shown under "## Your long-term memories" at every opening and in the memory
request ("## Your long-term memories (3 of 5 places)"), and the request's question opens "Your long-term memories: what you want to
remember for good ...". Before, all three said "Kept for good". Only the words changed: the lines, their places, how they are kept,
dropped and passed on are as before.

## The proposal

Built at Zach's request (3 Dec 2026), in `cybertron2/engine/prompt.py` (the opening's heading) and `cybertron2/engine/memory.py` (the
request's heading and `KEPT_ASK`); tests `test_cybertron2_kept.py` and `test_cybertron2_evening.py` follow the new words.

## Why

Zach (3 Dec): "can we change the wording of 'kept for good' to something like 'your long-term memories' bc maybe they don't realize
they need to pass on to children?" The worry: "kept for good" may read as kept safe whatever happens, when the lines die with the
person unless passed to a child in care (the care act's `pass`, life.care_gifts) or told to others.

## Alternatives considered

- Leave the heading and add one sentence to the request saying the lines die with the person unless passed on in care. More direct
  for the worry Zach names; it also steers (wording leads acts: 37_growth/02zzzj_steering), so it is asked of Zach, not built.
- A heading naming inheritance ("What you would pass on"): narrower than what the lines are for.

## Open questions

- Whether to add the passing-on sentence (asked of Zach, 3 Dec).
- Runs before this change showed "Kept for good"; a comparison across the change should note the wording.
- The spec (spec/information/memory.md, 37.4's) still says "Kept for good": its owner is asked to update the words (OPEN).

## Affects

The prompt of every run from 3 Dec; nothing in the state or the records of runs already made.

## History

- 3 Dec 2026: accepted in part: [[D5-28 The lines a person keeps word for word|D5-28]] (The lines a person keeps word for word ([[D4-64 Lines kept for good, passed on through care, replacing customs|D4-64]]) are shown and asked for under the).
- 3 Dec 2026: built at Zach's request and written up as retrospective (bench).

## Sources

Conversation, 3 Dec 2026; [[D4-64 Lines kept for good, passed on through care, replacing customs|D4-64]]; spec/information/memory.md "Kept for good".
