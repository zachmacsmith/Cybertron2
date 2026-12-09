---
id: D2-229
kind: decision
state: live
updated: "2026-11-20"
---

# One fish stock per water body (D2-229)

*live · 17 Nov · spec: [[core - world_schema|core/world_schema]], [[environment - land|environment/land]]*

## The rule
a lake's resident fish are one stock, sized by the whole lake and fished from every water parcel on it, and the wild layer's fish in its areas are the same stock; a river's resident fish are one stock per reach ([[D2-222 The environment's places|D2-222]]); the generator writes the water bodies (lakes and reaches: id, area, the areas and parcels on each) and tags each water parcel with its body; the engine holds the stock on the body; a very large lake may later be split into basins

## Where it came from
conversation (17 Nov: "The stock should not just be for the parcel, it should be for the lake?"; to 37.2's design (OPEN [[Q-59 One fish stock per water body|Q-59]]): "yes")

## What it replaced
a stock on each water parcel, sized by the lake within the village's own land ([[D4-120 A lake's fish by its size|D4-120]] as built)


## Mentioned by
- [[D4-120 A lake's fish by its size|A lake's fish by its size (D4-120)]]
- [[Q-59 One fish stock per water body|One fish stock per water body (Q-59)]]
- [[W-53 Floodplains in the generator|Floodplains in the generator (W-53)]]
- [[W-56 One fish stock per water body, the engine half|One fish stock per water body, the engine half (W-56)]]
- [[L-116 The wild layer's fish and a water body, two ways|The wild layer's fish and a water body, two ways (L-116)]]
- [[Luck in the catch, a lake's fish by its size, and a fishing household|Luck in the catch, a lake's fish by its size, and a fishing household]]
- [[A model to each household in the runs world|A model to each household in the runs world]]
- [[Five monoculture worlds for 200-day runs|Five monoculture worlds for 200-day runs]]
- [[Monocultural benchmark worlds small founders, large land, long runs|Monocultural benchmark worlds: small founders, large land, long runs]]
- [[Records and workflow how the documents, the scripts and git carry…|Records and workflow: how the documents, the scripts and git carry…]]
- [[A signs pass after the lake runs (17 Nov)|A signs pass after the lake runs (17 Nov)]]
- [[U10. Tanning and pollution bark, lime from ash, the tan pits…|U10. Tanning and pollution: bark, lime from ash, the tan pits…]]
- [[U1. Water and wild stocks the shallows by water type, the runs, the…|U1. Water and wild stocks: the shallows by water type, the runs, the…]]
- [[Proposal a world as a built artefact what a world is, how it is…|Proposal: a world as a built artefact: what a world is, how it is…]]
- [[Proposal the world format and its schema|Proposal: the world format and its schema]]
- [[The world record's shape and its version|The world record's shape and its version]]
- [[The land and its stocks|The land and its stocks]]
- [[02zzq the records and the workflow as they are, and how Zach works…|02zzq: the records and the workflow as they are, and how Zach works…]]
- [[02zzz2 every state of the water, and what of it reaches a person|02zzz2: every state of the water, and what of it reaches a person]]
- [[By-products, multistage chains, substitutes, and how the ladders meet…|By-products, multistage chains, substitutes, and how the ladders meet…]]
- [[The fishing ladder techniques, gear, works and the water's stocks|The fishing ladder: techniques, gear, works and the water's stocks]]
- [[Design wave part 3b, taking set and tend, snares, the weir, nets…|Design wave part 3b, taking: set and tend, snares, the weir, nets…]]
- [[Signs survey every mechanism's signs, by sense and by the way a…|Signs survey: every mechanism's signs, by sense and by the way a…]]
- [[Brief the waters calibrated across many generated environments…|Brief: the waters calibrated across many generated environments…]]
- [[The waters' mechanisms general, or fitted to the test worlds…|The waters' mechanisms: general, or fitted to the test worlds?…]]
- [[The waters swept across 51 generated environments (W-108, agent A)|The waters swept across 51 generated environments (W-108, agent A)]]
- [[Survey A the world's physics against the patterns (W-110)|Survey A: the world's physics against the patterns (W-110)]]
- [[02zzzo the prototype's results (7 Dec 2026)|02zzzo: the prototype's results (7 Dec 2026)]]
- [[01 The world format the built world on disk, field by field|01: The world format: the built world on disk, field by field]]
- [[04 Land, features, climate and settlement (the land and place layers)|04: Land, features, climate and settlement (the land and place layers)]]
- [[06 The ecology stage at day 0, and the engine's side load as a…|06: The ecology stage at day 0, and the engine's side: load as a…]]
- [[07 The build plan (the integration of 01 to 06)|07: The build plan (the integration of 01 to 06)]]
- [[The generator's stages as data what each computes, in what form, and…|The generator's stages as data: what each computes, in what form, and…]]
- [[03 failures that trace, or may trace, to how a world is stored…|03: failures that trace, or may trace, to how a world is stored…]]
- [[03 (Opus) failures that trace, or may trace, to how a world is…|03 (Opus): failures that trace, or may trace, to how a world is…]]
- [[world_schema.md as it stood before the rewrite of 9 Dec (drafts 1 to…|world_schema.md as it stood before the rewrite of 9 Dec (drafts 1 to…]]
- [[38.76 One fish stock per water body, the engine half (D2-229), as…|38.76: One fish stock per water body, the engine half (D2-229), as…]]
- *and 9 index or audit notes*
