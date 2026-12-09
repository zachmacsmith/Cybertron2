"""Lines kept for good (D4-64; spec/information/memory.md "Kept for good", life/birth_and_death.md "Passing on", seeding/
populations.md "Customs"): places counted from coming of age and opening evenly over adult life; customs seeded as kept lines to
those alive at the start; keep and drop at the memory request; passing on with care, the most food winning."""
import copy
import json

from cybertron2.engine import day as DY

from cybertron2.engine import memory as MEM, night as N, run as RUN
from cybertron2.engine.features.life import life as LF
from cybertron2.engine import verbs as V
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.owners import body as BO

SPEC = load_spec("cybertron2/specs/valley_s5.yaml")


def world(**patch):
    s = copy.deepcopy(SPEC)
    s["children"] = {"on": True, "dial": "low"}
    s.update(patch)
    w = World(s)
    w.s["today"] = DY.blank_today()
    return w


def do(w, who, **a):
    return V.do(Here(w, who), Mind(w, who), a)


def adult(w):
    n = next(n for n, a in w.s["people"].items() if a["stage"] == "adult")
    w.s["people"][n].setdefault("born", None)
    if w.s["people"][n]["born"] is None:                                       # this world is undated: a grown woman of 20 days
        w.s["people"][n]["born"] = w.d - 20
    return n


def test_places_start_with_the_lines_held_and_one_more_then_open_evenly():
    w = world()
    n = adult(w)
    L = LF.lifespan(w)
    youth = sum(d for st, d in LF.spans(L) if st in LF.MINOR)
    w.s["people"][n]["born"] = w.d - youth                                     # comes of age today
    k = MEM.kept(w, n)
    k["lines"] = [{"text": "a", "source": "x", "day": 0, "fixed": False}, {"text": "b", "source": "x", "day": 0, "fixed": False}]
    MEM.come_of_age(w, n, day=w.d)
    most, span, d0 = 3 + round(L / 5), L - youth, w.d
    seen = []
    for d in range(0, span + 1):
        w.s["day"] = d0 + d
        seen.append(MEM.places(w, n))
    assert seen[0] == 3 and seen[-1] == most                                   # childhood lines + 1, up to the most at the end
    steps = [b - a for a, b in zip(seen, seen[1:])]
    assert all(s in (0, 1) for s in steps)                                     # one at a time, spread over the whole adult span
    firsts = [i for i, s in enumerate(steps) if s]
    assert firsts[0] < span // 3 and firsts[-1] > 2 * span // 3


def test_customs_are_kept_lines_of_those_alive_at_the_start_and_fixed_ones_cannot_be_dropped():
    w = world(customs=[{"text": "We share the first loaf.", "nodes": "all"}, {"text": "Never sell the ox.", "nodes": "all", "fixed": True}])
    n = adult(w)
    texts = MEM.kept_lines_text(w, n)
    assert "We share the first loaf." in texts and "Never sell the ox." in texts
    assert "We share the first loaf." not in " ".join(w.s["mind"][n]["seeded"])   # no longer among what one always remembers
    assert MEM.places(w, n) >= 3                                                 # a grown adult: places for its age
    out = MEM.kept_apply(w, n, {"drop": [1, 2]})
    assert out["forgot"] == ["We share the first loaf."] and MEM.kept_lines_text(w, n) == ["Never sell the ox."]
    baby = w.apply("born", w.place_of(("person", n)), mother=next(x for x, a in w.s["people"].items() if a.get("sex") == "f" and a["stage"] == "adult"))
    assert MEM.kept_lines_text(w, baby) == []                                    # nobody born in a run is seeded a custom


def test_keep_fills_empty_places_refuses_past_them_and_the_request_says_when_a_place_opened():
    w = world()
    n = adult(w)
    MEM.come_of_age(w, n, day=w.d)
    out = MEM.kept_apply(w, n, {"keep": ["First.", "Second."]})
    assert out["kept"] == ["First."] and out["refused"] == ["Second."]           # one place at first
    ask = MEM.kept_request(w, n)
    assert "## Your long-term memories (1 of 1 place)" in ask and "found no empty place" in ask and '"drop"' in ask
    w.s["day"] += LF.lifespan(w)                                                 # later in life: more places
    ask = MEM.kept_request(w, n)
    assert "opened since last time" in ask and "(empty)" in ask
    out = MEM.kept_apply(w, n, {"drop": [1], "keep": ["Third."]})
    assert MEM.kept_lines_text(w, n) == ["Third."]                               # an emptied place filled at once
    w.spec.setdefault("memory", {})["kept"] = {"refill": "next", "schedule": "none"}
    MEM.kept(w, n)["start"] = 1
    out = MEM.kept_apply(w, n, {"drop": [1], "keep": ["Fourth."]})
    assert out["refused"] == ["Fourth."] and MEM.kept_lines_text(w, n) == []    # the per-run option: free only from next time


