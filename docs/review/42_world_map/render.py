#!/usr/bin/env python3
"""Render the world map into MAP.md, or answer a question about it.

  python3 docs/review/42_world_map/render.py                 write MAP.md
  python3 docs/review/42_world_map/render.py who parcel.cover    who writes and reads a field
  python3 docs/review/42_world_map/render.py feature farming     one feature on a screen
  python3 docs/review/42_world_map/render.py type parcel         one type on a screen
"""
import collections
import glob
import json
import os
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LEVELS = ("structure", "fact", "state", "bookkeeping")


def load(pattern):
    out = {}
    for p in sorted(glob.glob(os.path.join(HERE, pattern))):
        out[os.path.relpath(p, HERE)] = yaml.safe_load(open(p)) or {}
    return out


def one(name):
    p = os.path.join(HERE, name)
    return (yaml.safe_load(open(p)) or {}) if os.path.exists(p) else {}


def lines_of(pattern):
    return sum(sum(1 for _ in open(p)) for p in glob.glob(os.path.join(HERE, pattern)))


class Map:
    def __init__(self):
        self.inv = json.load(open(os.path.join(HERE, "inventory.json")))
        self.onto = one("ontology.yaml")
        self.types = {t["type"]: t for t in load("types/*.yaml").values() if t.get("type")}
        self.feats = {f["feature"]: f for f in load("features/*.yaml").values() if f.get("feature")}
        self.tables = {t["table"]: t for t in load("tables/*.yaml").values() if t.get("table")}
        self.webs = one("webs.yaml").get("webs") or {}
        self.mech = one("mechanisms.yaml").get("mechanisms") or {}
        self.day = one("day.yaml")
        self.fields = {}                           # ref -> (home, spec, author)
        for n, t in self.types.items():
            for f, d in (t.get("fields") or {}).items():
                self.fields[f"{n}.{f}"] = (f"type {n}", d, d.get("author"))
        for n, f in self.feats.items():
            for r, rec in (f.get("records") or {}).items():
                for k, d in (rec.get("fields") or {}).items():
                    self.fields[f"{r}.{k}"] = (f"{n}'s record {r} on {rec.get('on')}", d, d.get("author", n))
        self.readers = collections.defaultdict(list)
        self.changers = collections.defaultdict(list)
        for n, f in self.feats.items():
            for ref in f.get("reads") or []:
                self.readers[ref].append(n)
            for o, d in (f.get("operations") or {}).items():
                for ref in (d or {}).get("changes") or []:
                    self.changers[ref].append(f"{n}.{o}")

    def feature_lines(self, f):
        return sum(self.inv["modules"].get(m, 0) for m in (f.get("today") or {}).get("modules") or [])


def md_table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c).replace("|", "/").replace("\n", " ") for c in r) + " |" for r in rows]
    return "\n".join(out)


