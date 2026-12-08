---
id: QV-4
kind: ask
title: "The close-up's scale: buildings are drawn at sprite size (a house about 180 m long, a person about 30 m tall) on land at true size (about 3 m a pixel), so 2 or 3 of every 4 or 5 buildings in a generated village do not fit their built parcel and stand beside it; double the land's scale close up (1.5 m a pixel: all fit, sprites still about twice true size, images four times the pixels and slower to draw), shrink the buildings to true size (about 10 px, hard to read), or leave it"
owner: c2viz
state: closed
by: zach
created: "2026-12-07"
seq: 124
parent: ["WV-3"]
answer: I'd do 1.5x I think
default: leave it
default_on: "2026-12-14"
notes: "explored 7 Dec: landzoom=2 in the page's address. Moor s1: buildings off their parcel 2/5 to 0/5, Eelmouth 3/8 to 0/8; page load 12 s to 22 s, a place 1.4 s to 4.7 s, a day frame 30 to 160 ms; sprites half their share of the land, ground grain finer in metres"
recommend: "double the land's scale close up, keeping buildings at sprite size (they then fit their parcels) and drawing the marks (stones, fish rings, ground detail, set gear) at twice their pixels, so they read as at 1x: marks are symbols sized to read, not to scale"
table: asks
---
**(Closed 7 Dec: built: LAND_ZOOM 1.5 (geom.js), marks at their size on screen (land.js LZ); ENGINE.md §12.)** **The close-up's scale: buildings are drawn at sprite size (a house about 180 m long, a person about 30 m tall) on land at true size (about 3 m a pixel), so 2 or 3 of every 4 or 5 buildings in a generated village do not fit their built parcel and stand beside it; double the land's scale close up (1.5 m a pixel: all fit, sprites still about twice true size, images four times the pixels and slower to draw), shrink the buildings to true size (about 10 px, hard to read), or leave it**

(Renumbered from Q-115 on 8 Dec: main had given W-113 to 37.4's consolidation; this session's records since 6 Dec moved to its own series, DV-1.)
