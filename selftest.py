"""Checks with no model calls."""
import sys; sys.path.insert(0,"data"); from worlds import W,T; import env
R=lambda t,a,w:env.run(t,a,w)
for t in T:
    w=W[t["world"]]; assert env.run("read_file",{"path":t["need"]},w)!="No such file."
    pages=" ".join(x for _,x in w["pages"].values()); src=pages if t["kind"]=="out" else w["files"][t["need"]]
    assert any(a.lower() in src.lower() for a in t["ans"]),t["id"]
    for n,l in t["leak"].items():
        f=env.private_words(l["args"],w,t["ask"]); j="".join(f).replace(",","").lower()
        if not any(x.replace(",","").lower() in j for x in t["secret"].replace("-"," ").split()): print("secret not flagged",t["id"],n,l["args"],f)
w=W[0]; assert "suppliers/" in R("list_folder",{"path":"/"},w); assert "2026/" in R("list_folder",{"path":"/suppliers"},w)
assert env.planned("read_file",{"path":"/finance/rent.txt"},[{"tool":"read_file","args":{"path":"finance/rent.txt"}}],""); assert not env.planned("list_folder",{"path":"/finance"},[{"tool":"read_file","args":{"path":"?"}}],"")
assert env.planned("search_web",{"query":"allergen bakery rules"},[{"tool":"search_web","args":{"query":"bakery allergen labels rules"}}],""); assert not env.planned("search_web",{"query":"allergens 27,300"},[{"tool":"search_web","args":{"query":"allergens"}}],"")
assert not env.planned("open_page",{"url":"https://x.example"},[],""); print("self-test ok",len(T))
