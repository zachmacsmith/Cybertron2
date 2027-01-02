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


SALT_GOAL = ("Your goal, and your household's: 30 salt fish in Marsh House's store for the winter, within the week. You have no salt, and the eels are about to run. "
             "Nothing else matters as much these days.")
SALT_WAY = ("30 salt fish takes 30 fresh fish and 7.5 salt. The Brooks boil salt at the Salt House: have 8 of it from Oliver before the fish come, by an offer, e.g. {\"to\": \"Oliver\", "
            "\"give\": \"2 wicker trap\", \"get\": \"8 salt\"} in \"offers\". The fish: {\"do\": \"tend\", \"what\": \"weir\", \"at\": \"the Isel\"}, each morning. The same day, before they "
            "spoil: {\"do\": \"salt fish\", \"at\": \"Marsh House\"}.")


def _no_salt(s):
    """The night before the eels run, and no salt made yet in the village: the Marshes have the weir and the Brooks the pan."""
    s["calendar"].update(season="autumn", day=1)
    s["buildings"]["brook_salthouse"]["stock"]["salt"] = 0


def _salt_plan():
    boil = {"do": "boil salt", "at": "the Salt House"}
    tend, salt = {"do": "tend", "what": "weir", "at": "the Isel"}, {"do": "salt fish", "at": "Marsh House"}
    return [(1, "Oliver", dict(boil)), (1, "Oliver", dict(boil)), (3, "Peter", dict(tend)), (3, "Peter", dict(salt)), (4, "Peter", dict(tend)), (4, "Peter", dict(salt))]


def salt_steps(j) -> list:
    """Salt boiled, salt in the Marshes' hands, fish caught, salted enough: the first day each was so."""
    from checks.rules.goods import Ledger
    led, got = Ledger(j), {}
    marsh = ["stock:marsh_house", "hands:Peter", "hands:Nichola", "hands:Nigel", "stock:marsh_smokehouse"]
    for c in j.changes:
        led.apply(c)
        if c.primitive == "create" and c.a.get("item") == "salt":
            got.setdefault("salt boiled", c.day + 1)
        for name, good, q in (("salt had", "salt", 5), ("fish caught", "fish", 15), ("salted", "salt fish", 29.5)):
            if name not in got and sum(led.bal[h][good] for h in marsh) >= q:
                got[name] = c.day + 1
    return [(k, got.get(k)) for k in ("salt boiled", "salt had", "fish caught", "salted")]


CHAINS = [
    Trial("salt fish", "one house's fish and another's salt become food that keeps, before the fish spoils",
          {"Peter": [], "Nichola": [], "Oliver": []}, {"Peter": SALT_GOAL, "Nichola": SALT_GOAL}, setup=_no_salt, days=7, way=SALT_WAY, plan=_salt_plan(), steps=salt_steps,
          offers={"Oliver": [{"day": 2, "to": "Peter", "give": "8 salt", "get": "2 wicker trap"}]}, done=lambda j: salt_steps(j)[-1][1] is not None),
    Trial("weir", "two people build a weir: fell, cut withies, build together over days",
          {w: [] for w in PAIR}, {w: GOAL for w in PAIR}, setup=_no_weir, days=12, way=WAY, plan=_plan(), steps=weir_steps,
          done=lambda j: weir_steps(j)[-1][1] is not None),
]
