# 頼み13：作者の声の30問（人の問い_1216.json）を、係と同じ入力の形・同じ探し方（意味で選ぶ部品→キーワード表）で A(実験4・思い出なし) と 指定モデル(既定E=実験6) に答えさせる（温度0）。
# 使い方: python3 測る10.py [モデルのフォルダ ラベル]   → 測定_人の問い_<ラベル>.json
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import basho   # 置き場所（basho.py）
import sys, json, os, datetime
from mlx_lm import load, generate
import omoide, omoide_kw as K, omoide_fmt as F, saiten, saiten2
H = os.path.dirname(os.path.abspath(__file__)); KYOU = "2026-12-16"
EXP = basho.zunou("%s", "鍛えたAI")
runs = [(os.path.expanduser(sys.argv[1]), sys.argv[2], True)] if len(sys.argv) > 2 else [(os.path.expanduser(EXP % "実験6"), "E", True), (os.path.expanduser(EXP % "実験4"), "A", False)]
Q = [q for q in json.load(open(os.path.join(H, "人の問い_1216.json"), encoding="utf-8"))["件"] if q.get("hitokoto")]
T = K.load(); os.environ.setdefault("HF_HUB_OFFLINE", "1")
im, it = load("Qwen/Qwen3.5-4B"); IMI = omoide.Imi(im, it, os.path.join(omoide.DATA, "思い出_埋め込み_元.npz")); G = F._groups(); M = K._memory()
SEL = {}
for q in Q:
    R = omoide.erabu_imi(IMI, q["mura"], q["hitokoto"], KYOU, k=6); SEL[q["ban"]] = K.erabu_shin(T, R, q["hitokoto"], KYOU, q["mura"], k=3)
def kept(mem):
    s = set()
    for e in mem:
        g = G.get(e["fid"]); s |= set(g["fids"]) if g else {e["fid"]}
    return s
for path, label, shin in runs:
    model, tok = load(path); out = []
    for q in Q:
        mem = SEL[q["ban"]] if shin else None
        pr = omoide.nyuryoku(q["mura"], q["hitokoto"], KYOU, mem=mem if shin else [], shin=shin) if shin else omoide.nyuryoku(q["mura"], q["hitokoto"], KYOU, つかう=False)
        if shin: pr = K.kw_gyou(pr, T, q["hitokoto"], KYOU, hi_de_shiboru=False)
        p = tok.apply_chat_template([{"role": "user", "content": pr}], add_generation_prompt=True, tokenize=False, enable_thinking=False)
        a = F.kakko_otosu(generate(model, tok, prompt=p, max_tokens=120, verbose=False).strip())
        ok_in = (q["fid"] in kept(SEL[q["ban"]])) if q.get("fid") else None
        lines = [m["text"] for m in F.line_list(SEL[q["ban"]], q["mura"], KYOU)] if shin else []
        x = dict(shu="知らない" if q["shurui"] == "nai" else "選ぶ", mura=q["mura"], toi=q["hitokoto"], kyou=KYOU, fid=q.get("fid"), ref=q.get("card", ""), ev="", kagi=[], kotae_event=[])
        out.append(dict(ban=q["ban"], mura=q["mura"], shurui=q["shurui_na"], hitokoto=q["hitokoto"], card=q.get("card"), fid=q.get("fid"), nyuryoku=pr, omoide_3gyo=lines, seikai_ga_haitta=ok_in, kotae=a))
    json.dump(out, open(os.path.join(H, "測定_人の問い_%s.json" % label), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(label, "できた", len(out), flush=True)
