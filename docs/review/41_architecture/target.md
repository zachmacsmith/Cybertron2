Superseded (8 Dec 2026, OA-8): decided rules are in `docs/cybertron2/spec/architecture/`; the open design is in `docs/cybertron2/proposals/architecture_overhaul.md` and its part proposals.

# The target architecture: one registry form, three layers, and a lifecycle for mechanisms (W-112, draft 1)

Session arch, 24 Nov 2026. For Zach's approval; nothing here is decided and no engine code is changed until he approves it. It
answers step 2 of [architecture_overhaul.md](../../cybertron2/proposals/architecture_overhaul.md) (the target architecture),
reconciling the patterns survey (W-110: [A](../37_growth/02zzzm_patterns/A_physics.md), [B](../37_growth/02zzzm_patterns/B_making.md),
[C](../37_growth/02zzzm_patterns/C_people.md), [D](../37_growth/02zzzm_patterns/D_senses.md)) with
[feature_packages.md](../../cybertron2/proposals/feature_packages.md) and [engine_overhaul.md](../../cybertron2/proposals/engine_overhaul.md)
(D4-103). Steps 3 (the map of every mechanism to its home) and 4 (the migration, with estimates) follow once the shape is agreed.
Code read on `main` at 82f8b92c; line numbers are there.

Zach's framing (24 Nov): design, not build; "a data-central way that is more extensible but simultaneously fluid"; new things
"built and isolated in their new features", working "through existing shared primitives, or introduce some new basic mechanism or
specifics if necessary, that may later be generalised into core primitives".

## Summary

- **What the code shows.** The engine already has one shape that works, in five places: a registry of named behaviours, written as
  code, which rows choose by name and give parameters to, reading a declared context and returning a declared result (the
  primitives, the renewal rules, packs, the process rows, the act table). Most of the breakage comes from four other shapes. The
  first is a hub that switches on a row field (`verbs._technique`, 22 `elif` branches on the yield kind). The second is a special
  case by name inside a general path (`tech == "fell"`). The third is a feature that registers by editing another module's tables
  at import. The fourth is a long procedure, ordered by hand, that names every feature (`night()`, `World.__init__`).
- **The target.** One registry form, used at every place the engine is meant to be extended, and checked when it loads. Three
  layers of code: the **core** (state, the chokepoint, time and phases, registries, the noticing rule, the frame of the prompt, the
  journal); **shared mechanisms**, each owning one registry; and **features**, each a folder of rows and the specific code it
  registers. One rule for code: no branch compares a row's name to a literal. Rows may link to other rows by name, and the load
  check verifies every link.
- **The lifecycle.** A new feature uses an existing registry if one fits. If none fits, it may bring its own mechanism, kept inside
  its folder with its own small registry. When a second feature needs the same shape, that mechanism is **promoted** to the shared
  layer. A list of local mechanisms keeps the candidates for promotion in view. So the general set does not have to be predicted in
  advance; it grows from what features prove they need. That is the answer to "general architectures that break": the past plans
  fixed the general set first, and content that did not fit was built around it, with nothing to mark or contain the work-around.
- **What changes from the earlier plans.** feature_packages.md's principles P1 to P8, its six categories, its manifests and its
  `requires` and `unless` all stay. What changes is the order and one added layer. The registry form and its load check come first,
  over the existing tables, with no code moved. The hubs become registries next. Folders move only when a feature is touched (the
  strangler path). The surveys' 25 or so "missing patterns" become candidates for promotion, ordered by how many copies exist today
  and what content needs next. They are not a list to build up front.
- **Honest limits.** This fixes only half of what went wrong. Survey A §7.3 and D §8 split the ad hoc code into two groups: what
  went ad hoc because the primitives could not be extended, and what went ad hoc though they could have been (built in a day
  against one world, with no check). The second group needs the guards and the review rules (proposal step 5), not a new shape. The
  engine also grew from 24,941 lines (6190b4d, 16 Nov) to 36,293 (today): feature_packages.md's estimates were made on 20,400 and
  are out of date.

## 1. How the engine actually works today

### 1.1 The shape that works (keep and generalise)

| Where | What it is | Code |
|---|---|---|
| **The chokepoint** | every change is a named primitive applied through `World.apply`: a place check, before-hooks that may refuse, the change, after-hooks, the journal | `world.py:461-481`; the table `world.py:1109-1147` |
| **Renewal rules** | a rule is a function registered by name (`@rule("fast")`); a stock's row or its own record names its rule; the night and the capacity model call the same function | `renewal.py:23-33`, `:162-169` |
| **Packs** | a row's `pack` is `requires`, its `off_with` is `unless`; a world with a pack off has none of its rows | `packs.py:40-52` |
| **Process rows** | a way of keeping is a row (input, waiting good, output, nights, fuel, condition, fittings); one module runs them all | `process.py:39-56` |
| **The act table** | 38 acts in `VERB`, with arguments, cost and description; the old prompt rendered from it (the rebuild on `w109-interface` restores that, with a load check raising `RegistryError`, D §9) | `verbs.py:20-105` |

