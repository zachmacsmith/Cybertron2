---
id: QA-77
kind: ask
state: open
updated: "2026-12-09"
---

# Where the engine's start checks come from (QA-77)

*open · arch*

## The question
default taken (lane 3, item 6): run.py no longer imports landgen's gate check or capacity's model; the caller passes them (cybertron2/start_checks.py, passed by engine/__main__.py, which the tools ratchet leaves out as the program's entry point). A run started from library code without checks is not refused: it runs ungated and records 'gate: not checked (the run was started without its start checks)', and its capacity baseline says it was not measured.

**Left:** c2viz's legacy replay (c2viz/legacy/replay.py) now starts runs ungated and with no capacity baseline (c2viz's owner); tools/arch_checks' _play passes no checks, so its capacity record is not compared.


## Linked
- parent: [[WA-21 The locality queue|The locality queue (WA-21)]]


## Mentioned by
- [[WA-23 Locality queue item 6, a parallel lane|Locality queue item 6, a parallel lane (WA-23)]]
