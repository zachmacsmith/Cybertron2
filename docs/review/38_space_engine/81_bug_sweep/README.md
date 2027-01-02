# Bug sweep of the latest Wealdmarch runs (W4-4)

Cheaper models (Sonnet 5.5) read the journals of Wealdmarch 10 to 14 (64 people, 100 days, engine v0.2.2) for bugs, weird
behaviour, a confusing interface and physical nonsense (Zach, 27 Dec). What they find is checked against the code before it goes
into the register, `docs/cybertron2/bugs.md`.

- `digest.py`: turns a published run into the readers' files (refusals grouped by reason, replies that sound puzzled, every
  person-day's results and reply).
- `BRIEF.md`: what every reader is told.
- Five readers, one angle each: refusals across the runs; confusion in the Opus-headed runs (10, 12); confusion in the
  Sonnet-headed runs (11, 13); how Haiku players use the interface (14 and the members elsewhere); physical consistency checked by
  program. Their findings are added here when they finish.

## Results (27 Dec)

All five readers finished; their accounts are in `findings/`, the physics reader's checks in `findings/physics_checks/` (`goods.py`
is the goods ledger; the earlier, stopped reader's `ledger*.py` and `people.py` were wrong and are not kept). What held up against
the code is in the register, entries 6 to 23.

By cause (the register's 23 entries):

| Cause | Entries | Removed by the overhaul's structure? |
|---|---|---|
| One thing computed or told in two places, or a sign or report read apart from the state it describes | 1, 2, 7, 8, 9, 11, 12, 15, 22 (9) | Yes, if built as written: one owner per record, signs as rows over state, one act contract, the primitive owning its event |
| A local slip in one function (a branch, a missing field or check, a wrong moment) | 3, 6, 10, 13, 14, 17, 20, 21, 23 (9) | No; moved code keeps them. Act tours and conformance tests would catch some (14, 21) |
| What people are told: missing, wrong or ambiguous wording, or no mechanism to re-plan | 4, 5, 16, 18, 19 (5) | No; written to D4-126 and D4-127. The act contract's `{ok, code, text, data}` is where both fit |

Weighted by cost the split is even: the costliest are 6 (sleeping out by choosing home) and 3 (no warmth without gear), both
local, and 9 (no hunting parties), 7 (grown children) and 2 (the fire in rain), structural. The shares say as much about what the
readers looked for as about the engine.
