# 新しい選ぶ部品を、固定試験の全問に当てて「正しい思い出が入った数」を数える（鍛えたAIの合否は見ない）。
# 使い方: python 試す_部品.py モデル 出力.json   ／ 並べ替え後の上位 k=1,3,5 と、強さの値を残す
import sys, json, os
from mlx_lm import load
import omoide
H = os.path.dirname(os.path.abspath(__file__))
m, t = load(sys.argv[1]); imi = omoide.Imi(m, t, os.path.join(H, "思い出_埋め込み_%s.npz" % os.path.basename(sys.argv[1].rstrip("/")).replace("Qwen3.5-4B", "元")))
T = json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8")); out = []
for x in T:
    R = omoide.erabu_imi(imi, x["mura"], x["toi"], x["kyou"], k=5, hi_de_shiboru=False, detail=True, abstain=False)
    hit = lambda r: (r["fid"] == x["fid"]) if x["fid"] else any(k in r["text"] for k in x["kotae_event"])
    out.append(dict(no=x["no"], shu=x["shu"], toi=x["toi"], R=R, hit=[bool(hit(r)) for r in R]))
    if len(out) % 20 == 0: print(len(out), flush=True)
json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)
for shu in ("思い出す", "選ぶ"):
    X = [o for o in out if o["shu"] == shu]
    print(shu, len(X), {k: sum(any(o["hit"][:k]) for o in X) for k in (1, 3, 5)})
