# Spec: architecture

How the software is divided: the engine's parts, and the systems around it (builders, analyses, players, readers). Owner: arch.
Only Zach's decisions are written here, as current rules. The design that is still open is in the proposals: the hub
[proposals/architecture_overhaul.md](../../proposals/architecture_overhaul.md) (W-112), with one proposal per part.

| File | Covers | Proposal | State |
|---|---|---|---|
| [principles.md](principles.md) | how everything in the engine is built: data on shared mechanisms, substitute don't layer, the build's start | architecture_overhaul.md | **written** in part |
| [kernel.md](kernel.md) | state, places and the one chokepoint | architecture_kernel.md, goods_with_identity.md | **written** in part (by reference) |
| [world_rules.md](world_rules.md) | features, acts and techniques as data, registries checked at load; the body and needs (DA-14) | architecture_world_rules.md | **written** in part |
| [society.md](society.md) | what the engine may know of a society, and who enforces | architecture_society.md | **written** in part |
| [minds.md](minds.md) | what a person sees and how they reply | architecture_minds.md, architecture_levels.md | **written** in part |
| [day.md](day.md) | time within a day | architecture_day.md, time_of_day.md, within_day_wakes.md | **written** in part |
| [harness.md](harness.md) | the run, its record and replay | architecture_harness.md | **written** in part |
| [satellites.md](satellites.md) | the systems around the engine and how they meet it | architecture_satellites.md | **written** in part |
| [checks.md](checks.md) | the checks that hold the architecture, and where they run | the critic's enforcement_redesign.md | **written** in part |

The files follow the proposed parts (kernel, world rules, society, minds, the day, the run harness). That split is not decided
(QA-1); the files only group decided rules where the proposal would put them.

Levels of behaviour and recipes (architecture_levels.md, WA-5) have no file: nothing is decided there but DA-6, written in
society.md.

The working design of 24 Nov to 8 Dec (`docs/review/41_architecture/target.md`) is superseded by the proposals above. The overhaul
is the engine's rework (DA-13, in spec/process/how_we_work.md); its build order is [proposals/overhaul_build_plan.md](../../proposals/overhaul_build_plan.md).
