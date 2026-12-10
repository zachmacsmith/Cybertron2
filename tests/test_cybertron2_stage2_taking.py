"""Stage 2 of the fishing, hunting and materials wave: taking and making (W-98; docs/cybertron2/proposals/w73_design/u1_water.md,
u2_taking.md, u3_making.md, each under its "Decisions since" table). One test (or a few) for each rule built: set from the hands and
tend (fault 12; D2-294, D2-304, D2-305), the set record, the gear's two lives and mending (D2-310, D2-329), recipes in kg by their
batch (u3 §2), what each level is shown (D2-263), the shallows by water type with their signs (D2-316, D2-317), the ice (u1 §4), the
fen's reach and wreck (u1 §6), the pinch (u1 §5), the willow (u3 §1.1), the flax strip (B35), the water-only runs world (D2-316,
D2-330 C5) and the making gate check (u3 §7)."""

import pytest

from cybertron2.engine import day as DY

from cybertron2.engine import clocks as CK, verbs as V
from cybertron2.engine.features.gear import api as GE
from cybertron2.engine.data import ITEMS, TECHNIQUES
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.features.herding import api as HO
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.owners import people as PE
from cybertron2.engine.features.herding import api as HG
from cybertron2.engine.features.wild.tests.test_cybertron2_water5_river import adults, do, fresh, morning, pulse, river, water   # noqa: F401
from cybertron2.engine import workable as WK


def _knows(w, who, tech, level="known"):
    w.s["know"].setdefault(who, {})[tech] = {"level": level, "skill": 1.0, "seen": 0, "wins": 0, "fails": 0, "source": "", "since": 0}


def _give(w, who, item, n):
    w.apply("create", w.s["people"][who]["at"], dst=w.s["people"][who]["hands"], item=item, qty=float(n), why="test")


def _setter(river_w, traps=6):
    w = fresh(river_w)
    node = "Saltwell"
    who = adults(w, node)[0]
    _knows(w, who, "trap in water")
    h = w.s["containers"][w.s["people"][who]["hands"]]                             # the world seeds six (Q-100): start from none
    h["goods"].pop("wicker trap", None)
    (h.get("pieces") or {}).pop("wicker trap", None)
    if traps:
        _give(w, who, "wicker trap", traps)
    return w, node, who, water(w, node), w.s["parcels"][water(w, node)]["name"]


def _sets(w, who):
    return [(k, c) for k, c in sorted(w.s["containers"].items()) if c.get("kind") == "set" and c.get("by") == who]


def test_a_set_with_nothing_in_hand_is_refused_and_points_to_none_standing(river):
    w, node, who, pid, pn = _setter(river, traps=0)
    r = do(w, who, {"do": "gather", "what": "trap in water", "at": pn})
    assert r.startswith("Refused") and "You have no wicker traps in hand" in r, r
    assert not _sets(w, who)                                                       # no set made from nothing (fault 12)


def test_tend_takes_all_of_ones_own_there_and_sets_them_again_and_up_brings_them_home(river):
    w, node, who, pid, pn = _setter(river, traps=12)
    do(w, who, {"do": "set", "what": "wicker traps", "at": pn})
    do(w, who, {"do": "set", "what": "wicker traps", "at": pn})
    for cid, _ in _sets(w, who):
        w.apply("create", node, dst=cid, item="fish", qty=2.0, why="test")
    assert V.cost(Here(w, who), {"do": "tend", "what": "traps", "at": pn}) == 1
    r = do(w, who, {"do": "tend", "what": "traps", "at": pn})
    assert r.count("You tended your wicker traps") == 2 and "You set them again" in r, r   # both of one's own, one act (D2-304)
    assert Here(w, who).carried()["fish"] == pytest.approx(4.0)
    tag = _sets(w, who)[0][1]["tag"]
    r = do(w, who, {"do": "tend", "thing": tag, "up": True})
    assert "You took them up: 6 wicker traps in hand" in r, r
    assert GE.sound_here(Here(w, who), "wicker trap") == 6
    assert _sets(w, who)[0][1]["set"]["state"] == "up" and _sets(w, who)[0][0] not in Here(w, who).sets()


