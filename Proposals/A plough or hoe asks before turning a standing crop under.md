---
id: docs/cybertron2/proposals/plough_asks_before_turning_under.md
kind: proposal
updated: "2027-01-01"
---
# A plough or hoe asks before turning a standing crop under

*proposal · retrospective, accepted: D5-29 (the form is the agent's default; Zach to confirm · `docs/cybertron2/proposals/plough_asks_before_turning_under.md`*

> A plough or hoe never turns a standing crop under unless the person says so with `"method": "turn under"`. Without it, on ground where no unbroken soil is left beside the crop, the work is refused, and the refusal says how to ask. A crop that has visibly failed can still be turned under without aski


**Status:** retrospective, accepted: [[D5-29 A plough or hoe never turns a standing crop under unasked|D5-29]] (the form is the agent's default; Zach to confirm)
**Owner:** bench

## Summary
A plough or hoe never turns a standing crop under unless the person says so with `"method": "turn under"`. Without it, on
ground where no unbroken soil is left beside the crop, the work is refused, and the refusal says how to ask. A crop that has
visibly failed can still be turned under without asking.

## The proposal
- `farm._break(..., under=False)`. With a standing crop, the plough or hoe:
  - turns the crop under when the act asks for it (`under`);
  - otherwise breaks the unbroken ground beside the crop first ([[D5-24 A plough or hoe breaks a field's unbroken ground first|D5-24]]);
  - refuses when no unbroken ground is left, unless the crop has failed and been seen to fail.
- A basic farming modifier `method: turn under` (key `method`, modifies `work:hoe` and `work:plough`) sets `under`.
- The sowing refusal ("reap it, or turn it under with a hoe or plough") now names the modifier.

## Why
Zach, 12 Dec: "can we fix this bug for the bicultural runs, but for all of them on the same day so that it impacts them all
equally?" The fault being fixed was measured in the [[O-230 Measure why the realised seed return in the runs|O-230]] study (`docs/review/40_bicultural/seed_return_findings.md`):
- 68% of all seed sown went into sowings that were later ploughed or hoed under, mostly within 5 days of sowing;
- the same thing happened after [[D5-24 A plough or hoe breaks a field's unbroken ground first|D5-24]], because players plough after sowing "to cover the seed".

Only 23% of the value turned under was seed not yet up. So covering seed in (harrowing) would not have been enough.

## Alternatives considered
- (a) A plough or hoe over seed not yet up covers it in, with no loss. Rejected as the fix: it misses the 77% already up.
- (c) Leave it, and raise the seed ratio. That scales the loss with it.

## Open questions
- Whether Zach wants (a) as well, for the real practice of harrowing seed in.

## Affects
`cybertron2/engine/farm.py` (_break, the sowing refusals), `cybertron2/engine/data.py` (TECHNIQUES `method: turn under`), tests
`test_cybertron2_farm.py`, `test_cybertron2_crop_growth.py`. The Narrowdale run code (`/home/user/mono1/code/1c96643a`) has the
fix from day 46 in both arms.

## History
- 12 Dec: built and recorded ([[D5-29 A plough or hoe never turns a standing crop under unasked|D5-29]]) at Zach's word; offered as [[O-231 Change what a plough or hoe does over seed just sown, before or…|O-231]].

## Sources
[[O-230 Measure why the realised seed return in the runs|O-230]], [[O-231 Change what a plough or hoe does over seed just sown, before or…|O-231]], [[Q-251 Food calibration|Q-251]]; `docs/review/40_bicultural/seed_return_findings.md`.
