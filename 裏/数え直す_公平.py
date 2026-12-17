# 頼み10-1：試験とほぼ同じ一言が鍛える行に混ざっていた問いを除いて、残りの問いだけで合格数を数え直す（AIは走らせない・今ある測定ファイルから）。
# 除く＝固定試験の一言が 鍛える行5・鍛える行7（洗う前）の「相手：」と、含む／含まれる／2文字の組の重なり0.7以上、で当たる問い。
import json, os, collections
import 洗う_試験の漏れ as W
H = os.path.dirname(os.path.abspath(__file__))
X = json.load(open(os.path.join(H, "固定試験.json"), encoding="utf-8"))
bg = lambda s: {s[i:i + 2] for i in range(len(s) - 1)}
def atari(rows):
    nos = set()
    TB = {x["no"]: (W.norm(x["toi"]), bg(W.norm(x["toi"]))) for x in X}
    for r in rows:
        t = W.norm(W.toi_of(r["prompt"])); tb = bg(t)
        for no, (n, b) in TB.items():
            if (len(n) >= 5 and len(t) >= 5 and (n in t or t in n)) or (tb and b and len(tb & b) / len(tb | b) >= 0.7): nos.add(no)
    return nos
R5 = json.load(open(os.path.join(H, "鍛える行5_思い出つき.json"), encoding="utf-8")); R7 = json.load(open(os.path.join(H, "鍛える行7_書き方直し_洗う前.json"), encoding="utf-8"))
n5, n7 = atari(R5), atari(R7); 除く = n5 | n7
print("混ざっていた問い：行5で当たる %d／行7(洗う前)で当たる %d／どちらか %d／固定試験の問い %d種類" % (len(n5), len(n7), len(除く), len(X)))
F = [("A 実験4・思い出なし", "測定_鍛えたAI_なし"), ("C 実験5・古い書き方", "測定_実験5_C"), ("実験5・入力だけ新しい書き方", "測定_実験5_新しい書き方"), ("E 実験6", "測定_実験6_E")]
shus = ["見せ場", "思い出す", "選ぶ", "知らない", "個性"]
res = {}
for k, f in F:
    d = json.load(open(os.path.join(H, f + ".json"), encoding="utf-8")); d2 = [o for o in d if o["no"] not in 除く]
    cn = collections.Counter(o["shu"] for o in d2); co = collections.Counter(o["shu"] for o in d2 if o["ok"])
    res[k] = dict(全体=(sum(o["ok"] for o in d), len(d)), 除いた後=(sum(o["ok"] for o in d2), len(d2)), 分類={s: (co[s], cn[s]) for s in shus})
    print(k, "全体 %d/%d → 除いた後 %d/%d" % (*res[k]["全体"], *res[k]["除いた後"]), " ".join("%s %d/%d" % (s, *res[k]["分類"][s]) for s in shus))
d = json.load(open(os.path.join(H, "測定_実験6_E.json"), encoding="utf-8")); print("除いた問い（行ごとの数）", sum(1 for o in d if o["no"] in 除く), "行／", len(除く), "問い", "分類", dict(collections.Counter(x["shu"] for x in X if x["no"] in 除く)))
json.dump(dict(除く=sorted(除く), 結果=res), open(os.path.join(H, "数え直す_公平_結果.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