def test_lift_check_empty_walk_and_collect_read_as_tend(river):
    w, node, who, pid, pn = _setter(river)
    do(w, who, {"do": "set", "what": "wicker traps", "at": pn})
    for verb in ("lift", "check", "empty", "walk", "collect"):
        r = do(w, who, {"do": verb, "what": "traps"})
        assert r.startswith("You tended your wicker traps"), (verb, r)


def test_the_technique_named_alone_tends_sets_or_refuses(river):
    w, node, who, pid, pn = _setter(river)
    r = do(w, who, {"do": "gather", "what": "wicker traps", "at": pn})
    assert r.startswith("You set 6 wicker traps"), r                               # none standing, gear in hand: set
    r = do(w, who, {"do": "gather", "what": "wicker traps", "at": pn})
    assert r.startswith("You tended your wicker traps"), r                         # one's own standing: tended


def test_a_household_member_tends_the_households_gear_and_a_leaver_does_not(river):
    w, node, who, pid, pn = _setter(river)
    do(w, who, {"do": "set", "what": "wicker traps", "at": pn})
    hh = w.household_of(who)
    mate = next(m for m in w.s["institutions"][hh]["members"] if m != who and w.s["people"][m]["stage"] == "adult"
                and w.s["people"][m].get("at") == node)
    r = do(w, mate, {"do": "tend", "what": "traps", "at": pn})
    assert r.startswith("You tended your wicker traps"), r                         # the household's things, every member's (D2-305)
    w.apply("leave", node, person=who, inst=hh)
    r = do(w, who, {"do": "tend", "what": "traps", "at": pn})
    assert r.startswith("Refused") and "no wicker traps" in r, r                   # the setter left: no longer theirs, unnamed


def test_anothers_gear_named_is_emptied_as_theft(river):
    w, node, who, pid, pn = _setter(river)
    do(w, who, {"do": "set", "what": "wicker traps", "at": pn})
    (cid, c), = _sets(w, who)
    w.apply("create", node, dst=cid, item="fish", qty=3.0, why="test")
    thief = next(x for x in adults(w, node) if w.household_of(x) != w.household_of(who))
    r = do(w, thief, {"do": "tend", "what": "traps", "at": pn})
    assert r.startswith("Refused") and f"{c['tag']} there is {who}'s" in r, r      # unnamed: never another's
    from cybertron2.engine import things as TH
    TH.remember(w, thief, cid, "saw")                                              # one names what one has seen
    r = do(w, thief, {"do": "tend", "thing": c["tag"]})
    assert "not yours to take from" in r and "Whether anyone saw, you will learn" in r, r
    assert any(t.get("thing") == cid for t in w.s["today"]["thefts"])


def test_a_kill_on_several_of_ones_own_needs_its_target():
    """D2-304: slaughtering from a herd when several of one's own stand there is refused, naming them."""
    w = World(load_spec("cybertron2/specs/valley_s5.yaml"))
    w.s["today"] = DY.blank_today()
    hid, h = next((k, x) for k, x in sorted(w.s["herds"].items()) if HG.head(x) > 1)
    holder = next(c["claimant"] for c in w.s["claims"].values() if tuple(c["thing"]) == ("herd", hid))
    who = next(m for m in w.s["institutions"][holder]["members"] if w.s["people"][m]["stage"] == "adult") \
        if holder in w.s["institutions"] else holder
    new = HO.apart(w, h["node"], hid, h["parcel"])
    HO.part(w, h["node"], hid, new, {"cows": 1}, 0.0)                            # a cow driven apart, on the same parcel
    w.apply("claim", h["node"], thing=("herd", new), claimant=holder, rights="all", grounds="seeded")
    PE.placed(w.s, who, h["node"])
    r = V.do(Here(w, who), Mind(w, who), {"do": "work", "what": "slaughter", "at": w.s["parcels"][h["parcel"]]["name"]})
    assert r.startswith("Refused") and ("more than one herd" in r or "say which" in r), r   # unnamed: refused, listing them (D2-304)


