---
id: QA-74
kind: ask
state: closed
updated: "2026-12-09"
---

# Whether farming is an installed package with a manifest marked… (QA-74)

*closed, by default (provisional) · arch*

## The question
To answer parcel.claims, farming needs a manifest in INSTALLED. Worlds switch farming off by their pack (-farming), so it is not one every world needs; it is marked required only because the core still imports farming's state (the reap and shares primitives in world.PRIMITIVES, a field's crops seeded), so the unplug probe would fail. Default taken: required=True, with the reason in its manifest, and a deferral for the unplug debt.

**Default:** required, until the core stops importing farming's owner


## Linked
- parent: [[WA-12 Overnight run of 9 to 10 Dec on the restructure|Overnight run of 9 to 10 Dec on the restructure (WA-12)]]


## Mentioned by
- [[QA-75 Whether the hook points built today for life and farming|Whether the hook points built today for life and farming (QA-75)]]
