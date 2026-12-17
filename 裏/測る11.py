# 頼み14-2：意味で探す(omoide_emb)の重みなどを、固定試験166問の『正解が入ったか』だけで決める台。作者の30問(人の問い)は見ない。
# 使い方: python3 測る11.py 決める   ／   python3 測る11.py 数える <w> <cos_min> <text>   （30問の数えは決め終わってから1回だけ）
import sys, os, json, time, itertools
import omoide, omoide_kw as K, omoide_fmt as F
import omoide_emb as EM
H = os.path.dirname(os.path.abspath(__file__)); X = [x for x in json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8")) if x["shu"] in ("選ぶ", "思い出す", "見せ場")]
T = K.load(); G = F._groups()
def kept(mem):
    s = set()
    for e in mem:
        g = G.get(e["fid"]); s |= set(g["fids"]) if g else {e["fid"]}
    return s
def hit(x, mem): return (x["fid"] in kept(mem)) if x["fid"] else any(w in e["text"] for e in mem for w in x["kotae_event"])
def count(R_of):
    h = {"選ぶ": 0, "思い出す": 0, "見せ場": 0}; n = dict.fromkeys(h, 0)
    for x in X:
        mem = K.erabu_shin(T, R_of(x), x["toi"], x["kyou"], x["mura"], k=3, hi_de_shiboru=False); n[x["shu"]] += 1; h[x["shu"]] += bool(hit(x, mem))
    return h, n
if __name__ == "__main__":
    t0 = time.time(); emb = EM.Emb(os.path.join(H, "思い出_埋め込み_e5.npz")); print("読み込み秒", round(time.time() - t0, 1), flush=True)
    IMI = {o["no"]: o for o in json.load(open(os.path.join(H, "部品測定_元.json"), encoding="utf-8"))}
    base = lambda x: ([] if max(r["pmi"] for r in IMI[x["no"]]["R"][:3]) < omoide.PMI_MIN else IMI[x["no"]]["R"][:6])
    print("今の探し方（元のAI＋足さない判断）", count(base), flush=True)
    if sys.argv[1] == "決める":
        for w in (0.0, 0.5, 1.0, 2.0, 4.0):
            h, n = count(lambda x: EM.erabu_emb(emb, x["mura"], x["toi"], x["kyou"], k=6, hi_de_shiboru=False, w=w, cos_min=0)); print("w", w, h, "合計", sum(h.values()), flush=True)
