---
id: DA-2
kind: decision
state: live
updated: "2026-12-06"
---

# Analyses (the capacity model, the gate check) hold no physics of… (DA-2)

*live · 6 Dec · spec: [[architecture - satellites|architecture/satellites]]*

## The rule
**Analyses (the capacity model, the gate check) hold no physics of their own: they read the world file and the registries and call the engine's own functions; where the engine's behaviour is inline in a procedure, it is made a function both call.**

## Where it came from
conversation (6 Dec: "Zach, 6 Dec: "I agree that the generation should be a pipeline of stages. And that analyses don't hold their own physics."")


## Linked
- parent: [[W-112 Priority thread b|Priority thread b (W-112)]]


## Mentioned by
- [[QA-8 Whether the systems around the engine|Whether the systems around the engine (QA-8)]]
- [[QA-35 Whether the architecture overhaul Zach opened on 24 Nov|Whether the architecture overhaul Zach opened on 24 Nov (QA-35)]]
- [[CR-1 Package cut and gate placement conflict between generator redesign|Package cut and gate placement conflict between generator redesign (CR-1)]]
- [[The systems around the engine|The systems around the engine]]
- [[08 Independent design critique of the generator redesign package…|08: Independent design critique of the generator redesign package…]]
- [[09 The integrator's answer to the critique (08)|09: The integrator's answer to the critique (08)]]
- *and 1 index or audit notes*
