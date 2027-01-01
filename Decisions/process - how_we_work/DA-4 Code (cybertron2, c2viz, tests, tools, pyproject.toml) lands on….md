---
id: DA-4
kind: decision
state: live
updated: "2027-01-01"
---

# Code (cybertron2/, c2viz/, tests/, tools/, pyproject.toml) lands on… (DA-4)

*live · 7 Dec · spec: [[process - how_we_work|process/how_we_work]]*

## The rule
**Code (cybertron2/, c2viz/, tests/, tools/, pyproject.toml) lands on main only through a short-lived branch (one piece of work, days not weeks) and a pull request, rebased onto main and merged when its CI checks pass, with the area's owner named; an unfinished feature is merged dark, behind its pack switched off; records and documents keep going straight to main. Until the CI job and the required checks exist, a pull request is merged after the session runs the touched modules' tests ([[D2-355 Tests a change runs only the tests of the modules it touches|D2-355]]).** (partly replaced by [[DR-9 A pull request is merged by one command, which refuses unless every…|DR-9]]: A pull request may no longer be merged on locally run tests alone.)

## Where it came from
conversation (7 Dec: "Zach, 7 Dec: "yes, make that the rule for code" (of contracts.md §9, after "maybe we shouldn't always be pushing to main tho, but developing new features in their branches and then merging in when ready?")")


## Linked
- parent: [[W-112 Priority thread b|Priority thread b (W-112)]]
- decides: [[QA-14 Whether code|Whether code (QA-14)]]


## Mentioned by
- [[QA-14 Whether code|Whether code (QA-14)]]
- [[QA-27 Landing the overhaul's work|Landing the overhaul's work (QA-27)]]
- [[QR-3 Whether to finish the bot-rendered views rule|Whether to finish the bot-rendered views rule (QR-3)]]
- [[WA-6 Checks and CI for the overhaul|Checks and CI for the overhaul (WA-6)]]
- [[WA-8 Building phase 0 of the overhaul's build plan|Building phase 0 of the overhaul's build plan (WA-8)]]
- [[LR-2 The records tooling's session registry|The records tooling's session registry (LR-2)]]
- [[OA-3 Make DA-4 enforceable|Make DA-4 enforceable (OA-3)]]
- [[OB-1 Open two pull requests to main once WB-1's CI run is green|Open two pull requests to main once WB-1's CI run is green (OB-1)]]
- [[The kernel state, the chokepoint, goods, draws and the journal…|The kernel: state, the chokepoint, goods, draws and the journal…]]
- [[Record-keeping to enforcement redesign from post-hoc auditability to…|Record-keeping to enforcement redesign: from post-hoc auditability to…]]
- [[Goods with identity pieces in the kernel|Goods with identity: pieces in the kernel]]
- [[Time within a day a timeline as a spine seam|Time within a day: a timeline as a spine seam]]
- [[09 The integrator's answer to the critique (08)|09: The integrator's answer to the critique (08)]]
- *and 3 index or audit notes*
