"""The craft-lines comparison (W-209): Fallowmere (the rebuilt world, as mono_m1_opus55) cut to two households, the Ashbys at
Fallowmere and the Colles at The Ford; Opus 5.5 and Haiku 5.5 mixed in each; every niche craft spread over the six adults and
youths at rotating levels (aware, rough, capable, known), so each knows every one at some level; 30 days. Two arms differing only
in `craft_lines` (D5-14's written lines on, or the engine's own).

    python3 docs/review/39_monoculture/make_craftcmp.py
"""
import copy
import os
import sys

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from cybertron2.engine.data import TECHNIQUES  # noqa: E402

SRC = os.path.join(ROOT, "cybertron2/specs/mono/mono_m1_opus55.yaml")
OUT = os.path.join(ROOT, "cybertron2/specs/mono")
DROP = "Reeve"
OPUS, HAIKU = "claude-opus-5-5", "claude-haiku-5-5"
MODELS = {"Robert": HAIKU, "Agnes": OPUS, "Walter": OPUS, "Geoffrey": OPUS, "Emma": HAIKU, "Roger": HAIKU}
LEVELS = ("aware", "rough", "capable", "known")
RANK = {x: i for i, x in enumerate(LEVELS)}
PLAN = "We think ahead and plan how to develop our society further to better support new people."
ARMS = [("old", False), ("new", True)] + ([("plan", True)] if "plan" in sys.argv[1:] else [])


def make():
    w = yaml.safe_load(open(SRC))
    gone = {n for n, a in w["agents"].items() if a.get("household") == DROP}
    w["agents"] = {n: a for n, a in w["agents"].items() if n not in gone}
    for a in w["agents"].values():
        if isinstance(a.get("relations"), dict):
            a["relations"] = {k: v for k, v in a["relations"].items() if k not in gone}
    w["buildings"] = {k: b for k, b in w["buildings"].items() if b.get("household") != DROP}
    w["herds"] = {k: h for k, h in w["herds"].items() if h.get("holder") != DROP}
    for node in w["nodes"].values():
        for p in (node.get("parcels") or {}).values():
            if p.get("holder") == DROP:
                p.pop("holder")
    w["tree"] = [t for t in w.get("tree") or [] if t.get("line") != DROP]
    w["history"] = [h for h in w.get("history") or [] if not set(h.get("who") or []) & gone]
    (w.get("skills") or {}).get("households", {}).pop(DROP, None)
    w.get("household_models", {}).pop(DROP, None)
    niche = sorted(k for k, t in TECHNIQUES.items() if not t.get("basic") and not t.get("modifies"))
    acting = [n for n in sorted(w["agents"]) if w["agents"][n].get("stage") in ("adult", "youth")]
    for i, n in enumerate(acting):
        a = w["agents"][n]
        a["model"] = MODELS[n]
        knows, aware = a.setdefault("knows", {}), a.setdefault("aware_of", {})
        for j, t in enumerate(niche):
            lvl = LEVELS[(i + j) % 4]
            have = knows.get(t)
            have = (have if isinstance(have, str) else (have or {}).get("level")) if have else ("aware" if t in aware else None)
            if have and RANK.get(have, 0) >= RANK[lvl]:
                continue
            if lvl == "aware":
                aware[t] = "you have heard of it"
            else:
                knows[t] = {"level": lvl}
                aware.pop(t, None)
    w["days"] = 30
    w["cast"] = {"head": OPUS, "middle": OPUS, "rest": HAIKU, "youth": HAIKU}
    w["household_models"] = {"Ashby": OPUS, "Colle": OPUS}
    for arm, on in ARMS:
        x = copy.deepcopy(w)
        x["name"] = f"craftcmp_{arm}"
        if on:
            x["craft_lines"] = True
        if arm == "plan":                                                      # Zach, 29 Nov: the new lines and one more seeded
            for a in x["agents"].values():                                    # memory, pinned beside the goal, for every founder
                kept = a.setdefault("kept", [])
                at = next((i + 1 for i, k in enumerate(kept) if isinstance(k, dict) and k.get("tag") == "goal"), 0)
                kept.insert(at, {"text": PLAN, "fixed": True, "tag": "plan", "source": "family lore"})
        path = os.path.join(OUT, f"craftcmp_{arm}.yaml")
        with open(path, "w") as f:
            f.write(f"# craftcmp_{arm}: Fallowmere cut to the Ashbys and the Colles, Opus and Haiku mixed, every niche craft spread "
                    f"at rotating levels; craft_lines {'on' if on else 'off'}{'; the planning line seeded' if arm == 'plan' else ''} (W-209); made by "
                    "docs/review/39_monoculture/make_craftcmp.py. Do not edit.\n")
            yaml.safe_dump(x, f, sort_keys=False, allow_unicode=True, width=200)
        print(path, len(x["agents"]), "people;", {n: x["agents"][n]["model"] for n in acting})


if __name__ == "__main__":
    make()
