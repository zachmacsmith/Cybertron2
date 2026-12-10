#!/usr/bin/env python3
"""Render TARGET.md, the readable form of the target organisation, from the files in this folder. Do not edit TARGET.md by hand."""
import collections, glob, json, os, yaml
HERE = os.path.dirname(os.path.abspath(__file__)); MAP = os.path.dirname(HERE)
Y = lambda p: yaml.safe_load(open(os.path.join(HERE, p))) or {}
G = lambda pat: {os.path.basename(p)[:-5]: yaml.safe_load(open(p)) or {} for p in sorted(glob.glob(os.path.join(HERE, pat)))}
def table(head, rows):
    esc = lambda x: str("" if x is None else x).replace("|", "/").replace("\n", " ")
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(esc(c) for c in r) + " |" for r in rows]) + "\n"
L = lambda x: [] if x in (None, "none") else (x if isinstance(x, list) else [x])
inv = json.load(open(os.path.join(MAP, "inventory.json")))
types, feats, tables, moves, issues = G("types/*.yaml"), G("features/*.yaml"), G("tables/*.yaml"), G("moves/*.yaml"), G("issues/*.yaml")
ROLE = ["kernel", "floor", "feature", "caller", "harness"]; REALM = {"world": 0, "society": 1, "mind": 2, None: 0}
order = sorted(feats, key=lambda n: (ROLE.index(feats[n]["role"]), REALM.get(feats[n].get("realm") if feats[n]["role"] == "feature" else None, 0), n))
arrive = collections.Counter(); from_mods = collections.defaultdict(collections.Counter)
for mv in moves.values():
    for mod, parts in (mv.get("modules") or {}).items():
        for p in parts if isinstance(parts, list) else [parts]:
            for t in L(p.get("to")):
                n = (p.get("lines") or 0) // max(1, len(L(p.get("to"))))
                arrive[t] += n; from_mods[t][mod] += n
o = ["# The target organisation\n", "Rendered by `render_target.py`; do not edit by hand. Design only, in discussion. Read `DESIGN.md` for the principles and rulings; this is the detail, generated from the checked files.\n"]
src = sum(len(open(p).read().splitlines()) for pat in ("types/*.yaml", "features/*.yaml", "tables/*.yaml", "moves/*.yaml", "issues/*.yaml", "requests/*.yaml", "*.yaml", "DESIGN.md") for p in glob.glob(os.path.join(HERE, pat)))
lv = collections.Counter()
for t in types.values():
    for d in (t.get("fields") or {}).values(): lv[d.get("level")] += 1
for f in feats.values():
    for r in (f.get("records") or {}).values():
        for d in (r.get("fields") or {}).values(): lv[d.get("level")] += 1
st = collections.Counter(d.get("status") for i in issues.values() for d in (i.get("issues") or {}).values())
o.append(f"{len(types)} types, {len(feats)} features, {len(tables)} row types. Fields: " + ", ".join(f"{k} {v}" for k, v in lv.items()) + f". The design is {src} lines against the engine's {sum(inv['modules'].values())}.\n")
o.append(f"Every item of today's engine has a move: {sum(len(v) for v in list(inv['fields'].values()) + list(inv['nested'].values()))} fields, {len(inv['today'])} day-record keys, {len(inv['top'])} top-level keys, {len(inv['modules'])} modules, {len(inv['tables'])} tables, {len(inv['verbs'])} verbs. Of the map's {sum(st.values())} open issues: " + ", ".join(f"{v} {k}" for k, v in st.most_common()) + ".\n")

o.append("\n## Features by layer\n\nLines arriving is the sum of the parts of today's modules that the moves send to the feature; it leaves out content rows that move as data.\n")
rows = []
for n in order:
    f = feats[n]; c = f.get("contributes") or {}
    req = sorted({q.get("of") for q in f.get("requires") or [] if q.get("of") in feats})
    rows.append([f"**{n}**", f["role"], f.get("realm") if f["role"] == "feature" else "", arrive[n], len(from_mods[n]), len(f.get("records") or {}), len(f.get("operations") or {}),
                 len(f.get("queries") or {}), ", ".join(req), ", ".join(c.get("verbs") or [])])
