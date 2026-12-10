# The target organisation: conventions

Read `DESIGN.md` first: principles P1 to P13, the layer table, the target types and features, rulings R1 to R24. Everything
in this folder follows it. Checked by `check_target.py`.

A target file says what should be, not what is. It carries no `today:` pointers; where a thing comes from is said once, in
`moves/`.

## types/<type>.yaml

```yaml
type: parcel
realm: world                    # world | society | mind | run
families: [place]
what: "one sentence"
links:
  - {name: next_to, to: parcel, what: "..."}        # structure; kernel-owned; read as parcel.next_to
fields:                         # only structure and fact fields, and state that belongs to the type's own floor owner
  cover:     {level: structure, type: kind, what: "..."}
  fertility: {level: fact, type: number, unit: "0 to 2", writers: [farming.till, farming.crop_draws, herding.dung, "form:set_back"], default: 1, what: "..."}
kinds:
  field: {what: "...", registered_by: farming, adds: "farming's crop record"}
gaps: ["what is missing as a mechanic, named not designed"]
open: ["questions left for Zach"]
```

State and bookkeeping that one feature authors do not go in a type file. They go in that feature's record on the type.
Another area's type is never edited: ask for a fact or a link in `requests/<your area>.yaml`:

```yaml
fields: [{type: parcel, field: crop_height, level: fact, unit: m, writers: [farming.grow, farming.reap], default: 0, why: "the sight web reads it; senses may not read farming's state"}]
links:  [{type: herd, name: housed_at, to: building, why: "R13"}]
```

## features/<feature>.yaml

```yaml
feature: farming
role: feature                   # kernel | floor | feature | caller | harness  (DESIGN.md section 2)
realm: world                    # for role feature: world | society | mind
what: "one sentence"
size: {lines: 2100, note: "rough size after the move, from the parts listed in moves/"}
records:                        # typed records this feature attaches to a thing, or to another feature's row type
  crop: {on: parcel, when: "kind is field", fields: {kind: {level: state, type: crop, what: "..."}, accrual: {level: bookkeeping, ...}}}
  stalls: {on: row, of: "tables/buildables", fields: {head: {level: state, ...}}}
scratch_day:   {turned: {what: "plots turned today, for the night to settle"}}     # cleared at dawn; bookkeeping
scratch_night: {reaped: {what: "..."}}
operations:
  reap: {on: parcel, changes: [crop.left, parcel.fertility], what: "..."}          # own state, or a fact that lists it as writer
queries:
  yield_now: {of: parcel, gives: "...", askers: [acts, prompt]}
reads: [parcel.cover, parcel.wet, stock.amount, herding.head]      # fields, links and other features' queries, by name
requires:
  - {of: land, need: "...", why: "..."}                             # `of` is a feature or a type
announces: [{event: reaped, on: parcel, carries: "who, what, how much"}]
reacts_to: [{event: died, of: life, does: "..."}]
uses_forms: [{form: reduce, on: stock, why: "..."}]                 # effects on what it does not own (P12)
answers_forms: [{form: damage, on: fixture, how: "..."}]
contributes:
  verbs: [sow]                  # verbs it owns outright
  faces: [{verb: guard, on: "parcel of kind field", what: "..."}]   # faces of acts' generic verbs
  rows: {yield_crafts: 11, recipes: 0, items: 9, buildables: 3, signs: 40, lore: 25, frame_lines: 1, morning: 2, marks: 2, stock_kinds: 0, params: 30}
  steps: [{when: night, name: fields, what: "...", after: [weather.night, herding.graze]}]
  seed:  [{name: fields, what: "...", after: [land.parcels, claims.seed]}]
gaps: ["..."]
open: ["..."]
```

## tables/<table>.yaml

A target row type: `table`, `owner` (the feature that owns the row type and its registry), `what`, `row` (columns),
`attached` (records other features attach to a row), `contributors` (list of features), `replaces` (the row types of the map
it replaces, by name), `order` (how the assembled order is declared).

## moves/<area>.yaml

Every item in `work/<area>.yaml` gets exactly one entry.

```yaml
fields:                       # "record.field" as in inventory.json
  parcels.res:   {to: [stock.amount, land.stock_rate.capacity], how: split, note: "..."}
  parcels.fence: {to: fixture, how: becomes_thing, note: "R4"}
  people.aim:    {to: retire, note: "nothing reads it"}
day_keys:   {turned: {to: "scratch:farming"}}
top_level:  {farming: {to: farming, note: "its records on parcels"}}
modules:                      # a module may go to several features; give each part and its rough lines
  cybertron2/engine/night.py: [{to: body, part: "the meal's effect", lines: 60}, {to: households, part: "the meal's allocation", lines: 35}]
tables:     {"cybertron2/engine/data.py:ITEMS": {to: "table:items", note: "..."}}
verbs:      {take: {to: acts, note: "generic; faces from goods, life, fishing, game"}}
```

`to` is a target field (`type.field`, `record.field`), a link (`type.link`), a feature, a type, `table:<name>`, or one of:
`retire`, `derived` (now a query), `link:<name>`, `mark:<kind>`, `claim:<grounds>`, `scratch:<feature>`, `event:<name>`,
`cast`, `stock:<kind>`, `param:<feature>`, `row:<table>`, `gap`.

## issues/<area>.yaml

Every issue in `work/<area>.yaml` gets exactly one entry, keyed by its id.

```yaml
issues:
  "type:parcel#1": {status: resolved, by: R2, how: "each stock is a thing registered by its owner; see types/stock.yaml"}
  "type:body#1":   {status: gap, where: body, how: "healing would be body's nightly step; not designed"}
  "type:road#1":   {status: for_zach, how: "whether a road is built and mended is a mechanic to decide"}
```

`resolved`: the target organisation answers it (name the ruling or file). `gap`: a missing mechanic; say where it would
live. `for_zach`: a choice only Zach can make. `left_open`: not answered, with why.
