"""A ladder world's test run read for calibration (W-226): each people's living count by day, conceptions and births, deaths and
their causes, tries for a child, meals missed, food eaten by kind, and the acts done (which mechanics are in use).

    python3 docs/review/40_bicultural/overnight_14dec/ladder_test.py RUN_DIR [WORLD_YAML]

Reads days.jsonl and turns.jsonl only; writes nothing to the run. A person's people is their founding household's (the world's
`peoples`), a child's its mother's (D5-16).
"""
from __future__ import annotations

import collections
import json
import re
import sys

import yaml


def main(run, world_path=None):
    spec = json.load(open(f"{run}/run.json"))["spec"] if world_path is None else yaml.safe_load(open(world_path))
    hh_people = {hh: p for p, hhs in (spec.get("peoples") or {}).items() for hh in hhs}
    people = {n: hh_people.get(a.get("household"), "?") for n, a in spec["agents"].items()}
    living = {n for n, a in spec["agents"].items() if a.get("stage") != "dead"}
    by_day, births, conc, deaths, missed = [], [], [], [], collections.Counter()
    for line in open(f"{run}/days.jsonl"):
        d = json.loads(line)
        L = d.get("life") or {}
        for b in L.get("births") or []:
            kid, mother = (b.get("child"), b.get("mother")) if isinstance(b, dict) else (b, None)
            births.append((d["day"], b))
            if isinstance(b, dict) and kid:
                people[kid] = people.get(mother, "?")
                living.add(kid)
        conc += [(d["day"], c) for c in L.get("conceived") or []]
        for x in d.get("deaths") or []:
            deaths.append((d["day"], x, people.get(x, "?")))
            living.discard(x)
        for x in d.get("missed") or []:
            missed[people.get(x, "?")] += 1
        cnt = collections.Counter(people.get(n, "?") for n in living)
        by_day.append((d["day"], dict(cnt)))
    tries, acts, ate = collections.Counter(), collections.Counter(), collections.Counter()
    try_re = re.compile(r"You spent \d+ units? trying for a child with (\w+)")
    for line in open(f"{run}/turns.jsonl"):
        t = json.loads(line)
        for r in t.get("results") or []:
            if try_re.search(str(r)):
                tries[people.get(t["agent"], "?")] += 1
        for a in ((t.get("reply") or {}).get("actions") or []) if isinstance(t.get("reply"), dict) else []:
            if isinstance(a, dict) and a.get("do"):
                acts[str(a["do"])] += 1
    print(f"{run}: {len(by_day)} days")
    for day, c in by_day[:: max(1, len(by_day) // 12)] + by_day[-1:]:
        print(f"  day {day}: {c}")
    print("conceived:", conc)
    print("births:", births)
    print("deaths:", deaths)
    print("person-tries for a child, by people:", dict(tries))
    print("meals missed (person-days), by people:", dict(missed))
    print("acts (top 60):", acts.most_common(60))


if __name__ == "__main__":
    main(*sys.argv[1:])
