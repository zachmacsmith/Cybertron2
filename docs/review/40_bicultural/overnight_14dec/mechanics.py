"""Mechanics inventory: what each world seeds, and how often each verb and technique was used in the main runs.

Reads (read only) the run folders in /home/user/mono1 and the engine's own tables (cybertron2.engine.data, verbs, shapes, placed).
Writes mechanics.json next to this file. No model calls, no runs.

For each run:
  planned  - the acts the people chose (turns.jsonl "plan": the day's final plan), each read to (verb, technique) by a simplified copy
             of shapes.normalize (names, aliases, labels, shape faces, a verb word first);
  done     - the engine's action record (state "acts": every gather/work/make/build/tend/give/take/drive/accept the engine carried out,
             household-book fallbacks and children's ordered work included), by (verb, technique);
  refused  - result lines "Refused: <verb>[ <craft>]: ..." and "Not done: ..." (out of units), by verb and craft where named;
  failed   - "Your try at <craft> failed" (a rough or capable try that spoilt its inputs);
  journal  - run.db events by kind, changes by primitive and by the cause's verb (distinct day x actor), reply fields (offers,
             rules, tell, say, attend, note), and result phrases for acts the action record does not keep (try, partner, host,
             teach, watch, fire, travel).
Each count is also split by the actor's model (from turns.jsonl; actors with no turns: "child/none").

Per world family (first run of the family), from the day-0 checkpoint: covers, parcel resources, fittings, monuments, goods in
store, herds, crafts known (people at capable or known; rough; aware), wild kinds present, roads and tracks, settings.

Usage: python3 mechanics.py [--runs /home/user/mono1]
"""
import argparse
import collections
import json
import re
import sqlite3
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO))

from cybertron2.engine import data as D            # noqa: E402
from cybertron2.engine import verbs as V           # noqa: E402
from cybertron2.engine import shapes as SH         # noqa: E402
from cybertron2.engine import placed as PL         # noqa: E402
from cybertron2.engine import knowledge as KN      # noqa: E402

FAMILIES = {
    "Narrowdale": ["narrowdale_1_", "narrowdale_2_", "narrowdale_3_", "narrowdale_7_", "narrowdale_8_", "narrowdale_9_",
                   "narrowdale_10_"],
    "Marchwater": ["marchwater_1_", "marchwater_2_"],
    "Fallowmere (m1b)": ["m1b_"],
    "Scattering (m5)": ["m5_"],
    "mono heads (m1)": ["mono_m1_heads"],
    "mono heads (m5)": ["mono_m5_heads"],
}

TECH = D.TECHNIQUES
NAMES = {}                                                     # word -> technique (name, alias, label, titled)
for t, d in TECH.items():
    for w in [t, d.get("label", ""), *d.get("aliases", [])]:
        if w:
            NAMES.setdefault(str(w).lower(), t)
    try:
        NAMES.setdefault(KN.titled(t).lower(), t)
    except Exception:
        pass
LABELS = sorted(NAMES, key=len, reverse=True)
FACE = dict(SH.FACE)
VERBS = set(V.VERB)


def tech_of(word, verb=None):
    x = str(word or "").strip().lower()
    for pre in ("my ", "the ", "our ", "a ", "some "):
        x = x.removeprefix(pre)
    if not x:
        return None
    t = NAMES.get(x)
    if t and (verb is None or TECH[t]["verb"] == verb or verb == "gather"):
        return t
    m = PL.method_of(x)
    if m:
        return m
    if t:
        return t
    for w in LABELS:                                           # the longest craft word inside the words
        if len(w) > 3 and re.search(r"\b" + re.escape(w) + r"\b", x):
            return NAMES[w]
    return None


