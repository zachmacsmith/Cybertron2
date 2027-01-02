"""What is plain to see, and so is told to a person without being noticed by chance or kept in their mind first (DG-1, DG-2): the one list
of it. The messages a person reads (prompt, view, core, evening, iface) may take a fact straight from the world only through a name listed
here, each under its reason. Everything else reaches a person through the mind (minds.takes_in) or their body (body.feels).

tests/test_arch_mind.py refuses a name not listed, and one listed that nothing uses. The list may be added to only with a reason that
would hold for a person standing there: that it is awkward to do otherwise is not one. All of it holds only where one is; away from
home one has the last look (minds.home_seen)."""
from __future__ import annotations

LOOKS = {
    "one's own home while in it (DG-2): its store, fire, door, beds, what hangs or lies there": (
        "here.homes_here", "here.stock", "here.house_things", "here.takeable", "here.things", "BL.fitted", "BL.lit", "BL.heat", "BL.space",
        "BL.level_word", "BL.bedless", "PROC.house_lines", "w.homes"),
    "one's household: who heads it, its rules and what they did, its young and what they keep (D4-64), its meal": (
        "here.head", "here.household", "here.household_rules", "here.rules_block", "here.book_lines", "here.book_waiting_lines",
        "here.book_empty_lines", "here.kept_of", "here.shows", "here.meal_lines", "BK.rules_block", "BK.household_rules", "BK.own_rules",
        "BK.day_lines", "w.household_of", "w.head"),
    "who is here, and who they plainly are": (
        "here.people", "here.person", "here.person_stage", "here.body", "here.name", "here.node", "here.node_name", "w.at", "w.living"),
    "the lie of the place by day: its ground, buildings, roads, beasts, and whose they are held to be": (
        "here.parcels", "here.buildings", "here.roads", "here.overview", "here.claims", "here.households", "here.rights", "BL.ids",
        "BL.name_of", "BL.built", "BL.parcel_of", "BL.ground_words", "BL.building_line", "FM.names_of", "FM.ready", "HG.herds_on"),
    "the day, the season and the weather, to anyone awake": ("here.calendar", "here.day", "EV.cold_here", "EV.words_here", "w.d"),
    "oneself: one's body, age and family state, what one carries and can carry": (
        "here.can", "here.feels", "here.carried", "GE.gear_line", "HG.capacity_here", "LF.load_here", "LF.status"),
    "one's own dealings: offers made here, agreements, what one set and where": (
        "here.offers", "here.sets", "here.owns_set", "AG.lines", "AG.offer_text", "SH._containers"),
    "what one knows, read through the place one is at": (
        "here.known_things", "here.set_line", "here.landmarks_known", "here.mind"),
}

# Not facts of the world: a world's settings, and the engine at work while a message is written or an evening's reply is done.
NOT_FACTS = ("here.p", "here.packs", "here.setting", "w.s", "w.spec", "CLN.on", "CORE.system_prompt", "IF.lines", "SH.example", "SH.normalize",
             "V.cost", "V.do", "V.verb_here", "WHO.get", "BK.apply_rules", "PC._day")
WRITERS = ("prompt", "view", "core", "evening", "iface")                      # the modules that write what a person reads


def why(name) -> str | None:
    """The reason a name is listed, or None."""
    return next((reason for reason, names in LOOKS.items() if name in names), None)
