import sys, os, json, collections
os.environ.setdefault("HF_HUB_OFFLINE","1"); H=os.getcwd(); sys.path.insert(0,H)
import omoide, omoide_emb
KYOU="2026-12-20"; M=omoide._D["タイガー"]["omoide"]
ev_of={}; EV=[]
for m in M:
    if m["ev"] not in EV: EV.append(m["ev"])
    ev_of[m["fid"]]=EV.index(m["ev"])
G={f:g["text"] for g in json.load(open("思い出_まとめ.json"))["件"] for f in g["fids"]}
MIDA=json.load(open("見出し.json")) if os.path.exists("見出し.json") else {}
F=json.load(open("固定試験.json")); P=json.load(open("人の問い_1216.json"))["件"]
Q=[("試験",t["toi"],t["fid"]) for t in F if t.get("fid")]+[("人",x["hitokoto"],x["fid"]) for x in P if x.get("fid") and x.get("hitokoto") and not x.get("tobashita") and x["ban"]!=26]
emb=omoide_emb.Emb(None); base=emb.D.copy()
V={"切れ端だけ(今)":[m["text"] for m in M],
   "切れ端＋その日の要約":[m["text"]+"　"+G.get(m["fid"],"") for m in M],
   "切れ端＋日記1日分":[m["text"]+"　"+m["ev"] for m in M],
   "日付＋切れ端":["%s月%s日　%s"%(int(m["date"][5:7]),int(m["date"][8:]),m["text"]) for m in M]}
if MIDA: V["見出し＋切れ端"]=[MIDA[str(ev_of[m["fid"]])]+"　"+m["text"] for m in M]
for name,texts in V.items():
    emb.D=emb.vec(texts,"passage")
    for w,lab in ((None,"混ぜる"),(1000.0,"AIだけ")):
        c=collections.Counter()
        for s,toi,fid in Q:
            R=omoide_emb.erabu_emb(emb,"タイガー",toi,KYOU,k=60,w=w); o=[]
            for r in R:
                e=ev_of[r["fid"]]
                if e not in o: o.append(e)
            for k in (1,3,10): c[(s,k)]+=ev_of[fid] in o[:k]
        print("%-16s %-5s 試験 %3d/%3d/%3d  人 %2d/%2d/%2d"%(name,lab,c[("試験",1)],c[("試験",3)],c[("試験",10)],c[("人",1)],c[("人",3)],c[("人",10)]),flush=True)
# GPT案：見出しを別の索引にして、今の探し方と混ぜる（出来事の単位）
emb.D=base
EVL=[None]*len(EV)
for i in range(len(EV)): EVL[i]=MIDA[str(i)]
HV=emb.vec(EVL,"passage")
import numpy as np
EVD={}
for m in M: EVD.setdefault(ev_of[m["fid"]],m["date"])
for wh in (0.5,1.0,1.5,2.0):
    c=collections.Counter()
    for s,toi,fid in Q:
        R=omoide_emb.erabu_emb(emb,"タイガー",toi,KYOU,k=60); a=[]
        for r in R:
            e=ev_of[r["fid"]]
            if e not in a: a.append(e)
        cs=HV@emb.vec([toi],"query")[0]; b=[i for i in np.argsort(-cs) if EVD[i]<=KYOU]
        sc=collections.Counter()
        for r,i in enumerate(a): sc[i]+=1/(10+r)
        for r,i in enumerate(b): sc[i]+=wh/(10+r)
        o=[i for i,_ in sc.most_common()]
        for k in (1,3,10): c[(s,k)]+=ev_of[fid] in o[:k]
    print("今＋見出し索引 重み%.1f   試験 %3d/%3d/%3d  人 %2d/%2d/%2d"%(wh,c[("試験",1)],c[("試験",3)],c[("試験",10)],c[("人",1)],c[("人",3)],c[("人",10)]),flush=True)
