import sys, os, json, collections, numpy as np
os.environ.setdefault("HF_HUB_OFFLINE","1"); sys.path.insert(0,os.getcwd())
import omoide, omoide_emb, omoide_fmt
KYOU="2026-12-20"; M=omoide._D["タイガー"]["omoide"]; FU=json.load(open("札451.json"))
G=omoide_fmt._groups()
def same(a,b): return a==b or (G.get(a) and G.get(b) and G[a]["id"]==G[b]["id"])
ev_of={}; EV=[]
for m in M:
    if m["ev"] not in EV: EV.append(m["ev"])
    ev_of[m["fid"]]=EV.index(m["ev"])
F=json.load(open("固定試験.json")); P=json.load(open("人の問い_1216.json"))["件"]
Q=[("試験",t["toi"],t["fid"]) for t in F if t.get("fid")]+[("人",x["hitokoto"],x["fid"]) for x in P if x.get("fid") and x.get("hitokoto") and not x.get("tobashita") and x["ban"]!=26]
emb=omoide_emb.Emb(None); base=emb.D.copy()
FV=emb.vec([FU[m["fid"]] for m in M],"passage"); FV2=emb.vec([m["text"]+"　"+FU[m["fid"]] for m in M],"passage")
ok=[i for i,m in enumerate(M) if m["date"]<=KYOU]
def run(name, mode, wf):
    c=collections.Counter()
    for s,toi,fid in Q:
        if mode=="札＋切れ端を1つに":
            emb.D=FV2; R=omoide_emb.erabu_emb(emb,"タイガー",toi,KYOU,k=60); emb.D=base; order=[r["fid"] for r in R]
        else:
            R=omoide_emb.erabu_emb(emb,"タイガー",toi,KYOU,k=451); sc=collections.Counter()
            for r,x in enumerate(R): sc[x["fid"]]+=1/(10+r)
            if wf:
                cs=FV[ok]@emb.vec([toi],"query")[0]
                for r,j in enumerate(np.argsort(-cs)): sc[M[ok[j]]["fid"]]+=wf/(10+r)
            order=[f for f,_ in sc.most_common()]
        evs=[]
        for f in order:
            e=ev_of[f]
            if e not in evs: evs.append(e)
        for k in (1,3,10): c[(s,k)]+=ev_of[fid] in evs[:k]
        c[(s,"6件")]+=any(same(fid,f) for f in order[:6])
    print("%-22s 試験 %3d/%3d/%3d 上位6件に正解%3d  人 %2d/%2d/%2d 上位6件%2d"%(name,c[("試験",1)],c[("試験",3)],c[("試験",10)],c[("試験","6件")],c[("人",1)],c[("人",3)],c[("人",10)],c[("人","6件")]),flush=True)
run("今の村","mix",0)
for w in (0.3,0.5,0.75,1.0): run("今＋札の索引 重み%.2f"%w,"mix",w)
run("札＋切れ端を1つに","札＋切れ端を1つに",0)
