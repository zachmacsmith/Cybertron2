"""What a person's day came to, a line at a time (WF-2, DF-7; BG-1). Each line is a Result: what kind of line it is, whether it was done, why
not, and its facts, beside the words the person reads. Code reads the facts and never the words (tests/test_arch_results.py).

An act's Result is made in one place, verbs.do. A handler returns its words, or a Result where a reader needs more than words. A Result is
deliberately not a string, so that nothing can go on reading it as one; `text` is for showing.

A leaf: it imports nothing of the engine."""
from __future__ import annotations

from dataclasses import dataclass, field, replace

KINDS = {
    "act": "an act tried",
    "said": "words said aloud: where, words", "told": "words told to one person: to, words",
    "explained": "a craft explained: to, craft", "offered": "an offer made: offer (its id)",
    "noted": "a note kept or pinned", "let go": "a note let go",
    "rule": "a standing rule set, changed or dropped", "moved": "a field of the reply put among the acts, moved to its place",
    "rested": "units left over: units", "pushed on": "units past one's strength: units",
    "came": "something that came of the day: a lesson, a hunt together, a household joined, the road",
    "unread": "a reply that could not be used",
}
SPEECH = ("said", "told", "noted", "let go")                                  # words and notes, not deeds

# Why a thing was not done, by what the person could do about it.
CODES = {
    "unclear": "not said fully or sensibly", "unknown": "no such craft, good, beast or verb, or none this person knows of",
    "not_here": "the person, thing or place meant is not here", "not_allowed": "no right to it, or not one's role",
    "not_able": "the craft is not known well enough, or the body cannot", "short": "too little material, tool, food or goods",
    "no_room": "no space, store or hands for it", "not_now": "the season, hour, ripeness or state is wrong",
    "already": "it is done, or another work is under way", "no_units": "not enough units left", "too_heavy": "carrying too much to set off",
    "too_many": "past a limit", "unsorted": "a refusal nobody has given a code",
}


@dataclass(slots=True)
class Result:
    kind: str
    text: str                                                                 # as the person reads it
    ok: bool = True
    code: str = ""                                                            # why not (CODES); empty when done
    verb: str = ""
    units: float = 0
    facts: dict = field(default_factory=dict)

    def __post_init__(self):
        if self.kind not in KINDS or (self.code not in CODES if not self.ok else self.code):
            raise ValueError(f"results: no kind {self.kind!r} or code {self.code!r} (KINDS, CODES); a code says why not, and only then")

    @property
    def speech(self) -> bool:
        """Words or a note of one's own, not a deed."""
        return self.ok and self.kind in SPEECH

    def worded(self, text, **more) -> Result:
        """The same, in other words."""
        return replace(self, text=text, **more)

    def json(self) -> dict:
        """As it is kept in a checkpoint."""
        return {"kind": self.kind, "text": self.text, **self.outcome()}

    def outcome(self) -> dict:
        """Everything but its words, and nothing that is as usual."""
        out = {} if self.ok else {"ok": False, "code": self.code}
        return out | {k: v for k, v in (("verb", self.verb), ("units", self.units), ("facts", self.facts)) if v}


# ---------------------------------------------------------------------------------------------------------------------- made
def refused(verb, why, code="unsorted", kind="act", named=None) -> Result:
    """Not done, and why. `named`: how the act is named to the person, where that is more than its verb."""
    return Result(kind, f"Refused: {named or verb}: {why}", ok=False, code=code, verb=str(verb))


def not_done(verb, named, needs, left, today=True) -> Result:
    """An act past the units one has."""
    return Result("act", f"Not done: {named}: it takes {needs} units and you {'have' if today else 'had'} {left} left" + (" today" if today else ""),
                  ok=False, code="no_units", verb=str(verb))


def said(where, words) -> Result:
    return Result("said", f"You said ({where}): {words}", facts={"where": where, "words": words})


def told(to, words, last=False) -> Result:
    return Result("told", f"You told {to}: {words}" + (" (That was your last private message today.)" if last else ""), facts={"to": to, "words": words})


def came(text) -> Result:
    return Result("came", text)


# ---------------------------------------------------------------------------------------------------------------------- read
def deeds(results) -> list:
    """The words of what one did, tried or had come of the day, without one's own speech and notes."""
    return [x.text for x in results if not x.speech]


def count(results, kind) -> int:
    """How many of a kind were done."""
    return sum(1 for x in results if x.ok and x.kind == kind)


def load(x) -> Result:
    """One as a checkpoint keeps it; from a run made before results had facts, by its words. For analyses of finished runs only."""
    if isinstance(x, str):
        return _from_words(x)
    return Result(x["kind"], x["text"], x.get("ok", True), x.get("code", ""), x.get("verb", ""), x.get("units", 0), x.get("facts") or {})


def of_turn(turn) -> list:
    """The results of a row of turns.jsonl, whose words are in `results` and the rest in `outcomes`. For analyses of finished runs only."""
    words, rest = turn.get("results") or [], turn.get("outcomes")
    return [load(str(t)) for t in words] if rest is None else [load({**o, "text": t}) for t, o in zip(words, rest)]


def _from_words(text) -> Result:
    for start, kind in (("You told ", "told"), ("You said (", "said"), ("You noted", "noted"), ("You let go of the note", "let go")):
        if text.startswith(start):
            cut = {"told": ":", "said": "):"}.get(kind)
            who, _, words = text[len(start):].partition(cut) if cut else ("", "", "")
            return Result(kind, text, facts={{"told": "to", "said": "where"}[kind]: who, "words": words.strip()} if cut else {})
    if text.startswith(("Refused", "Not done", "CRASH")):
        return Result("act", text, ok=False, code="no_units" if text.startswith("Not done") else "unsorted")
    return Result("act", text)
