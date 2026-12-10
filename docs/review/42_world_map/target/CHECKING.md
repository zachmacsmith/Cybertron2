# Note: how the target's declarations get checked (a linter, a load check, a world check)

10 Dec 2026. A note, not a decision. It answers Zach's question of whether the engine can have "a compilation layer like a
programming language to make sure everything makes sense", where the checks are part of the language of what different
things require and pass on, and whether a linter would do it.

## Where the target stands

`DESIGN.md` and the files beside it hold the declarations such a layer would read: each type's fields with type, unit,
default, level and writers; each type's links and families; each feature's reads, requires, events, forms, slots and
contributions. `check_target.py` checks those files against each other. Nothing in the target says what checks the engine
itself, or with what rules. It is the program without the compiler.

Covered as checkable data: field types, units, levels and writers; what a link points to; layer direction; events, steps
and forms named the same by both sides.

Written only as prose, or absent:

- what a type requires of its kinds (each kind's `adds:` line is a sentence);
- what a family (made thing, place, holder) demands of its members;
- whether a link is required, and how many;
- requirements that pass on ("every kind of made thing must give fire a burn row");
- anything checked while a run is going (a thing made, a kind changed).

## One set of declarations, three checkers

The type and feature declarations the engine loads are the single source. No checker keeps a list of its own.

| Checker | Sees | Checks | Runs |
|---|---|---|---|
| **Linter** | source code only | layer direction (no world feature imports society; no feature imports a caller); a feature writes only fields that list it as a writer; no assignment to a thing's fields outside the kernel's operations | on every commit |
| **Load check, no world** | the registries as assembled | everything features require of each other and of kinds: every kind of a family supplies each row asked of that family; every form has an answerer for every kind it can reach; every slot is declared below and filled from above; step order has no cycle; every parameter overridden is declared | as a test in CI, and whenever the engine starts |
| **World check** | one world's things | every thing carries the fields and required links of its type, its kind and each feature's record on it, typed and in range | when a world loads; the same rules on one thing when it is made or changes kind |

The linter gives encapsulation. The load check gives the "compile" behaviour: adding a kind fails until it meets what
others require of it. A linter alone cannot give that, because kinds and rows are registered and assembled, and no one
source file holds them.

The linter's write rule is sound only if every write goes through a kernel operation that names the field literally (P11).
Python allows writing through an alias, which no linter can follow.

## The rule forms

A fixed, small set, written as data in the declarations:

1. A type requires a link (to what, how many).
2. A family requires a field, a record or a row of each member kind.
3. A feature requires a row from every kind of a family (this is the one that passes on).
4. A kind adds a record, with its fields.
5. A field allows only its listed writers.
6. A layer may require only layers below it.

## Limits and cautions

- It checks that data is present, typed and owned. It does not check that a rule is right.
- Checking writers while a run is going costs time on every write; the linter does that job without it.
- The rule forms stay a fixed list. A rule language that grows becomes a second engine to maintain.
- Open: whether requirements only flow down (a family to its kinds) or also across (a feature that extends a kind takes
  on that kind's obligations to others). They need different machinery.

## Where it fits in the restructure order

Stage 0 (the linter's layer rule, as the guard) and stage 1 (the load check and world check, with the kernel's
mechanisms). `DESIGN.md` section 8.
