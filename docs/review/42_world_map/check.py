#!/usr/bin/env python3
"""Check the world map: the files parse, references resolve, the level rules hold, and everything in inventory.json is placed
exactly once. Run from anywhere: python3 docs/review/42_world_map/check.py [--quiet] [--only <file>...]

Exit 0 if there are no errors. Warnings (unresolved cross-references while the map is being filled) do not fail it unless
--strict is given."""
import collections
import glob
import json
import os
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LEVELS = ("structure", "fact", "state", "bookkeeping")
errors, warnings = [], []


def err(where, msg):
    errors.append(f"{where}: {msg}")


def warn(where, msg):
    warnings.append(f"{where}: {msg}")


def load(pattern):
    out = {}
    for p in sorted(glob.glob(os.path.join(HERE, pattern))):
        try:
            out[os.path.relpath(p, HERE)] = yaml.safe_load(open(p)) or {}
        except yaml.YAMLError as e:
            err(os.path.relpath(p, HERE), f"does not parse: {str(e).splitlines()[0]}")
    return out


def as_list(x):
    return [] if x in (None, "none") else (x if isinstance(x, list) else [x])


def main():
    strict = "--strict" in sys.argv
    inv = json.load(open(os.path.join(HERE, "inventory.json")))
    onto = yaml.safe_load(open(os.path.join(HERE, "ontology.yaml")))
    types, feats, tables = load("types/*.yaml"), load("features/*.yaml"), load("tables/*.yaml")
    mech = (load("mechanisms.yaml") or {}).get("mechanisms.yaml") or {}

    fields = {}                      # "type.field" -> (file, spec, owner feature or None)
    placed = collections.defaultdict(list)          # inventory "record.field" -> [where]
    records = {}                     # record or type name -> file
    ops, queries, feature_names = {}, {}, set()

    def take_fields(where, owner, name, spec, default_author=None):
        for f, d in (spec or {}).items():
            if not isinstance(d, dict):
                err(where, f"{name}.{f}: a field is a mapping"); continue
            lvl = d.get("level")
            if lvl not in LEVELS:
                err(where, f"{name}.{f}: level {lvl!r} is not one of {LEVELS}")
            author = d.get("author", default_author)
            if lvl in ("state", "bookkeeping") and not author:
                err(where, f"{name}.{f}: {lvl} needs an author")
            if lvl == "fact" and not d.get("writers") and d.get("today") not in (None, "none"):
                warn(where, f"{name}.{f}: a fact with no writers (is it fixed when the world is made? say writers: [world_build])")
            key = f"{name}.{f}"
            if key in fields:
                err(where, f"{key} is declared twice (also in {fields[key][0]})")
            fields[key] = (where, d, author)
            for t in as_list(d.get("today")):
                placed[t].append(f"{where}:{key}")

    for where, t in types.items():
        name = t.get("type")
        if name not in onto["types"]:
            err(where, f"type {name!r} is not in ontology.yaml's types")
        records[name] = where
        for ln in t.get("links") or []:
            if ln.get("link") not in onto["links"]:
                err(where, f"link {ln.get('link')!r} is not in ontology.yaml's links")
            for x in as_list(ln.get("today")):
                placed[x].append(f"{where}:link {ln.get('link')}")
        take_fields(where, None, name, t.get("fields"))
        for r in t.get("retire") or []:
            for x in as_list(r.get("today")):
                placed[x].append(f"{where}:retire")
    for name in onto["types"]:
        if name not in records:
            warn("types/", f"no file yet for type {name}")

    # roles: the index in ontology.yaml and the feature files must agree; the floor (kernel, mechanisms) may not
    # require a feature, or it stops being a floor
    ROLES = ("kernel", "mechanism", "harness", "feature")
    role_of = {f.get("feature"): f.get("role") for f in feats.values()}
    for where, f in feats.items():
        n, r = f.get("feature"), f.get("role")
        if r not in ROLES:
            err(where, f"role {r!r} is not one of {ROLES}")
        idx = (onto.get("features") or {}).get(n)
        if idx is None:
            err(where, f"feature {n!r} is not in ontology.yaml's features")
        elif idx.get("role") != r:
            err(where, f"role {r!r} differs from ontology.yaml's {idx.get('role')!r}")
        if r in ("kernel", "mechanism"):
            for q in f.get("requires") or []:
                if role_of.get(q.get("of")) in ("feature", "harness"):
                    warn(where, f"the {r} {n} requires the {role_of[q.get('of')]} {q.get('of')}: a floor may not stand on a feature")
    for n in onto.get("features") or {}:
        if n not in role_of:
            err("ontology.yaml", f"feature {n!r} has no file")
    for n, vs in (onto.get("verbs") or {}).items():
        mine = ((next((f for f in feats.values() if f.get("feature") == n), {}).get("contributes") or {}).get("verbs") or [])
        if sorted(vs) != sorted(mine):
            err("ontology.yaml", f"verbs of {n} differ from features/{n}.yaml")

    module_of, verb_of, day_of, top_of = collections.defaultdict(list), collections.defaultdict(list), \
        collections.defaultdict(list), collections.defaultdict(list)
    for where, f in feats.items():
        name = f.get("feature")
        feature_names.add(name)
        for m in (f.get("today") or {}).get("modules") or []:
            module_of[m].append(where)
        for rname, r in (f.get("records") or {}).items():
            if rname in records:
                err(where, f"record {rname!r} is already a type or record in {records[rname]}")
            records[rname] = where
            if r.get("today_table"):
                top_of[str(r["today_table"]).split(".")[0]].append(where)
            take_fields(where, name, rname, r.get("fields"), default_author=name)
        for k in (f.get("day_record") or {}):
            day_of[k].append(where)
        for o, d in (f.get("operations") or {}).items():
            ops[f"{name}.{o}"] = (where, d or {})
        for q in (f.get("queries") or {}):
            queries[f"{name}.{q}"] = where
        for v in ((f.get("contributes") or {}).get("verbs") or []):
            verb_of[v].append(where)
        for r in f.get("retire") or []:
            for x in as_list(r.get("today")):
                placed[x].append(f"{where}:retire")
    for where, t in types.items():
        rec = (t.get("today") or {}).get("record")
        for x in as_list(rec):
            top_of[str(x).split(" ")[0]].append(where)
    for k in (mech.get("top_level") or {}):
        top_of[k].append("mechanisms.yaml")

    # references
    def known_field(ref):
        return ref in fields

    for where, f in feats.items():
        name = f.get("feature")
        for ref in f.get("reads") or []:
            if not known_field(ref) and ref not in queries:
                warn(where, f"reads {ref}: no such field or query yet")
            elif known_field(ref) and fields[ref][1].get("level") == "bookkeeping" and fields[ref][2] != name:
                err(where, f"reads {ref}: that is {fields[ref][2]}'s bookkeeping")
        for o, d in (f.get("operations") or {}).items():
            for ref in (d or {}).get("changes") or []:
                if not known_field(ref):
                    warn(where, f"operation {o} changes {ref}: no such field yet"); continue
                _, spec, author = fields[ref]
                lvl = spec.get("level")
                if lvl in ("state", "bookkeeping") and author != name:
                    err(where, f"operation {o} changes {ref}: that is {author}'s {lvl}")
                if lvl == "fact" and f"{name}.{o}" not in (spec.get("writers") or []):
                    warn(where, f"operation {o} changes the fact {ref}, which does not list {name}.{o} among its writers")
                if lvl == "structure" and name not in ("kernel", "world_build"):
                    warn(where, f"operation {o} changes structure {ref}: only the kernel does")
    for key, (where, spec, author) in fields.items():
        for w in spec.get("writers") or []:
            if w not in ops and w not in ("world_build",):
                warn(where, f"{key}: writer {w} is not a declared operation yet")
        if author and author not in feature_names and author not in ("kernel", "land"):
            warn(where, f"{key}: author {author} is not a feature yet")

    # tables
    table_of = collections.defaultdict(list)
    for where, t in tables.items():
        for k in as_list(t.get("today")) + list((t.get("internal") or {})):
            table_of[k].append(where)
        for c in (t.get("contributors") or {}):
            if c not in feature_names:
                warn(where, f"contributor {c} is not a feature yet")

    # coverage
    cov = {}

    def cover(label, wanted, got, fmt=lambda x: x):
        miss = [fmt(x) for x in wanted if not got.get(x)]
        twice = [f"{fmt(x)} ({', '.join(got[x])})" for x in wanted if len(got.get(x, [])) > 1]
        extra = [x for x in got if x not in set(wanted)]
        cov[label] = (len(wanted) - len(miss), len(wanted))
        for x in twice:
            err("coverage", f"{label}: placed more than once: {x}")
        for x in extra:
            if label != "top-level keys":
                err("coverage", f"{label}: not in the inventory: {x} ({', '.join(got[x])})")
        return miss

    rec_fields = [f"{r}.{f}" for r, fs in inv["fields"].items() for f in fs] + [f"{r}.{f}" for r, fs in inv["nested"].items() for f in fs]
    missing = {
        "record fields": cover("record fields", rec_fields, placed),
        "day-record keys": cover("day-record keys", inv["today"], day_of),
        "top-level keys": cover("top-level keys", inv["top"], top_of),
        "engine modules": cover("engine modules", list(inv["modules"]), module_of),
        "tables": cover("tables", list(inv["tables"]), table_of),
        "verbs": cover("verbs", inv["verbs"], verb_of),
    }

    quiet = "--quiet" in sys.argv
    lv = collections.Counter(s.get("level") for _, s, _ in fields.values())
    print(f"types {len(types)}  features {len(feats)}  tables {len(tables)}  fields {len(fields)} "
          f"({', '.join(f'{k} {lv[k]}' for k in LEVELS)})  operations {len(ops)}  queries {len(queries)}")
    for label, (n, of) in cov.items():
        print(f"  placed {label}: {n}/{of}")
    if not quiet:
        for label, miss in missing.items():
            if miss:
                print(f"\nnot yet placed, {label} ({len(miss)}):\n  " + "\n  ".join(miss[:400]))
        if warnings:
            print(f"\nwarnings ({len(warnings)}):\n  " + "\n  ".join(warnings[:400]))
    if errors:
        print(f"\nERRORS ({len(errors)}):\n  " + "\n  ".join(errors))
    else:
        print("\nno errors" + (f", {len(warnings)} warnings" if warnings else ""))
    sys.exit(1 if errors or (strict and (warnings or any(missing.values()))) else 0)


if __name__ == "__main__":
    main()
