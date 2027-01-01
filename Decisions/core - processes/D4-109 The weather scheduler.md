---
id: D4-109
kind: decision
state: live
updated: "2027-01-01"
---

# The weather scheduler (D4-109)

*live · 8 Nov · spec: [[core - processes|core/processes]], [[environment - scheduler|environment/scheduler]]*

## The rule
(proposals/weather_scheduler.md, retrospective): a world with a `climate:` block draws its weather from its seed: an era (climate only: disease and ecology are other systems), the year's anomaly, the day's weather type (after Lamb's types), and local fields correlated between near villages and carried from day to day; physical values at each node with the engine's labels derived; the night, crops, woods, decay and signs read their own place's weather; eras hold through a run unless set to move, at a pace a world sets; without the block the hand-written spells stay (partly replaced by [[D4-111 Every weather query names its place|D4-111]]: [[D4-109 The weather scheduler|D4-109]]'s reference-node default) (partly replaced by [[D2-220 The weather takes each place's climate from the generated land|D2-220]]: the weather reading only a node's height [[[D4-109 The weather scheduler|D4-109]] as built])

## Where it came from
conversation ("weather can vary regionally, no?"; "Should we have a simulated evolving climate?"; "I think diseases and ecology should not be in the same system as weather? anyway, can you build out this base weather scheduler?"; "are we able to change the scale of weather changes to quicker if we want as a parameter?")

## What it replaced
the drawn spells of [[D2-69 The scheduler's layers|D2-69]] (a run of a type is now a spell); [[D2-76 Eras in four families|D2-76]]'s era families, for weather


## Mentioned by
- [[D2-69 The scheduler's layers|The scheduler's layers (D2-69)]]
- [[D2-76 Eras in four families|Eras in four families (D2-76)]]
- [[D2-220 The weather takes each place's climate from the generated land|The weather takes each place's climate from the generated land (D2-220)]]
- [[D4-111 Every weather query names its place|Every weather query names its place (D4-111)]]
- [[Q-29 scheduler.md and the weather scheduler (D4-109)|scheduler.md and the weather scheduler (D4-109) (Q-29)]]
- [[W-16 The engine overhaul|The engine overhaul (W-16)]]
- [[LR-21 Two spec texts behind their rulings|Two spec texts behind their rulings (LR-21)]]
- [[Carcasses, decay and what comes to them|Carcasses, decay and what comes to them]]
- [[Climate from the land|Climate from the land]]
- [[Proposal world generation as one history, with pins met in the loop|Proposal: world generation as one history, with pins met in the loop]]
- [[The hunt over time, and what briefs 1 to 3 left build brief 4|The hunt over time, and what briefs 1 to 3 left: build brief 4]]
- [[Proposal ecology designed from the node outward|Proposal: ecology designed from the node outward]]
- [[River and water the runs, the weir, the mill, salt and what lives by…|River and water: the runs, the weir, the mill, salt and what lives by…]]
- [[Every optional setting is answered by every world, never silently…|Every optional setting is answered by every world, never silently…]]
- [[Damage to shelter in levels, by structure and weather; camps as…|Damage to shelter in levels, by structure and weather; camps as…]]
- [[Proposal the weather scheduler (eras, years, daily types, weather…|Proposal: the weather scheduler (eras, years, daily types, weather…]]
- [[Raiders, displacement and set works what every village meets|Raiders, displacement and set works: what every village meets]]
- [[Proposal wild systems, layered kinds that people can learn to read|Proposal: wild systems, layered kinds that people can learn to read]]
- [[The declared process model|The declared process model]]
- [[The scheduler external change|The scheduler: external change]]
- [[02zp · Ecosystems that interact a deep dive, with models on…|02zp · Ecosystems that interact: a deep dive, with models on…]]
- [[02zzl the environment as the engine runs it, and as the generator…|02zzl: the environment as the engine runs it, and as the generator…]]
- [[02zzn the water half of the environment, prototyped on the river…|02zzn: the water half of the environment, prototyped on the river…]]
- [[02zzo the weather across conditions, and what the engine leaves…|02zzo: the weather across conditions, and what the engine leaves…]]
- [[02zzt the calibration suite, its first results, and the generator…|02zzt: the calibration suite, its first results, and the generator…]]
- *and 4 index or audit notes*