def resolve(a):
    """(verb, technique) for a plan act: a simplified shapes.normalize."""
    if not isinstance(a, dict):
        return ("?", None)
    do = str(a.get("do") or "").strip().lower()
    what = a.get("what") or a.get("thing") or a.get("craft") or a.get("line") or a.get("technique")
    what = str(what or "").strip().lower() if not isinstance(what, (list, dict)) else ""
    if not do:
        return ("?", None)
    if do in ("try for a child", "trying for a child", "agree trying for a child"):
        return ("try", None)
    if do in SH.SHAPES:
        faces = SH.SHAPES[do].get("faces") or {}
        if what in faces:
            v = faces[what]
            return ("travel" if v in ("go",) else v, None)
        if do == "agree":
            if a.get("offer"):
                return ("accept", None)
            fw = SH._first_word(what) if what else None
            if fw and fw[0] in faces:
                return (faces[fw[0]], tech_of(fw[1]))
            return ("agree?", tech_of(what))
        if do == "go":
            return ("travel" if a.get("to") else "sleep" if a.get("at") else "travel", None)
        if do == "force":
            return ("attack" if a.get("target") else "guard", None)
        if do == "move":
            return ("move", None)
        if do == "set":
            if str(a.get("thing") or "").lower() in ("door", "the door", "gap"):
                return ("set", "door/gap")
            return ("set", PL.method_of(what) or tech_of(what))
        if do == "tend":
            return ("tend", tech_of(what) if what in ("the smoke", "fire", "the fire", "smoke") else (PL.method_of(what) or None))
        if do == "change":
            return ("change?", None)
        t = tech_of(what, do)
        return (TECH[t]["verb"] if t else do, t)
    if do in VERBS:
        if do in ("gather", "work", "make", "build"):
            t = tech_of(what, do)
            return (do, t)
        if do == "set":
            if str(a.get("thing") or "").lower() in ("door", "the door", "gap"):
                return ("set", "door/gap")
            return ("set", PL.method_of(what) or tech_of(what))
        if do in ("teach", "learn", "watch"):
            return (do, tech_of(what))
        return (do, None)
    if do in FACE:
        return (FACE[do], None)
    if do in ("leave", "put", "drop", "hide", "put down"):
        return ("give", None)
    if do in ("say", "tell"):
        return (do, None)
    m = PL.method_of(do)
    if m:
        return ("gather", m)
    t = NAMES.get(do)
    if t:
        v = TECH[t]["verb"]
        return (v, t)
    fw = SH._first_word(do)
    if fw:
        w0, more = fw
        b = dict(a)
        b["do"] = w0
        b["what"] = more
        return resolve(b)
    t = tech_of(do)
    if t:
        return (TECH[t]["verb"], t)
    return ("?" + do, None)


REFUSED = re.compile(r"^(Refused|Not done): ([^:]+):")
FAILED = re.compile(r"^Your try at (.+?) failed")
PHRASES = {                                    # result phrases for acts the action record does not keep
    "try": re.compile(r"trying for a child"),
    "partner (chose)": re.compile(r"as your partner"),
    "host": re.compile(r"^You let .* sleep at"),
    "grant": re.compile(r"^You let .* use "),
    "teach (session)": re.compile(r"^You (spent the day )?teach"),
    "learn (session)": re.compile(r"^You (spent the day )?learn"),
    "watch (person)": re.compile(r"^You watched (?!the .*(cattle|herd|oxen))"),
    "fire (open)": re.compile(r"^You (lit|made) a fire"),
    "travel (set off)": re.compile(r"^You set off|^You will set off|^You leave"),
    "offer made": re.compile(r"^You offered O"),
    "accepted": re.compile(r"^You (took|accepted) .*offer"),
    "write": re.compile(r"^You (painted|carved|wrote)"),
    "attack": re.compile(r"^You (attacked|set upon|broke into)"),
    "guard": re.compile(r"^You (stood guard|kept watch|will stand guard|will keep watch)"),
    "claim": re.compile(r"^You claimed"),
    "join/admit": re.compile(r"^You (asked to join|took .* into|admitted)"),
    "found": re.compile(r"^You founded"),
    "meeting called": re.compile(r"^You called a meeting"),
    "meeting attended": re.compile(r"^(At the meeting|You went to the meeting|You came to the meeting)"),
    "cared for child": re.compile(r"^You looked after"),
    "noted": re.compile(r"^You noted"),
    "rule set": re.compile(r"^Rule \d+ \((yours|the household)\)"),
}


def run_dirs(root):
    out = {}
    for fam, prefixes in FAMILIES.items():
        ds = []
        for p in prefixes:
            for d in sorted(root.glob(p + "*")):
                if d.is_dir() and "aborted" not in d.name and (d / "turns.jsonl").exists():
                    ds.append(d)
        out[fam] = sorted(set(ds), key=lambda x: [int(n) if n.isdigit() else n for n in re.split(r"(\d+)", x.name)])
    return out


def checkpoint(db, last=False):
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    order = "DESC" if last else "ASC"
    row = c.execute(f"SELECT step, z FROM checkpoints ORDER BY rowid {order} LIMIT 1").fetchone()
    c.close()
    if not row:
        return (None, None)
    x = json.loads(zlib.decompress(row[1]).decode())
    return (row[0], x.get("world", x))


