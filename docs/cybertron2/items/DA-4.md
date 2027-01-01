---
id: DA-4
kind: decision
owner: arch
state: live
by: zach
created: "2026-12-07"
seq: 499
parent: ["W-112"]
decides: ["QA-14"]
area: process/how_we_work
date: 7 Dec
source: "conversation (7 Dec: \"Zach, 7 Dec: \"yes, make that the rule for code\" (of contracts.md §9, after \"maybe we shouldn't always be pushing to main tho, but developing new features in their branches and then merging in when ready?\")\")"
---
**Code (cybertron2/, c2viz/, tests/, tools/, pyproject.toml) lands on main only through a short-lived branch (one piece of work, days not weeks) and a pull request, rebased onto main and merged when its CI checks pass, with the area's owner named; an unfinished feature is merged dark, behind its pack switched off; records and documents keep going straight to main. Until the CI job and the required checks exist, a pull request is merged after the session runs the touched modules' tests (D2-355).** (partly replaced by DR-9: A pull request may no longer be merged on locally run tests alone.)
