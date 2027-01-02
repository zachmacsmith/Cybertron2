---
id: LG-1
kind: deferred
state: open
updated: "2027-01-02"
---

# The behaviour check says ok when the older engine will not run, so… (LG-1)

*open · bodymind*

## Later
tools/arch_checks.py, behaviour: a world whose run fails on the base side is printed as 'does not run' but only a failure on the 'here' side counts as a problem, so the check ends 'behaviour: ok' having compared nothing. Found by the review session on claude/body-mind-split, read in the code by bodymind. The same holds for the act tour and the event tour, whose failure is printed and never counted. Mend: a base or a tour that does not run is a problem. Older than [[WF-2 An act returns a result with a code and facts beside its words, and…|WF-2]]. Waits on Zach's word to fix.


## Linked
- parent: [[W-112 Priority thread b|Priority thread b (W-112)]]