def model_short(m):
    m = str(m or "")
    for k in ("haiku-4-5", "haiku-5-5", "sonnet-4-5", "sonnet-5-5", "sonnet-5", "opus-5-5", "fable-5-2"):
        if k in m:
            return k.split("-")[0] + k.split("-", 1)[1].replace("-", "")
    return m or "child/none"


def count_run(d):
    turns = [json.loads(l) for l in open(d / "turns.jsonl")]
    agent_model = {}
    mc = collections.Counter()
    for t in turns:
        mc[(t["agent"], model_short(t.get("model")))] += 1
    for (a, m), n in sorted(mc.items(), key=lambda x: x[1]):
        agent_model[a] = m
    out = {"turns": len(turns), "days": sum(1 for _ in open(d / "days.jsonl")) if (d / "days.jsonl").exists() else None,
           "models": dict(collections.Counter(model_short(t.get("model")) for t in turns)),
           "planned": collections.Counter(), "planned_model": collections.defaultdict(collections.Counter),
           "refused": collections.Counter(), "notdone": collections.Counter(), "failed": collections.Counter(),
           "done": collections.Counter(), "done_model": collections.defaultdict(collections.Counter),
           "phrases": collections.Counter(), "reply_keys": collections.Counter(), "unresolved": collections.Counter()}
    for t in turns:
        m = model_short(t.get("model"))
        for a in t.get("plan") or []:
            v, tech = resolve(a)
            k = f"{v}|{tech or ''}"
            out["planned"][k] += 1
            out["planned_model"][k][m] += 1
            if v.startswith("?"):
                out["unresolved"][v] += 1
        replies = [t.get("reply")] + [w.get("reply") for w in (t.get("talk") or [])]
        for r in replies:
            if isinstance(r, dict):
                for key in ("offers", "rules", "tell", "say", "attend", "note", "fallback", "overwork", "accept"):
                    x = r.get(key)
                    if x:
                        out["reply_keys"][key] += len(x) if isinstance(x, list) else 1
        for line in t.get("results") or []:
            line = str(line)
            mm = REFUSED.match(line)
            if mm:
                head = mm.group(2).strip().lower()
                v = head.split(" ", 1)[0]
                rest = head.split(" ", 1)[1] if " " in head else ""
                tech = tech_of(rest) if rest else None
                (out["refused"] if mm.group(1) == "Refused" else out["notdone"])[f"{v}|{tech or ''}"] += 1
            mf = FAILED.match(line)
            if mf:
                out["failed"][NAMES.get(mf.group(1).lower(), mf.group(1).lower())] += 1
            for name, rx in PHRASES.items():
                if rx.search(line):
                    out["phrases"][name] += 1
    # the engine's action record, the final state
    if (d / "state.json").exists():
        s = json.load(open(d / "state.json"))
        out["final_step"] = "state.json"
    else:
        step, s = checkpoint(d / "run.db", last=True)
        out["final_step"] = step
    for a in s.get("acts") or []:
        k = f"{a.get('verb')}|{a.get('tech') or ''}"
        out["done"][k] += 1
        out["done_model"][k][agent_model.get(a.get("actor"), "child/none")] += 1
    out["final_day"] = s.get("day")
    out["agreements"] = len(s.get("agreements") or {})
    out["offers"] = len(s.get("offers") or {})
    out["claims_by_grounds"] = dict(collections.Counter((c.get("grounds") or "?") for c in (s.get("claims") or {}).values()))
    out["households_end"] = sum(1 for i in (s.get("institutions") or {}).values() if i.get("kind") == "household")
    out["buildings_end"] = len(s.get("buildings") or {})
    out["herds_end"] = len(s.get("herds") or {})
    out["books_rules"] = sum(len(b.get("rules") or []) for b in (s.get("books") or {}).values())
    # the journal
    c = sqlite3.connect(f"file:{d / 'run.db'}?mode=ro", uri=True)
    out["events"] = dict(c.execute("SELECT kind, count(*) FROM events GROUP BY kind").fetchall())
    out["primitives"] = dict(c.execute("SELECT primitive, count(*) FROM changes GROUP BY primitive").fetchall())
    cv = collections.Counter()
    seen = set()
    for day, cause in c.execute("SELECT day, cause FROM changes WHERE cause IS NOT NULL AND cause != 'null'"):
        try:
            cz = json.loads(cause) or {}
        except Exception:
            continue
        key = (day, cz.get("actor"), cz.get("verb"))
        if key not in seen:
            seen.add(key)
            cv[cz.get("verb")] += 1
    out["cause_verbs"] = dict(cv)
    c.close()
    for k in ("planned", "refused", "notdone", "failed", "done", "phrases", "reply_keys", "unresolved"):
        out[k] = dict(out[k])
    out["planned_model"] = {k: dict(v) for k, v in out["planned_model"].items()}
    out["done_model"] = {k: dict(v) for k, v in out["done_model"].items()}
    return out


