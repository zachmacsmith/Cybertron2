"""The livelihood bots' public interface (DA-25 item 2c): every name code outside engine/features/bots/ may use.

- a run's bots: `setting` (the world's policy with its knobs), `on`, `check` (a `--bots` name), `plan` (a person's day);
- for a package's policies (the `bot_policies` slot): `policy` (register one), `Day` (the day's view of a household), and the rules
  every livelihood shares that a policy calls: `store_moves`, `wood_units`, `gather_wood`, `fuel_way`.
"""
from __future__ import annotations

from cybertron2.engine.features.bots.livelihood import (  # noqa: F401  the interface
    Day, check, fuel_way, gather_wood, on, plan, policy, setting, store_moves, wood_units,
)
