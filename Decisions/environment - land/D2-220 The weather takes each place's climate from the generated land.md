---
id: D2-220
kind: decision
state: live
updated: "2026-11-20"
---

# The weather takes each place's climate from the generated land (D2-220)

*live · 16 Nov · spec: [[environment - land|environment/land]], [[environment - scheduler|environment/scheduler]]*

## The rule
(proposals/climate_from_land.md): the engine's weather is not independent of the generator; the regional machinery (eras, years, types, storms, local fields) works around each place's own climate as the land holds it (its temperature, its rain a year with shadows and wet fells, the sea's nearness, the prevailing wind); the design is in the proposal (OPEN [[Q-56 How the weather should follow each place's climate from the generated…|Q-56]])

## Where it came from
conversation (16 Nov: "weather should DEFINITELY NOT be independent from the generator"), after docs/review/37_growth/02zzo_weather_conditions.md

## What it replaced
the weather reading only a node's height ([[D4-109 The weather scheduler|D4-109]] as built)


## Mentioned by
- [[D4-109 The weather scheduler|The weather scheduler (D4-109)]]
- [[Q-56 How the weather should follow each place's climate from the generated…|How the weather should follow each place's climate from the generated… (Q-56)]]
- [[W-51 Testing the weather across dry, cold, coastal and mountain worlds…|Testing the weather across dry, cold, coastal and mountain worlds… (W-51)]]
- [[LR-20 Weather made to follow each place's land, then water, cover and fire…|Weather made to follow each place's land, then water, cover and fire… (LR-20)]]
- [[Climate from the land|Climate from the land]]
- [[Proposal a world as a built artefact what a world is, how it is…|Proposal: a world as a built artefact: what a world is, how it is…]]
- [[The land and its stocks|The land and its stocks]]
- [[The scheduler external change|The scheduler: external change]]
- [[02zzo the weather across conditions, and what the engine leaves…|02zzo: the weather across conditions, and what the engine leaves…]]
- [[01 The world format the built world on disk, field by field|01: The world format: the built world on disk, field by field]]
- [[03 The orchestrator the stage contract, keys, cache, repair…|03: The orchestrator: the stage contract, keys, cache, repair…]]
- [[04 Land, features, climate and settlement (the land and place layers)|04: Land, features, climate and settlement (the land and place layers)]]
- [[03 failures that trace, or may trace, to how a world is stored…|03: failures that trace, or may trace, to how a world is stored…]]
- [[03 (Opus) failures that trace, or may trace, to how a world is…|03 (Opus): failures that trace, or may trace, to how a world is…]]
- *and 3 index or audit notes*
