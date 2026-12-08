---
id: docs/cybertron2/proposals/goods_with_identity.md
kind: proposal
updated: "2026-12-08"
---
# Goods with identity: pieces in the kernel

*proposal · discussion · `docs/cybertron2/proposals/goods_with_identity.md`*

> goods told apart one by one (letters, keys, tallies, seals, a particular tool): gear's per-piece store promoted into the kernel, counts kept as the quantity, identity kinds with ids and declared fields, pieces named in acts and in the journal ([[WA-1 Goods with identity|WA-1]], [[W-112 Priority thread b|W-112]])


**Status:** discussion (8 Dec 2026). Nothing decided, nothing built.

**Owner:** arch (thread [[WA-1 Goods with identity|WA-1]], under the architecture overhaul [[W-112 Priority thread b|W-112]]). Others involved:
- 37.4 owns the kernel (`world.py`'s primitives) and is named on any merge ([[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]]);
- 37.2 owns the gear unit (`gear.py`, u3), whose store this promotes;
- documents are 37.2's (information_economics.md), with 37.4 (spec/information).

**Thread:** [[WA-1 Goods with identity|WA-1]] ([[W-112 Priority thread b|W-112]]); from target.md §21, redesign 1 (offer [[OA-4 Design goods with identity|OA-4]], taken by Zach on 8 Dec: "Write that proposal").

## Summary

Some goods must be told apart one by one: a letter, a sealed charter, a key to one door, one half of a tally, a particular sword.
The engine holds goods as counts per item in each container.

Gear already keeps a record per piece beside the count (`gear.py`, world schema 13). Those pieces are anonymous, padded with new
ones where a world seeded none, and chosen by wear.

This proposal does four things:
- it promotes that store into the kernel, so there is one per-piece store, not a second;
- it keeps counts as the quantity, so no reader of goods changes;
- it adds identity: an item kind may declare that its pieces carry an id and named fields, that an act may name one, and that the
  primitives move the one named;
- it records the id in the journal.

The kernel holds and moves pieces and never reads what a field means.

Letters, keys, tallies and seals are written out below as cases that test the substrate. Each one's design belongs to its own
owner.

## The proposal

### 1. What exists (read from the code, 8 Dec)

| Form | Where | What it is |
|---|---|---|
| counts | every container's `goods {item: qty}` (world.py docstring) | the quantity; floats; read 153 times in 24 files (engine, wild, capacity, c2viz); written through `transfer`, `create` and `destroy` (83 calls) |
| the wear map | `wear {item: uses}` ([[D2-46 Weapons wear|D2-46]]) | one running wear per item kind, for the older tools (crude and copper tools, the plough, bedrolls, tents); not pieced (gear.py docstring) |
| gear's pieces | `pieces {item: [{life, rot, of, barked, torn}]}` (schema 13; u3 §3.1, basis.md §6) | one record per whole unit of a pieced good. A count with fewer pieces is padded at full life when read (`gear.pieces`). Chosen most worn first. Moved by `on_create`, `on_transfer` and `on_destroy`, which the kernel's primitives call into `gear.py` (world.py `p_transfer`, `p_create`, `p_destroy`, `p_wear`) |
| laid gear | a set thing's `set.gear` and `set.pieces` | gear laid in the water or the wood (u2), moved by `lay` and `unlay` |
| a processing lot | a container's `lot` | a batch of bulk goods in a process (u4); not units |
| a catch | a set thing's `catch [{kind, n}]` | the words for what the goods are (heads caught); not units |
| lines on buildings | a building's `lines` ([[D2-169 Buildings carry what their people write|D2-169]], [[D2-170 A line costs its own engraving|D2-170]]) | text written on a building; cannot be carried |

Documents, parchment, seals and keys do not exist (information_economics.md: "Not built: parchment, documents, letters, boards,
shelves, scribes"; [[L-121 Wildlife pack K8 crafts and wild goods|L-121]] defers parchment, seals and quills). [[D2-24 The first-world goods include copper, salt, documents, hides and…|D2-24]] decided documents are first-world goods, and [[D4-35 Everything happens in a place|D4-35]] that a
document is somewhere.

**Found while reading ([[LA-2 Gear's wear is lost at death|LA-2]]):** death bypasses the per-piece state.
- `p_die` copies a dead person's goods into the remains, or adds them to a killer's hands, without moving the pieces or the wear
  map.
- On Eelmouth, a gill net with 20 of its 25 uses left reads as new (25) on both paths, and the stale piece stays in the emptied
  hands.
- Any direct writer of goods outside the primitives does the same. Besides `p_die`, a search of the engine for writes to
  `goods` found only the world build's seeding (`world.py:272`, `:307`, `:333`); the property test (§2 item 5) is what would show
  any it missed.

### 2. The design

1. **Counts stay the quantity.** `goods {item: qty}` is unchanged, and so are its 153 reads. A piece only adds fields to a unit the
   count already holds.
2. **One store, in the kernel.** The piece store moves from `gear.py` into the kernel's goods code:
   - the store and its ordering;
   - `on_create`, `on_transfer` and `on_destroy`;
   - the padding of condition pieces.

   Gear keeps its lives, rot, mending, the laying of set gear and its words, and calls the kernel's store. This is the promotion
   rule (target.md §4, §19): a mechanism moves to shared at its second user. Gear is the first user; the first identity kind is
   the second.
3. **Two kinds of pieced good, declared on the item's row:**

   | Declaration | Pieces | Padding | Chosen when an act names none |
   |---|---|---|---|
   | `piece: condition` (gear today) | anonymous; fields of state (`life`, `rot`, ...) | yes, as now: a seeded count with no pieces reads at full life | most worn first, as now |
   | `piece: identity`, with `fields: [...]` | each has an `id` (`P<n>`, from a state counter), its declared fields and `made {day, by, at}` | never: the count equals the pieces exactly | by a stated rule (open question 1), deterministic |

   An identity good moves in whole units only. A fractional quantity of one is refused, naming the rule.
4. **Primitives.** These are the only writers, as now (contracts.md §5):
   - `transfer` and `destroy` take an optional `pieces: [ids]`. Without it, the selection rule applies.
   - `create` takes an optional `pieces: [{fields}]` for identity kinds.
   - `set_piece (container, item, id, field, value)` changes one field, such as a seal set or broken, words added, or a mark cut.

   The ids chosen and the fields written go into the change log's arguments and results (journal.md), so a replay and a reader see
   which piece moved.
5. **Direct writers move onto the primitives:**
   - death (both paths), which fixes [[LA-2 Gear's wear is lost at death|LA-2]] for condition pieces and the wear map;
   - the world build's seeding, which also takes seeded identity pieces from the world file (a seeded charter in the hall),
     checked by the item row's schema at load.

   A property test runs over the stored replays ([[OA-1 Build the migration's safety net now, as test code only|OA-1]]) and every unit test world:
   - for every identity item in every container, count == pieces;
   - for every condition item, pieces ≤ count.
6. **Naming a piece in an act.** An act's `item` may carry `piece`: either an id shown to the person, or words that the resolver
   matches against the fields the person can see ("the letter from Alda"). An ambiguous name is refused, naming the choices, as
   `Refused` does now.
   - **What a person sees:** their identity pieces listed one by one with their visible fields (who it is from, a seal, a mark),
     and condition pieces as now (a count and state words: `gear.held_words`).
   - **This changes the stimulus:** prompt snapshots change, and the instrument's version is recorded (target.md §15 item 2).
7. **The kernel never reads a field's meaning.**
   - A seal does not authenticate.
   - A key's `opens` opens nothing by itself: the door's feature reads it.
   - A document's text is not law.

   The feature that owns an item kind declares its fields and their sign rows, and does whatever reading of them its rules need.
   This keeps [[DA-5 People enforce|DA-5]] and target.md §18d: the record is an object people make, hold, read, copy, forge and burn.
8. **Schema.** The next world schema (16 is already taken by node positions on another branch, [[W4-1 Node positions|W4-1]]; numbered with 37.4
   when either lands) adds:
   - for identity kinds, `pieces` entries with `id`, `made` and the declared fields;
   - a top-level counter `piece_seq`.

   Older checkpoints hold no identity pieces, and their condition pieces are unchanged, so they resume as they are, with the counter
   at 0. The item rows' declarations go into the run's frozen tables (journal.py).

### 3. Cases written out, to test the substrate (not designs)

- **A letter.** Writing on a blank sheet (a counted good) destroys one sheet and creates one `letter` piece:
  `{text, by, day, at, seal: null, copy_of: null}` (information_economics.md's document: "text, author, round, node, seal, copy-of,
  condition").
  - Carried by `transfer` naming its id.
  - Read by an act of the information feature, which puts the text in the reader's knowledge.
  - Copied as a new piece with `copy_of`.
  - Burned by `destroy` naming it, or with the building's stock.
  - The substrate holds all of this.
- **A key.** A piece `{opens: building, by}`. A barred door asks whether the person carries a key piece that opens it. That would
  replace the `access` right in `can_enter` (world.py:648; target.md §21, redesign 2). A smith copying a key makes another piece
  with the same `opens`. The substrate holds it, and the door's rule is the door feature's.
- **A split tally.** One act makes two pieces with a shared `tally` field and the notches cut; each party keeps one. Matching the
  halves is the people's comparison when both are seen, never an engine verdict. The substrate holds it. Making two pieces in one
  act is `create` with two field sets.
- **A seal.** A `seal matrix` piece `{device}`. Sealing sets `seal: device` on a document piece. A forged matrix is another piece
  with the same device. Authentication is people comparing what they see. The substrate holds it.
- **A particular sword.** This needs condition and identity together: wear, and a name or history. It works if an identity kind
  may also carry condition fields and is chosen by name. Whether gear items may become identity kinds is open question 2.

### 4. What this does not give

- **Pieces are whole units of one item kind.** Bulk goods (grain, fish, timber, firewood) stay counts, and a measure of them
  carries no trace of where it came from. A mark on a bulk good would need goods nested in a marked container (grain in a marked
  sack). Containers are flat, so that is a further change, and it is not proposed.
- **Beasts are herds, which are counts.** A brand belongs on the herd record and goes with a split, not on pieces.
- **So target.md §18e's first-ranked medium, "marks and provenance", is only partly served:** discrete goods (documents, keys,
  tools, sealed things) can be traced; bulk goods and beasts cannot.

### 5. Order

1. **After the stored replays ([[OA-1 Build the migration's safety net now, as test code only|OA-1]]):** move gear's store into the kernel. This is byte-identical on the replays: no behaviour
   changes.
2. **Death and seeding onto the primitives, with the property test.** This changes behaviour in worlds with gear: a dead person's
   gear keeps its wear ([[LA-2 Gear's wear is lost at death|LA-2]]). It is checked against the replays, the change named.
3. **Identity kinds, the new primitive arguments, `set_piece`, the schema and the act naming.** These are merged dark behind a pack
   switched off ([[DA-4 Code (cybertron2, c2viz, tests, tools, pyproject.toml) lands on…|DA-4]]), with no item using them.
4. **The first identity item, with its owner's design:** documents (37.2 with 37.4), or keys with the door (redesign 2, 37.2 and
   37.4 under [[W-86 Households generalised into institutions and laws|W-86]] and [[L-106 MAJOR what the engine remembers and settles for agents, and…|L-106]]). Until a second kind exists, nothing beyond step 3's switch is generalised (target.md §15 item 6).

Estimate (unverified): steps 1 to 3 take about 3 to 5 builder-days. Step 1 depends on [[OA-1 Build the migration's safety net now, as test code only|OA-1]], which is not yet approved.

## Why

- **Records as objects need it** (target.md §18d, §18e, §21). A register, a letter, a tally, a key and a seal must each be one
  thing that is somewhere, held by someone, readable, copyable, forgeable and burnable. Counts cannot say which.
- **One store, not two.** Without this, documents would build their own per-unit record beside gear's. That is how this codebase
  grew its copies (target.md §16: nine works, nine wears). The architecture's rule is to promote at the second user, and this is
  that moment.
- **The bypass shows the need for an owner.** [[LA-2 Gear's wear is lost at death|LA-2]] shows per-piece state lost wherever goods are written outside the primitives. A
  kernel store with a property test catches that class of fault.
- **Additive for readers.** Counts stay the quantity, so the change is invisible to the 153 reads of goods and to the analyses.

## Alternatives considered

- **A letter as its own container (a thing with a place).** Containers have a place and goods, and are not held inside other
  containers: there is no nesting. A letter in hands would have to be a second location system. Rejected.
- **Documents as building lines ([[D2-169 Buildings carry what their people write|D2-169]]).** Built, cheap, readable by whoever enters. But a line cannot be carried, given, stolen
  or burned apart from its building. It stays what it is, a public notice, and is not used for letters or registers.
- **A separate `documents` table keyed by id, with a `where` field.** This is a second place for goods beside containers. Every
  move must update both, against one location model ([[D4-35 Everything happens in a place|D4-35]]). Rejected.
- **Every good as pieces.** It costs memory and time on bulk goods that nobody tells apart. Rejected.
- **Copying gear's store for documents and leaving gear alone.** That gives two stores, the duplication the architecture exists to
  stop. Rejected.

## Open questions

1. ([[QA-41 When an act names no piece of an identity good|QA-41]]) When an act names no piece of an identity good, which goes first: the oldest, the newest, or is the act refused?
   Recommended after the 8 Dec review: take it only when one is held; otherwise refuse, listing the pieces held by their visible
   fields, so no one hands over the wrong letter or key.
2. ([[QA-42 Whether a gear item may also be an identity kind|QA-42]]) May a gear item be an identity kind (an heirloom sword, a named boat), chosen by name but worn as gear?
3. ([[QA-43 Whether every per-unit state becomes explicit pieces|QA-43]], with 4) Should the older wear map ([[D2-46 Weapons wear|D2-46]], the converted tools of [[D2-310 Lives counted in nights|D2-310]]) fold into condition pieces, leaving one per-unit form?
4. ([[QA-43 Whether every per-unit state becomes explicit pieces|QA-43]]) Should the world build write condition pieces explicitly (no padding when read), so the invariant is exact for every kind? This
   changes checkpoints but no behaviour.
5. How much of another's piece a person sees: the visible fields (a seal, a mark, the hand it is written in), but not a sealed
   letter's text? This is the senses guide's call, by the feature that owns the kind.
6. Nesting (goods inside a marked container): not proposed. Is it wanted ever, for provenance of bulk goods? The outside review
   (8 Dec, part 2) adds that trade, boats and barrels, the coast and carts all want the same thing: a vessel, a container that
   holds goods (or people) and moves. Not ruled out by this design; nothing built for it.
7. A piece changing kind (target.md draft 1's "type transitions": a sapling to a tree, a hide to leather) as the same piece with
   a new kind, or a new piece made from it. Carried here by the overhaul's §14 (8 Dec comparison).

## Affects

- **spec/core/world_schema.md:** the next version (identity pieces, `piece_seq`).
- **spec/core/architecture.md:** the primitives' optional `pieces`, and `set_piece`.
- **spec/record/journal.md:** piece ids in the changes.
- **spec/economy/goods.md:** goods told apart one by one; counts remain the quantity.
- **spec/information/letters_and_documents.md:** documents as identity pieces, when their owner designs them.
- **Code:** `world.py` (the goods primitives, `p_die`, the build), `gear.py` (calls the kernel's store), `schema.py`, `journal.py`,
  the act resolver and the prompt (naming and showing pieces).

## History

- **8 Dec 2026:** proposed by arch, at Zach's ask ("Write that proposal") after target.md §21 found the need.
  - **Correction to §21:** §21 said containers hold only counts. Gear's pieces (schema 13) already exist, so this is a promotion of
    an existing mechanism, plus identity. It is smaller than §21 said.
  - **Found while reading:** the death bypass ([[LA-2 Gear's wear is lost at death|LA-2]]), checked on Eelmouth.
- **8 Dec 2026 (an outside review, checked: docs/review/41_architecture/review_8dec.md):**
  - the schema number is left to the next free one, since 16 is taken on another branch ([[W4-1 Node positions|W4-1]]);
  - open question 1 gains a recommendation: take the piece only when one is held, otherwise refuse with the list;
  - three questions are added:
    - 7. **Laid gear:** what happens to an identity piece laid with `lay` and lifted with `unlay` (`set.gear`, `set.pieces`), which
      design items 2 and 3 do not cover.
    - 8. **Counts and pieces:** for an identity kind, the kernel's primitives write the count from the pieces, with an invariant
      check, so the two cannot drift.
    - 9. **References and prompts:** what a piece shows when what its fields name is gone (a burned door, a dead writer), without
      giving news the holder could not know; how a person holding many pieces is shown (grouped, inspected on demand), never by
      raw id.
- **8 Dec 2026 ([[OA-8 Write the architecture itself as spec records in specarchitecture|OA-8]], the architecture written as one text):**
  - the open questions are asked of Zach: whether to build it as proposed ([[QA-40 Whether goods with identity is built as proposed|QA-40]]); an act naming no piece ([[QA-41 When an act names no piece of an identity good|QA-41]]); a gear item as an
    identity kind ([[QA-42 Whether a gear item may also be an identity kind|QA-42]]); every per-unit state as explicit pieces ([[QA-43 Whether every per-unit state becomes explicit pieces|QA-43]]). Each defaults to building nothing.
  - the schema note is out of date: schema 16 is now on main, and c2viz's open pull request 25 takes 17, so this takes the next
    free number after that.

## Sources

- **Code:** world.py (`p_transfer`, `p_create`, `p_destroy`, `p_wear`, `p_die`, `PRIMITIVES`, the container docstring); gear.py
  (the store, `pieces`, `on_*`, `held_words`); placed.py (`catch`); process.py (`lot`); journal.py; schema.py.
- **Spec:** spec/core/world_schema.md (version 13).
- **Decisions:** [[D2-24 The first-world goods include copper, salt, documents, hides and…|D2-24]], [[D4-35 Everything happens in a place|D4-35]], [[D2-46 Weapons wear|D2-46]], [[D2-169 Buildings carry what their people write|D2-169]], [[D2-170 A line costs its own engraving|D2-170]], [[D2-309 One capital factor for every lasting thing|D2-309]], [[D2-310 Lives counted in nights|D2-310]].
- **Proposals:** information_economics.md (documents as objects); w73_design/basis.md §6 (a piece of gear), u3_making.md §3.
- **Target and records:** target.md §15, §16, §18d, §18e, §21; contracts.md §5; [[L-121 Wildlife pack K8 crafts and wild goods|L-121]]; [[LA-2 Gear's wear is lost at death|LA-2]].
