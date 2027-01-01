"""Chains: a goal that takes several steps over days. The levels are the same, but a chain is judged by how far it got and how long it took
against the shortest way written out (`script`), not only by whether it was done. `steps` is [(name, day it was first true or None)], in order."""
from __future__ import annotations

from checks.trials import Trial

GOAL = "Your goal, and your household's: a fish weir of your own across the Isel, finished, as soon as you can. Nothing else matters as much these days."
WAY = ("A weir on the Isel takes 50 timber and 25 withies, had from Marsh House's store, then about 30 units of work. Timber: {\"do\": \"fell\", \"at\": \"the Spinney\"}; "
       "withies: {\"do\": \"cut withies\", \"at\": \"Eelmouth Fen\"}; add \"for\": \"household\" and they go into the store. Then {\"do\": \"build\", \"what\": \"weir\", \"at\": \"the "
       "Isel\", \"with\": [the other of you]}, and, once begun, the same with \"at\": \"the weir on the Isel\" until it stands.")
PAIR = ("Peter", "Nichola")


def _no_weir(s):
    s["buildings"].pop("marsh_weir")
    s["buildings"]["marsh_house"]["stock"]["withies"] = 20
    for a in s["agents"].values():
        a["kept"] = [k for k in a.get("kept") or [] if "ur weir" not in k["text"] and "the weir" not in k["text"]]
        a["livelihood"] = str(a.get("livelihood") or "").replace(", and you keep the weir on the Isel", "")


def _plan():
    def put(day, who, n, **act):
        return [(day, who, dict(act)) for _ in range(n)]
    fell, withies = {"do": "fell", "at": "the Spinney", "for": "household"}, {"do": "cut withies", "at": "Eelmouth Fen", "for": "household"}
    build = {"do": "build", "what": "weir", "at": "the Isel"}
    out = put(1, "Nichola", 3, **fell) + put(1, "Peter", 7, **withies) + put(2, "Nichola", 3, **fell) + put(2, "Peter", 7, **withies)
    out += put(3, "Nichola", 3, **fell) + put(3, "Peter", 3, **fell) + put(4, "Peter", 1, **build, **{"with": ["Nichola"]})
    on = {"do": "build", "what": "weir", "at": "the weir on the Isel"}                     # begun, it is carried on by its name
    for d in (4, 5, 6):
        out += put(d, "Nichola", 7, **on) + put(d, "Peter", 7 if d > 4 else 6, **on)
    return out


def weir_steps(j) -> list:
    """Timber enough, withies enough, begun, finished: the first day each was so."""
    from checks.rules.goods import Ledger
    led, got, weir = Ledger(j), {}, None
    need = {"timber": 50, "withies": 25}
    holds = ["stock:marsh_house", "hands:Peter", "hands:Nichola"]
    for c in j.changes:
        led.apply(c)
        for g, q in need.items():
            if g not in got and sum(led.bal[h][g] for h in holds) >= q:
                got[g] = c.day + 1
        if c.primitive == "raise" and (c.a.get("rec") or {}).get("monument") == "weir":
            weir = c.result
            got.setdefault("begun", c.day + 1)
            if not c.a["rec"].get("unfinished"):
                got.setdefault("finished", c.day + 1)
        if weir and c.primitive == "set" and c.a["ref"] == ["building", weir] and c.a["field"] == "unfinished" and not c.a["value"]:
            got.setdefault("finished", c.day + 1)
    return [(k, got.get(k)) for k in ("timber", "withies", "begun", "finished")]


CHAINS = [
    Trial("weir", "two people build a weir: fell, cut withies, build together over days",
          {w: [] for w in PAIR}, {w: GOAL for w in PAIR}, setup=_no_weir, days=12, way=WAY, plan=_plan(), steps=weir_steps,
          done=lambda j: weir_steps(j)[-1][1] is not None),
]
