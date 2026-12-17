# 実験4の鍛える行に「思い出の行つきの入力」を足した版を作る（作るだけ。Adaption へは渡さない。渡すのは統括が数字を見て決める）。
# 使い方: <venv>/bin/python 作る_鍛える行_思い出つき.py [--k 3] [--model Qwen/Qwen3.5-4B] [--out 出力の名前]
#  ・各行の入力に「思い出（ユイが前に話した事）」を足す。足す物＝本番と同じ選ぶ部品の上位（近さ＋手がかり。遅いAI尤度は使わない）。
#  ・その行の元の思い出（omoide / fid）は、部品が外した時でも必ず入れる（鍛える時に「入っている思い出を使う」を覚えさせる）。位置は乱数。
#  ・思い出の無い行（知らない・個性・出迎え）は部品が選んだ物だけ（0行もある）＝関係ない思い出が入っていても「知らない」と答える練習になる。
#  ・試験に取っておいた問い（固定試験）の一言は、鍛える行に入っていない事を数えて表示する。本名・本物の話が入っていない事も数える。
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import basho   # 置き場所（basho.py）
import sys, json, os, random, argparse, re
from mlx_lm import load
import omoide
H = os.path.dirname(os.path.abspath(__file__))
SRC = basho.zunou("実験4")
ap = argparse.ArgumentParser(); ap.add_argument("--k", type=int, default=3); ap.add_argument("--model", default="Qwen/Qwen3.5-4B"); ap.add_argument("--out", default="鍛える行5_思い出つき")
ap.add_argument("--max", type=int, default=0, help="試し用：先頭の何行だけ作る"); a = ap.parse_args()
rows = json.load(open(os.path.join(SRC, "鍛える行4.json"), encoding="utf-8"))
if a.max: rows = rows[:a.max]
mem = omoide._D["タイガー"]["omoide"]; byfid = {m["fid"]: m for m in mem}; bytext = {m["text"]: m for m in mem}
m, t = load(a.model); imi = omoide.Imi(m, t, os.path.join(H, "思い出_埋め込み_%s.npz" % a.model.split("/")[-1].replace("Qwen3.5-4B", "元")))
rnd = random.Random(5); cache = {}; out = []; gold_in = gold_total = 0
def parse(p):
    d = dict(l.split("：", 1) for l in p.split("\n")); return d["村人"], d["今日"], d["相手"]
for r in rows:
    mura, kyou, toi = parse(r["prompt"]); key = (mura, kyou, toi)
    if key not in cache: cache[key] = omoide.erabu_imi(imi, mura, toi, kyou, k=a.k, hi_de_shiboru=False, lp_on=False)
    sel = list(cache[key]); g = byfid.get(r.get("fid")) or bytext.get(r.get("omoide"))
    if g is not None:
        gold_total += 1; gold_in += any(s["fid"] == g["fid"] for s in sel)
        sel = [s for s in sel if s["fid"] != g["fid"]][:a.k - 1]; sel.insert(rnd.randrange(len(sel) + 1), dict(fid=g["fid"], date=g["date"], text=g["text"]))
    mid = ("思い出（ユイが前に話した事）：\n" + "".join("- %s %s\n" % (s["date"], s["text"]) for s in sel)) if sel else ""
    head, _, tail = r["prompt"].rpartition("\n相手：")
    out.append(dict(r, prompt=head + "\n" + mid + "相手：" + tail, n_omoide=len(sel)))
    if len(out) % 500 == 0: print(len(out), flush=True)
json.dump(out, open(os.path.join(H, a.out + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
with open(os.path.join(H, a.out + "_渡す分.jsonl"), "w", encoding="utf-8") as f:
    for r in out: f.write(json.dumps({"original_prompt": r["prompt"], "original_completion": r["completion"]}, ensure_ascii=False) + "\n")
T = json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8")); allp = "\n".join(r["prompt"] + r["completion"] for r in out)
print("行", len(out), "／元の思い出を持つ行", gold_total, "うち部品が自分で入れていた行", gold_in, "／思い出0行の行", sum(r["n_omoide"] == 0 for r in out))
print("固定試験の一言が鍛える行の入力に入っている数:", sum(1 for x in T if ("相手：" + x["toi"] + "\n") in "\n".join(r["prompt"] + "\n" for r in out)))
print("本名など:", {w: allp.count(w) for w in basho.honmyou()}, "／決まりの形:", basho.re_kazu(allp))
