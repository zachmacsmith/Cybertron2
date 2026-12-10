#!/usr/bin/env python3
"""Check the target organisation (this folder) against DESIGN.md's rules and against the engine's inventory.

  python3 docs/review/42_world_map/target/check_target.py [--quiet] [--area X]

Errors (exit 1): a file does not parse; a field breaks the level rules; a feature requires, reads or is asked by something
against the layer table (P1, P2); an operation changes what is not its own; a move lands on nothing; an item of the engine
or an open question of the map has no answer, or has two.
"""
import collections, glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__)); MAP = os.path.dirname(HERE)
LEVELS = ("structure", "fact", "state", "bookkeeping")
ROLES = ("kernel", "floor", "feature", "caller", "harness")
# layer numbers: a thing may use only what has a number less than or equal to its own; callers and the harness use anything
LAYER = {("kernel", None): 0, ("floor", None): 1, ("feature", "world"): 2, ("feature", "society"): 3, ("feature", "mind"): 4,
         ("caller", None): 9, ("harness", None): 9}
TYPE_LAYER = {"world": 1, "society": 3, "mind": 4, "run": 0}
EXPECT = {"kernel": "kernel", "land": "floor", "goods": "floor", "access": "floor", "webs": "floor", "marks": "floor",
          "day": "caller", "acts": "caller", "senses": "caller", "reactions": "caller", "prompt": "caller",
          "world_build": "harness", "play": "harness", "record": "harness",
          **{n: "feature" for n in ("weather waters woods farming herding structures fire game hunting fishing foraging pests gear "
                                    "processing body life roads claims households exchange agreements conflict book talk "
                                    "memory knowledge").split()}}
MOVE_WORDS = ("retire", "derived", "link:", "mark:", "claim:", "scratch:", "event:", "cast", "stock:", "param:", "row:", "gap")
STATUS = ("resolved", "gap", "for_zach", "left_open")
errors, warnings = [], []
err = lambda w, m: errors.append(f"{w}: {m}")
warn = lambda w, m: warnings.append(f"{w}: {m}")


def load(pattern):
    out = {}
    for p in sorted(glob.glob(os.path.join(HERE, pattern))):
        try:
            out[os.path.relpath(p, HERE)] = yaml.safe_load(open(p)) or {}
        except yaml.YAMLError as e:
            err(os.path.relpath(p, HERE), f"does not parse: {str(e).splitlines()[0]}")
    return out


def L(x):
    return [] if x in (None, "none") else (x if isinstance(x, list) else [x])


