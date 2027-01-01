---
id: OR-15
kind: offer
state: open
updated: "2027-01-01"
---

# The engine version registry reads changes from the records, so a… (OR-15)

*open · critic*

## The offer
Found 1 Jan at Zach's question whether the pins are linked to the registry: engine_versions.py reads changes/<version>.yaml, not the change entries that the pins are ticked off by; at a release, work logged only as entries would be listed as unnamed. To do: changes() reads the entries, 0.1.1's file is imported (change import) and the folder goes, and the changelog shows what was wanted. Before 0.2.0 is released


## Linked
- parent: [[WR-3 Threads as running histories|Threads as running histories (WR-3)]]
