---
id: QA-45
kind: ask
state: open
updated: "2026-12-08"
---

# Whether confinement to Here and Mind is enforced by a check rather… (QA-45)

*open · arch*

## The question
From Zach's conversation with neon (8 Dec). [[D4-34 Rebuild the M1 engine on the designed general core|D4-34]] decided Here and Mind as what agent-facing code sees; it is kept by habit. view.py, prompt.py and evening.py are already clean (0 reads). signs.py
27. and perceive.py
7. are the sense machinery and may keep a privileged read; book, process, wild, farm and strips are not. The bots are [[QA-8 Whether the players and readers keep two contracts|QA-8]] (privileged bots). Recommended: a guard test in phase 2 that lists the allowed readers and fails on any other; the bots moved onto the player port with the same view.

**Recommended:** a guard test listing the allowed readers; bots on the player port

**Default:** nothing built until Zach answers

**Default applies on:** 2026-12-12


## Linked
- parent: [[WA-7 The overhaul's build plan|The overhaul's build plan (WA-7)]]


## Mentioned by
- [[WA-7 The overhaul's build plan|The overhaul's build plan (WA-7)]]
- [[LF-6 People know only what they sense, held by a check|People know only what they sense, held by a check (LF-6)]]
- [[OA-12 Consolidate the architecture into one current text and one build plan|Consolidate the architecture into one current text and one build plan (OA-12)]]
- [[Proposal mind and body, two systems with a narrow door between them|Proposal: mind and body, two systems with a narrow door between them]]
- [[Proposal the body and the mind closed behind declared interfaces, as…|Proposal: the body and the mind closed behind declared interfaces, as…]]
- *and 2 index or audit notes*
