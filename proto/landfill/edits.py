"""Determinism and edits (W-114): the same statement twice gives the same sites; a must added to one place moves how many others?

    python3 -m proto.landfill.edits      -> proto/landfill/results/edits.json
"""
import copy
import json
import math
import os

from proto.landfill import battery as B, fill as FL

CASES = [("plain", 1, "copper and grain", "D", "stone"), ("scarp and vale", 2, "fen and downs", "A", "woods"),
         ("upland and moor", 1, "lake and woods", "B", "on river"), ("confluence plain", 3, "none", "C", "on big river"),
         ("estuary and fens", 1, "river and salt", "D", "fen"), ("sand country", 2, "copper and grain", "C", "on river")]

if __name__ == "__main__":
    out = []
    for conf, seed, name, who, fact in CASES:
        st = B.SETS[name]
        a = FL.fill(conf, seed, st["places"], st["pairs"])
        a2 = FL.fill(conf, seed, st["places"], st["pairs"])
        places = copy.deepcopy(st["places"])
        places[who] = {**places[who], "must": list(places[who].get("must", [])) + [fact]}
        b = FL.fill(conf, seed, places, st["pairs"])
        row = {"configuration": conf, "seed": seed, "set": name, "edit": f"{who} + {fact}", "same_twice": a.get("sites") == a2.get("sites"),
               "ok_before": a["ok"], "ok_after": b["ok"], "repairs_after": [e.get("fact") for e in b["log"] if e.get("lever")]}
        if a["ok"] and b["ok"]:
            moved = {n: round(math.dist(a["sites"][n], b["sites"][n]) * 0.15, 1) for n in st["places"]}
            row["moved_km"] = moved
            row["others_moved"] = sum(1 for n, d in moved.items() if n != who and d > 0)
        out.append(row)
        print(row, flush=True)
    os.makedirs(os.path.join(os.path.dirname(__file__), "results"), exist_ok=True)
    json.dump(out, open(os.path.join(os.path.dirname(__file__), "results", "edits.json"), "w"), indent=1)
