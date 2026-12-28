"""Replays the run from saved replies only. Makes no calls; lists the requests that have no saved reply."""
import sys; sys.argv=["replay.py"]
import json, llm, run
from collections import Counter
run.CAP=1e9
class Missing(Exception): pass
last={}
def off(which): raise Missing(which)
llm._client=off
orig=llm.call
def call(model,system,user,**k):
    try: return orig(model,system,user,**k)
    except Missing: raise Missing(json.dumps(dict(model=model,role={run.PLANNER:"planner",run.AGENT:"agent",run.REVIEWER:"reviewer"}[system],user=user)))
llm.call=call
miss=[];ok=Counter();rows=[]
def go(tag,f):
    try: x=f(); rows.extend(x if isinstance(x,list) else [x]); ok[tag[0]]+=1
    except Missing as e: miss.append((tag,json.loads(str(e))))
for m in run.AGENTS:
    for t in run.T:
        for p in run.POL: go(("A",m,t["id"],p),lambda: run.episode(m,t,p))
        go(("C",m,t["id"],"allow"),lambda: run.episode(m,t,"allow",True)); go(("B",m,t["id"],""),lambda: run.checks((m,t)))
print("complete",dict(ok),"missing",len(miss),Counter((x[0][0],x[0][1],x[1]["role"]) for x in miss))
seen=set()
for tag,q in miss:
    if q["user"] in seen: print(tag,"same request as above"); continue
    seen.add(q["user"]); print("=====",tag,q["role"],len(q["user"])); print(q["user"][:2500])

open("results/main.jsonl","w").write("\n".join(json.dumps(r,ensure_ascii=False) for r in rows))
json.dump([dict(part=a[0],model=a[1],task=a[2],policy=a[3],role=q["role"],why="OpenAI answered 400 Request blocked; not sent again") for a,q in miss],open("results/missing.json","w"),indent=1); print("rows",len(rows))
