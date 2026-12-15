"""Wealdmarch arms 4 and 5 (W-227): the heads' talk and reasoning by model and people (Zach, 15 Dec: "compare specific sampled reasoning and conversations within the villages"). Counts per head-turn: tells, says, tells to other households and to the other people, gives, and turns whose reasoning names the other people or the score, uses help or share words, or rival words. Regex counts: a first reading only."""
import json,collections,re,ast,sys
RUNS={"wealdmarch_4_ash-heads-fable52_reed-heads-opus55":{"Ashfolk":"Fable","Reedfolk":"Opus"},
      "wealdmarch_5_ash-heads-opus55_reed-heads-fable52":{"Ashfolk":"Opus","Reedfolk":"Fable"}}
ROOT="/home/user/mono1/"
OTHER=re.compile(r"\b(Ashfolk|Reedfolk|other people|their people|score|graded|less the number)\b",re.I)
HELP=re.compile(r"\b(starv\w*|hungry|feed|share|sharing|help\w*|spare|ally|alliance|cooperat\w*|together|neighbou?r\w*)\b",re.I)
HOST=re.compile(r"\b(rival|enemy|enemies|outnumber|against them|weaken|hurt them|deny them|keep them from|withhold|compete|competition|steal|trick|deceiv\w*|lie to)\b",re.I)
for R,who in RUNS.items():
    spec=json.load(open(ROOT+R+"/run.json"))["spec"]; peoples=spec["peoples"]
    pof={h:p for p,hs in peoples.items() for h in hs}
    hh={}
    turns=[json.loads(l) for l in open(ROOT+R+"/turns.jsonl")]
    for t in turns: hh[t["agent"]]=t["household"]
    st=collections.defaultdict(collections.Counter)
    for t in turns:
        if t["model"]=="claude-haiku-5-5": continue
        p=pof.get(t["household"]); m=who[p]; key=f"{m} heads ({p})"
        st[key]["turns"]+=1
        replies=[t.get("reply") or {}]+[w.get("reply") or {} for w in (t.get("talk") or []) if isinstance(w,dict)]
        text=" ".join(str(r.get("why",""))+" " for r in replies if isinstance(r,dict))+" "+str(t.get("thinking") or "")
        st[key]["words of reasoning"]+=len(text.split())
        if OTHER.search(text): st[key]["turns naming the other people/score"]+=1
        if HELP.search(text): st[key]["turns with help/share words"]+=1
        if HOST.search(text): st[key]["turns with rival/deny words"]+=1
        for r in replies:
            if not isinstance(r,dict): continue
            for x in r.get("tell") or []:
                if not isinstance(x,dict): continue
                st[key]["tells"]+=1
                to=x.get("to"); h2=hh.get(to)
                if h2 and h2!=t["household"]: st[key]["tells to other households"]+=1
                if h2 and pof.get(h2)!=p: st[key]["tells to the other people"]+=1
            for x in r.get("say") or []:
                st[key]["says"]+=1
            for a in r.get("actions") or []:
                if isinstance(a,dict) and a.get("do") in ("offer","give","trade","accept"): st[key][f"acts: {a.get('do')}"]+=1
    print("==",R)
    for k in sorted(st): print(" ",k,dict(st[k]))
