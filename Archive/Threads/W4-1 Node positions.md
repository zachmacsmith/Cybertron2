---
id: W4-1
kind: thread
state: done
updated: "2026-12-08"
---

# Node positions (W4-1)

*done, by agent (provisional) · 37.4 · touched 8 Dec (today)*

> **Next:** store xy in World.__init__, schema 16, tests

## What it is
Node positions (xy) carried from the world file into state, so a road's heading ('to the north') reaches people: _heading in here.py read xy that World.__init__ never stored

## Done so far, and what is left
done 8 Dec: World.__init__ copies a node's xy (floats) into s['nodes'] where the file has it; schema 16 (fingerprint a7f08639154c1c8e, spec line); tests/test_cybertron2_node_xy.py (generated runs.yaml: state xy = file xy, every road from a peopled node has the heading computed from the file; hand-made combe: no xy, ''); node_xy, schema, lake_fixes: 29 passed. History: xy never stored (git log -S on world.py: no hit); 47774a08's test planted xy by hand. Other readers (climate.py, c2viz extract) read the spec, not state. River world: Saltwell's three 'open road' ways now told by heading


## Mentioned by
- [[LB-1 Eelmouth's weir writes three building fields the declared world shape…|Eelmouth's weir writes three building fields the declared world shape… (LB-1)]]
- [[The kernel state, the chokepoint, goods, draws and the journal…|The kernel: state, the chokepoint, goods, draws and the journal…]]
- [[Record-keeping to enforcement redesign from post-hoc auditability to…|Record-keeping to enforcement redesign: from post-hoc auditability to…]]
- [[Goods with identity pieces in the kernel|Goods with identity: pieces in the kernel]]
- [[The world record's shape and its version|The world record's shape and its version]]
- [[08 Independent design critique of the generator redesign package…|08: Independent design critique of the generator redesign package…]]
- [[09 The integrator's answer to the critique (08)|09: The integrator's answer to the critique (08)]]
- *and 1 index or audit notes*
