---
id: QE-1
kind: ask
title: "Whether to republish the older runs' checkpoints in pieces: the current files would shrink from about 54 GB and download faster; the old files stay in the dataset's git history (so it can be undone) and, as far as is known, count towards storage until purged, which is permanent and a separate decision"
owner: site
state: open
created: "2026-12-23"
seq: 238
parent: ["W-28"]
default: leave them as they are
default_on: "2027-01-15"
recommend: "not yet: do one run first, compare every checkpoint with the original to the byte, then the rest"
table: asks
---
**Whether to republish the older runs' checkpoints in pieces: it would free most of the 54 GB of checkpoints on the Hub, but rewrites the published record of all 176 runs**
