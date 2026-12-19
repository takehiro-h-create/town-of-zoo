# あだ名入りの一言を、同じあだ名を k 回使ったあとで、まだ使っていない言い方の一言で当たるか（k=0〜3・4つを回して平均）
import json, sys
exec(open("ハッシュ記憶4.py", encoding="utf-8").read().split("ALL = [x for x")[0])
A = json.load(open("あだ名.json", encoding="utf-8"))
for a in A: a["toi"] = [t if a["ada"] in t else a["ada"] + "、" + t for t in a["toi"]]
PA = [[(a["ev"], *prep(t)) for t in a["toi"]] for a in A]
def run(BASE_, SC_, LR_, GATE_, noise=0.0):
    global BASE, SC, LR, GATE; BASE, SC, LR, GATE = BASE_, SC_, LR_, GATE_
    res = collections.Counter(); n = collections.Counter()
    for rot in range(4):
        K = Kioku(0)
        for k in range(4):
            # k回使った状態で、rot番目（まだ使っていない）を全部の日で測る
            for d in PA:
                want, ids, Z, cs = d[rot]
                s = K.score(ids, Z, cs); o = [ids[j] for j in np.argsort(-s)]
                res[(k, 1)] += want == o[0]; res[(k, 3)] += want in o[:3]; n[k] += 1
            if k == 3: break
            for d in PA:                                   # どの日も1回ずつ使う（rot番目以外）
                want, ids, Z, cs = d[[x for x in range(4) if x != rot][k]]
                for _ in range(3): K.learn(ids, Z, cs, want)
    return "  ".join("使った%d回: 上位1 %d%%・上位3 %d%%" % (k, 100 * res[(k, 1)] / n[k], 100 * res[(k, 3)] / n[k]) for k in range(4))
print("あだ名入りの一言", sum(len(x) for x in PA), "（30日×4）")
print("土台＋ハッシュ記憶  ", run(1.0, 1.0, 0.3, 1))
print("土台＋ハッシュ記憶 強", run(1.0, 1.0, 1.0, 1))
