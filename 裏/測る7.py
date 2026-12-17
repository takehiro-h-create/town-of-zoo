# 頼み6：今のAI（実験5・鍛え直さない）のまま、入力の思い出の行だけ新しい書き方(omoide_fmt)にして、固定試験の 選ぶ・思い出す（120問）を測る。
# 選び方は ②'（今の部品が先・キーワードで補う・枠2）を6件選び→同じ出来事を1行にまとめ→3行に絞る。使い方: <venv>/bin/python 測る7.py
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import basho   # 置き場所（basho.py）
import sys, json, os, time
from mlx_lm import load, generate
import omoide, omoide_kw as K, omoide_fmt as F, saiten
H = os.path.dirname(os.path.abspath(__file__))
model, tok = load(basho.zunou("実験5", "鍛えたAI"))
X = json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8")); T = K.load(); MURA = ["タイガー", "ゼブラ", "アオちゃん"]
IMI = {o["no"]: o for o in json.load(open(os.path.join(H, "部品測定_元.json"), encoding="utf-8"))}
def imi_list(x, k):
    R = IMI[x["no"]]["R"]; return [] if max(r["pmi"] for r in R[:3]) < omoide.PMI_MIN else R[:k]
def hit(x, R): return any((r["fid"] == x["fid"]) if x["fid"] else any(w in r["text"] for w in x["kotae_event"]) for r in R)
def ans(pr):
    p = tok.apply_chat_template([{"role": "user", "content": pr}], add_generation_prompt=True, tokenize=False, enable_thinking=False)
    return generate(model, tok, prompt=p, max_tokens=120, verbose=False).strip()
out = []
for x in X:
  for m in (MURA if x["shu"] == "個性" else [x["mura"]]):
    mem = K.erabu_shin(T, imi_list(x, 6), x["toi"], x["kyou"], m, k=3, hi_de_shiboru=False)
    G = F._groups(); kept = set()
    for e in mem:
        g = G.get(e["fid"]); kept |= set(g["fids"]) if g else {e["fid"]}
    ok_in = ((x["fid"] in kept) if x["fid"] else any(w in e["text"] for e in mem for w in x["kotae_event"])) if x["shu"] in ("選ぶ", "思い出す", "見せ場") else None
    pr = omoide.nyuryoku(m, x["toi"], x["kyou"], mem=mem)
    a = ans(pr); g = saiten.grade(dict(x, mura=m), a)
    out.append(dict(no=x["no"], shu=x["shu"], mura=m, toi=x["toi"], nyuryoku=pr, kotae=a, ok=g["ok"], why=g["why"], mem_hit=ok_in))
    if len(out) % 30 == 0: print(len(out), flush=True)
json.dump(out, open(os.path.join(H, "測定_実験5_新しい書き方.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
old = {o["no"]: o for o in json.load(open(os.path.join(H, "測定_実験5_C.json"), encoding="utf-8")) if o["shu"] in ("選ぶ", "思い出す")}
print("全体 合格", sum(o["ok"] for o in out), "/", len(out))
for shu in ("選ぶ", "思い出す"):
    S = [o for o in out if o["shu"] == shu]
    print(shu, "合格", sum(o["ok"] for o in S), "/", len(S), "（前:", sum(old[o["no"]]["ok"] for o in S), "）／正しい思い出が入った", sum(o["mem_hit"] for o in S), "（前:", sum(bool(old[o["no"]]["mem_hit"]) for o in S), "）")
