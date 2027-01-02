---
id: LF-2
kind: deferred
title: "Every feature plugs into the engine the same way: its acts, signs, night steps, prompt lines, state and craft rows are declared in its own folder, and the core calls no feature by name"
owner: review
state: open
created: "2027-01-02"
seq: 220
parent: ["W-112"]
next: "Narrowed 2 Jan after Zach asked why it has to be every feature: a new feature can join every list (its state, allowed writes and prompt lines still cannot be joined); existing features move only when touched. Waits on Zach"
suggested: [{"version": "overhaul", "want": "redesign", "why": "the mechanism is half built on the branch; finishing it is what lets new things be added in one folder", "on": "2027-01-02", "by": "review"}]
table: deferred
---
**Every feature plugs into the engine the same way: its acts, signs, night steps, prompt lines, state and craft rows are declared in its own folder, and the core calls no feature by name**: Zach, 9 Dec: 'whatever things registers through the core itself only works through the public inteface of hte feature'. Half built on claude/arch-overhaul (engine/packages.py: five features have a manifest, two use it fully), then barred for the rest by DA-24 (unconfirmed, QF-1). Left: the other features, about 73 crafts still in the central file, prompt lines and state. After types of thing, or each plug-in point is shaped round its first user. proposals/world_skeleton.md section 4; asks QA-5, QA-7; ledger ideas 3, 4, 10, 11, 21, 22
