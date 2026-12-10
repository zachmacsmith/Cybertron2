"""How the engine writes an amount (a tenth at most, or a small amount to its first figure), a count in words, a list and a
household's name: a leaf, so any module may write one (world.py re-exports them)."""
from __future__ import annotations

import math


def show(x) -> str:
    return f"{math.floor(float(x) * 10 + 1e-9) / 10:g}"


def show_fine(x) -> str:
    """As `show`, but an amount under a tenth is shown to its first figure (0.04), not as 0 (W-104)."""
    x = float(x)
    if x <= 1e-9 or x >= 0.1:
        return show(x)
    return f"{float(f'{x:.1g}'):g}"


def plural(surname) -> str:
    """A household's name from its surname: the Fenns, the Marshes (L-178, W-111: "the Marshs")."""
    s = str(surname)
    return s + ("es" if s.lower().endswith(("s", "x", "z", "ch", "sh")) else "s")


def and_list(xs, word="and") -> str:
    """'a', 'a and b', 'a, b and c' ('or' with word="or"); '' for none."""
    xs = [str(x) for x in xs]
    return "" if not xs else xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + f" {word} " + xs[-1]


NUM = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve")


def num_word(n, more="a dozen or more") -> str:
    """'no', 'one' ... 'twelve'; past twelve, `more` (a dozen or more, or the digits)."""
    return NUM[n] if 0 <= n < len(NUM) else more


def counted(n, word) -> str:
    """n of a kind in words: 'two houses', 'one person', 'five head of cattle'."""
    num = num_word(n, str(n))
    if word == "cattle":
        return f"{num} head of cattle"
    if word == "person":
        return f"{num} {'person' if n == 1 else 'people'}"
    return f"{num} {word}{'s' if n != 1 and not word.endswith('s') else ''}"
