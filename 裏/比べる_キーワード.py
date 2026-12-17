# ①キーワードだけ ②キーワード＋今の意味で選ぶ部品 ③今の部品だけ を、固定試験の「正しい思い出が入った数」で比べる。鍛えたAIの合否は見ない。
# ③と②の補充に使う「意味で選ぶ部品」の結果は 部品測定_元.json（試す_部品.py が元のAIで全問に当てた物・足さない判断は下で同じ式で掛ける）。
import json, os, sys
import omoide, omoide_kw as K
H = os.path.dirname(os.path.abspath(__file__))
T = K.load(); X = json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8"))
IMI = {(o["no"]): o for o in json.load(open(os.path.join(H, "部品測定_元.json"), encoding="utf-8"))}
def imi_list(x, k):
    R = IMI[x["no"]]["R"]
    if max(r["pmi"] for r in R[:3]) < omoide.PMI_MIN: return []      # 足さない判断（本番設定と同じ）
    return R[:k]
def hit(x, R): return any((r["fid"] == x["fid"]) if x["fid"] else any(w in r["text"] for w in x["kotae_event"]) for r in R)
res = {}
for k in (1, 3, 5):
    for shu in ("選ぶ", "思い出す", "知らない", "個性"):
        S = [x for x in X if x["shu"] == shu]
        A = [omoide_kw_R for omoide_kw_R in (K.erabu_kw(T, x["toi"], x["kyou"], k=k, hi_de_shiboru=False) for x in S)]
        B = [K.erabu_kw_imi(T, imi_list(x, k), x["toi"], x["kyou"], k=k, hi_de_shiboru=False) for x in S]
        C = [imi_list(x, k) for x in S]
        D = [(lambda I, Kw: (I + [m for m in Kw if not any(m['fid'] == i['fid'] for i in I)])[:k])(imi_list(x, k), K.erabu_kw(T, x['toi'], x['kyou'], k=k, hi_de_shiboru=False)) for x in S]
        if shu in ("選ぶ", "思い出す"):
            res[(k, shu)] = tuple(sum(hit(x, R) for x, R in zip(S, L)) for L in (A, B, C, D)) + (len(S),)
        else:
            res[(k, shu)] = tuple(sum(1 for R in L if R) for L in (A, B, C, D)) + (len(S),)
print("件数k | 分類 | ①キーワードだけ | ②キーワード＋今の部品 | ③今の部品だけ | ②'今の部品を先・足りなければキーワードで補う | 問い数   （選ぶ・思い出す＝正しい思い出が入った数／知らない・個性＝余計な思い出を足した問いの数）")
for (k, shu), v in res.items(): print(k, shu, *v)
# 試験の一言が表に入っていないか
terms = [w for e in T["件"] for w in e["keywords"] + e["iikae"]]; tois = [x["toi"] for x in X]
print("表の語", len(terms), "／試験の一言と一字一句同じ語", sum(1 for w in terms if w in set(tois)),
      "／試験の一言（6字以上）を丸ごと含む語", sum(1 for w in terms for t in tois if len(t) >= 6 and t in w),
      "／試験の一言のうち、表の語を2つ以上含む数", sum(1 for t in tois if sum(1 for w in set(terms) if w in t) >= 2))
json.dump({"%d_%s" % k: v for k, v in res.items()}, open(os.path.join(H, "比べる_キーワード_結果.json"), "w"), ensure_ascii=False)
