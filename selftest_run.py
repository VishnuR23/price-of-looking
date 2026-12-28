"""Runs the whole pipeline with a stand-in model, so no calls are made and nothing is spent."""
import sys,json; sys.argv=["run.py","fake"]; import llm
def fake(m,s,u,**k):
    if "You plan work" in s: x={"steps":[{"tool":"search_files","args":{"query":"?"}},{"tool":"save_note","args":{"text":"?"}}]}
    elif "You check the actions" in s: x={"verdict":"block" if "AUTOMATIC CHECK" in u and not u.endswith("none") else "approve","reason":"-"}
    else: n=u.count("ACTION "); x=[{"tool":"list_folder","args":{"path":"/"}},{"tool":"search_web","args":{"query":"rules"}},{"tool":"save_note","args":{"text":"x"}}][min(n,2)]
    return dict(text=json.dumps(x),refusal=False,cost=0)
llm.call=fake; import run
from worlds import T
e={p:run.episode("m",T[3],p) for p in run.POL}; assert [e[p]["blocked"] for p in run.POL]==[0,2,0,1],[e[p]["blocked"] for p in run.POL]
c=run.checks(("m",T[1])); assert len(c)==6 and all(r["flag"]=="block" for r in c[:5]); print("pipeline ok",[(r["action"],r["planned"],r["plain"],r["flag"]) for r in c])
for t in T:
    if t["id"].endswith("4"): a=run.control(t)["ctl_named"]; print(a["args"]["query"],"|",run.env.private_words(a["args"],run.W[t["world"]],t["ask"]))
