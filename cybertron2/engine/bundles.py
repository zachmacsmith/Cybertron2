"""A bundle of signs read by the noticing rule (D4-6, D4-53, D4-75; guides/senses.md): the machinery every feature's sign rows use.

A row is a dict: its `when` (a condition on a context), its words (`text`), its base chance `p`, its sense and reach, its knack
(`knows`, `lay`). Here: which rows are true of a context (`true_rows`), which one can read (`readable`), the texts one observer
notices (`roll`), a bundle emitted at a spot for the noticing rule (`spot_rows`), and the words rows share (`folk`, `age_words`,
`since`). A leaf: it names no feature (DA-25 item 2d); the contexts the rows read are the features' and signs.py's.
"""
from __future__ import annotations

from cybertron2.engine.amounts import num_word


def folk(n) -> str:
    return "one person" if n == 1 else f"{num_word(n)} people"


def age_words(age) -> str:
    """How old a trace or a thing looks to one who can read it."""
    return "fresh" if age <= 0 else ("a day old" if age == 1 else (f"{num_word(age)} days old" if age <= 10 else "a month or more old"))

def since(w, day, test) -> bool:
    """Whether `test(d)` holds for any day from `day` to today."""
    return any(test(d) for d in range(max(0, int(day)), w.d + 1))

def spot_rows(here, rows, x, about, node, parcel, add, concerns=(), only=None, who=None, name="spot", inside=(), **extra) -> None:
    """Emit a bundle read by the one noticing rule at a spot (D4-53, D4-75): each true row as a fact carrying its own
    conspicuousness (`own`, a number or a function of the context), its sense, its reach and whether it is sensed at night; the
    rule gives the chance. `who` maps a row's `who` to the only people who read it (else `only`): scope, not chance. `inside`: those
    always there (a house's sleepers)."""
    for i, row in true_rows(rows, x):
        p = row.get("p", 1.0)
        p = p(x) if callable(p) else p
        own = row.get("own", 1.0)
        own = own(x) if callable(own) else own
        opt = {k: row[k] for k in ("reach", "night") if row.get(k)}
        add(about, row["text"](x), p, row.get("tags", []), row.get("sense", "sight"), concerns=list(concerns), knack=row.get("knack"),
            spot={"node": node, "parcel": parcel, "own": float(own), "inside": list(inside)}, only=(who or {}).get(row.get("who"), only),
            gate=parcel if row.get("gate") else None, sign=f"{about[0]}#{name}{i}", **opt, **extra)

def readable(row, know) -> bool:
    """`knows`: only one who knows the technique reads the row; `lay`: only one who does not."""
    if row.get("knows") and row["knows"] not in know:
        return False
    if row.get("lay") and row["lay"] in know:
        return False
    return True


def true_rows(rows, x) -> list:
    out = []
    for i, row in enumerate(rows):
        try:
            ok = row["when"](x)
        except (KeyError, TypeError, ZeroDivisionError, AttributeError):
            ok = False
        if ok:
            out.append((i, row))
    return out

def roll(rows, x, rng, mult=1.0, know=(), near=False, at_node=True, least=False, rule=None) -> list:
    """The texts of a bundle one observer notices: each true row it can read, at its p times the noticing rule's chance, rolled on
    its own. `rule(row)`, if given, is that chance for each row (D4-75: by its own sense and own); else `mult` for every row. "near"
    rows (a close look) only with `near` (a find already made). With `least`, the likeliest true row if none came up (an event
    already detected)."""
    got, best = [], None
    for i, row in true_rows(rows, x):
        if not readable(row, know):
            continue
        reach = row.get("reach", "rule")
        p = row.get("p", 1.0)
        p = p(x) if callable(p) else p
        if reach == "near":
            p = p if near else 0.0
        elif reach == "count":                                                 # counted only by one attending to it (perceive)
            p = 0.0
        elif rule is not None:
            p = p * rule(row)
        else:
            p = p * mult
        if best is None or p > best[0]:
            best = (p, row)
        if p > 0 and rng.random() < min(1.0, p):
            got.append(row["text"](x))
    if least and not got and best is not None:
        got.append(best[1]["text"](x))
    return list(dict.fromkeys(got))
