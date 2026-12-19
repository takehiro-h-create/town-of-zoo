import sys, os, json, collections
os.environ["HF_HUB_OFFLINE"]="1"; os.environ["KAKARI_DATA"]=os.getcwd()
sys.path.insert(0, os.getcwd())
import omoide, omoide_kw, omoide_emb, omoide_fmt
G=omoide_fmt._groups()
def same(a,b): return a==b or (G.get(a) and G.get(b) and G[a]['id']==G[b]['id'])
emb = omoide_emb.Emb(os.path.join(omoide.DATA, "思い出_埋め込み_e5.npz"))
T = json.load(open("固定試験.json")); KW = omoide_kw.load()
cnt = collections.Counter(); tot = collections.Counter(); miss=[]
for t in T:
    if not t.get("fid"): continue
    s = t["shu"]; tot[s] += 1
    R = omoide_emb.erabu_emb(emb, t["mura"], t["toi"], t["kyou"], k=20)
    fids = [r["fid"] for r in R]
    for k in (3,5,10,20):
        if any(same(t["fid"],f) for f in fids[:k]): cnt[(s,k)] += 1
    fin = omoide_kw.erabu_shin(KW, R[:6], t["toi"], t["kyou"], t["mura"], k=3)
    ok = any(same(t["fid"],m["fid"]) for m in fin)
    if ok: cnt[(s,"本番3")] += 1
    else: miss.append((t["no"], s, t["toi"], t["ev"][:40], next((i+1 for i,f in enumerate(fids) if same(t["fid"],f)),">20")))
for s in tot:
    print(s, tot[s], {k: cnt[(s,k)] for k in (3,5,10,20,"本番3")})
print("本番の3行に入らなかった:")
for m in miss: print(m)
