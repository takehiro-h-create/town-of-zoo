# 鍛える行に「キーワード：◯◯」の行と思い出の行を足した版を作る（作るだけ。Adaption へは渡さない。渡すのは統括が数字を見て決める）。
# 元にするのは 鍛える行5_思い出つき.json（実験4の鍛える行＋近さで選んだ思い出3行）。ここに、キーワード表で反応した出来事の思い出を先頭へ入れ、
# 足りない分は元の行で埋める。その行の元の思い出（omoide/fid）は必ず入れる（位置は乱数）。キーワード行は、表の語に反応した行にだけ付く。
# 使い方: python3 作る_鍛える行_キーワードつき.py [--k 3] [--out 鍛える行6_キーワードつき]
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import basho   # 置き場所（basho.py）
import json, os, random, argparse, re, collections
import omoide_kw as K
H = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument("--k", type=int, default=3); ap.add_argument("--src", default="鍛える行5_思い出つき.json"); ap.add_argument("--out", default="鍛える行6_キーワードつき"); a = ap.parse_args()
T = K.load(); M = K._memory(); bytext = {m["text"]: m for m in M.values()}
rows = json.load(open(os.path.join(H, a.src), encoding="utf-8")); rnd = random.Random(6); out = []; withkw = 0
for r in rows:
    head, _, toi = r["prompt"].rpartition("\n相手：")
    day = re.search(r"今日：(\S+)", r["prompt"]).group(1); mura = re.search(r"村人：(\S+)", r["prompt"]).group(1)
    old = re.findall(r"^- (\d{4}-\d\d-\d\d) (.+)$", head, flags=re.M)
    old = [dict(fid=bytext[t]["fid"], date=d, text=t) for d, t in old if t in bytext]
    g = M.get(r.get("fid")) or bytext.get(r.get("omoide")); gold = dict(fid=g["fid"], date=g["date"], text=g["text"]) if g else None
    kwm = [m for m in K.erabu_kw(T, toi, day, k=a.k, hi_de_shiboru=False) if not gold or m["fid"] != gold["fid"]]
    sel = list(kwm)
    for m in old:
        if len(sel) >= a.k - (1 if gold else 0): break
        if not any(s["fid"] == m["fid"] for s in sel) and not (gold and m["fid"] == gold["fid"]): sel.append(m)
    sel = sel[:a.k - (1 if gold else 0)]
    if gold: sel.insert(rnd.randrange(len(sel) + 1), gold)
    kw = K.keywords_of(T, toi, day, hi_de_shiboru=False); withkw += bool(kw)
    h0 = head.split("\n思い出（")[0]
    mid = ("キーワード：" + "、".join(kw) + "\n" if kw else "") + ("思い出（ユイが前に話した事）：\n" + "".join("- %s %s\n" % (s["date"], s["text"]) for s in sel) if sel else "")
    out.append(dict(r, prompt=h0 + "\n" + mid + "相手：" + toi, n_omoide=len(sel), kw=kw))
json.dump(out, open(os.path.join(H, a.out + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
with open(os.path.join(H, a.out + "_渡す分.jsonl"), "w", encoding="utf-8") as f:
    for r in out: f.write(json.dumps({"original_prompt": r["prompt"], "original_completion": r["completion"]}, ensure_ascii=False) + "\n")
X = json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8")); P = "\n".join(r["prompt"] for r in out); allp = P + "\n".join(r["completion"] for r in out)
print("行", len(out), "／キーワード行つき", withkw, "／思い出行数", dict(collections.Counter(r["n_omoide"] for r in out)))
print("固定試験の一言が鍛える行の入力に入っている数:", sum(1 for x in X if ("相手：" + x["toi"] + "\n") in P + "\n"))
print("本名など:", {w: allp.count(w) for w in basho.honmyou()}, "／決まりの形:", basho.re_kazu(allp))
