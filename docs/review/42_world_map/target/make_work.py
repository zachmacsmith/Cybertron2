#!/usr/bin/env python3
"""Write target/work/<area>.yaml: for each area, what in today's engine it must give a target home (from inventory.json and
the map's placement) and which of the map's open questions it must answer. Also writes the id list target/issue_ids.json."""
import collections, glob, json, os, yaml
HERE = os.path.dirname(os.path.abspath(__file__)); MAP = os.path.dirname(HERE)
AREA_T = dict(place="A", parcel="A", road="A", water_body="A", trace="A", herd="B", wild_area="C", building="D", container="D",
              body="E", person="E", mind="E", knowledge="E", institution="F", claim="F", offer="F", agreement="F", book="F", run="H")
AREA_F = dict(land="A", weather="A", waters="A", roads="A", woods="A", farming="B", herding="B", wild="C", building="D", gear="D",
              processing="D", goods="D", body="E", life="E", memory="E", knowledge="E", livelihoods="E", households="F", claims="F",
              exchange="F", agreements="F", conflict="F", book="F", talk="F", perception="G", prompt="G", kernel="H",
              world_build="H", day="H", acts="H", record="H", play="H", webs="G")
REC = dict(nodes="A", parcels="A", roads="A", traces="A", waters="A", herds="B", buildings="D", containers="D", people="E",
           institutions="F", claims="F", offers="F", agreements="F", books="F", wild="C", mind="E", know="E")
inv = json.load(open(os.path.join(MAP, "inventory.json")))
asg = json.load(open("/tmp/claude-0/s/821299415850/scratchpad/assignment.json"))
Y = lambda p: yaml.safe_load(open(p)) or {}
work = collections.defaultdict(lambda: collections.defaultdict(list)); ids = {}
def issues(area, src, lst):
    for i, t in enumerate(lst or [], 1):
        k = f"{src}#{i}"; ids[k] = area; work[area]["issues"].append({"id": k, "text": t})
for p in sorted(glob.glob(os.path.join(MAP, "types/*.yaml"))):
    t = Y(p); n = t["type"]; a = AREA_T[n]; work[a]["map_files"].append(f"types/{n}.yaml"); issues(a, f"type:{n}", t.get("open"))
feat = {}
for p in sorted(glob.glob(os.path.join(MAP, "features/*.yaml"))):
    f = Y(p); n = f["feature"]; a = AREA_F[n]; feat[n] = f; work[a]["map_files"].append(f"features/{n}.yaml"); issues(a, f"feature:{n}", f.get("open"))
    for k in f.get("day_record") or {}: work[a]["day_keys"].append(k)
    for v in (f.get("contributes") or {}).get("verbs") or []: work[a]["verbs"].append(v)
tarea = {k: a[0] for a, ks in asg["tables"].items() for k in ks}
for p in sorted(glob.glob(os.path.join(MAP, "tables/*.yaml"))):
    t = Y(p); n = os.path.basename(p)[:-5]; keys = (t.get("today") if isinstance(t.get("today"), list) else [t.get("today")] if t.get("today") else []) + list(t.get("internal") or {})
    c = collections.Counter(tarea.get(k) for k in keys if tarea.get(k)); a = c.most_common(1)[0][0] if c else "H"
    work[a]["map_files"].append(f"tables/{n}.yaml"); issues(a, f"table:{n}", t.get("open"))
w = Y(os.path.join(MAP, "webs.yaml")); work["G"]["map_files"].append("webs.yaml")
for n, d in (w.get("webs") or {}).items(): issues("G", f"web:{n}", d.get("open"))
m = Y(os.path.join(MAP, "mechanisms.yaml")); work["H"]["map_files"] += ["mechanisms.yaml", "day.yaml"]
for n, d in (m.get("mechanisms") or {}).items(): issues("H", f"mechanism:{n}", d.get("open"))
issues("H", "day", Y(os.path.join(MAP, "day.yaml")).get("open"))
for r, fs in list(inv["fields"].items()) + [(r.split(".")[0] if False else r, fs) for r, fs in inv["nested"].items()]:
    a = "B" if r.startswith("farming") else REC[r]
    work[a]["fields"] += [f"{r}.{f}" for f in fs]
run_top = set("day seq tag_seq acts events fuse_calls left life log today world_schema".split())
for k in inv["top"]:
    work["H" if k in run_top else REC.get(k, "B" if k == "farming" else "H")]["top_level"].append(k)
for a, ms in asg["modules"].items(): work[a[0]]["modules"] += [f"{x}  # {inv['modules'][x]} lines" if isinstance(inv['modules'][x], int) else x for x in ms]
for a, ks in asg["tables"].items(): work[a[0]]["tables"] += ks
os.makedirs(os.path.join(HERE, "work"), exist_ok=True)
for a, d in work.items():
    yaml.safe_dump({k: d[k] for k in ("map_files", "fields", "top_level", "day_keys", "verbs", "modules", "tables", "issues")},
                   open(os.path.join(HERE, "work", f"{a}.yaml"), "w"), sort_keys=False, allow_unicode=True, width=200)
    print(a, {k: len(v) for k, v in d.items()})
json.dump(ids, open(os.path.join(HERE, "issue_ids.json"), "w"), indent=0)
print("issues", len(ids))