They share a form: **a registry of named kinds of behaviour (code), rows that choose one by name and carry its parameters, a
declared context the behaviour reads, a declared result it returns.** Where the engine has kept to this form, the surveys grade it
"general over rows" (A's renewal and food web, B's processes and stores, D's noticing rule).

### 1.2 The shapes that break (what the target removes)

| Shape | Example | Why it breaks |
|---|---|---|
| **A hub switching on a row field** | `verbs._technique` (`verbs.py:687-910`): 22 `elif y["kind"] == ...` branches, each calling into a feature module | every new kind of act edits the hub; an unknown kind matches no branch and the act reports a yield of nothing, silently (`verbs.py:860-862`) |
| **A special case by name inside a general path** | `if dk == "willow"` (`verbs.py:776`), `if tech == "fell"` (`:779`) in the `fixed` yield; `b["structure"] == "camp"` four times in the night's fires (`night.py:55-67`) | the general path now carries one feature's rule; the next feature copies the pattern |
| **Registering by editing another's table at import** | `process.register_fittings` overwrites fields on `data.FITTINGS` rows (`process.py:141-148`); `data.py:129-134`, `:1303-1313` import feature modules to let them add rows; `PRIMITIVES.update(...)` after the table (`world.py:1148-1157`) | order of imports decides the result; nothing says which module owns which field; no check that a row is whole |
| **A procedure ordered by hand, naming every feature** | `night()` (`night.py:20-`: fights, departures, sleeping, shelter levels, fires by fitting name, processes, care, meals); `World.__init__`'s seeders (`world.py:255-278`: agreements, knowledge, things, buildings, the book, waters, wild, shallows, willow) | a feature is added by inserting lines in the right place; the order is implicit; the null arm of an experiment is not clean |

And beside them, the **signs**: rows with a `when` and a `text` lambda over a context (good, and fluid), but read by one walker
naming each subject (`signs.py:1221-1300`), identified by position (`f"{about[0]}#{names[id(rows)]}{i}"`, `:1239`), and dropped
without a word when a condition raises (`:1235`). Because a sign has no stable name, the household book matches words in the text
instead (C §1: "few fish rising" satisfies a rule on "the river rising").

## 2. The registry form (the shared core's one idea)

Every place the engine is meant to be extended is a **registry**: the act's yield kinds, renewal rules, sign subjects, conditions,
referent kinds for the resolver, phases of the day, seed steps, record term kinds, and so on. A registry declares:

| Field | Meaning |
|---|---|
| `name`, `owner` | the registry, and the layer or package that owns it |
| `schema` | the fields a row must and may carry: type, unit, clock, and **links** (a field naming a row of another registry); a package may add optional fields to another's rows through its own schema fragment (feature_packages §2.1) |
| `behaviours` | the named functions a row may choose (`renewal: "fast"`), each declaring the **context** it reads (namespaced: `x.water.flow`) and the **result** it returns (`{S, K}`, `{got, word, data}`) |
| `requires`, `unless` | on every row and behaviour (feature_packages §4.4; today's `pack` and `off_with`) |
| `check` | the load check: required fields present, types right, links resolve, behaviours exist, names unique, aliases unique; it **fails the world build** with the row and field named |

What a row may hold: **properties** (quantities, rates with clocks, words), **links** to other rows by name, and **a choice of a
named behaviour with its parameters**. Code may read any of these. Code may not compare a row's own name to a literal (`== "camp"`,
`in ("hearth", "fire ring")`). That is the rule D2-353 states, made checkable: the named-branch guard lists today's sites and may
only shrink.

**Fluid, not rigid.** A behaviour is ordinary Python code. Rows do not become a small language. The registry adds three things: a
name for the behaviour, a declared context, and a check. A new feature that needs a new behaviour registers one, in its own
folder, in a few lines. The rigid end that D2-354 warns against would be making every behaviour a row interpreted by a generic
engine. The target does not do that.

**One open choice, conditions (question 2 below).** Sign rows today hold lambdas (`when`, `text`). They are fluid, and nothing
else can read them: the book can only match their words, and the load check can only see that they are callable. Recommended
split:
- a condition that another system reads (the book reads signs; the founders' lines read the world; pulses, landmark trouble and
  the evening read state) is written in the **one condition grammar**: `and`, `or`, `not` over registered predicates with
  arguments, each predicate a behaviour declaring what it reads (C §7: the book's B7 and B8 are its first half);
- a condition read only by its own package's rows may stay a lambda over that package's own context namespace, named and flagged.

## 3. Three layers

| Layer | Holds | May import | Today, roughly |
|---|---|---|---|
| **Core** | the state (`World.s`) and its schema from fragments; the chokepoint and its primitives; hooks; time, the calendar and keyed draws; the **phase list**; the **registry form** and its load check; the **resolver** (referent kinds with aliases on rows); the **condition grammar**; the **noticing rule**; the prompt's frame and slots; the journal, branching and replay | nothing above it | `world.py`'s core half, `journal.py`, `branch.py`, `perceive.py`'s rule, `prompt.py`'s frame |
| **Shared mechanisms** | general behaviour used by more than one feature, each owning a registry with named extension points: stocks and renewal; takes from a population; works; lives and wear; processes (a thing becoming another under conditions); keeping by risk and remedy; draws from ordered sources; records with terms; matched intentions; familiarity; signs (subject rows, act bundles, the observer gate); the mind's dated records | the core, and other mechanisms it declares | `renewal.py`, `process.py`, `stores.py`, `gear.py`'s lives, `agreements.py`, the noticing step; most of the rest is still spread inside features |
| **Features** | one folder each: rows for the registries above; the specific code it registers (its yield kinds, renewal rules, sign context namespace, walker, phases, seed steps); its own **local mechanisms** where nothing shared fits; its tests | the core, the mechanisms, and features it declares as `requires` | water, wild, farming, herds, buildings, the book, the founders, roads, life, teaching, ... |

feature_packages.md's six categories (space, layer, body, population, record, mind; plus happenings and types) hold up against the
surveys. The surveys' misfits are mostly missing **mechanisms**, not missing categories:

| Survey misfit | Its home in the target |
|---|---|
| works (B: 9 copies) | a record kind with terms `{target, units_left, effect}`, run by the works mechanism |
| bodies with parts (B) | the body base shape gains `parts` (rows of a parts registry); capacity, cost and wear derive from them |
| places that group places (A §4.7) | a space kind whose record lists its members (a water body, a wild area, a stretch) |
| habitat, couplings (A) | fields of the population's species row (`habitat`, `effects`), read by the stocks mechanism |
| driven layers and conditions from their memory (A §4.5) | layers (core category) whose derived conditions are registered predicates of the condition grammar |
| type transitions (A §4.6) | the processes mechanism widened: a thing of one kind becomes another under conditions, for lots, parcels, ice, sites |
| records with terms, matching, familiarity (C) | mechanisms over the record, happening and mind categories |
| the observer, the mind record, subjects and walkers, the reply schema (D) | the signs mechanism and the core's resolver and prompt slots |
| movement along a network (A §4.4) | legitimately owned by its systems for now (the runs, the ranging packs, storms): three different dynamics, one copy each; promoted if a fourth looks alike |

## 4. The lifecycle of a mechanism

This is the part that makes the architecture fluid. It replaces "decide the general set first".

1. **Use what exists.** A new feature first looks for a registry that takes it: a new yield kind, a renewal rule, a process row, a
   sign subject. It adds rows and, where needed, a behaviour registered from its own folder. No shared module is edited.
2. **Bring your own, locally.** If no registry fits, the feature may build its own mechanism **inside its folder**, in the
   registry form, with its own small registry. It may not branch inside a shared module or inside another feature to get it. The
   mechanism is entered in a **list of local mechanisms** (name, feature, what it does, the shared mechanism it resembles if any),
   kept beside the guard.
3. **Promote at the second user.** When a second feature needs the same shape, the mechanism is promoted to the shared layer:
   its registry moves, both features register into it, and the first feature's copy goes. Promotion is its own small piece of work
   with its own record, done before the second feature is built, not after.
4. **Promote to the core** only what every world needs (a referent kind for the resolver, a condition predicate everyone reads).

Why "the second user" and not the textbook third: here a copy spreads within a day (the wave built four stages in one day, A §7.4),
so waiting for a third copy means cleaning up two.

What this changes in practice:
- A brief says, for each new behaviour, which of the three it is: an existing registry, a local mechanism, or a promotion.
- A review checks that a local mechanism touches no shared file, and that no second copy of a listed local mechanism is being
  built.
- The surveys' list of missing patterns becomes the first promotion queue. Every entry already has two or more copies today, so by
  the rule each is a promotion that is due. They are not all built at once. They are ordered by which content waits on them (§5).
  Said plainly, since it can read as a contradiction: **for the code that exists, the lifecycle does not reduce the work; it reduces to
  a priority queue** of overdue promotions. Its real effect is on what is built from here on: no general mechanism is designed
  before a feature needs it, and a feature that needs one it does not find builds it locally, inside its folder, not as a branch in a
  hub.

## 5. The shared mechanisms: which first

All of these have two or more copies today (the surveys' counts). The order is by what the frozen content needs next (stage 5's
works, W-106; stage 5b, W-107; the interface, W-109), and by risk to calibrated behaviour.

| Mechanism | Copies today | Its registry and extension points | Content waiting on it | Risk |
|---|---|---|---|---|
| **Act effects** (yield kinds) | 1 hub, 22 branches, 21 kinds | yield kind: `apply(here, mind, tech, site, a) -> {got, word, data}`, `ready`, `site`, its practice rule | every new act; the capacity model reading every kind | low: byte-identical journals |
| **Resolver** | 12 (B) + 9 (C) + 5 (D), overlapping | referent kinds (person, building, parcel, good, craft, set, act face, option) with `aliases` on rows | W-109's parse; World 0b's refusals (L-189) | medium: parses agents' text; live replies as a fixture |
| **Conditions** | 4+ (book, pulses, landmarks, founders, signs' `if`) | predicates, each declaring what it reads and its words | the book's "seen" rules; the founders' lines; 5b's runs on conditions | medium |
| **Sign names and subjects** | 5 row formats, ~20 walkers | subject kind: walker, context namespace, tables; rows named, `rank`, `replaces`; act bundles on the act or craft row | W-103's signs design; the book reading signs by name | high for the stimulus: needs prompt snapshots and the keyed-draw decision |
| **Works** | 9 | work kind: target, units, who may join, effect at the end, in-flight state | stage 5 (u7, works in sections, site material, D2-357) | medium: schema change, in-flight works migrated |
| **Lives and wear** | 9 | wear kind: clock (uses, nights, seasons), what wears it, mending inputs | the oven, millstones, weir, house and fence mended by one act | medium to high: weir wear (D2-210) and shelter levels are calibrated |
| **Keeping by risk and remedy** | 7 loss rules | risk rows (damp, flies, frost, vermin, fire); a place's remedies | 5b part 1 (taking, making and stores) | low to medium |
| **Draws from ordered sources** | 6 loops | a need, an order of containers, holds, the shortfall | the meal order (D2-339), fuel, inputs | medium |
| **Stocks: habitat and couplings** | 9 seeders, 6 coupling readers | species row `habitat`, `effects`; the renewal rule returns changed fields and declares its context (A §8) | W-108's general waters (resident fish from the generator) | medium to high: calibrated takes |
| **Records with terms, matching, familiarity, the mind record** | 5, 7, 3, 7 | term kinds with settle hooks; match rules; curve classes and ways in; one writer and renderer of dated records | people's systems; less urgent for the experiments | medium; the old learning path stays for replay |

## 6. What a system owns (D2-354)

Taken from the four surveys' verdicts, and consistent across them:

| System | Owns, inside its folder | Meets the rest only through |
|---|---|---|
| The wild food web | its eating, condition and breeding; its kinds' and foods' specifics as row fields | draw out and return; coupling rows; its sign subject |
| The runs | movement on the river network, the cue | the take mechanism; `share_run`; condition predicates it registers (`spate`) |
| The climate | a driven layer with its own tables | condition predicates; never its internals |
| The generator | its catalogue, terrain to ecosystem to cover, by name (legitimately) | writing rows' values the engine reads; never parallel numbers |
| The founders' lines | their prose (D2-268) | template rows with declared conditions and fills; numbers from rows |
| The bots, memory, the journal | their own policies and infrastructure | reading rows and signs' thresholds; never copying a constant |
| Buildings, farming, life | tiers and rooms, holdings and shares, stages | properties on their rows; known-line rows; their context namespaces |

## 7. What this does not fix, and what does

- **Speed and one test world** (A §7.4, B §7, C §6). Four stages built in one day against Eelmouth. A branch on a name passes every
  test on one world. The fixes are process: the named-branch guard (a list that only shrinks), the load check failing the world
  build, a world-variety test (every feature run on at least one generated world besides its own), and a "built generally?"
  column in every audit (B §7). Proposal step 5 writes these into `how_we_work.md` on Zach's word.
- **Replay.** Old paths are kept alive for replay with no rule for when they may go (C §6). A replay policy is needed, or every
  promotion leaves its old copy behind (question 3).
- **Experiments.** Every change to a rendered line changes the stimulus (D §10). The migration runs after W-111's tag, never under
  a running experiment.
- **Visibility: a diagnostics stream** (Zach, 24 Nov: "there is no unified error logging or logging stream at all"). True: the
  journal (`journal.py:21-36`) records steps, requests, events and state changes, but nothing about the engine itself; the code has
  21 broad `except` sites in `engine/` and `wild/`, and only `infra/llm.py` logs. Every regression this week was found by hand
  (wave_regressions.md, build_gaps.md, World 0b's refusals, L-189). Proposed: one journal table, `diagnostics`, written by one call
  (`w.note(kind, where, detail)`), with a small fixed vocabulary: `load_error`, `skip` (a row or step dropped), `fallback` (a default
  used), `refused` (an act refused, with a reason code). Constraints so it is safe for experiments: written to the journal only, never
  to `World.s` or a checkpoint (replay's checkpoint comparison is untouched); no randomness and never shown in a prompt; left out of
  golden-journal comparisons; old journals load without it. It is the same change as two others in this target: the load check
  writes its failures there, and structured act results (`{kind, text, data}`) give each refusal its code, so refusals counted by
  code would have found L-189's faults with a query. "No silent failure" is already W-111's scope (stable_engine_for_runs.md), so
  the stream belongs there, before the tag; W-112's load check writes into it. Posted on the board; not built.

## 8. The first build (outline; step 4 gives it in full)

In small merges to `main`, after W-111's tag, each checked against golden journals and prompt snapshots (feature_packages §8):

1. **The registry form and its load check** over the existing tables (`ITEMS`, `TECHNIQUES`, `FITTINGS`, `COVERS`, `RESOURCES`,
   `PROCESSES`, the wild kinds, `VERB`), with every side table keyed by names declared as a field of its rows' schema. No behaviour
   change; it will find errors at once (B: `"oats"` in `KIND_GOODS` is no item).
2. **The named-branch guard** (reporting first, then failing on growth) and the list of local mechanisms.
3. **Registrations replace import-time edits**: `register_*` into declared fields; the primitives table assembled from
   registrations.
4. **The hubs become registries**: yield kinds; seed steps; the night as phases (feature_packages §6); sign subjects and walkers.
5. **Promotions in the order of §5**, each with its content: works before stage 5 resumes; conditions and sign names before the
   book's fixes; keeping and draws with 5b.
6. **Folders move when a feature is next touched** (feature_packages §9's strangler path), not as a phase of their own.

## 11. A feature's folder (exploration, from Zach's question, 24 Nov)

Zach: "what [does] the structure of [a] feature folder look like? Would it be good to make them all require things [written] up in
a certain way, like they have any registered data and then X folder with private mechanisms etc?"

Yes: a fixed layout of **known names, each optional**. The loader reads a package only from these names, so where a thing lives
says what it is. A package without local mechanisms simply has no `local/`.

```
cybertron2/packages/water/
  __init__.py      the manifest: name, requires, optional, standard; its summary and the decisions it builds (§12)
  schema.py        fields it adds to other registries' rows (`in_water` on gear), and the schemas of registries it owns
  rows/            its data, one file per registry it adds to: items.py, techniques.py, gear.py, covers.py, signs.py, lines.py
  behaviours/      what it registers into shared registries: yields.py, renewal.py, phases.py, seed.py, context.py (its sign
                   namespace and walker), conditions.py (predicates it adds: `spate`, `iced`)
  local/           its private mechanisms, each one module in the registry form, each declared in the manifest as local, with
                   what it does and which shared mechanism it resembles; no other package may import from here
  with_wild.py     registrations that need another package too (`requires: [water, wild]`)
  tests/           its tests and fixtures
```

Three rules make it hold:
1. **A package imports only the core, the shared mechanisms, and the packages it declares.** A test enforces it (feature_packages P1).
2. **Nothing outside a package imports its `local/`.** A second package that wants a local mechanism fails that test. That
   failure is the promotion signal (§4), made mechanical.
3. **Rows never hold code beyond a behaviour's name and parameters**, except a package's own sign and line conditions where QA-2
   allows lambdas.

The shared mechanisms have the same layout under `cybertron2/mechanisms/<name>/`, without `with_*`. The core has its own folders
(feature_packages §3).

## 12. Documentation as data (exploration, from Zach's idea, 24 Nov)

Zach: "working in the documentation into part of the data as requirements ... a thing's type can also declare certain types of
required documentation to accompany [it]. This means we [can] do the whole wiki generated from the current code because any private
mechanism or thing etc has the required descriptions, and these must match how things actually work, and this also bridges the
translation of spec / proposal into code ... completion audits could compare all of this."

It extends a rule he has already decided for acts. D2-350: every act and technique has required descriptions, and "an act or
technique without them is a build error". The registry form (§2) is the place for it: each registry's schema names its required
documentation fields, and the load check enforces them.

**How it would work.** A page has two parts. The first is **generated from what the engine uses**, so it cannot drift. The second
is **written**, kept short, and required:

| On every... | Generated (true by construction) | Written (required) |
|---|---|---|
| registry | its schema, behaviours, and the rows in it; who owns it | `doc`: what it is for, in a few lines |
| row | its fields, its links both ways (what it names; what names it), `requires`/`unless`, its package | `doc` for kinds whose rows are not self-explaining (a process, a set method, a work kind); none for a plain good |
| behaviour (shared or local) | the context it declares it reads (enforced: reading outside it fails the declaration test, feature_packages §5), the result it returns, which rows choose it, its phase and order | `doc`: what it does and the rule it follows (a formula, a threshold) |
| package | its registrations by registry, its local mechanisms, lines of code beside rows of data (P8) | `summary` |
| all of them | `decided: [D2-210, ...]`: the decisions it builds | |

**The bridge to the spec.** `decided` gives a trace in both directions, which `records.py` can check:
- **a live decision that nothing cites** is unbuilt, or built and not marked;
- **a registration that cites nothing** was built without a decision (the retrospective-proposal rule, README 3a);
- **a citation of a replaced decision** is stale code, or a stale citation.

That is the completion audit that build_gaps.md did by hand ("designed against built"), as a query.

**The wiki.** A generator walks the registries after load (with every package on) and writes one page per registry, row kind,
behaviour and package, with the links. It writes into the Obsidian vault (D2-240), beside the spec and the records, so a page about
the weir links to D2-210's spec text and back.

**What could go wrong:**
- **Written text drifts.** The prose can be wrong, and no check can read prose against code. Mitigations:
  - keep the written part small, and make the generated part carry the facts: what a behaviour reads and changes, its parameters
    with their units and clocks;
  - review each `doc` with its code (step 5's checklist);
  - let the generated "reads, writes, chosen by" sit next to the prose on every page, so a reader sees a mismatch.
- **Boilerplate.** Required fields filled with "This does X". Required prose is limited to kinds that need it (above), never on
  every row.
- **Stimulus leak.** D2-350's descriptions are shown to agents. Engineers' documentation must be a **separate field**. Otherwise
  engine terms reach the prompt, or editing a doc changes the experiment. Proposed: `does` and `args` are agent-facing, in the
  world's words; `doc` is engineer-facing, never rendered into a prompt (a test checks no `doc` text appears in prompt snapshots).
- **Backfill cost.** 96 items, 161 techniques, 40 acts, 536 sign rows, plus every behaviour. The generated half costs nothing. The
  written half is required for new registrations at once, and reported (not failed) for old ones until each is next touched.
- **False completeness.** A cited decision proves intent, not behaviour. Behaviour is still proven by tests and golden journals.
  The trace shows where to look, not that it is right.

**Refined with Zach (24 Nov):** "I think prose is important for different mechanisms etc for what they actually do, probably more
so than eg a cow? But it means eg you could click into the water section of the wiki and it shows all the water tool or creatures
etc, and you can see a generated changelog of how things were updated."
- **Prose where the behaviour is.** Written documentation is required, and substantive, on every behaviour and mechanism, shared
  or local: what it does, the rule it follows (the formula, the thresholds), what it is for, its edge cases. On rows it is
  optional except for kinds that are themselves mechanisms in miniature (a process, a set method, a work kind). Two checks keep
  mechanism prose honest. The first is a **reference check**: every field, context key or row a `doc` names in backticks must exist
  in the behaviour's declared context or schema, so a renamed field fails the load. The second is a **staleness mark**: each `doc`
  stores the hash of its behaviour's source when it was last written or confirmed. When the code changes and the doc does not, the
  page shows "doc older than code" and hygiene lists it.
- **Browsing by feature.** The manifest gives every registration its package. So the wiki has two ways in: by package (water: its
  gear, kinds, processes, signs, local mechanisms, conditions) and by registry (all gear, whatever package). Rows from `with_wild.py`
  show under both packages.
- **A generated changelog.** A text diff of `rows/` is noise. The changelog is instead a **diff of registry snapshots**: at each merge
  to `main`, the loaded registries (rows, schemas, each behaviour's source hash) are written as one JSON. Two snapshots compared give,
  per row or behaviour: added, removed, field changed from and to, behaviour's code changed. Each change carries its commit, date,
  thread and decisions from the commit's trailers (D2-235). Stable names (P6) make this work; a rename carries `renamed_from`. The
  journal already stores the data tables each run read (`journal.py`, the `data` table), so a run's page can say which version of
  each mechanism it ran on, and a mechanism's page which runs used each version.

**Assessment.** A good idea, and cheap once the registry form exists: most of a page is the registry's own data. Its strongest
part is the `decided` trace, which turns the spec-to-code audit into a query. Its weakest is the prose, and it is safe only if the
written part stays small and separate from agent-facing text. It belongs in phase 1 of the migration (the registry form and its
load check), at about 1 to 2 more builder-days for the generator and the trace check.

## 13. The systems around the engine (exploration, from Zach's question, 6 Dec)

Zach: "aren't there some systems that are related to the engine but not actually part of it? Eg the world generator, the
population seeder, the visualiser etc? What are these and how should they fit in?" Read from the imports on `main` at abee8c4e.

**What they are, by their relation to a run.**

| Relation | System | Where today | Lines |
|---|---|---|---|
| **Before: builders** (make a world file) | the land generator: a world file with gaps to a complete one | `landgen/` | 4,167 |
| | the society with a past (family trees from founding couples) | `engine/generate.py` | 466 |
| | livelihoods' pin and fill, with the founders' seeded lines inside the fill (`livelihoods.py:469`, `:486`); run by a maker (`make_eelmouth.py:86`), not by the generator | `engine/livelihoods.py`, `engine/founders.py` | 529, 2,103 |
| | the makers (Eelmouth, the probes) and variants (one village cut from a region, empty roads) | `specs/make_*.py`, `engine/variants.py` | part of 4,274; 68 |
| **Beside: analyses** (read a world, predict) | the capacity model (people supported, buffers, the labour share); the gate check | `capacity/`, `engine/capacity.py`; `landgen/gate_check.py`, `gates.py` | 2,559; |
| **During: players** (answer a prompt) | the models through `infra/llm.py`; the livelihood bots; a person at the keyboard | `infra/`, `engine/bots_livelihood.py`, `engine/api.py` | 765, 793, 189 |
| **After: readers** (read the journal) | views and the chronicle; c2viz (the drawn world, the timeline, the site, publishing); publishing to the dataset | `engine/views.py`, `chronicle.py`; `c2viz/`; `infra/publish.py`, `publish_hf.py` | 231, 149; about 2,700 Python and the js |
| **None** | the first prototype: the round-loop engine of October, still `python -m cybertron2`, still tested; three of its top-level modules are still used (`world_checks.py` by a maker, `fuel_budget.py` by a test, `publish_hf.py` by `engine/exchange.py:201`) | `cybertron2/*.py` | 2,148 in all |

Branching (`engine/branch.py`) is not a satellite: it is the core's replay (§3).

**What the imports show.** The folders are not the boundary:
- `wild/` is engine code outside `engine/` (the engine imports it 146 times). It is a feature, not a satellite.
- Builders, players and readers sit inside `engine/` (generate, founders, livelihoods' fill, bots, api, views, chronicle, variants:
  about 4,500 lines).
- Three dependencies run backwards: the day loop's module imports the capacity model (`run.py:813`, the day-0 baseline) and the
  gate check (`run.py:847`), and the exchange imports the prototype's publisher (`exchange.py:201`). The engine depends on its
  analyses.
- The capacity model is half sound. It calls the engine's own functions where they exist (`yields.dist`, the renewal rules;
  `outcomes.py`, "one description of what an act can give, used two ways", is the right pattern). Where they do not exist it
  copies: eating "as night._eat" (`capacity/model.py:5`), and rows read by name (`cover == "field"`, `t == "hunt"`,
  `TECHNIQUES["milk"]`, `sources.py:56`, `:118`, `:185`). Each copy drifts, silently, when the night changes.
- The bots read `World.s` directly (31 sites in `bots_livelihood.py`), not what a person is shown. That is fine for testing the
  engine. It is a confound if a bot arm is read beside model arms as "a competent person", since it sees more.
- c2viz has the right shape already: `touch.py` is the one file through which it touches the engine, and its `check()` lists any
  name the engine no longer has. But it reads the **live** tables, while a run freezes its tables in the journal
  (`journal.py:71-76`). c2viz/ENGINE.md says the tables are "frozen per run", but nothing in c2viz reads the journal's `data`
  table, so an old run is drawn with today's rows. The freeze takes the upper-case tables of `data.py` and `signs.py` (91 of them);
  `VERB`, the wild kinds (`wild/kinds.py`), livelihoods and the founders' templates are not among them.

**How they fit: four contracts, one direction.** Satellites depend on the engine's registries and journal; the engine never imports
a satellite.

1. **Builders write a world file, and nothing else.** Their output is row values and the world record, which the world build's
   seed steps install (§8 step 4). They run as a pipeline of stages, each adding to one file: land, ecology, settlement, society,
   livelihoods, the founders' lines, a maker's pins. O-4's backward family-tree build is one such stage. Two things follow:
   - "a generated world carries the physical world entire" (how_a_day_runs.md §4, collapsing) becomes a property the load check
     tests on the pipeline's output;
   - the livelihood fill (with the founders' lines) becomes a stage every world passes, not a call only makers make. Today a
     generated world gets livelihoods only for pinned households (build_gaps G68). Its output stays in the world file, where the
     gate check already reads it (`gate_check.py:38`).
2. **Analyses read a world file and the registries, and call the mechanisms' own functions; they hold no physics.** Where the
   engine's behaviour is inline in a procedure (the eating order in the night), the fix is the promotion already queued (draws from
   ordered sources, §5), after which the capacity model calls it. A test compares its prediction with a bot run on a reference world,
   so drift shows. The start checks (day-0 capacity, the gate) move out of `engine/run.py` into a **runner**: it checks the world,
   opens the journal, wires the players and calls the day loop. The engine's run is the day loop only.
3. **Players answer a prompt in the reply schema.** A model, a bot and a person get the same view and send their reply through the
   same parse. A bot that needs more (an engine-test bot) declares itself privileged, and the journal says so.
4. **Readers read a read model the engine exports** (corrected in §15 item 8; first written as "the journal only"): its events, changes, checkpoints and frozen registries, through query functions the engine exports, never the live tables.
   `touch.py` becomes the general pattern: each satellite has one touch file, checked by a test. With every registry frozen at a
   run's start (not only `data.py`'s; §12's snapshots), a run is drawn and explained with the rows it ran under.

**Features reach the satellites through their rows, not through satellite code.** The acceptance test (§5, set gear) widens: a new
kind of water gear is one row, and it is **placed by the generator, counted by the capacity model, drawn by the viewer and
documented in the wiki, with no satellite file edited.** So the registries carry what each satellite needs:
- placement and habitat fields for the generator;
- flow fields for the capacity model (partly there: `draws`, `gives`, the yield kind);
- drawing fields for the viewer (as `seen` and `EVENT_EXTENT` are now);
- §12's doc fields.

A feature folder holds a `for_<satellite>.py` only for what a row cannot say, registered into that satellite's own registry, so the
dependency still points from the satellite to the registry.

**Where they live.**
- `cybertron2/engine/` holds the core, the mechanisms and the features (`wild/` moves in).
- Beside it, by contract: `build/` (landgen, generate, livelihoods' fill, the founders' filling, variants), `analysis/` (capacity,
  gates), `players/` (the llm adapter, bots, api) and `runner/`. Readers join `c2viz/`.
- Moved when touched, as the feature folders are (§8 step 6).

This also changes §3's and §6's placing of the founders and the bots: they are builders and players, not engine features. And it changes map.md's layer totals: the generator's 18 mechanisms and the bots' 2 leave the feature layer, which leaves about 18
there. That sharpens map.md §2's point: the features' specifics live inside the mechanisms. It also answers half of question 5
below: the generator keeps its catalogue by name, outside the engine.

## 14. What else to settle before scoping (exploration, 6 Dec)

Ranked by whether it changes the scope or the estimate.

**Changes the scope; settle before scoping:**
1. **Settings that select whole code paths** (QA-6).
   - `CORE.on`, `VW.on`, `EVN.on`, `SH.on`, `CL.on` and the packs choose different prompts, parses, evenings and climates. The old
     paths stay for replay (how_a_day_runs.md §3).
   - Each live path must be migrated or frozen, so every promotion that touches a prompt, the parse or the evening is multiplied by
     the number of paths still run.
   - With the replay policy (QA-3), worlds off the standard settings (`run.py`'s `STANDARD`: view beliefs, evening, tags, ages)
     freeze at a commit, and the migration covers one engine.
   - This is likely the largest single lever on the estimate, and it is unmeasured.
2. **Who owns the state** (QA-7).
   - `World.s`'s shape is already declared and versioned, more strongly than first written here (corrected 7 Dec, contracts.md
     §2): `schema.py` lists every table's fields and `today`'s keys, at version 15, with a fingerprint per version, and
     `tests/test_cybertron2_schema.py` fails on an unlisted field in a bot run's checkpoints (D4-100).
   - What it lacks is **owners, types and units**. `today` holds about 40 keys with no owner, written by acts and read by the
     settle and the night.
   - Proposed: each feature declares its state keys (in `World.s` and in `today`) and their shape, as a fragment the core assembles
     (§3: "its schema from fragments"). Reading another feature's key is declared like `requires`.
   - Without this, the folders isolate code but not data, and features keep coupling through `today`.
   - It belongs to step 1 and adds perhaps 2 to 3 days. I have not counted the keys outside `today`.
3. **Names across registries.** The prompt and the parse see one flat namespace. The hunting method `drive` already collides with
   the herd act `drive` (Q-109), and collisions grow as packages add rows. Proposed: the load check fails a world where two rows the
   resolver can reach share a name or alias. This belongs with the resolver.
4. **Whether the satellites fall under the guard and the load check** (QA-8, with §13's contracts). The capacity model and the
   generator branch on names too; outside the guard, the named branches would move there. Recommend: the guard covers all of
   `cybertron2/`, with the generator's catalogue marked legitimate.
5. **Re-baseline the map and the estimate.** Both are dated 82f8b92c (24 Nov). Since then, main has the interface rebuild
   (`iface.py`, with a load-time `check` that raises a `RegistryError`: the first piece of the registry form on main) and twelve
   days of fixes. Rerunning `map_extract.py` and the branch counts takes about half a day and comes before scoping.
6. **Many sessions on the same files during the migration.** Phases 1 and 2 rewrite `data.py` and `verbs.py`, the shared tables and
   the hub that every feature edits. Either the freeze on new content (Q-101) holds through phases 0 to 2 (9 to 15 builder-days),
   or each phase lands as small merges with its files posted as locked on the board. Recommend the freeze.

**Changes the design, not the estimate; can be settled while building:**
7. **How features talk to each other.** Today: direct calls from the hubs, `today`, and result text. Target: through declared state
   (item 2), events in the journal, and phases. Recommend: a feature calls another only through what that one's manifest declares
   public.
8. **The runner and the day loop** (§13, contract 2). `engine/run.py` holds the day loop, the start checks, the command line,
   prompt assembly and the parallel calls. Split it in phase 2, with the night and the settle as phases.
9. **Cost by feature.** Once prompt lines are named slots, `infra/llm.py` can count tokens by the feature that wrote each line. This
   is cheap later and not needed now.
10. **Performance.** I have not measured the engine's own time per day against the models'. Conditions compiled at load should be
    no slower than today's walkers. Measure before the signs promotion, not before scoping.
11. **The first prototype** (`cybertron2/*.py`). Retire it to a tag, as Cybertron 1 was, unless something still uses it.

**Already held, not open:** keyed randomness. Every draw in `engine/` and `wild/` goes through `w.rng(key...)` (`world.py:396-398`:
97 calls, none from a shared stream), keyed by purpose, day and entity (`"wild-set", w.d, cid`), so adding a feature does not shift
another's draws. Within one key, draws are taken in sequence; that is each feature's own business. What remains is noticing's one sequence per
person per day (feature_packages Q4), which is already in the signs promotion.

**Out of this thread:** the grid, coupling the weather, the units basis. They are world design, not architecture.

**Evidence for §12 since 24 Nov:** §12 is the deferred "wiki of the world's rules, generated from the development process" (L-129) made concrete. 103 of 161 techniques have no `does` (Q-112). A required doc field failing the load check would
have caught every one of them.

**Phase 0 has not landed.** There is no diagnostics table in the journal (`journal.py`, `TABLES`), there are no golden journals or
prompt snapshots in `tests/`, and the 24 Nov board post has had no reply. W-111's tag waits on Zach (Q-110). Every phase depends on
phase 0.

## 15. An independent read, and the architecture revised (6 Dec)

At Zach's ask ("Could be good to consult with fable about design"), a reviewer on a different model read the code first, wrote its
own architecture, then read this draft. Its report is summarised here. Its main claims were checked against the code:
- `packs.CURRENT` is a module global (`packs.py:19`), reset by every `Here()` (`here.py:17`) and read bare (`verbs.py:878`);
- `Here`'s private world (`._w`) is reached from 73 places outside `here.py`;
- 1,034 imports in `engine/` sit inside functions;
- `wild/areas.py:20`, `:140` import the generator (a fourth backward import, besides §13's three);
- `data.py` defines `MODIFIERS` twice (`:813`, `:1277`; not a merge artefact: packages A and B, built in parallel on 23 Oct, each added it, ff52fb35 and a1db4346);
- c2viz rebuilds a `World` from the spec and a checkpoint (`c2viz/touch.py:44-47`, `:72-74`) and uses `Here`.

One claim was wrong: the change log does have readers (`views.py:115`, `c2viz/source.py:40`, `c2viz/timeline.py:64`). What has none
is a check that a checkpoint plus the logged changes gives the next checkpoint.

**Where it agrees.** The spine holds and is not redesigned: the state, the chokepoint, keyed draws, journal and replay. It found the
same four breaking shapes (§1.2) independently.

**What it changes, and what this draft now takes from it:**

1. **What counts as engine:** anything whose change can alter a run's journal or prompts for a given world file and seed.
   Everything else is a satellite (§13). Taken.
2. **The minds are their own part, not core.** Senses, noticing, memory, the prompt, the interface and the parse are the
   experiment's instrument: any edit changes the stimulus. They get their own boundary, their own snapshot tests, and possibly
   their own version recorded per run. Features register sign rows and prompt lines into them and never import them. The `Here`
   boundary, which protects what a person may know, leaks in 73 places, and §1 missed it. Taken; §3's core shrinks.
3. **The Rule as a first-class kind:** a pure function of parameters, a row and a context, which a phase, the capacity model and
   a bot all call (functional core, imperative shell). `renewal.py`, `outcomes.py` and `night.spoil_rate` (`night.py:335`) are
   already rules; the meal loop (`night.py:85-200`) is a rule welded into a procedure, which is why the capacity model copies it.
   This is what makes DA-2 hold over time. Taken.
4. **State ownership is the centre, not a later item.** Each feature declares its state fragment (§14 item 2, QA-7). Taken, moved to
   step 1.
5. **Per-world context, not module globals.** `packs.CURRENT` is a hazard whenever two worlds share a process (branch arms, the
   capacity model, c2viz, tests); no bleed has been shown. It is mechanical to fix. Taken, into step 1.
6. **"One registry form" was designed before two registries exist in it.** That contradicts §4's lifecycle. The replacement: build
   three registries plainly, each a dict, a decorator and its own check (as `renewal.py` and `iface.check` are), then extract what
   they share. §2's form becomes the expected result, not the first build. Taken.
7. **The named-branch guard is a noisy measure.** A baseline of 1,600 sites with 300 marked legitimate will be argued over. Four
   objective counters that may only fall replace it as the failing guard:
   - backward imports (now 5);
   - imports inside functions (1,034);
   - `here._w` outside `here.py` (73);
   - tables defined twice.

   The named-branch count stays as a report. Taken.
8. **Readers use a read model the engine exports, not "the journal only".** c2viz needs a `World` and `Here` to read a checkpoint.
   The contract becomes: the engine exports a read model (a checkpoint, the run's frozen tables, query functions); readers use
   only that, through their touch file. §13 contract 4 is corrected.
9. **Cut or defer:**
   - the condition grammar: give each sign a stable name, and the book matches names (QA-2's recommendation changes to "names
     first; a grammar only if names prove short");
   - the fixed folder layout: a one-module feature with a manifest is allowed, since 33 engine modules are under 250 lines;
   - in §12, the decision trace, the staleness hashes and the snapshot changelog are deferred; the generated listing is kept.

   Taken, as revisions for Zach to confirm in QA-1 and QA-5.
10. **Promotions are content work, not the architecture programme.** The surveys' copies (nine works, nine wears) are similar shapes
    with separately calibrated numbers. Merging them for uniformity alone is most of the 35 to 52 days. estimate.md already paced
    them by content. The reviewer goes further: none is done unless content touches it. Taken.
11. **The riskiest assumption is that the preconditions will be granted.** Every phase waits on a content freeze (Q-101) and a tag
    (Q-110). Twelve days on, phase 0 has not landed. (First written here as "the engine has grown by 1,369 lines": wrong. That growth was on 24 Nov itself, after this draft's base commit; since 25 Nov the engine has gained 148 lines, so the freeze held. Corrected in §16.) The first step must need neither.

**Where this draft keeps its own position:**
- **Shared mechanisms stay a named part.** The reviewer folds them into the world rules. The difference is small: a mechanism is
  a feature others register into. It keeps its name because the lifecycle (§4) needs a place for a promotion to land.
- **Hooks stay narrow** (three users: `book.py:987`, `agreements.py:370`, `buildings.py:394-395`), as the reviewer also says.

**The architecture, revised.** Inside the engine are five parts, each importing only those above it:

| Part | Holds | Today |
|---|---|---|
| 1. Kernel | state tables and their fragments' schema; `apply` and the generic primitives; causes; keyed draws; the calendar; the per-world context (which rows are on); the place-scoped gateway an act writes through; the journal's writer; a plain registry helper. Names no feature. | half of `world.py`; `schema.py`, `packs.py`, `journal.py`; part of `here.py` |
| 2. World rules | features and the shared mechanisms promoted from them. Each contributes rows, a state fragment, primitives, act handlers, rules (pure), phases and seed steps. | `farm`, `herds`, the wild (`engine/wild.py` and `wild/`, merged), water, `process`, `stores`, `gear`, `roads`, `life`, `climate`, `agreements`, `book`; most of `night.py` and `verbs.py` |
| 3. Minds (the instrument) | signs and the noticing rule, memory, the prompt, the interface registry, the parse and the resolver. It collects what features register and writes only the mind tables. | `signs`, `perceive`, `memory`, `prompt`, `core`, `view`, `iface`, `shapes`, `tags` |
| 4. The day | the ordered phase list (one hand-ordered table, no sort), the act loop, a day context, the player port | `run.py`'s loop, `night.night`'s order, `evening`, `fuse`, `settle`, `parties` |
| 5. Run harness | resume, branching, the command line, the start gates, cost | the rest of `run.py`, `branch.py`, `api.py` |

Outside the engine are the satellites (§13): build (DA-1), analysis (DA-2), players, readers. The prototype retires to a tag.

**The kinds of things:**

| Kind | Example |
|---|---|
| state table, owned by one feature | stocks on parcels; `wild` |
| row, static and switchable | a technique; a wild kind |
| primitive, the only writer of world tables | `transfer`, `set_wild` |
| rule, pure | a renewal rule; spoilage |
| act handler, returning a result object | the yield kind `stock` |
| phase | regrowth; the wild's night |
| seed step | install waters |
| sign row, named | a run's dawn cue |
| query, a read-only derivation | what a parcel holds |
| player | model, bot, person |
| stage | ecology; livelihoods |
| reader | c2viz |

**Patterns adopted:**
- registries with load checks, kept plain;
- functional core and imperative shell (rules);
- command and result objects for acts;
- an explicit phase list with a day context;
- ports and adapters for satellites;
- the generation pipeline;
- per-world context;
- state fragments;
- replayed journals, prompt snapshots and the checkpoint-plus-changes property test;
- counters that only shrink.

**Patterns rejected:**
- full entity-component-system (few entity kinds, and speed is not the constraint);
- plugin discovery or an event bus (the order of effects is the stimulus, so registration is one explicit ordered list);
- full event sourcing (checkpoints and recorded replies already give replay);
- topologically sorted phases;
- a long-lived refactor branch.

**The first step, revised.** Store three or four bot-played journals (no model cost) as fixtures, and replay them strictly under the
current code on every change, with the replay that already exists (`journal.py:117`, `:154`). Add prompt snapshots and the
checkpoint-plus-changes property test. This is test code, not engine code: it needs no freeze, no tag and no approval of the target,
and every later step rests on it (offer OA-1). The first structural change after it is the yield-kind registry with result objects
(`verbs.py`'s switch), since every new act edits that hub and the change can be shown to be byte-identical.

## 16. A second read: the history, Zach's concerns, and the deferred work in this architecture (6 Dec)

At Zach's ask, a second reviewer read three things:
- the whole history (2,330 commits since 4 Oct);
- the documentation and process;
- Zach's recurring concerns, quoted from the decision rows and audits.

It then sketched seven of the largest deferred threads in §15's architecture. Checked in the code and history:
- the engine gained 148 lines after 24 Nov;
- the only CI job (`.github/workflows/records.yml`) runs the records check and no test, and says "a direct push to main cannot be refused";
- `livelihoods.fill` is called only from `make_eelmouth.py:86`;
- `landgen/write.py:84` writes `river` only as river, brook or none;
- `signs.py:2476` skips the generic run rows for the three kinds `wild/river.py` names.

**What the history shows.** The spine was set in the first days and held. Since then, everything has attached at the joins.
- **A few hub files take every thread's edits.** Between 20 and 24 Nov, `verbs.py` was changed under eight threads. Since the
  split, the most-changed files are `data.py` (75 commits) and `verbs.py` (69).
- **The unit of the history is the work package, not the feature.** Tests are named after briefs, and 39 of 158 proposals are
  "retrospective".
- **Each wave had one test world.**
- **Several engines live behind settings.** A line was built into a prompt path that no live world takes.
- **Redesign by replacement.** Almost nothing is reverted, so old paths stay.

On process, what holds is what is checked mechanically at the moment of writing: ids, items, the chokepoint. What is written as a
rule holds until the next hand-over. Zach's words show this most often:
- "I shouldn't have to tell you again every single time" (D2-353, 24 Nov);
- "I seem to keep aiming for supposedly general architectures and then they break and you build around them" (24 Nov);
- "If we build a type of action and don't describe it then it pretty much doesn't exist!" (D2-350);
- and, against over-correcting, "or be too rigid that the only way to keep building quickly is turn back to ad hoc fixes" (D2-354).

**What it changes in §15:**

1. **Enforcement comes first, not fixtures alone.** Load checks stop a world from building, so they enforce themselves. Counters
   and replays do not: nothing runs them, since no CI runs a test. So the first step (OA-1) becomes the stored replays plus a CI
   job on every push. The job runs the replays, the prompt snapshots, the four counters and the load check, on several worlds.
   That conflicts with D2-355 ("Only run relevant module tests"), which is about what sessions run, not CI. The question is
   asked as QA-9.
2. **The fixtures cover more than one world:** Eelmouth, an old world, and a generated one (estimate.md phase 0 had this; §15 lost
   it). A suite on Eelmouth alone would enshrine the fitted world.
3. **The settings-path freeze (QA-6) comes before any registry work.** Otherwise every snapshot and counter is multiplied by the
   paths. A line built into a dead path is the history's own example.
4. **The cheap half of the decision trace is restored** (§15 item 9 had deferred all of it). Keep `decided: [...]` on
   registrations and the query "live decisions nothing cites". The audits found 40 of 74 design gaps built nowhere, and 47 of 79
   untracked. Hashes and the changelog stay deferred.
5. **No hand-kept list.** The list of local mechanisms (§4) is generated from manifests, not kept beside the guard. A one-module
   feature declares its public names, and the import test checks them; that is the promotion signal where there is no `local/`.
6. **Names unique by construction:** state keys, sign names and predicates are namespaced by feature, as DV-1 did for ids. §14
   item 3 only detected a clash.
7. **Splitting `data.py`'s rows into per-feature files comes early.** It is the most-edited file, the change is byte-identical, and
   (inferred) it removes as much merge traffic as the yield-kind registry.
8. **Say which steps go ahead on defaults.** Zach's queue is the slowest part (54 open asks). Each step in §8 states whether it
   waits on him.

**Missing kinds, found by building the deferred threads in this architecture:**

| Thread | What it stresses | Verdict | What it needs added |
|---|---|---|---|
| Works (stage 5, W-106) | promotion | works with changes | versioned state fragments with migration as a seed step; a parts registry |
| Waters made general (W-108) | builders | works | **a world-file schema** naming the stage that writes each field and the rule that reads it (the fisher's lore reads `river_class`, which nothing writes); sign rows derived from another registry's rows; a named calibration lever |
| Signs (W-103) | minds | works | where the sign and prompt-line registries live (the kernel: minds sit below the world rules, so they cannot import features); queries declared by the owning feature; the instrument's version per run, definite |
| Environment and weather (W-49, W-51) | coupling | works with changes | others write a feature's state only through its primitives; **named predicates** kept as a registry (only the combinators are cut); rules that draw, in a distribution form (as `outcomes.py`); a static layer (the kept land) |
| Forays (W-12) | the day, players | works with changes | **an engine-side model call that is not a player** (recorded, costed, with a deterministic stand-in); acts in two steps; the result object carries the route for minds |
| Institutions and trade (W-86, W-89; L-106) | outside the five parts | not shown to fit | named as an open boundary now, so claims and the place gateway are not fixed to households; the household book's grammar kept as a mechanism |
| Space and the grid (W-96, W-25) | row schemas | works if units and clocks stay | units and clocks required in every registry's check (§15 item 6's "plain registries" must not drop them) |

**The document itself.** This target now contradicts itself: §1 to §9 state the design that §15 and §16 revise (QA-8 still says
"readers read the journal only"; §1 cites `verbs._technique` at its 24 Nov lines). It is rewritten as one current document before
Zach is asked to approve it, with this history kept in the proposal.

## 17. What else to separate, and the economy as a generated view (exploration, 6 Dec)

Zach: "Are there any other things that would make sense to separate apart? How does the current economies of resources and tools
and stuff work ... is there a good way to see the full flow of the economy etc? ... could there be some way to see what has been
built so far and not etc?"

**Other separations worth making** (beyond §13's satellites and §15's five parts):

| Separate | From | Why | Today |
|---|---|---|---|
| **The words agents read** (labels, `does`, sign text, event lines, prompt lines) | the rows' mechanics | They are the stimulus. A change to them is an experiment change and should show as a diff of words alone. This is the instrument's version (§15 item 2, §16) made concrete. | words and numbers sit in the same row; 95 hand-written event lines in code |
| **Calibrated parameters** (rates, yields, richness levers) | structural rows | They are what sweeps and calibration change. Each carries `decided` or `calibrate` (the spec's own rule) and its source. A calibration run then changes one file, not the rows. | mixed into rows and `PHYSICS`; levers such as `WATER_RICHNESS` in code |
| **The experiment** (world, arms, players, seeds, switches) | the world file and the engine's settings | Settings such as `CORE.on` and `VW.on` mix engine versions with experimental arms. An arm should be a declared difference, not a different code path. | arms are world-file variants and settings flags |
| **Social structure** (institutions, offices, standing relations) | the physical world | Zach, 12 Nov (L-106). This is §16's open boundary. | households are wired into `World.__init__` and claims |
| **Physics in procedures** | the procedures | §15's rules. The economy graph below shows the cost of not doing it. | the night's meal loop, hens laying, the rack, decay |

Considered and not recommended: moving the documents and records into their own repository. Sessions need them beside the code,
and the records tool already keeps them as items.

**How the economy works today** (rows counted on this branch at 2274d883; main's engine code is identical):
- **Stocks**: 42 resource rows on parcels and areas, renewed by rules (`renewal.py`); the wild kinds are population stocks
  (`wild/kinds.py`).
- **Acts**: 161 techniques (54 make, 34 work, 25 gather, 25 build, 23 ways). Each names what it draws, what it gives, its inputs,
  tools by tier, fittings, skill and units of work. How much it gives is a yield kind, switched in `verbs._technique`.
- **Goods**: 96 items (weight, food, spoil, carry; tools and weapons by lists).
- **Capital**: 18 fittings in buildings, with rooms and blueprints. Six process rows turn goods into others over nights in
  containers (smoking, drying, retting).
- **Losses and ends**: keeping and spoilage nightly; eating in the meal order; fuel for warmth; wear on tools and gear.
- **Exchange**: offers and agreements made of legs, settled daily; goods carried over roads.

**Seeing it.** Two tools exist, and neither shows what is built against what is planned:
1. **The economy graph** (`docs/review/37_growth/02zzg_economy/economy_graph.py`, 13 Nov; Zach: "a visual way to see the entire
   economy ... as a network so we can design it"). It reads the engine's tables into a network of goods, acts, fittings and
   sources. **It no longer runs on today's engine**: a row's `pack` became a list, and the script fails on it (`economy_graph.py:25`).
   Patched in a scratch copy, it gives 255 nodes and 493 links. It also shows two things that bear on the architecture:
   - **About fifteen of its links are written by hand** (its `HAND` block, `:121-127`), plus four process nodes (hens laying,
     the rack, decay, the beaver trap). Checked again on 7 Dec at Zach's question ("Did they not follow the same general mechanisms
     as everything else?"): first written here as "flows that live in procedures", which was too broad. They fall into three kinds:
     - **Now rows; the script is stale:** the rack is a process row (`process.py:46`, "hearth rack"); the pack's carrying is an
       item field (`data.py:109`, `carry`).
     - **Rows exist, but in a table or field the script does not read:** the plough's tools are a technique's `uses`; the beaver
       trap is a site row of the wild kinds (`wild/kinds.py:489`). There is no one contract for "what this flow takes and gives"
       across registries, so each reader must know every table.
     - **Bespoke code, outside every general mechanism:**
       - hens laying, `wild.py:2244`: hand rates by season, `hen` and `egg` by name, not a process or a herd's yield;
       - bedding by name for sleeping out, `night.py:101`, `:355`;
       - the tallow light, a one-off constant (`wild.py` `LIGHT`);
       - the cat settling at a store (`wild.py` `_store_beasts`);
       - the pack ox's hay by name (`herds.py:523`);
       - meat rotting by carcass size, by name, beside the item rows' own `spoil` and `decay` fields (`night.py:201-207`, `:742-760`).

     What a good is *for* (fodder, bedding, light, money, a tool for an act) has no general mechanism at all. Tools and weapons are
     lists; the rest are names in code. The architecture needs one: **uses as a field of the good's row, read by the consuming
     mechanism**, and productions such as laying as process rows.
   - On today's rows, 10 goods have no source and 19 have no use. Some of this is the script's age: it does not read the process
     rows (smoked fish and dried fish "have no source"), nor gear's and containers' roles (nets, traps, barrels "have no use").
     Some is real: the nets', traps' and containers' uses are written in code.
2. **The research web** (`docs/review/37_growth/02zzj_economy_research/visual/`, "Flint to Fab", 15 Nov). It has 1,335
   techniques, industries, goods and institutions, with 3,114 links. Zach called it "a map, not a plan" (02zzk_medieval_border.md).
   Nothing in it is joined to the engine.

**Proposed: an economy atlas, a reader generated from the registries** (§13 contract 4), in three layers on one web:

| Layer | From | Generated? |
|---|---|---|
| **Built** | the registries: every row, plus every registered rule and act handler declaring its inputs and outputs | yes, entirely, once flows are rows or declared rules (no `HAND` block) |
| **Decided, not built** | decisions cited by nothing (§16 item 4, the `decided:` trace); the deferrals (L items) and their threads | yes, from the records |
| **Explored** | the research web, with the medieval border drawn | joined by one alias table (a research node to the rows that build it), kept as data and checked |

Each research node is then coloured: built, decided, deferred, or beyond the border. Each engine row with no research node is
shown too. A fourth view, **the economy as it ran**, is read from a run's journal: what was gathered, made, carried, eaten and lost,
by whom, as flows over the days. That is the same graph weighted by a run.

Under §16's CI, the atlas is built on every push, so it cannot silently break as the graph did. Its "no source" and "no use" lists
become a check: a good nobody can make, or nothing uses, is a load-check warning unless it is marked. This is the acceptance test's
"documented" (§13) applied to the economy.

Cost (estimate, unverified):
- about 1 builder-day for a maintained graph reader that reads the process rows too, with the `HAND` block kept and marked as debt;
- about 1 to 2 days for the alias table and the joined page;
- the run view, about 1 day, from the journal's change log.

The `HAND` block disappears only as flows become rows or declared rules, which is the architecture's own work.

## 18. Separating social structure from the physical world (exploration, 7 Dec)

Zach: "what would it look like to separate the social structure from the physical world?" His deferral of 12 Nov (L-106): "Flag the
other thing as a major revisit: memory, agreements, and separating social structure form the world." And of 22 Nov (D2-299): "All
institutions and laws and stuff will grow out from the generalised households."

**The principle is already in the spec; the code does not hold it.** `spec/world/holding.md`, "Possession (physics)": anyone present
can use any site, "The engine never refuses it for want of a right", and a claim is a record that people enforce, by being seen
and remembered. But the physical code reads the social structure directly:
- about 400 reads of households, members, heads, rights, claims and homes across 30 modules;
- the largest are `world.py` 55, `verbs.py` 50, `book.py` 44, `here.py` 37, `life.py` 24 and `herds.py` 21;
- the physical acts take inputs from a building's stock only if `may_take` says so (`verbs.py:1555`, `:1590`, `:1609`, `:1724`,
  `:1833`, and seven more);
- the night feeds people by household shares (`night.py:133`);
- life writes household membership and kin itself (`life.py:132-173`);
- herding asks for `access` (`farm.py:695`);
- the households are built inside `World.__init__` (`world.py:224-259`), and `rights` and `may_grant` are methods of the world
  object (`world.py:590-608`).

The social structure is a set of methods on the physical world, not a layer.

**The split.**

| | The physical world | The social structure |
|---|---|---|
| Holds | places, bodies, goods in containers, stocks, buildings, herds, possession (who holds what, where), parentage as a fact of birth | institutions (households first; villages, lordships, guilds later), membership, offices and succession, claims and their rights, the standing rules (the household book), offers and agreements, partnerships |
| Its rule | what can happen: any act a body can do where it stands | what is recognised: whose a thing is, who may decide, who owes what |
| Never | asks whose a thing is | moves a good, except through the physical primitives |
| Kinds | rows, state, primitives, pure rules, act handlers, phases | **institution kinds as rows** (a household is one row: its offices, its admission and grant rules, its succession, which claims it may recognise); claim, office, rule, agreement as records with terms (§5) |

**Where they meet: five ports, declared by the physical side and filled by the social one.** This is dependency inversion: physics
names the question, and the day wires the answer in. Physics never imports the social part.

| Port | Physics asks | Today |
|---|---|---|
| **Default sources** | from which stores does this person draw inputs, food and fuel by default, in what order and share? | `may_take` in `verbs.py`; the meal order and shares in `night.py:85`, `:133` and the book |
| **Concern** | whose is this, so that a use of it is an event they are concerned in and see? | `rights` and `claims` read in herds, farm and signs |
| **Home** | where does this person sleep and keep a hearth? | `homes`, `household_of` in the night and buildings |
| **Life events** | a birth, a death, a coming of age happened | `life.py` writes membership and heads itself; the social part answers instead (membership of a newborn, the head's office, inheritance of claims) |
| **Settlement** | move these goods for this agreement's leg | `agreements.py` calls the transfer directly; it stays a call through the physical primitives |

The minds read both through queries: "your household's store", "the Hallets' field".

**What it buys:**
1. **Institutions and trade fit** (§16's "not shown to fit"). A village, a lordship or a guild is a new row of institution kinds,
   with its offices and rules; a law is a rule held by an institution with a reach (places) and enforced by people. Neither edits
   `verbs.py` or the night. This is D2-299 made structural.
2. **Society as an experimental variable.** The same land, people and seed under different social structures: common land
   against held plots; households against one village store; no heads. The world file gets a `society` section that an arm swaps
   (§17's "the experiment, from the world"). This is likely the largest research payoff of the split.
3. **The generator's pipeline splits cleanly** (DA-1): the physical stages (land, ecology, settlement), then the social ones
   (society, livelihoods, claims, the founders' lines).
4. **The principle becomes checkable.** "Physics never refuses for want of a right" becomes an import rule: the physical part may
   not import the social part. A counter that only shrinks (§15 item 7) watches it during the move.

**Where it is hard:**
- **The household is physical too.** It shares a roof, a hearth and stores. The answer: the store is a physical container in a
  building; who eats from it, and in what share, is a social rule handed to the physical draw (the draws-from-ordered-sources
  mechanism, §5). The two are promoted together.
- **Kin.** Parentage is a physical fact recorded at birth. "Family" (who counts as kin, who inherits) is social. Kin tables are
  derived, not stored twice.
- **What the engine holds at all.** L-106 asks the deeper question: Zach, 12 Nov, "we should tend toward agent controlled memory",
  and of the agreements ledger, "I feel like we def shouldn't do that". The split forces a line between **institutional facts the
  world itself records** (who is a member, a claim registered, an office held) and **what people believe** (who owes whom, who
  is trusted), which belongs in minds. This is a choice for Zach, and the split makes it visible rather than settling it.
- **Volume and stimulus.** About 150 of the 400 reads sit in physical modules. Moving them changes no behaviour if the queries
  return the same answers, so it can be checked against the stored replays (OA-1). The default-sources port touches the meal order
  and inputs, which are calibrated (D2-339), so it is done behind replays.

**Order** (estimate, unverified, about 5 to 8 builder-days):
1. one social part with the queries, moved off `World` and `Here` (byte-identical);
2. the ports declared, and the physical callers moved onto them;
3. life events handed to the social part;
4. institution kinds as rows, with the household as the first row;
5. the book's rules registered to the social part;
6. a `society` section in the world file.

Steps 1 to 3 change no behaviour. Steps 4 to 6 open the door to institutions. It is not urgent before the experiments; it is
needed before W-86 (institutions) or W-89 (trade) is built.

**In §15's five parts, the social structure becomes its own part,** between the world rules and the minds:

kernel → world rules (physical) → **society** → minds → the day → run harness.

It may read physical state, but not write it except through the primitives. The physical part declares its ports and never
imports it.

### 18b. The layer in the engine (7 Dec)

Zach: "Can we go back to the institutional machinery... how would this layer exist in the engine?"

**What already exists, read from the code (7 Dec).** Most of the data is there; the boundary and the kinds are not.
- `s["institutions"]`: `{id: {kind, name, members, offices, rules, order, succession, heir, model}}` (schema.py:31). Only one kind
  is ever made, `household`; `kind == "household"` is tested in farm.py, here.py and world.py.
- The household's "kind" is constants spread through the code:
  - the admit and grant defaults (`{"admit": "head", "grant": "members"}`, written three times in world.py: the seeding at :224-232
    and `found` at :837);
  - the head holds every right and members hold access and withdrawal (`MEMBER_RIGHTS`, world.py:48, applied in `rights()`);
  - the eldest adult succeeds by default (`_eldest`);
  - a book belongs to a household or a person, and nothing else (`household:` and `person:` keys, book.py:76).
- `s["claims"]`: one global table, read as truth by `rights()`, `may_take()` and `can_enter()` on `World`.
- `s["books"]`: the household book, already one feature unit with its data, acts and processes listed (book.py docstring).
- `s["agreements"]`: offers and debts (agreements.py).
- Life writes succession and membership itself (life.py: dawn succession :110-150, death and inheritance :520-540).

**What the layer would be.** A package of its own (`society/`), owning those four tables, with:
1. **Institution kinds as rows.** The household row holds what is now constants: its offices (`head`), who may admit and grant,
   which rights each office and each member holds, the succession default, which things it may hold, who may own a book in its
   name. A village is a second row: members are households (D4-18 already allows an institution as a member), an office (a reeve),
   a seat (a building at a node), and what it may hold (a common). No new code for a new kind, only a row, unless it needs a new
   operation.
2. **Named operations**, the only writers of its tables: `admit`, `leave`, `found`, `appoint`, `succeed`, `claim`, `grant`,
   `revoke`, `set_rule`, `offer`, `accept`, `settle`, `owe`. The acts in verbs.py and settle.py call these.
3. **Queries**, the only readers outside: `members`, `head`, `household_of`, `rights`, `institutions_of(person)`, `duties_of(person)`,
   `owed_by(person)`.
4. **Its phases**, registered in the day's order: at dawn, the answers to life events (succession, a newborn's membership,
   inheritance); in the evening, the book's rules and admissions; at a season's end, any rule timed to it (a levy falls due).
5. **The ports' answers** (§18's table), wired in by the day.

**How a rule takes effect, without choosing between the two designs on the table.** Two candidates exist, owned by others:
37.4's clause menu (proposals/law.md, discussion: clauses written in Python with parameters) and 37.2's widened book grammar
(proposals/rules_as_norms.md, speculation: the household book's grammar with `may` / `may not` and books above the household).
Either fits the layer, because both reduce to the same three channels (law.md):
- **records changed by the layer's own operations at its phases** (a levy makes one debt record per household; a membership term
  changes a member list);
- **duties shown to an office holder** through a query, done by ordinary acts;
- **judgment by people**, recorded through the same operations when a ruling is reached.

The engine never moves goods at a distance for a rule and never judges. Which grammar carries the rules is 37.2's and 37.4's
choice under W-86, not the architecture's.

**The meeting points, corrected against the code.** §18's five ports (default sources, concern, home, life events, settlement)
miss two places where the code meets rights today:
- **a barred door:** `can_enter` (world.py:648) lets anyone at the node through an open door, and through a barred one only
  holders of `access`. The barrier is physical; who holds its key is social. This becomes a sixth port, the **key**.
- **putting goods into another's store:** refused (verbs.py:2060, :2080), while taking from it is allowed and recorded as theft
  (verbs.py:2359-2386). This asymmetry is undecided in the spec. It should be named, and then either kept as a key or removed.

**The open choice: may an institution's rule make physics refuse its own members?** The documents disagree:
- yes: D4-23 and `spec/world/holding.md`, "The institution's code may refuse its own members' trespass outright (members consented
  to its rules by joining)"; law.md's example (a member's fifth beast refused on the common), in discussion;
- no, so far as built and directed: the book records a breach and does not refuse it (book.py: "going against a household rule is
  recorded"); Zach, 23 Nov, that breaches are seen and enforced by people (L-173, L-174).

If yes, it is a **restraint** port, kept narrow: asked at the act's chokepoint, applying only to the institution's own members,
only within its reach, and only for rules in its kind's row. If no, there is no such port, and every rule acts through records,
duties and people. This is Zach's call (QA-15). *Decided 7 Dec: people enforce, no restraint port (DA-5); see §18c.*

**The claims gap (L-106, Zach's).** The spec says a register is a document at an institution's seat, and that what a person
believes about a claim is in their knowledge. The code has one global claims table, read as truth by `rights()`. The layer makes
the line visible, but does not settle it: does the engine hold recognised claims as facts, or only possession, with the
register as a thing at a place?

**One case, end to end: a village common with a grazing limit.**
1. *Seeding:* the world file's `society` section names the institution `village:Ash` (kind `village`, members the four households,
   a reeve, its seat the hall at Ash) and a claim of the common pasture by `village:Ash`.
2. *The rule:* "members may graze 4 beasts on the common", written in whichever grammar W-86 chooses and held in the village's
   book.
3. *The day:* a member drives a fifth beast onto the common.
   - With the restraint port, the act is refused, naming the rule.
   - Without it, the act happens; the herd move is an event at the place, and `concern` makes the village's members concerned in
     it. Those present see it (the senses guide: a change grounded in state); the reeve's duty line may include watching the
     common; what follows is people.
4. *Minds:* the member sees "You may graze 4 beasts on the common (the village of Ash)" through `rights` and the book's reading,
   only if the rule was proclaimed to them.
5. *Herding code:* not changed. It asks `concern` and, if the port exists, `restraint`. It never reads `s["institutions"]`.

### 18c. What a law may decide, against Cybertron 1, and laws that societies write themselves (7 Dec)

Zach: "People enforce." (DA-5). Then: "Should we reintroduce any of the mechanisms / possibilities that existed in cybertron 1, in
a way where there is a clear distinction on what types of things that these laws etc. can actually decide? ... they can have
control over the basics of the society layer, like defaults etc. but everything needs to actually be physically enforced, and any
individual can ignore the rules"; and "if, in cybertron 2, it would allow them to make their own macro primitives within a
society, that somehow joins other things, so they can build their own law language, just where it bottoms out only in things
that the society can do".

**Cybertron 1's law, read from the archive tag** (`archive/cybertron1-inherited`: lawapi.py, dispatch/hooks.py,
docs/design_laws_rights_capabilities.md):
- **A law was Python**, checked by a whitelist, gas and a static classification, run on 15 hooks at the kernel's chokepoint
  (`on_transfer`, `on_harvest`, `on_admission`, `on_post`, `on_vote`, `on_birth`, ...).
- **A before-hook could refuse or tax a primitive.** The returns were `block_or_tax`, `refuse`, `admit_or_refuse` and `deduct`,
  and laws in conflict were resolved by a rule (`any_block`, `superior`, `posterior`, `specialis`).
- **180 law functions** in 12 groups: read 90, money 21, sanctions 16 (`fine`, `suspend`, `limit_actions`, `force_rule`, ...),
  rights 15 (`create_right`, `grant`, `revoke`, `define_action`), governance 11, output 7, and six small groups (camps, names,
  text, meta, projects and project reads) with 20 between them.
- **What it cost:**
  - laws moved goods at a distance (`fine`, `move`, `pull`, `forfeit`);
  - law was code the bound did not see as text;
  - the kernel needed guardians: the Board (a veto on structural laws), the Fixer (patching laws that broke), gas, the dry run;
  - the guardians were gamed: the Fixer's queue kept a law suspended, and the Board was argued round in its own metric (archive:
    the-quiet-board.md);
  - laws that did nothing were passed to farm authorship (the-law-mill.md);
  - gates leaked: the March's forest law blocked foraging but not hunting (scenario_design.md).
- **What it gave:** agents invented institutions with it: escrow, insurance pools, lotteries, courts, a patent office, a registry
  of lineage (archive/laws/).

**Cybertron 2 under DA-5: a law decides only what the society layer holds.** *(7 Dec: by §18d's tests, much of this table is record-keeping done for free and overreaches; it stands only as a step in the exploration.)*

| A law may change | Example | How it reaches the world |
|---|---|---|
| membership and its terms | admission, dues, expulsion | records; the person is told |
| offices, terms and succession | a reeve chosen each spring by the elders | records; the holder is shown the office's duties |
| recognised claims (the register) | the common is the village's | records; `concern` makes holders concerned in a use |
| obligations | each household owes 2 grain by autumn's end; a fine as a debt | a debt record; paying is carrying |
| defaults | members draw from the village store; the meal order | the default-sources port; run only when the person chose nothing |
| duties | the reeve watches the common | a line shown to the office holder; doing it is acts |
| procedure | the head decides; the elders vote | ballots as records |
| publication | proclaimed at the hall | the information layer: known to those it reached |

A law never refuses, taxes or changes a physical act; never moves a good, except by a settlement leg that people carry or a
transfer between accounts in one ledger at a seat (D2-33); and never judges.

**The test that keeps the line:** any act a person explicitly chooses succeeds or fails the same, whatever the society's records
say. Society state may change only (a) what happens when a person chooses nothing (defaults), (b) what people are told, and
(c) what is recognised. The test can be a property test (contracts.md §7): run one act against two society states and assert the
physical outcome is identical.

**Today's code breaks the test in two places** (§18b):
- **A barred door** admits only holders of `access` (world.py:648). Under DA-5 it needs a physical key or a person inside to
  open it.
- **Putting goods into another's store** is refused (verbs.py:2060, :2080).

Both are behaviour changes, to be decided and checked against replays.

**What to bring back from Cybertron 1, on that base:**
- **Yes, as records:**
  - membership terms;
  - offices with terms and succession;
  - procedures and ballots;
  - registers of claims;
  - debts and fines as debts;
  - escrow and ledgers as goods in a container at a seat, with shares as records (D2-33);
  - standing obligations;
  - courts as people who hear a case brought, with rulings recorded.
- **Yes, changed:**
  - `limit_actions` and `suspend` become a status that people are told and act on (suspended from office, from the store's
    default), never a refused act;
  - a fee becomes a debt.
- **No:**
  - before-hooks that block or tax a primitive;
  - effects at a distance;
  - law as Python written by agents;
  - the Board and the Fixer.

  Law as Python stays possible only as an experiment arm (law.md's `law.code: true`), over the society operations only.

**Societies writing their own compositions (Zach's macro question).** The base is the society operations (§18b: admit, appoint,
succeed, claim, grant, owe, set a default, assign a duty, open a ballot, proclaim) and the book's conditions. An institution may
define a named composition of them, with parameters, held in its book as text and as the engine's reading (D2-337: the engine
reads fields, never words). For example: `tithe(share)` = at each season's end, each member household owes `share` of what it
reaped to the seat's store, and the reeve has the duty of collecting it.
- **It bottoms out in society operations only,** so it inherits DA-5: whatever a composition does, it changes records,
  defaults and what people are told.
- **No loops and no recursion,** with a bounded depth of composition. That keeps it a declarative language: there is nothing to
  run out of gas, nothing to classify, and nothing for a Fixer to patch. Cybertron 1 needed those because its law was a program.
- **Checked when defined:** every step names a base operation or an existing definition, with its fields in the kinds' forms.
  An unreadable definition is refused, naming the field, as the book refuses a rule today.
- **It travels as text:** another institution can adopt a definition only if someone carried it there or saw it proclaimed. Legal
  culture then spreads by contact, which is an observable outcome.
- **It is the platform's own promotion rule handed to the agents:** a pattern an institution repeats is named, as the engine
  promotes a mechanism used twice (§20).

**Where it is weak:**
- **Compliance.** LLM agents tend to obey any rule stated to them. "Anyone can ignore it" may be nominal: the risk is
  over-obedience, not lawlessness. Any reading of institutions needs a null arm with no stated rules (scenario_design.md).
- **Defaults are the real power.** A default runs without a choice, so a law setting members' default draw or where their
  produce goes moves goods in practice. Two conditions keep that honest: defaults bind only members (who joined), and each
  person is shown the defaults that apply to them and can override them by choosing.
- **Prompt budget.** Each definition a person is bound by is more to read. What a person sees has to stay their own obligations
  and duties, not the institution's code.
- **It is not needed first.** The base operations used directly in books come first (W-86). Definitions come once agents are
  seen writing the same compositions by hand: the rule of three, applied to them.

**Whose:** the boundary (the test, DA-5) is the architecture's. The clause list and the grammar are 37.4's (law.md) and
37.2's (rules_as_norms.md, W-86). holding.md's line that "the institution's code may refuse its own members' trespass" is 37.4's
to rewrite to DA-5.

### 18d. Where the line is: what the engine may know about a society (exploration, 7 Dec; nothing decided)

Zach: "my main concern is not wanting the institutional layer to overreach. Even if it automates just recording things, that is
automating information keeping that should be technology? Require paper, or otherwise the fallibility of memory? ... if we need
scribes for every single thing, that's just more expensive, but at the same time it does make sense as a purpose of labour ...
Maybe better technology in world can automate more, but then the societal layer itself would be taking this away? What it really
captures is just shared culture in habits ... or decision-making at enough of a micro layer, some other things can live in actual
conversations, labour etc.? Where should the line be?"

**The shift.** DA-5 limits what the layer may *do*. This question limits what it may *know*. It is a larger cut. By its measure,
§18c's table overreaches: a levy that creates debt records, an engine-held register, duty lines shown to office holders, and
tracked publication are all record-keeping done for free.

**Candidate line, two tests:**
1. **Tools:** the engine may compress only what a group did without a tool or a specialist. Whatever real people needed writing,
   a tally, a mark, a scribe or a messenger for is technology and labour in the world.
2. **Fallibility:** the engine never holds a social fact that nobody could be wrong about. A group's shared belief may be held,
   because it can be wrong and can disagree with another group's. A register that is simply true may not.

**The feasibility floor.** The day reads some of the society when nobody chooses anything:
- the night's meal: whose store, in what order, what share (`night.py`, the book's `first` and `share`);
- where each person sleeps (home);
- the default draw for work (`may_take`);
- a newborn's household, and who succeeds a head.

These need a co-resident group's membership, its homes and its habits. That is the least the layer can hold and still run a day.

**Sorted by the two tests:**

| Where | Holds | Built today |
|---|---|---|
| **Society layer** (the compression) | **habit**: routines that run without a daily choice, set by the person or the group (the book); **a co-resident group's shared belief**: who is in it, who heads it, whose field by custom. Changed only by acts the group sees; can be wrong | the book; membership, head and homes (but as engine truth, not belief) |
| **Minds** | what each person remembers: debts and promises, customs and values (D4-64 lines), whether a rule was kept, judgments | memory and kept lines (D4-61, D4-64); 8 private notes (notes.md, built, undecided); 38.68 found 121 people keeping their own debt notes |
| **The world** (technology) | records as objects: lines painted or carved on buildings, documents, tallies, marks, a register at a seat, a ledger as a container (D2-33) | lines on buildings (D2-169, D2-170). Parchment, documents, letters, scribes: **not built** (information_economics.md) |
| **Speech and acts** | agreements made in talk, proclamation, collection, enforcement, judgment | speech at a node; acts |

**What overreaches today, by these tests** (most already named in L-106 and L-174):
- the global claims table, read as truth by `rights()` and `may_take()`;
- agreements shown every turn with their terms and arrears, settled automatically, and known household-wide (L-106 (2), (3));
- thefts and breaches told automatically (L-174);
- engine snapshots shown as memory ("as you last saw them": L-106 (1)).

**Law under this line.** A law is text: proclaimed, carved on the hall, written down, or remembered as a kept line. It reaches the
engine only when a person or a household adopts it into its own book as a habit. Institution-made compositions (QA-17) survive as
compositions of book habits, spreading as text.

**Technology automates by making the object cheaper or more durable,** never by the engine holding the fact: parchment, then the
press; a split tally both parties keep. Record-keeping then stays a reason for labour, and the register stays a chokepoint an
office can hold, as scenario_design.md asks ("the record and belief" as leverage; "a register" as a chokepoint).

**Where it is weak:**
1. **LLM memory is not human memory.** Losses come from the memory design (a length cap that grows with age; 8 notes), not from
   how people forget. If debts live only in minds, results about credit and trust partly measure that design, and must be read so.
2. **Cost moves to reading.** A register read whole bloats the prompt. Documents would have to be read in part ("the entry for the
   east field").
3. **It loads an unbuilt system.** Documents, letters and scribes do not exist yet. Until they do, the world's only records are
   lines on buildings and memory, so the line cannot be drawn fully before them.
4. **"Shared culture in habits" is narrower than it sounds.** Customs and values already live in minds as kept lines (D4-64), not
   in a society layer. What the layer uniquely holds is routine and a co-resident group's shared facts. That is smaller than
   "culture".
5. **The group's size is unchosen.** A household's shared belief is plausible. A village of 30 to 100 that all meet is plausible
   for pre-literate custom. A lordship over several villages is not. Where shared belief stops and writing is needed is a
   parameter, not a given.

**It can be an experiment, not only a choice.** L-106's direction (37.2, 12 Nov, not decided) is: the engine keeps what each person
knows of but shows only what they wrote; agreements as events both saw, paid by deliberate acts, with tallies, bonds and ledgers
as the reliable record; and "each change first as a world option against the null arm". Engine-kept records against world-kept
records, on one world and seed, asks how much a society's order rests on its capacity to record. That is a research question in
its own right.

Open for Zach (QA-18). This bears on L-106 (37.2 with 37.4), information_economics.md (37.2) and notes.md (37.4).

### 18e. Institutions as uses of media, and what a growing society needs (exploration, 7 Dec; nothing decided)

Zach: "other stuff within society work within mediums that they have to utilise themselves, eg institutions don't exist within the
physics of a world, but the inevitability of its legal systems, laws, interrogations, court systems etc. legislation is only law
with power, which is what cybertron 1 lacked. But does this fall short? Thinking beyond of the things in the current institution
mechanisms, as societies scale are there other better things they might need".

**The reading taken.** An institution is a pattern in how people use media: speech, writing, marks, tokens, places, force, habit.
A law has power only where people with power back it. Cybertron 1's law had power with no one wielding it, so whether a law was
obeyed could never be an outcome. Here it is one: compliance becomes measurable.

**Architectural consequence:** as a society grows, its institutional capacity grows in the world's media and in minds, not in the
society layer. The layer stays thin (§18d): habit and a co-resident group's shared belief.

**Does it fall short? Yes, in four ways.**
1. **Media are missing.** A media-only model works only if the media exist. The engine has:
   - speech at a node, and a meeting called for the next morning (`meet`);
   - guard, watch, and attack (rob or hurt);
   - lines painted or carved on buildings and monuments;
   - coin, seeded (D2-28);
   - acting for others (D2-37);
   - agreements.

   The table below lists what it lacks.
2. **Common knowledge has no medium of its own.** Sanction by many people needs each of them to know that the others know (the
   point of public ritual). A morning meeting is the nearest thing. Grounded in perception, and not a social fact: what is done
   or said at a gathering is seen by all present, and each knows who else was there.
3. **Time.** Institutions take generations to form, and runs are years at most. A world seeded with a past (D4-21) can start with
   institutions held in their media: a law carved on the hall, a reeve's tally, the shared belief of who judges. Emergence from
   nothing is not needed, and in a run's length is unlikely.
4. **Population.** Institutions of scale need populations at scale, and the cost of minds bounds that. This is the binding
   limit, more than any mechanism.

**What a growing society needs, as media.** The status is read from verbs.py and the records, 7 Dec.

| Problem as it grows | Medium | Status |
|---|---|---|
| trust among strangers | witnesses, oaths, guarantors, reputation carried as talk; money as a memory that replaces a ledger | witnesses (perception) and talk exist; coin seeded |
| authenticity at a distance | seals, a known hand, sworn couriers | not built (parchment, seals and quills deferred: L-121) |
| evidence of whose a thing is | marks: brands on beasts, boundary stones, marked sacks; goods that keep a trace of where they came from | not built: after a theft, a good is indistinguishable, so a court has nothing to look at |
| finding out | searching a store or a load; questioning; holding a person | looking into a building through an open door; speech; holding a person is not built (no detention) |
| force at scale | armed specialists fed from a store | guard and attack exist; wages through agreements |
| common knowledge and legitimacy | gatherings, ritual, festivals, monuments | `meet`; lines on monuments; ritual and religion are a missing domain (Q-47, L-25) |
| coordination in time | a calendar, a market day, a fair | a market day as a seeded custom (D2-137): a habit, rightly not physics |
| coordination at a distance | messengers; signals (beacons, bells, horns) | messengers exist; signals do not (a sense that crosses edges at speed) |
| legibility to a ruler | standard measures, a census, a survey, surnames | people see the engine's quantities; a census would be writing and labour (documents not built) |
| bodies that outlive their members (a guild, a monastery, a town) | a seat, a treasury, documents, remembered offices | seats and stores exist; documents not built |
| pooling risk | a common granary, mutual aid | stores and agreements exist |
| representation | delegates, acting for others | acting for others exists |

**What not to add:** reputation scores, legitimacy or trust meters, crime detection. Each is the society layer overreaching again
(§18d). Legitimacy is what people believe, produced through media.

**Ranked, as a society grows past a village** (a judgement, not measured):
1. marks and provenance, which make ownership evidence and courts possible;
2. documents with authentication (seals);
3. common knowledge through acts done at gatherings;
4. holding a person;
5. signals at a distance.

Ritual and religion are the largest missing medium of legitimacy, but they are a domain in themselves (L-25, Q-47).

**Whose:**
- documents and their economics: 37.2 (information_economics.md), with 37.4 (spec/information);
- marks on beasts: herds;
- holding a person: conflict;
- gatherings and common knowledge: the senses guide.

The architectural claim is only that all of these are world media and mind content, not society-layer state.

### 18f. Where to draw the line for abstraction, and whether to have several (exploration, 8 Dec; nothing decided)

Zach: "things like laws and histories are from documents they can write which requires different levels of their own economic
chains. The question I guess is if we want to be able to abstract more if we want to allow higher level behaviors at lower costs?
It's the question of where to draw the line for abstraction. Should we support multiple lines, and how messy would that get?"

**Two different things are both called abstraction here:**
1. **Compression:** the same world computed more cheaply. Examples: a population held as a count; a production chain cut to one
   recipe; a person played by a bot rather than a model. The structure people face is kept: what is scarce, who controls it, what
   can fail.
2. **Granting:** a capability given free that the world would otherwise make people produce, such as the engine keeping a register
   (§18d). This is not a cheaper version of the same world. It is a different society, so it is an experiment arm, declared in the
   world file, never a hidden level of detail.

**The engine already compresses, at three places:**
- **The ecology** holds animals as counts and promotes one to an individual when it is met, then lets it go after
  (living_populations.md: "aggregate by default, promoted to an individual at the moment of contact, demoted after").
- **Minds** come at several costs: models of different sizes (D4-117), and livelihood bots (W-69, D2-256). Bots send only the
  engine's own acts, as a model would (bots_livelihood.py), so a bot and a model share one interface.
- **The past** is compressed into a seeded history (D4-21).

**A candidate line:** hold **identity and media** at full resolution always, and vary the resolution of **behaviour and
production**.
- **Identity** (who exists, their kin, their holdings, their names) and **media** (a document, a mark, a coin, a carved law) are
  cheap to hold as records. They are also what people remember, trade, forge and fight over. A promoted person who "existed all
  along" must match what was said of them, so their identity cannot be invented on contact the way an animal's can.
- **Behaviour** (who decides, and how often) and **production** (how many steps a chain has) are what cost. They can vary:
  - **behaviour:** a model; a smaller model; a bot; a habit (the book); a rate for a whole group;
  - **production:** the full chain (hides to parchment to a page by a scribe); one recipe (parchment and a scribe's day make a
    page); supply from outside the map at a price.
- **What may not be compressed away:** that writing needs a literate hand and materials somebody controls, and that a page can be
  lost, forged or burned. A compressed chain keeps its chokepoint and its failure; it drops only steps.

**Multiple lines: yes for compression, few for granting.**
- **Compression levels** are fine in number if each keeps three rules:
  - one interface: a coarse level speaks the same acts, goods and signs as the fine one, as bots already do;
  - calibrated: a coarse level is measured against the fine one, and a conformance test (contracts.md §1) checks they agree
    within a tolerance;
  - one rule for changing level: by contact, by a person's or a place's importance, or by the world file; deterministic, and
    never both levels for one thing at once.
- **Granting levels** (engine records against world records, and the like) are kept to whole features, as packs switched by the
  world's `society` section (§18). Each one is a research arm with its null. Every switch doubles what must be tested, so there are
  no per-mechanic toggles.

**How messy:**
- **Behaviour tiers:** moderate, and already half built (models of several sizes, bots).
- **Compressed chains:** low. They are rows (a recipe with fewer inputs), and the economy atlas (OA-2) would show each chain at the
  depth a world uses.
- **A coarse region around a fine core:** high. Coarse villages as rates, with notables named, promoted on contact. The hard part
  is promotion: promoted people must be consistent with every rumour and memory of them. That is why identity stays fine.
- **Free mixing of levels per mechanic:** unmanageable; avoided by the rules above.

**The limit to say plainly:** a coarse level cannot originate. A village run as rates never invents a tithe, a court or a feud,
because those come from minds acting. Compression buys a large world around a detailed core, not a detailed large society.
Wherever the research question is about emergence, that part must run fine. Every result must say which levels the world ran at.

## 19. Coupling measured, and three encapsulations (7 Dec)

Zach: "I feel like there are too many randomly writing specific things across and a lot of coupling so it is a bit of a mess? is
this correct?" Measured on 3bf3b3ba:

1. **The chokepoint records writes, but nothing owns them.**
   - Of 521 calls to `apply`, 187 are the generic `set`: any field of any building, parcel, herd, person or offer
     (`world.py:751-755`). Another 48 are `set_thing`, the same for containers.
   - Of the 100 fields written that way, 23 are written from two or more modules. A herd's `count` is written from `farm`,
     `herds`, `roads` and `wild`. A building's `condition` is written from `buildings`, `night`, `process` and `verbs`.
   - `verbs.py` sets building fields 46 times; `herds.py` and `farm.py` set herd fields 37 and 22 times.
   - So D4-34 holds: every change is journaled. What is missing is ownership: no feature owns its records, and any module may
     write any field.
2. **The minds are written and read from all over.**
   - `s["mind"]` is written directly, outside the chokepoint (it is exempt), from about ten modules: `roads`, `things`, `life`,
     `layout`, `tags`, `verbs`, `run`, `world`, `perceive` and `here`.
   - Physics also reads it: the roads read a person's landmark crossings (`roads.py:105-115`), and things count what they have
     found for practice (`things.py:464`).
   - `know` is written from six modules.
   - The memory code itself (`memory.py`, 244 lines) is only the model's rewrite.
3. **The player is one function with branches.** `run.decide` (`run.py:201-230`) branches on `model == "bot"` and `"human"`, and
   otherwise calls a model. Each branch journals the request and the reply itself, so bots' replies are recorded and replay works.
   But the bot is handed the world (`bots_livelihood.plan(w, name, ...)`), not the view a person gets.

Besides these, from earlier sections: `today`'s 40 unowned keys; `Here`'s world reached from 73 places; 1,034 imports inside
functions.

**The verdict.** Yes, at the joins. The spine is not a mess: state, chokepoint, journal, replay and keyed draws hold. Nor is it
random: each write has a reason in its brief. It is a tangle because nothing says who owns what. Every session wrote the field it
needed from where it stood, and the chokepoint made that safe to replay but not encapsulated.

**Three encapsulations, each behind one interface:**

| Interface | What it hides | Its form | Replaces |
|---|---|---|---|
| **Owned records** | a feature's records and their fields | each record kind is owned by one feature, which exposes **named primitives** (`herd.move`, `herd.lose`, `building.damage`, `building.mend`) with their meaning; other features call those, never `set` on its fields | the 187 generic `set` and 48 `set_thing` calls; a counter that may only fall watches them |
| **Memory** | how a person's records are stored and shown | `record(person, kind, entry)`, `recall(person, kind, query)`, `forget(...)`, with entry kinds registered by features (a landmark crossed, a thing found, a place seen). One writer, through the chokepoint or a journaled equivalent. Physics never reads a mind; what it needs (practice, familiarity) is a mechanism with its own state. | direct writes to `mind` from about ten modules; physics reading minds. It is also where L-106's "agent controlled memory" would be built: behind one interface, the store can change without touching callers. |
| **Player** | who answers: a model, a bot, a person, or a replay | `answer(request) -> reply`, where a request is the prompt, the reply schema and the kind of call; four implementations; the journaling done once, in the port, not in each branch | `run.decide`'s branches; the bot reading the world (or the bot declared privileged, and the journal says so: QA-8) |

Each is a boundary with two or more users, so each meets contracts.md's rule. They are not abstractions for their own sake. Wrapping
everything behind interfaces would be the opposite failure (D2-354). Inside a feature, its own code stays plain.

**The rule underneath: information hiding** (Zach, 7 Dec: "things can only interact with other private registries or things
through the declared public interfaces like herd.move. This seems like pretty basic software engineering practice??"). Yes, it is the
oldest rule in the field: a module hides its data and its decisions behind an interface (Parnas, 1972). It did not hold here for
four reasons, and the fix has to answer each:
1. **One state dict, by design.** The journal, checkpoints and replay want all state in one serialisable dict (D4-34), and every
   module can reach it. Keep it as one dict physically. Make ownership logical: each feature owns its keys and record kinds; others
   write them only through its primitives and read them through its declared public fields or queries.
2. **Python enforces nothing.** A leading underscore is a convention. Enforce instead with the checks of contracts.md §5: a test
   that finds a feature's tables touched outside the feature, and a counter of generic `set` calls that may only fall.
3. **The easy path was generic.** `set` took any field, and registries were extended by editing another module's table at import
   (`data.py:129-133`). Other features add rows only through a registry's registration call. The kernel's goods primitives
   (`transfer`, `create`, `destroy`) stay public to everyone, since moving goods is everyone's business.
4. **No one owned the boundaries, and nothing checked them.** Sessions built to their briefs at speed (§16). The guard runs in CI
   (QA-9), not in anyone's memory.

The public interface is a set of meaningful operations (`herd.move`, `herd.lose`, `building.damage`), not a getter and setter per
field. A setter per field would hide nothing.

**Designing a feature is deciding its interface** (Zach, 7 Dec: "So part of designing new features is deciding what basic
primitives to expose? ... If something needs a primitive maybe it should be made, and if something is shared enough maybe it can
become a core shared one?"). This is §4's lifecycle applied to interfaces. Four refinements:
1. **A feature's public interface has four parts:**
   - its operations, journaled through `apply`: `herd.move`, `herd.lose(n, cause)`;
   - its queries, read-only;
   - its registration calls, for adding rows to its registries;
   - its rows' schemas.

   "Primitive" today means the chokepoint's entries (43, `world.py:1131`), some already feature-specific (`set_wild`, `book`),
   added by `PRIMITIVES.update` at import. Each feature registers its operations under its own name (`herd.*`), unique by
   construction (§16 item 6).
2. **A missing operation is added to its owner, by whoever needs it.** If farming needs to change a herd, it does not write the herd.
   It adds an operation to the herds' declared interface. Any session may make that change (D2-237), and the herds' owner is named
   on the merge. This keeps it fluid: the interface grows when a need appears, but in the owner's file and in public, never as a
   back door.
3. **Many callers of one operation is health, not a reason to promote.** `herd.count` is written today from four modules; after
   this, `farm`, `roads` and `wild` all call `herd.lose`, and that is the design working. A promotion is due when two features have
   **each built their own similar mechanism** (works: 9 copies; wear: 9). Then the shape moves to the shared layer, and both
   register into it.
4. **Shared is not core.** At the second user, a mechanism is promoted to the shared layer. It goes into the kernel only if every
   world needs it, which is rare.

**Order.** The player port is the cheapest (one function, about a day, byte-identical with the stored replays) and helps OA-1. Owned
records come with each feature's registry and manifest (contracts.md §3), field by field, behind the counter. Memory comes with the
signs design (W-103) and L-106, since it changes what people are shown.

## 20. Standard practice, renamed, and what is particular here (7 Dec)

Zach: "Is this redesigning normal SWE practices in a way that fits this codebase, or does it make sense the way in which it is more
specialised for this codebase?" Mostly the former. Each piece, with the standard pattern it is:

| Here | Standard name | Nearest whole systems |
|---|---|---|
| owned records, named operations (§19) | encapsulation, information hiding (Parnas 1972); aggregates with commands (domain-driven design) | |
| one state dict, every change through `apply`, replay from the journal | a single store with dispatched actions and reducers per slice (Redux); a command log | Redux's time-travel debugging |
| registries of rows checked at load; features adding rows | data-driven content with a plugin registry and validation at load | Factorio's data stage; Dwarf Fortress's raws; Victoria 3's goods, buildings and production methods as script |
| the phase list | a game loop's ordered systems (ECS schedules) | Bevy, Unity DOTS |
| keyed draws | counter-based random numbers, keys split per purpose | JAX's PRNG keys; Philox |
| promote at the second user (§4) | "rule of three", extract the abstraction after duplication | |
| counters that only fall | ratchets; fitness functions (Building Evolutionary Architectures); linter baselines | betterer; mypy baselines |
| import direction, the import test | layered architecture rules | import-linter; ArchUnit |
| one conformance test over every implementation | contract tests; parametrised and property-based tests | pytest parametrisation; Hypothesis |
| golden journals, prompt snapshots | snapshot or approval tests | |
| touch files, ports (§13, §18) | ports and adapters (hexagonal architecture); dependency inversion | |
| the generation pipeline (DA-1) | staged passes over one document, as a compiler's | |
| feature folders | vertical slices; package by feature | |
| documentation as data (§12) | reference docs generated from the code; docs as code | OpenAPI-generated references |
| replies read back from the journal | record and replay (cassettes) | VCR.py |

**What is particular, and justified:**
1. **The instrument.** Every word an agent reads is an experimental stimulus, so the prompt, senses and parse are versioned and
   snapshot-tested as a part of their own (§15 item 2). Ordinary software does not treat its interface text as a variable under
   test. The nearest practice is experiment software that versions stimuli, and evaluation harnesses that pin prompts.
2. **Determinism for comparison.** Arms are compared across runs, so replay and keyed draws are requirements, not conveniences. This
   is standard in agent-based modelling (reproducibility protocols such as ODD), not in application code.
3. **The builders are parallel AI sessions with no memory across hand-overs.** A human team holds conventions in shared memory and
   review. Here, what is not checked by a machine does not hold (§16). So this design leans harder on load checks, CI and counters
   than a human team would, and less on convention. That is a real difference, not an invented one.
4. **Physics never refuses for want of a right** (§18). This is a domain choice, not a software pattern.

**Where it risks reinventing badly:**
- **Invented names hide known patterns.** "Registry form", "promotion" and "mechanism" are fine words, but a session that is told
  "reducer slices with commands" or "Factorio-style data stage" brings everything it knows about those patterns, and their
  failure modes. The rewritten target names the standard pattern beside each piece, as the table above does.
- **Hand-rolled tools where off-the-shelf ones exist.** Use existing tools rather than build them:
  - a schema library or JSON Schema for row schemas;
  - import-linter for the import rules;
  - pytest parametrisation and Hypothesis for the conformance and property tests;
  - pyright on the contract modules only, if a type checker is ever added.

  Each costs a dependency, against a project that has one (`pyyaml`). That trade is worth asking about per tool, not assumed.
- **The records tool** (1,686 lines) is a specialised issue tracker. It is not this thread's to judge, and it works. But it is the
  same pattern: a custom build where a standard one exists, kept because the hooks fit the sessions.

## 21. Everything explored, against the architecture as a whole (8 Dec)

Zach: "all the things we have been discussing, how would they fit into the new architectural design as a whole? Would it support
everything we have been exploring? Would there be some things that would require redesigns etc?" (DA-6, the same day: no
abstracted societies run elsewhere, for now.)

**The verdict.** The spine and the parts hold. Most of what was explored fits as features, rows, players and satellites, and
some of it simplifies the design. Three things need redesign, and none was in the target before today:
1. **goods with identity**, in the kernel;
2. **claims and rights as truth**, split three ways;
3. **the agreements ledger and its automatic settlement.**

The society part, drawn in §18 before §18d, is now drawn too large.

| What was explored | Where it lives | Verdict | What changes |
|---|---|---|---|
| generation as stages (DA-1) | build satellite | fits | its society stages seed habits, groups' shared beliefs and (later) documents |
| analyses hold no physics (DA-2) | analysis satellite, pure rules | fits | none |
| the economy atlas (§17, OA-2) | analysis satellite reading the registries | fits | `uses` as a row field; a compressed recipe shown at the depth a world uses |
| contracts, coupling, information hiding, promotion (§19, §20, contracts.md) | everywhere: it is the architecture | fits | two additions (below) |
| CI and branches (DA-3, DA-4) | process | fits | enforcement waits on OA-3 |
| the society part (§18) | between the world rules and the minds | fits, smaller | it holds habit (the book) and a co-resident group's shared belief (§18d). Its ports fall from five (plus the key, §18b) to four: default sources, concern, home, life events. Settlement goes if agreements become speech and acts (redesign 3); the key goes if a barred door opens with a physical key (redesign 1) |
| people enforce (DA-5) | none | fits, and simplifies | no restraint port; the import rule plus a property test |
| laws as text, adopted into books (§18c, §18d) | text in the world; habits in the book | fits | the text needs documents (redesign 1); until then, lines on buildings and kept lines in memory |
| compositions institutions define (QA-17) | state in the book | fits, with an addition | registries are static, checked at load; an agent-made definition is state, so the same row schema must also run when it is written |
| memory moved toward minds (L-106) | the minds part, behind the memory interface (§19) | fits | each step changes the stimulus: the instrument's version per run, an arm against the null |
| documents, seals, marks, provenance, keys (§18e) | world features with sign rows | **redesign 1** | see below |
| gatherings as common knowledge (§18e) | the minds' noticing | fits | an event must carry who was present (witnesses are recorded today but not perceived: L-106) |
| holding a person (§18e) | a world feature (conflict) | fits | a body state and its primitive; physical, not a rule, so within DA-5 |
| signals at a distance (§18e) | world, with a sense | fits, with an addition | noticing is per place; a sign that crosses edges is a new reach, and D4-9 (information is carried) must allow it by name |
| behaviour levels (§18f, QA-19) | the player port (§19) | fits exactly | model, smaller model, bot and person behind `answer(request) -> reply`; habits already run in the day |
| compressed recipes (§18f, QA-19) | rows and packs | fits | one depth per world, by pack; never two depths of one good in a world |
| coarse regions (§18f) | none | ruled out (DA-6) | none |
| claims and rights as truth (§18d) | possession (world); custom (society); registers (documents) | **redesign 2** | see below |
| agreements ledger, automatic settlement (L-106) | speech and acts; tallies and documents | **redesign 3** | see below |

**Redesign 1: goods with identity (the kernel).** *(Corrected 8 Dec, proposals/goods_with_identity.md: gear already keeps `pieces` beside the counts (schema 13), so this is a promotion of an existing store plus identity, smaller than written here; and pieces trace only discrete goods, not bulk goods or beasts, so "marks and provenance" (§18e) is only partly served.)*
- **The gap:** a container holds `goods {item: qty}` and `wear {item: uses}` (world.py), so every good is a count. A document has
  a text, an author and a date. A mark, a seal, provenance and a key each need one piece that differs from another of its kind.
  `things.py` has things at a spot, but those are containers with a place, not pieces.
- **The design:** a second form of good, pieces with fields, held in the same containers beside the counts. Transfer, take,
  spoiling and wear in the kernel handle both forms.
- **Why it is kernel work:** every feature's goods pass through it.
- **What else it serves:** a particular sword, an heirloom, a tool with its own wear. It is the first item that touches the
  kernel's primitives since the spine was set, so it goes early in the build: features built after it can use pieces from the
  start.

**Redesign 2: claims and rights as truth.**
- **Today:** one global `claims` table, read as truth by `rights()`, `may_take()`, `can_enter()`, `holders()` and `claims_on()`.
  These are about 90 call sites in 18 modules (counted 8 Dec).
- **Split three ways:**
  - **possession** is physical (who holds what, where);
  - **custom** is a co-resident group's shared belief (society);
  - **a registered claim** is a document (redesign 1).
- **Risk:** the default draws and the meal are calibrated (D2-339), so the change is made behind replays and run first as a
  world option.

**Redesign 3: the agreements ledger.**
- **Today:** the engine keeps every agreement, shows it each turn, and settles goods legs by itself (agreements.py).
- **Under §18d:** agreements become events both parties saw, paid by deliberate acts, with tallies and documents as the reliable
  record.
- **Order:** this is L-106's own direction (37.2 with 37.4), first as a world option against the null.

**Two additions to the contracts (contracts.md):**
1. **The society-independence property test:** an act a person explicitly chooses has the same physical outcome whatever the
   society's state.
2. **Row schemas callable at runtime:** so a definition made by agents is checked as a designer's row is.

**The order this implies:**
- Redesign 1 comes first. Redesigns 2 and 3 use it: a registered claim, a tally and a key are all pieces.
- All three are behaviour changes for live worlds, so they come after the stored replays (OA-1).
- 2 and 3 are content owned by 37.2 and 37.4 (L-106, W-86). Redesign 1 is the architecture's, with the kernel's owner named on
  the merge (DA-4).

**What this section does not settle:** the society part's contents (QA-10, QA-18); what a law may decide (QA-16); the levels of
behaviour and recipes (QA-19). The rewrite of this document as one current text (W-112's next step) takes §18b to §18f and this
section as its society design.

## 22. What reality and society are missing, and which belong in the spine now (exploration, 8 Dec; nothing decided)

*Moved, 8 Dec: time within a day now lives in proposals/time_of_day.md (sub-thread WA-2); this section is kept as it was.*

Zach: "Is there any fundamental aspects of reality or society that are missing from this simulation? If so, should we introduce
them now, or can we build on top of an abstraction good enough that scaling becomes fine? Eg one that seems fine to me is that we
are on a small 2d world, if we later wanted put on a planet, or add continents or space travel that would all be easy. But one I'm
less sure of is the generalisation of doing things at specific times: should we switch to have times of a days and support doing
things at certain times, with specificity only when wanted otherwise just higher level abstractions like morning, afternoon etc".

**The test.** An aspect belongs in the spine now if it changes the shape of something every feature touches:
- the tick;
- the event record;
- the act's contract;
- the location model;
- the identity of things.

Then its seam goes into the target and its build order now (no engine code before approval), even if the feature waits. Anything
else is a feature above the spine, built when a research question needs it. Content domains are already mapped and fenced:
Q-47's missing domains (war and force, knowledge-making, religion and ritual, care and kinship) and L-109 ("the full-history map is
not a backlog"). They are not listed again here.

| Aspect | The spine's assumption today | Verdict |
|---|---|---|
| time within a day | a day is the tick; acts are ordered by their place in each plan, not by hour; events carry a day, not a time | **seam now**: it passes the promotion rule, with nine one-off timings (below) |
| identity of goods | counts, with gear's anonymous pieces | in hand: proposals/goods_with_identity.md |
| containment | containers are flat; remains lie `in` a house | decide with goods_with_identity.md (its open question 6) |
| space beyond a region | the graph of places and roads scales; three global assumptions (below) | a cheap rule now, nothing built |
| information at a distance | carried only (D4-9) | an assumption, named; signals would be a stated exception (§18e) |
| how often minds decide | once a day (D4-13, D4-14); only the talk step and the night's urgent calls ask again | stays, for cost; the time seam lets standing rules react within a day without a model call |

**Time: what exists.**
- A unit of work is 2 real hours: 7 a day in summer, 6 in autumn, 5 in winter (D2-275).
- Days are real. Only the year and a life are compressed (D2-273).
- A time of day is therefore a real hour, and a season's daylight is real; compression does not touch it.
- The work loop already counts each person's units spent as it goes (`used[n]`, run.py, the work step), so each act's start and
  end in the day can be derived today without new input.

**The one-off timings, which make this a promotion** (L-102: "one system for every night or dawn act now handled one by one"):
1. a watch by day or by night (`guard`, `when`: night | day; D2-21, D2-320);
2. setting off in the morning, as the day's first act (run.py, `travel_morning`; D4-67);
3. arriving at midday with half the day's units (world.py:665; D4-67);
4. setting off at nightfall (D4-8);
5. evening acts, such as calling a meeting (`when`: evening; D4-65, D4-66);
6. children's standing order (`when`: children; D2-148);
7. the night's urgent calls (the fuse sub-step; D2-80 to D2-84);
8. pushing on past the day's units, and tiredness the next day (`overwork`; labour.py);
9. gear set for so many nights (D2-310).

**Where the day's order is wrong today:**
- **The interleave is by act index, not by hour** (run.py, the work step: each person's first act, then each one's second, in a
  shuffled order). One person's third act runs beside another's third, whatever hours each has spent. Contested stocks go by list
  position.
- **A theft is seen by anyone at the node that day,** at a chance by where they were (settle.py, `settle_thefts`), not by who was
  near when it happened.
- **The day's sights arrive only at the evening** (sign_timing.md gap 1; L-176). Something seen at mid-morning cannot change that
  day's acts.

**The seam (the architecture's part):**
1. **The day is a timeline:** dawn, the working units (2 hours each, as many as the season gives), dusk, evening, night. The named
   parts (dawn, morning, midday, afternoon, dusk, evening, night) are rows: ranges over the timeline that move with the season's
   daylight.
2. **Every act carries its span** on the person's timeline, derived from the units spent. No new input is asked of anyone.
3. **The work step orders acts by their start,** with ties broken by the day's shuffled order, not by index.
4. **Every event carries its time in the day** as well as its day.
5. **An act may name a part of the day or an order** ("at midday", "after the meal", "at dusk"). An act naming none is placed in
   order, as now. A specific hour is given only where an act needs one. The nine one-off timings become rows of this one `when`.

**What the seam makes possible later** (the features: W-94 and L-102, 37.2's with 37.4):
- being somewhere at the same time: who saw a theft is who was near then;
- first come at a scarce stock;
- a meeting at an hour;
- noticing within the day (L-176), with standing rules reacting at once (the book's `seen` conditions) and no model call;
- night work;
- herding for as long as it takes (L-166);
- fatigue, sleep and rest (W-87, L-157).

**The cost.** Steps 3 and 4 change outcomes: contested draws, and who sees what. So they follow the stored replays (OA-1) and need
a proposal of their own. The event record gains a field. Prompts change only where results quote a time.

**Space: "easy" holds for the graph, not for three global assumptions.**
- **The graph:** a continent, an island chain or another world is more nodes and roads, and a long road is a longer journey.
- **The global assumptions:**
  - **one calendar** for the whole world: one season everywhere, no hemispheres, no day length by latitude
    (`World.calendar`, read 47 times in 17 files);
  - **the weather's local fields are drawn on a plane** from each place's position (climate.py:72, :115);
  - **one regional weather machinery per world** (climate_from_land.md). Each place's own climate already comes from the land
    (D2-220), so this one only matters past a region.
- **A planet needs** the season and daylight read per place, and positions on a sphere.
- **The cheap rule now:** new code asks a place for its season and daylight, and the timeline's daylight row takes the place. The
  47 existing reads move when their modules are touched. Nothing is built.

Open for Zach: whether the time seam goes into the target and its build order, as a proposal after the stored replays, with W-94's
features left to their owner (QA-20); and whether new code reads the season and daylight through a per-place query (QA-21).

## 23. Waking people within the day, and what a call costs (exploration, 8 Dec; nothing decided)

*Moved, 8 Dec: reacting within the day now lives in proposals/within_day_wakes.md (sub-thread WA-3); this section is kept as it was.*

Zach: "What about someone's body/state? I guess that's also a feature, but adding getting tired, proper diseases etc make more
sense? No but the more important thought I had: if everything is cached, and is adding on to cached texts between the rewrites,
shouldn't it be possible for a new model call to be pretty cheap if each is smaller? So we could make multiple things happening
through the day much cheaper, so that responding to things that changes becomes something that could happen in steps relatively
cheaply, or nah?"

**The body.** It is a feature above the spine, and it is 37.2's work: health, fatigue and illness (W-87, benched since 22 Nov),
disease (L-9), rest days (L-157), strength (L-168). What exists: hunger, frailty, wounds, and tiredness after overwork
(`tired_units`, labour.py). It needs two things from the spine, and both are already named:
- fatigue and sleep need the day's timeline (§22's seam);
- contagion needs who was near whom, and when (the same seam, with acts carrying their spans).

Nothing about the body changes the spine's shape. A body's state reaches the person only as signs, under the senses guide.

**What a call costs, measured.** Source: run `water_runs_models_r1` (the multi-model run of 78_runs_models_days0_7.md), from its
journal on the dataset. Costs are recomputed at list prices (claude-api skill, cached 3 Nov), not taken from the CLI's
`cc_equiv_usd`. Haiku is left out: its accounting is flagged as wrong in that report. The script is `wake_cost.py`, beside this
file. The cache is the CLI's 1-hour cache, so a write costs twice the input price, and a read 0.05 of it on these models.

| Opus 5.5, median per call | read from cache | written | output | cost |
|---|---|---|---|---|
| a conversation's first call (start) | 0 to 8k | 27k | 830 | $0.25 |
| the day's decision, continued | 35k | 2.9k | 690 | $0.045 |
| a talk call, continued (the nearest thing to a wake) | 33k | 1.1k | 540 | **$0.027** |
| the evening call, continued | 34k | 1.2k | 345 | $0.024 |

Not every mid-day call continues. Of 75 Opus 5.5 talk calls, 7 were starts, so their mean is $0.05. Of 143 evening calls, 11 were
starts, a mean of $0.037.

| Per agent-day | calls | cost | share of cost in conversation starts |
|---|---|---|---|
| Opus 5.5 (90 agent-days) | 3.8 | $0.26 | 65% |
| Sonnet 5.5 (60) | 3.2 | $0.09 | 71% |
| Fable 5.2 (83) | 4.1 | $0.58 | 69% |

**What this says.**
1. **The engine already does what Zach describes.** Every call after the first in a stretch continues the agent's own cached
   conversation (D4-27), and the talk waves and the night's urgent call (D2-84) are already mid-day continuations. A continued
   call costs about a tenth of a start.
2. **A wake is cheaper, not free: $0.027 on Opus 5.5 when it continues, about $0.05 on average once restarts are counted (a
   tenth to a fifth of an agent-day).** A continued wake's cost splits three ways:
   - re-reading the whole conversation, about 33k tokens: a quarter;
   - writing the new message at the 1-hour rate: a third;
   - the reply and its thinking: two fifths.
3. **The re-reading is the cheap part (Zach, 8 Dec: "it is rereading the conversation from the cache, which shouldn't be too
   expensive?").** 33k tokens read from the cache cost $0.0067 on Opus 5.5, a quarter of a continued wake. The rest is the new
   message, written to the 1-hour cache at twice the input price ($0.009 for 1.1k tokens), and the reply with its thinking
   ($0.011). A lean wake, an estimate not yet measured: a 5-minute cache (1.25 times the input price) and a short menu with a reply
   of about 300 tokens would cost about $0.018. Each wake also adds its message and reply, about 1.5k tokens, to what every later
   call in the stretch reads; at cache prices that stays small.
4. **The cost is set by how often people are woken, not by the price of a call.** Three wakes a day per person adds about a third
   to a run (about a half at the mean price). Waking everyone at every change multiplies it. Run D woke everyone who heard anything, 110 of 110 agent-days, and
   doubled its calls; Cybertron 1's message replies added 0.83 calls to each decision (14_cybertron1_comparison.md, its first
   table and §8). The ration followed (D4-31).
5. **Conversation starts, not wakes, are most of the cost.** They are two thirds of it. Opus 5.5 started 48 decision
   conversations in 90 agent-days, where 3-day stretches (the default; this run sets none) give about 30. The extras fall on
   days when all three Opus agents restart together: most are days the run was stopped and resumed (segments at days 4, 6, 7,
   13 and 21). That is the harness, not the design, and an uninterrupted run would have fewer. The stretch's own restarts remain,
   by design (D4-27).
   Measured by cause on 8 Dec (`restart_cause.py`, review_8dec.md part 2), as shares of each model's cost: stretch boundaries 24 to
   30%; the harness 18 to 29% (resumed runs, often under new code that changed everyone's schema at once); changes in what one
   person knows (people met, places learned) 9 to 12%. A schema held fixed for a stretch would save about 8 to 10% (QA-28).

**The constraints from the code.**
- **One schema.** A wake must use the stretch's one schema. A new schema restarts the conversation at the price of a start
  (prompt.py, the night's choices). The rest of the day's menu must therefore fit the schema the morning call used.
- **A barrier per wake step.** Each wake step waits for every woken person's call. A talk step takes a median of 98 seconds
  (steps table, same run), and a whole day about 8 minutes. Six wake steps a day would roughly double a run's wall-clock time,
  whatever the money.
- **A standing decision.** Zach decided that urgent calls are rare, at most one a night (D2-80: "They shouldn't be that common").
  Waking people often within the day reopens that decision. It is his to reopen.
- **Cache lifetime.** On the CLI path the cache lasts an hour, and a day's steps fall well within it. On the API path the
  default is 5 minutes, and every read renews it. In this run the longest step took 241 seconds, so the 5-minute cache only
  just holds, and a wake step's wait would add to the gap. `cache_ttl_flag` warns when rounds run longer than the cache.
- **A stimulus change.** Waking within the day changes what minds see and when. It is an arm, read against the null arm and an
  end-state reading (scenario_design.md).

**The architecture's part (a shape, not a build).** Reacting within the day has three tiers, cheapest first:
1. **Standing orders react at once, with no call.** The schema already carries some: `on trouble`, `meeting`, children's standing
   order, and the book's `seen` conditions (§18b). Today a `do` rule acts only with units left over, and `seen` reads four fixed
   signs, so none of them interrupts a plan. With §22's timeline they would fire at the hour of the sign, not at evening (§23b).
2. **A wake only for what the standing orders do not cover,** gated by how much is at stake. This generalises the urgent call's
   thresholds (data.py, `call`: death, loss, minor; D2-105), with a cap per person per day.
3. **The wake continues the conversation,** in the same schema. It shows what was sensed, where the person is in their day, and
   the units left, and it may replace the rest of the day's plan.

This needs §22's timeline: a sign needs a time to wake anyone, and the rest of a day needs spans to be replanned. So it is a use
of that seam, not a seam of its own. Two levers could cut the reply's share, neither tried:
- the API's per-message effort setting, which changes effort without invalidating the cache (a beta, on Opus 5.5; whether the CLI
  path offers it is unchecked);
- a short wake menu.

Open for Zach: whether reacting within the day goes into the target as the third use of the time seam, with standing orders first
and wakes gated and capped, which reopens the rare urgent call of D2-80 (QA-22).

### 23b. What wakes a person, how a sudden moment is decided, and four cases (exploration, 8 Dec; nothing decided)

*Moved, 8 Dec: see proposals/within_day_wakes.md (WA-3), which adds the day so far to the wake's message.*

Zach: "But this would make more sense with the timing generalized more, yes? And we would also have to decide the generalized sort
of triggers for someone to wake up. Do they decide it themselves? They can decide to wake on specific things? Or just special
things like the sudden events? And how does acting and making decisions work in a sudden time like this? Do they just make
decisions in the same way, or do certain situations afford different situations etc.? How do we make this generalized enough in a
way that works? How would this work in different scenarios, like if they get attacked, or want to meet with someone, or look out
for something, or make decisions on a hunt, etc.?"

**Yes, the timeline comes first** (§22, QA-20). Without times in the day there is no "while", no "who was near then", and no rest
of the day to replan.

**The general form already exists: the fuse registry** (fuse.py; conflict/fuse_events.md, 37.4's). Each kind of event is a data
row and three registered functions:
- the row gives its sense, who can detect it and with what chance, the fuse (how many acts the woken get), the choices, and what
  happens with no call;
- `SOURCES` says which events happen, `DETECT` who notices them, `CHOICES` what each answer does.

Answers set in advance already settle most cases without a call:
- travel's `on trouble` and `meeting` (stop or pass by);
- `guard`;
- the standing fallback;
- the book's `do` rules. These act only with units left over, and `seen` reads four fixed signs, so they do not interrupt a plan
  today.

Travel decides itself most of the time; a call comes only above thresholds (D2-105; data.py `call`: death, loss, minor).

The registry has three limits:
- it runs only at night and on the road;
- its kinds come only from the engine;
- it allows one call a night (D2-80).

**1. What may wake someone: three sources and one gate.**
- **The world:** events of the engine's kinds, such as a raid, fire, a beast in the fold, a stranger arriving, or a meeting on the
  road.
- **Appointments the person made:** a meeting at an hour, or being at the ford at midday. These are scheduled turns for whoever is
  there, not interruptions.
- **Watches the person set:** "if the trader comes", "if the cows break out". A watch may name only a sign the person could sense
  where they will be (the senses guide's vocabulary). It is capped at a few, and it costs: a lookout by day spends units (`guard`,
  D2-320), and a watch kept while working detects at a lower chance.
- **The gate:** a call comes only if the sign is detected, and either the stakes pass the floor (death or loss, as D2-105) or it
  matches the person's own watch, and no answer set in advance covers it. Otherwise that answer, or the default, acts, and the
  person hears of it in the evening.
- **Who decides:** both, in layers. The engine sets the floor; the person sets everything above it. Choosing what to attend to is a
  real choice, so watches belong to the person.
- **Unmeasured:** no published run has the rules grammar (built 23 Nov; the latest export is 20 Nov), so it is not known whether
  models write conditions at all. In water_runs_models_r1, the road's answers in advance were set in 15 of about 2,100 day
  replies. Note-writing proved a model trait (38_memory_use.md); watches may measure the model, not the world. So the defaults must
  work when nobody writes a watch, and a run must measure it before watches carry weight.

**2. How a sudden moment is decided: the same way, in a different situation.**
- **The decision is the same:** the same mind, the same conversation and the same schema (D2-84).
- **The situation differs in three things, all data on the event's row:**
  - **what is sensed:** signs, not the truth ("a crash at the fold", not "wolves");
  - **the time to respond:** the acts that fit before it settles (the fuse; by day, in units or parts of one);
  - **what is afforded:** the event's choices, and the ordinary verbs that fit the place and the time left (the row's `also`).
- **The message also says where the person is in their day:** the units spent and left, what they hold, and who is near.
- **Afterwards,** the rest of the day continues as planned, or is replanned from the units left.
- **So situations afford different acts, but as data on the event's row, not as a different way of deciding.** That is what keeps
  it general.
- **Interruption.** By night the day's work is done; by day a wake lands inside a plan. The grain is the unit (2 hours), which acts
  already count:
  - the act in progress finishes its unit, or stops with the units spent kept;
  - whether its product divides pro rata is a question per verb.
- **Talk inside a wake** happens only if the time allows. The `alarm` choice is itself an event that others can detect.
- **Two people woken by one event share one wave** (D2-82), a rule flagged as provisional (Q-19, L-6).

**3. Four cases.**

| | Attacked by day | A meeting | Looking out for something | On a hunt |
|---|---|---|---|---|
| Source | the world: a raid | an appointment (`meet` with a time and a place; today a meeting is called for the start of tomorrow) | the person's watch, or a lookout | the hunt's own encounters (wild.py: a search over time, each encounter at its own time) |
| Who notices | those near at that hour, by sight or sound; a watcher more surely | those who come | the watcher; a lookout more surely than someone working | the hunters still out at that time |
| Time to respond | short: the fuse, set by the building or the open | the meeting's length (talk waves; the road's meeting has 3) | depends on what is seen | the encounter |
| Answered without a call by | `guard`; a household rule ("defend the fold") | none: a meeting is a call by nature, but only for those there | a `do` rule with `seen` ("when the run is seen, fish") | the choices made at the start: what to look for, how far, and (new) "follow a wounded beast", "turn back at dusk", like travel's `on trouble` |
| A call when | detected, and the stakes pass the floor | always, for those there | the watch matches and no rule covers it | a dangerous beast (D2-193) or another party: above the floor |
| The menu | defend, flee, hand over, alarm; move, take | tell, say, offers; then back to the plan | the plan's verbs, and what the sign makes possible | press on, give way, share, call others |

The hunt shows the hard part. Its encounters already fall at times, and each is settled by rule. A decision inside it needs the
hunt to pause, keep its state across a call and resume. That is new code, and hunts are 37.2's.

**4. How to make it general: five pieces.**
1. **One registry of situations,** the fuse registry made general. Each row gives the sense, who detects, the time to respond, the
   choices and the default. Its sources are world events, appointments, watches, and stages inside long acts (a hunt's
   encounters, a road's stretches).
2. **Events on the timeline** (§22), so detection reads who was near at the time.
3. **One gate:** detected; above the floor or matching the person's own watch; no answer set in advance covers it.
4. **One decision form:** a continuation in the one schema. The menu goes in the message, from choices the schema already holds:
   an event's choice names join the schema's list for everyone, as fuse choices do now (prompt.py, the actions' `do` list).
5. **A resumable act:** an act can stop at a unit boundary or an encounter, wait for a call, and then resume or end.

Pieces 1 to 4 generalise code that exists. Piece 5 is new, and the hardest.

**Cost** (water_runs_models_r1, list prices): the evening meeting's calls cost a median of $0.096 (30 calls); the road's urgent
calls $0.024 (3). Whether people are woken stays rare is set by the gate and a cap per person-day.

**Recommended order:**
1. the timeline (QA-20);
2. events at times, with detection by who was near;
3. the gate, with answers set in advance and no wakes yet;
4. a dry run that counts the wakes the gate would have given, with no model call, so the cost is known before it is spent;
5. then wakes.

Fuse events are 37.4's; hunts and timed acts are 37.2's (W-94, L-158, L-166). This section gives the seam and leaves the features
to them.

Open for Zach: whether reacting within the day is designed this way: the fuse registry made general (world events, appointments,
the person's own capped watches, stages inside long acts), one gate, one decision form, built after the timeline, with a dry run
before any wake (QA-23).

## 9. Open questions for Zach

1. **The shape (QA-1).** Is the target right: one registry form, three layers, the lifecycle with promotion at the second user, folders
   moved when touched? *Recommend: yes.* If not, say which part feels wrong.
2. **Conditions (QA-2).** Should a condition another system reads be written in the one grammar, with lambdas kept only for a package's
   own rows (§2)? *Recommend: yes.* The alternative is lambdas everywhere: more fluid, but nothing can read them and the load check
   cannot see inside them.
3. **Replay (QA-3).** When a mechanism is promoted, may old runs stop replaying under the new code, provided each such run is recorded with
   the last commit that replays it? *Recommend: yes, with that record.* The alternative keeps every old path alive.
4. **Content against the core (QA-4).** Should new content wait only for the promotion it needs (works before stage 5), or for all of
   steps 1 to 4 in §8? *Recommend: only for the promotion it needs, plus steps 1 and 2 first,* since they are cheap and stop the
   growth.
5. **How strict D2-354 is.** Is §6's table of what systems own right? In particular: does the generator keep its catalogue by
   name, and do the founders keep hand prose?
6. **Settings paths (QA-6).** Do worlds off the standard settings (old prompt, no evening, no tags) still run on the new engine, or
   do they freeze at a commit under the replay policy (§14 item 1)? *Recommend: freeze;* the migration then covers one engine.
7. **State keys (QA-7).** Should each feature declare the state keys it writes and reads, `today`'s included (§14 item 2)?
   *Recommend: yes, in step 1.*
8. **The satellites (QA-8).** Are §13's four contracts right (builders write a world file; analyses call the engine's functions;
   players share one view and parse; readers read the journal only), with the start checks moved to a runner and the guard over
   all of `cybertron2/`? *Recommend: yes.*

## 10. What this draft rests on, and what is not yet checked

- Read in the code: the chokepoint and primitives, `World.__init__`'s seeders, `verbs._technique`, the sign walker and row format,
  the night's opening, `process.py`'s rows and registration, `packs.py`, `renewal.py`, `data.py`'s tables and imports.
- Taken from the surveys and not re-checked here: their counts of mechanisms, branches and copies. Their method is stated in each
  (AST walks with stated under- and over-counts). Survey A notes the counts were read through by hand per file.
- Done since: the map (map.md) and the estimate (estimate.md), both at 82f8b92c and due for a re-baseline (§14 item 5).
- The interface rebuild's registry is now on main (`engine/iface.py`, with a load-time `check`). It is the nearest model of the
  registry form and should be read in full before step 1 is briefed; §13 and §14 read only its outline.

*Current as of 6 Dec 2026 (e135dde4): §13 to §20 added, and contracts.md beside it; to be rewritten as one document.*
