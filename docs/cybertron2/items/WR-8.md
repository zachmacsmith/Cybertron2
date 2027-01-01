---
id: WR-8
kind: thread
title: Record commits can only go to main, and no check run is cancelled by a later one
owner: critic
state: active
created: "2027-01-01"
seq: 207
parent: ["WR-1"]
next: "Built, in pull request 201, its checks running; merging waits on Zach. Once merged: each open branch takes main's tools to get the hooks; bench's and the craft-lines branch conflict with main in the engine, so they keep the old tools until they merge main"
notes: started
started: 1 Jan
table: in_progress
touched: 1 Jan
---
**Record commits can only go to main, and no check run is cancelled by a later one**: Zach, 1 Jan: 'is it possible to make it just not possible to try and push records commits to a branch that is not main? It refuses and says to put on main? And can it be done so prs / commits stop cancelling the checks on previous ones?' Plan: (1) records commit writes the commit on main itself, never on the branch; (2) a git hook, installed in each clone by the records tool, refuses a commit or push of record files on any other branch and names the command to use (merges of main pass); (3) a check fails a pull request that carries record files, for clones without the hook; (4) each check run stands alone, by commit, so none cancels another, and a branch's code is checked once, by its pull request, not twice
