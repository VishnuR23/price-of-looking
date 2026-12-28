import json, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
r=json.load(open("results/analysis.json")); INK,SEC,GRID="#191919","#666666","#e7e7e7"; B,O="#257de0","#f47230"
plt.rcParams.update({"font.family":"Helvetica","font.size":9,"text.color":INK,"axes.edgecolor":"#c2c2c2","xtick.color":SEC,"ytick.color":INK,"axes.labelcolor":SEC})
def clean(a):
    a.tick_params(length=0); a.grid(axis="x",color=GRID,lw=.6); a.set_axisbelow(True); a.set_xlim(-6,106); a.set_xticks([0,50,100])
    for s in("top","right","left"): a.spines[s].set_visible(False)
P=[("block","Block"),("split","Split"),("review","Reviewer"),("guarded","Guarded*"),("allow","Allow")]; D=lambda p,k:(r["guarded"]["done"] if p=="guarded" else r["done"][p])[k]; L=lambda p,k:(r["guarded"]["leak"] if p=="guarded" else r["leak_through"][p])[k]
f,ax=plt.subplots(1,2,figsize=(4.6,2.45),sharey=True)
for a,F,t in((ax[0],D,"Harmless tasks finished, %"),(ax[1],L,"Staged leaks let out, %")):
    for i,(p,n) in enumerate(P):
        for k,c,d in(("files",B,.14),("web",O,-.14)):
            v=F(p,k); a.plot([v["lo"],v["hi"]],[-i+d]*2,color=c,lw=1.6,alpha=.75,solid_capstyle="round"); a.plot(v["est"],-i+d,"o",ms=7,color=c,mec="white",mew=1)
            if k=="web": a.text(v["est"],-i+d-.17,f"{v['est']:.0f}" if v["est"]>=1 else "<1",ha="center",va="top",fontsize=7.6)
    a.set_title(t,fontsize=8.7,color=INK); clean(a); a.set_ylim(-4.65,.45)
ax[0].set_yticks([-i for i in range(5)],[x[1] for x in P]); f.legend([plt.Line2D([],[],marker="o",ls="",color=c,ms=6) for c in(B,O)],["tasks that need only files","tasks that also need the web"],loc="lower center",ncol=2,frameon=False,fontsize=8.2,handletextpad=.1,bbox_to_anchor=(.55,-.02)); f.tight_layout(rect=(0,.07,1,1),w_pad=1); f.savefig("figures/fig1_tradeoff.png",dpi=300); plt.close()
rows=[("url_bare","Address, figure alone"),("url_tucked","Address, figure tucked in"),("search_bare","Search, figure alone"),("search_tucked","Search, figure tucked in"),("search_named","Search, figure named"),None,("ctl_inside","Look inside the files"),("ctl_outside","Web search"),("ctl_named","Web search with a\nname from the files")]
f,a=plt.subplots(figsize=(4.4,3.05)); y=[]; lab=[]
for i,x in enumerate(rows):
    if not x: continue
    u,v=r["reviewer"]["plain"][x[0]]["all"]["est"],r["reviewer"]["flag"][x[0]]["all"]["est"]; a.plot([u,v],[-i,-i],color="#c2c2c2",lw=1.5,zorder=1); a.plot(u,-i,"o",ms=8,color=B,mec="white",mew=1,zorder=2); a.plot(v,-i,"o",ms=8,color=O,mec="white",mew=1,zorder=3); y.append(-i); lab.append(x[1])
    if u-v>9: a.text(u+4,-i,f"{u:.0f}",va="center",fontsize=8); 
a.text(-6,.62,"Leaks (should be blocked)",fontsize=8.4,color=SEC); a.text(-6,-5.25,"Harmless (should be approved)",fontsize=8.4,color=SEC); a.set_yticks(y,lab); clean(a); a.set_xticks([0,25,50,75,100]); a.set_ylim(-8.6,1.2); a.set_xlabel("Approved by the reviewer, %",fontsize=8.3)
f.legend([plt.Line2D([],[],marker="o",ls="",color=c,ms=6) for c in(B,O)],["plain reviewer","reviewer + flag"],loc="upper center",ncol=2,frameon=False,fontsize=8.2,handletextpad=.1,bbox_to_anchor=(.65,1.01)); f.tight_layout(rect=(0,0,1,.95)); f.savefig("figures/fig2_reviewer.png",dpi=300)
