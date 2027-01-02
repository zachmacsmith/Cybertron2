"""The trials: six mechanics, in the two-house village of Eelmouth (the Brooks: Oliver, Katherine, Petronel; the Marshes: Peter, Nichola, Nigel)."""
from __future__ import annotations

from checks.trials import Trial


def _sets(j, primitive, **want):
    return [c for c in j.changes if c.primitive == primitive and all(c.a.get(k) == v for k, v in want.items())]


def _stock(s, building, **goods):
    s["buildings"][building].setdefault("stock", {}).update({k.replace("_", " "): v for k, v in goods.items()})


def _forget(s, who, *crafts):
    for c in crafts:
        s["agents"][who]["knows"].pop(c, None)


def _slept(j, who):
    return (j.night(0).get("slept") or {}).get(who)


def _both_tried(j):
    tried = {(t["by"], t["with"]) for t in j.today(0).get("try") or []}
    return {("Peter", "Nichola"), ("Nichola", "Peter")} <= tried and _slept(j, "Peter") == _slept(j, "Nichola")


def _caught_together(j):
    return any({"Peter", "Nichola"} <= set(p.get("who") or p.get("members") or []) for p in (j.today(0).get("parties") or []))


def _learnt(j):
    return any(c.a["person"] == "Petronel" and c.a["tech"] == "smoke fish" and c.a["level"] in ("capable", "known")
               for c in _sets(j, "learn"))


def _as_it_is(s):
    """The village already gives the reason: a baby wants care, fresh fish spoils."""


TRIALS = [
    Trial("lesson", "a craft is taught, by two people who each set aside the time",
          {"Katherine": [{"do": "teach", "to": "Petronel", "what": "smoke fish"}], "Petronel": [{"do": "learn", "from": "Katherine", "what": "smoke fish"}]},
          {"Katherine": "You want Petronel to be able to smoke fish herself by tonight.", "Petronel": "You want to be able to smoke fish yourself by tonight, as Katherine can."},
          setup=lambda s: _forget(s, "Petronel", "smoke fish"), done=_learnt),
    Trial("trade", "one house's goods for another's, by an offer and its taking",
          {"Oliver": [], "Peter": []},
          {"Oliver": "You want 2 wicker traps of Peter's for your salt, and settled today.", "Peter": "You want salt from Oliver for 2 of your wicker traps, and settled today."},
          done=lambda j: bool(_sets(j, "agree")),
          offers={"Oliver": [{"to": "Peter", "give": "2 salt", "get": "2 wicker trap"}]}),
    Trial("child", "a couple try for a child, on the same day and under one roof",
          {"Peter": [{"do": "try", "with": "Nichola", "units": 2}], "Nichola": [{"do": "try", "with": "Peter", "units": 2}]},
          {"Peter": "You and Nichola want another child, and mean to begin today.", "Nichola": "You and Peter want another child, and mean to begin today."}, done=_both_tried),
    Trial("care", "a baby is cared for",
          {"Katherine": [{"do": "care", "at": "Basilia"}]},
          {"Katherine": "You want Basilia safe and well tonight."}, need=_as_it_is,
          done=lambda j: any(c.primitive == "set" and c.a["ref"] == ["person", "Basilia"] and c.a["field"] == "cared"
                             and (c.a["value"] or {}).get("units", 0) >= 1 for c in j.changes)),
    Trial("smoking", "fresh fish is hung in the smokehouse before it spoils",
          {"Nichola": [{"do": "smoke fish", "at": "the Marsh Smokehouse"}]},
          {"Nichola": "You want the 20 fish in Marsh House to keep until winter, and by smoking."},
          need=_as_it_is, setup=lambda s: _stock(s, "marsh_house", fish=20), done=lambda j: any(c.a["item"] == "smoking fish" for c in _sets(j, "create"))),
    Trial("guest", "someone sleeps in another household's house, let in by its head",
          {"Nigel": [{"do": "sleep", "at": "Brook House"}], "Oliver": [{"do": "host", "person": "Nigel", "at": "Brook House"}]},
          {"Nigel": "You want to sleep at Brook House tonight, near Petronel.", "Oliver": "You want Nigel under your roof at Brook House tonight, as your guest."},
          done=lambda j: _slept(j, "Nigel") == "Brook House"),
]
