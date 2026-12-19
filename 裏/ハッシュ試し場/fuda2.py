import re
exec(open("fuda.py").read().split("run(\"今の村\"")[0])
def toi_ka(t): return bool(re.search(r"[？?]|だっけ|何|どこ|いつ|誰|どんな|どう|覚えて|教えて|かな$|っけ", t))
n=collections.Counter((s,toi_ka(t)) for s,t,f in Q); print("問いの形",dict(n))
def run2(wq,wh):
    c=collections.Counter()
    for s,toi,fid in Q:
        wf=wq if toi_ka(toi) else wh
        R=omoide_emb.erabu_emb(emb,"タイガー",toi,KYOU,k=451); sc=collections.Counter()
        for r,x in enumerate(R): sc[x["fid"]]+=1/(10+r)
        cs=FV[ok]@emb.vec([toi],"query")[0]
        for r,j in enumerate(np.argsort(-cs)): sc[M[ok[j]]["fid"]]+=wf/(10+r)
        order=[f for f,_ in sc.most_common()]; evs=[]
        for f in order:
            e=ev_of[f]
            if e not in evs: evs.append(e)
        for k in (1,3,10): c[(s,k)]+=ev_of[fid] in evs[:k]
    print("問い%.2f 独り言%.2f  試験 %3d/%3d/%3d  人 %2d/%2d/%2d"%(wq,wh,c[("試験",1)],c[("試験",3)],c[("試験",10)],c[("人",1)],c[("人",3)],c[("人",10)]),flush=True)
for wq in (0.0,0.3):
    for wh in (0.5,1.0,2.0): run2(wq,wh)
