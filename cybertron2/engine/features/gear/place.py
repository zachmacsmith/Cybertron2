"""One's own gear where one is, asked with the place view (DA-25 item 2a): the place view (engine/here.py) names no feature, so the
code that needs one's gear in hand asks gear, giving it the view. Each takes the place view, never a record (DA-25 R1)."""
from __future__ import annotations

from cybertron2.engine.features.gear import gear as G


def gear_words(here) -> list:
    """One's own gear in hand and its state: ['6 wicker traps: 2 broken, wanting mending; the rest good for about 8 more nights set']."""
    return G.held_words(here._w, here.hands)


def gear_line(here) -> str:
    """'Of your gear: ...': one's own gear in hand and its state (u3 §3.5: shown, not sensed), one line for every turn's "You"."""
    worn = gear_words(here)
    return ("Of your gear: " + "; ".join(worn) + ".") if worn else ""


def sound_here(here, item) -> int:
    """Whole pieces of a good in one's hands fit to use (gear worn past use is not; u3 §3.2)."""
    return G.sound_held(here._w, here.hands, item)


def pieces_here(here, cid, item) -> list:
    """The pieces of a good in a container here (its lives)."""
    return G.held_pieces(here._w, cid, item)
