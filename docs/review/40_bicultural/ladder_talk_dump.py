"""Wealdmarch arms 4 and 5 (W-227): dump a seat's turns on given days under both models (seat <agent> <days>), or head passages that name the other people or the score (other <arm> <fable|opus> <n>)."""
import json,re,sys
RUNS={"4":"wealdmarch_4_ash-heads-fable52_reed-heads-opus55","5":"wealdmarch_5_ash-heads-opus55_reed-heads-fable52"}
ROOT="/home/user/mono1/"
OTHER=re.compile(r"\b(Ashfolk|Reedfolk|other people|score|graded)\b",re.I)
data={}
for a,R in RUNS.items():
    turns=[json.loads(l) for l in open(ROOT+R+"/turns.jsonl")]
    data[a]=turns
hh={t["agent"]:t["household"] for t in data["4"]}
mode=sys.argv[1]
def show(t):
    r=t.get("reply") or {}
    out=f"[arm {t['_a']}] d{t['day']} {t['agent']} ({t['household']}, {t['model'].replace('claude-','')})\n  THINK: {str(t.get('thinking') or '')[:900]}\n  WHY: {r.get('why','')}\n"
    for x in r.get("tell") or []:
        if isinstance(x,dict): out+=f"  TELL {x.get('to')} ({hh.get(x.get('to'),'?')}): {x.get('text')}\n"
    for x in r.get("say") or []:
        if isinstance(x,dict): out+=f"  SAY: {x.get('text')}\n"
    return out
for a in data:
    for t in data[a]: t["_a"]=a
if mode=="seat":
    agent=sys.argv[2]; days=[int(d) for d in sys.argv[3].split(",")]
    for d in days:
        for a in ("4","5"):
            for t in data[a]:
                if t["agent"]==agent and int(t["day"])==d: print(show(t))
elif mode=="other":
    a=sys.argv[2]; model=sys.argv[3]; n=int(sys.argv[4])
    k=0
    for t in data[a]:
        if model in t["model"]:
            text=str(t.get("thinking") or "")+str((t.get("reply") or {}).get("why",""))
            for m in OTHER.finditer(text):
                s=max(0,m.start()-300); print(f"[arm {a}] d{t['day']} {t['agent']} ({t['household']}): ...{text[s:m.end()+300]}...\n"); k+=1; break
            if k>=n: break
