---
id: WV-8
kind: thread
state: active
updated: "2026-12-09"
---

# The lean generator rebuild, built (WV-8)

*active · c2viz · touched 9 Dec (18 days ago)*

> **Next:** Waiting on Zach: [[QV-29 Where Zach's decisions on the world format disagree with each other|QV-29]] (where his decisions on the world format disagree, decision_check.md §4). Then the principles become his decisions grouped and cited, and world_schema.md changes once against decision_check.md §3. Nothing built meanwhile ([[DV-17 Schema first|DV-17]]).

## What it is
The lean generator rebuild, built (Zach, 8 Dec: 'Can we build this now?'): determinism, the built world as a directory with its creation record and attempts log, the validated statement, then forward stages

## Done so far, and what is left
8 Dec, arch's correction: Zach decided [[DA-11 World generation is a pipeline of stages|DA-11]] (replacing [[DA-1 World generation is a pipeline of stages, each adding to one world…|DA-1]]; PR #11): a world is one artifact, which may be a folder of files with its reports alongside; world_format/'s directory (manifest, statement, land, report, creation record) is that shape.

## Where
- `cybertron2/landgen, cybertron2/format (new), tests/`


## Linked
- parent: [[WV-6 The generator redesign|The generator redesign (WV-6)]]
- under it: [[DV-6 All generator code|All generator code (DV-6)]] (live)
- under it: [[DV-7 The built world is split into one layer file per generator stage|The built world is split into one layer file per generator stage (DV-7)]] (live)
- under it: [[DV-8 Where a world falls on abundance|Where a world falls on abundance (DV-8)]] (live)
- under it: [[DV-9 Text Zach pastes from another model|Text Zach pastes from another model (DV-9)]] (live)
- under it: [[DV-10 A4b (one layer file per stage, a runner that starts from any stage)…|A4b (one layer file per stage, a runner that starts from any stage)… (DV-10)]] (live)
- under it: [[DV-11 A4 is the capacity interface only|A4 is the capacity interface only (DV-11)]] (live)
- under it: [[DV-12 The people stage has one build, backward|The people stage has one build, backward (DV-12)]] (live)
- under it: [[DV-13 The society is made in two stages|The society is made in two stages (DV-13)]] (live)
- under it: [[DV-14 After work, a last stage, minds, writes what each person knows of the…|After work, a last stage, minds, writes what each person knows of the… (DV-14)]] (live)
- under it: [[DV-15 The minds stage reads its own words in the statement, under…|The minds stage reads its own words in the statement, under… (DV-15)]] (live)
- under it: [[DV-17 Schema first|Schema first (DV-17)]] (live)
- under it: [[DV-18 Three versions are always kept and recorded with every built world…|Three versions are always kept and recorded with every built world… (DV-18)]] (live)
- under it: [[LV-1 Generator caching|Generator caching (LV-1)]] (open)
- under it: [[LV-2 A lake or river village draws no fisher|A lake or river village draws no fisher (LV-2)]] (open)
- under it: [[OV-11 Add a cut step to the lean rebuild's plan|Add a cut step to the lean rebuild's plan (OV-11)]] (closed)
- under it: [[OV-12 Open a records-only pull request from claudeeloquent-cori-2382wu to…|Open a records-only pull request from claude/eloquent-cori-2382wu to… (OV-12)]] (closed)
- under it: [[OV-13 Rebuild the society half of the generator from the ground up|Rebuild the society half of the generator from the ground up (OV-13)]] (closed)
- under it: [[OV-14 Split the built world into one layer file per stage|Split the built world into one layer file per stage (OV-14)]] (closed)
- under it: [[OV-15 Build richness with A4|Build richness with A4 (OV-15)]] (open)
- under it: [[OV-16 Cut the people stage to one build|Cut the people stage to one build (OV-16)]] (closed)
- under it: [[OV-17 Design the one capacity model to grow with the engine|Design the one capacity model to grow with the engine (OV-17)]] (open)
- under it: [[OV-18 Write the stage layers as JSON, as planned, not YAML|Write the stage layers as JSON, as planned, not YAML (OV-18)]] (open)
- under it: [[OV-19 Propose to 37.4 and arch|Propose to 37.4 and arch (OV-19)]] (open)
- under it: [[OV-20 Evaluate the two people builds|Evaluate the two people builds (OV-20)]] (open)
- under it: [[OV-21 Fix the backward people build's two faults found in the comparison|Fix the backward people build's two faults found in the comparison (OV-21)]] (open)
- under it: [[OV-24 A5 (the engine reads the built world), schema first|A5 (the engine reads the built world), schema first (OV-24)]] (closed)
- under it: [[OV-25 Split PR 25 before any merge|Split PR #25 before any merge (OV-25)]] (open)
- under it: [[OV-26 Fix the holdings and work stage boundary under the schema|Fix the holdings and work stage boundary under the schema (OV-26)]] (open)
- under it: [[OV-27 Fix two faults found in the second schema review|Fix two faults found in the second schema review (OV-27)]] (open)
- under it: [[OV-28 Before the world format's design is changed again|Before the world format's design is changed again (OV-28)]] (closed)
- under it: [[QV-14 Whether a generated world whose households fail the run gate is…|Whether a generated world whose households fail the run gate is… (QV-14)]] (open)
- under it: [[QV-15 Whether every farming household keeps a cow or two on the common, or…|Whether every farming household keeps a cow or two on the common, or… (QV-15)]] (open)
- under it: [[QV-16 Whether knowledge|Whether knowledge (QV-16)]] (open)
- under it: [[QV-17 Whether what each person knows of the world|Whether what each person knows of the world (QV-17)]] (closed)
- under it: [[QV-18 How an experiment arm varies what people know of the world|How an experiment arm varies what people know of the world (QV-18)]] (closed)
- under it: [[QV-23 Whether Zach's expectation becomes a rule|Whether Zach's expectation becomes a rule (QV-23)]] (closed)
- under it: [[QV-24 The world format schema, revised after review|The world format schema, revised after review (QV-24)]] (open)
- under it: [[QV-25 The world format|The world format (QV-25)]] (open)
- under it: [[QV-26 Whether three versions are a standing rule, each recorded with every…|Whether three versions are a standing rule, each recorded with every… (QV-26)]] (closed)
- under it: [[QV-27 Whether the world format groups each person|Whether the world format groups each person (QV-27)]] (open)
- under it: [[QV-28 The 53 world files under cybertron2specs|The 53 world files under cybertron2/specs/ (QV-28)]] (open)
- under it: [[QV-29 Where Zach's decisions on the world format disagree with each other|Where Zach's decisions on the world format disagree with each other (QV-29)]] (open)
- under it: [[QV-30 Whether the world format is frozen while arch restructures the engine|Whether the world format is frozen while arch restructures the engine (QV-30)]] (open)
- under it: [[WV-9 A sweep of about 100 generated worlds, looked over for gaps|A sweep of about 100 generated worlds, looked over for gaps (WV-9)]] (paused)
- under it: [[WV-10 Design (no build)|Design (no build) (WV-10)]] (waiting)
- under it: [[WV-11 The ensemble tool|The ensemble tool (WV-11)]] (waiting)
- under it: [[WV-12 Design (no build)|Design (no build) (WV-12)]] (paused)


## Mentioned by
- [[DV-6 All generator code|All generator code (DV-6)]]
- [[DV-7 The built world is split into one layer file per generator stage|The built world is split into one layer file per generator stage (DV-7)]]
- [[DV-8 Where a world falls on abundance|Where a world falls on abundance (DV-8)]]
- [[DV-9 Text Zach pastes from another model|Text Zach pastes from another model (DV-9)]]
- [[DV-10 A4b (one layer file per stage, a runner that starts from any stage)…|A4b (one layer file per stage, a runner that starts from any stage)… (DV-10)]]
- [[DV-11 A4 is the capacity interface only|A4 is the capacity interface only (DV-11)]]
- [[DV-12 The people stage has one build, backward|The people stage has one build, backward (DV-12)]]
- [[DV-13 The society is made in two stages|The society is made in two stages (DV-13)]]
- [[DV-14 After work, a last stage, minds, writes what each person knows of the…|After work, a last stage, minds, writes what each person knows of the… (DV-14)]]
- [[DV-15 The minds stage reads its own words in the statement, under…|The minds stage reads its own words in the statement, under… (DV-15)]]
- [[DV-17 Schema first|Schema first (DV-17)]]
- [[DV-18 Three versions are always kept and recorded with every built world…|Three versions are always kept and recorded with every built world… (DV-18)]]
- [[QV-14 Whether a generated world whose households fail the run gate is…|Whether a generated world whose households fail the run gate is… (QV-14)]]
- [[QV-15 Whether every farming household keeps a cow or two on the common, or…|Whether every farming household keeps a cow or two on the common, or… (QV-15)]]
- [[QV-16 Whether knowledge|Whether knowledge (QV-16)]]
- [[QV-17 Whether what each person knows of the world|Whether what each person knows of the world (QV-17)]]
- [[QV-18 How an experiment arm varies what people know of the world|How an experiment arm varies what people know of the world (QV-18)]]
- [[QV-23 Whether Zach's expectation becomes a rule|Whether Zach's expectation becomes a rule (QV-23)]]
- [[QV-24 The world format schema, revised after review|The world format schema, revised after review (QV-24)]]
- [[QV-25 The world format|The world format (QV-25)]]
- [[QV-26 Whether three versions are a standing rule, each recorded with every…|Whether three versions are a standing rule, each recorded with every… (QV-26)]]
- [[QV-27 Whether the world format groups each person|Whether the world format groups each person (QV-27)]]
- [[QV-28 The 53 world files under cybertron2specs|The 53 world files under cybertron2/specs/ (QV-28)]]
- [[QV-29 Where Zach's decisions on the world format disagree with each other|Where Zach's decisions on the world format disagree with each other (QV-29)]]
- [[QV-30 Whether the world format is frozen while arch restructures the engine|Whether the world format is frozen while arch restructures the engine (QV-30)]]
- [[WV-7 The generator redesign's design package|The generator redesign's design package (WV-7)]]
- [[WV-9 A sweep of about 100 generated worlds, looked over for gaps|A sweep of about 100 generated worlds, looked over for gaps (WV-9)]]
- [[WV-10 Design (no build)|Design (no build) (WV-10)]]
- [[WV-11 The ensemble tool|The ensemble tool (WV-11)]]
- [[WV-12 Design (no build)|Design (no build) (WV-12)]]
- [[LR-13 The world file's open questions, taken up again with the restructure|The world file's open questions, taken up again with the restructure (LR-13)]]
- [[LV-1 Generator caching|Generator caching (LV-1)]]
- [[LV-2 A lake or river village draws no fisher|A lake or river village draws no fisher (LV-2)]]
- [[LV-3 Make generation fast|Make generation fast (LV-3)]]
- [[OV-11 Add a cut step to the lean rebuild's plan|Add a cut step to the lean rebuild's plan (OV-11)]]
- [[OV-12 Open a records-only pull request from claudeeloquent-cori-2382wu to…|Open a records-only pull request from claude/eloquent-cori-2382wu to… (OV-12)]]
- [[OV-13 Rebuild the society half of the generator from the ground up|Rebuild the society half of the generator from the ground up (OV-13)]]
- [[OV-14 Split the built world into one layer file per stage|Split the built world into one layer file per stage (OV-14)]]
- [[OV-15 Build richness with A4|Build richness with A4 (OV-15)]]
- [[OV-16 Cut the people stage to one build|Cut the people stage to one build (OV-16)]]
- … and 18 more
- *and 1 index or audit notes*
