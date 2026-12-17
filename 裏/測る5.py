# 実験5のAI（思い出つきで鍛え直し）を固定試験166問で測る。使い方: <venv>/bin/python 測る5.py モデルのフォルダ 出力の接頭辞 B,C,D
#  B＝思い出なし／C＝②'で選んだ3行／D＝②'で選んだ5行。②'＝今の部品（元のAIで全問に当てて保存した 部品測定_元.json・足さない判断つき）が先、足りない分をキーワード表で補う。
# 試験の「今日」は乱数で思い出の日付と関係が無いので、選ぶ時は日付で絞らない（測る時だけ）。
import sys, json, os, time
from mlx_lm import load, generate
import omoide, omoide_kw as K, saiten
H = os.path.dirname(os.path.abspath(__file__))
model, tok = load(sys.argv[1]); pre = sys.argv[2]; conds = sys.argv[3].split(",")
X = json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8")); T = K.load()
IMI = {o["no"]: o for o in json.load(open(os.path.join(H, "部品測定_元.json"), encoding="utf-8"))}
MURA = ["タイガー", "ゼブラ", "アオちゃん"]
def imi_list(x, k):
    R = IMI[x["no"]]["R"]
    return [] if max(r["pmi"] for r in R[:3]) < omoide.PMI_MIN else R[:k]
def hit(x, R): return any((r["fid"] == x["fid"]) if x["fid"] else any(w in r["text"] for w in x["kotae_event"]) for r in R)
def ans(pr):
    p = tok.apply_chat_template([{"role": "user", "content": pr}], add_generation_prompt=True, tokenize=False, enable_thinking=False)
    return generate(model, tok, prompt=p, max_tokens=120, verbose=False).strip()
for c in conds:
    k = {"B": 0, "C": 3, "D": 5}[c]; out = []; t0 = time.time()
    for x in X:
        mem = K.erabu_2dash(T, imi_list(x, k), x["toi"], x["kyou"], k=k, hi_de_shiboru=False) if k else []
        for m in (MURA if x["shu"] == "個性" else [x["mura"]]):
            pr = omoide.nyuryoku(m, x["toi"], x["kyou"], mem=mem)
            a = ans(pr); g = saiten.grade(dict(x, mura=m), a)
            out.append(dict(no=x["no"], shu=x["shu"], mura=m, toi=x["toi"], nyuryoku=pr, kotae=a, ok=g["ok"], why=g["why"], n_mem=len(mem), mem_hit=hit(x, mem) if x["shu"] in ("選ぶ", "思い出す", "見せ場") else None))
            if len(out) % 40 == 0: print(c, len(out), int(time.time() - t0), "秒", flush=True)
    json.dump(out, open(os.path.join(H, "%s_%s.json" % (pre, c)), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("できた")
