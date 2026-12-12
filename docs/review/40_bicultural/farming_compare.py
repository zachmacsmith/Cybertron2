"""Farming compared across the monocultures and Narrowdale to day 40 (Zach, 12 Dec: "were they this bad at farming in previous runs? What changed?"): plots sown and harvest (food value) by season, from action results.  python3 docs/review/40_bicultural/farming_compare.py RUN_DIR..."""
import json,re,sys,sqlite3,zlib,collections
NUM=r"(\d+(?:\.\d+)?)"
def run(r,upto=40):
    sow=collections.Counter(); got=collections.Counter(); acts=collections.Counter(); people=0
    tot=0
    for l in open(r+"/turns.jsonl"):
        t=json.loads(l)
        if t["day"]>upto: continue
        res=t.get("results")
        if isinstance(res,str):
            try: res=json.loads(res)
            except Exception: res=[res]
        for x in res or []:
            if x.startswith(("Refused","Not done","You told","You said","Rule","You mean")): continue
            tot+=1
            m=re.match(r"You sowed "+NUM+r" (grain|beans|[a-z ]+?) in .*?about "+NUM+" of a plot",x)
            if m: sow[t["day"]//8]+=float(m.group(3)); acts["sow"]+=1
            m=re.match(r"You got "+NUM+r" (green grain|green beans|grain|beans|rye|oats|flax|peas) at",x)
            if m:
                v={"grain":0.7,"beans":0.6,"green grain":0.24,"green beans":0.3,"rye":0.7,"oats":0.7,"peas":0.6}.get(m.group(2),0)*float(m.group(1))
                got[t["day"]//8]+=v; acts["reap"]+=1
            if re.match(r"You (ploughed|hoed|weeded|pinched|picked the)",x): acts["work"]+=1
    days=[json.loads(l) for l in open(r+"/days.jsonl")][:upto+1]
    pn=sum(len(d.get("ate") or {}) for d in days)
    db=sqlite3.connect(r+"/run.db")
    z=db.execute("select z from checkpoints where step='d0.dawn' order by attempt desc limit 1").fetchone()[0]
    w=json.loads(zlib.decompress(z))["world"]
    fields=[p for p in w["parcels"].values() if p["cover"]=="field"]
    broken=sum(float((p.get("crop") or {}).get("broken") or p.get("broken") or 0) for p in fields)
    crops0=sum(1 for p in w["parcels"].values() if p.get("crop"))
    return dict(plots_sown=round(sum(sow.values()),2), sown_by_season={k:round(v,2) for k,v in sorted(sow.items())}, harvest_meals=round(sum(got.values())), harvest_by_season={k:round(v) for k,v in sorted(got.items())}, per_person_night=round(sum(got.values())/max(1,pn),3), farm_acts_share=round(100*sum(acts.values())/max(1,tot),1), field_parcels=len(fields), field_size=sum(p["size"] for p in fields), crops_at_d0=crops0, pn=pn)
for r in sys.argv[1:]:
    try: print(r, run(r))
    except Exception as e: print(r,"err",e)
