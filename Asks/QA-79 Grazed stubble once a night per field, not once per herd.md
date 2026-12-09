---
id: QA-79
kind: ask
state: open
updated: "2026-12-09"
---

# Grazed stubble once a night per field, not once per herd (QA-79)

*open · arch*

## The question
default taken (item 2 of [[DA-24 The restructure's goal is locality|DA-24]]): herding's feed no longer writes farming's soil. It records the beasts that grazed each parcel tonight on the parcel (parcels owner, PA.grazed: {day, head}, unit head; two herds on a parcel add up), and farming's grazed_stubble runs after the herds feed and moves each unsown holding's soil toward the grazed level once a night. Before, the gain was applied once per herd, so two herds on one field doubled it. This is a behaviour change: a new 'grazed' field on every parcel a herd fed on, and the soil differs where two herds share a field. Alternative: scale the gain by head (a per-head rate is not in the data and would be a new parameter). Zach: is once a night right, or should more beasts mean more gain?

Measured (4 worlds x 4 days against the commit before): w0b and runs differ only by the new field. In w4 every village's field
(Ashgate_3, Brackwell_3, Colton_3) has two herds on it, so the old rule moved its soil twice a night: after 4 days 1.0238 and
1.0439 before, 1.0124 and 1.0238 now. Every w4 field's grazed stubble gain halves under the default.

Refined the same evening (rule E.4's demonstration change, herding's folder only): beasts housed in stalls in winter ([[D2-45 Cellar and stalls|D2-45]]) are
not counted as grazing; the head recorded is the beasts out on the parcel (head times one less the stalled share, rounded), and
none is recorded when all are housed. Default taken with the rest of this ask.


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]


## Mentioned by
- [[QA-85 The wild's renewal still finds grazed parcels from herd records, not…|The wild's renewal still finds grazed parcels from herd records, not… (QA-85)]]
- [[The world record's shape and its version|The world record's shape and its version]]
