"""Every craft and act of the engine belongs to one mechanic; and how often each is asked for. python3 check.py ENGINE_ROOT ACTS.jsonl"""
import collections
import json
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, sys.argv[1])
from cybertron2.engine import verbs  # noqa: E402
from cybertron2.engine.data import MONUMENTS, TECHNIQUES  # noqa: E402

M = yaml.safe_load((Path(__file__).parent / "mechanics.yaml").read_text())
of = collections.defaultdict(list)
for m, (_, _, _, rows, _, _) in M.items():
    for r in rows:
        of[r].append(m)
CONTAINERS = {"gather", "work", "make", "build"}
there = {n for n, t in TECHNIQUES.items() if t.get("verb") != "modifier"} | set(verbs.HANDLERS)
print("mechanics", len(M), dict(collections.Counter(v[1] for v in M.values())), dict(collections.Counter(v[0] for v in M.values())))
print("crafts and acts", len(there), "not placed:", sorted(there - set(of)), "| no such:", sorted(set(of) - there - set(MONUMENTS)), "| twice:", {k: v for k, v in of.items() if len(v) > 1})
print("needs unknown:", [(m, n) for m, v in M.items() for n in v[4] if n not in M])
alias = {a: n for n, t in TECHNIQUES.items() for a in (t.get("aliases") or [])}
n, runs, lost = collections.Counter(), collections.defaultdict(set), collections.Counter()
for line in Path(sys.argv[2]).read_text().splitlines():
    d = json.loads(line)
    for do, k in d["asked"].items():
        c = re.sub(r"^(make|set|gather|build|mend|tend) (a |the )?", "", do)
        r = next((x for x in (do, alias.get(do), c, alias.get(c), {"go": "move"}.get(do)) if x in of), None)
        if r:
            n[of[r][0]] += k
            runs[of[r][0]].add(d["run"])
        else:
            lost[do] += k
print("not matched", sum(lost.values()), "of", sum(lost.values()) + sum(n.values()), lost.most_common(8))
for m, v in M.items():
    if v[3]:
        print(f"{n[m]:6} {len(runs[m]):2} {v[0]:10} {m}")
