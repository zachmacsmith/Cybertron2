---
id: DR-2
kind: decision
state: live
updated: "2026-12-08"
---

# Shared records and decisions live on main, never stranded on feature… (DR-2)

*live · 8 Dec · spec: [[process - how_we_work|process/how_we_work]]*

## The rule
**Shared records and decisions live on main, never stranded on feature branches (amends [[D2-233 One tool for the records|D2-233]] for multi-branch work)
1. Separate record commits from code commits — code branches carry code and tests referencing item ids in commit trailers (Thread/Builds/Closes), while decisions (D*), asks (Q*), conflicts (C*), threads (W*), spec/process rules, proposals, and BOARD.md go straight to main.
2. Sessions that can push to main push record-only commits directly; sessions restricted to claude/* branches open a records-only PR auto-merged to main by GitHub Actions once records.py check passes.
3. nightly.yml warns if any remote branch holds unmerged decision, ask, conflict, or thread items not yet on main.**

## Where it came from
conversation (8 Dec: "should decisions and record-keeping prob not live on their branch or I feel like they should be shared across the repo and not possible to be lost in a branch? ... Write this up and let them know.")


## Linked
- parent: [[W-65 The records system|The records system (W-65)]]


## Mentioned by
- [[DE-5 Records reach main as they are made|Records reach main as they are made (DE-5)]]
- [[Q4-2 One engine before any card or test|One engine before any card or test (Q4-2)]]
- [[WB-3 records land|records land (WB-3)]]
- [[OV-12 Open a records-only pull request from claudeeloquent-cori-2382wu to…|Open a records-only pull request from claude/eloquent-cori-2382wu to… (OV-12)]]
- [[How we work the process and its mechanisms|How we work: the process and its mechanisms]]
- *and 1 index or audit notes*
