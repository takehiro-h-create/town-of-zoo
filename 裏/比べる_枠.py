# 頼み5：2語以上当たった出来事への「枠」(waku) を 0/1/2 で比べる。入った数が下がらないことを確かめる（②'・k=3）。
import json, os, omoide, omoide_kw as K
H = os.path.dirname(os.path.abspath(__file__))
T = K.load(); X = json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8"))
IMI = {o["no"]: o for o in json.load(open(os.path.join(H, "部品測定_元.json"), encoding="utf-8"))}
def imi_list(x, k):
    R = IMI[x["no"]]["R"]
    return [] if max(r["pmi"] for r in R[:3]) < omoide.PMI_MIN else R[:k]
def hit(x, R): return any((r["fid"] == x["fid"]) if x["fid"] else any(w in r["text"] for w in x["kotae_event"]) for r in R)
for w in (0, 1, 2):
    out = []
    for shu in ("選ぶ", "思い出す", "知らない", "個性"):
        S = [x for x in X if x["shu"] == shu]
        L = [K.erabu_2dash(T, imi_list(x, 3), x["toi"], x["kyou"], k=3, hi_de_shiboru=False, waku=w) for x in S]
        out.append((shu, sum(hit(x, R) for x, R in zip(S, L)) if shu in ("選ぶ", "思い出す") else sum(1 for R in L if R), len(S)))
    print("枠", w, out)
print("--- 枠0→2で変わった問い")
for x in X:
    if x["shu"] not in ("選ぶ", "思い出す"): continue
    a = K.erabu_2dash(T, imi_list(x, 3), x["toi"], x["kyou"], k=3, hi_de_shiboru=False, waku=0)
    b = K.erabu_2dash(T, imi_list(x, 3), x["toi"], x["kyou"], k=3, hi_de_shiboru=False, waku=2)
    if hit(x, a) != hit(x, b): print(x["no"], x["shu"], x["toi"], "枠0", hit(x, a), "枠2", hit(x, b), [r["text"] for r in b])
