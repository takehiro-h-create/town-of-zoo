# 頼み11-1,3：実験6のAIで 選ぶ60・思い出す60 を、入力の思い出 1行・2行・3行（同じ選び方の上から k 行）と「正しい思い出1行だけを手で入れた時」で測る。
# あわせて 選ぶ60を温度0.7で2回（揺れ）。ふだんの係・これまでの測りは温度0（最も確からしい語を選ぶ＝毎回同じ答え）。
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import basho   # 置き場所（basho.py）
import sys, json, os
from mlx_lm import load, generate
from mlx_lm.sample_utils import make_sampler
import omoide, omoide_kw as K, omoide_fmt as F, saiten
H = os.path.dirname(os.path.abspath(__file__))
model, tok = load(basho.zunou("実験6", "鍛えたAI"))
X = [x for x in json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8")) if x["shu"] in ("選ぶ", "思い出す")]; T = K.load(); M = K._memory()
IMI = {o["no"]: o for o in json.load(open(os.path.join(H, "部品測定_元.json"), encoding="utf-8"))}
def imi_list(x, k):
    R = IMI[x["no"]]["R"]; return [] if max(r["pmi"] for r in R[:3]) < omoide.PMI_MIN else R[:k]
def ans(pr, temp=0.0):
    p = tok.apply_chat_template([{"role": "user", "content": pr}], add_generation_prompt=True, tokenize=False, enable_thinking=False)
    return generate(model, tok, prompt=p, max_tokens=120, verbose=False, sampler=make_sampler(temp=temp)).strip()
G = F._groups()
def kept(mem):
    s = set()
    for e in mem:
        g = G.get(e["fid"]); s |= set(g["fids"]) if g else {e["fid"]}
    return s
def run(x, mem, temp=0.0):
    ok_in = (x["fid"] in kept(mem)) if x["fid"] else any(w in e["text"] for e in mem for w in x["kotae_event"])
    pr = K.kw_gyou(omoide.nyuryoku(x["mura"], x["toi"], x["kyou"], mem=mem), T, x["toi"], x["kyou"], hi_de_shiboru=False)
    a = ans(pr, temp); g = saiten.grade(x, a)
    return dict(no=x["no"], shu=x["shu"], toi=x["toi"], kotae=a, ok=g["ok"], why=g["why"], mem_hit=ok_in, n=len(mem))
out = {}
base = {x["no"]: K.erabu_shin(T, imi_list(x, 6), x["toi"], x["kyou"], x["mura"], k=3, hi_de_shiboru=False) for x in X}
for k in (3, 2, 1):
    out["k%d" % k] = [run(x, base[x["no"]][:k]) for x in X]; print("k", k, sum(o["ok"] for o in out["k%d" % k]), flush=True)
orc = []
for x in X:
    if not x["fid"]: continue
    m = M[x["fid"]]; orc.append(run(x, F.line_list([dict(fid=m["fid"], date=m["date"], text=m["text"])], x["mura"], x["kyou"])))
out["正解1行"] = orc; print("正解1行", sum(o["ok"] for o in orc), len(orc), flush=True)
S = [x for x in X if x["shu"] == "選ぶ"]
for i in (1, 2): out["温度0.7_%d" % i] = [run(x, base[x["no"]], 0.7) for x in S]; print("温度0.7", i, sum(o["ok"] for o in out["温度0.7_%d" % i]), flush=True)
json.dump(out, open(os.path.join(H, "測定_実験6_行数ごと.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("できた")
