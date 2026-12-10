# The world map: the engine's types, features, tables and webs, as design

**Status:** design only, in discussion. Nothing here is decided and nothing here is code the engine runs. It supports the
proposal `docs/cybertron2/proposals/world_skeleton.md`.
**Mapped against:** the restructure branch `claude/arch-overhaul` at the commit named in `inventory.json` (world schema 18).
**Check it:** `python3 docs/review/42_world_map/check.py` (references resolve; every state field, data table, verb and engine
module is placed exactly once). **Read it:** `MAP.md`, rendered by `python3 docs/review/42_world_map/render.py`.

## Why this form

Structured files, one per entry, so that the design can be checked the way a world will be checked when it loads. The vocabulary
(types, fields with a level, operations, requires, table rows) is the one a feature's real manifest would use, so a file that
survives review can become the manifest.

## Levels, top down

Each level refers only to levels above it.

| Level | File(s) | Holds |
|---|---|---|
| 0 | `ontology.yaml` | realms, families, links, the four field levels, forms, the list of types |
| 1 | `types/<type>.yaml` | a type's links and fields, each field at a level, with type, unit and who writes |
| 2 | `kinds:` in each type file | the subtypes of a type, what each adds, which feature registers it |
| 3 | `features/<feature>.yaml` | what a feature extends, its operations and queries, what it reads and requires, what it contributes |
| 4 | `tables/<table>.yaml` | a row type: its columns, where its rows are today, which features contribute rows |
| 5 | `webs.yaml`, `mechanisms.yaml`, `day.yaml` | what travels along which links; the kernel's mechanisms; the order of the day |

## The four field levels (the line between shared and private)

They differ by who may **write**, not who may read.

- `structure`: id, kind and links. The kernel's. Anyone reads.
- `fact`: a physical quantity about the thing, true whichever feature last wrote it; someone standing there could observe it.
  Anyone reads. Several features may change it, each through a named operation (`writers`).
- `state`: describes the thing, but one feature knows how it changes. Anyone reads. Exactly one `author`.
- `bookkeeping`: how a rule keeps count (an accrual, a timer, a cache, a per-day flag). Read and written by its `author` only.

Tests, in order: Would it still be true and meaningful if the feature that writes it were removed? (fact.) Does it describe the
thing in a way another feature or a person looking could use? (state.) Otherwise bookkeeping.

## File formats

Names are lower_snake. A reference is `<type-or-record>.<field>`, `<feature>.<operation>` or `<feature>.<query>`. One line per
field (YAML flow style). Plain words; no code.

### `types/<type>.yaml`

```yaml
type: parcel
realm: world
families: [place]
what: "one sentence"
status: exists                 # exists | proposed
today: {record: parcels, owner: cybertron2/engine/owners/parcels.py}
links:
  - {link: next_to, to: parcel, today: parcels.adj, note: "with a side"}
fields:
  cover: {level: fact, type: "one of COVERS", unit: null, author: land, writers: [farming.clear, building.build_over],
          today: parcels.cover, conf: high, note: "also acts as the parcel's kind"}
kinds:
  field: {what: "ground that is sown", when: "cover is field", registered_by: farming}
retire:                        # fields of today's record that should not survive, with why
  - {today: parcels.was, why: "..."}
open: ["a question for Zach, in plain words"]
```

Field keys: `level` (required), `type`, `unit` (null if none), `author` (the feature that defines it; required for state and
bookkeeping), `writers` (for a fact: the operations that may change it), `today` (the schema field it is now: `record.field`, a
list if several, or `none` if proposed), `conf` (`high` | `med` | `low`: how sure the level is), `note` (short; say why when
`conf` is not high).

### `features/<feature>.yaml`

```yaml
feature: farming
realm: world
what: "one sentence"
role: feature                  # kernel | mechanism (floor: features stand on it or register into it) | harness (runs a world from outside) | feature
status: carved                 # carved (has a folder) | core (its code is still in core files) | proposed
today:
  modules: [cybertron2/engine/features/farming/farm.py, ...]     # every engine module is listed by exactly one feature
records:                       # typed records this feature attaches to a thing, kept in its own state
  crop: {on: parcel, when: "cover is field", today_table: farming.crops, fields: {kind: {level: state, ...}}}
day_record:                    # keys of the day's working record (s["today"]) this feature owns
  green_cut: {level: bookkeeping, what: "..."}
registers_kinds: [parcel.field]
operations:                    # the only way anything of this feature's is written, and the only way it writes a fact
  reap: {on: parcel, changes: [crop.amount, parcel.fertility], what: "..."}
queries:                       # questions others ask that are a rule, not a field
  standing: {of: parcel, gives: "whether a crop stands and what", askers: [herding, wild, perception]}
reads: [parcel.cover, herd.head, weather.wet]          # others' structure, facts and state it reads
requires:                      # what it needs to exist elsewhere, checked when features load
  - {of: "kinds of stock", need: "dry_mass (kg per plot)", why: "..."}
contributes:
  verbs: [tend]                # every verb is listed by exactly one feature
  crafts: [sow, reap]          # names of rows it would contribute to tables/crafts.yaml
  items: [grain]
  signs: "about 14 rows, sight and smell"
  steps: [{when: night, what: "crops grow", after: [weather]}]
  text: ["the sowing lore in founders.py"]
webs: []                       # webs it emits onto or runs (see webs.yaml)
open: ["..."]
```

### `tables/<table>.yaml`

```yaml
table: crafts
what: "one sentence"
status: exists
today: ["cybertron2/engine/data.py:TECHNIQUES", "cybertron2/engine/features/wild/rows.py:TECHNIQUES"]   # as keyed in inventory.json
rows_today: 96
row:                           # the row type: its columns
  verb:     {type: "a verb", required: true}
  requires: {type: text, required: false, what: "what one must have beyond place and materials"}
contributors: {farming: 11, herding: 3, wild: 13}        # which features would give its rows, roughly how many
consumers: [verbs, knowledge, prompt]
open: []
```

Tables that are not content (a dispatch dict, a cache, a list of names used once) go in `tables/_internal.yaml` as
`internal: {"<inventory key>": "why it is not a content table"}`.

## Ground truth and coverage

`inventory.json` was taken from the code: `top` (the 29 top-level keys of the state), `today` (the 43 keys of the day's working
record), `fields` and `nested` (the fields of each record), `modules` (every engine module with its lines), `tables` (every
module-level table with four or more rows), `verbs` (the 40 verbs).

The checker requires that each of these is placed exactly once:
- a record field: as the `today:` of one field or link in a type or a feature's record, or under `retire:`;
- a key of the day's record: in one feature's `day_record:`;
- a top-level key: by a type's `today.record`, a feature record's `today_table`, or `mechanisms.yaml`;
- an engine module: in one feature's `today.modules` (the kernel and the callers are features too, with `realm: run`);
- a table: in one table file's `today:`, or in `tables/_internal.yaml`;
- a verb: in one feature's `contributes.verbs`.

Anything not in the code is `status: proposed` (or `today: none` for a field), so what exists and what is suggested never mix.

## What is left out on purpose

The arithmetic of rules, calibration numbers, the rows of tables, and prompt text. Those are implementation.
