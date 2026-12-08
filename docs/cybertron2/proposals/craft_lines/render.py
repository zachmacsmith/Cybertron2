"""craft_lines.json as a page to read (W-205): every shown craft by shape, its lines by level; the ways and other unshown rows listed.

    python3 docs/cybertron2/proposals/craft_lines/render.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")))
from cybertron2.engine import shapes as SH  # noqa: E402
from cybertron2.engine.data import TECHNIQUES  # noqa: E402

L = json.load(open(os.path.join(HERE, "craft_lines.json")))
by = {}
for k, v in L.items():
    by.setdefault(SH.shape_of(k) if v.get("shown", True) else None, []).append(k)
out = ["# The craft lines, by familiarity (D5-12, W-206; draft for Zach)", "",
       "Generated from craft_lines.json by render.py. Each craft has one description in a version for each familiarity; a person is "
       "shown their level's version in place of the others (D5-12), beside the generated recipe in brackets. Crafts everyone knows are "
       "shown at known, so only their known version matters; empty versions fall back to the next one up. Grounding: `grounded_in` in "
       "the JSON; what was cut and why: `trimmed`.", ""]
for sh in [s for s in SH.SHAPES if s in by]:
    out += [f"## {sh} ({len(by[sh])})", ""]
    for k in sorted(by[sh]):
        v = L[k]
        out.append(f"### {k}" + (" (everyone knows)" if TECHNIQUES[k].get("basic") else ""))
        for f in ("aware", "rough", "capable", "known"):
            if str(v.get(f) or "").strip():
                out.append(f"- **{f}**: {v[f]}")
        old = TECHNIQUES[k].get("does")
        if old:
            out.append(f"- *the engine's line now:* {old}")
        out.append("")
rest = sorted(by.get(None, []))
out += [f"## Not shown as crafts ({len(rest)})", "", "Ways under other crafts, or rows with no shape: " + ", ".join(rest) + ".", ""]
open(os.path.join(HERE, "craft_lines.md"), "w").write("\n".join(out))
print(len(L), "rows;", sum(len(v) for s, v in by.items() if s), "shown")
