"""Birth and death (moved from data.py, build plan 1.4)."""

# ---------------------------------------------------------------------------------------------------------------- life (spec/life)
# Birth and death (life/birth_and_death.md: D2-138 to D2-152; calibrate where the spec says so). Stages by days since birth (D2-139):
# infant 2, child 4, youth 12, adult 50, then elder. A world sets `children: {on: true, dial: low | high}`; off, nobody conceives.
LIFE = {
    # the lifespan (days to old age) is a world setting (D2-153); every stage is a share of it, and the spans marked "scaled" below
    # are at the default and scale with lifespan / 32
    "lifespan": 32,
    "shares": [["infant", 1 / 16], ["child", 1 / 8], ["youth", 3 / 16], ["adult", 5 / 8]],          # then elder
    "conceive": {"base": 0.8, "k": 0.5},                    # 0.8 x (1 - e^(-0.5 x units)) a night (D2-146, D2-162)
    # D2-141, D2-162; days, late, signs scaled. late (the last day) and signs_from (the day after conception) follow from 2 days
    # (proposals/fertility.md Q5, to confirm)
    "pregnancy": {"days": 2, "food": 0.3, "late": 1, "late_units": 1, "road_loss": 0.05, "signs_from": 1},
    "birth": {"housed": {"mother": 0.02, "infant": 0.03}, "camp": {"mother": 0.04, "infant": 0.065}, "out": {"mother": 0.06, "infant": 0.10},
              "helped": 0.5},                                                   # a camp: partly housed, between (D4-97; calibrate)
    "gap": 1,                                                               # scaled (D2-162)
    "infant": {"eats": 0.5, "dies": {"cared": 0.02, "not": 0.08}, "hungry": 2.0, "cold": 2.0, "weight": 2,
               "shelter": {"house": 1.0, "camp": 1.5, "out": 2.0}},             # a baby's night by where it sleeps (D4-97; calibrate)
    "child": {"dies": 0.005, "unminded": 4.0},
    "youth": {"eats": 0.8},                                                 # D2-330 (questions C6): between child and adult
    "dial": {"low": {"infant_care": 1, "child_eats": 0.7, "child_works": 1.0, "child_minding": 0},
             "high": {"infant_care": 3, "child_eats": 1.0, "child_works": 0.5, "child_minding": 1}},   # D2-145, D2-151
    "old_age": {"adult": 0.001, "elder": 0.01, "doubling": 20},            # D2-149; the doubling scaled
    "succession_days": 2,                                                           # D2-143
    "children_work": ["forage", "herd", "hay", "firewood"],   # D2-148, D2-156: what a head may set children to (the watch, D2-21, is not built)
    "child_skill": 0.5,                                                             # a child's skill at that work, to start
}


MINOR = ("infant", "child")                                                      # the stages a household minds (D2-139)


def lifespan(w=None) -> int:
    """Days from birth to old age, a world setting (D2-153; default 32)."""
    return int((w.spec.get("lifespan") if w is not None else None) or LIFE["lifespan"])


def scaled(days, L) -> int:
    """A span given at the default lifespan, scaled to this one: whole days, at least 1 (D2-153)."""
    return max(1, round(float(days) * L / float(LIFE["lifespan"])))


def setting(w) -> dict:
    """Whether children come in this world, and the cost dial (`children`)."""
    c = w.spec.get("children")
    if isinstance(c, dict):
        return {"on": bool(c.get("on", True)), "dial": str(c.get("dial", "low"))}
    return {"on": bool(c), "dial": "low"}


def dial(w) -> dict:
    return LIFE["dial"].get(setting(w)["dial"], LIFE["dial"]["low"])
