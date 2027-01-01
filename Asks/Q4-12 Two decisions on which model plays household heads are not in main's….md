---
id: Q4-12
kind: ask
state: open
updated: "2027-01-01"
---

# Two decisions on which model plays household heads are not in main's… (Q4-12)

*open · bench*

## The question
main's life.seat_models (life.py:143) still has only [[D5-26 A world may set seat_models {head, rest}|D5-26]]. It reads the setting as one block, so a world with a list of blocks, one a people ([[D5-31 seat_models may be a list of blocks {head, rest, households}|D5-31]]), should stop there, and "households" in a block ([[D5-30 A world's seat_models may name households|D5-30]]) is passed over. Both are on claude/fervent-carson-601q18 (7ead95650). Every two-people world played with its own head model for each people needs them. Read, not run. Found while looking into the memory lost on a change of model ([[B4-5 A person whose model changes loses the memory they wrote, most often…|B4-5]]).

**Default:** none: bench brings it over, or the overhaul does


## Linked
- parent: [[D5-31 seat_models may be a list of blocks {head, rest, households}|seat_models may be a list of blocks {head, rest, households} (D5-31)]]
