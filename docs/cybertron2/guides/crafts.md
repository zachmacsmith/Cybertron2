# Writing a craft's description

How to write what a person is told about a craft, technique, made thing, building or fitting (any TECHNIQUES row, and any new
one). The rules are Zach's (D5-12, D5-14, 28 Nov); the worked set is `docs/cybertron2/proposals/craft_lines/` (138 crafts,
`core_v2_write.py`).

## What a description is for

A person sees a long list of crafts. A bare name ("basket", "making a harness") tells them nothing about when it matters. The
description is there so they know **why and when to reach for it**: the need it answers and its edge over the alternative.
Zach: "'basket: woven to cheaply increase carrying capacity' means when they are hitting carrying limits they know what to turn to."

## The rules

1. **Say the need it answers and its edge over the alternative.** "a cheap pack basket of withies: you carry 15 kg more on the
   road"; "withies only, a rod takes more fish than a hand line and lasts longer"; "clappers to scare beasts off a field without
   burning firewood". For a made thing, what it is for.
2. **Add only what is needed to do the act**: the act that follows it ("tend them for the catch", "take it down (move)"), that it
   is crew work, a carry figure.
3. **Leave out** conditions and refusals (ice, the wrong ground), losses, wear, depletion, side effects and consequences (another's
   plots, theft, fire risk). These are the person's knowledge: memory, seeded lines, experience, or the refusal when it comes (D5-13).
4. **Comparisons are relative** ("more than", "about twice", "longer", "keeps for weeks"), never amounts or yields: those are the
   world (D5-2). A carry figure is the exception, since carrying is what the thing is for.
5. **One description, a version for each familiarity**, shown in place of the others, never stacked (D5-12):
   - **aware**: names its purpose vaguely ("a better tool", "trapping fish in a river");
   - **rough**: points at it ("a copper tool works faster");
   - **capable**: says the edge ("a copper tool does more than a crude one and lasts longer");
   - **known**: says it plainly and fully ("a copper tool does about twice a crude one's work at felling, and lasts far longer").
   Familiarity is how directly the description points to its purpose and edge.
6. **Crafts everyone knows** (`basic`) are shown at known to everyone: write aware and known only.
7. **Never repeat the generated recipe** (inputs, units, batch, odds, life, where, tool multipliers): it is printed beside the words.
8. **Ceilings, not targets** (words): everyone knows: aware 6, known 14; niche: aware 6, rough 12, capable 16, known 20, or 30 for a
   complex craft (a weir, a mill, smelting, a cure, a gill net, the plough). Most come in well under.
9. **Ground every claim in the code** (the handler, not just the row): an edge the engine does not compute is not an edge. Check
   comparisons against the data (the keeping methods rank dried, salted, hard-cured, smoked, hot-smoked by `ITEMS[...]["spoil"]`).

## The checklist

- Would someone hitting the problem it solves think to reach for it from this line?
- Is every clause either its purpose, its edge, or something the act needs to be done?
- No condition, refusal, loss, wear, consequence, tip or amount?
- Does each level point more directly than the one below, and stand alone?
- Under the ceiling? Checked by `docs/cybertron2/proposals/craft_lines/check.py`.

Current as of 28 Nov 2026 (D5-12, D5-13, D5-14).