def main():
    inv = json.load(open(os.path.join(MAP, "inventory.json")))
    issue_ids = json.load(open(os.path.join(HERE, "issue_ids.json")))
    types, feats, tables = load("types/*.yaml"), load("features/*.yaml"), load("tables/*.yaml")
    requests, moves, issues = load("requests/*.yaml"), load("moves/*.yaml"), load("issues/*.yaml")

    fields, tlayer, fl, role = {}, {}, {}, {}        # "x.field" -> (where, spec, author); type -> layer; feature -> layer, role
    ops, queries, links = {}, {}, set()

    def take(where, owner, spec, default_author=None):
        for f, d in (spec or {}).items():
            if not isinstance(d, dict):
                err(where, f"{owner}.{f}: a field is a mapping"); continue
            lvl = d.get("level")
            if lvl not in LEVELS:
                err(where, f"{owner}.{f}: level {lvl!r}")
            a = d.get("author", default_author)
            if lvl in ("state", "bookkeeping") and not a:
                err(where, f"{owner}.{f}: {lvl} needs an author")
            if lvl == "fact" and not d.get("writers"):
                err(where, f"{owner}.{f}: a fact names its writers (operations, forms, or world_build)")
            if f"{owner}.{f}" in fields:
                err(where, f"{owner}.{f}: declared twice (also {fields[owner + '.' + f][0]})")
            fields[f"{owner}.{f}"] = (where, d, a)

    for where, t in types.items():
        n = t.get("type")
        if t.get("realm") not in TYPE_LAYER:
            err(where, f"realm {t.get('realm')!r}"); continue
        tlayer[n] = TYPE_LAYER[t["realm"]]
        take(where, n, t.get("fields"))
        for ln in t.get("links") or []:
            links.add(f"{n}.{ln.get('name')}")
    for where, r in requests.items():
        for q in r.get("fields") or []:
            if q.get("type") not in tlayer:
                err(where, f"request on unknown type {q.get('type')!r}"); continue
            take(where, q["type"], {q["field"]: {k: v for k, v in q.items() if k not in ("type", "field", "why")}})
        for q in r.get("links") or []:
            links.add(f"{q.get('type')}.{q.get('name')}")
    for where, f in feats.items():
        n, r, realm = f.get("feature"), f.get("role"), f.get("realm")
        if r not in ROLES:
            err(where, f"role {r!r} is not one of {ROLES}"); continue
        if EXPECT.get(n) != r:
            err(where, f"feature {n!r} with role {r!r}: DESIGN.md section 2 says {EXPECT.get(n, 'no such feature')!r}")
        key = (r, realm if r == "feature" else None)
        if key not in LAYER:
            err(where, f"a feature's realm is world, society or mind, not {realm!r}"); continue
        fl[n], role[n] = LAYER[key], r
        for rn, rec in (f.get("records") or {}).items():
            if True in rec:                      # YAML reads a bare `on:` key as the boolean true
                rec["on"] = rec.pop(True)
            if rec.get("on") not in tlayer and rec.get("on") != "row":
                err(where, f"record {rn} is on {rec.get('on')!r}, which is not a target type (or 'row')")
            take(where, rn, rec.get("fields"), default_author=n)
        for k in ("scratch_day", "scratch_night"):
            take(where, f"{n}.{k}", {kk: {"level": "bookkeeping", **(vv if isinstance(vv, dict) else {})} for kk, vv in (f.get(k) or {}).items()}, default_author=n)
        for o, d in (f.get("operations") or {}).items():
            ops[f"{n}.{o}"] = (where, d or {})
        for q, d in (f.get("queries") or {}).items():
            queries[f"{n}.{q}"] = (where, d or {})
    for n in EXPECT:
        if n not in fl and "--area" not in sys.argv:
            err("features/", f"no file for the target feature {n}")

    def uses(where, n, other, what):
        """feature n depends on feature `other`"""
        if other not in fl:
            return warn(where, f"{what}: {other!r} is not a target feature")
        if fl[n] < 9 and fl[other] > fl[n]:
            err(where, f"{what}: {n} (layer {fl[n]}) may not use {other} (layer {fl[other]})  [P1]")
        if role[other] in ("caller", "harness") and role[n] not in ("caller", "harness"):
            err(where, f"{what}: {n} may not use the {role[other]} {other}  [P2]")

    for where, f in feats.items():
        n = f.get("feature")
        if n not in fl:
            continue
        for q in f.get("requires") or []:
            o = q.get("of")
            if o in EXPECT or o in fl:
                uses(where, n, o, "requires")
            elif o not in tlayer and o not in ("row", "world file"):
                warn(where, f"requires of {o!r}: neither a feature nor a type")
            elif o in tlayer and fl[n] < 9 and tlayer[o] > fl[n]:
                err(where, f"requires of type {o}: a {f.get('realm') or role[n]} feature may not need a type of a later layer  [P1]")
        for ref in f.get("reads") or []:
            head = ref.split(".")[0]
            if ref in queries:
                uses(where, n, head, f"reads {ref}")
            elif ref in fields:
                w, spec, author = fields[ref]
                if head in tlayer and fl[n] < 9 and tlayer[head] > fl[n]:
                    err(where, f"reads {ref}: a type of a later layer  [P1, P4, P5]")
                if spec.get("level") == "bookkeeping" and author != n:
                    err(where, f"reads {ref}: {author}'s bookkeeping")
                if spec.get("level") == "state" and author and author != n and author in fl:
                    uses(where, n, author, f"reads {ref} (state authored by {author})")
            elif ref in links or head == "run":
                pass
            else:
                warn(where, f"reads {ref}: no such field, link or query in the target")
        for o, d in (f.get("operations") or {}).items():
            for ref in d.get("changes") or []:
                if ref not in fields:
                    warn(where, f"operation {o} changes {ref}: no such field"); continue
                _, spec, author = fields[ref]
                lvl = spec.get("level")
                if lvl in ("state", "bookkeeping") and author != n:
                    err(where, f"operation {o} changes {ref}: that is {author}'s {lvl}  [P3]")
                if lvl == "fact" and f"{n}.{o}" not in L(spec.get("writers")):
                    err(where, f"operation {o} changes the fact {ref}, which does not list {n}.{o} as a writer  [P3]")
                if lvl == "structure" and n != "kernel":
                    err(where, f"operation {o} changes structure {ref}: ask the kernel  [P11]")
        for q, d in (f.get("queries") or {}).items():
            for a in d.get("askers") or []:
                if a in fl:
                    uses(where, a, n, f"asks {n}.{q}")
    for key, (where, spec, author) in fields.items():
        if author and author not in fl and author != "kernel":
            warn(where, f"{key}: author {author!r} is not a target feature")
        for w in L(spec.get("writers")):
            if w not in ops and w != "world_build" and not w.startswith("form:"):
                warn(where, f"{key}: writer {w!r} is not a declared operation or form")
    for where, t in tables.items():
        for c in (t.get("contributors") or []):
            if c not in fl:
                warn(where, f"contributor {c!r} is not a target feature")
        if t.get("owner") and t["owner"] not in fl:
            warn(where, f"owner {t['owner']!r} is not a target feature")

    # agreement between areas: events, steps and forms are named the same on both sides
    ev = (tables.get("tables/events.yaml") or {}).get("own_rows") or {}
    announced = collections.defaultdict(set)
    for owner, names in ev.items():
        for e in L(names):
            announced[e].add(owner)
    step_names, seed_names, answered_forms = set(), set(), collections.defaultdict(set)
    for where, f in feats.items():
        n = f.get("feature")
        for a_ in f.get("announces") or []:
            announced[a_.get("event") if isinstance(a_, dict) else a_].add(n)
        c = f.get("contributes") or {}
        step_names |= {f"{n}.{x.get('name')}" for x in c.get("steps") or [] if isinstance(x, dict)}
        seed_names |= {f"{n}.{x.get('name')}" for x in c.get("seed") or [] if isinstance(x, dict)}
        for a_ in f.get("answers_forms") or []:
            answered_forms[a_.get("form")].add(n)
    _dayf = yaml.safe_load(open(os.path.join(HERE, "day.yaml"))) if os.path.exists(os.path.join(HERE, "day.yaml")) else {}
    phases = {p.get("name") for p in _dayf.get("phases") or []}
    forms_tbl = (tables.get("tables/forms.yaml") or {})
    floor_forms = set(L(forms_tbl.get("floor_defaults")))
    for where, f in feats.items():
        n = f.get("feature")
        for r in f.get("reacts_to") or []:
            for e in re.split(r",\s*", str(r.get("event"))):
                if e not in announced:
                    warn(where, f"reacts to event {e!r}: nobody announces it")
                elif r.get("of") and r["of"] not in announced[e]:
                    warn(where, f"reacts to event {e!r} of {r['of']}, but it is announced by {sorted(announced[e])}")
        c = f.get("contributes") or {}
        for kind, pool in (("steps", step_names), ("seed", seed_names)):
            for x in c.get(kind) or []:
                if not isinstance(x, dict):
                    warn(where, f"{kind}: each is a mapping with name, what, after"); continue
                if kind == "steps" and phases and x.get("when") not in phases:
                    warn(where, f"step {x.get('name')}: `when` is {x.get('when')!r}, not one of the day's phases")
                for k in ("after", "before"):
                    for a_ in L(x.get(k)):
                        if a_ not in pool:
                            warn(where, f"{kind} {x.get('name')} {k} {a_!r}: no such {kind[:-1] if kind == 'steps' else 'seed step'}")
                        elif a_.split(".")[0] in fl and n in fl and k == "after" and fl[n] < 9 and fl[a_.split(".")[0]] > fl[n]:
                            err(where, f"step {x.get('name')} is `after` {a_}, a later layer's step: the later layer says `before`  [P1]")
        for u in f.get("uses_forms") or []:
            if u.get("form") not in answered_forms and u.get("form") not in floor_forms:
                warn(where, f"uses form {u.get('form')!r}: nobody answers it")
    dayf = yaml.safe_load(open(os.path.join(HERE, "day.yaml"))) if os.path.exists(os.path.join(HERE, "day.yaml")) else {}
    in_day = {str(x.get("step")) for ph in (dayf.get("steps") or {}).values() for x in ph or [] if isinstance(x, dict) and x.get("step")}
    for x in sorted(in_day - step_names):
        warn("day.yaml", f"step {x} is in the day's order but its feature does not declare it")
    for x in sorted(step_names - in_day):
        warn("day.yaml", f"step {x} is declared by its feature but is not in the day's order")

    # moves: everything in the engine goes somewhere, once
    got = {k: collections.defaultdict(list) for k in ("fields", "day_keys", "top_level", "modules", "tables", "verbs")}

    def lands(where, what, to):
        for t in L(to):
            t = str(t)
            if t in fields or t in links or t in fl or t in tlayer or t.startswith(MOVE_WORDS) or t.startswith("table:"):
                continue
            if t.split(".")[0] in fl and (t in ops or t in queries or t.count(".") >= 1):
                continue
            err(where, f"{what} moves to {t!r}, which is nothing in the target")
    for where, mv in moves.items():
        for kind in got:
            for k, d in (mv.get(kind) or {}).items():
                got[kind][k].append(where)
                for part in (d if isinstance(d, list) else [d]):
                    if not isinstance(part, dict) or "to" not in part:
                        err(where, f"{kind} {k}: each move is a mapping with `to`"); continue
                    lands(where, f"{kind} {k}", part["to"])
    want = {"fields": [f"{r}.{f}" for r, fs in list(inv["fields"].items()) + list(inv["nested"].items()) for f in fs],
            "day_keys": inv["today"], "top_level": inv["top"], "modules": list(inv["modules"]), "tables": list(inv["tables"]),
            "verbs": inv["verbs"]}
    cov = {}
    for kind, w in want.items():
        miss = [x for x in w if not got[kind].get(x)]
        cov[kind] = (len(w) - len(miss), len(w), miss)
        for x in w:
            if len(got[kind].get(x, [])) > 1:
                err("moves", f"{kind}: {x} is moved in more than one file ({', '.join(got[kind][x])})")
        for x in got[kind]:
            if x not in set(w):
                err("moves", f"{kind}: {x} is not in the inventory ({', '.join(got[kind][x])})")
    answered = collections.defaultdict(list)
    for where, iss in issues.items():
        for k, d in (iss.get("issues") or {}).items():
            answered[k].append(where)
            if k not in issue_ids:
                err(where, f"issue {k!r} is not one of the map's"); continue
            if d.get("status") not in STATUS:
                err(where, f"issue {k}: status {d.get('status')!r} is not one of {STATUS}")
            if d.get("status") == "resolved" and not (d.get("by") and d.get("how")):
                err(where, f"issue {k}: resolved needs `by` (a ruling R-n or a target file) and `how`")
    imiss = [k for k in issue_ids if k not in answered]
    area = sys.argv[sys.argv.index("--area") + 1] if "--area" in sys.argv else None
    if area:
        workf = yaml.safe_load(open(os.path.join(HERE, "work", f"{area}.yaml")))
        mine = lambda kind: set(re.sub(r"\s+#.*", "", x) for x in workf.get(kind) or [])
        for kind in want:
            cov[kind] = (len(mine(kind)) - len([x for x in cov[kind][2] if x in mine(kind)]), len(mine(kind)), [x for x in cov[kind][2] if x in mine(kind)])
        ii = set(i["id"] for i in workf.get("issues") or [])
        imiss = [k for k in imiss if k in ii]; itotal = len(ii)
    else:
        itotal = len(issue_ids)
    lv = collections.Counter(s.get("level") for _, s, _ in fields.values())
    print(f"target: types {len(types)}  features {len(feats)}  tables {len(tables)}  fields {len(fields)} "
          f"({', '.join(f'{k} {lv[k]}' for k in LEVELS)})  operations {len(ops)}  queries {len(queries)}")
    for kind, (a, b, miss) in cov.items():
        print(f"  moved {kind}: {a}/{b}")
        if miss and "--quiet" not in sys.argv:
            print("    without a move: " + ", ".join(miss[:40]) + (" ..." if len(miss) > 40 else ""))
    print(f"  issues answered: {itotal - len(imiss)}/{itotal}")
    if imiss and "--quiet" not in sys.argv:
        print("    unanswered: " + ", ".join(imiss[:30]) + (" ..." if len(imiss) > 30 else ""))
    if not area:
        st = collections.Counter(d.get("status") for iss in issues.values() for d in (iss.get("issues") or {}).values())
        print("  issues by status: " + ", ".join(f"{k} {v}" for k, v in st.items()))
    only = [a for a in sys.argv[1:] if a.endswith(".yaml")]
    show = lambda xs: [x for x in xs if not only or any(o in x for o in only)]
    if show(errors):
        print(f"\nerrors ({len(show(errors))}):"); [print("  " + e) for e in show(errors)]
    if show(warnings) and "--quiet" not in sys.argv:
        print(f"\nwarnings ({len(show(warnings))}):"); [print("  " + e) for e in show(warnings)]
    print(f"\n{len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
