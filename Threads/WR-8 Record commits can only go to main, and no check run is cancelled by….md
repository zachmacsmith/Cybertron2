---
id: WR-8
kind: thread
state: active
updated: "2027-01-01"
---

# Record commits can only go to main, and no check run is cancelled by… (WR-8)

*active · critic · touched 1 Jan (365 days ago)*

> **Next:** Built, in pull request 201, its checks running; merging waits on Zach. Once merged: each open branch takes main's tools to get the hooks; bench's and the craft-lines branch conflict with main in the engine, so they keep the old tools until they merge main

## What it is
Zach, 1 Jan: 'is it possible to make it just not possible to try and push records commits to a branch that is not main? It refuses and says to put on main? And can it be done so prs / commits stop cancelling the checks on previous ones?' Plan
1. records commit writes the commit on main itself, never on the branch
2. a git hook, installed in each clone by the records tool, refuses a commit or push of record files on any other branch and names the command to use (merges of main pass)
3. a check fails a pull request that carries record files, for clones without the hook
4. each check run stands alone, by commit, so none cancels another, and a branch's code is checked once, by its pull request, not twice

## Done so far, and what is left
started


## Linked
- parent: [[WR-1 Record-keeping to enforcement redesign|Record-keeping to enforcement redesign (WR-1)]]
