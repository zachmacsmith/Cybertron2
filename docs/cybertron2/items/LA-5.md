---
id: LA-5
kind: deferred
title: "Gear's piece primitives (lay, unlay, rot, mend: gear.py) still write a container's goods and pieces from gear, the five container writes left outside the goods' owner"
owner: arch
state: open
created: "2026-12-09"
seq: 170
parent: ["WA-1"]
waits_on: ["WA-1"]
table: deferred
---
**Gear's piece primitives (lay, unlay, rot, mend: gear.py) still write a container's goods and pieces from gear, the five container writes left outside the goods' owner**: Kept in gear, the owner of the pieces' wear, rather than moved twice: goods with identity (WA-1) reshapes pieces, and these four with them. Their write of a set thing's laid gear already goes through the sets' owner (laid_now).