def render(m):
    o = []
    eng = sum(m.inv["modules"].values())
    sizes = {"level 0, the ontology": lines_of("ontology.yaml"), "level 1 and 2, types and kinds": lines_of("types/*.yaml"),
             "level 3, features": lines_of("features/*.yaml"), "level 4, tables": lines_of("tables/*.yaml"),
             "level 5, webs, mechanisms, the day": lines_of("webs.yaml") + lines_of("mechanisms.yaml") + lines_of("day.yaml")}
    total = sum(sizes.values())
    o.append("# The world map\n")
    o.append("Rendered by `render.py` from the files in this folder; do not edit by hand. Design only, in discussion "
             "(`docs/cybertron2/proposals/world_skeleton.md`). Conventions: `README.md`.\n")
    o.append(f"Mapped against `{m.inv['branch']}` at `{m.inv['commit'][:8]}`, world schema {m.inv['schema_version']}.\n")
    o.append("## Size: the map against the engine\n")
    o.append(md_table(["Part", "Lines", "Share of the engine's lines"],
                      [[k, v, f"{100 * v / eng:.1f}%"] for k, v in sizes.items()] + [["**the whole map**", total, f"**{100 * total / eng:.1f}%**"],
                                                                                     ["the engine", eng, ""]]))
    lv = collections.Counter(s.get("level") for _, s, _ in m.fields.values())
    conf = collections.Counter(s.get("conf", "high") for _, s, _ in m.fields.values())
    nops = sum(len(f.get("operations") or {}) for f in m.feats.values())
    nq = sum(len(f.get("queries") or {}) for f in m.feats.values())
    o.append(f"\n{len(m.types)} types, {len(m.feats)} features, {len(m.tables)} row types, {len(m.fields)} fields "
             f"({', '.join(f'{lv[k]} {k}' for k in LEVELS)}), {nops} operations, {nq} queries, {len(m.webs)} webs, "
             f"{len(m.mech)} mechanisms. Confidence in a field's level: {conf['high']} high, {conf['med']} medium, {conf['low']} low.\n")

    o.append("## Level 1: types\n")
    rows = []
    for n, t in m.types.items():
        c = collections.Counter(d.get("level") for d in (t.get("fields") or {}).values())
        rows.append([f"**{n}**", t.get("realm", ""), ", ".join(t.get("families") or []), t.get("what", ""),
                     *[c[k] or "" for k in LEVELS], len(t.get("kinds") or {}), len(t.get("retire") or [])])
    o.append(md_table(["Type", "Realm", "Families", "What", "Structure", "Fact", "State", "Bookkeeping", "Kinds", "To retire"], rows))

    o.append("\n## Level 2: kinds of each type\n")
    rows = [[n, k, (d or {}).get("what", ""), (d or {}).get("registered_by", "")] for n, t in m.types.items()
            for k, d in (t.get("kinds") or {}).items()]
    o.append(md_table(["Type", "Kind", "What", "Registered by"], rows))

    o.append("\n## Facts: shared physical quantities and who may change them\n")
    rows = [[ref, s.get("type", ""), s.get("unit") or "", ", ".join(s.get("writers") or []), ", ".join(sorted(set(m.readers.get(ref, [])))),
             s.get("conf", "high")] for ref, (_, s, _) in sorted(m.fields.items()) if s.get("level") == "fact"]
    o.append(md_table(["Fact", "Type", "Unit", "Changed by", "Read by", "Sure?"], rows))

    o.append("\n## Fields that sit on one type's record but belong to another feature\n")
    home = {n: (t.get("today") or {}).get("owner", "") for n, t in m.types.items()}
    rows = []
    for ref, (where, s, author) in sorted(m.fields.items()):
        tname = ref.split(".")[0]
        if where.startswith("type ") and author and s.get("level") in ("state", "bookkeeping"):
            rows.append([ref, s.get("level"), author, s.get("note", "")])
    by = collections.Counter(r[2] for r in rows)
    o.append("State and bookkeeping declared on a kernel type, by the feature that authors it. Under the design each moves "
             "to that feature's own record on the thing.\n")
    o.append(md_table(["Author", "Fields"], sorted(by.items(), key=lambda x: -x[1])))

    o.append("\n## Level 3: features\n")
    rows = []
    for n, f in m.feats.items():
        c = f.get("contributes") or {}
        rows.append([f"**{n}**", f.get("role", ""), f.get("realm", ""), f.get("status", ""), len((f.get("today") or {}).get("modules") or []), m.feature_lines(f),
                     len(f.get("records") or {}), len(f.get("operations") or {}), len(f.get("queries") or {}), len(f.get("reads") or []),
                     len(f.get("requires") or []), ", ".join(c.get("verbs") or []), len(f.get("open") or [])])
    rows.sort(key=lambda r: (["kernel", "mechanism", "harness", "feature"].index(r[1]), r[2], r[0]))
    o.append("Roles: the kernel knows no feature; a mechanism is floor every feature stands on or registers into; the harness runs a world from outside it; a feature has content of its own.\n")
    o.append(md_table(["Feature", "Role", "Realm", "Status", "Modules", "Lines today", "Records", "Operations", "Queries", "Reads", "Requires",
                       "Verbs", "Open"], rows))

    o.append("\n### What each feature reads of others\n")
    rows = []
    for n, f in m.feats.items():
        by = collections.defaultdict(list)
        for ref in f.get("reads") or []:
            by[ref.split(".")[0]].append(ref.split(".", 1)[1] if "." in ref else ref)
        if by:
            rows.append([n, "; ".join(f"{k}: {', '.join(v)}" for k, v in sorted(by.items()))])
    o.append(md_table(["Feature", "Reads"], rows))

    o.append("\n### What each feature requires of others\n")
    rows = [[n, r.get("of", ""), r.get("need", ""), r.get("why", "")] for n, f in m.feats.items() for r in (f.get("requires") or [])
            if isinstance(r, dict)]
    o.append(md_table(["Feature", "Of", "Needs", "Why"], rows))

    o.append("\n## Level 4: tables\n")
    rows = [[f"**{n}**", t.get("what", ""), t.get("rows_today", ""), len(t.get("row") or {}),
             ", ".join(f"{k} {v}" if not isinstance(v, (list, dict)) else k for k, v in (t.get("contributors") or {}).items()),
             ", ".join(t.get("consumers") or [])] for n, t in m.tables.items()]
    o.append(md_table(["Table", "What", "Rows today", "Columns", "Contributors", "Used by"], rows))

    if m.webs:
        o.append("\n## Level 5: webs\n")
        o.append(md_table(["Web", "Status", "Carries", "Along", "Step", "Emitters"],
                          [[f"**{n}**", w.get("status", ""), w.get("carries", ""), w.get("along", ""), w.get("step", ""),
                            ", ".join(w.get("emitters") or [])] for n, w in m.webs.items()]))
    if m.mech:
        o.append("\n## Level 5: mechanisms\n")
        o.append(md_table(["Mechanism", "Status", "What", "Used by"],
                          [[f"**{n}**", d.get("status", ""), d.get("what", ""), d.get("used_by", "")] for n, d in m.mech.items()]))
    if m.day.get("steps"):
        o.append("\n## Level 5: the order of the day\n")
        o.append(md_table(["Step", "Minute", "Runs, in order"],
                          [[s.get("name", ""), s.get("minute", ""), "; ".join(f"{r.get('feature')}: {r.get('what')}" for r in s.get("runs") or [])]
                           for s in m.day["steps"]]))
        if m.day.get("night_parts"):
            o.append("\n" + md_table(["Part of the night", "Runs, in order"],
                                     [[s.get("name", ""), "; ".join(f"{r.get('feature')}: {r.get('what')}" for r in s.get("runs") or [])]
                                      for s in m.day["night_parts"]]))
        for r in m.day.get("order_rules") or []:
            o.append(f"- {r}")

    o.append("\n## Fields whose level is uncertain\n")
    rows = [[ref, s.get("level"), s.get("conf"), s.get("note", "")] for ref, (_, s, _) in sorted(m.fields.items())
            if s.get("conf") in ("low", "med")]
    o.append(md_table(["Field", "Level given", "Sure?", "Why not"], rows))

    o.append("\n## Fields to retire\n")
    rows = [[n, r.get("today", ""), r.get("why", "")] for n, t in list(m.types.items()) + list(m.feats.items()) for r in (t.get("retire") or [])]
    o.append(md_table(["In", "Field today", "Why"], rows))

    o.append("\n## Open questions, by where they arise\n")
    for label, group in (("type", m.types), ("feature", m.feats), ("table", m.tables), ("web", m.webs), ("mechanism", m.mech)):
        for n, d in group.items():
            if (d or {}).get("open"):
                o.append(f"\n**{label} {n}**\n")
                o += [f"- {q}" for q in d["open"]]
    for q in m.day.get("open") or []:
        o.append(f"- (the day) {q}")
    open(os.path.join(HERE, "MAP.md"), "w").write("\n".join(o) + "\n")
    print(f"MAP.md written: {len(o)} blocks; the map is {total} lines against the engine's {eng} ({100 * total / eng:.1f}%)")


def who(m, ref):
    if ref not in m.fields:
        print(f"no field {ref}"); return
    where, s, author = m.fields[ref]
    print(f"{ref}: {s.get('level')} ({s.get('type')}, unit {s.get('unit')}), declared in {where}; today {s.get('today')}")
    print(f"  author: {author}\n  writers declared: {s.get('writers')}\n  changed by operations: {m.changers.get(ref)}\n  read by: {m.readers.get(ref)}")
    if s.get("note"):
        print(f"  note: {s['note']}")


def show(d):
    print(yaml.safe_dump(d, sort_keys=False, width=140, allow_unicode=True))


if __name__ == "__main__":
    m = Map()
    a = sys.argv[1:]
    if not a:
        render(m)
    elif a[0] == "who" and len(a) > 1:
        who(m, a[1])
    elif a[0] == "feature" and a[1] in m.feats:
        show(m.feats[a[1]])
    elif a[0] == "type" and a[1] in m.types:
        show(m.types[a[1]])
    else:
        print(__doc__)
