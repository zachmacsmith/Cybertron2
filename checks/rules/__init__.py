"""Rules over a run's journal: each says what can never rightly happen, and returns where it did.

A rule is a function of a Journal giving Breaks, registered with what it rests on (a decision or a plain physical fact). Each has a
planted fault in tests/test_journal_rules.py that it must catch, and a clean case it must pass. A rule that cannot read a run says so
(NotRead), and is reported as not checked, never as passed."""
from __future__ import annotations

import collections
from dataclasses import dataclass

RULES = {}


class NotRead(Exception):
    """This run lacks what the rule reads."""


@dataclass
class Break:
    day: int                      # as people see it: the first day is 1
    who: str
    what: str                     # one sentence, with the evidence
    group: str = ""               # breaks that are the same fault, counted together


def rule(name, says, rests_on):
    def put(f):
        RULES[name] = (f, says, rests_on)
        return f
    return put


def run(j, only=None) -> dict:
    """{rule: [Break] or the reason it was not checked}"""
    out = {}
    for name, (f, _, _) in RULES.items():
        if only and name not in only:
            continue
        try:
            out[name] = list(f(j))
        except NotRead as e:
            out[name] = str(e)
        except (KeyError, FileNotFoundError, TypeError, AttributeError) as e:           # a shape this rule does not know
            out[name] = f"could not read this run: {type(e).__name__}: {e}"
    return out


def groups(breaks) -> list:
    n = collections.Counter(b.group for b in breaks)
    first = {}
    for b in breaks:
        first.setdefault(b.group, b)
    return [(k, c, first[k]) for k, c in n.most_common()]


from checks.rules import asked, goods, people, told  # noqa: E402,F401
