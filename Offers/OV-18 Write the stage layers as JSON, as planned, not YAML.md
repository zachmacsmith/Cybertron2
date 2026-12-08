---
id: OV-18
kind: offer
state: open
updated: "2026-12-08"
---

# Write the stage layers as JSON, as planned, not YAML (OV-18)

*open · c2viz*

## The offer
Zach, 8 Dec: 'Why are we writing layers as yaml? Did we agree that?' Not agreed: the build plan named places.json etc.; I switched to YAML in A4b without asking because one part of a world has number keys (a road's stretches, landgen/roads.py:330), which JSON turns into text. engine/roads.build already reads them with int(k), so text keys work. YAML's own hazards (a key 'on' read as True, already met in statements: world_format.canon) argue for JSON. Small: roads.py, layers.py dump/load, the key guard restored, the layer tests. Waits on Zach's go.

**Zach's answer:** yes (8 Dec): layers as JSON; built


## Linked
- parent: [[WV-8 The lean generator rebuild, built|The lean generator rebuild, built (WV-8)]]


## Mentioned by
- [[WV-8 The lean generator rebuild, built|The lean generator rebuild, built (WV-8)]]
- [[Proposal a world as a built artefact what a world is, how it is…|Proposal: a world as a built artefact: what a world is, how it is…]]
- [[07 The build plan (short)|07: The build plan (short)]]
