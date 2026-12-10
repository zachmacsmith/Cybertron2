"""The livelihood bots' public interface (DA-25 item 2c): every name code outside engine/features/bots/ may use.

- a run's bots: `on`, `check` (a `--bots` name), `plan` (a person's day);
- for a package's policies (the `bot_policies` slot): `policy` (register one), and the rules
  every livelihood shares that a policy calls: `store_moves`, `wood_units`, `gather_wood`.
"""
from __future__ import annotations

from cybertron2.engine.features.bots.livelihood import (  # noqa: F401  the interface
    check, gather_wood, on, plan, policy, store_moves, wood_units,
)
