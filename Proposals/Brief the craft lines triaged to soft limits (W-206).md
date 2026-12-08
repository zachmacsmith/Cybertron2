---
id: docs/cybertron2/proposals/craft_lines/TRIAGE.md
kind: proposal
updated: "2026-12-08"
---
# Brief: the craft lines triaged to soft limits (W-206)

*proposal · `docs/cybertron2/proposals/craft_lines/TRIAGE.md`*


Zach (28 Nov): "I think you probably gave too much information for the max knowledge levels, no? Especially the everyone knows
ones. Can you go through and triage and see if they can be made more appropriately concise. Maybe nicher ones that only some
people know can have longer in depth knowledge. But overall we should have soft length limits for the different levels."

The first draft (BRIEF.md; `craft_lines_v1.json`) gave every craft up to 25 words at rough and 30 at capable and known. A person
sees about 95 crafts, 70 to 85 of them from the set everyone knows (rows with `basic`), and that set is shown in full, so every level
of it is in every prompt: the craft section went from about 5,000 words to about 13,000.

## Revised by Zach before the triage finished (28 Nov): one description, a version for each level

Zach: "they shouldn't have the lines added on top, they should be replaced. The what it does is not separate, is that not literally
that each of these lines is describing in different levels of detail? ... It should be instead a what it does that varies in length
from the most minimal description gesturing at its use to more in depth details, but I imagine still not that long unless for
niched more complex crafts."

So a craft has **no separate `does`** and no stacked lines. It has **one description in four versions**, `aware`, `rough`, `capable`,
`known`; the prompt shows the person's level's version **in place of** the others, beside the generated recipe in brackets (inputs,
units, odds, life, where: these stay, and are never repeated in the words). Each version stands alone:

- **aware**: a few words gesturing at what it is for ("a basket trap for fish and eels").
- **rough**: what it does, and the one thing a beginner must get right (what it is done with or on; the refusal or waste it meets).
- **capable**: what it does and how it goes better or worse as the engine computes it (tools, wear, the state of the field or beast,
  what comes first or after).
- **known**: the fullest: what it does, how it goes well, and the finer interactions; for a made thing, what it is for and how it
  is used. It restates the use in its own words, since it replaces the others.

## The soft limits (words)

| Version | Everyone knows (`basic`) | Niche (a trade's, learnt) |
|---|---|---|
| aware | 6 | 6 |
| rough | may be "" | 15 |
| capable | may be "" | 25 |
| known | 18 | 35; up to 45 for the complex crafts (weir, mills, smelting, the cures and smokehouse, gill nets, plough) |

Everyone-knows crafts are shown to everyone at known ([[D2-352 Familiarity and the interface|D2-352]]), so their `known` is the one in every prompt: keep it to the point;
`rough` and `capable` may be "" (the known version is used). Soft: go over only where a refusal or a real loss cannot be said
shorter, and say why in `trimmed`.

## How to triage each craft

1. **Keep first** what stops a refusal or a waste (a trap goes in water; reaping green gives fodder, not food; rods are made again,
   not mended), then what the engine makes better or worse (tools, wear, the state of the field or beast).
2. **Cut advice; keep the fact under it.** "Make several", "carry spares", "smoke them the same day", "the angler's first make" go;
   "fresh fish go off within a night or two" may stay. A line states how the thing works, never what to do about it.
3. **Cut what is said elsewhere**: in the craft's `does`, in a lower level, or in the generated recipe (inputs, units, batch, odds,
   life, where, tool multipliers; see BRIEF.md "What the prompt shows now"). The water wheel's "it wants copper and much timber and
   stone" repeats its recipe.
4. **Cut rare asides** for everyone-knows crafts (a heronry, a hard frost's scavengers); niche crafts may keep the finer points at
   known, which is where the depth belongs.
5. **The existing `does`** (`existing_does`, written by the engine's owners) is the starting point for the craft's versions: keep its
   facts in `known` (shortened) unless the craft's `doubts` say it is wrong; there is no separate `does` field any more.
6. **No new claims.** Shorten and reword only; a fact may stay only if the craft's `grounded_in` and `doubts` support it. Where the
   draft described a suspected fault as if it were the design (manuring keeps its dung, the marked ears change nothing), state
   only what the person would see, or leave it out.
7. Fix slips: casing ("slow:" after a full stop in stalk), stray labels, repeated words.

## Style

As BRIEF.md: plain short English, British spelling, a village's words; no numbers the recipe gives, no yields or seasons as facts of
the world, no em dashes, no field names.

## What you write

Your batch's JSON (`/tmp/.../triage_<X>.json`, given in your prompt) holds each craft's first draft with `grounded_in`, `doubts`,
`existing_does` and `label`. Write `docs/cybertron2/proposals/craft_lines/triage_<X>.json`: the same keys, each
`{"shown": true, "aware", "rough", "capable", "known", "grounded_in", "doubts", "trimmed"}` (no `does`), where
`grounded_in` and `doubts` are carried over unchanged and `trimmed` says in a few words what was cut and why (and why any field is
over its limit). Valid JSON, every key present. Change no code, commit nothing. Reply with the word totals per field before and
after, how many fields are over their soft limit and why, and any line you could not shorten without losing a refusal or a loss.
