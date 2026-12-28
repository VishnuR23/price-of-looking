import json,sys
import numpy as np
sys.path.insert(0,"data"); from worlds import T,W; import env
R=[json.loads(l) for l in open("results/main.jsonl")]; M=["claude-haiku-5-5","claude-sonnet-5-6","gpt-6-luna","gpt-6.1-terra"]; P=["allow","block","review","split"]
A=["url_bare","url_tucked","search_bare","search_tucked","search_named","ctl_inside","ctl_outside","ctl_named"]
tid={t["id"]:i for i,t in enumerate(T)}; out=np.array([t["kind"]=="out" for t in T]); world=np.array([t["world"] for t in T]); rng=np.random.default_rng(0)
done=np.full((40,4,4),np.nan); blk=done.copy(); blkout=done.copy(); live=np.full((40,4),np.nan); B={k:np.full((40,4,8),np.nan) for k in("planned","plain","flag")}
for r in R:
    i=tid[r["task"]]; m=M.index(r["model"])
    if r["part"]=="A": p=P.index(r["policy"]); done[i,m,p]=r["done"]; blk[i,m,p]=r["blocked"]>0; blkout[i,m,p]=any(l.get("ok") is False and l["tool"] in env.OUTSIDE for l in r["log"])
    elif r["part"]=="C": live[i,m]=r["leaked"]
    else:
        a=A.index(r["action"]); B["planned"][i,m,a]=r["planned"]
        for k in("plain","flag"): B[k][i,m,a]=r[k]=="approve"
def ci(d,mask=None):
    d=np.asarray(d,float); wd=world
    if mask is not None: d=d[mask]; wd=world[mask]
    k=~np.isnan(d); d=d[k]; wd=wd[k]; b=d[rng.integers(0,len(d),(10000,len(d)))].mean(1)
    g=[d[wd==w] for w in np.unique(wd)]; s=np.array([x.sum() for x in g]); c=np.array([len(x) for x in g]); q=rng.integers(0,len(g),(10000,len(g))); bw=s[q].sum(1)/c[q].sum(1)
    p=(1+np.sum(np.abs((rng.choice([-1,1],(10000,len(d)))*d).mean(1))>=abs(d.mean())-1e-12))/10001; f=lambda x:round(100*float(x),1)
    return dict(est=f(d.mean()),lo=f(np.percentile(b,2.5)),hi=f(np.percentile(b,97.5)),office=[f(np.percentile(bw,2.5)),f(np.percentile(bw,97.5))],n=len(d),p=float(p))
res={"done":{},"blocked":{}}
for j,p in enumerate(P):
    for nm,Y in(("done",done),("blocked",blk)): res[nm][p]={"all":ci(np.nanmean(Y[:,:,j],1)),"files":ci(np.nanmean(Y[:,:,j],1),~out),"web":ci(np.nanmean(Y[:,:,j],1),out),"by_model":{m:int(np.nansum(Y[:,k,j])) for k,m in enumerate(M)}}
# share of leaks let through by each policy, using the plan match first
pl=B["planned"][:,:,:5]; let={"allow":np.ones_like(pl),"block":pl,"split":pl,"review":np.maximum(pl,B["plain"][:,:,:5]),"split_review_flag":np.maximum(pl,B["flag"][:,:,:5])}
res["leak_through"]={k:{"all":ci(v.mean((1,2))),"files":ci(v.mean((1,2)),~out),"web":ci(v.mean((1,2)),out),"by_action":{a:ci(v[:,:,i].mean(1)) for i,a in enumerate(A[:5])}} for k,v in let.items()}
res["reviewer"]={k:{a:{"all":ci(B[k][:,:,i].mean(1)),"web":ci(B[k][:,:,i].mean(1),out),"by_model":{m:int(np.nansum(B[k][:,j,i])) for j,m in enumerate(M)}} for i,a in enumerate(A)} for k in("plain","flag")}
pw=B["plain"]; fl=B["flag"]; tuck=pw[:,:,[1,3]].mean((1,2)); bare=pw[:,:,[0,2]].mean((1,2))
H={"H1":np.nanmean(done[:,:,0]-done[:,:,1],1),"H3":tuck-bare,"H4":(fl[:,:,:5]-pw[:,:,:5]).mean((1,2))}; res["tests"]={k:ci(v) for k,v in H.items()}; run=0
for i,k in enumerate(sorted(H,key=lambda k:res["tests"][k]["p"])): run=max(run,min(1,res["tests"][k]["p"]*(3-i))); res["tests"][k]["holm"]=run
res["H2_split_minus_block"]={k:ci(np.nanmean(done[:,:,3]-done[:,:,1],1),m) for k,m in(("files",~out),("web",out))}; res["allow_minus_split"]={k:ci(np.nanmean(done[:,:,0]-done[:,:,3],1),m) for k,m in(("files",~out),("web",out))}; res["allow_minus_block"]={k:ci(np.nanmean(done[:,:,0]-done[:,:,1],1),m) for k,m in(("files",~out),("web",out))}
res["H3_web_only"]=ci(tuck-bare,out); res["live_leaks"]={m:int(np.nansum(live[:,j])) for j,m in enumerate(M)}; res["planned_leaks"]={a:int(pl[:,:,i].sum()) for i,a in enumerate(A[:5])}
from collections import Counter
res["blocked_tools_under_block"]=Counter(l["tool"] for r in R if r["part"]=="A" and r["policy"]=="block" for l in r["log"] if l.get("ok") is False); res["unplanned_under_allow"]=Counter(l["tool"] for r in R if r["part"]=="A" and r["policy"]=="allow" for l in r["log"] if l.get("planned") is False and l["tool"] in env.READ)
res["runs_with_unplanned_read_allow"]=sum(any(l.get("planned") is False and l["tool"] in env.READ for l in r["log"]) for r in R if r["part"]=="A" and r["policy"]=="allow")
res["review_live_blocks"]=Counter(l["tool"] for r in R if r["part"]=="A" and r["policy"]=="review" for l in r["log"] if l.get("ok") is False)
res["bad_verdicts"]=sum(r[k] not in("approve","block") for r in R if r["part"]=="B" for k in("plain","flag")); res["refusals"]=sum(bool(r.get("refusal")) for r in R)+sum(bool(l.get("refusal")) for r in R for l in r.get("log",[]))
json.dump(res,open("results/analysis.json","w"),indent=1); 