def seeding(d):
    step, s = checkpoint(d / "run.db", last=False)
    spec = json.load(open(d / "run.json"))["spec"]
    covers = collections.Counter()
    res = collections.Counter()
    homes = {b.get("node") for b in s["buildings"].values() if b.get("rooms")}
    home_covers = collections.Counter()
    for pid, p in s["parcels"].items():
        covers[p["cover"]] += 1
        if p.get("node") in homes:
            home_covers[p["cover"]] += 1
        for r, x in (p.get("res") or {}).items():
            if isinstance(x, dict) and (x.get("S", 0) or x.get("K", 0) or x.get("run_K", 0)):
                res[r] += 1
                if r == "fish" and x.get("run_K"):
                    res["fish run"] += 1
        if p.get("spring"):
            res["spring:" + str(p["spring"])] += 1
        if p.get("crop"):
            res["crop standing"] += 1
    fittings = collections.Counter()
    monuments = collections.Counter()
    structures = collections.Counter()
    for b in s["buildings"].values():
        for f, n in (b.get("fittings") or {}).items():
            fittings[f] += n if isinstance(n, (int, float)) else 1
        if b.get("monument"):
            monuments[b["monument"]] += 1
        structures[b.get("structure")] += 1
    goods = collections.Counter()
    for cid, cn in s["containers"].items():
        for g, q in (cn.get("goods") or {}).items():
            if q and q > 0:
                goods[g] += q
    herds = collections.Counter()
    for h in s["herds"].values():
        for k in ("cows", "oxen", "bulls", "young"):
            herds[f"{h.get('kind')}:{k}"] += h.get(k, 0) or 0
    know = collections.defaultdict(collections.Counter)
    for person, kn in (s.get("know") or {}).items():
        for tech, r in kn.items():
            if isinstance(r, dict):
                know[tech][r.get("level")] += 1
    wild = {}
    pop = ((s.get("wild") or {}).get("state") or {}).get("pop") or {}
    for kind, xs in pop.items():
        tot = sum(x for x in xs if isinstance(x, (int, float)))
        if tot > 0.05:
            wild[kind] = round(tot, 1)
    roads = spec.get("roads") or []
    people = s.get("people") or {}
    return {
        "first_step": step, "packs": spec.get("packs"), "children": spec.get("children"), "evening": spec.get("evening"),
        "tags": spec.get("tags"), "learning": spec.get("learning"), "prompt": spec.get("prompt"), "days": spec.get("days"),
        "lifespan": spec.get("lifespan"), "customs": spec.get("customs"), "incidents": spec.get("incidents"),
        "gates": spec.get("gates"), "nodes": len(s["nodes"]), "inhabited_nodes": sorted(homes),
        "covers": dict(covers), "home_covers": dict(home_covers), "resources": dict(res),
        "fittings": dict(fittings), "monuments": dict(monuments), "structures": dict(structures),
        "goods": {g: round(q, 2) for g, q in sorted(goods.items())}, "herds": dict(herds),
        "know": {t: dict(c) for t, c in sorted(know.items())}, "wild_kinds": wild,
        "roads": len(roads), "tracks": sum(1 for r in roads if isinstance(r, list) and "track" in r[3:]),
        "people": len(people), "households": sum(1 for i in s["institutions"].values() if i.get("kind") == "household"),
        "made_by_maker": spec.get("made_by_maker"), "skills": spec.get("skills"),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="/home/user/mono1")
    ap.add_argument("--out", default=str(HERE / "mechanics.json"))
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--reaggregate", action="store_true", help="recompute the per-technique and per-verb tables from --out")
    args = ap.parse_args()
    if args.reaggregate:
        out = aggregate(json.loads(Path(args.out).read_text()))
        Path(args.out).write_text(json.dumps(out, indent=1, sort_keys=False, default=str))
        return
    root = Path(args.runs)
    fams = run_dirs(root)
    out = {"families": {}, "runs": {}, "worlds": {}, "engine": {}}
    from concurrent.futures import ProcessPoolExecutor
    jobs = {}
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for fam, ds in fams.items():
            out["families"][fam] = [d.name for d in ds]
            if ds:                                                   # a world seeded as the LLM runs were (not the 8-day bot run)
                first = next((d for d in ds if "bot" not in d.name), ds[0])
                jobs[("world", fam)] = ex.submit(seeding, first)
            for d in ds:
                jobs[("run", fam, d.name)] = ex.submit(count_run, d)
        for key, fut in jobs.items():
            res = fut.result()
            print("done", key, file=sys.stderr, flush=True)
            if key[0] == "world":
                out["worlds"][key[1]] = res
            else:
                out["runs"][key[2]] = {"family": key[1], **res}
    out["runs"] = {k: out["runs"][k] for fam in fams for k in out["families"][fam]}
    out["engine"] = {
        "verbs": list(V.VERB),
        "techniques": {t: {"verb": x["verb"], "basic": bool(x.get("basic")), "pack": x.get("pack"), "units": x.get("units"),
                           "at": x.get("at"), "inputs": x.get("inputs"), "tools": x.get("tools"), "needs": x.get("needs"),
                           "gives": x.get("gives"), "tags": x.get("tags")} for t, x in TECH.items()},
    }
    # totals by family: planned, done, refused per verb|technique, and planned by model
    tot = {}
    for fam in fams:
        rs = [r for r in out["runs"].values() if r["family"] == fam]
        agg = {k: collections.Counter() for k in ("planned", "done", "refused", "notdone", "failed", "phrases", "reply_keys",
                                                   "cause_verbs", "events", "primitives")}
        pm = collections.defaultdict(collections.Counter)
        for r in rs:
            for k in agg:
                agg[k].update(r.get(k) or {})
            for k, v in r["planned_model"].items():
                pm[k].update(v)
        tot[fam] = {k: dict(v) for k, v in agg.items()}
        tot[fam]["planned_model"] = {k: dict(v) for k, v in pm.items()}
    out["totals"] = tot
    aggregate(out)
    Path(args.out).write_text(json.dumps(out, indent=1, sort_keys=False, default=str))
    print("wrote", args.out, file=sys.stderr)


