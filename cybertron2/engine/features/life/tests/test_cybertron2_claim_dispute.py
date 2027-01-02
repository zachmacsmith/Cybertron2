"""The claim hole (D5-20, Q-232): a claim on a building or herd another holds is a dispute with no rights; a household that dies out
leaves what it held unheld, and the first claim after succeeds."""
from cybertron2.engine import day as DY
from cybertron2.engine import perceive as PC, verbs as V
from cybertron2.engine.features.life import life as LF
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.world import World, load_spec


def _world():
    w = World(load_spec("cybertron2/specs/valley_s5.yaml"))
    w.s["day"] = 0
    w.s["events"] = []
    w.s["today"] = DY.blank_today()
    DY.dawn(w)
    PC.dawn(w)
    return w


def _hale_house(w):
    return next(bid for bid, b in w.s["buildings"].items() if b.get("name") == "Hale House")


def _claimer(w, bid):
    """A grown person of another household, at the house's place."""
    node = w.s["buildings"][bid]["node"] if "node" in w.s["buildings"][bid] else w.place_of(("building", bid))
    holders = {c["claimant"] for c in w.claims_on(("building", bid))}
    return next(n for n in sorted(w.living()) if w.s["people"][n]["stage"] in ("adult", "youth")
                and w.household_of(n) not in holders and w.at(n) is not None and w.place_of(("person", n)) == node)


def test_a_claim_on_anothers_house_is_a_dispute_with_no_rights():
    w = _world()
    bid = _hale_house(w)
    who = _claimer(w, bid)
    res = V.do(Here(w, who), Mind(w, who), {"do": "claim", "thing": "Hale House"}).text
    assert "dispute" in res and "no right" in res, res
    assert not ({"access", "withdrawal", "management", "exclusion"} & w.rights(who, ("building", bid)))
    assert any(c["claimant"] == who and c["grounds"] == "disputed" and c["rights"] == [] for c in w.claims_on(("building", bid)))


def test_a_household_that_dies_out_leaves_its_house_to_be_claimed():
    w = _world()
    bid = _hale_house(w)
    who = _claimer(w, bid)
    hh = next(c["claimant"] for c in w.claims_on(("building", bid)) if c["claimant"] in w.s["institutions"])
    members = list(w.members(hh))
    for m in members:                                                         # the household dies out, one by one
        w.s["people"][m]["alive"] = False
        LF.on_death(w, m)
    assert not [c for c in w.claims_on(("building", bid)) if c["claimant"] == hh]
    res = V.do(Here(w, who), Mind(w, who), {"do": "claim", "thing": "Hale House"}).text
    assert "dispute" not in res, res
    assert "withdrawal" in w.rights(who, ("building", bid))
