"""Gear's public interface (DA-24, rule A): every name code outside engine/features/gear/ may use. Nothing outside the folder
imports any other module of it.

- **rows** (rows/layers/gear.py, data only): `ITEMS`, `RECIPES`, `LIVES`, `SET_GEAR` (a set method's gear), `SET_MOST` (one setting lays at
  most), `plural` (data.py joins the rows into the engine's ITEMS and TECHNIQUES from the rows registry itself);
- **a piece and its lives** (gear.py): whether a good is pieced, the pieces a container holds and how
  many are sound (`held_pieces`, `sound_held`, by the container's id), the making craft of a good;
- **the primitives** (world.py's PRIMITIVES): `p_lay`, `p_unlay`, `p_rot`, `p_mend`; the goods' owner's hooks that move pieces with
  goods and wear one are gear's package's (package.py, the `goods` hooks), not names of this interface;
- **set gear**: whether a set thing is placed gear (`placed`) and its record before laying (`nothing_laid`), what it has laid and
  its pieces, how many still fish, how many are broken (`broken_laid`; in hand, `broken`), a night's wear, pieces torn away;
- **the night**: `rot_night`, once a night after the wild (night.py);
- **words**: `held_words`, `life_words`, `named`;
- **its act** (acts.py): `mend_gear`, mending the worn gear in one's hands (the make verb's `mend_gear` technique);
- **one's own gear where one is** (place.py): the gear line, its words, how many sound pieces one holds, with the place view;
- **its records** (state.py, a leaf): `check`, a world's pieces and laid gear against their declared fields, at load (run.py).

Only names engine code uses are here (DA-25 R5); a test that needs another imports gear's module. gear.py is a leaf at import (it reads the engine's data inside its functions), so this module is imported at the top of every
importer. The act reads acting and knowledge, which import the engine: it is loaded the first time its
name is read. `LAZY` maps each such name to "module" (the same name there), a literal table the import measure reads as this
module's imports.
"""
from __future__ import annotations

from cybertron2.engine.rows.layers.gear import (  # noqa: F401  gear's rows (the rows registry's, rows/layers/gear.py)
    ITEMS, LIVES, RECIPES, SET_GEAR, SET_MOST, plural,
)
from cybertron2.engine.features.gear.gear import (  # noqa: F401  pieces, their lives, the primitives, set gear, the night, words
    broken, broken_laid, count, craft_of, fishing, held_pieces, held_words, laid, life_words, named, nothing_laid, p_lay, p_mend, p_rot,
    p_unlay, pieced, placed, rot_night, sound_held, tear, worn_night,
)
from cybertron2.engine.features.gear.state import check  # noqa: F401  its records' fields checked (rule C)
from cybertron2.engine.features.gear.place import (  # noqa: F401  one's own gear, asked with the place view (DA-25 2a)
    gear_line, gear_words, sound_here,
)

LAZY = {"mend_gear": "acts"}


def __getattr__(name):
    """A name of gear loaded from its module on first use."""
    at = LAZY.get(name)
    if at is None:
        raise AttributeError(f"gear has no public {name!r} (engine/features/gear/api.py)")
    import importlib
    return getattr(importlib.import_module(f"{__package__}.{at}"), name)
