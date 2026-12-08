"""Each craft's description by familiarity (D5-12, D5-14; guide docs/cybertron2/guides/crafts.md): the feature unit of the
written craft lines (D2-244). Its data is `craft_lines.json` beside this file (the set in docs/cybertron2/proposals/craft_lines/,
copied); its one switch is the world's `craft_lines: true`; off, the interface keeps each row's `does` (or label) and `hint`, so
old worlds replay. On, a craft's line shows the version for the person's level in place of the `does` and the hint; an aware craft
is named with its aware version. Built for the comparison runs (W-209); not yet decided for the prompt (Q-228)."""
from __future__ import annotations

import json
import os

_LINES = None
ORDER = {"aware": ("aware", "rough", "capable", "known"), "rough": ("rough", "capable", "known"),
         "capable": ("capable", "rough", "known"), "known": ("known",)}


def lines() -> dict:
    global _LINES
    if _LINES is None:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "craft_lines.json")) as f:
            _LINES = {k: v for k, v in json.load(f).items() if v.get("shown", True)}
    return _LINES


def on(here) -> bool:
    return bool(here is not None and here.setting("craft_lines"))


def version(tech, lvl):
    """The words for a craft at a level, or None (the row keeps its own): an empty version falls to the next one up."""
    v = lines().get(tech)
    if not v:
        return None
    for x in ORDER.get(lvl or "known", ("known",)):
        if str(v.get(x) or "").strip():
            return v[x].rstrip(".")
    return None
