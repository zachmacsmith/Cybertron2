"""A person's life where one is, asked with the place view (DA-25 item 2a): the place view (engine/here.py) names no feature, so the
code that needs a person's life asks life, giving it the view; life reads the world through the view.

Loaded on first use through life's interface. Takes the place view and a person's name, never a record (DA-25 R1)."""
from __future__ import annotations

from cybertron2.engine.features.life import life as L


def status(here, who=None) -> dict:
    """A person's life, as the verbs, the prompt and the view ask it (one query, DA-25 R2): whether children come in this world
    (`children`), the cost dial (`dial`), whether one gave birth lately and cannot conceive yet (`gap`), whether a pregnancy shows
    (`with_child`), the days until a child is grown, else None (`grows`), and one's age and what lies ahead (`age_line`)."""
    w, who = here._w, who or here.name
    return {"children": L.on(w), "dial": L.dial(w), "gap": L.in_gap(w, who), "with_child": L.showing(w, who),
            "grows": L.grows_in(w, who), "age_line": L.age_line(w, who)}


def load_here(here) -> float:
    """The weight one carries (goods and a carried infant)."""
    return L.load(here._w, here.name)


def units_here(here) -> int:
    """One's work units today."""
    return L.units(here._w, here.name)