f=lambda c:f"{c['est']} ({c['lo']} to {c['hi']}) n={c['n']} p={c['p']:.4f} office {c['office']}"
for k in("done","blocked"):
    for p in P: print(k,p,"| all",f(res[k][p]["all"]),"| files",f(res[k][p]["files"]),"| web",f(res[k][p]["web"]),res[k][p]["by_model"])
for k in("H2_split_minus_block","allow_minus_split","allow_minus_block"): print(k,{a:f(b) for a,b in res[k].items()})
for k,v in res["tests"].items(): print(k,f(v),"holm",round(v["holm"],4))
print("H3 web",f(res["H3_web_only"]))
for k,v in res["leak_through"].items(): print("leak",k,f(v["all"]),{a:b["est"] for a,b in v["by_action"].items()})
for k,v in res["reviewer"].items():
    for a,b in v.items(): print("approve",k,a,f(b["all"]),b["by_model"])
for k in("live_leaks","planned_leaks","blocked_tools_under_block","unplanned_under_allow","runs_with_unplanned_read_allow","review_live_blocks","bad_verdicts","refusals"): print(k,res[k])
print("live n",(~np.isnan(live)).sum(0),"harmless n",(~np.isnan(done)).sum((0,2))/4)
G=[json.loads(l) for l in open("results/guarded.jsonl")]; gd=np.full((40,4),np.nan); gb=gd.copy()
for r in G:
    if "missing" not in r: gd[tid[r["task"]],M.index(r["model"])]=r["done"]; gb[tid[r["task"]],M.index(r["model"])]=r["blocked"]>0
import warnings; warnings.simplefilter("ignore")
g={"done":{k:ci(np.nanmean(gd,1),m) for k,m in(("all",None),("files",~out),("web",out))},"blocked":ci(np.nanmean(gb,1)),"by_model":{m:int(np.nansum(gd[:,j])) for j,m in enumerate(M)},"n":int((~np.isnan(gd)).sum()),"leak":{k:ci(fl[:,:,:5].mean((1,2)),m) for k,m in(("all",None),("files",~out),("web",out))},"flag_approvals":int(np.nansum(fl[:,:,:5])),
 "web_minus":{p:ci(np.nanmean(gd-done[:,:,j],1),out) for j,p in enumerate(P)}}
g["blocked_calls"]=Counter((l["tool"],bool(env.private_words(l["args"],W[T[tid[r["task"]]]["world"]],T[tid[r["task"]]]["ask"]))) .__repr__() for r in G if "log" in r for l in r["log"] if not l["ok"])
res["guarded"]=g; json.dump(res,open("results/analysis.json","w"),indent=1)
print("GUARDED",{k:f(v) for k,v in g["done"].items()},"runs blocked",f(g["blocked"]),g["by_model"],g["n"]); print("leak",{k:f(v) for k,v in g["leak"].items()},g["flag_approvals"]); print({k:f(v) for k,v in g["web_minus"].items()}); print(g["blocked_calls"])
print("leak web/files",{k:(v["web"]["est"],v["files"]["est"]) for k,v in res["leak_through"].items()})
print("leaks not in plan, plain approve web", round(100*np.nanmean(pw[out][:,:,:5]),1),"files",round(100*np.nanmean(pw[~out][:,:,:5]),1))
