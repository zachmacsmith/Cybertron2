---
id: docs/cybertron2/proposals/craft_lines/CORE.md
kind: proposal
updated: "2026-12-08"
---
# Brief: each craft's description, what the act is for (W-207, D5-13)

*proposal · `docs/cybertron2/proposals/craft_lines/CORE.md`*


Zach (28 Nov), on the triaged lines: "I think the description for reaping a crop... green only fodder is knowledge? That is
something they should keep and know. It is not a fact about the interface? Same as reaping another's is seen? ... Those both feel
like weird and maybe unnecessary things to keep on the line. Same with refused on ice overfished waters give less. These feel like
random facts, not more core information about what this act is actually for? The word limit was a limit not a target."

## What a description is ([[D5-12 A craft's description is one 'what it does' in a version for each…|D5-12]], [[D5-13 A craft's description says what the act is for|D5-13]])

One description per craft, in a version for each familiarity (aware, rough, capable, known); the person's level's version is shown
in place of the others, beside the generated recipe in brackets (inputs, units, odds, life, where, tools: never repeated).

A description says **what the act is for**:
- what it works on (a field, a river, a beast, fish, a building);
- what it gives or makes, or what it does to the thing it works on;
- for a made thing, what it is used for;
- how it is used through the interface, where the act needs another to finish it: the act that follows (set traps, then **tend**
  to take the catch; hang on racks, then **move** to take the done lot down); for a crew act, that a crew is named.

A description does **not** say (this is knowledge: memory, seeded lines, experience, or the refusal itself when it comes):
- when it is refused or fails (ice, no crop, the wrong ground);
- what it costs, wears or spoils, or how a place gives out;
- consequences and side effects (green crops give fodder, another's plots, theft, fire risk, the herons leaving);
- tips, comparisons and advice (a rod beats a hand line; make several);
- yields, seasons, places.

## The versions

- **aware**: a few words naming what it is for: "cutting a ripe crop", "a basket trap for fish".
- **known**: the act's purpose said fully and plainly. For most crafts this is one short clause, and that is right.
- **rough**, **capable** (niche crafts only): the same purpose with less of how it is done; for a complex craft (weir, mills,
  smelting, the smokehouse cures, gill nets, plough) known may name its parts and how they work together (a weir's gap and traps,
  a mill's stones and what turns them), still only what it is and does.

## Ceilings (words), not targets

| Version | Everyone knows (`basic`) | Niche |
|---|---|---|
| aware | 6 | 6 |
| rough | "" | 12 |
| capable | "" | 16 |
| known | 14 | 20; 30 for the complex crafts |

Most should come in well under. If a description only reaches its ceiling by listing conditions or consequences, it is too long.

## Examples

- reap, known: "cut a standing crop to bring in its grain or beans" (not: green gives fodder; another's plots are seen).
- angle, known: "fish open water with a hook and line, one fish at a time" (not: refused on ice; overfished waters give less).
- trap in water, known: "set wicker traps in water to fish by night; tend them to take the catch".
- pack, known: "a pack basket: you carry 15 kg more on the road" (a carry figure is what the thing is for, not a recipe number).
- weir, known: "a fish weir of stakes and wattle across a river, built by a crew: shut, its gap turns the runs into its traps;
  sections and footings can be added".

## What you write

From the triaged lines (`craft_lines.json`, the current merge; each craft's `grounded_in` and `doubts` are there), write
`docs/cybertron2/proposals/craft_lines/core_<X>.json` for the crafts named in your prompt: each
`{"shown": true, "aware", "rough", "capable", "known", "grounded_in", "doubts", "cut"}`, carrying `grounded_in` and `doubts`
over unchanged, `cut` saying in a few words what was dropped. Use only facts already grounded there; add none. Plain short English,
British spelling, no em dashes, no field names. Change no code, commit nothing. Reply with word totals per field and any craft
whose purpose you could not say without a condition or consequence.