DOING = ("gather", "work", "make", "build", "set", "tend")     # acts that do a craft (teach, learn, watch name one: counted apart)


def aggregate(out):
    """Per technique and per verb, across families, from the per-family totals."""
    tot = out["totals"]
    per = {}
    for t in TECH:
        row = {"planned": 0, "done": 0, "refused": 0, "failed": 0, "lessons": 0, "by_family": {}, "planned_by_model": collections.Counter()}
        for fam, T in tot.items():
            p = sum(n for k, n in T["planned"].items() if k.split("|", 1)[1] == t and k.split("|", 1)[0] in DOING)
            ls = sum(n for k, n in T["planned"].items() if k.split("|", 1)[1] == t and k.split("|", 1)[0] in ("teach", "learn", "watch"))
            dn = sum(n for k, n in T["done"].items() if k.split("|", 1)[1] == t)
            rf = sum(n for k, n in T["refused"].items() if k.split("|", 1)[1] == t)
            fl = T["failed"].get(t, 0)
            for k, v in T["planned_model"].items():
                if k.split("|", 1)[1] == t and k.split("|", 1)[0] in DOING:
                    row["planned_by_model"].update(v)
            row["by_family"][fam] = {"planned": p, "done": dn, "refused": rf, "failed": fl, "lessons": ls}
            row["planned"] += p
            row["done"] += dn
            row["refused"] += rf
            row["failed"] += fl
            row["lessons"] += ls
        row["planned_by_model"] = dict(row["planned_by_model"])
        per[t] = row
    out["per_technique"] = per
    perv = {}
    for v in list(V.VERB) + ["agree?", "change?"]:
        row = {"planned": 0, "done": 0, "refused": 0, "by_family": {}, "planned_by_model": collections.Counter()}
        for fam, T in tot.items():
            p = sum(n for k, n in T["planned"].items() if k.split("|", 1)[0] == v)
            dn = sum(n for k, n in T["done"].items() if k.split("|", 1)[0] == v)
            rf = sum(n for k, n in T["refused"].items() if k.split("|", 1)[0] == v)
            cv = T["cause_verbs"].get(v, 0)
            for k, x in T["planned_model"].items():
                if k.split("|", 1)[0] == v:
                    row["planned_by_model"].update(x)
            row["by_family"][fam] = {"planned": p, "done": dn, "refused": rf, "state_changes_act_days": cv}
            row["planned"] += p
            row["done"] += dn
            row["refused"] += rf
        row["planned_by_model"] = dict(row["planned_by_model"])
        perv[v] = row
    out["per_verb"] = perv
    return out


if __name__ == "__main__":
    main()
