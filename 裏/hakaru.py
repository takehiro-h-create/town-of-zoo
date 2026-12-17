# 同じ固定試験で「ファイルなし」「ファイルあり」を測る。使い方: <venv>/bin/python hakaru.py モデルのフォルダ 出力の接頭辞
# 試験の「今日」は乱数で思い出の日付と関係が無いので、測る時だけ日付で絞らない（係は絞る）。
import sys, json, os, time
from mlx_lm import load, generate
import omoide, saiten
H = os.path.dirname(os.path.abspath(__file__))
model, tok = load(sys.argv[1]); pre = sys.argv[2]
X = json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8"))
MURA = ["タイガー", "ゼブラ", "アオちゃん"]
def ans(pr):
    p = tok.apply_chat_template([{"role": "user", "content": pr}], add_generation_prompt=True, tokenize=False, enable_thinking=False)
    return generate(model, tok, prompt=p, max_tokens=120, verbose=False).strip()
for name, use in (("なし", False), ("あり", True)):
    out = []; t0 = time.time()
    for t in X:
        for m in (MURA if t["shu"] == "個性" else [t["mura"]]):
            pr = omoide.nyuryoku(m, t["toi"], t["kyou"], つかう=use, hi_de_shiboru=False)
            a = ans(pr); tt = dict(t, mura=m); g = saiten.grade(tt, a)
            out.append(dict(no=t["no"], shu=t["shu"], mura=m, toi=t["toi"], nyuryoku=pr, kotae=a, ok=g["ok"], why=g["why"]))
            if len(out) % 20 == 0: print(name, len(out), int(time.time() - t0), "秒", flush=True)
    json.dump(out, open(os.path.join(H, "%s_%s.json" % (pre, name)), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("できた")
