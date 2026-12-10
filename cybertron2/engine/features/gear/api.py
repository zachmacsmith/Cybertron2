"""Gear's public interface (DA-24, rule A): every name code outside engine/features/gear/ may use. Nothing outside the folder
imports any other module of it.

- **rows** (rows.py, data only): `ITEMS`, `RECIPES`, `LIVES`, `SET_GEAR` (a set method's gear), `SET_MOST` (one setting lays at
  most), `plural`; `item_rows`, `technique_rows`: the rows data.py joins into the engine's ITEMS and TECHNIQUES;
- **a piece and its lives** (gear.py): whether a good is pieced, a new piece's uses, an older tool's wear-map life, the pieces a
  container holds and how many are sound, the making craft of a good, a mending's materials;
- **the primitives** (world.py's PRIMITIVES): `p_lay`, `p_unlay`, `p_rot`, `p_mend`; and the goods' owner's hooks that move pieces
  with goods (`on_create`, `on_transfer`, `on_destroy`) and wear one (`wear`);
- **set gear**: what a set thing has laid and its pieces, how many still fish, a night's wear, pieces torn away;
- **the night**: `rot_night`, once a night after the wild (night.py);
- **words**: `held_words`, `life_words`, `named`.

Both modules are leaves at import (gear.py reads the engine's data inside its functions), so this module is imported at the top
of data.py and of every importer.
"""
from __future__ import annotations

from cybertron2.engine.features.gear.rows import (  # noqa: F401  gear's rows
    ITEMS, LIVES, RECIPES, SET_GEAR, SET_MOST, item_rows, plural, technique_rows,
)
from cybertron2.engine.features.gear.gear import (  # noqa: F401  pieces, their lives, the primitives, set gear, the night, words
    count, craft_of, fishing, full_uses, held_words, laid, laid_pieces, life_of, life_words, mend_cost, named, on_create, on_destroy,
    on_transfer, p_lay, p_mend, p_rot, p_unlay, pieced, pieces, rot_night, sound, sound_count, tear, wear, worn_night,
)
