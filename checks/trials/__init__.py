"""Trials: one mechanic each, in a small village, at four levels, so that a failure is placed (proposals/mechanic_trials.md).

    script   the right acts, written out; nobody has to choose them.        fails: the mechanic
    told     a model is given the very acts to write.                       fails: the acts cannot be written, or the rest of the page talks them out of it
    wants    a model wants the outcome and is not told the act.             fails: the page does not show how it is done
    need     nothing is said; the situation alone gives the reason.         fails: no reason, or the model does not see it

Each level is the same world with one more thing taken away, so the first level that fails names the place to look. The verdict is read
from the journal (`done`), never from what anyone said they did."""
from __future__ import annotations

import collections
import copy
import functools
from pathlib import Path

LEVELS = ("script", "told", "wants", "need")
BASE = Path(__file__).resolve().parents[2] / "cybertron2/specs/nutrition/eelmouth_small.yaml"

# acts: {who: [the acts that do it]}. wants: {who: the line they hold}. setup(spec): what the world needs for it; need(spec): what
# a chain's own (chains.py): plan [(day, who, act)], the shortest way; way, the steps in words, for `told`; steps(journal), how far it got.
# gives the unprompted reason (none written: the trial has no fourth level yet, and is not run at it). done(journal): True when the thing happened.
Trial = collections.namedtuple("Trial", "name tests acts wants setup need done days offers way plan steps", defaults=(None, None, None, 1, None, None, None, None))


@functools.cache
def _base():
    import yaml
    return yaml.load(BASE.read_text(), Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))


def levels(t: Trial) -> tuple:
    """The levels a trial has: the fourth only where the situation has been given a reason, for no reason and not seeing it look alike."""
    return LEVELS if t.need else LEVELS[:3]


def told(acts, offers=None) -> str:
    import json
    if offers:
        return "Today do this, before anything else: put " + json.dumps(offers) + ' in "offers" this morning, just as written.'
    if not acts:
        return "Today do this, before anything else: when an offer is made to you this morning, accept it: put {\"do\": \"accept\", \"offer\": its id} first in your actions."
    return "Today do this, before anything else: put " + " then ".join(json.dumps(a) for a in acts) + " first in your actions, just as written."


def world(t: Trial, level: str) -> dict:
    s = copy.deepcopy(_base())
    s["name"], s["days"] = f"trial_{t.name}_{level}", t.days
    if t.setup:
        t.setup(s)
    if level == "script" and t.plan:
        s["days"] = max(d for d, _, _ in t.plan)
        s["script"] = [{"day": d, "who": who, "do": a} for d, who, a in t.plan]
    for who, acts in t.acts.items():                                      # one with no want is played, and told nothing: the other side of a bargain
        if level != "script" and who not in t.wants:
            continue
        kept = s["agents"][who].setdefault("kept", [])
        if level == "script":
            s.setdefault("script", []).extend({"day": 1, "who": who, "do": a} for a in acts)
        elif level == "told":
            kept.insert(0, {"text": f"{t.wants[who]} {t.way}" if t.way else told(acts, (t.offers or {}).get(who)), "source": "trial"})
        elif level == "wants":
            kept.insert(0, {"text": t.wants[who], "source": "trial"})
    if level == "need" and t.need:
        t.need(s)
    return s
