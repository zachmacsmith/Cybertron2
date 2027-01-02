---
id: BC-7
kind: bug
state: open
updated: "2027-01-02"
---

# Households are not told reliably that a child has grown, and caring… (BC-7)

*open · 37.4*

## Text
- **What happens:** the "X is grown now, a youth" event reaches carers only if they happen to notice it; the child's lines simply leave the message. Carers go on caring for weeks, and are refused with "there is no child called X here", which reads as "not here".
- **Evidence:** three readers found it apart. About 1,500 to 1,700 care acts on youths across the five runs, the longest 78 days after; 368 of 516 carer and child pairs, and 74% of those concerned, never had the line. A parent in another household (run 11, Simon) cared for his grown children for three weeks, decided the other house was barred, and dismissed a true report. `docs/review/38_space_engine/81_bug_sweep/findings/refusals.md` §1, `haiku_players.md` §1, `sonnet_runs.md` §2-3.
- **Code:** `life.py:208` (the event: no dawn delivery, no `about`); `verbs.py:3145-3149` (the refusal's reason).
- **Why a fault:** [[D4-126 When an act fails or does not do what the person meant, what they are…|D4-126]]: the reason is wrong (the person is here; they are no longer a child).


## Linked
- parent: [[W4-4 The engine bug register|The engine bug register (W4-4)]]
