# 頼み15：係と同じ「意味で探す(e5)＋足さない判断」で、固定試験166問(採点 第1版・第2版)と作者の人の問い(23＋6)を測る。温度0。
# 使い方: python3 測る12.py <モデルのフォルダ> <ラベル>  → 測定_<ラベル>_166.json ・ 測定_人の問い_<ラベル>.json
import time, sys, os, json
from mlx_lm import load, generate
import omoide, omoide_kw as K, omoide_fmt as F, omoide_emb as EM, saiten, saiten2
H = os.path.dirname(os.path.abspath(__file__)); path, lab = os.path.expanduser(sys.argv[1]), sys.argv[2]
im, it = load("Qwen/Qwen3.5-4B"); IMI = omoide.Imi(im, it, os.path.join(omoide.DATA, "思い出_埋め込み_元.npz")); emb = EM.Emb(os.path.join(omoide.DATA, "思い出_埋め込み_e5.npz"))
model, tok = load(path); T = K.load(); G = F._groups(); MURA = ["タイガー", "ゼブラ", "アオちゃん"]
def kept(mem):
    s = set()
    for e in mem:
        g = G.get(e["fid"]); s |= set(g["fids"]) if g else {e["fid"]}
    return s
def yuzuru():
    """頼み18：本物の係（8780）が90秒以内に話していたら、測りを待たせる（村を触っている人の返事を遅くしない）。"""
    p = os.path.join(H, "係が話した時刻.txt")
    s = os.path.join(H, "測りを止める")      # 統括が動画を撮る時など：この印がある間は測りを止めて待つ
    while os.path.exists(s) or (os.path.exists(p) and time.time() - float(open(p).read() or 0) < 90): time.sleep(5)
def ans(pr):
    yuzuru()
    p = tok.apply_chat_template([{"role": "user", "content": pr}], add_generation_prompt=True, tokenize=False, enable_thinking=False)
    return F.kakko_otosu(generate(model, tok, prompt=p, max_tokens=120, verbose=False).strip())
def ask(mura, toi, kyou, hi):
    mem = K.erabu_shin(T, EM.erabu_emb(emb, mura, toi, kyou, k=6, hi_de_shiboru=hi, gate=IMI), toi, kyou, mura, k=3, hi_de_shiboru=hi)
    pr = K.kw_gyou(omoide.nyuryoku(mura, toi, kyou, mem=mem), T, toi, kyou, hi_de_shiboru=hi); return mem, pr, ans(pr)
out = []
for x in json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8")):
    for m in (MURA if x["shu"] == "個性" else [x["mura"]]):
        mem, pr, a = ask(m, x["toi"], x["kyou"], False); xx = dict(x, mura=m)
        hit = ((x["fid"] in kept(mem)) if x["fid"] else any(w in e["text"] for e in mem for w in x["kotae_event"])) if x["shu"] in ("選ぶ", "思い出す", "見せ場") else None
        out.append(dict(no=x["no"], shu=x["shu"], mura=m, toi=x["toi"], nyuryoku=pr, kotae=a, ok=saiten.grade(xx, a)["ok"], ok2=saiten2.grade(xx, a)["ok"], mem_hit=hit))
json.dump(out, open(os.path.join(H, "測定_%s_166.json" % lab), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(lab, "166 第1版", sum(o["ok"] for o in out), "第2版", sum(o["ok2"] for o in out), flush=True)
rule = json.load(open(os.path.join(H, "人の問い_数え方.json"), encoding="utf-8")); KY = "2026-12-16"; hq = []
for q in json.load(open(os.path.join(H, "人の問い_1216.json"), encoding="utf-8"))["件"]:
    if not q.get("hitokoto") or q["ban"] in rule["外す"]: continue
    nai = q["shurui"] == "nai" or q["ban"] in rule["帳面に無いへ移す"]; mem, pr, a = ask(q["mura"], q["hitokoto"], KY, True)
    hq.append(dict(ban=q["ban"], mura=q["mura"], shurui="帳面に無い" if nai else q["shurui_na"], hitokoto=q["hitokoto"], card=q.get("card"), fid=q.get("fid"), nyuryoku=pr, omoide_3gyo=[m["text"] for m in mem], seikai_ga_haitta=None if nai else (q["fid"] in kept(mem)), kotae=a))
json.dump(hq, open(os.path.join(H, "測定_人の問い_%s.json" % lab), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(lab, "人の問い 入った", sum(bool(o["seikai_ga_haitta"]) for o in hq), "/", sum(o["seikai_ga_haitta"] is not None for o in hq), flush=True)
