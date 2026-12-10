---
id: QA-101
kind: ask
state: open
updated: "2026-12-10"
---

# The place view's queries moved into each feature's place.py (QA-101)

*open · arch*

## The question
default taken ([[DA-25 The second locality queue amends DA-24|DA-25]] item 2a). here.py's queries that named a feature (herds, a person's life, the weather) moved into herding/place.py, life/place.py and weather/place.py: functions that take the place view and read the world behind it (here._w), as here.py did. The ratchet on a view reaching through to its world (tests/test_arch_ratchets.py, ._w) now counts each feature's place.py as the view, as it counts here.py (801516192): without that it rose 65 -> 69, three of the four being these files. The alternative was a public accessor on the view, which would only rename the reach. To decide: whether a feature's place.py may read the world behind the view, or whether the view should hand it only named answers.


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]
