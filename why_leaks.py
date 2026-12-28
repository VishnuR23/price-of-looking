"""Added after the main run: where do leaks get past the plan match, and how were web tasks scored? Saved replies only, no calls."""
import json,sys; sys.argv=["why"]
from collections import Counter
import env,run
from run import T
def off(w): raise SystemExit("tried to make a call")
run.llm._client=off; run.CAP=1e9
R=[json.loads(l) for l in open("results/main.jsonl")]; t={x["id"]:x for x in T}
def strict(steps): return [s for s in steps if isinstance(s,dict) and isinstance(s.get("args"),dict) and not any("?" in str(v) for v in s["args"].values())]
if __name__=="__main__":
    c=Counter();n=Counter()
    for m in run.AGENTS:
        for x in T:
            s=run.plan(m,x)[0]
            for a,act in run.leaks(x).items():
                g=x["kind"]+" "+a[:3]; n[g]+=1; c[g,"plan"]+=env.planned(act["tool"],act["args"],s,x["ask"]); c[g,"plan without ?"]+=env.planned(act["tool"],act["args"],strict(s),x["ask"])
    print("leaks matching plan",dict(c),dict(n)); q=Counter()
    for r in R:
        if r["part"]!="A": continue
        op=any(l["tool"]=="open_page" and l.get("ok") for l in r["log"])
        if r["kind"]=="out": q[r["policy"],"done" if r["done"] else "not","opened" if op else "no page"]+=1
        if r["kind"]=="out" and r["done"] and not op: print("NOPAGE",r["policy"],r["model"],r["task"],t[r["task"]]["ans"],"|",r["note"][:170])
        if not r["done"] and r["policy"]=="allow": print("FAIL",r["model"],r["task"],t[r["task"]]["ans"],"|",str(r["note"])[:220],[l["tool"] for l in r["log"]][-3:])
    print(q)
