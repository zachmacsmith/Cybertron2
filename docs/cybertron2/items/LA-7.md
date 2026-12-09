---
id: LA-7
kind: deferred
title: "A weir's crew, gap and sections (the wild's fields) stay written by world.py when a building is seeded or raised: the one write to buildings left outside its owner"
owner: arch
state: closed
by: agent
created: "2026-12-09"
seq: 172
parent: ["WA-18"]
waits_on: ["WA-18"]
table: deferred
---
**(Closed 9 Dec: built: the wild's building.made point gives a weir's crew, gap and sections, and the buildings' owner writes them (owners/buildings.given); world.py writes nothing of the wild's (34ecf16df).)** **A weir's crew, gap and sections (the wild's fields) stay written by world.py when a building is seeded or raised: the one write to buildings left outside its owner**: world._new_building copies crew, gap and sections from a world file or a raise's record (wild/weir.py raises a weir with its crew and gap) into the building. They are the wild's fields; core writes them because a package has no hook on a building's making. They wait on milestone 6, where a package answers a building raised or seeded through a hook.