def test_the_most_food_feeds_the_child_and_every_carer_passes_on_a_line_while_it_has_room():
    w = world()
    kid = None
    for n, a in w.s["people"].items():
        if a["stage"] == "adult" and a.get("sex") == "f":
            kid = w.apply("born", w.place_of(("person", n)), mother=n)
            break
    BO.grew(w, w.place_of(("person", kid)), kid, "infant")
    here = w.at(kid)
    carers = [x for x in w.present(here) if w.s["people"][x]["stage"] == "adult"][:2]
    big, small = carers
    for x, q in ((big, 3.0), (small, 1.0)):
        w.s["containers"][w.hands(x)]["goods"]["bread"] = q
    assert "you passed on" in do(w, small, do="work", what="care", at=kid, item="bread", qty=1, **{"pass": "Small says this."})
    assert "you mean to give" in do(w, big, do="work", what="care", at=kid, item="bread", qty=3, **{"pass": "Big says this."})
    rec = N.night(w)
    from cybertron2.engine.data import ITEMS
    assert abs(rec["care"]["fed"][kid] - 3.0 * ITEMS["bread"]["food"]) < 1e-9     # all of the largest care's food, and only it
    assert w.goods(w.hands(big)).get("bread", 0) < 1e-9
    assert MEM.kept(w, kid)["lines"][0]["text"] == "Big says this." and MEM.kept(w, kid)["lines"][0]["source"] == f"from {big}"
    assert MEM.kept(w, kid)["lines"][1]["text"] == "Small says this." and MEM.kept(w, kid)["lines"][1]["source"] == f"from {small}"
    lines = DY.night_lines(w, rec)                                              # every carer's pass is kept while there is room (D2-340)
    assert any("will keep what you passed on" in x for x in lines[big])
    assert any("will keep what you passed on: “Small says this.”" in x for x in lines[small])


def test_a_pass_beyond_the_childs_room_is_not_kept_and_its_giver_is_told():
    w = world()
    mom = next(n for n, a in w.s["people"].items() if a["stage"] == "adult" and a.get("sex") == "f")
    kid = w.apply("born", w.place_of(("person", mom)), mother=mom)
    BO.grew(w, w.place_of(("person", kid)), kid, "infant")
    for i in range(MEM.KEPT["childhood"] - 1):
        MEM.seed_line(w, kid, f"Old {i}.", f"from {mom}")
    other = next(x for x in w.present(w.at(kid)) if x not in (mom, kid) and w.s["people"][x]["stage"] == "adult")
    do(w, mom, do="work", what="care", at=kid, **{"pass": "Mother's line."})
    do(w, other, do="work", what="care", at=kid, **{"pass": "Other's line."})
    got = LF.care_gifts(w, w.s["today"])
    kept = {x["by"]: x for x in got["passed"]}
    assert sum(1 for x in kept.values() if x["kept"]) == 1 and sum(1 for x in kept.values() if x["why"] == "full") == 1
    assert len(MEM.kept(w, kid)["lines"]) == MEM.KEPT["childhood"]


def test_the_care_paragraph_says_what_a_pass_does_and_the_room_left():
    from cybertron2.engine import prompt as PR
    w = world()
    mom = next(n for n, a in w.s["people"].items() if a["stage"] == "adult" and a.get("sex") == "f")
    kid = w.apply("born", w.place_of(("person", mom)), mother=mom)
    MEM.seed_line(w, kid, "The ford floods in spring.", f"from {mom}")
    lines = PR._family_lines(Here(w, mom), Mind(w, mom))
    care = next(x for x in lines if x.startswith("While caring for a child"))
    assert "becomes theirs to keep for good, word for word, for life, as one of their kept lines" in care     # D2-340
    held = next(x for x in lines if x.startswith(f"{kid} holds to keep for good"))
    assert held.endswith(f"({kid} has room for {MEM.KEPT['childhood'] - 1} more).")


def test_childhood_lines_add_places_up_to_the_limit_and_coming_of_age_counts_from_them():
    w = world()
    mom = next(n for n, a in w.s["people"].items() if a["stage"] == "adult" and a.get("sex") == "f")
    kid = w.apply("born", w.place_of(("person", mom)), mother=mom)
    for i in range(6):
        w.s["today"] = DY.blank_today()
        BO.grew(w, w.place_of(("person", kid)), kid, "infant")
        do(w, mom, do="work", what="care", at=kid, **{"pass": f"Line {i}."})
        LF.care_gifts(w, w.s["today"])
    assert len(MEM.kept(w, kid)["lines"]) == MEM.KEPT["childhood"]               # four, then no more
    BO.grew(w, w.place_of(("person", kid)), kid, "youth")
    LF.come_of_age(w, kid)
    assert MEM.kept(w, kid)["start"] == MEM.KEPT["childhood"] + 1 and MEM.places(w, kid) == MEM.KEPT["childhood"] + 1


def test_in_a_run_the_memory_request_asks_and_the_opening_shows_what_is_kept(tmp_path, monkeypatch):
    from cybertron2.infra import llm
    calls = []

    def api(model, system, user, schema, thinking_budget, max_tokens):
        u = str(user)
        calls.append(u)
        if "## Your long-term memories (" in u:
            raw = json.dumps({"why": "", "actions": [], "memory": "The barley is late.", "keep": ["The river floods in spring."]})
        else:
            raw = json.dumps({"why": "steady", "actions": [{"do": "gather", "what": "forage"}]})
        return raw, json.loads(raw), "", {}
    monkeypatch.setattr(llm, "_api", api)
    spec = copy.deepcopy(SPEC)
    spec["memory"] = {"mode": "rewrite", "chunk": 2}
    p = tmp_path / "spec.json"
    p.write_text(json.dumps(spec))
    monkeypatch.setattr(RUN, "load_spec", lambda path: json.loads(open(path).read()))
    RUN.run(str(p), tmp_path / "run", backend="api", days=5)
    asks = [c for c in calls if "## Your long-term memories (" in c]
    assert asks and all(c.rstrip().endswith("Reply with JSON only.") for c in asks)
    st = json.loads((tmp_path / "run" / "state.json").read_text())
    held = [m for m in st["mind"].values() if any(x["text"] == "The river floods in spring." for x in (m.get("kept") or {}).get("lines", []))]
    assert held
    assert any("## Your long-term memories\n- The river floods in spring." in c for c in calls)