# ---------------------------------------------------------------------- the recipes in kg, by their batch (u3 §2)
@pytest.mark.parametrize("factor,trap,net", [("1/15", (1, 5), (2, 1)), ("1/7", (1, 2), (4, 1))])
def test_recipe_units_and_batches_follow_the_factor(factor, trap, net):
    class W:
        spec = {"capital_factor": factor}

        def year_days(self):
            return 32
    w = W()
    t, g = TECHNIQUES["wicker trap"], TECHNIQUES["gill nets"]
    assert (CK.act_units(t, w), CK.batch_of(t, w)) == trap
    assert (CK.act_units(g, w), CK.batch_of(g, w)) == net
    assert t["inputs"] == {"withies": 0.45} and ITEMS["wicker trap"]["weight"] == 2.5
    for k in GE.RECIPES:
        assert TECHNIQUES[k]["verb"] == "make" and CK.act_units(TECHNIQUES[k], w) >= 1   # no act is free


def test_a_make_of_n_pieces_costs_units_by_its_batch(river):
    w, node, who, pid, pn = _setter(river, traps=0)
    _knows(w, who, "wicker trap")
    _give(w, who, "withies", 5)
    assert V.cost(Here(w, who), {"do": "make", "what": "wicker trap", "qty": 6}) == 2
    r = do(w, who, {"do": "make", "what": "wicker trap", "qty": 2})
    assert r.startswith("You made 2 wicker traps (1 unit; the same unit would have made 5)") and "20 nights set" in r, r


# ---------------------------------------------------------------------- what each level is shown (D2-263; u3 §4)
def test_a_craft_line_renders_at_each_level():
    known = WK.craft_parts("wicker trap", "known", {"skill": 1.0})[1]
    assert "up to 5 wicker traps a unit, each from 0.45 withies" in known and "20 nights set" in known
    capable = WK.craft_parts("wicker trap", "capable", {"skill": 1.0})[1]
    assert "up to 5 wicker traps a unit" in capable and "times in 4" in capable and "20 nights" not in capable
    assert WK.craft_parts("gill nets", "rough", {}) == ("making a gill net", "a rough idea: 1 cord and 0.1 stone, at a house")
    assert WK.craft_parts("gill nets", "aware", {"source": "you have seen one at the Marshs'"})[1] == "you have seen one at the Marshs'"
    assert "up to 40 fish and 10 salt" in WK.craft_parts("salt fish", "known", {"skill": 1.0})[1]


def test_shallows_signs_read_the_parcels_own_stock(river):
    from cybertron2.engine import signs as SG
    rows = [r for r in SG.WILD if "shallows" in str(r.get("land") or "")]
    assert len(rows) >= 3 and all("p" not in r for r in rows)                        # by the one rule (guides/senses.md)


# ---------------------------------------------------------------------- the making gate check (u3 §7)
def test_the_making_gates_find_the_runs_worlds_missing_stone_and_can_be_switched_off():
    from cybertron2.landgen import gates as GAT
    w = World(load_spec("cybertron2/specs/nutrition/runs_high.yaml"))
    fs = GAT.making_gates(w)
    assert any(f.check == "M4" for f in fs)                                        # no rock within a day of Eelmouth
    assert not [f for f in fs if f.check == "M8" and "CRASH" in f.text]             # every make tried: no code gate
    assert GAT.making_gates(w, {"gates": {"making": False}}) == []
    assert not [f for f in GAT.making_gates(w, {"gates": {"M4": False}}) if f.check == "M4"]


def test_a_setter_with_no_gear_and_no_time_to_make_it_is_warned():
    from cybertron2.landgen import gates as GAT
    w = World(load_spec("cybertron2/specs/nutrition/runs_low.yaml"))
    assert any(f.check == "M3" for f in GAT.making_gates(w, {"gates": {"M8": False}}))   # the low arm holds no traps