o.append(table(["Feature", "Role", "Realm", "Lines arriving", "From modules", "Records", "Operations", "Queries", "Requires", "Verbs"], rows))
for n in order:
    f = feats[n]
    o.append(f"\n### {n}\n\n{f.get('what', '')}\n")
    top = from_mods[n].most_common(6)
    if top: o.append("Comes from: " + "; ".join(f"`{m.replace('cybertron2/engine/', '')}` ({k})" for m, k in top) + (" and others" if len(from_mods[n]) > 6 else "") + ".\n")
    for key, label in (("gaps", "Gaps"), ("open", "Open")):
        if f.get(key): o.append(f"{label}:\n" + "\n".join(f"- {x}" for x in f[key]) + "\n")

o.append("\n## Types\n")
o.append(table(["Type", "Realm", "Families", "What", "Fields", "Links", "Kinds"], [[f"**{n}**", t.get("realm"), ", ".join(t.get("families") or []), t.get("what"), len(t.get("fields") or {}), len(t.get("links") or []), ", ".join((t.get("kinds") or {}).keys()) if isinstance(t.get("kinds"), dict) else ""] for n, t in types.items()]))

o.append("\n## Row types\n")
o.append(table(["Table", "Owner", "What", "Contributors", "Replaces"], [[f"**{n}**", t.get("owner"), t.get("what"), len(t.get("contributors") or []), ", ".join(str(x) for x in L(t.get("replaces")))[:160]] for n, t in tables.items()]))

o.append("\n## Where today's largest modules go\n")
allparts = {}
for mv in moves.values():
    allparts.update(mv.get("modules") or {})
rows = []
for mod, n in sorted(inv["modules"].items(), key=lambda x: -x[1])[:30]:
    parts = allparts.get(mod) or []; parts = parts if isinstance(parts, list) else [parts]
    by = collections.Counter()
    for p in parts:
        for t in L(p.get("to")): by[t] += (p.get("lines") or 0) // max(1, len(L(p.get("to"))))
    rows.append([f"`{mod.replace('cybertron2/engine/', '')}`", n, len(by), ", ".join(f"{t} {k}" for t, k in by.most_common(10)) + (" ..." if len(by) > 10 else "")])
o.append(table(["Module", "Lines today", "Goes to", "Largest parts"], rows))

day = Y("day.yaml")
o.append("\n## The day, as declared steps\n")
for ph in day.get("phases") or []:
    steps = (day.get("steps") or {}).get(ph["name"]) or []
    o.append(f"**{ph['name']}**: {ph.get('what', '')}\n\n" + ", ".join(f"`{s.get('step')}`" for s in steps if isinstance(s, dict) and s.get("step")) + "\n")

o.append("\n## The map's issues, answered\n")
byrule = collections.Counter()
rest = collections.defaultdict(list)
for i in issues.values():
    for k, d in (i.get("issues") or {}).items():
        if d.get("status") == "resolved": byrule[str(d.get("by")).split(",")[0].split(" ")[0]] += 1
        else: rest[d.get("status")].append((k, d.get("how") or d.get("where") or ""))
o.append("Resolved, by the ruling or file that answers them: " + ", ".join(f"{k} {v}" for k, v in byrule.most_common(40)) + ".\n")
for s, label in (("for_zach", "For Zach to decide"), ("gap", "Missing mechanics, named and not designed"), ("left_open", "Left open")):
    o.append(f"\n### {label}\n\n" + "\n".join(f"- `{k}`: {h}" for k, h in rest.get(s, [])) + "\n")
open(os.path.join(HERE, "TARGET.md"), "w").write("\n".join(o))
print(f"TARGET.md written; design {src} lines; arriving lines total {sum(arrive.values())}")
print(sorted(((arrive[n], n) for n in feats), reverse=True)[:45])
