---
id: DR-2
kind: decision
owner: critic
state: live
by: zach
created: "2026-12-08"
seq: 498
parent: ["W-65"]
area: process/how_we_work
date: 8 Dec
source: "conversation (8 Dec: \"should decisions and record-keeping prob not live on their branch or I feel like they should be shared across the repo and not possible to be lost in a branch? ... Write this up and let them know.\")"
---
**Shared records and decisions live on main, never stranded on feature branches (amends D2-233 for multi-branch work): (1) Separate record commits from code commits — code branches carry code and tests referencing item ids in commit trailers (Thread/Builds/Closes), while decisions (D*), asks (Q*), conflicts (C*), threads (W*), spec/process rules, proposals, and BOARD.md go straight to main. (2) Sessions that can push to main push record-only commits directly; sessions restricted to claude/* branches open a records-only PR auto-merged to main by GitHub Actions once records.py check passes. (3) nightly.yml warns if any remote branch holds unmerged decision, ask, conflict, or thread items not yet on main.**
